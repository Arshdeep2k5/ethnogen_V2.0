# src/ethnogen_nexus/models/classifiers.py
import os
import sys
import numpy as np
from typing import List, Optional, Dict, Tuple
import torch
import torch.nn as nn
from rdkit import Chem
from rdkit.Chem import Descriptors, AllChem, rdMolDescriptors
from torch_geometric.data import Data
from ethnogen_nexus.core.errors import handle_error, log_error

# ── ATOM FEATURE EXTRACTION (9-DIM) ───────────────────────────────────────────
# CRITICAL: This encoding must match the legacy PoC training data exactly.
# The .pt checkpoints (gat_cyp_finetuned.pt, gat_ethnogen_final.pt) were
# trained with this specific 9-dim vector. Any deviation causes silent
# but catastrophic inference degradation.
# Ref: D:\EthnoGen\run_inference.py  ::  smiles_to_graph()
#      D:\EthnoGen\sanity_score_test.py  ::  smiles_to_graph()
_SP  = Chem.rdchem.HybridizationType.SP
_SP2 = Chem.rdchem.HybridizationType.SP2

def get_atom_features(atom) -> List[float]:
    """
    Extracts the canonical 9-dimensional atomic feature vector.
    Encoding is bit-exact with the legacy PoC training corpus.

    Features (in order):
      0: AtomicNum          — element identity
      1: Degree             — number of heavy-atom neighbours
      2: FormalCharge       — ionic state
      3: TotalNumHs         — implicit + explicit H count
      4: NumRadicalElectrons — radical state
      5: IsAromatic         — aromaticity flag
      6: IsInRing           — ring membership
      7: SP hybridization   — 1 if sp, else 0
      8: SP2 hybridization  — 1 if sp2, else 0
    """
    hyb = atom.GetHybridization()
    return [
        float(atom.GetAtomicNum()),
        float(atom.GetDegree()),
        float(atom.GetFormalCharge()),
        float(atom.GetTotalNumHs()),
        float(atom.GetNumRadicalElectrons()),
        float(int(atom.GetIsAromatic())),
        float(int(atom.IsInRing())),
        float(int(hyb == _SP)),
        float(int(hyb == _SP2)),
    ]

def smiles_to_graph_data(smiles: str) -> Optional[Data]:
    """
    Converts a SMILES string to a PyG Data object with the canonical
    9-dim atom feature encoding. Returns None on invalid SMILES.
    Self-loop guard: if molecule has no bonds, adds a self-loop on atom 0
    to prevent empty edge_index from breaking GATConv.
    """
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        feats = [get_atom_features(a) for a in mol.GetAtoms()]
        if not feats:
            return None
        x = torch.tensor(feats, dtype=torch.float)
        src, dst = [], []
        for bond in mol.GetBonds():
            i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            src += [i, j]
            dst += [j, i]
        # Self-loop guard: GATConv requires at least one edge
        if not src:
            src, dst = [0], [0]
        edge_index = torch.tensor([src, dst], dtype=torch.long)
        return Data(x=x, edge_index=edge_index)
    except Exception as e:
        log_error("ERR-SMI-002", "classifiers", f"Graph conversion failed for smiles: {smiles} - {e}")
        return None

# ── 2D SAFETY CLASSIFIERS (S-3 & S-4) ──────────────────────────────────────────

class HergClassifier:
    """S-3: 2D hERG Cardiotoxicity Classifier on Morgan FP (radius=2, 2048-bits)."""
    def __init__(self):
        from ethnogen_nexus.pipeline.stage_3_herg_cyp import HergProfiler
        self.profiler = HergProfiler()
        
    def predict_blockade_prob(self, smiles: str) -> float:
        """Returns predicted hERG blockade probability (0.0 to 1.0)."""
        prob, _ = self.profiler.predict_blockade(smiles)
        return prob

    def predict_ic50(self, smiles: str) -> float:
        """Returns predicted hERG IC50 in micromolar (uM)."""
        _, ic50 = self.profiler.predict_blockade(smiles)
        return ic50

class CypClassifier:
    """S-4: 2D CYP450 Metabolic Stability Classifier (5 isoforms)."""
    def __init__(self):
        from ethnogen_nexus.pipeline.stage_3_herg_cyp import CypProfiler
        self.profiler = CypProfiler()
        
    def predict_inhibition(self, smiles: str) -> Dict[str, float]:
        """Returns predicted probability of strong inhibition per isoform."""
        return self.profiler.predict_inhibition(smiles)

class SerotoninFilter:
    """S-4 secondary: 2D 5-HT Neuro-Receptor Cross-Reactivity Filter."""
    def __init__(self):
        from ethnogen_nexus.pipeline.stage_4_5ht import SerotoninProfiler
        self.profiler = SerotoninProfiler()
        
    def predict_cross_reactivity(self, smiles: str) -> Dict[str, float]:
        """Returns predicted binding probability for 5-HT1A, 5-HT2A, 5-HT2B, 5-HT3."""
        return self.profiler.predict_cross_reactivity(smiles)

# ── ONNX QUANTIZED ESM-2 CPU RUNNER (CHG-09) ───────────────────────────────────

class Esm2CpuEmbedder:
    """CPU-only ESM-2 Protein language model runner using quantized ONNX weights."""
    def __init__(self, model_tier: str = "esm2_t6_8M_UR50D", cache_dir: Optional[str] = None):
        from ethnogen_nexus.core.config import EMBEDDINGS_CACHE_DIR
        self.model_tier = model_tier
        self.cache_dir = str(cache_dir) if cache_dir is not None else str(EMBEDDINGS_CACHE_DIR)
        os.makedirs(self.cache_dir, exist_ok=True)
        
    def get_protein_embedding(self, pdb_id: str, fasta_sequence: str) -> torch.Tensor:
        """
        Retrieves static ESM-2 embedding tensor.
        Checks if cached .pt file exists on disk, otherwise computes and caches it.
        """
        from ethnogen_nexus.core.config import MODELS_CACHE_DIR
        cache_file = os.path.join(self.cache_dir, f"{pdb_id}.pt")
        
        if os.path.exists(cache_file):
            print(f"[ESM2 CACHE HIT] Loading cached embedding for target: {pdb_id}")
            try:
                return torch.load(cache_file, map_location="cpu")
            except Exception as e:
                log_error("ERR-EMB-001", "esm2", f"Cache file corrupt for {pdb_id}: {e}")
                # Fallback to compute
                
        print(f"[ESM2 CACHE MISS] Pre-computing static embedding for target: {pdb_id} on CPU...")
        
        onnx_model_path = MODELS_CACHE_DIR / f"{self.model_tier}_quantized.onnx"
        if not os.path.exists(onnx_model_path):
            raise handle_error(
                "ERR-EMB-001",
                "esm2",
                f"Missing quantized ONNX weights for ESM-2 at {onnx_model_path}.",
                hard_stop=True
            )
            
        try:
            import onnxruntime as ort
            sess_options = ort.SessionOptions()
            sess_options.intra_op_num_threads = 1
            sess_options.inter_op_num_threads = 1
            session = ort.InferenceSession(
                str(onnx_model_path),
                sess_options,
                providers=["CPUExecutionProvider"]
            )
            
            amino_acids = "ACDEFGHIKLMNPQRSTVWY"
            vocab = {aa: i + 4 for i, aa in enumerate(amino_acids)}
            token_ids = [0] + [vocab.get(aa, 3) for aa in fasta_sequence] + [2]
            
            input_ids = np.array([token_ids], dtype=np.int64)
            attention_mask = np.ones((1, len(token_ids)), dtype=np.int64)
            
            inputs = {
                "input_ids": input_ids,
                "attention_mask": attention_mask
            }
            outputs = session.run(None, inputs)
            hidden_states = outputs[0][0, 1:-1, :]
            emb_tensor = torch.tensor(hidden_states, dtype=torch.float32)
        except Exception as e:
            raise handle_error(
                "ERR-EMB-001",
                "esm2",
                f"ONNX execution failed for {self.model_tier}: {e}",
                hard_stop=True
            )
        
        # Serialize to local cache
        try:
            torch.save(emb_tensor, cache_file)
            print(f"[ESM2 CACHE] Saved new protein embedding for {pdb_id} ({emb_tensor.shape[0]} x {emb_tensor.shape[1]})")
        except Exception as e:
            log_error("ERR-DB-001", "esm2", f"Failed to write cache file: {e}")
            
        return emb_tensor

# src/ethnogen_nexus/pipeline/stage_6_affinity.py
import os
import sys
import torch
from typing import Tuple, Optional
from torch_geometric.data import Data

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.device_config import resolve_config
from ethnogen_nexus.core.errors import handle_error, log_error, SoftFailError
from ethnogen_nexus.database.connection import get_connection
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.models.classifiers import get_atom_features

# Module-level cache: keyed by (model_path, device_str) → loaded StableEGNN
# Ensures the 518 KB checkpoint is loaded from disk exactly once per process,
# regardless of how many molecules are screened.
_MODEL_CACHE: dict = {}

def predict_affinity(
    mol_obj: MoleculeObject,
    target_pdb_id: str,
    db_path: str = "drugbank.db",
    model_path: Optional[str] = None,
    threshold: float = 7.0
) -> float:
    """
    Stage S-6: 3D EGNN Affinity Prediction (EquiBind-Ayur)
    
    1. Fetches the cached ESM-2 tensor from SQLite or direct local files.
    2. Builds a PyG graph for the ligand from its 3D conformer coordinates.
    3. Runs inference using the EGNN model on the GPU (cuda if available).
    4. Handles VRAM protection (ERR-3D-002) with CPU fallback.
    5. Enforces S-6 Gate: pKd >= 7.0. If pKd < 7.0, logs a REJECTION and halts the molecule by raising SoftFailError.
    """
    mol_id = mol_obj.molecule_id or "UNKNOWN"
    
    # Validate 3D conformer exists
    if mol_obj.conformer_3d is None:
        err = handle_error(
            code="ERR-3D-001",
            module="stage_6_affinity",
            message="No 3D conformer found on MoleculeObject. Cannot run EGNN affinity prediction.",
            molecule_id=mol_id
        )
        raise err
        
    # 1. Fetch 3D Protein Pocket Point Cloud
    try:
        # V2 Upgraded: We no longer fetch 1D ESM-2 embeddings. We need the 3D pocket coordinates.
        pos_protein, x_protein = fetch_protein_pocket_3d(target_pdb_id, db_path, mol_obj)
    except Exception as e:
        err = handle_error(
            code="ERR-EMB-001",
            module="stage_6_affinity",
            message=f"Failed to fetch 3D pocket coordinates for target {target_pdb_id}: {e}",
            molecule_id=mol_id
        )
        raise err

    # 2. Build PyG graph for ligand
    try:
        data = molecule_to_pyg_graph(mol_obj)
    except Exception as e:
        err = handle_error(
            code="ERR-3D-001",
            module="stage_6_affinity",
            message=f"Failed to build PyG graph for ligand: {e}",
            molecule_id=mol_id
        )
        raise err

    # 3. Load or initialize model (cached per process — loads from disk once only)
    config = resolve_config()
    device = torch.device("cuda" if torch.cuda.is_available() and config.torch_device == "cuda" else "cpu")

    from ethnogen_nexus.core.config import MODELS_CACHE_DIR
    if model_path is None:
        model_path = str(MODELS_CACHE_DIR / "stable_egnn_v2.pt")

    cache_key = (os.path.abspath(model_path), str(device))
    if cache_key not in _MODEL_CACHE:
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"[STAGE S-6 FATAL] EGNN checkpoint not found at '{model_path}'. "
                f"Cannot run inference without a trained checkpoint."
            )
        try:
            print(f"[STAGE S-6] Loading EGNN checkpoint from {model_path} (first call — cached for this process)...")
            m = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked")
            m.load_state_dict(torch.load(model_path, map_location="cpu"))
            m.to(device).eval()
            _MODEL_CACHE[cache_key] = m
        except Exception as e:
            raise FileNotFoundError(
                f"[STAGE S-6 FATAL] Failed to load model weights from '{model_path}': {e}. "
                f"Cannot run inference with an uninitialized model — this would produce meaningless pKd values."
            )
    model = _MODEL_CACHE[cache_key]
            
    # 4. VRAM Footprint Controls & GPU/CPU routing
    pKd_val = None
    try:
        model.to(device)
        x_d = data.x.to(device)
        pos_d = data.pos.to(device)
        edge_index_d = data.edge_index.to(device)
        pos_protein_d = pos_protein.to(device)
        x_protein_d = x_protein.to(device)
        
        # Check VRAM limits (if cuda is active)
        if device.type == "cuda":
            try:
                vram_allocated = torch.cuda.memory_allocated() / (1024 * 1024 * 1024)
                if vram_allocated > 1.8:
                    log_error(
                        code="ERR-MEM-001",
                        module="stage_6_affinity",
                        message=f"High VRAM usage detected: {vram_allocated:.2f}GB. Clearing cache.",
                        molecule_id=mol_id
                    )
                    torch.cuda.empty_cache()
            except Exception:
                pass
                
        model.eval()
        with torch.no_grad():
            out = model(
                x=x_d, pos=pos_d, edge_index=edge_index_d, 
                x_protein=x_protein_d, pos_protein=pos_protein_d
            )
            pKd = out[0] if isinstance(out, tuple) else out
            pKd_val = float(pKd.item())
            
    except RuntimeError as e:
        if "out of memory" in str(e).lower():
            # Handle ERR-3D-002 (OOM)
            log_error(
                code="ERR-3D-002",
                module="stage_6_affinity",
                message="CUDA Out of Memory during EGNN inference. Retrying with CPU fallback.",
                molecule_id=mol_id,
                details={"error": str(e)}
            )
            # Empty CUDA cache
            torch.cuda.empty_cache()
            
            # Fallback to CPU execution
            try:
                model.cpu()
                x_cpu = data.x.cpu()
                pos_cpu = data.pos.cpu()
                edge_index_cpu = data.edge_index.cpu()
                pos_protein_cpu = pos_protein.cpu()
                x_protein_cpu = x_protein.cpu()
                model.eval()
                with torch.no_grad():
                    out = model(
                        x=x_cpu, pos=pos_cpu, edge_index=edge_index_cpu,
                        x_protein=x_protein_cpu, pos_protein=pos_protein_cpu
                    )
                    pKd = out[0] if isinstance(out, tuple) else out
                    pKd_val = float(pKd.item())
            except Exception as cpu_e:
                err = handle_error(
                    code="ERR-3D-002",
                    module="stage_6_affinity",
                    message=f"CPU fallback inference failed after CUDA OOM: {cpu_e}",
                    molecule_id=mol_id,
                    details={"error": str(cpu_e)}
                )
                raise err
        else:
            err = handle_error(
                code="ERR-3D-002",
                module="stage_6_affinity",
                message=f"EGNN inference execution failed: {e}",
                molecule_id=mol_id,
                details={"error": str(e)}
            )
            raise err
            
    # 5. Enforce S-6 Funnel Gate: pKd >= 7.0
    if not hasattr(mol_obj, "admet_safety_profiles") or mol_obj.admet_safety_profiles is None:
        mol_obj.admet_safety_profiles = {}
    mol_obj.admet_safety_profiles["predicted_pkd"] = pKd_val
    
    if pKd_val < threshold:
        # Log REJECTION and halt molecule
        print(f" -> [REJECT] S-6: EGNN pKd {pKd_val:.4f} below threshold {threshold:.1f}.")
        # We record it as a SoftFailError to halt processing
        err = handle_error(
            code="ERR-3D-003",
            module="stage_6_affinity",
            message=f"Molecule rejected at S-6: predicted pKd {pKd_val:.4f} is below {threshold:.1f} threshold.",
            molecule_id=mol_id,
            details={"predicted_pkd": pKd_val}
        )
        raise err
        
    print(f" -> [PASS] S-6: EGNN pKd {pKd_val:.4f} meets threshold {threshold:.1f}.")
    return pKd_val

def fetch_esm2_embedding(pdb_id: str, db_path: str = "drugbank.db") -> torch.Tensor:
    """Helper to fetch ESM-2 embedding from SQLite database cache or direct local files."""
    pdb_id = pdb_id.strip().upper()
    db_path = os.path.abspath(db_path)
    
    if not os.path.exists(db_path):
        print(f"[STAGE S-6 WARNING] Database missing at {db_path}. Checking local disk cache directly.")
    else:
        try:
            conn = get_connection(db_path)
            cursor = conn.cursor()
            cursor.execute(
                "SELECT cache_file_path, fasta_sequence, esm2_model_used FROM protein_embedding_cache WHERE pdb_id = ?",
                (pdb_id,)
            )
            row = cursor.fetchone()
            conn.close()
            
            if row:
                cache_path, fasta_seq, model_used = row[0], row[1], row[2]
                if cache_path and os.path.exists(cache_path):
                    return torch.load(cache_path, map_location="cpu")
                else:
                    print(f"[STAGE S-6 WARNING] Cache file '{cache_path}' missing. Recomputing embedding on CPU...")
                    from ethnogen_nexus.models.classifiers import Esm2CpuEmbedder
                    embedder = Esm2CpuEmbedder(model_tier=model_used)
                    return embedder.get_protein_embedding(pdb_id, fasta_seq)
        except Exception as e:
            print(f"[STAGE S-6 WARNING] SQLite query failed: {e}. Falling back to disk files.")

    # Fallback directly to EMBEDDINGS_CACHE_DIR / {PDB_ID}.pt
    from ethnogen_nexus.core.config import EMBEDDINGS_CACHE_DIR
    direct_path = os.path.abspath(EMBEDDINGS_CACHE_DIR / f"{pdb_id}.pt")
    if os.path.exists(direct_path):
        try:
            return torch.load(direct_path, map_location="cpu")
        except Exception as e:
            raise FileNotFoundError(f"Local embedding file at {direct_path} is corrupt: {e}")
            
    raise FileNotFoundError(f"No cached ESM-2 embedding found for target PDB ID: {pdb_id}")

def fetch_protein_pocket_3d(pdb_id: str, db_path: str = "drugbank.db", mol_obj: Optional[MoleculeObject] = None) -> Tuple[torch.Tensor, torch.Tensor]:
    """
    V2 Upgraded fetcher: Parses the live PDB structure and mathematically crops the 
    binding pocket point-cloud to atoms within 10.0 A of the generated ligand conformer.
    """
    import numpy as np
    from ethnogen_nexus.core.config import CLEANED_TARGETS_DIR
    
    pdb_id = pdb_id.strip().lower()
    cleaned_pdb_path = os.path.join(CLEANED_TARGETS_DIR, f"{pdb_id}_clean.pdb")
    
    if not os.path.exists(cleaned_pdb_path):
        raise FileNotFoundError(f"Cleaned target PDB not found at: {cleaned_pdb_path}")
        
    # Extract ligand coordinates as the origin matrix
    ligand_coords = []
    if mol_obj is not None and mol_obj.conformer_3d is not None:
        conf = mol_obj.conformer_3d.GetConformer()
        for i in range(mol_obj.conformer_3d.GetNumAtoms()):
            pt = conf.GetAtomPosition(i)
            ligand_coords.append([pt.x, pt.y, pt.z])
            
    ligand_coords = np.array(ligand_coords) if ligand_coords else None
    
    pocket_coords = []
    pocket_features = []
    
    # Mapping simple elements to rough atomic features (AtomicNum, Degree, FormalCharge, TotalHs, NumRadical, IsArom, InRing, SP, SP2)
    # This is a proxy feature vector. In a perfect world, we'd use Open Babel or RDKit to parse the PDB into a Mol.
    def get_proxy_features(element: str) -> list:
        el = element.strip().upper()
        if el == 'C': return [6.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'N': return [7.0, 3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'O': return [8.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'S': return [16.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        return [6.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0] # Default to sp3 Carbon
        
    with open(cleaned_pdb_path, 'r') as f:
        for line in f:
            if line.startswith("ATOM  ") or line.startswith("HETATM"):
                try:
                    x = float(line[30:38].strip())
                    y = float(line[38:46].strip())
                    z = float(line[46:54].strip())
                    element = line[76:78].strip()
                    if not element:
                        # Fallback to atom name
                        element = line[12:16].strip()[0]
                        
                    coord = np.array([x, y, z])
                    feat = get_proxy_features(element)
                    
                    # Radial coordinate cropping (10.0 A constraint)
                    if ligand_coords is not None:
                        dists = np.linalg.norm(ligand_coords - coord, axis=1)
                        if np.min(dists) <= 10.0:
                            pocket_coords.append([x, y, z])
                            pocket_features.append(feat)
                    else:
                        pocket_coords.append([x, y, z])
                        pocket_features.append(feat)
                except ValueError:
                    continue
                    
    # VRAM protection fallback (if radial crop fails or no ligand coords provided)
    if ligand_coords is None and len(pocket_coords) > 500:
        pocket_coords = pocket_coords[:500]
        pocket_features = pocket_features[:500]
        
    pos_protein = torch.tensor(pocket_coords, dtype=torch.float32)
    # V2 RED TEAM FIX: Pass the true 9-dimensional chemical features instead of dummy 1s.
    x_protein = torch.tensor(pocket_features, dtype=torch.float32)
    
    return pos_protein, x_protein

def molecule_to_pyg_graph(mol_obj: MoleculeObject) -> Data:
    """Converts a MoleculeObject's 3D conformer to a PyTorch Geometric Data graph."""
    mol = mol_obj.conformer_3d
    
    # 1. Node features: RDKit 9-dimensional features
    x_list = [get_atom_features(atom) for atom in mol.GetAtoms()]
    x = torch.tensor(x_list, dtype=torch.float32)
    
    # 2. Coordinates: extract from the Conformer object
    conf = mol.GetConformer()
    pos_list = []
    for i in range(mol.GetNumAtoms()):
        pt = conf.GetAtomPosition(i)
        pos_list.append([pt.x, pt.y, pt.z])
    pos = torch.tensor(pos_list, dtype=torch.float32)
    
    # 3. Edges: bonds list
    edges = []
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        edges.append([i, j])
        edges.append([j, i])  # Undirected graph edge representation
        
    if len(edges) > 0:
        edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous()
    else:
        edge_index = torch.zeros((2, 0), dtype=torch.long)
        
    return Data(x=x, pos=pos, edge_index=edge_index)

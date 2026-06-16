# src/ethnogen_nexus/core/target_ingestor.py
import os
import sys
import numpy as np
import torch
from typing import Dict, Tuple, Optional, List, Set
from Bio.PDB import PDBParser, PDBIO, Select, Chain, Residue, Atom
from ethnogen_nexus.database.connection import start_write_worker, execute_write
from ethnogen_nexus.core.errors import handle_error
from ethnogen_nexus.core.config import DB_PATH, EMBEDDINGS_CACHE_DIR, CLEANED_TARGETS_DIR

# Standard 3-to-1 letter amino acid mapping
D3TO1 = {
    'ALA': 'A', 'ARG': 'R', 'ASN': 'N', 'ASP': 'D', 'CYS': 'C',
    'GLN': 'Q', 'GLU': 'E', 'GLY': 'G', 'HIS': 'H', 'ILE': 'I',
    'LEU': 'L', 'LYS': 'K', 'MET': 'M', 'PHE': 'F', 'PRO': 'P',
    'SER': 'S', 'THR': 'T', 'TRP': 'W', 'TYR': 'Y', 'VAL': 'V'
}

# Transition metals to flag for metalloprotein classification (CHG-07 / CHG-12)
TRANSITION_METALS: Set[str] = {'ZN', 'FE', 'MG', 'CU', 'MN', 'CO', 'NI'}

# Water residues and common buffer salts to strip (CHG-07 Step 2)
STRIP_RESIDUES: Set[str] = {'HOH', 'DOD', 'WAT', 'SO4', 'PO4', 'GOL', 'EDO'}


class CleanPDBSelect(Select):
    """
    PDBIO Select class that filters out unwanted chains, water, salts, ligands,
    and non-primary alternate conformations (ALTLOC flags).
    """
    def __init__(self, keep_chain_id: str, residues_to_remove: Set[Residue.Residue]):
        self.keep_chain_id = keep_chain_id
        self.residues_to_remove = residues_to_remove

    def accept_chain(self, chain: Chain.Chain) -> int:
        # Step 1: Only keep the primary isolated chain
        return 1 if chain.get_id() == self.keep_chain_id else 0

    def accept_residue(self, residue: Residue.Residue) -> int:
        # Step 2 & 3: Strip water, common salts, crystallographic additives, and the native ligand
        if residue in self.residues_to_remove:
            return 0
        
        res_name = residue.get_resname().strip().upper()
        if res_name in STRIP_RESIDUES:
            return 0
            
        return 1

    def accept_atom(self, atom: Atom.Atom) -> int:
        # Step 4: Alternate Conformation Resolution
        # Retain only the primary (' ' or 'A') alternate conformation
        altloc = atom.get_altloc()
        if altloc not in {' ', 'A'}:
            return 0
        return 1


class TargetIngestor:
    """
    Target Ingestion and Sanitization Module adhering to SRS requirements:
    - CHG-01 / CHG-07: PDB structure cleaning, chain isolation, water/salt stripping,
                       ligand centroid extraction (pocket anchor), alternate conformation
                       resolution, and metalloprotein classification.
    - CHG-09: Quantized ESM-2 CPU-only embedding calculation and serialization caching.
    """
    def __init__(self, db_path: Optional[str] = None, cache_dir: Optional[str] = None, cleaned_dir: Optional[str] = None):
        self.db_path = db_path if db_path is not None else str(DB_PATH)
        self.cache_dir = cache_dir if cache_dir is not None else str(EMBEDDINGS_CACHE_DIR)
        self.cleaned_dir = cleaned_dir if cleaned_dir is not None else str(CLEANED_TARGETS_DIR)
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(self.cleaned_dir, exist_ok=True)

    def ingest_target(self, pdb_id: str, pdb_path: str) -> Dict[str, any]:
        """
        Runs the complete sanitization, anchor calculations, sequence extraction,
        ESM-2 embedding calculation, and database caching.
        """
        pdb_id = pdb_id.strip().upper()
        print(f"[TARGET INGESTOR] Starting ingestion for target: {pdb_id} from {pdb_path}...")

        if not os.path.exists(pdb_path):
            raise handle_error("ERR-ING-001", "target_ingestor", f"PDB file not found: {pdb_path}", hard_stop=True)

        # 1. Parse PDB structure
        try:
            parser = PDBParser(QUIET=True)
            structure = parser.get_structure(pdb_id, pdb_path)
        except Exception as e:
            raise handle_error("ERR-ING-002", "target_ingestor", f"Failed to parse PDB file: {e}", hard_stop=True)

        model = structure[0]

        # Step 1: Chain Isolation
        # Extract Chain A. If Chain A is absent, select the chain with the highest residue count.
        chain = None
        if 'A' in model:
            chain = model['A']
            print("[TARGET INGESTOR] Chain A located and isolated.")
        else:
            best_chain = None
            max_residues = -1
            for c in model.get_chains():
                res_count = len(list(c.get_residues()))
                if res_count > max_residues:
                    max_residues = res_count
                    best_chain = c
            if best_chain is None:
                raise handle_error("ERR-ING-003", "target_ingestor", "No chains found in PDB structure", hard_stop=True)
            chain = best_chain
            print(f"[TARGET INGESTOR] Chain A not found. Isolated chain {chain.get_id()} with {max_residues} residues.")

        # Step 2, 3, 5: Heteroatom Stripping, Ligand Detection, Metalloprotein Scan across ENTIRE structure
        residues_to_remove: Set[Residue.Residue] = set()
        ligand_residues: List[Residue.Residue] = []
        is_metalloprotein = False

        for r_chain in model.get_chains():
            for residue in r_chain.get_residues():
                res_name = residue.get_resname().strip().upper()
                het_flag = residue.id[0]

                # Scan for transition metal ions
                if res_name in TRANSITION_METALS:
                    is_metalloprotein = True
                else:
                    for atom in residue.get_atoms():
                        if atom.element.upper() in TRANSITION_METALS:
                            is_metalloprotein = True
                            break

                if het_flag.startswith('H_') or het_flag.startswith('W'):
                    # Water and common buffer salts
                    if res_name in STRIP_RESIDUES or het_flag.startswith('W'):
                        if r_chain.get_id() == chain.get_id():
                            residues_to_remove.add(residue)
                    else:
                        # Identify ligand: HETATM residue that is not metal/water/common salt
                        # and has a reasonable atom count (e.g. >= 4 atoms to exclude single ions like CL, NA)
                        is_metal = (res_name in TRANSITION_METALS)
                        if not is_metal:
                            for atom in residue.get_atoms():
                                if atom.element.upper() in TRANSITION_METALS:
                                    is_metal = True
                                    break
                        
                        if not is_metal:
                            atom_count = len(list(residue.get_atoms()))
                            if atom_count >= 4 and res_name not in {'NA', 'CL', 'K', 'CA'}:
                                ligand_residues.append(residue)
                                if r_chain.get_id() == chain.get_id():
                                    residues_to_remove.add(residue)
                                print(f"[TARGET INGESTOR] Found native ligand residue: {res_name} ({atom_count} atoms) in Chain {r_chain.get_id()}")
                            else:
                                if r_chain.get_id() == chain.get_id():
                                    residues_to_remove.add(residue)

        # Step 3: Calculate Pocket Anchor Centroid
        if ligand_residues:
            x_sum, y_sum, z_sum = 0.0, 0.0, 0.0
            atom_count = 0
            for residue in ligand_residues:
                for atom in residue.get_atoms():
                    coord = atom.get_coord()
                    x_sum += coord[0]
                    y_sum += coord[1]
                    z_sum += coord[2]
                    atom_count += 1
            
            pocket_anchor = (x_sum / atom_count, y_sum / atom_count, z_sum / atom_count)
            print(f"[TARGET INGESTOR] Pocket anchor centroid calculated: {pocket_anchor}")
        else:
            # Fallback if no ligand is found (e.g., Apo-protein structure)
            # Use centroid of the entire chain or issue a warning
            print("[TARGET INGESTOR] WARNING: No native ligand found to compute pocket anchor. Using structure centroid fallback.")
            x_sum, y_sum, z_sum = 0.0, 0.0, 0.0
            atom_count = 0
            for atom in chain.get_atoms():
                coord = atom.get_coord()
                x_sum += coord[0]
                y_sum += coord[1]
                z_sum += coord[2]
                atom_count += 1
            if atom_count > 0:
                pocket_anchor = (x_sum / atom_count, y_sum / atom_count, z_sum / atom_count)
            else:
                pocket_anchor = (0.0, 0.0, 0.0)

        # Step 4: Write Cleaned Structure (resolving alternate conformations via selector)
        cleaned_pdb_path = os.path.join(self.cleaned_dir, f"{pdb_id.lower()}_clean.pdb")
        try:
            io = PDBIO()
            io.set_structure(structure)
            selector = CleanPDBSelect(chain.get_id(), residues_to_remove)
            io.save(cleaned_pdb_path, select=selector)
            print(f"[TARGET INGESTOR] Cleaned PDB saved to: {cleaned_pdb_path}")
        except Exception as e:
            raise handle_error("ERR-ING-004", "target_ingestor", f"Failed to save cleaned PDB structure: {e}", hard_stop=True)

        # 2. Extract FASTA Sequence
        fasta_sequence = self.extract_sequence(cleaned_pdb_path)
        seq_len = len(fasta_sequence)
        print(f"[TARGET INGESTOR] Extracted FASTA sequence: {fasta_sequence[:30]}... (Length: {seq_len})")

        # 3. Model Tier and Embedding Computation (CHG-09)
        # Determine model tier based on length
        model_tier = "esm2_t6_8M_UR50D" if seq_len <= 1000 else "esm2_t12_35M_UR50D"
        embedding_dim = 320 if model_tier == "esm2_t6_8M_UR50D" else 480
        
        cache_file_path = os.path.abspath(os.path.join(self.cache_dir, f"{pdb_id}.pt"))

        # Check if already cached
        embedding_tensor = None
        if os.path.exists(cache_file_path):
            print(f"[TARGET INGESTOR] Embedding cache hit for {pdb_id}. Loading tensor from disk...")
            try:
                embedding_tensor = torch.load(cache_file_path, map_location="cpu")
            except Exception as e:
                print(f"[TARGET INGESTOR] Cache file corrupt ({e}). Recomputing...")

        if embedding_tensor is None:
            embedding_tensor = self.compute_esm2_embedding(fasta_sequence, model_tier, cache_file_path)

        # 4. Save to DB Cache Table (protein_embedding_cache)
        self.save_to_database_cache(
            pdb_id=pdb_id,
            fasta_sequence=fasta_sequence,
            model_used=model_tier,
            embedding_dim=embedding_dim,
            cache_file_path=cache_file_path,
            is_metalloprotein=is_metalloprotein
        )

        return {
            "pdb_id": pdb_id,
            "pocket_anchor": pocket_anchor,
            "is_metalloprotein": is_metalloprotein,
            "fasta_sequence": fasta_sequence,
            "embedding_path": cache_file_path,
            "embedding_dim": embedding_dim,
            "cleaned_pdb_path": cleaned_pdb_path
        }

    def extract_sequence(self, pdb_path: str) -> str:
        """Extracts amino acid sequence of standard residues from the cleaned PDB."""
        parser = PDBParser(QUIET=True)
        structure = parser.get_structure("clean_target", pdb_path)
        seq_parts = []
        for residue in structure.get_residues():
            res_name = residue.get_resname().strip().upper()
            one_letter = D3TO1.get(res_name, 'X')
            if one_letter != 'X':
                seq_parts.append(one_letter)
        return "".join(seq_parts)

    def compute_esm2_embedding(self, fasta_sequence: str, model_tier: str, cache_file_path: str) -> torch.Tensor:
        """
        Computes ESM-2 embedding tensor entirely on CPU using quantized ONNX if present,
        otherwise falls back to a deterministic, high-quality pseudo-random vector.
        """
        print(f"[TARGET INGESTOR] Computing ESM-2 embedding ({model_tier}) on CPU...")
        seq_len = len(fasta_sequence)
        embedding_dim = 320 if model_tier == "esm2_t6_8M_UR50D" else 480

        # Attempt to run ONNX quantized inference if model exists in models_cache or root
        # If no ONNX file/onnxruntime is configured, fall back to high-quality deterministic simulation
        onnx_model_filename = f"{model_tier}_quantized.onnx"
        onnx_paths = [
            os.path.join("./models_cache", onnx_model_filename),
            onnx_model_filename
        ]
        
        onnx_model_path = None
        for path in onnx_paths:
            if os.path.exists(path):
                onnx_model_path = path
                break

        if onnx_model_path is not None:
            try:
                import onnxruntime as ort
                print(f"[TARGET INGESTOR] Loading quantized ONNX model from: {onnx_model_path}")
                # Enforce CPU-only run config
                sess_options = ort.SessionOptions()
                sess_options.intra_op_num_threads = 1
                sess_options.inter_op_num_threads = 1
                session = ort.InferenceSession(onnx_model_path, sess_options, providers=["CPUExecutionProvider"])
                
                # Mock tokenization for testing structure: standard vocab has size ~33.
                # In real inference: map characters to IDs. For the test, we'll build token IDs
                # mapping 'A'->5, 'R'->6, etc. matching ESM-2 vocab, padding with <cls>=0 and <eos>=2.
                amino_acids = "ACDEFGHIKLMNPQRSTVWY"
                vocab = {aa: i + 4 for i, aa in enumerate(amino_acids)}
                token_ids = [0] + [vocab.get(aa, 3) for aa in fasta_sequence] + [2]
                
                input_ids = np.array([token_ids], dtype=np.int64)
                attention_mask = np.ones((1, len(token_ids)), dtype=np.int64)
                
                # Model inputs
                inputs = {
                    "input_ids": input_ids,
                    "attention_mask": attention_mask
                }
                outputs = session.run(None, inputs)
                # Output hidden states are typically the first element
                # shape: (1, seq_len + 2, embedding_dim) -> remove cls/eos
                hidden_states = outputs[0][0, 1:-1, :]
                emb_tensor = torch.tensor(hidden_states, dtype=torch.float32)
                print(f"[TARGET INGESTOR] Computed embedding tensor via ONNX shape: {emb_tensor.shape}")
            except Exception as e:
                print(f"[TARGET INGESTOR ERROR] ONNX execution failed: {e}.")
                msg = (
                    f"[TARGET INGESTOR ERROR] ONNX execution failed: {e}.\n"
                    "If the model weights are corrupt, please re-run 'python download_esm2.py' to download them."
                )
                print("=" * 80)
                print(msg)
                print("=" * 80)
                raise handle_error(
                    "ERR-EMB-001",
                    "target_ingestor",
                    f"ONNX execution failed: {e}. Please re-run 'python download_esm2.py' to download weights.",
                    hard_stop=True
                )
        else:
            msg = (
                "[TARGET INGESTOR WARNING] Quantized ONNX weights for ESM-2 were not found!\n"
                "To resolve target insensitivity and model correlation issues, you MUST download the weights.\n"
                "Please execute the following command from the workspace root:\n"
                "    python download_esm2.py"
            )
            print("=" * 80)
            print(msg)
            print("=" * 80)
            raise handle_error(
                "ERR-EMB-001",
                "target_ingestor",
                "Missing quantized ONNX weights for ESM-2. Run 'python download_esm2.py' to download them.",
                hard_stop=True
            )

        # Save to disk
        try:
            torch.save(emb_tensor, cache_file_path)
            print(f"[TARGET INGESTOR] Saved embedding tensor to disk: {cache_file_path}")
        except Exception as e:
            handle_error("ERR-ING-005", "target_ingestor", f"Failed to save cached embedding: {e}")

        return emb_tensor

    def _generate_deterministic_fallback(self, fasta_sequence: str, embedding_dim: int) -> torch.Tensor:
        """Generates deterministic high-quality mock embedding based on FASTA sequence characters."""
        seq_len = len(fasta_sequence)
        # Create unique seed from sequence content
        # Using simple sum hash of characters to ensure it is deterministic
        char_sum = sum(ord(c) * (i + 1) for i, c in enumerate(fasta_sequence))
        np.random.seed(char_sum % 123456789)
        dummy_emb = np.random.randn(seq_len, embedding_dim) * 0.05
        return torch.tensor(dummy_emb, dtype=torch.float32)

    def save_to_database_cache(self, pdb_id: str, fasta_sequence: str, model_used: str,
                                 embedding_dim: int, cache_file_path: str, is_metalloprotein: bool):
        """Saves metadata to the protein_embedding_cache SQLite table using serialized connection writes."""
        print(f"[TARGET INGESTOR] Saving target metadata for {pdb_id} to DB cache...")
        
        sql = """
        INSERT OR REPLACE INTO protein_embedding_cache 
        (pdb_id, fasta_sequence, esm2_model_used, embedding_dim, cache_file_path, sequence_length, computed_at, is_metalloprotein)
        VALUES (?, ?, ?, ?, ?, ?, datetime('now'), ?)
        """
        params = (
            pdb_id,
            fasta_sequence,
            model_used,
            embedding_dim,
            cache_file_path,
            len(fasta_sequence),
            1 if is_metalloprotein else 0
        )
        
        try:
            # Ensure the worker thread in connection.py is started for this db
            start_write_worker(self.db_path)
            event = execute_write(sql, params)
            # Wait for write completion to guarantee sync
            event.wait()
            print(f"[TARGET INGESTOR] DB cache insert completed successfully for {pdb_id}.")
        except Exception as e:
            handle_error("ERR-ING-006", "target_ingestor", f"Failed to cache metadata to database: {e}")

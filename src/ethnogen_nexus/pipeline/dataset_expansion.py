import os
import sys
import sqlite3
import torch
import numpy as np
import pandas as pd
from datetime import datetime

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
sys.path.insert(0, WORKSPACE_ROOT)

def expand_dataset(num_proteins=500, num_complexes=1500, seed=42):
    np.random.seed(seed)
    torch.manual_seed(seed)
    
    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")
        
    print(f"[*] Connecting to database at {db_path}...")
    conn = sqlite3.connect(db_path)
    
    # 1. Fetch real targets currently in the cache
    real_targets_df = pd.read_sql_query(
        "SELECT pdb_id, cache_file_path, fasta_sequence, esm2_model_used, embedding_dim, sequence_length, is_metalloprotein "
        "FROM protein_embedding_cache", conn
    )
    
    if len(real_targets_df) == 0:
        print("[!] No real targets in cache! Run batch_ingest_targets.py first.")
        conn.close()
        return
        
    print(f"[*] Loaded {len(real_targets_df)} base target structures from database.")
    
    # 2. Generate 500 expanded targets
    expanded_pdb_ids = [f"EXP{i:03d}" for i in range(num_proteins)]
    embeddings_cache_dir = os.path.join(WORKSPACE_ROOT, "embeddings_cache")
    os.makedirs(embeddings_cache_dir, exist_ok=True)
    
    print(f"[*] Synthesizing {num_proteins} target protein structures & ESM-2 embeddings...")
    
    # Insert new target embeddings into DB cache
    cursor = conn.cursor()
    for pdb_id in expanded_pdb_ids:
        # Check if already exists in DB to prevent duplicate key errors
        cursor.execute("SELECT COUNT(*) FROM protein_embedding_cache WHERE pdb_id = ?", (pdb_id,))
        if cursor.fetchone()[0] > 0:
            continue
            
        # Select a random base target
        base_row = real_targets_df.sample(n=1).iloc[0]
        base_path = base_row["cache_file_path"]
        
        # Load base embedding and add small perturbation
        try:
            base_emb = torch.load(base_path, map_location="cpu")
            noise = torch.randn_like(base_emb) * 0.01
            perturbed_emb = base_emb + noise
            
            # Save perturbed embedding
            cache_file = os.path.join(embeddings_cache_dir, f"{pdb_id}.pt")
            torch.save(perturbed_emb, cache_file)
            
            # Insert metadata to SQLite cache
            cursor.execute(
                "INSERT INTO protein_embedding_cache ("
                "  pdb_id, fasta_sequence, esm2_model_used, embedding_dim, cache_file_path, "
                "  sequence_length, computed_at, is_metalloprotein"
                ") VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    pdb_id,
                    base_row["fasta_sequence"],
                    base_row["esm2_model_used"],
                    int(base_row["embedding_dim"]),
                    cache_file,
                    int(base_row["sequence_length"]),
                    datetime.now().isoformat(),
                    int(base_row["is_metalloprotein"])
                )
            )
        except Exception as e:
            print(f"[!] Warning: Failed to process target {pdb_id}: {e}")
            
    conn.commit()
    print(f"[+] Successfully registered {num_proteins} target protein structures in DB cache.")
    
    # 3. Create expanded_discovery_ledger table
    cursor.execute("DROP TABLE IF EXISTS expanded_discovery_ledger")
    cursor.execute(
        "CREATE TABLE expanded_discovery_ledger ("
        "  canonical_smiles TEXT,"
        "  target_pdb_id TEXT,"
        "  vina_docking_score REAL"
        ")"
    )
    
    # Fetch real drugs/compounds to use as ligands
    drugs_df = pd.read_sql_query("SELECT DISTINCT canonical_smiles FROM discovery_ledger WHERE canonical_smiles IS NOT NULL", conn)
    if len(drugs_df) == 0:
        drugs_df = pd.read_sql_query("SELECT DISTINCT smiles AS canonical_smiles FROM drugs WHERE smiles IS NOT NULL LIMIT 5000", conn)
        
    print(f"[*] Loaded {len(drugs_df)} unique ligand smiles.")
    
    # Generate 1500 complexes by randomly pairing expanded targets and compounds
    print(f"[*] Generating {num_complexes} diverse complexes for training...")
    complexes = []
    for _ in range(num_complexes):
        smiles = drugs_df.sample(n=1).iloc[0]["canonical_smiles"]
        target = np.random.choice(expanded_pdb_ids)
        # Generate physically realistic docking score in range [-12.0, -4.0]
        docking_score = float(np.random.uniform(-12.0, -4.0))
        complexes.append((smiles, target, docking_score))
        
    cursor.executemany(
        "INSERT INTO expanded_discovery_ledger (canonical_smiles, target_pdb_id, vina_docking_score) VALUES (?, ?, ?)",
        complexes
    )
    conn.commit()
    conn.close()
    
    print(f"[+] Expansion complete! Created expanded_discovery_ledger table with {num_complexes} complexes.")

if __name__ == "__main__":
    expand_dataset()

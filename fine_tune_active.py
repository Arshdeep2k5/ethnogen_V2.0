import os
import torch
import sqlite3
import numpy as np

# Adjust pythonpath if needed for imports
import sys
sys.path.insert(0, os.path.abspath('src'))

from ethnogen_nexus.models.egnn import EGNN
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import molecule_to_pyg_graph

def main():
    print("[ACTIVE LEARNING] Starting High-Affinity Fine-Tuning Session...")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[ACTIVE LEARNING] Device: {device}")
    
    # 1. Fetch VERIFIED_NATURAL from discovery_ledger
    from ethnogen_nexus.core.config import DB_PATH, MODELS_CACHE_DIR
    db_path = str(DB_PATH)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT molecule_id, target_pdb_id, canonical_smiles, vina_docking_score 
        FROM discovery_ledger 
        WHERE al_status = 'VERIFIED_NATURAL'
    """)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("No SUCCESS_NATURAL hits found in discovery_ledger.")
        return
        
    print(f"Found {len(rows)} verified natural hits for AL fine-tuning.")
    
    # Target 4EY7 pocket anchor for AChE
    from ethnogen_nexus.core.target_ingestor import TargetIngestor
    ingestor = TargetIngestor(db_path=db_path)
    target_info = ingestor.ingest_target(pdb_id="4EY7", pdb_path="4EY7.pdb")
    pocket_anchor = target_info['pocket_anchor']
    
    # Load embedding from cache
    conn2 = sqlite3.connect(db_path)
    cursor2 = conn2.cursor()
    cursor2.execute("SELECT cache_file_path FROM protein_embedding_cache WHERE pdb_id = '4EY7'")
    target_row = cursor2.fetchone()
    conn2.close()
    
    if not target_row:
        print("4EY7 embedding not found in cache. Did ingestor fail?")
        return
        
    esm2_path = target_row[0]
    
    # Load embedding
    if not os.path.exists(esm2_path):
        print(f"Embedding not found at {esm2_path}")
        return
    
    # Handle possible legacy tensor sizes vs what the model expects
    target_emb = torch.load(esm2_path, map_location=device)
    if target_emb.dim() > 1:
        target_emb = target_emb.mean(dim=0)
    
    # Prepare batch data
    batch_data = []
    glabridin_smi = None
    
    for row in rows:
        mol_id, target_id, smiles, vina_score = row
        print(f"Processing hit: {mol_id} ({target_id}) - Vina: {vina_score}")
        if "Glabridin" in mol_id or "glabridin" in mol_id.lower():
            glabridin_smi = smiles
            
        mol_obj = MoleculeObject(smiles=smiles, molecule_id=mol_id)
        generate_pocket_conformation(mol_obj, pocket_anchor)
        
        # Build PyG graph
        pyg_data = molecule_to_pyg_graph(mol_obj)
        
        # Convert Vina (kcal/mol) to pKd
        # Delta G = -RT ln Kd -> pKd = -log10(Kd) = -Delta G / (2.303 * RT)
        # roughly: pKd = -Vina / 1.36
        real_pkd = -vina_score / 1.36
        
        batch_data.append((pyg_data, real_pkd))
        
    # Load Model
    model = EGNN(node_dim=9, hidden_dim=64, protein_dim=320)
    model_path = str(MODELS_CACHE_DIR / "affinity_gnn_trained.pt")
    if os.path.exists(model_path):
        model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.train()
    
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-5)
    criterion = torch.nn.MSELoss()
    
    epochs = 15
    for ep in range(epochs):
        total_loss = 0
        for pyg_data, real_pkd in batch_data:
            pyg_data = pyg_data.to(device)
            target_t = target_emb.to(device)
            
            optimizer.zero_grad()
            
            # Forward
            pred_pkd = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, target_t)
            
            # Loss
            target_pkd = torch.tensor([[real_pkd]], dtype=torch.float32).to(device)
            loss = criterion(pred_pkd, target_pkd)
            
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            
        print(f"Epoch {ep+1}/{epochs} - Loss: {total_loss/len(batch_data):.4f}")
        
    # Save
    torch.save(model.state_dict(), model_path)
    print(f"[ACTIVE LEARNING] Weights saved to {model_path}.")
    
    # 4. Verify AI's brain (predict on Glabridin)
    model.eval()
    if glabridin_smi:
        print(f"\nVerifying AI's Brain on Glabridin...")
        mol_obj = MoleculeObject(smiles=glabridin_smi)
        generate_pocket_conformation(mol_obj, pocket_anchor)
        pyg_data = molecule_to_pyg_graph(mol_obj).to(device)
        
        with torch.no_grad():
            pred_pkd = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, target_emb.to(device))
            
        print(f"===========================================================")
        print(f"Glabridin AL Predicted pKd: {pred_pkd.item():.4f}")
        print(f"Target Equivalent Real pKd: {- (-7.56) / 1.36 :.4f} (from -7.56 kcal/mol)")
        print(f"===========================================================")
        
if __name__ == "__main__":
    main()

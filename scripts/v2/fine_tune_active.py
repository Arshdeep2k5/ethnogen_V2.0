import os
import torch
import sqlite3
import numpy as np

# Adjust pythonpath if needed for imports
import sys
sys.path.insert(0, os.path.abspath('src'))

from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import molecule_to_pyg_graph, fetch_protein_pocket_3d

def main():
    import argparse
    from pathlib import Path
    from ethnogen_nexus.core.config import MODELS_CACHE_DIR as _MCD
    parser = argparse.ArgumentParser(description="Active-learning fine-tuning of StableEGNN.")
    parser.add_argument("--output", default=None, help="Output path (default: models_cache/stable_egnn_v2_candidate.pt)")
    parser.add_argument("--overwrite-checkpoint", action="store_true",
                        help="Allow overwriting an existing models_cache/stable_egnn_v2.pt")
    args = parser.parse_args()
    out_path = Path(args.output) if args.output else Path(_MCD) / "stable_egnn_v2_candidate.pt"
    if out_path.name == "stable_egnn_v2.pt" and out_path.exists() and not args.overwrite_checkpoint:
        raise SystemExit(f"Refusing to overwrite existing {out_path}. Pass --overwrite-checkpoint to allow this.")

    print("[ACTIVE LEARNING] Starting High-Affinity Fine-Tuning Session...")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[ACTIVE LEARNING] Device: {device}")
    
    # 1. Fetch VERIFIED_NATURAL, VERIFIED, and RELEASED from discovery_ledger
    from ethnogen_nexus.core.config import DB_PATH, MODELS_CACHE_DIR
    db_path = str(DB_PATH)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT molecule_id, target_pdb_id, canonical_smiles, vina_docking_score 
        FROM discovery_ledger 
        WHERE al_status IN ('VERIFIED_NATURAL', 'VERIFIED', 'RELEASED')
    """)
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("No verified or released active learning hits found in discovery_ledger.")
        return
        
    print(f"Found {len(rows)} verified/released hits for AL fine-tuning.")
    
    from ethnogen_nexus.core.target_ingestor import TargetIngestor
    ingestor = TargetIngestor(db_path=db_path)
    
    # Dynamic target information mapping (caching to avoid duplicate DB/file operations)
    target_cache = {}
    from ethnogen_nexus.core.config import resolve_target_pdb
    def get_target_info(pdb_id: str):
        pdb_id = pdb_id.strip().upper()
        if pdb_id not in target_cache:
            pdb_path = resolve_target_pdb(f"{pdb_id}.pdb")
            if not os.path.exists(pdb_path):
                pdb_path = resolve_target_pdb(f"{pdb_id.lower()}.pdb")
            
            # Ingest to ensure chain isolation and cache database record creation
            t_info = ingestor.ingest_target(pdb_id=pdb_id, pdb_path=pdb_path)
            
            target_cache[pdb_id] = {
                "pocket_anchor": t_info["pocket_anchor"]
            }
        return target_cache[pdb_id]
    
    # Prepare batch data
    batch_data = []
    glabridin_smi = None
    
    for row in rows:
        mol_id, target_id, smiles, vina_score = row
        print(f"Processing hit: {mol_id} ({target_id}) - Vina: {vina_score}")
        if "Glabridin" in mol_id or "glabridin" in mol_id.lower():
            glabridin_smi = smiles
            
        try:
            t_info = get_target_info(target_id)
            pocket_anchor = t_info["pocket_anchor"]
        except Exception as e:
            print(f"      [WARN] Skipping hit {mol_id} due to target fetch error: {e}")
            continue
            
        mol_obj = MoleculeObject(smiles=smiles, molecule_id=mol_id)
        generate_pocket_conformation(mol_obj, pocket_anchor)
        
        # Build PyG graph
        pyg_data = molecule_to_pyg_graph(mol_obj)
        
        try:
            pos_protein, x_protein = fetch_protein_pocket_3d(target_id, db_path, mol_obj)
        except Exception as e:
            print(f"      [WARN] Skipping hit {mol_id} due to 3D pocket extraction error: {e}")
            continue
            
        # Convert Vina (kcal/mol) to pKd
        real_pkd = -vina_score / 1.3633
        
        batch_data.append((pyg_data, x_protein, pos_protein, real_pkd))
        
    # Load Model
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked")
    initial_model_path = str(MODELS_CACHE_DIR / "stable_egnn_v2.pt")
    model_path = str(out_path)
    if os.path.exists(initial_model_path):
        model.load_state_dict(torch.load(initial_model_path, map_location=device))
    elif os.path.exists(model_path):
        model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.train()
    
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-4)
    criterion = torch.nn.MSELoss()
    
    epochs = 40
    for ep in range(epochs):
        total_loss = 0
        for pyg_data, x_protein, pos_protein, real_pkd in batch_data:
            pyg_data = pyg_data.to(device)
            x_prot = x_protein.to(device)
            pos_prot = pos_protein.to(device)
            
            optimizer.zero_grad()
            
            # Forward (using true 3D pocket)
            out = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, x_prot, pos_prot)
            pred_pkd = out[0] if isinstance(out, tuple) else out
            
            # Loss
            target_pkd = torch.tensor([real_pkd], dtype=torch.float32).to(device)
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
        try:
            t_info = get_target_info("4EY7")
            pocket_anchor = t_info["pocket_anchor"]
            
            mol_obj = MoleculeObject(smiles=glabridin_smi)
            generate_pocket_conformation(mol_obj, pocket_anchor)
            pyg_data = molecule_to_pyg_graph(mol_obj).to(device)
            
            pos_protein, x_protein = fetch_protein_pocket_3d("4EY7", db_path, mol_obj)
            pos_protein = pos_protein.to(device)
            x_protein = x_protein.to(device)
            
            with torch.no_grad():
                out = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, x_protein, pos_protein)
                pred_pkd = out[0] if isinstance(out, tuple) else out
                
            print(f"===========================================================")
            print(f"Glabridin AL Predicted pKd: {pred_pkd.item():.4f}")
            print(f"Target Equivalent Real pKd: {- (-7.56) / 1.3633 :.4f} (from -7.56 kcal/mol)")
            print(f"===========================================================")
        except Exception as e:
            print(f"Failed to verify Glabridin: {e}")
        
if __name__ == "__main__":
    main()

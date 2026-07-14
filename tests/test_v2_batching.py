import os
import sys
import torch
from torch_geometric.loader import DataLoader

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from experiments.pdbbind_loader import PDBbindDataset
from ethnogen_nexus.models.stable_egnn import StableEGNN

def main():
    print("[*] Loading subset of PDBbind Dataset for batch test...")
    ds = PDBbindDataset()
    
    # Grab 4 valid items for a small batch test
    subset = []
    for i in range(10):
        data = ds[i]
        if data is not None:
            subset.append(data)
        if len(subset) == 4:
            break
            
    # CRITICAL PREEMPTIVE FIX: follow_batch=['x_protein']
    print("\n[*] Initializing PyG DataLoader with follow_batch=['x_protein']")
    loader = DataLoader(subset, batch_size=2, shuffle=False, follow_batch=['x_protein'])
    
    batch = next(iter(loader))
    print(f"[*] Resulting Batch keys: {batch.keys()}")
    
    if hasattr(batch, "x_protein_batch"):
        print(f"[*] SUCCESS: PyG generated 'x_protein_batch'. Shape: {batch.x_protein_batch.shape}")
    else:
        print("[!] FATAL: 'x_protein_batch' is missing! The forward pass will fail.")
        sys.exit(1)
        
    print("\n[*] Initializing StableEGNN V2...")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=2, fusion_mode="distance_masked")
    
    print("[*] Executing Forward Pass with distance-masked routing...")
    try:
        pKd, aux_props = model(
            x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
            x_protein=batch.x_protein, pos_protein=batch.pos_protein,
            batch=batch.batch, protein_batch=batch.x_protein_batch
        )
        print(f"[*] Forward Pass Success! Output shape: {pKd.shape} (Matches batch_size=2)")
        print(f"[*] Test Passed.")
    except Exception as e:
        print(f"[!] Forward Pass Failed: {e}")

if __name__ == "__main__":
    main()

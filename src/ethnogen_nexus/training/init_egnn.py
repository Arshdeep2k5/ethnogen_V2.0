import torch
import os
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.core.config import MODELS_CACHE_DIR

def init_new_egnn():
    print("Initializing structurally correct StableEGNN (9-dim protein features)...")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked")
    
    os.makedirs(MODELS_CACHE_DIR, exist_ok=True)
    out_path = MODELS_CACHE_DIR / "stable_egnn_v2.pt"
    
    torch.save(model.state_dict(), out_path)
    print(f"Saved initialized weights to {out_path}")

if __name__ == "__main__":
    init_new_egnn()

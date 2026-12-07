import os
import sys
import torch

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.models.stable_egnn import StableEGNN
from torch_geometric.data import Data

def test_stage_6_forward_pass():
    print("Testing StableEGNN Forward Pass with mock tensors...")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked")
    model.eval()
    
    # Mock Ligand (Graph)
    num_atoms = 10
    x = torch.randn((num_atoms, 9))
    pos = torch.randn((num_atoms, 3))
    edge_index = torch.randint(0, num_atoms, (2, 14))
    
    # Mock Protein Pocket (Point Cloud)
    # NOTE: StableEGNN uses 9-dim hand-crafted proxy atom features for the pocket,
    # NOT 320-dim ESM-2 embeddings. The protein_node_encoder is Linear(node_dim=9, hidden_dim).
    num_residues = 30
    x_protein = torch.randn((num_residues, 9))
    pos_protein = torch.randn((num_residues, 3))
    
    with torch.no_grad():
        out = model(x, pos, edge_index, x_protein, pos_protein)
        pKd = out[0] if isinstance(out, tuple) else out
        
    print(f"  [OK] Forward pass successful. Output pKd shape: {pKd.shape}")
    assert pKd.shape == (1, 1) or pKd.dim() <= 1, "Unexpected pKd shape"
    print("test_stage_6_forward_pass passed.\n")

if __name__ == "__main__":
    test_stage_6_forward_pass()

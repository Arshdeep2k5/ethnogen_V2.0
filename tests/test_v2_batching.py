import os
import sys
import pytest
import torch
from torch_geometric.loader import DataLoader

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from experiments.pdbbind_loader import PDBbindDataset
from ethnogen_nexus.models.stable_egnn import StableEGNN


def _resolve_pdbbind_root():
    candidates = [
        "D:/Ethnogen_V2/data/pdbbind_v2020",
        "D:/Ethnogen_V2/data/data_backup/pdbbind_v2020",
        "D:/Ethnogen_V2/data/data_backup/data/pdbbind_v2020",
    ]
    for root in candidates:
        if os.path.exists(os.path.join(root, "index", "INDEX_refined_data.2020")) and os.path.exists(
            os.path.join(root, "refined-set")
        ):
            return root
    return None


def test_v2_batching():
    pdbbind_root = _resolve_pdbbind_root()
    if pdbbind_root is None:
        pytest.skip("PDBbind v2020 refined-set index not found locally")

    print(f"[*] Loading subset of PDBbind Dataset from {pdbbind_root} for batch test...")
    ds = PDBbindDataset(root_dir=pdbbind_root)

    # Grab 4 valid items for a small batch test
    subset = []
    for i in range(10):
        data = ds[i]
        if data is not None:
            subset.append(data)
        if len(subset) == 4:
            break

    assert len(subset) >= 2, "Insufficient valid PDBbind items for batch test"

    # CRITICAL PREEMPTIVE FIX: follow_batch=['x_protein']
    print("\n[*] Initializing PyG DataLoader with follow_batch=['x_protein']")
    loader = DataLoader(subset, batch_size=2, shuffle=False, follow_batch=["x_protein"])

    batch = next(iter(loader))
    print(f"[*] Resulting Batch keys: {batch.keys()}")
    assert hasattr(batch, "x_protein_batch"), "'x_protein_batch' is missing from PyG batch"
    print(f"[*] SUCCESS: PyG generated 'x_protein_batch'. Shape: {batch.x_protein_batch.shape}")

    print("\n[*] Initializing StableEGNN V2...")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=2, fusion_mode="distance_masked")

    print("[*] Executing Forward Pass with distance-masked routing...")
    out = model(
        x=batch.x,
        pos=batch.pos,
        edge_index=batch.edge_index,
        x_protein=batch.x_protein,
        pos_protein=batch.pos_protein,
        batch=batch.batch,
        protein_batch=batch.x_protein_batch,
    )
    pKd = out[0] if isinstance(out, tuple) else out
    assert pKd.shape == (2,), f"Expected pKd shape (2,), got {pKd.shape}"
    print(f"[*] Forward Pass Success! Output shape: {pKd.shape} (Matches batch_size=2)")
    print("[*] Test Passed.")


if __name__ == "__main__":
    test_v2_batching()

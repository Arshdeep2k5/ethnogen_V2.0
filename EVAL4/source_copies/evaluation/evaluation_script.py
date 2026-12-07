import os
import sys
import json
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr
from torch_geometric.loader import DataLoader

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from experiments.pdbbind_loader import PDBbindDataset
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.splits.protein_scaffold import protein_scaffold_split

def train_eval_model(model, name, train_loader, val_loader, test_loader, device, epochs=15):
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-5)
    criterion = nn.MSELoss()
    
    for epoch in range(1, epochs + 1):
        model.train()
        epoch_loss = 0.0
        for i, batch in enumerate(train_loader):
            batch = batch.to(device)
            optimizer.zero_grad()
            
            # V2 Physics-Aware Forward Pass
            pred, _ = model(
                x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
                x_protein=batch.x_protein, pos_protein=batch.pos_protein,
                batch=batch.batch, protein_batch=batch.x_protein_batch
            )
            
            loss = criterion(pred, batch.y.squeeze(-1))
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()
            
            if i % 25 == 0:
                print(f"  [{epoch}/{epochs}] Batch {i}/{len(train_loader)} Loss: {loss.item():.4f}")
                
        print(f"[*] Epoch {epoch} complete. Avg Train Loss: {epoch_loss/len(train_loader):.4f}")
            
    # Evaluation
    def eval_dataset(loader, split_name):
        model.eval()
        preds, trues = [], []
        with torch.no_grad():
            for batch in loader:
                batch = batch.to(device)
                pred, _ = model(
                    x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
                    x_protein=batch.x_protein, pos_protein=batch.pos_protein,
                    batch=batch.batch, protein_batch=batch.x_protein_batch
                )
                preds.extend(pred.cpu().numpy())
                trues.extend(batch.y.squeeze(-1).cpu().numpy())
                
        preds, trues = np.array(preds), np.array(trues)
        mae = np.mean(np.abs(trues - preds))
        std_p = np.std(preds)
        pear = pearsonr(trues, preds)[0] if std_p > 0 and len(trues) > 1 else 0.0
        if np.isnan(pear):
            pear = 0.0
        print(f"[*] {split_name} Evaluation: MAE={mae:.4f}, r={pear:.4f}")
        return float(mae), float(std_p), float(pear)

    print("\n[*] Running final evaluation across all splits...")
    train_mae, train_std, train_r = eval_dataset(train_loader, "Train")
    val_mae, val_std, val_r = eval_dataset(val_loader, "Val")
    test_mae, test_std, test_r = eval_dataset(test_loader, "Test")
    
    return {
        "train": {"mae": train_mae, "std": train_std, "r": train_r},
        "val": {"mae": val_mae, "std": val_std, "r": val_r},
        "test": {"mae": test_mae, "std": test_std, "r": test_r}
    }

def main():
    exp_dir = os.path.join(WORKSPACE_ROOT, "experiments", "PDBbind_DoubleHeldOut_V2")
    os.makedirs(exp_dir, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Starting Phase 4 Training on device: {device}")
    
    print("[*] Loading PDBbind Dataset...")
    dataset = PDBbindDataset()
    
    print("[*] Loading extracted SMILES metadata for mathematical splitting...")
    csv_path = os.path.join(dataset.root_dir, "pdbbind_metadata.csv")
    df = pd.read_csv(csv_path)
    
    print("[*] Executing Double Held-Out Split (protein_scaffold_split)...")
    train_df, val_df, test_df = protein_scaffold_split(df, smiles_col="canonical_smiles", protein_col="target_pdb_id")
    
    # Map pdb_id to dataset index for efficient retrieval
    pdb_to_idx = {entry["pdb_id"]: i for i, entry in enumerate(dataset.entries)}
    
    def get_subset(split_df):
        indices = []
        for pid in split_df["target_pdb_id"]:
            idx = pdb_to_idx.get(pid)
            if idx is not None:
                data = dataset[idx]
                if data is not None:
                    indices.append(data)
        return indices
        
    train_set = get_subset(train_df)
    val_set = get_subset(val_df)
    test_set = get_subset(test_df)
    
    print(f"[*] Split sizes: Train={len(train_set)}, Val={len(val_set)}, Test={len(test_set)}")
    
    # V2 Fix: PyG custom follow_batch to prevent node corruption across physical coordinate sets
    train_loader = DataLoader(train_set, batch_size=32, shuffle=True, follow_batch=['x_protein'])
    val_loader = DataLoader(val_set, batch_size=32, shuffle=False, follow_batch=['x_protein'])
    test_loader = DataLoader(test_set, batch_size=32, shuffle=False, follow_batch=['x_protein'])
    
    print("[*] Initializing physics-aware StableEGNN...")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked").to(device)
    
    print("[*] Commencing Training Loop (15 epochs)...")
    results = train_eval_model(model, "StableEGNN_V2", train_loader, val_loader, test_loader, device, epochs=15)
    
    print("\n[*] Saving checkpoint...")
    torch.save(model.state_dict(), os.path.join(exp_dir, "stable_egnn_v2_checkpoint.pt"))
    
    with open(os.path.join(exp_dir, "metrics.json"), "w") as f:
        json.dump(results, f, indent=4)
        
    print("[*] Generating performance plots...")
    names = ["Train", "Val", "Test"]
    maes = [results["train"]["mae"], results["val"]["mae"], results["test"]["mae"]]
    rs = [results["train"]["r"], results["val"]["r"], results["test"]["r"]]
    
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.bar(names, maes, color='tab:red', alpha=0.6, width=0.4)
    ax1.set_ylabel('Mean Absolute Error (Lower is better)', color='tab:red')
    
    ax2 = ax1.twinx()
    ax2.plot(names, rs, color='tab:blue', marker='o', linewidth=2)
    ax2.set_ylabel('Pearson r (Higher is better)', color='tab:blue')
    
    plt.title('V2 Distance-Masked Attention (Double Held-Out Split)')
    fig.tight_layout()
    plt.savefig(os.path.join(exp_dir, "performance.png"))
    plt.close()
    
    print("[*] Phase 4 complete! Final Test Metrics on Unseen Targets & Unseen Scaffolds:")
    print(f"    Test MAE: {results['test']['mae']:.4f}")
    print(f"    Test r:   {results['test']['r']:.4f}")

if __name__ == "__main__":
    main()

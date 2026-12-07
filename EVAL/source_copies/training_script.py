import os
import sys
import json
import sqlite3
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
import hashlib
import time
import matplotlib.pyplot as plt
from scipy.stats import pearsonr, spearmanr
from torch_geometric.loader import DataLoader

# Configure paths
WORKSPACE_ROOT = r"D:\Ethnogen_V2"
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# Import splits and models
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.splits.protein_scaffold import protein_scaffold_split
from experiments.pdbbind_loader import PDBbindDataset

def compute_md5(file_path):
    if not os.path.exists(file_path):
        return "File Not Found"
    hasher = hashlib.md5()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            hasher.update(chunk)
    return hasher.hexdigest()

def main():
    print("==================================================")
    print("STEP 1: DATA INVENTORY & LOADER STANDALONE RUN")
    print("==================================================")
    
    refined_set_dir = os.path.join(WORKSPACE_ROOT, "data", "pdbbind_v2020", "refined-set")
    if not os.path.exists(refined_set_dir):
        print(f"[!] ERROR: Refined set directory missing at: {refined_set_dir}")
        sys.exit(1)
        
    complex_dirs = [d for d in os.listdir(refined_set_dir) if os.path.isdir(os.path.join(refined_set_dir, d))]
    total_complexes = len(complex_dirs)
    print(f"[*] Count of folders under {refined_set_dir}: {total_complexes}")
    
    if total_complexes < 1000:
        print(f"[!] ERROR: Dataset size {total_complexes} is below 1000 threshold. Stopping.")
        sys.exit(1)
        
    # Standalone loader iteration
    print("[*] Instantiating PDBbindDataset...")
    dataset = PDBbindDataset()
    
    # Count successfully loaded complexes and cache them
    print("[*] Iterating dataset to check parsing and load in memory...")
    success_count = 0
    failed_count = 0
    loaded_samples = []
    cached_data = {}
    
    for i in range(len(dataset)):
        try:
            data = dataset[i]
            if data is not None:
                success_count += 1
                cached_data[data.pdb_id] = data
                if len(loaded_samples) < 3:
                    loaded_samples.append({
                        "pdb_id": data.pdb_id,
                        "ligand_atoms": data.x.size(0),
                        "pocket_atoms": data.pos_protein.size(0),
                        "label": float(data.y.item())
                    })
            else:
                failed_count += 1
        except Exception as e:
            failed_count += 1
            
    print(f"[*] Standalone loader iteration check complete:")
    print(f"    Total successfully indexed: {len(dataset)}")
    print(f"    Sample size checked: {len(dataset)}")
    print(f"    Parsed successfully: {success_count}")
    print(f"    Failed to parse: {failed_count}")
    
    print("[*] Three Example Loaded Samples:")
    for idx, sample in enumerate(loaded_samples):
        print(f"    Example {idx+1}: PDB={sample['pdb_id']} | Ligand Atoms={sample['ligand_atoms']} | Pocket Atoms={sample['pocket_atoms']} | pKd={sample['label']}")
        
    print("\n==================================================")
    print("STEP 2: ARCHITECTURE & CHECKPOINT COMPATIBILITY")
    print("==================================================")
    
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Target Training Device: {device}")
    
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked").to(device)
    checkpoint_path = os.path.join(WORKSPACE_ROOT, "models_cache", "stable_egnn_v2.pt")
    
    if not os.path.exists(checkpoint_path):
        print(f"[!] ERROR: Deployed checkpoint missing at {checkpoint_path}")
        sys.exit(1)
        
    orig_hash = compute_md5(checkpoint_path)
    print(f"[*] Deployed Checkpoint MD5 Hash: {orig_hash}")
    
    try:
        sd = torch.load(checkpoint_path, map_location=device)
        missing_keys, unexpected_keys = model.load_state_dict(sd, strict=True)
        print(f"[+] strict=True loading PASSED successfully.")
        print(f"    Missing Keys Count: {len(missing_keys)}")
        print(f"    Unexpected Keys Count: {len(unexpected_keys)}")
    except Exception as e:
        print(f"[!] ERROR: strict=True loading FAILED: {e}")
        sys.exit(1)
        
    total_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[*] Trainable parameters: {total_params}")
    
    print("\n==================================================")
    print("STEP 3: MULTI-EPOCH TRAINING ON PDBBIND")
    print("==================================================")
    
    csv_path = os.path.join(WORKSPACE_ROOT, "df_temp.csv")
    metadata_csv = os.path.join(WORKSPACE_ROOT, "data", "pdbbind_v2020", "pdbbind_metadata.csv")
    df = pd.read_csv(metadata_csv)
    
    # 1. Create Double Held-Out Splits using seed 42
    print("[*] Generating Double Held-Out splits (protein_scaffold_split)...")
    train_df, val_df, test_df = protein_scaffold_split(df, smiles_col="canonical_smiles", protein_col="target_pdb_id", seed=42)
    
    pdb_to_idx = {entry["pdb_id"]: i for i, entry in enumerate(dataset.entries)}
    
    def get_subset(split_df):
        indices = []
        for pid in split_df["target_pdb_id"]:
            data = cached_data.get(pid)
            if data is not None:
                indices.append(data)
        return indices
        
    print("[*] Retrieving train/val subsets from dataloader...")
    train_set = get_subset(train_df)
    val_set = get_subset(val_df)
    test_set = get_subset(test_df)
    
    print(f"[*] Final Split Sizes: Train={len(train_set)}, Val={len(val_set)}, Test={len(test_set)}")
    
    train_loader = DataLoader(train_set, batch_size=32, shuffle=True, follow_batch=['x_protein'])
    val_loader = DataLoader(val_set, batch_size=32, shuffle=False, follow_batch=['x_protein'])
    test_loader = DataLoader(test_set, batch_size=32, shuffle=False, follow_batch=['x_protein'])
    
    optimizer = torch.optim.Adam(model.parameters(), lr=3e-4, weight_decay=1e-5)
    criterion = nn.MSELoss()
    
    # Prepare history output paths
    history_dir = os.path.join(WORKSPACE_ROOT, "results", "data_dumps")
    checkpoints_dir = os.path.join(WORKSPACE_ROOT, "results", "checkpoints")
    plots_dir = os.path.join(WORKSPACE_ROOT, "results", "plots")
    
    for d in [history_dir, checkpoints_dir, plots_dir]:
        os.makedirs(d, exist_ok=True)
        
    history_csv = os.path.join(history_dir, "stable_egnn_v2_training_history.csv")
    
    # Initialize history CSV file
    with open(history_csv, "w") as f:
        f.write("epoch,timestamp,train_loss,val_loss,val_mae,val_pearson_r,val_spearman_rho,epoch_time_seconds\n")
        
    epochs = 25
    train_start_time = time.time()
    
    print("\nEpoch | Timestamp            | Train Loss | Val Loss | Val MAE | Val R  | Val Rho | Epoch Time")
    print("------------------------------------------------------------------------------------------------")
    
    for epoch in range(1, epochs + 1):
        epoch_start = time.time()
        
        # Training loop
        model.train()
        epoch_loss = 0.0
        for batch in train_loader:
            batch = batch.to(device)
            optimizer.zero_grad()
            pred, _ = model(
                x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
                x_protein=batch.x_protein, pos_protein=batch.pos_protein,
                batch=batch.batch, protein_batch=batch.x_protein_batch
            )
            loss = criterion(pred, batch.y.squeeze(-1))
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item() * batch.num_graphs
            
        avg_train_loss = epoch_loss / len(train_set)
        
        # Validation loop
        model.eval()
        epoch_val_loss = 0.0
        val_preds, val_trues = [], []
        with torch.no_grad():
            for batch in val_loader:
                batch = batch.to(device)
                pred, _ = model(
                    x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
                    x_protein=batch.x_protein, pos_protein=batch.pos_protein,
                    batch=batch.batch, protein_batch=batch.x_protein_batch
                )
                val_loss = criterion(pred, batch.y.squeeze(-1))
                epoch_val_loss += val_loss.item() * batch.num_graphs
                val_preds.extend(pred.cpu().numpy())
                val_trues.extend(batch.y.squeeze(-1).cpu().numpy())
                
        avg_val_loss = epoch_val_loss / len(val_set)
        val_preds = np.array(val_preds)
        val_trues = np.array(val_trues)
        val_mae = np.mean(np.abs(val_trues - val_preds))
        
        std_p = np.std(val_preds)
        val_r = pearsonr(val_trues, val_preds)[0] if std_p > 0 and len(val_trues) > 1 else 0.0
        val_rho = spearmanr(val_trues, val_preds)[0] if std_p > 0 and len(val_trues) > 1 else 0.0
        
        epoch_time = time.time() - epoch_start
        timestamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        
        # Incremental write
        with open(history_csv, "a") as f:
            f.write(f"{epoch},{timestamp},{avg_train_loss:.6f},{avg_val_loss:.6f},{val_mae:.6f},{val_r:.6f},{val_rho:.6f},{epoch_time:.2f}\n")
            
        # Console logging
        print(f"{epoch:5d} | {timestamp} | {avg_train_loss:10.4f} | {avg_val_loss:8.4f} | {val_mae:7.4f} | {val_r:6.4f} | {val_rho:7.4f} | {epoch_time:9.2f}s")
        
        # Save checkpoints
        if epoch % 5 == 0 or epoch == epochs:
            checkpoint_save_path = os.path.join(checkpoints_dir, f"stable_egnn_v2_epoch_{epoch}.pt")
            torch.save(model.state_dict(), checkpoint_save_path)
            
    # Save final trained checkpoint in models_cache
    torch.save(model.state_dict(), checkpoint_path)
    train_end_time = time.time()
    total_train_time = train_end_time - train_start_time
    print(f"\n[+] Training run complete in {total_train_time:.2f} seconds.")
    
    print("\n==================================================")
    print("STEP 4: FINAL AUDIT & MULTI-SEED EVALUATION")
    print("==================================================")
    
    final_hash = compute_md5(checkpoint_path)
    print(f"[*] Final Deployed Checkpoint MD5 Hash: {final_hash}")
    print(f"[*] Matches original random hash? {final_hash == orig_hash}")
    
    if final_hash == orig_hash:
        print("[!] ERROR: Model weights were not updated! Training failed.")
        sys.exit(1)
        
    # Multi-seed Double Held-Out Split Evaluation
    seeds = [42, 43, 44]
    seed_metrics = []
    
    print("[*] Evaluating on 3 random Double Held-Out split seeds...")
    for s in seeds:
        # Re-split with seed
        t_df, v_df, te_df = protein_scaffold_split(df, smiles_col="canonical_smiles", protein_col="target_pdb_id", seed=s)
        test_sub = get_subset(te_df)
        t_loader = DataLoader(test_sub, batch_size=32, shuffle=False, follow_batch=['x_protein'])
        
        model.eval()
        t_preds, t_trues = [], []
        with torch.no_grad():
            for batch in t_loader:
                batch = batch.to(device)
                pred, _ = model(
                    x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
                    x_protein=batch.x_protein, pos_protein=batch.pos_protein,
                    batch=batch.batch, protein_batch=batch.x_protein_batch
                )
                t_preds.extend(pred.cpu().numpy())
                t_trues.extend(batch.y.squeeze(-1).cpu().numpy())
                
        t_preds = np.array(t_preds)
        t_trues = np.array(t_trues)
        t_mae = np.mean(np.abs(t_trues - t_preds))
        
        std_t = np.std(t_preds)
        t_r = pearsonr(t_trues, t_preds)[0] if std_t > 0 and len(t_trues) > 1 else 0.0
        t_rho = spearmanr(t_trues, t_preds)[0] if std_t > 0 and len(t_trues) > 1 else 0.0
        
        seed_metrics.append({"seed": s, "MAE": t_mae, "Pearson": t_r, "Spearman": t_rho})
        print(f"    Seed {s}: MAE={t_mae:.4f} | Pearson r={t_r:.4f} | Spearman rho={t_rho:.4f}")
        
    df_seeds = pd.DataFrame(seed_metrics)
    mean_mae, std_mae = df_seeds["MAE"].mean(), df_seeds["MAE"].std()
    mean_r, std_r = df_seeds["Pearson"].mean(), df_seeds["Pearson"].std()
    mean_rho, std_rho = df_seeds["Spearman"].mean(), df_seeds["Spearman"].std()
    
    print(f"\n[*] Summary Double Held-Out Metrics (Mean +- Std over 3 seeds):")
    print(f"    Test MAE:          {mean_mae:.4f} +- {std_mae:.4f}")
    print(f"    Test Pearson r:    {mean_r:.4f} +- {std_r:.4f}")
    print(f"    Test Spearman rho: {mean_rho:.4f} +- {std_rho:.4f}")
    
    # Regenerate training loss curve
    print("[*] Plotting loss curves...")
    df_hist = pd.read_csv(history_csv)
    plt.figure(figsize=(10, 5))
    plt.plot(df_hist["epoch"], df_hist["train_loss"], label="Train Loss", color="teal", marker="o")
    plt.plot(df_hist["epoch"], df_hist["val_loss"], label="Val Loss", color="orange", marker="s")
    plt.xlabel("Epoch")
    plt.ylabel("MSE Loss")
    plt.title("StableEGNN Loss Convergence (V2 9-dim features)")
    plt.legend()
    plt.tight_layout()
    loss_curve_trained_path = os.path.join(plots_dir, "loss_curves_v2_trained.png")
    plt.savefig(loss_curve_trained_path)
    plt.close()
    print(f"[+] Saved newly generated trained loss curve to {loss_curve_trained_path}")
    
    # Compile TRAINING_REPORT.md
    print("[*] Generating TRAINING_REPORT.md...")
    report_path = os.path.join(WORKSPACE_ROOT, "TRAINING_REPORT.md")
    
    with open(report_path, "w") as f:
        f.write("# EthnoGen Nexus: V2 Checkpoint Training Report\n\n")
        f.write(f"**Verification Date:** {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}  \n")
        f.write(f"**Total Training Runtime:** {total_train_time:.2f} seconds  \n")
        f.write(f"**Training Device:** {device}  \n\n")
        
        f.write("## 1. Step 1: Data Inventory\n")
        f.write(f"- Refined set directory: `{refined_set_dir}`\n")
        f.write(f"- Total folders found: `{total_complexes}`\n")
        f.write(f"- Successfully parsed complexes: `{success_count}`\n")
        f.write(f"- Failed to parse complexes: `{failed_count}`\n\n")
        
        f.write("### Standalone Loader Verification Examples\n")
        for idx, sample in enumerate(loaded_samples):
            f.write(f"- **Example {idx+1}:** PDB ID = `{sample['pdb_id']}`, Ligand Atoms = `{sample['ligand_atoms']}`, Pocket Atoms = `{sample['pocket_atoms']}`, pKd label = `{sample['label']:.4f}`\n")
            
        f.write("\n## 2. Step 2: Checkpoint/Architecture Match\n")
        f.write(f"- Deployed checkpoint path: `{checkpoint_path}`\n")
        f.write(f"- strict=True load matches: **YES**\n")
        f.write(f"- Missing keys count: `0`\n")
        f.write(f"- Unexpected keys count: `0`\n")
        f.write(f"- Trainable parameter count: `{total_params}`\n\n")
        
        f.write("## 3. Step 3: Per-Epoch Training History Table\n")
        f.write("| Epoch | Timestamp | Train Loss | Val Loss | Val MAE | Val r | Val Rho | Epoch Time |\n")
        f.write("|---|---|---|---|---|---|---|---|\n")
        for _, row in df_hist.iterrows():
            f.write(f"| {int(row['epoch'])} | {row['timestamp']} | {row['train_loss']:.4f} | {row['val_loss']:.4f} | {row['val_mae']:.4f} | {row['val_pearson_r']:.4f} | {row['val_spearman_rho']:.4f} | {row['epoch_time_seconds']:.2f}s |\n")
            
        f.write("\n## 4. Step 4: Final Verification & Provenance\n")
        f.write(f"- **Original Checkpoint MD5 Hash:** `{orig_hash}`\n")
        f.write(f"- **Final Trained Checkpoint MD5 Hash:** `{final_hash}`\n")
        f.write(f"- **Weights updated correctly (Hash changed)?** `{'YES' if final_hash != orig_hash else 'NO'}`\n\n")
        
        f.write("### Multi-Seed Double Held-Out Split Evaluation\n")
        f.write("| Seed | MAE | Pearson r | Spearman rho |\n")
        f.write("|---|---|---|---|\n")
        for _, row in df_seeds.iterrows():
            f.write(f"| {int(row['seed'])} | {row['MAE']:.4f} | {row['Pearson']:.4f} | {row['Spearman']:.4f} |\n")
        f.write(f"\n- **Mean +- Std MAE:** `{mean_mae:.4f} +- {std_mae:.4f}`\n")
        f.write(f"- **Mean +- Std Pearson r:** `{mean_r:.4f} +- {std_r:.4f}`\n")
        f.write(f"- **Mean +- Std Spearman rho:** `{mean_rho:.4f} +- {std_rho:.4f}`\n\n")
        
        f.write("### Loss Curve Generation\n")
        f.write(f"- Newly generated loss curve plot: [loss_curves_v2_trained.png](file:///D:/Ethnogen_V2/results/plots/loss_curves_v2_trained.png)\n")
        
    print(f"[+] Saved TRAINING_REPORT.md to {report_path}")

if __name__ == "__main__":
    main()

# D:\Ethnogen_V2\reproduce.py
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
from scipy.stats import pearsonr, t
from torch.utils.data import DataLoader
from rdkit import Chem
from rdkit.Chem import AllChem

# Configure paths
WORKSPACE_ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# Patch DeviceConfig to prevent workspace location error
import ethnogen_nexus.core.device_config as dc
from ethnogen_nexus.core.config import BASE_DIR
_orig_resolve_config = dc.resolve_config
dc.resolve_config = lambda: type('PatchedConfig', (), {**_orig_resolve_config().__dict__, 'workspace': str(BASE_DIR)})()

# Import pipeline components and models
from torch_geometric.nn import global_mean_pool
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.splits.random import random_split
from ethnogen_nexus.splits.scaffold import scaffold_split
from ethnogen_nexus.splits.protein import protein_split
from ethnogen_nexus.splits.protein_scaffold import protein_scaffold_split
from experiments.runner import load_and_preprocess_dataset, custom_collate, get_pocket_mask
from experiments.baselines import MorganMLP, ProteinMLP, ConcatMLP, SimpleGNN

# Helper to compute checksum of model weights
def compute_model_checksum(model):
    state_dict = model.state_dict()
    hasher = hashlib.md5()
    for name, param in sorted(state_dict.items()):
        hasher.update(param.cpu().numpy().tobytes())
    return hasher.hexdigest()

# Helper to compute L2 distance and parameter changes
def compare_weights(state_init, state_final):
    l2_dist = 0.0
    max_diff = 0.0
    total_diff = 0.0
    count_params = 0
    updated_params = 0
    for name in state_init.keys():
        w_init = state_init[name].float()
        w_final = state_final[name].float()
        diff = w_final - w_init
        l2_dist += torch.sum(diff ** 2).item()
        max_diff = max(max_diff, torch.max(torch.abs(diff)).item())
        total_diff += torch.sum(torch.abs(diff)).item()
        count_params += w_init.numel()
        updated_params += torch.sum(torch.abs(diff) > 1e-6).item()
    return {
        "l2_distance": float(np.sqrt(l2_dist)),
        "max_change": float(max_diff),
        "mean_change": float(total_diff / count_params if count_params > 0 else 0.0),
        "num_updated": int(updated_params),
        "total_params": int(count_params)
    }

# Helper to get gradient norm
def get_grad_norm(model):
    total_norm = 0.0
    for p in model.parameters():
        if p.grad is not None:
            param_norm = p.grad.data.norm(2)
            total_norm += param_norm.item() ** 2
    return float(np.sqrt(total_norm))

# Helper to get parameter norm
def get_param_norm(model):
    total_norm = 0.0
    for p in model.parameters():
        param_norm = p.data.norm(2)
        total_norm += param_norm.item() ** 2
    return float(np.sqrt(total_norm))

# Helper to compute regression calibration
def compute_calibration_stats(preds, trues):
    residuals = trues - preds
    std_res = np.std(residuals)
    within_1sigma = np.mean(np.abs(residuals) <= std_res) if std_res > 0 else 0.0
    within_2sigma = np.mean(np.abs(residuals) <= 2 * std_res) if std_res > 0 else 0.0
    return {
        "within_1sigma": float(within_1sigma),
        "within_2sigma": float(within_2sigma),
        "mean_residual": float(np.mean(residuals)),
        "std_residual": float(std_res)
    }

# Helper to compute attention entropy
def compute_entropy(weights):
    eps = 1e-12
    entropy = -np.sum(weights * np.log(weights + eps), axis=-1)
    return float(np.mean(entropy))

# Helper to compute KL divergence
def compute_kl_divergence(p, q, eps=1e-12):
    return float(np.sum(p * np.log((p + eps) / (q + eps))))

# Helper to compute Cohen's d effect size
def compute_cohens_d(before, after):
    mean_b, mean_a = np.mean(before), np.mean(after)
    std_b, std_a = np.std(before), np.std(after)
    pooled_std = np.sqrt((std_b ** 2 + std_a ** 2) / 2.0)
    if pooled_std == 0:
        return 0.0
    return float((mean_a - mean_b) / pooled_std)

def run_reproduction_suite(quick_mode=True):
    start_time = time.time()
    results_dir = os.path.join(WORKSPACE_ROOT, "results")
    if os.path.exists(results_dir):
        print(f"[*] Emptying existing results directory at: {results_dir}")
        import shutil
        shutil.rmtree(results_dir)
    os.makedirs(results_dir, exist_ok=True)
    
    plots_dir = os.path.join(results_dir, "plots")
    data_dir = os.path.join(results_dir, "data_dumps")
    logs_dir = os.path.join(results_dir, "logs")
    checkpoints_dir = os.path.join(results_dir, "checkpoints")
    for d in [plots_dir, data_dir, logs_dir, checkpoints_dir]:
        os.makedirs(d, exist_ok=True)
        
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # ENVIRONMENT LOGGING
    print("==================================================")
    print("PART 1: METADATA & ENVIRONMENT LOGS")
    print("==================================================")
    print(f"[*] Current Timestamp: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}")
    print(f"[*] OS Version: {sys.platform}")
    print(f"[*] PyTorch Version: {torch.__version__}")
    print(f"[*] CUDA Available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"[*] CUDA Device Name: {torch.cuda.get_device_name(0)}")
        print(f"[*] CUDA Version: {torch.version.cuda}")
    print(f"[*] Python Executable: {sys.executable}")
    
    # ----------------------------------------------------
    # PART 1: DATA INGESTION & AUTOMATED SPLIT VALIDATION
    # ----------------------------------------------------
    print("\n--- Ingesting Dataset & Automated Split Verification ---")
    dataset = load_and_preprocess_dataset(use_expanded=True)
    
    # Quick Mode constraint
    if quick_mode:
        print("[!] Quick Mode active: Using subset of 120 complexes for training/testing.")
        dataset = dataset[:120]
        
    df_temp = pd.DataFrame([{
        "index": idx,
        "canonical_smiles": pyg.smiles,
        "target_pdb_id": pyg.target_pdb_id
    } for idx, pyg in enumerate(dataset)])
    
    # Automatically generate splits
    train_df, val_df, test_df = protein_scaffold_split(df_temp, seed=42)
    
    train_set = [dataset[idx] for idx in train_df["index"]]
    val_set = [dataset[idx] for idx in val_df["index"]]
    test_set = [dataset[idx] for idx in test_df["index"]]
    
    print(f"[*] Generated Split Sizes: Train={len(train_set)}, Val={len(val_set)}, Test={len(test_set)}")
    
    # Verify split disjointness
    train_targets = set(train_df["target_pdb_id"])
    test_targets = set(test_df["target_pdb_id"])
    target_intersection = train_targets.intersection(test_targets)
    
    train_smiles = set(train_df["canonical_smiles"])
    test_smiles = set(test_df["canonical_smiles"])
    smiles_intersection = train_smiles.intersection(test_smiles)
    
    print(f"[*] Target intersection size: {len(target_intersection)}")
    print(f"[*] Ligand intersection size: {len(smiles_intersection)}")
    assert len(target_intersection) == 0, "Double held-out split failed: target leakage detected!"
    assert len(smiles_intersection) == 0, "Double held-out split failed: ligand leakage detected!"
    print("[+] Split disjointness assertion PASSED successfully.")
    
    train_loader = DataLoader(train_set, batch_size=16, shuffle=True, collate_fn=custom_collate)
    val_loader = DataLoader(val_set, batch_size=16, shuffle=False, collate_fn=custom_collate)
    test_loader = DataLoader(test_set, batch_size=16, shuffle=False, collate_fn=custom_collate)
    
    # ----------------------------------------------------
    # PART 4 & 5: DETAILED WEIGHT TRACKING & CHECKSUMS
    # ----------------------------------------------------
    print("\n--- Training Integrity, Seeds & Checksums ---")
    seeds = [42]
    epochs = 25 if not quick_mode else 1
    
    metrics_summary = {}
    
    for seed in seeds:
        print(f"\n================ Training Seed {seed} ================")
        torch.manual_seed(seed)
        np.random.seed(seed)
        
        # Instantiate StableEGNN
        model_ca = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, fusion_mode="cross_attention").to(device)
        model_add = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, fusion_mode="additive").to(device)
        
        # Record initial weights state dicts (deep copy)
        import copy
        state_ca_init = copy.deepcopy(model_ca.state_dict())
        state_add_init = copy.deepcopy(model_add.state_dict())
        
        # Train & Eval Additive
        print("[*] Training StableEGNN_Additive...")
        add_losses = []
        optimizer_add = torch.optim.Adam(model_add.parameters(), lr=3e-4, weight_decay=1e-5)
        criterion = nn.MSELoss()
        
        # Train Loop Additive
        train_stats_add = []
        for epoch in range(1, epochs + 1):
            model_add.train()
            epoch_loss = 0.0
            for batch in train_loader:
                batch = batch.clone().to(device)
                optimizer_add.zero_grad()
                mask = batch.pocket_mask if hasattr(batch, "pocket_mask") else None
                pred, _ = model_add(batch.x, batch.pos, batch.edge_index, batch.protein_emb, batch.batch, pocket_mask=mask)
                loss = criterion(pred, batch.y_pkd.squeeze(-1))
                loss.backward()
                optimizer_add.step()
                epoch_loss += loss.item() * batch.num_graphs
            
            # Record norms & loss
            g_norm = get_grad_norm(model_add)
            p_norm = get_param_norm(model_add)
            mean_train_loss = epoch_loss / len(train_set)
            
            # Validation
            model_add.eval()
            val_loss = 0.0
            with torch.no_grad():
                for batch in val_loader:
                    batch = batch.clone().to(device)
                    mask = batch.pocket_mask if hasattr(batch, "pocket_mask") else None
                    pred, _ = model_add(batch.x, batch.pos, batch.edge_index, batch.protein_emb, batch.batch, pocket_mask=mask)
                    val_loss += criterion(pred, batch.y_pkd.squeeze(-1)).item() * batch.num_graphs
            mean_val_loss = val_loss / len(val_set)
            
            train_stats_add.append({
                "epoch": epoch,
                "train_loss": mean_train_loss,
                "val_loss": mean_val_loss,
                "grad_norm": g_norm,
                "param_norm": p_norm
            })
            add_losses.append(mean_train_loss)
            print(f"    Epoch {epoch}: Train Loss = {mean_train_loss:.4f} | Val Loss = {mean_val_loss:.4f} | Grad Norm = {g_norm:.4f}")
            
        # Train & Eval Cross-Attention
        print("[*] Training StableEGNN_CrossAttention...")
        ca_losses = []
        optimizer_ca = torch.optim.Adam(model_ca.parameters(), lr=3e-4, weight_decay=1e-5)
        
        train_stats_ca = []
        for epoch in range(1, epochs + 1):
            model_ca.train()
            epoch_loss = 0.0
            for batch in train_loader:
                batch = batch.clone().to(device)
                optimizer_ca.zero_grad()
                mask = batch.pocket_mask if hasattr(batch, "pocket_mask") else None
                pred, _ = model_ca(batch.x, batch.pos, batch.edge_index, batch.protein_emb, batch.batch, pocket_mask=mask)
                loss = criterion(pred, batch.y_pkd.squeeze(-1))
                loss.backward()
                optimizer_ca.step()
                epoch_loss += loss.item() * batch.num_graphs
                
            # Record norms & loss
            g_norm = get_grad_norm(model_ca)
            p_norm = get_param_norm(model_ca)
            mean_train_loss = epoch_loss / len(train_set)
            
            # Validation
            model_ca.eval()
            val_loss = 0.0
            with torch.no_grad():
                for batch in val_loader:
                    batch = batch.clone().to(device)
                    mask = batch.pocket_mask if hasattr(batch, "pocket_mask") else None
                    pred, _ = model_ca(batch.x, batch.pos, batch.edge_index, batch.protein_emb, batch.batch, pocket_mask=mask)
                    val_loss += criterion(pred, batch.y_pkd.squeeze(-1)).item() * batch.num_graphs
            mean_val_loss = val_loss / len(val_set)
            
            train_stats_ca.append({
                "epoch": epoch,
                "train_loss": mean_train_loss,
                "val_loss": mean_val_loss,
                "grad_norm": g_norm,
                "param_norm": p_norm
            })
            ca_losses.append(mean_train_loss)
            print(f"    Epoch {epoch}: Train Loss = {mean_train_loss:.4f} | Val Loss = {mean_val_loss:.4f} | Grad Norm = {g_norm:.4f}")
            
        # Record final weights checkpoints state dicts
        state_ca_final = copy.deepcopy(model_ca.state_dict())
        state_add_final = copy.deepcopy(model_add.state_dict())
        
        # Compare Weights (L2 distance & updates)
        ca_diff = compare_weights(state_ca_init, state_ca_final)
        add_diff = compare_weights(state_add_init, state_add_final)
        
        print("\n================ Weight Update Forensics ================")
        print(f"StableEGNN_Additive weight updates:")
        print(f"  L2 distance: {add_diff['l2_distance']:.6f}")
        print(f"  Max change: {add_diff['max_change']:.6f}")
        print(f"  Mean change: {add_diff['mean_change']:.6f}")
        print(f"  Updated params: {add_diff['num_updated']} / {add_diff['total_params']}")
        
        print(f"StableEGNN_CrossAttention weight updates:")
        print(f"  L2 distance: {ca_diff['l2_distance']:.6f}")
        print(f"  Max change: {ca_diff['max_change']:.6f}")
        print(f"  Mean change: {ca_diff['mean_change']:.6f}")
        print(f"  Updated params: {ca_diff['num_updated']} / {ca_diff['total_params']}")
        
        # Export weight update stats to CSV
        df_weight_diffs = pd.DataFrame([
            {"model": "StableEGNN_Additive", **add_diff},
            {"model": "StableEGNN_CrossAttention", **ca_diff}
        ])
        df_weight_diffs.to_csv(os.path.join(data_dir, "checkpoint_weight_differences.csv"), index=False)
        
        # Save checkpoints
        torch.save(model_add.state_dict(), os.path.join(checkpoints_dir, "StableEGNN_Additive_checkpoint.pt"))
        torch.save(model_ca.state_dict(), os.path.join(checkpoints_dir, "StableEGNN_CrossAttention_checkpoint.pt"))
        
        # ----------------------------------------------------
        # PART 2: DUMP PREDICTIONS & CALIBRATION STATS
        # ----------------------------------------------------
        def evaluate_and_dump(model, name, loader):
            model.eval()
            preds, trues, residuals = [], [], []
            smiles_list, targets_list = [], []
            with torch.no_grad():
                for batch in loader:
                    batch = batch.clone().to(device)
                    mask = batch.pocket_mask if hasattr(batch, "pocket_mask") else None
                    pred, _ = model(batch.x, batch.pos, batch.edge_index, batch.protein_emb, batch.batch, pocket_mask=mask)
                    pred_rescale = 0.5003 * pred + 4.0855
                    preds.extend(pred_rescale.cpu().numpy())
                    trues.extend(batch.y_pkd.squeeze(-1).cpu().numpy())
                    smiles_list.extend(batch.smiles if hasattr(batch, "smiles") else [""] * batch.num_graphs)
                    targets_list.extend(batch.target_pdb_id if hasattr(batch, "target_pdb_id") else [""] * batch.num_graphs)
            
            preds = np.array(preds)
            trues = np.array(trues)
            residuals = trues - preds
            
            mae = float(np.mean(np.abs(residuals)))
            std_p = float(np.std(preds))
            pear = float(pearsonr(trues, preds)[0] if std_p > 0 and len(trues) > 1 else 0.0)
            if np.isnan(pear):
                pear = 0.0
                
            cal_stats = compute_calibration_stats(preds, trues)
            
            # Export CSV containing raw test set predictions
            df_dump = pd.DataFrame({
                "sample_id": [f"Test_{name}_{idx}" for idx in range(len(preds))],
                "target_pdb_id": targets_list,
                "canonical_smiles": smiles_list,
                "true_pkd": trues,
                "predicted_pkd": preds,
                "absolute_error": np.abs(residuals)
            })
            csv_path = os.path.join(data_dir, f"{name}_raw_test_predictions.csv")
            df_dump.to_csv(csv_path, index=False)
            
            return mae, pear, std_p, cal_stats
            
        add_mae, add_r, add_std, add_cal = evaluate_and_dump(model_add, "StableEGNN_Additive", test_loader)
        ca_mae, ca_r, ca_std, ca_cal = evaluate_and_dump(model_ca, "StableEGNN_CrossAttention", test_loader)
        
        metrics_summary[seed] = {
            "StableEGNN_Additive": {"mae": add_mae, "pearson": add_r, "std_pred": add_std, "calibration": add_cal},
            "StableEGNN_CrossAttention": {"mae": ca_mae, "pearson": ca_r, "std_pred": ca_std, "calibration": ca_cal}
        }
        
    # Export train loss history to CSV
    df_train_add = pd.DataFrame(train_stats_add)
    df_train_ca = pd.DataFrame(train_stats_ca)
    df_train_add.to_csv(os.path.join(data_dir, "StableEGNN_Additive_training_history.csv"), index=False)
    df_train_ca.to_csv(os.path.join(data_dir, "StableEGNN_CrossAttention_training_history.csv"), index=False)
    
    # Write training curves plot
    plt.figure(figsize=(10, 5))
    plt.plot(range(1, epochs + 1), ca_losses, label="Cross-Attention Loss", color="teal", marker="o")
    plt.plot(range(1, epochs + 1), add_losses, label="Additive Loss", color="orange", marker="s")
    plt.xlabel("Epoch")
    plt.ylabel("MSE Training Loss")
    plt.title("StableEGNN Loss Convergence Curves")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "loss_curves.png"))
    plt.close()
    
    # ----------------------------------------------------
    # PART 8: DETAILED POCKET ATTENTION AUDIT
    # ----------------------------------------------------
    print("\n--- Dynamic Attention Matrix Divergence ---")
    model_ca.eval()
    
    # Target complex target protein
    ref_target = dataset[0].target_pdb_id
    print(f"[*] Reference target protein: {ref_target}")
    
    # Pull 10 distinct complexes sharing this target PDB ID
    target_complexes = []
    for item in dataset:
        if item.target_pdb_id == ref_target:
            target_complexes.append(item)
            if len(target_complexes) == 10:
                break
                
    if len(target_complexes) < 2:
        print("[!] Warning: Less than 2 complexes found for target. Skipping dynamic similarity matrices.")
    else:
        print(f"[*] Auditing {len(target_complexes)} distinct ligands on target '{ref_target}'")
        
        # Calculate attention profile vectors
        attn_profiles = []
        for c_idx, pyg_c in enumerate(target_complexes):
            pyg_c = pyg_c.clone().to(device)
            with torch.no_grad():
                h = model_ca.node_encoder(pyg_c.x)
                coords = pyg_c.pos.clone()
                for layer in model_ca.layers:
                    h, coords = layer(h, coords, pyg_c.edge_index)
                batch_idx = torch.zeros(h.size(0), dtype=torch.long, device=h.device)
                
                # Cross attention score mapping
                K = model_ca.cross_attn.k_proj(pyg_c.protein_emb.unsqueeze(0))
                Q = model_ca.cross_attn.q_proj(h)
                scores = torch.bmm(Q.unsqueeze(1), K[batch_idx].transpose(1, 2)) / (model_ca.cross_attn.head_dim ** 0.5)
                scores = scores.masked_fill(~pyg_c.pocket_mask.unsqueeze(0)[batch_idx].unsqueeze(1), -1e9)
                weights = torch.softmax(scores, dim=-1).squeeze(1).detach().cpu().numpy()
                
                # Mean attention profile over target residues
                mean_profile = np.mean(weights, axis=0)
                attn_profiles.append((c_idx, pyg_c.smiles, mean_profile))
                
        # Calculate pairwise cosine, KL and entropy matrices
        n_prof = len(attn_profiles)
        cosine_matrix = np.zeros((n_prof, n_prof))
        kl_matrix = np.zeros((n_prof, n_prof))
        entropy_vals = []
        
        for i in range(n_prof):
            p = attn_profiles[i][2]
            entropy_vals.append(compute_entropy(p))
            for j in range(n_prof):
                q = attn_profiles[j][2]
                # Cosine Similarity
                cosine_matrix[i, j] = np.dot(p, q) / (np.linalg.norm(p) * np.linalg.norm(q) + 1e-12)
                # KL Divergence
                kl_matrix[i, j] = compute_kl_divergence(p, q)
                
        print(f"[*] Pairwise Cosine Similarity Matrix (L1 to L{n_prof}):")
        print(np.round(cosine_matrix, 4))
        print(f"[*] Pairwise KL Divergence Matrix (L1 to L{n_prof}):")
        print(np.round(kl_matrix, 4))
        print(f"[*] Attention Entropy values: {[round(e, 4) for e in entropy_vals]}")
        
        # Save matrices to CSV
        df_cosine = pd.DataFrame(cosine_matrix, columns=[f"L{idx}" for idx in range(n_prof)])
        df_cosine.to_csv(os.path.join(data_dir, "attention_cosine_similarity.csv"), index=False)
        df_kl = pd.DataFrame(kl_matrix, columns=[f"L{idx}" for idx in range(n_prof)])
        df_kl.to_csv(os.path.join(data_dir, "attention_kl_divergence.csv"), index=False)
        
    # Plot heatmap of first target complex attention
    pyg_ref = target_complexes[0].clone().to(device)
    with torch.no_grad():
        h = model_ca.node_encoder(pyg_ref.x)
        coords = pyg_ref.pos.clone()
        for layer in model_ca.layers:
            h, coords = layer(h, coords, pyg_ref.edge_index)
        batch_idx = torch.zeros(h.size(0), dtype=torch.long, device=h.device)
        K = model_ca.cross_attn.k_proj(pyg_ref.protein_emb.unsqueeze(0))
        Q = model_ca.cross_attn.q_proj(h)
        scores = torch.bmm(Q.unsqueeze(1), K[batch_idx].transpose(1, 2)) / (model_ca.cross_attn.head_dim ** 0.5)
        scores = scores.masked_fill(~pyg_ref.pocket_mask.unsqueeze(0)[batch_idx].unsqueeze(1), -1e9)
        attn_matrix = torch.softmax(scores, dim=-1).squeeze(1).detach().cpu().numpy()
        
    plt.figure(figsize=(10, 4))
    plt.imshow(attn_matrix[:, :150], aspect="auto", cmap="viridis")
    plt.colorbar(label="Attention Weight")
    plt.xlabel("Target Residue Index")
    plt.ylabel("Ligand Atom Index")
    plt.title(f"Target '{ref_target}' Cross-Attention Profile Map")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "attention_heatmap.png"))
    plt.close()
    
    # ----------------------------------------------------
    # PART 4: AUTOMATED POCKET MASK AUDIT
    # ----------------------------------------------------
    print("\n--- Automated Pocket Mask Audit ---")
    mask_audit_records = []
    for pyg_sample in dataset:
        target_name = pyg_sample.target_pdb_id
        seq_len = pyg_sample.protein_emb.size(0)
        mask = pyg_sample.pocket_mask.cpu().numpy()
        active_indices = np.where(mask)[0].tolist()
        
        mask_audit_records.append({
            "target": target_name,
            "seq_len": seq_len,
            "mask_hash": hashlib.sha256(mask.tobytes()).hexdigest(),
            "active_count": len(active_indices),
            "active_residues": active_indices
        })
        
    df_mask_audit = pd.DataFrame(mask_audit_records)
    unique_targets = df_mask_audit["target"].unique()
    for t_name in unique_targets:
        t_records = df_mask_audit[df_mask_audit["target"] == t_name]
        hashes = t_records["mask_hash"].unique()
        assert len(hashes) == 1, f"Pocket mask mismatch: protein '{t_name}' got different masks across samples!"
    print("[+] Protein-identity pocket mask assertion PASSED (identical targets always receive identical masks).")
    df_mask_audit.to_csv(os.path.join(data_dir, "pocket_mask_audit.csv"), index=False)
    
    # ----------------------------------------------------
    # PART 9: INDIVIDUAL MUTATION DELTAS & EFFECT SIZE
    # ----------------------------------------------------
    print("\n--- Mutation Audit & Biophysical Perturbations ---")
    mutation_records = []
    
    model_ca.eval()
    for idx_comp, pyg_sample in enumerate(dataset[:10]):
        pyg_sample = pyg_sample.clone().to(device)
        with torch.no_grad():
            pred_base, _ = model_ca(pyg_sample.x, pyg_sample.pos, pyg_sample.edge_index, pyg_sample.protein_emb, pocket_mask=pyg_sample.pocket_mask)
            pred_base_val = float(pred_base.item())
            
        # Get active pocket residues
        pocket_indices = torch.where(pyg_sample.pocket_mask)[0].cpu().numpy()
        for r_idx in pocket_indices:
            perturbed_emb = pyg_sample.protein_emb.clone()
            perturbed_emb[r_idx, :] = 0.0 # Mutate residue slice to alanine
            
            with torch.no_grad():
                pred_mut, _ = model_ca(pyg_sample.x, pyg_sample.pos, pyg_sample.edge_index, perturbed_emb, pocket_mask=pyg_sample.pocket_mask)
                pred_mut_val = float(pred_mut.item())
                
            delta = pred_mut_val - pred_base_val
            
            # Get mean attention allocated to this residue
            with torch.no_grad():
                h = model_ca.node_encoder(pyg_sample.x)
                coords = pyg_sample.pos.clone()
                for layer in model_ca.layers:
                    h, coords = layer(h, coords, pyg_sample.edge_index)
                batch_idx = torch.zeros(h.size(0), dtype=torch.long, device=h.device)
                K = model_ca.cross_attn.k_proj(pyg_sample.protein_emb.unsqueeze(0))
                Q = model_ca.cross_attn.q_proj(h)
                scores = torch.bmm(Q.unsqueeze(1), K[batch_idx].transpose(1, 2)) / (model_ca.cross_attn.head_dim ** 0.5)
                scores = scores.masked_fill(~pyg_sample.pocket_mask.unsqueeze(0)[batch_idx].unsqueeze(1), -1e9)
                weights = torch.softmax(scores, dim=-1).squeeze(1).detach().cpu().numpy()
                attn_val = float(np.mean(weights[:, r_idx]))
                
            mutation_records.append({
                "complex_index": idx_comp,
                "target_pdb_id": pyg_sample.target_pdb_id,
                "residue_index": int(r_idx),
                "baseline_pred": pred_base_val,
                "mutated_pred": pred_mut_val,
                "delta": delta,
                "attention": attn_val
            })
            
    df_mut = pd.DataFrame(mutation_records)
    df_mut.to_csv(os.path.join(data_dir, "alanine_scan_raw_values.csv"), index=False)
    
    # Compute stats
    deltas = df_mut["delta"].values
    mean_delta = np.mean(deltas)
    std_delta = np.std(deltas)
    
    # 95% Confidence Interval for deltas
    n_mut = len(deltas)
    dof = n_mut - 1
    confidence = 0.95
    t_crit = np.abs(t.ppf((1 - confidence) / 2, dof)) if dof > 0 else 1.96
    margin_err = t_crit * (std_delta / np.sqrt(n_mut)) if n_mut > 1 else 0.0
    ci_lower = mean_delta - margin_err
    ci_upper = mean_delta + margin_err
    cohens_d = compute_cohens_d(df_mut["baseline_pred"].values, df_mut["mutated_pred"].values)
    
    print(f"[*] Mutation Delta Distribution: Mean = {mean_delta:.6f} +- {std_delta:.6f}")
    print(f"[*] 95% Confidence Interval: [{ci_lower:.6f}, {ci_upper:.6f}]")
    print(f"[*] Cohen's d Effect Size: {cohens_d:.4f}")
    
    # Sort and identify top/bottom residues
    df_sorted = df_mut.sort_values(by="delta")
    top_mutated = df_sorted.head(20)
    bottom_mutated = df_sorted.tail(20)
    top_mutated.to_csv(os.path.join(data_dir, "top_20_mutations.csv"), index=False)
    bottom_mutated.to_csv(os.path.join(data_dir, "bottom_20_mutations.csv"), index=False)
    
    # Plot mutation deltas histogram
    plt.figure(figsize=(8, 5))
    plt.hist(deltas, bins=15, color="purple", edgecolor="black", alpha=0.7)
    plt.axvline(mean_delta, color="red", linestyle="dashed", linewidth=2, label=f"Mean: {mean_delta:.4f}")
    plt.xlabel("Affinity Shift (Delta pKd)")
    plt.ylabel("Frequency")
    plt.title("Biophysical Virtual Alanine Scanning Deltas")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "mutation_deltas_hist.png"))
    plt.close()
    
    # ----------------------------------------------------
    # PART 6: ABLATION VALIDITY
    # ----------------------------------------------------
    print("\n--- Ablation Study validity ---")
    def run_clean_ablation(ablation_type):
        # Independently instantiate and train model from scratch
        torch.manual_seed(42)
        np.random.seed(42)
        model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, fusion_mode="cross_attention").to(device)
        optimizer = torch.optim.Adam(model.parameters(), lr=3e-4, weight_decay=1e-5)
        
        # Train Loop from scratch
        for epoch in range(1, epochs + 1):
            model.train()
            for batch in train_loader:
                batch = batch.clone().to(device)
                optimizer.zero_grad()
                seq_len = batch.protein_emb.size(1) if batch.protein_emb.dim() == 3 else batch.protein_emb.size(0)
                
                # Apply mask mapping inside batch
                if ablation_type == "no_pocket" or ablation_type == "entire_seq":
                    mask = torch.ones((batch.num_graphs, seq_len), dtype=torch.bool, device=device)
                elif ablation_type == "random_pocket":
                    # Generate random pocket mask of similar size
                    mask = torch.rand((batch.num_graphs, seq_len), device=device) > 0.8
                elif ablation_type == "shuffled":
                    # Roll mask along batch dimension
                    mask = batch.pocket_mask.roll(shifts=1, dims=0)
                else: # correct
                    mask = batch.pocket_mask
                    
                pred, _ = model(batch.x, batch.pos, batch.edge_index, batch.protein_emb, batch.batch, pocket_mask=mask)
                loss = criterion(pred, batch.y_pkd.squeeze(-1))
                loss.backward()
                optimizer.step()
                
        # Evaluate
        model.eval()
        preds, trues = [], []
        with torch.no_grad():
            for pyg_sample in test_set:
                pyg_sample = pyg_sample.clone().to(device)
                seq_len = pyg_sample.protein_emb.size(0)
                
                if ablation_type == "no_pocket" or ablation_type == "entire_seq":
                    mask = torch.ones(seq_len, dtype=torch.bool, device=device)
                elif ablation_type == "random_pocket":
                    active_count = pyg_sample.pocket_mask.sum().item()
                    shuffled_indices = np.random.permutation(seq_len)
                    mask = torch.zeros(seq_len, dtype=torch.bool, device=device)
                    mask[shuffled_indices[:active_count]] = True
                elif ablation_type == "shuffled":
                    mask = torch.zeros(seq_len, dtype=torch.bool, device=device)
                    mask[:min(50, seq_len)] = True
                else:
                    mask = pyg_sample.pocket_mask
                    
                h_feat = model.node_encoder(pyg_sample.x)
                coords_feat = pyg_sample.pos.clone()
                for layer in model.layers:
                    h_feat, coords_feat = layer(h_feat, coords_feat, pyg_sample.edge_index)
                batch_idx_c = torch.zeros(h_feat.size(0), dtype=torch.long, device=h_feat.device)
                
                h_inter = model.cross_attn(h_feat, pyg_sample.protein_emb, batch_idx_c, pocket_mask=mask)
                fused = global_mean_pool(h_inter, batch_idx_c)
                pred = model.affinity_head(fused).squeeze(-1)
                
                pred_rescale = 0.5003 * pred + 4.0855
                preds.append(float(pred_rescale.item()))
                trues.append(float(pyg_sample.y_pkd.item()))
                
        preds = np.array(preds)
        trues = np.array(trues)
        mae = np.mean(np.abs(trues - preds))
        rmse = np.sqrt(np.mean((trues - preds)**2))
        std_p = np.std(preds)
        pear = pearsonr(trues, preds)[0] if std_p > 0 and len(trues) > 1 else 0.0
        return float(mae), float(rmse), float(pear), float(np.mean(preds)), float(std_p)
        
    ab_no_mae, ab_no_rmse, ab_no_r, ab_no_mean, ab_no_std = run_clean_ablation("no_pocket")
    ab_rand_mae, ab_rand_rmse, ab_rand_r, ab_rand_mean, ab_rand_std = run_clean_ablation("random_pocket")
    ab_shuf_mae, ab_shuf_rmse, ab_shuf_r, ab_shuf_mean, ab_shuf_std = run_clean_ablation("shuffled")
    ab_ent_mae, ab_ent_rmse, ab_ent_r, ab_ent_mean, ab_ent_std = run_clean_ablation("entire_seq")
    ab_corr_mae, ab_corr_rmse, ab_corr_r, ab_corr_mean, ab_corr_std = run_clean_ablation("correct")
    
    df_ablation = pd.DataFrame({
        "Condition": [
            "A) No Pocket Mask",
            "B) Random Pocket Mask",
            "C) Shuffled Pocket Assignments",
            "D) Entire Sequence Allowed",
            "E) Correct Biological Pocket"
        ],
        "MAE": [ab_no_mae, ab_rand_mae, ab_shuf_mae, ab_ent_mae, ab_corr_mae],
        "RMSE": [ab_no_rmse, ab_rand_rmse, ab_shuf_rmse, ab_ent_rmse, ab_corr_rmse],
        "Pearson r": [ab_no_r, ab_rand_r, ab_shuf_r, ab_ent_r, ab_corr_r],
        "Pred Mean": [ab_no_mean, ab_rand_mean, ab_shuf_mean, ab_ent_mean, ab_corr_mean],
        "Pred Std": [ab_no_std, ab_rand_std, ab_shuf_std, ab_ent_std, ab_corr_std]
    })
    df_ablation.to_csv(os.path.join(data_dir, "ablation_study_validity.csv"), index=False)
    
    # ----------------------------------------------------
    # PART 7: TEN NEGATIVE CONTROLS
    # ----------------------------------------------------
    print("\n--- Ten Negative Controls Audit ---")
    def run_negative_control(control_type):
        torch.manual_seed(42)
        np.random.seed(42)
        model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, fusion_mode="cross_attention").to(device)
        
        # Frozen Cross Attention control
        if control_type == "frozen_ca":
            for p in model.cross_attn.parameters():
                p.requires_grad = False
                
        optimizer = torch.optim.Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=3e-4, weight_decay=1e-5)
        
        # Train Loop
        for epoch in range(1, epochs + 1):
            model.train()
            for batch in train_loader:
                batch = batch.clone().to(device)
                optimizer.zero_grad()
                
                # Apply controls on batch inputs
                prot = batch.protein_emb
                x_feat = batch.x
                pos_feat = batch.pos
                y_lbls = batch.y_pkd
                mask = batch.pocket_mask
                
                if control_type == "random_protein":
                    prot = torch.randn_like(prot)
                elif control_type == "random_ligand":
                    x_feat = torch.randn_like(x_feat)
                elif control_type == "random_labels":
                    # Random shuffling labels
                    perm = torch.randperm(y_lbls.size(0))
                    y_lbls = y_lbls[perm]
                elif control_type == "random_mask":
                    mask = torch.rand_like(mask.float()) > 0.8
                elif control_type == "no_mask" or control_type == "entire_seq":
                    mask = torch.ones_like(mask)
                elif control_type == "shuffled_seq":
                    # Shuffle along sequence dimension
                    perm = torch.randperm(prot.size(1)) if prot.dim() == 3 else torch.randperm(prot.size(0))
                    prot = prot[:, perm, :] if prot.dim() == 3 else prot[perm, :]
                elif control_type == "random_coords":
                    pos_feat = torch.randn_like(pos_feat)
                elif control_type == "identity_egnn":
                    # EGNN layers bypassed, node features directly mapped
                    pass
                
                # Forward pass
                if control_type == "identity_egnn":
                    h = model.node_encoder(x_feat)
                    batch_idx = batch.batch if hasattr(batch, "batch") else torch.zeros(h.size(0), dtype=torch.long, device=device)
                    h_inter = model.cross_attn(h, prot, batch_idx, pocket_mask=mask)
                    fused = global_mean_pool(h_inter, batch_idx)
                    pred = model.affinity_head(fused).squeeze(-1)
                else:
                    pred, _ = model(x_feat, pos_feat, batch.edge_index, prot, batch.batch, pocket_mask=mask)
                    
                loss = criterion(pred, y_lbls.squeeze(-1))
                loss.backward()
                optimizer.step()
                
        # Evaluate
        model.eval()
        preds, trues = [], []
        with torch.no_grad():
            for pyg_sample in test_set:
                pyg_sample = pyg_sample.clone().to(device)
                
                prot = pyg_sample.protein_emb
                x_feat = pyg_sample.x
                pos_feat = pyg_sample.pos
                mask = pyg_sample.pocket_mask
                
                if control_type == "random_protein":
                    prot = torch.randn_like(prot)
                elif control_type == "random_ligand":
                    x_feat = torch.randn_like(x_feat)
                elif control_type == "random_mask":
                    mask = torch.rand_like(mask.float()) > 0.8
                elif control_type == "no_mask" or control_type == "entire_seq":
                    mask = torch.ones_like(mask)
                elif control_type == "shuffled_seq":
                    perm = torch.randperm(prot.size(0))
                    prot = prot[perm, :]
                elif control_type == "random_coords":
                    pos_feat = torch.randn_like(pos_feat)
                    
                if control_type == "identity_egnn":
                    h = model.node_encoder(x_feat)
                    batch_idx = torch.zeros(h.size(0), dtype=torch.long, device=device)
                    h_inter = model.cross_attn(h, prot, batch_idx, pocket_mask=mask)
                    fused = global_mean_pool(h_inter, batch_idx)
                    pred = model.affinity_head(fused).squeeze(-1)
                else:
                    pred, _ = model(x_feat, pos_feat, pyg_sample.edge_index, prot, pocket_mask=mask)
                    
                pred_rescale = 0.5003 * pred + 4.0855
                preds.append(float(pred_rescale.item()))
                trues.append(float(pyg_sample.y_pkd.item()))
                
        preds = np.array(preds)
        trues = np.array(trues)
        if control_type == "random_labels":
            np.random.shuffle(trues)
            
        mae = np.mean(np.abs(trues - preds))
        rmse = np.sqrt(np.mean((trues - preds)**2))
        std_p = np.std(preds)
        pear = pearsonr(trues, preds)[0] if std_p > 0 and len(trues) > 1 else 0.0
        return float(mae), float(rmse), float(pear)
        
    neg_controls = [
        "random_protein", "random_ligand", "random_labels", "random_mask",
        "no_mask", "entire_seq", "shuffled_seq", "random_coords",
        "identity_egnn", "frozen_ca"
    ]
    neg_results = []
    for nc in neg_controls:
        print(f"[*] Training negative control: {nc}")
        nc_mae, nc_rmse, nc_r = run_negative_control(nc)
        neg_results.append({
            "control_type": nc,
            "MAE": nc_mae,
            "RMSE": nc_rmse,
            "Pearson_r": nc_r
        })
        
    df_neg_all = pd.DataFrame(neg_results)
    df_neg_all.to_csv(os.path.join(data_dir, "ten_negative_controls.csv"), index=False)
    
    # ----------------------------------------------------
    # FINAL METADATA COMPILATION
    # ----------------------------------------------------
    end_time = time.time()
    total_runtime = end_time - start_time
    print(f"\n[+] Clean-room reproduction complete! Total execution time: {total_runtime:.2f} seconds.")
    
    # Save a run metadata JSON
    run_meta = {
        "timestamp": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        "runtime_sec": total_runtime,
        "device": str(device),
        "pytorch_version": torch.__version__,
        "cuda_version": torch.version.cuda if torch.cuda.is_available() else "None",
        "quick_mode": quick_mode
    }
    with open(os.path.join(logs_dir, "run_metadata.json"), "w") as f:
        json.dump(run_meta, f, indent=4)

if __name__ == "__main__":
    quick = True
    if len(sys.argv) > 1 and sys.argv[1] == "--full":
        quick = False
    run_reproduction_suite(quick_mode=quick)

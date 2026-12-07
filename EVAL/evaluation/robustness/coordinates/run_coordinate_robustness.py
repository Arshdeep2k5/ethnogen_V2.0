import sys, os, time, json, torch, numpy as np, pandas as pd
from scipy.stats import pearsonr, spearmanr
from torch_geometric.loader import DataLoader

WORKSPACE_ROOT = r"D:\Ethnogen_V2"
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "EVAL", "source_copies"))

from stable_egnn import StableEGNN
from split_implementation import protein_scaffold_split
from pdbbind_loader import PDBbindDataset

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print('Device for robustness tests:', device)

dataset = PDBbindDataset(root_dir='D:/Ethnogen_V2/data/data_backup/pdbbind_v2020')
df = pd.read_csv('D:/Ethnogen_V2/EVAL/dataset/pdbbind_metadata.csv')
pdb_to_idx = {entry['pdb_id']: i for i, entry in enumerate(dataset.entries)}

# Seed 42 test set
_, _, te_df = protein_scaffold_split(df, smiles_col='canonical_smiles', protein_col='target_pdb_id', seed=42)
test_samples = [dataset[pdb_to_idx[pid]] for pid in te_df['target_pdb_id'] if pdb_to_idx.get(pid) is not None and dataset[pdb_to_idx[pid]] is not None]
print(f'Test samples count: {len(test_samples)}')

model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode='distance_masked')
ckpt_path = 'D:/Ethnogen_V2/EVAL/checkpoints/stable_egnn_v2.pt'
model.load_state_dict(torch.load(ckpt_path, map_location=device))
model.to(device).eval()

def eval_loader(loader, mode="normal"):
    preds, trues = [], []
    with torch.no_grad():
        for batch in loader:
            batch = batch.to(device)
            pos_lig = batch.pos.clone()
            pos_prot = batch.pos_protein.clone()
            
            if mode == "shuffled_coords":
                # Permute ligand atom positions
                perm = torch.randperm(pos_lig.size(0))
                pos_lig = pos_lig[perm]
            elif mode == "random_coords":
                # Replace with uniform random in bounding sphere
                pos_lig = torch.randn_like(pos_lig) * 5.0
            elif mode == "zero_coords":
                pos_lig = torch.zeros_like(pos_lig)
                
            pred, _ = model(
                x=batch.x, pos=pos_lig, edge_index=batch.edge_index,
                x_protein=batch.x_protein, pos_protein=pos_prot,
                batch=batch.batch, protein_batch=batch.x_protein_batch
            )
            preds.extend(pred.cpu().numpy().tolist())
            trues.extend(batch.y.squeeze(-1).cpu().numpy().tolist())
            
    preds = np.array(preds)
    trues = np.array(trues)
    mae = float(np.mean(np.abs(trues - preds)))
    rmse = float(np.sqrt(np.mean((trues - preds)**2)))
    r = float(pearsonr(trues, preds)[0]) if np.std(preds) > 0 else 0.0
    rho = float(spearmanr(trues, preds)[0]) if np.std(preds) > 0 else 0.0
    return {"mode": mode, "mae": mae, "rmse": rmse, "pearson_r": r, "spearman_rho": rho}

test_loader = DataLoader(test_samples, batch_size=32, shuffle=False, follow_batch=['x_protein'])

modes = ["normal", "shuffled_coords", "random_coords", "zero_coords"]
results = []
for m in modes:
    res = eval_loader(test_loader, mode=m)
    print(f"Mode [{m}]: MAE={res['mae']:.4f}, RMSE={res['rmse']:.4f}, Pearson r={res['pearson_r']:.4f}, Spearman rho={res['spearman_rho']:.4f}")
    results.append(res)

out_dir = "D:/Ethnogen_V2/EVAL/evaluation/robustness/coordinates"
os.makedirs(out_dir, exist_ok=True)
pd.DataFrame(results).to_csv(os.path.join(out_dir, "coordinate_ablation_results.csv"), index=False)
with open(os.path.join(out_dir, "coordinate_ablation_results.json"), "w") as f:
    json.dump(results, f, indent=2)
print("Saved coordinate robustness results successfully.")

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
print('Device:', device)

dataset = PDBbindDataset(root_dir='D:/Ethnogen_V2/data/data_backup/pdbbind_v2020')
print(f'PDBbindDataset loaded with {len(dataset)} entries.')

df = pd.read_csv('D:/Ethnogen_V2/EVAL/dataset/pdbbind_metadata.csv')
pdb_to_idx = {entry['pdb_id']: i for i, entry in enumerate(dataset.entries)}

model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode='distance_masked')
ckpt_path = 'D:/Ethnogen_V2/EVAL/checkpoints/stable_egnn_v2.pt'
model.load_state_dict(torch.load(ckpt_path, map_location=device))
model.to(device).eval()

seeds = [42, 43, 44]
summary = []

for s in seeds:
    t0 = time.time()
    t_df, v_df, te_df = protein_scaffold_split(df, smiles_col='canonical_smiles', protein_col='target_pdb_id', seed=s)
    
    test_samples = []
    missing = 0
    for pid in te_df['target_pdb_id']:
        idx = pdb_to_idx.get(pid)
        if idx is not None:
            data = dataset[idx]
            if data is not None:
                test_samples.append(data)
            else:
                missing += 1
        else:
            missing += 1
            
    print(f'Seed {s}: {len(test_samples)} valid test complexes, {missing} missing/unparseable.')
    test_loader = DataLoader(test_samples, batch_size=32, shuffle=False, follow_batch=['x_protein'])
    
    preds, trues, pdb_ids = [], [], []
    with torch.no_grad():
        for batch in test_loader:
            batch = batch.to(device)
            pred, _ = model(
                x=batch.x, pos=batch.pos, edge_index=batch.edge_index,
                x_protein=batch.x_protein, pos_protein=batch.pos_protein,
                batch=batch.batch, protein_batch=batch.x_protein_batch
            )
            preds.extend(pred.cpu().numpy().tolist())
            trues.extend(batch.y.squeeze(-1).cpu().numpy().tolist())
            pdb_ids.extend(batch.pdb_id if hasattr(batch, 'pdb_id') else ['NA']*len(pred))
            
    preds = np.array(preds)
    trues = np.array(trues)
    mae = float(np.mean(np.abs(trues - preds)))
    rmse = float(np.sqrt(np.mean((trues - preds)**2)))
    r = float(pearsonr(trues, preds)[0])
    rho = float(spearmanr(trues, preds)[0])
    elapsed = time.time() - t0
    
    print(f'Seed {s} Results -> MAE: {mae:.4f}, RMSE: {rmse:.4f}, Pearson r: {r:.4f}, Spearman rho: {rho:.4f}, Time: {elapsed:.2f}s')
    
    seed_dir = f'D:/Ethnogen_V2/EVAL/training/seed_{s}'
    os.makedirs(seed_dir, exist_ok=True)
    
    # Save predictions
    pred_df = pd.DataFrame({'pdb_id': pdb_ids, 'true_pkd': trues, 'pred_pkd': preds, 'abs_error': np.abs(trues - preds)})
    pred_df.to_csv(os.path.join(seed_dir, 'test_predictions.csv'), index=False)
    
    res = {'seed': s, 'mae': mae, 'rmse': rmse, 'pearson_r': r, 'spearman_rho': rho, 'test_count': len(preds), 'runtime_seconds': elapsed}
    with open(os.path.join(seed_dir, 'metrics.json'), 'w') as f:
        json.dump(res, f, indent=2)
    summary.append(res)

sum_df = pd.DataFrame(summary)
sum_df.to_csv('D:/Ethnogen_V2/EVAL/evaluation/final_model/three_seed_summary.csv', index=False)
print('\n=== SUMMARY ACROSS 3 SEEDS ===')
for r in summary:
    print(f"Seed {r['seed']}: MAE={r['mae']:.4f}, Pearson r={r['pearson_r']:.4f}, Spearman rho={r['spearman_rho']:.4f}")
m_mae = float(sum_df['mae'].mean())
s_mae = float(sum_df['mae'].std())
m_r = float(sum_df['pearson_r'].mean())
s_r = float(sum_df['pearson_r'].std())
m_rho = float(sum_df['spearman_rho'].mean())
s_rho = float(sum_df['spearman_rho'].std())
print(f"Mean MAE: {m_mae:.4f} +- {s_mae:.4f}")
print(f"Mean Pearson r: {m_r:.4f} +- {s_r:.4f}")
print(f"Mean Spearman rho: {m_rho:.4f} +- {s_rho:.4f}")

overall = {
    'mean_mae': m_mae,
    'std_mae': s_mae,
    'mean_pearson_r': m_r,
    'std_pearson_r': s_r,
    'mean_spearman_rho': m_rho,
    'std_spearman_rho': s_rho,
    'seeds': summary
}
with open('D:/Ethnogen_V2/EVAL/evaluation/final_model/reproduced_metrics.json', 'w') as f:
    json.dump(overall, f, indent=2)

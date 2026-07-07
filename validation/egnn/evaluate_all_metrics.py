import os
import sys
import sqlite3
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr, kendalltau
from sklearn.metrics import (
    mean_absolute_error, mean_squared_error, median_absolute_error, r2_score,
    roc_auc_score, precision_recall_curve, auc, balanced_accuracy_score, matthews_corrcoef,
    precision_score, recall_score, f1_score, brier_score_loss
)
from sklearn.model_selection import KFold
from sklearn.linear_model import Ridge
from sklearn.neural_network import MLPRegressor

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)

def smiles_to_fp(smiles, n_bits=2048):
    from rdkit import Chem
    from rdkit.Chem import AllChem
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return np.zeros(n_bits, dtype=np.float32)
    fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=n_bits)
    arr = np.zeros((1,), dtype=np.float32)
    from rdkit import DataStructs
    DataStructs.ConvertToNumpyArray(fp, arr)
    return arr

def expected_calibration_error(y_true, y_prob, n_bins=10):
    # ECE for regression can be defined as regression calibration error
    # but for typical classification calibration, we bin probabilities.
    # Let's compute regression ECE by binning predictions and computing the mean absolute error within each bin.
    bins = np.linspace(y_true.min(), y_true.max(), n_bins + 1)
    ece = 0.0
    n_samples = len(y_true)
    for i in range(n_bins):
        bin_idx = (y_prob >= bins[i]) & (y_prob < bins[i+1])
        if np.sum(bin_idx) > 0:
            bin_weight = np.sum(bin_idx) / n_samples
            bin_error = np.abs(np.mean(y_true[bin_idx]) - np.mean(y_prob[bin_idx]))
            ece += bin_weight * bin_error
    return ece

def bedroc_score(y_true_binary, y_score, alpha=20.0):
    """
    Computes BEDROC score (Boltzmann-Enhanced Discrimination of Receiver Operating Characteristic).
    """
    n = len(y_true_binary)
    n_actives = np.sum(y_true_binary)
    if n_actives == 0 or n_actives == n:
        return 0.5
    
    # Sort descending by score
    order = np.argsort(y_score)[::-1]
    y_true_sorted = y_true_binary[order]
    
    # Indices of actives (1-based)
    active_indices = np.where(y_true_sorted == 1)[0] + 1
    
    # Equation for BEDROC
    num = np.sum(np.exp(-alpha * active_indices / n))
    denom = (n_actives / n) * ((1 - np.exp(-alpha)) / (np.exp(alpha / n) - 1))
    
    # Correction term
    rand = (1 - np.exp(-alpha * n_actives / n)) / (1 - np.exp(-alpha))
    bedroc = (num / denom) / rand if rand > 0 else 0.0
    return bedroc

def ndcg_score_at_k(y_true, y_score, k=100):
    order = np.argsort(y_score)[::-1][:k]
    y_true_sorted = y_true[order]
    
    dcg = 0.0
    for idx, val in enumerate(y_true_sorted):
        # We define relevance as pKd value
        dcg += (2**val - 1) / np.log2(idx + 2)
        
    ideal_order = np.argsort(y_true)[::-1][:k]
    y_true_ideal = y_true[ideal_order]
    
    idcg = 0.0
    for idx, val in enumerate(y_true_ideal):
        idcg += (2**val - 1) / np.log2(idx + 2)
        
    return dcg / idcg if idcg > 0 else 0.0

def compute_metrics(y_true, y_pred, active_threshold=6.0):
    # Regression metrics
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    medae = median_absolute_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    
    if np.std(y_pred) > 0 and np.std(y_true) > 0:
        pear, _ = pearsonr(y_true, y_pred)
        spear, _ = spearmanr(y_true, y_pred)
        kend, _ = kendalltau(y_true, y_pred)
    else:
        pear, spear, kend = 0.0, 0.0, 0.0
        
    # Binarize targets & predictions
    y_true_bin = (y_true >= active_threshold).astype(int)
    # Convert predictions to probability-like values via standard logistic function
    y_prob = 1.0 / (1.0 + np.exp(-(y_pred - active_threshold)))
    y_pred_bin = (y_pred >= active_threshold).astype(int)
    
    # Classification metrics
    if len(np.unique(y_true_bin)) > 1:
        roc_auc = roc_auc_score(y_true_bin, y_prob)
        prec_arr, rec_arr, _ = precision_recall_curve(y_true_bin, y_prob)
        pr_auc = auc(rec_arr, prec_arr)
    else:
        roc_auc, pr_auc = 0.5, 0.0
        
    bal_acc = balanced_accuracy_score(y_true_bin, y_pred_bin)
    mcc = matthews_corrcoef(y_true_bin, y_pred_bin)
    precision = precision_score(y_true_bin, y_pred_bin, zero_division=0)
    recall = recall_score(y_true_bin, y_pred_bin, zero_division=0)
    f1 = f1_score(y_true_bin, y_pred_bin, zero_division=0)
    
    # Ranking metrics
    order_pred = np.argsort(y_pred)[::-1]
    
    # Top-k Hit Rate (Hit is active_threshold)
    def hit_rate_at_k(k):
        top_k = order_pred[:k]
        return np.mean(y_true_bin[top_k])
        
    top_50_hr = hit_rate_at_k(min(50, len(y_pred)))
    top_100_hr = hit_rate_at_k(min(100, len(y_pred)))
    top_500_hr = hit_rate_at_k(min(500, len(y_pred)))
    
    # Enrichment Factor
    # EF_x% = (actives in top x%) / (average active rate)
    def enrichment_factor(pct):
        k = int(len(y_pred) * pct)
        if k == 0: return 0.0
        top_k = order_pred[:k]
        actives_in_top = np.sum(y_true_bin[top_k])
        total_actives = np.sum(y_true_bin)
        if total_actives == 0: return 0.0
        return (actives_in_top / k) / (total_actives / len(y_pred))
        
    ef_1 = enrichment_factor(0.01)
    ef_5 = enrichment_factor(0.05)
    ef_10 = enrichment_factor(0.10)
    
    bedroc = bedroc_score(y_true_bin, y_pred, alpha=20.0)
    ndcg = ndcg_score_at_k(y_true, y_pred, k=100)
    
    ece = expected_calibration_error(y_true, y_pred)
    # Brier Score requires probabilities, so we use y_prob
    brier = brier_score_loss(y_true_bin, y_prob)
    
    return {
        "MAE": mae, "RMSE": rmse, "MedianAE": medae, "R2": r2,
        "Pearson": pear, "Spearman": spear, "Kendall_Tau": kend,
        "ROC_AUC": roc_auc, "PR_AUC": pr_auc, "Balanced_Accuracy": bal_acc,
        "MCC": mcc, "Precision": precision, "Recall": recall, "F1": f1,
        "Top50_HR": top_50_hr, "Top100_HR": top_100_hr, "Top500_HR": top_500_hr,
        "EF1%": ef_1, "EF5%": ef_5, "EF10%": ef_10,
        "BEDROC": bedroc, "NDCG": ndcg, "Calibration_Error_ECE": ece, "Brier_Score": brier
    }

def bootstrap_evaluation(y_true, y_pred, n_boot=200):
    np.random.seed(42)
    n = len(y_true)
    boot_results = []
    for _ in range(n_boot):
        idx = np.random.choice(n, size=n, replace=True)
        boot_results.append(compute_metrics(y_true[idx], y_pred[idx]))
        
    df_boot = pd.DataFrame(boot_results)
    
    summary = {}
    for col in df_boot.columns:
        vals = df_boot[col].values
        summary[col] = {
            "mean": np.nanmean(vals),
            "std": np.nanstd(vals),
            "ci_lower": np.percentile(vals, 2.5),
            "ci_upper": np.percentile(vals, 97.5)
        }
    return summary

def main():
    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT canonical_smiles, predicted_pkd, vina_docking_score FROM discovery_ledger WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL", conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to perform validation.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    y_true = df["true_pkd"].values
    y_egnn_raw = df["predicted_pkd"].values

    # Fit out-of-fold linear calibration for EGNN
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    y_egnn_calib = np.zeros_like(y_true)
    for train_idx, test_idx in kf.split(y_egnn_raw):
        from sklearn.linear_model import LinearRegression
        lr = LinearRegression()
        lr.fit(y_egnn_raw[train_idx].reshape(-1, 1), y_true[train_idx])
        y_egnn_calib[test_idx] = lr.predict(y_egnn_raw[test_idx].reshape(-1, 1))

    # Baselines
    # 1. Mean Predictor
    y_mean = np.full_like(y_true, np.mean(y_true))
    # 2. Random Predictor (uniform random within the true pKd range)
    np.random.seed(42)
    y_random = np.random.uniform(y_true.min(), y_true.max(), size=len(y_true))
    
    # 3. Morgan Ridge & MLP (out-of-fold)
    print("Generating Morgan Fingerprints...")
    fps = np.array([smiles_to_fp(s) for s in df["canonical_smiles"].values])
    
    y_ridge = np.zeros_like(y_true)
    y_mlp = np.zeros_like(y_true)
    
    for train_idx, test_idx in kf.split(fps):
        # Ridge
        ridge = Ridge(alpha=1.0)
        ridge.fit(fps[train_idx], y_true[train_idx])
        y_ridge[test_idx] = ridge.predict(fps[test_idx])
        
        # MLP
        mlp = MLPRegressor(hidden_layer_sizes=(128, 64), random_state=42, max_iter=50)
        mlp.fit(fps[train_idx], y_true[train_idx])
        y_mlp[test_idx] = mlp.predict(fps[test_idx])

    models = {
        "Mean Predictor": y_mean,
        "Random Predictor": y_random,
        "Morgan Ridge": y_ridge,
        "Morgan MLP": y_mlp,
        "EthnoGen EGNN (Raw)": y_egnn_raw,
        "EthnoGen EGNN (Calibrated)": y_egnn_calib
    }

    records = []
    for model_name, preds in models.items():
        print(f"Evaluating and bootstrapping {model_name}...")
        point_est = compute_metrics(y_true, preds)
        boot_est = bootstrap_evaluation(y_true, preds)
        
        for metric, val in point_est.items():
            records.append({
                "Model": model_name,
                "Metric": metric,
                "Value": val,
                "StdDev": boot_est[metric]["std"],
                "CI_Lower": boot_est[metric]["ci_lower"],
                "CI_Upper": boot_est[metric]["ci_upper"]
            })

    df_res = pd.DataFrame(records)
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    df_res.to_csv(os.path.join(tables_dir, "egnn_comprehensive_metrics.csv"), index=False)
    print(f"Saved comprehensive metrics to {os.path.join(tables_dir, 'egnn_comprehensive_metrics.csv')}")

if __name__ == "__main__":
    main()

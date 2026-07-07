import os
import sqlite3
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, roc_auc_score, average_precision_score
from sklearn.model_selection import KFold
from sklearn.linear_model import Ridge, LinearRegression
from sklearn.neural_network import MLPRegressor
from rdkit import Chem
from rdkit.Chem import AllChem

# Ensure we run from the project root
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DB_PATH = os.path.join(WORKSPACE_ROOT, "drugbank.db")
if not os.path.exists(DB_PATH):
    # Fallback to discovery_ledger.db
    DB_PATH = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

def smiles_to_fp(smiles, radius=2, n_bits=2048):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return np.zeros((n_bits,))
    fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=n_bits)
    arr = np.zeros((0,), dtype=np.int8)
    Chem.DataStructs.ConvertToNumpyArray(fp, arr)
    return arr.astype(np.float32)

def compute_ranking_metrics(y_true, y_pred, threshold_pkd=5.84):
    y_true_bin = (y_true >= threshold_pkd).astype(int)
    
    if len(np.unique(y_true_bin)) < 2:
        auc_roc, auc_pr = 0.5, 0.0
    else:
        auc_roc = roc_auc_score(y_true_bin, y_pred)
        auc_pr = average_precision_score(y_true_bin, y_pred)
        
    n_total = len(y_true)
    n_hits_total = y_true_bin.sum()
    base_rate = n_hits_total / n_total if n_total > 0 else 0.0
    
    sorted_indices = np.argsort(y_pred)[::-1]
    
    def get_ef(pct):
        k = max(1, int(pct * n_total))
        top_k_indices = sorted_indices[:k]
        hits_in_top_k = y_true_bin[top_k_indices].sum()
        precision_k = hits_in_top_k / k
        return precision_k / base_rate if base_rate > 0 else 0.0

    ef_1 = get_ef(0.01)
    ef_5 = get_ef(0.05)
    
    top_100_indices = sorted_indices[:min(100, n_total)]
    hit_rate_100 = y_true_bin[top_100_indices].sum() / len(top_100_indices) if len(top_100_indices) > 0 else 0.0
    
    return {
        "ROC-AUC": auc_roc,
        "PR-AUC": auc_pr,
        "EF-1%": ef_1,
        "EF-5%": ef_5,
        "Top100-HitRate": hit_rate_100
    }

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Phase 2 EGNN Validation ")
    print("==================================================")
    
    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}")
        return

    # 1. Extract Data
    print(f"Loading data from {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT molecule_id, target_pdb_id, canonical_smiles, predicted_pkd, vina_docking_score
        FROM discovery_ledger
        WHERE vina_docking_score IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("No records with Vina docking scores found. Cannot validate EGNN.")
        return
        
    print(f"Found {len(df)} records with ground-truth Vina scores.")

    # Convert Vina Score (kcal/mol) to true pKd
    df["true_pkd"] = -df["vina_docking_score"] / 1.37

    # 2. Extract arrays
    y_true = df["true_pkd"].values
    y_pred_egnn = df["predicted_pkd"].values
    smiles_list = df["canonical_smiles"].values

    # 3. Create Baselines
    # Mean Predictor
    mean_val = np.mean(y_true)
    y_pred_mean = np.full_like(y_true, fill_value=mean_val)
    
    # Random Predictor
    std_val = np.std(y_true)
    np.random.seed(42)
    y_pred_random = np.random.normal(loc=mean_val, scale=std_val, size=len(y_true))

    # Cross-validated Morgan Fingerprint Baselines
    print("Computing Morgan fingerprints and training classical baselines (5-fold CV)...")
    fps = np.array([smiles_to_fp(s) for s in smiles_list])
    
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    y_pred_ridge = np.zeros_like(y_true)
    y_pred_mlp = np.zeros_like(y_true)
    y_pred_calibrated = np.zeros_like(y_true)
    
    for train_idx, test_idx in kf.split(fps):
        X_train, X_test = fps[train_idx], fps[test_idx]
        y_train, y_test = y_true[train_idx], y_true[test_idx]
        
        # Morgan Ridge
        ridge = Ridge(alpha=1.0)
        ridge.fit(X_train, y_train)
        y_pred_ridge[test_idx] = ridge.predict(X_test)
        
        # Morgan MLP
        mlp = MLPRegressor(hidden_layer_sizes=(64,), max_iter=200, random_state=42, early_stopping=True)
        mlp.fit(X_train, y_train)
        y_pred_mlp[test_idx] = mlp.predict(X_test)

    # 4. Cross-Validated Linear Calibration of EGNN
    print("Computing cross-validated linear calibration for EGNN...")
    for train_idx, test_idx in kf.split(y_pred_egnn):
        X_train = y_pred_egnn[train_idx].reshape(-1, 1)
        X_test = y_pred_egnn[test_idx].reshape(-1, 1)
        y_train = y_true[train_idx]
        
        lr = LinearRegression()
        lr.fit(X_train, y_train)
        y_pred_calibrated[test_idx] = lr.predict(X_test)

    # 5. Compute Metrics
    def compute_metrics(y_true, y_pred):
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        r2 = r2_score(y_true, y_pred)
        
        # Pearson and Spearman
        if np.std(y_pred) == 0 or np.std(y_true) == 0:
            pearson_r, pearson_p = 0.0, 1.0
            spearman_r, spearman_p = 0.0, 1.0
        else:
            pearson_r, pearson_p = pearsonr(y_true, y_pred)
            spearman_r, spearman_p = spearmanr(y_true, y_pred)
            
        ranking = compute_ranking_metrics(y_true, y_pred)
        
        return {
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2,
            "Pearson": pearson_r,
            "Spearman": spearman_r,
            **ranking
        }

    res_egnn = compute_metrics(y_true, y_pred_egnn)
    res_mean = compute_metrics(y_true, y_pred_mean)
    res_rand = compute_metrics(y_true, y_pred_random)
    res_ridge = compute_metrics(y_true, y_pred_ridge)
    res_mlp = compute_metrics(y_true, y_pred_mlp)
    res_calibrated = compute_metrics(y_true, y_pred_calibrated)

    # 6. Output Table
    print("\n[ EGNN vs. Baselines on Internal Dataset ]")
    print("-" * 140)
    print(f"{'Model':<25} | {'MAE':<6} | {'Pearson':<7} | {'Spearman':<8} | {'R2':<6} | {'ROC-AUC':<7} | {'PR-AUC':<6} | {'EF-1%':<5} | {'EF-5%':<5} | {'Top100-HR':<8}")
    print("-" * 140)
    
    def print_row(name, r):
        print(f"{name:<25} | {r['MAE']:<6.3f} | {r['Pearson']:<7.3f} | {r['Spearman']:<8.3f} | {r['R2']:<6.3f} | {r['ROC-AUC']:<7.3f} | {r['PR-AUC']:<6.3f} | {r['EF-1%']:<5.2f} | {r['EF-5%']:<5.2f} | {r['Top100-HitRate']:<8.2%}")

    print_row("Mean Predictor", res_mean)
    print_row("Random Predictor", res_rand)
    print_row("Morgan Ridge", res_ridge)
    print_row("Morgan MLP", res_mlp)
    print_row("EthnoGen EGNN (Raw)", res_egnn)
    print_row("EthnoGen EGNN (Calibrated)", res_calibrated)
    print("-" * 140)
    
    # Save results to tables/egnn_evaluation.csv
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    df_metrics = pd.DataFrame([
        {"Model": "Mean Predictor", **res_mean},
        {"Model": "Random Predictor", **res_rand},
        {"Model": "Morgan Ridge", **res_ridge},
        {"Model": "Morgan MLP", **res_mlp},
        {"Model": "EthnoGen EGNN (Raw)", **res_egnn},
        {"Model": "EthnoGen EGNN (Calibrated)", **res_calibrated}
    ])
    df_metrics.to_csv(os.path.join(tables_dir, "egnn_evaluation.csv"), index=False)
    print(f"Saved EGNN evaluation results to {os.path.join(tables_dir, 'egnn_evaluation.csv')}")

if __name__ == "__main__":
    main()

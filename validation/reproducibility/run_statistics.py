import os
import sys
import sqlite3
import numpy as np
import pandas as pd
from scipy.stats import ttest_rel, wilcoxon

# Ensure project root is in path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)

def bootstrap_ci(x, y, n_bootstrap=1000, ci=0.95):
    """Computes bootstrap confidence interval for the difference in MAE (x - y)"""
    np.random.seed(42)
    diffs = []
    n = len(x)
    for _ in range(n_bootstrap):
        idx = np.random.choice(n, size=n, replace=True)
        mae_x = np.mean(np.abs(x[idx]))
        mae_y = np.mean(np.abs(y[idx]))
        diffs.append(mae_x - mae_y)
        
    lower = np.percentile(diffs, (1 - ci) / 2 * 100)
    upper = np.percentile(diffs, (1 + ci) / 2 * 100)
    return lower, upper

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Statistical Significance   ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    # 1. Load screening dataset for Phase 2 comparisons
    conn = sqlite3.connect(db_path)
    query = """
        SELECT molecule_id, predicted_pkd, vina_docking_score, qed_score
        FROM discovery_ledger
        WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to run statistical tests.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37

    # Fit linear calibration for EGNN to get calibrated residuals
    X_val = df["predicted_pkd"].values.reshape(-1, 1)
    y_val = df["true_pkd"].values
    from sklearn.linear_model import LinearRegression
    lr = LinearRegression()
    lr.fit(X_val, y_val)
    df["calibrated_predicted_pkd"] = lr.predict(X_val)

    # Recompute baselines out-of-fold to compare errors
    from sklearn.model_selection import KFold
    from sklearn.linear_model import Ridge
    from evaluate_egnn import smiles_to_fp
    
    # We do a fast out-of-fold fit of Morgan Ridge for error comparison
    conn = sqlite3.connect(db_path)
    df_smiles = pd.read_sql_query("SELECT canonical_smiles FROM discovery_ledger WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL", conn)
    conn.close()
    
    print("Fitting Ridge baseline out-of-fold for statistical comparisons...")
    fps = np.array([smiles_to_fp(s) for s in df_smiles["canonical_smiles"].values])
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    y_pred_ridge = np.zeros_like(y_val)
    for train_idx, test_idx in kf.split(fps):
        ridge = Ridge(alpha=1.0)
        ridge.fit(fps[train_idx], y_val[train_idx])
        y_pred_ridge[test_idx] = ridge.predict(fps[test_idx])

    # Absolute Errors
    err_egnn = np.abs(y_val - df["calibrated_predicted_pkd"].values)
    err_ridge = np.abs(y_val - y_pred_ridge)
    
    # 2. Paired t-test (comparing absolute prediction errors)
    t_stat, t_pval = ttest_rel(err_egnn, err_ridge)
    
    # 3. Wilcoxon signed-rank test
    wilc_stat, wilc_pval = wilcon_res = wilcoxon(err_egnn, err_ridge)

    # 4. Bootstrap Confidence Interval for MAE difference
    boot_low, boot_high = bootstrap_ci(err_egnn, err_ridge)
    
    # Cohen's d effect size for error difference
    cohens_d = (np.mean(err_egnn) - np.mean(err_ridge)) / np.sqrt((np.var(err_egnn) + np.var(err_ridge)) / 2)

    print("\n[ EGNN vs. Morgan Ridge Statistical Analysis ]")
    print("-" * 75)
    print(f"Paired t-test stat : {t_stat:.4f} (p-value: {t_pval:.4e})")
    print(f"Wilcoxon W-stat    : {wilc_stat:.4f} (p-value: {wilc_pval:.4e})")
    print(f"Bootstrap 95% CI   : [{boot_low:.4f}, {boot_high:.4f}] for MAE difference")
    print(f"Cohen's d effect   : {cohens_d:.4f}")
    print("-" * 75)

    # Save to tables/statistical_significance.csv
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    
    stats_data = pd.DataFrame([{
        "Comparison": "EGNN (Calibrated) vs Morgan Ridge",
        "T_Statistic": t_stat,
        "T_PValue": t_pval,
        "Wilcoxon_Statistic": wilc_stat,
        "Wilcoxon_PValue": wilc_pval,
        "Bootstrap_CI_Lower": boot_low,
        "Bootstrap_CI_Upper": boot_high,
        "Cohens_d": cohens_d
    }])
    stats_data.to_csv(os.path.join(tables_dir, "statistical_significance.csv"), index=False)
    print(f"Saved statistical significance metrics to {os.path.join(tables_dir, 'statistical_significance.csv')}")

if __name__ == "__main__":
    # Add root folder to python path for evaluate_egnn import
    sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "validation", "egnn"))
    main()

import os
import sys
import sqlite3
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Calibration Robustness Test ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    if not os.path.exists(db_path):
        print(f"Error: Database not found at {db_path}")
        return

    # 1. Load screening dataset
    conn = sqlite3.connect(db_path)
    query = """
        SELECT predicted_pkd, vina_docking_score
        FROM discovery_ledger
        WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to run robustness tests.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    X = df["predicted_pkd"].values
    y = df["true_pkd"].values

    robustness_results = []

    # Run 10 trials with different random seeds for dataset shuffling & KFold splits
    print("Evaluating 5-fold CV calibration robustness across 10 random seeds...")
    
    for seed in range(1, 11):
        kf = KFold(n_splits=5, shuffle=True, random_state=1000 + seed)
        y_pred_cal = np.zeros_like(y)
        
        for train_idx, test_idx in kf.split(X):
            X_tr = X[train_idx].reshape(-1, 1)
            X_te = X[test_idx].reshape(-1, 1)
            y_tr = y[train_idx]
            
            lr = LinearRegression()
            lr.fit(X_tr, y_tr)
            y_pred_cal[test_idx] = lr.predict(X_te).flatten()
            
        mae = mean_absolute_error(y, y_pred_cal)
        r2 = r2_score(y, y_pred_cal)
        
        robustness_results.append({
            "Seed": 1000 + seed,
            "Calibrated_MAE": mae,
            "Calibrated_R2": r2
        })

    df_rob = pd.DataFrame(robustness_results)
    
    # Calculate statistics
    mean_mae = df_rob["Calibrated_MAE"].mean()
    std_mae = df_rob["Calibrated_MAE"].astype(float).std()
    mean_r2 = df_rob["Calibrated_R2"].mean()
    std_r2 = df_rob["Calibrated_R2"].astype(float).std()

    print("\n[ Robustness Test Summary ]")
    print("-" * 55)
    print(f"Calibrated MAE Mean : {mean_mae:.5f} (Std Dev: {std_mae:.5e})")
    print(f"Calibrated R2 Mean  : {mean_r2:.5f} (Std Dev: {std_r2:.5e})")
    print("-" * 55)

    # Save to tables
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    df_rob.to_csv(os.path.join(tables_dir, "calibration_robustness.csv"), index=False)
    print(f"Saved calibration robustness results to {os.path.join(tables_dir, 'calibration_robustness.csv')}")

if __name__ == "__main__":
    main()

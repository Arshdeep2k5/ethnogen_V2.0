import os
import sys
import sqlite3
import numpy as np
import pandas as pd
from sklearn.model_selection import KFold
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from scipy.stats import pearsonr

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
TABLES_DIR = os.path.join(WORKSPACE_ROOT, "validation", "tables")

def main():
    print("==================================================")
    print(" EthnoGen - Fold-by-Fold Calibration Validation ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT predicted_pkd, vina_docking_score FROM discovery_ledger WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL", conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    y_true = df["true_pkd"].values
    y_raw = df["predicted_pkd"].values

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    records = []

    fold_idx = 1
    for train_idx, test_idx in kf.split(y_raw):
        # Fit calibration strictly on train fold
        lr = LinearRegression()
        lr.fit(y_raw[train_idx].reshape(-1, 1), y_true[train_idx])
        
        # Predict on test fold
        y_test_pred_raw = y_raw[test_idx]
        y_test_pred_cal = lr.predict(y_test_pred_raw.reshape(-1, 1))
        y_test_true = y_true[test_idx]

        # Calculate metrics for Raw
        mae_raw = mean_absolute_error(y_test_true, y_test_pred_raw)
        rmse_raw = np.sqrt(mean_squared_error(y_test_true, y_test_pred_raw))
        r2_raw = r2_score(y_test_true, y_test_pred_raw)
        pear_raw, _ = pearsonr(y_test_true, y_test_pred_raw)

        # Calculate metrics for Calibrated
        mae_cal = mean_absolute_error(y_test_true, y_test_pred_cal)
        rmse_cal = np.sqrt(mean_squared_error(y_test_true, y_test_pred_cal))
        r2_cal = r2_score(y_test_true, y_test_pred_cal)
        pear_cal, _ = pearsonr(y_test_true, y_test_pred_cal)

        records.append({
            "Fold": f"Fold {fold_idx}",
            "Slope": lr.coef_[0],
            "Intercept": lr.intercept_,
            "Raw_MAE": mae_raw,
            "Raw_RMSE": rmse_raw,
            "Raw_R2": r2_raw,
            "Raw_Pearson": pear_raw,
            "Calibrated_MAE": mae_cal,
            "Calibrated_RMSE": rmse_cal,
            "Calibrated_R2": r2_cal,
            "Calibrated_Pearson": pear_cal
        })
        fold_idx += 1

    df_folds = pd.DataFrame(records)
    
    # Calculate Mean and Std
    mean_row = {"Fold": "Mean"}
    std_row = {"Fold": "Std Dev"}
    for col in df_folds.columns:
        if col != "Fold":
            mean_row[col] = df_folds[col].mean()
            std_row[col] = df_folds[col].std()
            
    df_folds = pd.concat([df_folds, pd.DataFrame([mean_row, std_row])], ignore_index=True)
    
    os.makedirs(TABLES_DIR, exist_ok=True)
    df_folds.to_csv(os.path.join(TABLES_DIR, "fold_by_fold_metrics.csv"), index=False)
    print(f"Saved fold-by-fold metrics to {os.path.join(TABLES_DIR, 'fold_by_fold_metrics.csv')}")

    # Display summary table
    print("\n[ Fold-by-Fold Calibration Validation Results ]")
    print("-" * 115)
    print(f"{'Fold':<10} | {'Raw MAE':<10} | {'Cal MAE':<10} | {'Raw R²':<10} | {'Cal R²':<10} | {'Pearson':<10} | {'Slope':<10} | {'Intercept':<10}")
    print("-" * 115)
    for _, row in df_folds.iterrows():
        print(f"{row['Fold']:<10} | {row['Raw_MAE']:<10.4f} | {row['Calibrated_MAE']:<10.4f} | {row['Raw_R2']:<10.4f} | {row['Calibrated_R2']:<10.4f} | {row['Calibrated_Pearson']:<10.4f} | {row['Slope']:<10.4f} | {row['Intercept']:<10.4f}")
    print("-" * 115)

if __name__ == "__main__":
    main()

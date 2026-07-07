import os
import sys
import sqlite3
import numpy as np
import pandas as pd

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
TABLES_DIR = os.path.join(WORKSPACE_ROOT, "validation", "tables")

def main():
    print("==================================================")
    print(" EthnoGen Nexus - Conformal Uncertainty Estimation ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT predicted_pkd, vina_docking_score FROM discovery_ledger WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL", conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to calculate conformal uncertainty.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    y_true = df["true_pkd"].values
    y_raw = df["predicted_pkd"].values

    # Fit linear calibration
    from sklearn.linear_model import LinearRegression
    lr = LinearRegression()
    lr.fit(y_raw.reshape(-1, 1), y_true)
    y_calib = lr.predict(y_raw.reshape(-1, 1))

    # Conformal scores = absolute residuals of calibrated predictions
    residuals = np.abs(y_true - y_calib)

    # 1. Compute conformal quantiles
    q_90 = np.percentile(residuals, 90.0)
    q_95 = np.percentile(residuals, 95.0)

    print("\n[ Conformal Conformal Scores Quantiles ]")
    print("-" * 55)
    print(f"90% Confidence Interval half-width (q_90): {q_90:.4f} pKd units")
    print(f"95% Confidence Interval half-width (q_95): {q_95:.4f} pKd units")
    print("-" * 55)

    # 2. Evaluate coverage on independent biological validation dataset
    bio_path = os.path.join(TABLES_DIR, "biological_validation.csv")
    if os.path.exists(bio_path):
        df_bio = pd.read_csv(bio_path)
        y_bio_true = df_bio["Experimental_pKd"].values
        y_bio_pred = df_bio["EGNN_Predicted_pKd"].values
        
        # We apply the same conformal intervals to the external dataset
        in_90 = np.abs(y_bio_true - y_bio_pred) <= q_90
        in_95 = np.abs(y_bio_true - y_bio_pred) <= q_95
        
        coverage_90 = np.mean(in_90) * 100
        coverage_95 = np.mean(in_95) * 100
        
        print("\n[ Empirical Coverage on External Benchmark (n=80) ]")
        print("-" * 55)
        print(f"90% Conformal Interval Coverage: {coverage_90:.2f}% (Expected: 90.0%)")
        print(f"95% Conformal Interval Coverage: {coverage_95:.2f}% (Expected: 95.0%)")
        print("-" * 55)
        
        # Save to csv
        df_unc = pd.DataFrame([{
            "Confidence_Level": 90,
            "Interval_HalfWidth": q_90,
            "Empirical_Coverage_Pct": coverage_90
        }, {
            "Confidence_Level": 95,
            "Interval_HalfWidth": q_95,
            "Empirical_Coverage_Pct": coverage_95
        }])
        df_unc.to_csv(os.path.join(TABLES_DIR, "conformal_uncertainty.csv"), index=False)
        print(f"Saved conformal uncertainty data to {os.path.join(TABLES_DIR, 'conformal_uncertainty.csv')}")

if __name__ == "__main__":
    main()

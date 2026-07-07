import os
import sys
import sqlite3
import pandas as pd
import numpy as np

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
TABLES_DIR = os.path.join(WORKSPACE_ROOT, "validation", "tables")

def main():
    print("==================================================")
    print(" EthnoGen Nexus - Exhaustive Threshold Sweep Analysis ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT predicted_pkd, vina_docking_score FROM discovery_ledger WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL", conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to perform threshold sweep.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    y_true = df["true_pkd"].values
    y_egnn_raw = df["predicted_pkd"].values

    # Fit linear calibration to get calibrated predictions
    from sklearn.linear_model import LinearRegression
    lr = LinearRegression()
    lr.fit(y_egnn_raw.reshape(-1, 1), y_true)
    y_calib = lr.predict(y_egnn_raw.reshape(-1, 1))

    # Definition of a true lead: true pKd >= 5.84 (corresponds to Vina score <= -8.0 kcal/mol)
    active_threshold = 5.84
    y_true_bin = (y_true >= active_threshold).astype(int)
    n_actives = np.sum(y_true_bin)

    # Operational latency parameters (ms)
    t_cpu_safety = 13.522
    t_solubility = 1.160
    t_conformer = 53.857
    t_egnn = 655.617
    t_vina = 45000.0  # Real Vina docking duration (ms)
    t_synthesis = 4.027

    n_total = len(df)
    
    # We sweep the calibrated threshold from 4.0 to 6.2 in steps of 0.1
    thresholds = np.arange(4.0, 6.3, 0.1)
    records = []

    for t in thresholds:
        # Prediction passes if calibrated predicted pKd >= t
        y_pred_bin = (y_calib >= t).astype(int)
        
        tp = np.sum((y_pred_bin == 1) & (y_true_bin == 1))
        fp = np.sum((y_pred_bin == 1) & (y_true_bin == 0))
        tn = np.sum((y_pred_bin == 0) & (y_true_bin == 0))
        fn = np.sum((y_pred_bin == 0) & (y_true_bin == 1))
        
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0
        
        dockings_avoided = tn + fn
        dockings_avoided_pct = (dockings_avoided / n_total) * 100
        
        # Calculate simulated runtime
        # All molecules go through CPU safety, Solubility, Conformation, EGNN
        # Only those that pass EGNN (y_pred_bin == 1) go through Vina Docking & Retrosynthesis
        n_docked = np.sum(y_pred_bin == 1)
        
        rt_ms = (n_total * (t_cpu_safety + t_solubility + t_conformer + t_egnn)) + (n_docked * (t_vina + t_synthesis))
        rt_sec = rt_ms / 1000.0
        
        # Compute savings relative to "Dock Everything" (which docks all n_total)
        rt_de_ms = n_total * (t_cpu_safety + t_solubility + t_conformer + t_egnn + t_vina + t_synthesis)
        rt_de_sec = rt_de_ms / 1000.0
        compute_savings_pct = (1.0 - (rt_sec / rt_de_sec)) * 100
        
        records.append({
            "Threshold": t,
            "Precision": precision,
            "Recall": recall,
            "F1": f1,
            "Dockings_Avoided": int(dockings_avoided),
            "Dockings_Avoided_Pct": dockings_avoided_pct,
            "Leads_Recovered": int(tp),
            "Runtime_Seconds": rt_sec,
            "Compute_Savings_Pct": compute_savings_pct
        })

    df_res = pd.DataFrame(records)
    df_res.to_csv(os.path.join(TABLES_DIR, "comprehensive_threshold_sweep.csv"), index=False)
    print(f"Saved comprehensive threshold sweep to {os.path.join(TABLES_DIR, 'comprehensive_threshold_sweep.csv')}")

    # Display comparison
    print("\n[ Threshold Sensitivity Sweep Comparison ]")
    print("-" * 115)
    print(f"{'Threshold':<10} | {'Precision':<10} | {'Recall':<10} | {'F1':<10} | {'Dock Avoided (%)':<18} | {'Leads Found':<12} | {'Savings %':<10}")
    print("-" * 115)
    for _, row in df_res.iterrows():
        print(f"{row['Threshold']:<10.2f} | {row['Precision']:<10.3f} | {row['Recall']:<10.3f} | {row['F1']:<10.3f} | {row['Dockings_Avoided_Pct']:<18.2f} | {row['Leads_Recovered']:<12.0f} | {row['Compute_Savings_Pct']:<10.2f}")
    print("-" * 115)

if __name__ == "__main__":
    main()

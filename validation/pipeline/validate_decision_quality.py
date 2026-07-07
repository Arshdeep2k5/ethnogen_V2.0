import os
import sys
import sqlite3
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# Ensure we run from the project root
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DB_PATH = os.path.join(WORKSPACE_ROOT, "drugbank.db")
if not os.path.exists(DB_PATH):
    DB_PATH = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Decision Quality Validation ")
    print("==================================================")

    if not os.path.exists(DB_PATH):
        print(f"Error: Database not found at {DB_PATH}")
        return

    # 1. Load screening dataset
    conn = sqlite3.connect(DB_PATH)
    query = """
        SELECT molecule_id, predicted_pkd, qed_score, logs_solubility,
               herg_flag, cyp3a4_flag, cyp2d6_flag, serotonin_flag,
               vina_docking_score, synthesis_steps, sa_score
        FROM discovery_ledger
        WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to run decision quality validation.")
        return

    print(f"Loaded {len(df)} docked records for decision quality analysis.")

    # Convert Vina Score (kcal/mol) to true pKd
    df["true_pkd"] = -df["vina_docking_score"] / 1.37

    # Fit linear calibration for EGNN
    X = df["predicted_pkd"].values.reshape(-1, 1)
    y = df["true_pkd"].values
    lr = LinearRegression()
    lr.fit(X, y)
    df["calibrated_predicted_pkd"] = lr.predict(X)

    # Define the ground truth "Good Lead" (binder with Vina <= -8.0, safe, and synthesizable)
    df["passes_safety"] = (
        (df["herg_flag"] == 0) &
        (df["cyp3a4_flag"] == 0) &
        (df["cyp2d6_flag"] == 0) &
        (df["serotonin_flag"] == 0) &
        (df["logs_solubility"] >= -5.0) &
        (df["qed_score"] >= 0.5)
    )
    df["passes_vina"] = df["vina_docking_score"] <= -8.0
    df["passes_synthesis"] = (
        (df["synthesis_steps"].notna() & (df["synthesis_steps"] <= 3)) |
        (df["sa_score"].notna() & (df["sa_score"] <= 4.0))
    )
    
    # Ground Truth: A candidate is a true positive lead if it is safe, binds strongly, and is synthesizable
    df["ground_truth_lead"] = df["passes_safety"] & df["passes_vina"] & df["passes_synthesis"]
    n_true_leads = df["ground_truth_lead"].sum()
    print(f"Total verified ground-truth leads in dataset: {n_true_leads} (out of {len(df)})")

    # Define gate conditions
    gates = {
        "S-2: QED Gate": df["qed_score"] >= 0.5,
        "S-3a: hERG Gate": df["herg_flag"] == 0,
        "S-3b: CYP Gate": (df["cyp3a4_flag"] == 0) & (df["cyp2d6_flag"] == 0),
        "S-4: Serotonin Gate": df["serotonin_flag"] == 0,
        "S-4.5: Solubility Gate": df["logs_solubility"] >= -5.0,
        "S-6: EGNN Gate (Raw >= 7.0)": df["predicted_pkd"] >= 7.0,
        "S-6: EGNN Gate (Calibrated >= 5.60)": df["calibrated_predicted_pkd"] >= 5.6,
        "S-8: Synthesis Gate": df["passes_synthesis"]
    }

    quality_records = []

    print("\n[ Funnel Gate Quality Metrics ]")
    print("-" * 125)
    print(f"{'Gate Name':<35} | {'TP':<5} | {'FP':<5} | {'TN':<5} | {'FN':<5} | {'Precision':<10} | {'Recall':<8} | {'Specificity':<11} | {'FRR':<8} | {'FAR':<8}")
    print("-" * 125)

    for name, pred_pass in gates.items():
        # TP: predicted pass, is true lead
        tp = ((pred_pass == True) & (df["ground_truth_lead"] == True)).sum()
        # FP: predicted pass, is NOT true lead
        fp = ((pred_pass == True) & (df["ground_truth_lead"] == False)).sum()
        # TN: predicted fail, is NOT true lead
        tn = ((pred_pass == False) & (df["ground_truth_lead"] == False)).sum()
        # FN: predicted fail, is true lead (false rejection!)
        fn = ((pred_pass == False) & (df["ground_truth_lead"] == True)).sum()

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
        frr = fn / (tp + fn) if (tp + fn) > 0 else 0.0  # False Rejection Rate
        far = fp / (tn + fp) if (tn + fp) > 0 else 0.0  # False Acceptance Rate

        print(f"{name:<35} | {tp:<5} | {fp:<5} | {tn:<5} | {fn:<5} | {precision:<10.3f} | {recall:<8.3f} | {specificity:<11.3f} | {frr:<8.3f} | {far:<8.3f}")

        # Enrichment: compare Vina scores
        avg_vina_pass = df[pred_pass]["vina_docking_score"].mean() if pred_pass.sum() > 0 else np.nan
        avg_vina_fail = df[~pred_pass]["vina_docking_score"].mean() if (~pred_pass).sum() > 0 else np.nan

        quality_records.append({
            "Gate": name,
            "TP": int(tp),
            "FP": int(fp),
            "TN": int(tn),
            "FN": int(fn),
            "Precision": precision,
            "Recall": recall,
            "Specificity": specificity,
            "FRR": frr,
            "FAR": far,
            "AvgVinaPass": avg_vina_pass,
            "AvgVinaFail": avg_vina_fail
        })

    # Save to tables
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    df_quality = pd.DataFrame(quality_records)
    df_quality.to_csv(os.path.join(tables_dir, "decision_quality.csv"), index=False)
    print(f"\nSaved decision quality results to {os.path.join(tables_dir, 'decision_quality.csv')}")

    # Lead Enrichment Summary
    print("\n[ Lead Enrichment: Avg Vina Score (kcal/mol) of Passed vs. Rejected Candidates ]")
    print("-" * 90)
    print(f"{'Gate Name':<35} | {'Passed (Avg Vina)':<20} | {'Rejected (Avg Vina)':<20} | {'Score Shift':<12}")
    print("-" * 90)
    for _, row in df_quality.iterrows():
        shift = row["AvgVinaPass"] - row["AvgVinaFail"]
        print(f"{row['Gate']:<35} | {row['AvgVinaPass']:<20.3f} | {row['AvgVinaFail']:<20.3f} | {shift:<12.3f}")
    print("-" * 90)

if __name__ == "__main__":
    main()

import os
import sys
import sqlite3
import numpy as np
import pandas as pd

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
TABLES_DIR = os.path.join(WORKSPACE_ROOT, "validation", "tables")

def main():
    print("==================================================")
    print(" EthnoGen Nexus - ML Error & Residual Analysis ")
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
        SELECT molecule_id, seed_name, canonical_smiles, predicted_pkd, vina_docking_score
        FROM discovery_ledger
        WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to perform error analysis.")
        return

    df["true_pkd"] = -df["vina_docking_score"] / 1.37

    # Fit linear calibration to obtain calibrated predictions
    X = df["predicted_pkd"].values.reshape(-1, 1)
    y = df["true_pkd"].values
    from sklearn.linear_model import LinearRegression
    lr = LinearRegression()
    lr.fit(X, y)
    df["calibrated_predicted_pkd"] = lr.predict(X)
    
    # Calculate residuals (True - Predicted)
    df["residual"] = df["true_pkd"] - df["calibrated_predicted_pkd"]
    df["abs_error"] = df["residual"].abs()

    # 2. Extract Easiest, Hardest, and Largest Errors
    df_sorted = df.sort_values(by="abs_error")
    
    # Easiest (Top 5 lowest absolute error)
    easiest = df_sorted.head(5)[["molecule_id", "seed_name", "canonical_smiles", "true_pkd", "calibrated_predicted_pkd", "residual", "abs_error"]]
    easiest["Error_Type"] = "Easiest"
    
    # Hardest / Largest Errors (Top 5 highest absolute error)
    hardest = df_sorted.tail(5)[["molecule_id", "seed_name", "canonical_smiles", "true_pkd", "calibrated_predicted_pkd", "residual", "abs_error"]]
    hardest["Error_Type"] = "Hardest"

    errors_combined = pd.concat([easiest, hardest])
    errors_combined.to_csv(os.path.join(TABLES_DIR, "prediction_errors.csv"), index=False)
    print(f"Saved Easiest/Hardest error cases to {os.path.join(TABLES_DIR, 'prediction_errors.csv')}")

    # 3. Generate Scatter Data for Plotting (True vs Predicted, Residual vs Predicted)
    scatter_data = df[["molecule_id", "true_pkd", "calibrated_predicted_pkd", "residual"]]
    scatter_data.to_csv(os.path.join(TABLES_DIR, "residual_scatter_data.csv"), index=False)
    print(f"Saved residual scatter data to {os.path.join(TABLES_DIR, 'residual_scatter_data.csv')}")

    # 4. Generate Histogram Bin Counts for Residual Distribution
    counts, bin_edges = np.histogram(df["residual"].values, bins=15)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    df_hist = pd.DataFrame({
        "Bin_Center": bin_centers,
        "Bin_Lower": bin_edges[:-1],
        "Bin_Upper": bin_edges[1:],
        "Count": counts
    })
    df_hist.to_csv(os.path.join(TABLES_DIR, "residual_histogram_bins.csv"), index=False)
    print(f"Saved residual histogram bins to {os.path.join(TABLES_DIR, 'residual_histogram_bins.csv')}")

    # Print summary of easiest and hardest cases
    print("\n[ ML Model Error Case Analysis ]")
    print("-" * 110)
    print(f"{'Type':<8} | {'Molecule ID':<18} | {'True pKd':<8} | {'Calibrated Pred':<15} | {'Residual':<8} | {'Abs Error':<10}")
    print("-" * 110)
    for _, row in easiest.iterrows():
        print(f"Easiest  | {row['molecule_id']:<18} | {row['true_pkd']:<8.4f} | {row['calibrated_predicted_pkd']:<15.4f} | {row['residual']:<8.4f} | {row['abs_error']:<10.4f}")
    print("-" * 110)
    for _, row in hardest.iterrows():
        print(f"Hardest  | {row['molecule_id']:<18} | {row['true_pkd']:<8.4f} | {row['calibrated_predicted_pkd']:<15.4f} | {row['residual']:<8.4f} | {row['abs_error']:<10.4f}")
    print("-" * 110)

if __name__ == "__main__":
    main()

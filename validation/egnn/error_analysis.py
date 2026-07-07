import os
import sys
import sqlite3
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors, AllChem, DataStructs

# Ensure project root is in path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)

def main():
    print("==================================================")
    print("      EthnoGen Nexus v2.1 - EGNN Error Analysis   ")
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
        SELECT molecule_id, canonical_smiles, predicted_pkd, vina_docking_score, seed_smiles
        FROM discovery_ledger
        WHERE vina_docking_score IS NOT NULL AND predicted_pkd IS NOT NULL
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        print("No screening data available in discovery_ledger to analyze errors.")
        return

    # Convert Vina to True pKd
    df["true_pkd"] = -df["vina_docking_score"] / 1.37
    
    # Simple linear calibration model fit on whole dataset to get calibrated residuals
    X_val = df["predicted_pkd"].values.reshape(-1, 1)
    y_val = df["true_pkd"].values
    from sklearn.linear_model import LinearRegression
    lr = LinearRegression()
    lr.fit(X_val, y_val)
    df["calibrated_predicted_pkd"] = lr.predict(X_val)
    
    # Calculate Prediction Error (residual)
    df["residual"] = df["true_pkd"] - df["calibrated_predicted_pkd"]
    df["abs_error"] = df["residual"].abs()

    print("Computing molecular properties for error analysis...")
    mws = []
    tpsas = []
    rot_bonds = []
    logps = []
    similarities = []

    for idx, row in df.iterrows():
        smi = row["canonical_smiles"]
        seed_smi = row["seed_smiles"]
        
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            mws.append(np.nan)
            tpsas.append(np.nan)
            rot_bonds.append(np.nan)
            logps.append(np.nan)
            similarities.append(np.nan)
            continue

        # Descriptors
        mws.append(Descriptors.MolWt(mol))
        tpsas.append(Descriptors.TPSA(mol))
        rot_bonds.append(Descriptors.NumRotatableBonds(mol))
        logps.append(Descriptors.MolLogP(mol))

        # Novelty check: similarity to seed precursor
        seed_mol = Chem.MolFromSmiles(seed_smi) if seed_smi else None
        if seed_mol:
            fp1 = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
            fp2 = AllChem.GetMorganFingerprintAsBitVect(seed_mol, 2, nBits=1024)
            sim = DataStructs.TanimotoSimilarity(fp1, fp2)
            similarities.append(sim)
        else:
            similarities.append(0.0)

    df["MW"] = mws
    df["TPSA"] = tpsas
    df["RotatableBonds"] = rot_bonds
    df["LogP"] = logps
    df["Novelty"] = 1.0 - np.array(similarities)  # 1 - Similarity represents Novelty

    df = df.dropna()

    # Define bins and analyze error per property range
    def analyze_by_bin(col, bins):
        df["bin"] = pd.cut(df[col], bins=bins)
        grouped = df.groupby("bin")["abs_error"].agg(["mean", "std", "count"]).reset_index()
        grouped["Property"] = col
        grouped = grouped.rename(columns={"bin": "BinRange", "mean": "MeanAbsError", "std": "StdError", "count": "Count"})
        return grouped

    # Analyze error against properties
    mw_bins = [0, 200, 350, 500, 750, 1000]
    tpsa_bins = [0, 50, 100, 150, 200, 300]
    rot_bins = [-1, 3, 6, 10, 15, 30]
    logp_bins = [-5, 0, 2, 4, 6, 10]
    nov_bins = [-0.1, 0.2, 0.4, 0.6, 0.8, 1.1]

    bin_data = pd.concat([
        analyze_by_bin("MW", mw_bins),
        analyze_by_bin("TPSA", tpsa_bins),
        analyze_by_bin("RotatableBonds", rot_bins),
        analyze_by_bin("LogP", logp_bins),
        analyze_by_bin("Novelty", nov_bins)
    ])

    print("\n[ Error Distribution by Property Bin ]")
    print("-" * 75)
    print(f"{'Property':<15} | {'Bin Range':<15} | {'Mean Error':<10} | {'Count':<6}")
    print("-" * 75)
    for _, row in bin_data.iterrows():
        print(f"{row['Property']:<15} | {str(row['BinRange']):<15} | {row['MeanAbsError']:<10.3f} | {row['Count']:<6}")
    print("-" * 75)

    # Save to tables/error_analysis.csv
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    bin_data.to_csv(os.path.join(tables_dir, "error_analysis.csv"), index=False)
    print(f"Saved error analysis data to {os.path.join(tables_dir, 'error_analysis.csv')}")

if __name__ == "__main__":
    main()

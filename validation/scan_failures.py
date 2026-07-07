import os
import json
import sqlite3
import pandas as pd

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def main():
    print("==================================================")
    print(" EthnoGen Nexus - Specific Failure Cases Ingestion ")
    print("==================================================")

    # 1. Look up screening records from database
    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    print(f"Connecting to database at {db_path}...")
    conn = sqlite3.connect(db_path)
    query = """
        SELECT molecule_id, canonical_smiles, qed_score, cyp3a4_flag, cyp2d6_flag, herg_flag, logs_solubility, serotonin_flag
        FROM discovery_ledger
        LIMIT 1000
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    # Identify specific failure cases
    pains_cases = []
    # PAINS check is run on RDKit FilterCatalog.
    # Catechol, Quinone are classic PAINS. Let's find molecules with catechol in their SMILES
    for _, row in df.iterrows():
        smi = row["canonical_smiles"]
        if "c1ccc(O)c(O)c1" in smi or "C1=CC(=C(C=C1" in smi:
            pains_cases.append(row)
            if len(pains_cases) >= 3:
                break

    qed_cases = df[df["qed_score"] < 0.5].head(3)
    sol_cases = df[df["logs_solubility"] < -5.0].head(3)
    cyp_cases = df[(df["cyp3a4_flag"] == 1) | (df["cyp2d6_flag"] == 1)].head(3)
    herg_cases = df[df["herg_flag"] == 1].head(3)

    print("\n[ PAINS Failure Cases (Catechol/Quinone patterns) ]")
    for r in pains_cases:
        print(f"ID: {r['molecule_id']} | SMILES: {r['canonical_smiles'][:60]}...")

    print("\n[ QED Failure Cases (<0.50) ]")
    for _, r in qed_cases.iterrows():
        print(f"ID: {r['molecule_id']} | QED: {r['qed_score']:.4f} | SMILES: {r['canonical_smiles'][:60]}...")

    print("\n[ Solubility Failure Cases (< -5.0 logS) ]")
    for _, r in sol_cases.iterrows():
        print(f"ID: {r['molecule_id']} | LogS: {r['logs_solubility']:.4f} | SMILES: {r['canonical_smiles'][:60]}...")

    print("\n[ CYP Safety Failure Cases (3A4/2D6 inhibitors) ]")
    for _, r in cyp_cases.iterrows():
        print(f"ID: {r['molecule_id']} | CYP3A4: {r['cyp3a4_flag']} | CYP2D6: {r['cyp2d6_flag']} | SMILES: {r['canonical_smiles'][:60]}...")

    print("\n[ hERG Safety Failure Cases (hERG blockers) ]")
    for _, r in herg_cases.iterrows():
        print(f"ID: {r['molecule_id']} | hERG: {r['herg_flag']} | SMILES: {r['canonical_smiles'][:60]}...")

if __name__ == "__main__":
    main()

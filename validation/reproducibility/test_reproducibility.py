import os
import sys
import json
import numpy as np
import pandas as pd
import scipy.stats as st

# Add project root and src to path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.target_ingestor import TargetIngestor
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import predict_affinity

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Phase 5 Reproducibility Test ")
    print("==================================================")

    # 1. Paths
    dataset_path = os.path.join(WORKSPACE_ROOT, "validation", "datasets", "biological_benchmark.json")
    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    if not os.path.exists(dataset_path):
        print(f"Error: Biological benchmark dataset not found at {dataset_path}")
        return

    with open(dataset_path, "r", encoding="utf-8") as f:
        benchmark = json.load(f)

    # Use first 3 targets to run faster
    test_items = benchmark[:3]
    print(f"Evaluating score stability across 10 runs for {len(test_items)} complexes...")

    ingestor = TargetIngestor(db_path=db_path)
    
    run_records = []
    
    for run_idx in range(1, 11):
        print(f"Executing Run {run_idx}/10...")
        run_predictions = {}
        
        for item in test_items:
            mol_id = item["molecule_id"]
            target_pdb_id = item["target_pdb_id"]
            smiles = item["canonical_smiles"]
            
            # Ingest target
            pdb_path = os.path.join(WORKSPACE_ROOT, f"{target_pdb_id.upper()}.pdb")
            if not os.path.exists(pdb_path):
                pdb_path = os.path.join(WORKSPACE_ROOT, f"{target_pdb_id.lower()}.pdb")
                
            try:
                t_info = ingestor.ingest_target(pdb_id=target_pdb_id, pdb_path=pdb_path)
                pocket_anchor = t_info["pocket_anchor"]
            except Exception as e:
                continue

            mol_obj = MoleculeObject(smiles=smiles, molecule_id=mol_id)
            
            try:
                generate_pocket_conformation(mol_obj, pocket_anchor)
                pred_pkd = predict_affinity(mol_obj, target_pdb_id, db_path=db_path, threshold=-100.0)
                run_predictions[f"{mol_id}_{target_pdb_id}"] = pred_pkd
            except Exception as e:
                run_predictions[f"{mol_id}_{target_pdb_id}"] = np.nan
                
        run_records.append(run_predictions)

    # Compile results
    df_runs = pd.DataFrame(run_records)
    df_runs.index = [f"Run_{i}" for i in range(1, 11)]

    # Compute mean, standard deviation, variance, and 95% CI per complex
    summary = []
    print("\n==================================================")
    print("          Score Stability Summary (pKd)           ")
    print("==================================================")
    print(f"{'Complex':<25} | {'Mean':<8} | {'Std Dev':<8} | {'Variance':<8} | {'95% CI':<15}")
    print("-" * 75)
    
    for col in df_runs.columns:
        col_data = df_runs[col].dropna().values
        mean_val = np.mean(col_data)
        std_val = np.std(col_data)
        var_val = np.var(col_data)
        
        # 95% Confidence Interval
        if std_val == 0 or len(col_data) < 2:
            ci_low, ci_high = mean_val, mean_val
        else:
            ci_low, ci_high = st.t.interval(0.95, len(col_data)-1, loc=mean_val, scale=st.sem(col_data))
            
        print(f"{col:<25} | {mean_val:<8.4f} | {std_val:<8.4f} | {var_val:<8.4f} | [{ci_low:.4f}, {ci_high:.4f}]")
        summary.append({
            "Complex": col,
            "Mean_pKd": mean_val,
            "StdDev": std_val,
            "Variance": var_val,
            "CI_Lower": ci_low,
            "CI_Upper": ci_high
        })

    # Save to tables
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    df_summary = pd.DataFrame(summary)
    df_summary.to_csv(os.path.join(tables_dir, "reproducibility_summary.csv"), index=False)
    print(f"\nSaved reproducibility results to {os.path.join(tables_dir, 'reproducibility_summary.csv')}")

if __name__ == "__main__":
    main()

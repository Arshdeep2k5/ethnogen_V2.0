import os
import sys
import json
import time
import sqlite3
import pandas as pd
import numpy as np
import traceback

# Add project root and src to path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# ──────────────────────────────────────────────────────────────────────
# DYNAMIC PYTHON PATCH: Add workspace attribute to DeviceConfig
# This resolves the 'DeviceConfig object has no attribute workspace' error
# ──────────────────────────────────────────────────────────────────────
import ethnogen_nexus.core.device_config as dc
from ethnogen_nexus.core.config import BASE_DIR
_orig_resolve_config = dc.resolve_config
dc.resolve_config = lambda: type('PatchedConfig', (), {**_orig_resolve_config().__dict__, 'workspace': str(BASE_DIR)})()

from ethnogen_nexus.pipeline.funnel import CascadingFunnel
from ethnogen_nexus.core.config import AYUR_SEEDS_PATH

def run_funnel_simulation(smiles_list, raw_s6_threshold=7.0):
    funnel = CascadingFunnel()
    
    stages_reached = {
        "S-0: Generation": 0,
        "S-1: PAINS": 0,
        "S-2: QED": 0,
        "S-3: GAT CYP Safety": 0,
        "S-4: GAT EthnoGen": 0,
        "S-4.5: Solubility Gate": 0,
        "S-5: 3D Conformation": 0,
        "S-6: 3D EGNN Affinity": 0,
        "S-7: AutoDock Vina": 0,
        "S-8: Retrosynthesis Routing": 0,
        "VERIFIED": 0
    }

    target_pdb_id = "6LU7"
    target_protein_name = "SARS-CoV-2 Main Protease"
    
    # We patch predict_affinity inside the funnel module namespace directly
    import ethnogen_nexus.pipeline.funnel as funnel_module
    _orig_predict_affinity = funnel_module.predict_affinity
    funnel_module.predict_affinity = lambda mol_obj, target_pdb_id, db_path="drugbank.db", model_path=None: _orig_predict_affinity(mol_obj, target_pdb_id, db_path=db_path, model_path=model_path, threshold=raw_s6_threshold)

    print(f"Running funnel simulation on {len(smiles_list)} molecules with raw S-6 threshold = {raw_s6_threshold:.2f}...")
    
    for idx, smiles in enumerate(smiles_list):
        if (idx + 1) % 100 == 0:
            print(f"  Processed {idx + 1}/{len(smiles_list)} molecules...")
            
        try:
            record = funnel.execute_funnel(
                smiles=smiles,
                botanical_precursor="Precursor",
                seed_name=f"Mol_{idx}",
                seed_smiles=smiles,
                target_pdb_id=target_pdb_id,
                target_protein_name=target_protein_name
            )

            status = record.get("status")
            rej_stage = record.get("rejection_stage")

            # Track stages reached
            stages_reached["S-0: Generation"] += 1
            
            if rej_stage == "CANONICALIZATION":
                continue
                
            stages_reached["S-1: PAINS"] += 1
            if rej_stage == "S-1: PAINS": continue
            
            stages_reached["S-2: QED"] += 1
            if rej_stage == "S-2: QED": continue
            
            stages_reached["S-3: GAT CYP Safety"] += 1
            if rej_stage == "S-3: GAT CYP Safety": continue
            
            stages_reached["S-4: GAT EthnoGen"] += 1
            if rej_stage == "S-4: GAT EthnoGen": continue
            
            stages_reached["S-4.5: Solubility Gate"] += 1
            if rej_stage == "S-4.5: Solubility Gate": continue
            
            stages_reached["S-5: 3D Conformation"] += 1
            if rej_stage == "S-5: 3D Conformation": continue
            
            stages_reached["S-6: 3D EGNN Affinity"] += 1
            if rej_stage == "S-6: 3D EGNN Affinity": continue
            
            stages_reached["S-7: AutoDock Vina"] += 1
            if rej_stage == "S-7: AutoDock Vina": continue
            
            stages_reached["S-8: Retrosynthesis Routing"] += 1
            if rej_stage == "S-8: Retrosynthesis Routing": continue
            
            if status == "VERIFIED":
                stages_reached["VERIFIED"] += 1

        except Exception as e:
            print(f"  [ERROR] Pipeline failed on seed {idx}: {e}")
            traceback.print_exc()

    # Restore predict_affinity
    funnel_module.predict_affinity = _orig_predict_affinity
    return stages_reached

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Phase 1 Funnel Validation ")
    print("==================================================")

    # 1. Load Candidates
    if not os.path.exists(AYUR_SEEDS_PATH):
        print(f"Error: Ayurvedic seeds not found at {AYUR_SEEDS_PATH}")
        return

    with open(AYUR_SEEDS_PATH, "r", encoding="utf-8") as f:
        seeds = json.load(f)

    unique_smiles = set()
    for s in seeds:
        smi = s.get("canonical_smiles")
        if smi:
            unique_smiles.add(smi)

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        query = "SELECT DISTINCT canonical_smiles FROM discovery_ledger"
        df_db = pd.read_sql_query(query, conn)
        conn.close()
        for smi in df_db["canonical_smiles"].values:
            unique_smiles.add(smi)
            if len(unique_smiles) >= 1000:
                break

    smiles_list = list(unique_smiles)[:1000]
    print(f"Loaded {len(smiles_list)} unique candidates for high-throughput screening funnel validation.")

    # 2. Run simulation under S-6 Default Threshold = 7.0 (Raw)
    stages_default = run_funnel_simulation(smiles_list, raw_s6_threshold=7.0)

    # 3. Run simulation under S-6 Calibrated Threshold = 5.60 (which is raw equivalent 3.03)
    stages_calibrated = run_funnel_simulation(smiles_list, raw_s6_threshold=3.03)

    # Save results to tables
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    
    funnel_data = []
    
    # Process S-6 Default
    prev_val = len(smiles_list)
    for stage, count in stages_default.items():
        attrition = prev_val - count
        pct_survived = (count / len(smiles_list)) * 100
        funnel_data.append({
            "Stage": stage,
            "Survived_Default": count,
            "SurvivalRatePct_Default": pct_survived,
            "Dropped_Default": attrition
        })
        prev_val = count
        
    # Process S-6 Calibrated
    prev_val = len(smiles_list)
    for idx, (stage, count) in enumerate(stages_calibrated.items()):
        attrition = prev_val - count
        pct_survived = (count / len(smiles_list)) * 100
        funnel_data[idx].update({
            "Survived_Calibrated": count,
            "SurvivalRatePct_Calibrated": pct_survived,
            "Dropped_Calibrated": attrition
        })
        prev_val = count

    df_funnel = pd.DataFrame(funnel_data)
    df_funnel.to_csv(os.path.join(tables_dir, "funnel_attrition.csv"), index=False)
    print(f"\nSaved attrition table to {os.path.join(tables_dir, 'funnel_attrition.csv')}")

    # Display Summary
    print("\n==================================================")
    print("         Screening Funnel Attrition Comparison     ")
    print("==================================================")
    print(f"{'Stage':<30} | {'Default Survived':<18} | {'Calibrated Survived':<20}")
    print("-" * 75)
    for _, row in df_funnel.iterrows():
        print(f"{row['Stage']:<30} | {row['Survived_Default']:<4} ({row['SurvivalRatePct_Default']:6.2f}%) | {row['Survived_Calibrated']:<4} ({row['SurvivalRatePct_Calibrated']:6.2f}%)")
    print("==================================================")

if __name__ == "__main__":
    main()

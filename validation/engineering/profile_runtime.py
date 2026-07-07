import os
import sys
import time
import json
import numpy as np
import pandas as pd

# Add project root and src to path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_1_to_4_safety import run_safety_cascade
from ethnogen_nexus.pipeline.funnel import CascadingFunnel
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import predict_affinity
from ethnogen_nexus.pipeline.stage_7_vina import run_vina_docking
from ethnogen_nexus.pipeline.stage_8_synthesis import check_synthesis_route
from ethnogen_nexus.core.config import AYUR_SEEDS_PATH

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Phase 1.3 Latency Profiler ")
    print("==================================================")

    if not os.path.exists(AYUR_SEEDS_PATH):
        print(f"Error: Seeds path not found at {AYUR_SEEDS_PATH}")
        return

    with open(AYUR_SEEDS_PATH, "r", encoding="utf-8") as f:
        seeds = json.load(f)

    # Profile on 5 representative seeds to get stable latencies without long runtimes
    test_seeds = seeds[:5]
    
    target_pdb_id = "6LU7"
    pocket_anchor = (-10.0, 13.0, 67.8)  # standard 6LU7 anchor

    stage_latencies = {
        "S-1..S-4 (CPU Safety GAT)": [],
        "S-4.5 (Solubility Gate)": [],
        "S-5 (3D Conformation)": [],
        "S-6 (3D EGNN Affinity)": [],
        "S-7 (Vina Docking - Mock)": [],
        "S-8 (Retrosynthesis)": []
    }

    cf = CascadingFunnel()

    print(f"Profiling per-stage latency on {len(test_seeds)} molecules...")

    for idx, seed in enumerate(test_seeds):
        smiles = seed["canonical_smiles"]
        name = seed.get("seed_name", f"Seed_{idx}")
        print(f"  Profiling molecule {idx+1}: {name}...")

        # Time S-1..S-4 Safety Funnel
        start = time.time()
        safety = run_safety_cascade(smiles)
        stage_latencies["S-1..S-4 (CPU Safety GAT)"].append((time.time() - start) * 1000) # ms

        # Prep MoleculeObject
        mol = Chem_mol = None
        from rdkit import Chem
        mol = Chem.MolFromSmiles(smiles)
        mol_obj = MoleculeObject(smiles=smiles, conformer_3d=mol, molecule_id=name)

        # Time S-4.5 Solubility
        start = time.time()
        props = cf.calculate_physicochemical_properties(mol)
        stage_latencies["S-4.5 (Solubility Gate)"].append((time.time() - start) * 1000) # ms

        # Time S-5 Conformation
        start = time.time()
        try:
            generate_pocket_conformation(mol_obj, pocket_anchor)
            stage_latencies["S-5 (3D Conformation)"].append((time.time() - start) * 1000) # ms
        except Exception:
            pass

        # Time S-6 EGNN
        start = time.time()
        try:
            # Bypass gate rejection via low threshold
            predict_affinity(mol_obj, target_pdb_id, threshold=-100.0)
            stage_latencies["S-6 (3D EGNN Affinity)"].append((time.time() - start) * 1000) # ms
        except Exception:
            pass

        # Time S-7 Vina (Mock mode for speed and safety)
        start = time.time()
        try:
            run_vina_docking(mol_obj, pocket_anchor, target_pdb_id, mock_mode=True)
            stage_latencies["S-7 (Vina Docking - Mock)"].append((time.time() - start) * 1000) # ms
        except Exception:
            pass

        # Time S-8 Synthesis
        start = time.time()
        try:
            check_synthesis_route(mol_obj, smiles)
            stage_latencies["S-8 (Retrosynthesis)"].append((time.time() - start) * 1000) # ms
        except Exception:
            pass

    # Calculate average latencies
    profile_results = []
    print("\n==================================================")
    print("             Per-Stage Latency Profile            ")
    print("==================================================")
    print(f"{'Funnel Stage':<30} | {'Avg Latency (ms)':<18}")
    print("-" * 52)
    for stage, times in stage_latencies.items():
        avg_time = np.mean(times) if times else 0.0
        print(f"{stage:<30} | {avg_time:<18.3f}")
        profile_results.append({
            "Stage": stage,
            "AvgLatencyMs": avg_time
        })
    print("==================================================")

    # Save to tables/per_stage_runtime.csv
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    df_lat = pd.DataFrame(profile_results)
    df_lat.to_csv(os.path.join(tables_dir, "per_stage_runtime.csv"), index=False)
    print(f"Saved latency profile table to {os.path.join(tables_dir, 'per_stage_runtime.csv')}")

if __name__ == "__main__":
    main()

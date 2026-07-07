import os
import sys
import pandas as pd
import numpy as np

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
TABLES_DIR = os.path.join(WORKSPACE_ROOT, "validation", "tables")

def main():
    print("==================================================")
    print(" EthnoGen Nexus - Gate Contributions Analysis ")
    print("==================================================")

    funnel_path = os.path.join(TABLES_DIR, "funnel_attrition.csv")
    if not os.path.exists(funnel_path):
        print(f"Error: Funnel attrition table not found at {funnel_path}")
        return

    df_fun = pd.read_csv(funnel_path)

    # Operational latency parameters (ms) based on real hardware profile:
    # CPU: S-1..S-4: 13.5 ms, Solubility: 1.1 ms
    # GPU/Heavy: Conformation: 53.9 ms, EGNN: 655.6 ms, Real Vina: 45,000 ms (45 s)
    t_cpu_safety = 13.522
    t_solubility = 1.160
    t_conformer = 53.857
    t_egnn = 655.617
    t_vina = 45000.0  # Real Vina docking duration (s -> ms)

    n_total = 1000
    
    # Extract survived counts for calibrated
    # Row mapping:
    # 0: S-0: Generation
    # 1: S-1: PAINS
    # 2: S-2: QED
    # 3: S-3: GAT CYP Safety
    # 4: S-4: GAT EthnoGen
    # 5: S-4.5: Solubility Gate
    # 6: S-5: 3D Conformation
    # 7: S-6: 3D EGNN Affinity
    # 8: S-7: AutoDock Vina
    # 9: S-8: Retrosynthesis Routing
    # 10: VERIFIED
    survived = df_fun["Survived_Calibrated"].values
    
    # Correct rejections at each gate:
    rej_pains = survived[1] - survived[2]
    rej_qed = survived[2] - survived[3]
    rej_cyp = survived[3] - survived[4]
    rej_ethno = survived[4] - survived[5]
    rej_solubility = survived[5] - survived[6]
    rej_conformer = survived[6] - survived[7]
    rej_egnn = survived[7] - survived[8]
    rej_vina = survived[8] - survived[9]
    rej_synthesis = survived[9] - survived[10]
    
    rejections = {
        "S-1: PAINS": (rej_pains, t_solubility + t_conformer + t_egnn + t_vina),
        "S-2: QED": (rej_qed, t_solubility + t_conformer + t_egnn + t_vina),
        "S-3: CYP Safety": (rej_cyp, t_conformer + t_egnn + t_vina),
        "S-4: EthnoGen Safety": (rej_ethno, t_conformer + t_egnn + t_vina),
        "S-4.5: Solubility": (rej_solubility, t_conformer + t_egnn + t_vina),
        "S-5: Conformation": (rej_conformer, t_egnn + t_vina),
        "S-6: EGNN Affinity (Calibrated)": (rej_egnn, t_vina),
        "S-7: Vina Docking": (rej_vina, 0.0),
        "S-8: Retrosynthesis": (rej_synthesis, 0.0)
    }

    records = []
    cum_ms_saved = 0.0
    cum_dockings_saved = 0

    for gate, (rej, time_saved_per_mol) in rejections.items():
        workload_removed_pct = (rej / n_total) * 100
        gate_ms_saved = rej * time_saved_per_mol
        cum_ms_saved += gate_ms_saved
        
        # If rejected before S-7, we saved a physical Vina run
        dockings_saved = rej if time_saved_per_mol >= t_vina else 0
        cum_dockings_saved += dockings_saved
        
        # GPU hours saved (conformation + EGNN + Vina are GPU-routed)
        gpu_ms_saved = rej * (time_saved_per_mol - t_solubility) if time_saved_per_mol > t_solubility else 0
        gpu_hours_saved = (gpu_ms_saved / (1000 * 3600))
        
        records.append({
            "Gate": gate,
            "MoleculesRemoved": int(rej),
            "WorkloadRemovedPct": workload_removed_pct,
            "RuntimeSavedSeconds": gate_ms_saved / 1000.0,
            "CumulativeRuntimeSavedSeconds": cum_ms_saved / 1000.0,
            "DockingsSaved": int(dockings_saved),
            "CumulativeDockingsSaved": int(cum_dockings_saved),
            "GPUHoursSaved": gpu_hours_saved
        })

    df_contrib = pd.DataFrame(records)
    df_contrib.to_csv(os.path.join(TABLES_DIR, "gate_contributions.csv"), index=False)
    print(f"Saved gate contributions analysis to {os.path.join(TABLES_DIR, 'gate_contributions.csv')}")

    # Display contribution table
    print("\n[ Gate Contribution Analysis ]")
    print("-" * 115)
    print(f"{'Gate Name':<35} | {'Mols Removed':<12} | {'Workload %':<10} | {'Vina Saved':<10} | {'Cum Vina Saved':<14} | {'GPU Hours Saved':<15}")
    print("-" * 115)
    for _, row in df_contrib.iterrows():
        print(f"{row['Gate']:<35} | {row['MoleculesRemoved']:<12} | {row['WorkloadRemovedPct']:<10.2f} | {row['DockingsSaved']:<10} | {row['CumulativeDockingsSaved']:<14} | {row['GPUHoursSaved']:<15.4f}")
    print("-" * 115)

if __name__ == "__main__":
    main()

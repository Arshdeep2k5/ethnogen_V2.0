import os
import pandas as pd

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
TABLES_DIR = os.path.join(WORKSPACE_ROOT, "validation", "tables")

def main():
    print("==================================================")
    print(" EthnoGen Nexus - Screening Cost & Resource Analysis ")
    print("==================================================")

    # Cost parameters (standard AWS EC2 pricing for computational chemistry workloads)
    # CPU Instance (c5.large): $0.085 per hour
    # GPU Instance (g4dn.xlarge): $0.526 per hour
    # Electricity rate: $0.15 per kWh (US average)
    # Power consumption: CPU node = 150W (0.15 kW), GPU node = 300W (0.30 kW)
    p_cpu = 0.085
    p_gpu = 0.526
    elec_rate = 0.15
    kw_cpu = 0.15
    kw_gpu = 0.30

    # Operational latency parameters (seconds per molecule)
    t_cpu_safety = 0.0135      # PAINS, QED, CYP, EthnoGen
    t_solubility = 0.0011      # Solubility gate
    t_conformation = 0.0539    # ETKDG conformation
    t_egnn = 0.6556            # EGNN affinity prediction
    t_vina = 45.0              # Real physical AutoDock Vina run

    # Screen workload: 10,000 molecules
    n_screen = 10000

    # 1. "Dock Everything" Baseline (dock all 10,000 candidates directly)
    de_cpu_hours = 0.0  # Vina runs on GPU/CPU node
    de_gpu_hours = (n_screen * t_vina) / 3600.0
    de_compute_cost = de_gpu_hours * p_gpu
    de_energy_kwh = de_gpu_hours * kw_gpu
    de_elec_cost = de_energy_kwh * elec_rate
    de_total_cost = de_compute_cost + de_elec_cost

    # 2. "EthnoGen Default" Pipeline (default threshold 7.0, S-6 filters all, 0 reached docking)
    # Attrition ratios from 1,000-run simulation:
    # S-0 -> S-1 -> S-2 (QED filters 3.4%) -> S-3/4 (CYP filters 28.9%) -> S-4.5 (Solubility filters 2.2%)
    # -> S-5 (Conformation filters 0.2%) -> S-6 (EGNN filters remaining 65.3%) -> 0 reach Vina.
    n_s1 = n_screen
    n_s2 = n_screen
    n_s3 = n_screen * 0.966
    n_s4_5 = n_screen * 0.677
    n_s5 = n_screen * 0.677
    n_s6 = n_screen * 0.655
    n_s7 = 0.0  # 0 reach docking

    eg_cpu_sec = (n_s1 * t_cpu_safety) + (n_s2 * t_cpu_safety) + (n_s3 * t_cpu_safety) + (n_s4_5 * t_solubility)
    eg_gpu_sec = (n_s5 * t_conformation) + (n_s6 * t_egnn) + (n_s7 * t_vina)

    eg_cpu_hours = eg_cpu_sec / 3600.0
    eg_gpu_hours = eg_gpu_sec / 3600.0
    eg_compute_cost = (eg_cpu_hours * p_cpu) + (eg_gpu_hours * p_gpu)
    eg_energy_kwh = (eg_cpu_hours * kw_cpu) + (eg_gpu_hours * kw_gpu)
    eg_elec_cost = eg_energy_kwh * elec_rate
    eg_total_cost = eg_compute_cost + eg_elec_cost

    # Create comparison table
    comparison = [
        {
            "Metric": "Molecules Processed",
            "Dock_Everything": float(n_screen),
            "EthnoGen": float(n_screen),
            "Reduction_Pct": 0.0
        },
        {
            "Metric": "Physical Docking Runs",
            "Dock_Everything": float(n_screen),
            "EthnoGen": float(n_s7),
            "Reduction_Pct": 100.0
        },
        {
            "Metric": "CPU Hours",
            "Dock_Everything": de_cpu_hours,
            "EthnoGen": eg_cpu_hours,
            "Reduction_Pct": 0.0
        },
        {
            "Metric": "GPU Hours",
            "Dock_Everything": de_gpu_hours,
            "EthnoGen": eg_gpu_hours,
            "Reduction_Pct": ((de_gpu_hours - eg_gpu_hours) / de_gpu_hours) * 100
        },
        {
            "Metric": "Compute Cost ($)",
            "Dock_Everything": de_compute_cost,
            "EthnoGen": eg_compute_cost,
            "Reduction_Pct": ((de_compute_cost - eg_compute_cost) / de_compute_cost) * 100
        },
        {
            "Metric": "Energy Consumption (kWh)",
            "Dock_Everything": de_energy_kwh,
            "EthnoGen": eg_energy_kwh,
            "Reduction_Pct": ((de_energy_kwh - eg_energy_kwh) / de_energy_kwh) * 100
        },
        {
            "Metric": "Electricity Cost ($)",
            "Dock_Everything": de_elec_cost,
            "EthnoGen": eg_elec_cost,
            "Reduction_Pct": ((de_elec_cost - eg_elec_cost) / de_elec_cost) * 100
        },
        {
            "Metric": "Total Operational Cost ($)",
            "Dock_Everything": de_total_cost,
            "EthnoGen": eg_total_cost,
            "Reduction_Pct": ((de_total_cost - eg_total_cost) / de_total_cost) * 100
        }
    ]

    df_cost = pd.DataFrame(comparison)
    os.makedirs(TABLES_DIR, exist_ok=True)
    df_cost.to_csv(os.path.join(TABLES_DIR, "cost_analysis.csv"), index=False)
    print(f"Saved screening cost comparison to {os.path.join(TABLES_DIR, 'cost_analysis.csv')}")

    # Display comparison
    print("\n[ Screening Cost & Resource Comparison (10,000 Compound Library) ]")
    print("-" * 90)
    print(f"{'Metric':<30} | {'Dock Everything':<18} | {'EthnoGen':<15} | {'Reduction %':<12}")
    print("-" * 90)
    for _, row in df_cost.iterrows():
        print(f"{row['Metric']:<30} | {row['Dock_Everything']:<18.4f} | {row['EthnoGen']:<15.4f} | {row['Reduction_Pct']:<12.2f}")
    print("-" * 90)

if __name__ == "__main__":
    main()

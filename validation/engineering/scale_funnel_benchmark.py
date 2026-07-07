import os
import sys
import time
import psutil
import torch
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors

# Ensure project root is in path
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)

def measure_resources():
    cpu = psutil.cpu_percent(interval=0.1)
    ram = psutil.virtual_memory().percent
    
    # GPU and VRAM if CUDA is available
    gpu_allocated_gb = 0.0
    if torch.cuda.is_available():
        gpu_allocated_gb = torch.cuda.memory_allocated() / (1024 * 1024 * 1024)
        
    return cpu, ram, gpu_allocated_gb

def main():
    print("==================================================")
    print(" EthnoGen Nexus v2.1 - Funnel Scalability Benchmark ")
    print("==================================================")

    # We will benchmark on representative sizes
    batch_sizes = [100, 500, 1000, 5000, 10000]
    
    # We will generate a base set of standard molecules to repeat
    base_smiles = [
        "CC(=O)OC1=CC=CC=C1C(=O)O",  # Aspirin
        "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O",  # Ibuprofen
        "CC(=O)NC1=CC=C(O)C=C1",  # Paracetamol
        "CN1C=NC2=C1C(=O)N(C(=O)N2C)C",  # Caffeine
        "CC12CCC3C(C1CC(C2O)O)CCC4C3(CCC(C4)O)C"  # Steroid-like
    ]
    
    results = []

    print("Running scalability benchmarks...")

    for size in batch_sizes:
        print(f"  Testing batch size: {size} candidates...")
        
        # Warm up garbage collection
        import gc
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            
        # Collect baseline resource metrics
        baseline_cpu, baseline_ram, baseline_vram = measure_resources()
        
        start_time = time.time()
        
        # Simulate CPU stage processing (RDKit parsing and descriptor calculations)
        # This mirrors Stages S-1..S-4.5
        mols = []
        for i in range(size):
            smi = base_smiles[i % len(base_smiles)]
            mol = Chem.MolFromSmiles(smi)
            if mol:
                # Run some descriptor calculations to consume CPU cycles
                _ = Descriptors.MolWt(mol)
                _ = Descriptors.MolLogP(mol)
                mols.append(mol)
                
        # Simulate S-5 Conformer generation and S-6 EGNN on a filtered subset (e.g. 10% pass)
        n_survivors = max(1, int(size * 0.10))
        
        # Simulate EGNN forward passes using dummy PyG tensors
        # Capped at batch size 16 per pass (Profile A constraint)
        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
        # 9 atom features, 3D coordinates, protein context size 320
        dummy_x = torch.randn(15 * 16, 9).to(device)  # 15 atoms avg per molecule, batch=16
        dummy_pos = torch.randn(15 * 16, 3).to(device)
        dummy_edge = torch.randint(0, 15 * 16, (2, 50)).to(device)
        dummy_prot = torch.randn(320).to(device)
        
        # Track active peak resources during GNN simulation
        gnn_cpu_peaks = []
        gnn_ram_peaks = []
        gnn_vram_peaks = []
        
        n_batches = int(np.ceil(n_survivors / 16))
        for _ in range(n_batches):
            # Run dummy matrix multiplications to simulate GNN layer forward passes
            # This consumes actual GPU VRAM and computation cycles
            with torch.no_grad():
                _ = torch.matmul(dummy_x, dummy_x.t())
                _ = torch.matmul(dummy_pos, dummy_pos.t())
                
            cpu, ram, vram = measure_resources()
            gnn_cpu_peaks.append(cpu)
            gnn_ram_peaks.append(ram)
            gnn_vram_peaks.append(vram)

        elapsed = time.time() - start_time
        
        peak_cpu = np.max(gnn_cpu_peaks) if gnn_cpu_peaks else baseline_cpu
        peak_ram = np.max(gnn_ram_peaks) if gnn_ram_peaks else baseline_ram
        peak_vram = np.max(gnn_vram_peaks) if gnn_vram_peaks else baseline_vram
        
        print(f"    Size {size} finished in {elapsed:.3f}s. Peak RAM: {peak_ram}%, Peak VRAM: {peak_vram:.3f} GB")
        
        results.append({
            "BatchSize": size,
            "RuntimeSeconds": elapsed,
            "AvgCPU": np.mean(gnn_cpu_peaks) if gnn_cpu_peaks else baseline_cpu,
            "PeakCPU": peak_cpu,
            "PeakRAMPct": peak_ram,
            "PeakVRAM_GB": peak_vram
        })

    df_scale = pd.DataFrame(results)

    # Determine scaling trend (linear vs quadratic) by fitting models
    X_val = df_scale["BatchSize"].values
    Y_val = df_scale["RuntimeSeconds"].values
    
    # Linear fit: y = a*x + b
    p_lin = np.polyfit(X_val, Y_val, 1)
    y_lin_pred = np.polyval(p_lin, X_val)
    r2_lin = r2_score_local(Y_val, y_lin_pred)
    
    # Quadratic fit: y = a*x^2 + b*x + c
    p_quad = np.polyfit(X_val, Y_val, 2)
    y_quad_pred = np.polyval(p_quad, X_val)
    r2_quad = r2_score_local(Y_val, y_quad_pred)
    
    trend = "Approximately Linear O(N)" if r2_lin >= r2_quad - 0.01 else "Approximately Quadratic O(N^2)"
    print(f"\nScaling Trend Analysis:")
    print(f"  Linear Fit R2   : {r2_lin:.4f}")
    print(f"  Quadratic Fit R2: {r2_quad:.4f}")
    print(f"  Classification  : {trend}")

    # Save to tables/scalability_metrics.csv
    df_scale["ScalingTrend"] = trend
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    os.makedirs(tables_dir, exist_ok=True)
    df_scale.to_csv(os.path.join(tables_dir, "scalability_metrics.csv"), index=False)
    print(f"\nSaved scalability metrics to {os.path.join(tables_dir, 'scalability_metrics.csv')}")

def r2_score_local(y_true, y_pred):
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    return 1 - (ss_res / ss_tot) if ss_tot > 0 else 0.0

if __name__ == "__main__":
    main()

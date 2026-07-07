import os
import sys
import json
import torch
import numpy as np
import pandas as pd
from rdkit import Chem

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# Patch DeviceConfig to avoid workspace error
import ethnogen_nexus.core.device_config as dc
from ethnogen_nexus.core.config import BASE_DIR
_orig_resolve_config = dc.resolve_config
dc.resolve_config = lambda: type('PatchedConfig', (), {**_orig_resolve_config().__dict__, 'workspace': str(BASE_DIR)})()

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import predict_affinity

def perturb_coords(mol_obj, noise_level=0.05):
    """Add small Gaussian noise to ligand coordinates to simulate conformer variations"""
    if mol_obj.conformer_3d is None:
        return
    conf = mol_obj.conformer_3d.GetConformer()
    for i in range(mol_obj.conformer_3d.GetNumAtoms()):
        pos = conf.GetAtomPosition(i)
        new_pos = pos + np.random.normal(0, noise_level, 3)
        conf.SetAtomPosition(i, Chem.rdGeometry.Point3D(new_pos[0], new_pos[1], new_pos[2]))

def main():
    print("==================================================")
    print(" EthnoGen Nexus - ML Robustness & Perturbation Sweep ")
    print("==================================================")

    # We use Curcumin as our probe molecule
    smiles_canonical = "COC1=C(C=CC(=C1)/C=C/C(=O)CC(=O)/C=C/C2=CC(=C(C=C2)O)OC)O"
    # Non-canonical SMILES (representing the same molecule)
    smiles_non_canonical = "O=C(CC(=O)/C=C/c1cc(OC)c(O)cc1)/C=C/c2cc(OC)c(O)cc2"
    
    target_pdb_id = "6LU7"
    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    # Native centroid pocket anchor for 6LU7 (roughly [129.9, 123.6, 136.8])
    pocket_anchor = [129.911, 123.632, 136.833]
    
    np.random.seed(42)

    # 1. Baseline prediction
    mol_base = MoleculeObject(smiles=smiles_canonical, molecule_id="Curcumin_Base")
    generate_pocket_conformation(mol_base, pocket_anchor)
    pred_base = predict_affinity(mol_base, target_pdb_id, db_path=db_path, threshold=-100.0)

    results = []

    # 2. SMILES Canonicalization & Atom Ordering test
    # Re-generating with non-canonical smiles (which changes atom index order in RDKit)
    print("Evaluating atom ordering invariance...")
    mol_non_can = MoleculeObject(smiles=smiles_non_canonical, molecule_id="Curcumin_NonCan")
    generate_pocket_conformation(mol_non_can, pocket_anchor)
    pred_non_can = predict_affinity(mol_non_can, target_pdb_id, db_path=db_path, threshold=-100.0)
    results.append({
        "Perturbation_Type": "Atom Ordering / Non-Canonical SMILES",
        "Parameter": "N/A",
        "Predicted_pKd": pred_non_can,
        "Delta_pKd": pred_non_can - pred_base,
        "Status": "STABLE" if abs(pred_non_can - pred_base) < 1e-4 else "SENSITIVE"
    })

    # 3. Ligand Conformer Perturbation test (adding noise to coordinates)
    print("Evaluating conformer geometry coordinate perturbations...")
    for noise in [0.02, 0.05, 0.10, 0.20]:
        preds_noise = []
        for _ in range(5):
            mol_noise = MoleculeObject(smiles=smiles_canonical, molecule_id=f"Curcumin_Noise_{noise}")
            generate_pocket_conformation(mol_noise, pocket_anchor)
            perturb_coords(mol_noise, noise_level=noise)
            pred_noise = predict_affinity(mol_noise, target_pdb_id, db_path=db_path, threshold=-100.0)
            preds_noise.append(pred_noise)
        
        mean_noise = np.mean(preds_noise)
        std_noise = np.std(preds_noise)
        results.append({
            "Perturbation_Type": "Ligand Coordinate Gaussian Noise",
            "Parameter": f"{noise:.2f} A",
            "Predicted_pKd": mean_noise,
            "Delta_pKd": mean_noise - pred_base,
            "Status": f"STABLE (std={std_noise:.4f})" if std_noise < 0.05 else f"MODERATE (std={std_noise:.4f})"
        })

    # 4. Pocket Centroid Anchor Perturbation test
    print("Evaluating target pocket centroid coordinate perturbations...")
    for drift in [0.5, 1.0, 2.0, 5.0]:
        preds_drift = []
        for _ in range(5):
            offset = np.random.normal(0, drift, 3)
            perturbed_anchor = [pocket_anchor[0] + offset[0], pocket_anchor[1] + offset[1], pocket_anchor[2] + offset[2]]
            
            mol_drift = MoleculeObject(smiles=smiles_canonical, molecule_id=f"Curcumin_Drift_{drift}")
            generate_pocket_conformation(mol_drift, perturbed_anchor)
            pred_drift = predict_affinity(mol_drift, target_pdb_id, db_path=db_path, threshold=-100.0)
            preds_drift.append(pred_drift)
            
        mean_drift = np.mean(preds_drift)
        std_drift = np.std(preds_drift)
        results.append({
            "Perturbation_Type": "Pocket Anchor Drift",
            "Parameter": f"{drift:.1f} A",
            "Predicted_pKd": mean_drift,
            "Delta_pKd": mean_drift - pred_base,
            "Status": f"STABLE (std={std_drift:.4f})" if std_drift < 0.05 else f"MODERATE (std={std_drift:.4f})"
        })

    df_rob = pd.DataFrame(results)
    tables_dir = os.path.join(WORKSPACE_ROOT, "validation", "tables")
    df_rob.to_csv(os.path.join(tables_dir, "robustness_analysis.csv"), index=False)
    print(f"Saved robustness analysis to {os.path.join(tables_dir, 'robustness_analysis.csv')}")

    # Display results
    print("\n[ Robustness and Perturbation Test Summary ]")
    print("-" * 115)
    print(f"{'Perturbation Type':<40} | {'Parameter':<12} | {'Predicted pKd':<15} | {'Delta pKd':<12} | {'Status':<20}")
    print("-" * 115)
    for _, row in df_rob.iterrows():
        print(f"{row['Perturbation_Type']:<40} | {row['Parameter']:<12} | {row['Predicted_pKd']:<15.4f} | {row['Delta_pKd']:<12.4f} | {row['Status']:<20}")
    print("-" * 115)

if __name__ == "__main__":
    main()

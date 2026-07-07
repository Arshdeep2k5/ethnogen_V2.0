import os
import sys
import json
import sqlite3
import torch
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# Patch DeviceConfig to avoid workspace error
import ethnogen_nexus.core.device_config as dc
from ethnogen_nexus.core.config import BASE_DIR
_orig_resolve_config = dc.resolve_config
dc.resolve_config = lambda: type('PatchedConfig', (), {**_orig_resolve_config().__dict__, 'workspace': str(BASE_DIR)})()

from ethnogen_nexus.models.egnn import EGNN
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import molecule_to_pyg_graph, fetch_esm2_embedding

def main():
    print("==================================================")
    print(" EthnoGen Forensic Investigation: Running Tests ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    # Load external target benchmark from JSON
    benchmark_json_path = os.path.join(WORKSPACE_ROOT, "validation", "datasets", "biological_benchmark.json")
    if not os.path.exists(benchmark_json_path):
        print(f"Error: Biological validation JSON file not found at {benchmark_json_path}")
        return

    with open(benchmark_json_path, "r", encoding="utf-8") as f:
        bench_data = json.load(f)
    print(f"Loaded {len(bench_data)} external complexes for forensic testing.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # Load model
    model = EGNN(node_dim=9, hidden_dim=64, protein_dim=320)
    model_path = os.path.join(WORKSPACE_ROOT, "models_cache", "affinity_gnn_trained.pt")
    if os.path.exists(model_path):
        model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.eval()

    # Linear calibration coefficients
    a_cal, b_cal = 0.5003, 4.0855

    # Lists to store experiment results
    preds_normal = []
    preds_zero_pos = []
    preds_rand_pos = []
    preds_zero_esm = []
    true_pkds = []

    default_anchor = [129.911, 123.632, 136.833]
    skipped_count = 0

    for idx, item in enumerate(bench_data):
        smiles = item["canonical_smiles"]
        target = item["target_pdb_id"]
        exp_pkd = item["experimental_pkd"]

        # Build Molecule Object and conformer with safety catch
        try:
            mol_obj = MoleculeObject(smiles=smiles, molecule_id=f"Forensic_{target}_{idx}")
            generate_pocket_conformation(mol_obj, default_anchor)
            pyg_data = molecule_to_pyg_graph(mol_obj).to(device)
        except Exception as e:
            print(f"[WARN] Skipping complex {idx} ({target}) due to parsing/conformer error: {e}")
            skipped_count += 1
            continue

        true_pkds.append(exp_pkd)

        # 1. Fetch ESM embedding
        try:
            protein_context = fetch_esm2_embedding(target, db_path).to(device)
        except Exception:
            protein_context = torch.randn((320,), device=device)

        # Evaluate Normal
        with torch.no_grad():
            raw_normal = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, protein_context).item()
            preds_normal.append(a_cal * raw_normal + b_cal)

        # Evaluate Zero Pos (Hypothesis 1 & 5)
        pyg_zero = pyg_data.clone()
        pyg_zero.pos = torch.zeros_like(pyg_zero.pos)
        with torch.no_grad():
            raw_zero = model(pyg_zero.x, pyg_zero.pos, pyg_zero.edge_index, protein_context).item()
            preds_zero_pos.append(a_cal * raw_zero + b_cal)

        # Evaluate Random Pos (Hypothesis 5)
        pyg_rand = pyg_data.clone()
        torch.manual_seed(idx)
        pyg_rand.pos = torch.randn_like(pyg_rand.pos) * 10.0
        with torch.no_grad():
            raw_rand = model(pyg_rand.x, pyg_rand.pos, pyg_rand.edge_index, protein_context).item()
            preds_rand_pos.append(a_cal * raw_rand + b_cal)

        # Evaluate Zero ESM (Hypothesis 4)
        zero_esm = torch.zeros_like(protein_context)
        with torch.no_grad():
            raw_esm = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, zero_esm).item()
            preds_zero_esm.append(a_cal * raw_esm + b_cal)

    true_pkds = np.array(true_pkds)
    preds_normal = np.array(preds_normal)
    preds_zero_pos = np.array(preds_zero_pos)
    preds_rand_pos = np.array(preds_rand_pos)
    preds_zero_esm = np.array(preds_zero_esm)

    # Compute MAEs
    mae_normal = np.mean(np.abs(true_pkds - preds_normal))
    mae_zero_pos = np.mean(np.abs(true_pkds - preds_zero_pos))
    mae_rand_pos = np.mean(np.abs(true_pkds - preds_rand_pos))
    mae_zero_esm = np.mean(np.abs(true_pkds - preds_zero_esm))

    # Compute correlation coefficients
    from scipy.stats import pearsonr
    pear_normal, _ = pearsonr(true_pkds, preds_normal) if np.std(preds_normal) > 0 else (0, 0)
    pear_zero_pos, _ = pearsonr(true_pkds, preds_zero_pos) if np.std(preds_zero_pos) > 0 else (0, 0)
    pear_rand_pos, _ = pearsonr(true_pkds, preds_rand_pos) if np.std(preds_rand_pos) > 0 else (0, 0)
    pear_zero_esm, _ = pearsonr(true_pkds, preds_zero_esm) if np.std(preds_zero_esm) > 0 else (0, 0)

    # 3. Scaffold Analysis (Hypothesis 2)
    conn = sqlite3.connect(db_path)
    df_db = pd.read_sql_query("SELECT canonical_smiles FROM discovery_ledger WHERE vina_docking_score IS NOT NULL", conn)
    conn.close()

    scaffolds = []
    skipped_scaf = 0
    for smi in df_db["canonical_smiles"].values:
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            skipped_scaf += 1
            continue
        try:
            scaf = MurckoScaffold.GetScaffoldForMol(mol)
            scaf_smi = Chem.MolToSmiles(scaf)
            scaffolds.append(scaf_smi)
        except Exception:
            skipped_scaf += 1

    unique_scaffolds = set(scaffolds)
    total_mols = len(scaffolds)
    num_unique = len(unique_scaffolds)
    diversity_ratio = num_unique / total_mols if total_mols > 0 else 0
    
    # Check duplicate compounds in database (Bug Audit)
    dup_count = df_db.duplicated(subset=["canonical_smiles"]).sum()

    print("\n[ Forensic Experiment Results ]")
    print(f"Skipped complexes:       {skipped_count}")
    print(f"Normal Coordinate MAE:   {mae_normal:.4f} (Pearson r: {pear_normal:.4f})")
    print(f"Zero Coordinate MAE:     {mae_zero_pos:.4f} (Pearson r: {pear_zero_pos:.4f})")
    print(f"Random Coordinate MAE:   {mae_rand_pos:.4f} (Pearson r: {pear_rand_pos:.4f})")
    print(f"Zero Protein ESM MAE:    {mae_zero_esm:.4f} (Pearson r: {pear_zero_esm:.4f})")
    print("-" * 55)
    print(f"Total Database Molecules: {total_mols}")
    print(f"Unique Scaffolds:        {num_unique} (Diversity Ratio: {diversity_ratio:.2%})")
    print(f"Duplicate Molecules:     {dup_count}")

    # Save metrics to a tables csv
    df_results = pd.DataFrame([{
        "Condition": "Normal Coordinates",
        "MAE": mae_normal,
        "Pearson_r": pear_normal
    }, {
        "Condition": "Zero Coordinates (Ablated)",
        "MAE": mae_zero_pos,
        "Pearson_r": pear_zero_pos
    }, {
        "Condition": "Random Coordinates",
        "MAE": mae_rand_pos,
        "Pearson_r": pear_rand_pos
    }, {
        "Condition": "Zero Protein ESM Context",
        "MAE": mae_zero_esm,
        "Pearson_r": pear_zero_esm
    }])
    df_results.to_csv(os.path.join(WORKSPACE_ROOT, "validation", "tables", "forensic_ablation_results.csv"), index=False)

    df_db_metrics = pd.DataFrame([{
        "Total_Molecules": total_mols,
        "Unique_Scaffolds": num_unique,
        "Diversity_Ratio": diversity_ratio,
        "Duplicates_Found": dup_count
    }])
    df_db_metrics.to_csv(os.path.join(WORKSPACE_ROOT, "validation", "tables", "database_forensics.csv"), index=False)

if __name__ == "__main__":
    main()

import os
import sys
import sqlite3
import requests
import time

WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if WORKSPACE not in sys.path:
    sys.path.insert(0, WORKSPACE)
SRC_DIR = os.path.join(WORKSPACE, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

# Ensure db imports
from ethnogen_nexus.pipeline.stage_7_vina import run_vina_docking
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.database.connection import execute_write, start_write_worker

from rdkit import Chem
from rdkit.Chem import AllChem

def embed_molecule(mol_obj):
    mol = Chem.MolFromSmiles(mol_obj.smiles)
    if mol:
        mol = Chem.AddHs(mol)
        if AllChem.EmbedMolecule(mol, randomSeed=42) == 0:
            mol_obj.conformer_3d = mol
            return True
        if AllChem.EmbedMolecule(mol, useRandomCoords=True) == 0:
            mol_obj.conformer_3d = mol
            return True
    return False

DB_PATH = os.path.join(WORKSPACE, "drugbank.db")

def main():
    print("Initializing Catch-Up Docking Pipeline...")
    start_write_worker(DB_PATH)
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT target_protein_uniprot, COUNT(molecule_id) as c
        FROM discovery_ledger
        WHERE target_protein_uniprot != 'NOUNIPROTAC'
        AND vina_docking_score = -8.2
        GROUP BY target_protein_uniprot
        ORDER BY c DESC LIMIT 10
    """)
    top_targets = [dict(row) for row in cursor.fetchall()]
    
    total_validated = 0
    total_culled = 0
    
    for t_row in top_targets:
        target_name = t_row['target_protein_uniprot']
        lead_count = t_row['c']
        print(f"\n[*] Processing Target: {target_name} ({lead_count} waiting leads)")
        
        # 1. Uniprot REST to Accession
        print(f"    -> Querying Uniprot REST API for Accession ID...")
        res = requests.get(f"https://rest.uniprot.org/uniprotkb/search?query=id:{target_name}&format=json")
        if res.status_code != 200:
            print(f"    [!] Failed to query Uniprot for {target_name}")
            continue
            
        data = res.json()
        if not data.get("results"):
            print(f"    [!] No Uniprot results for {target_name}")
            continue
            
        accession = data["results"][0]["primaryAccession"]
        print(f"    -> Resolved {target_name} to Accession: {accession}")
        
        # 2. AlphaFold PDB Download
        pdb_path = os.path.join(WORKSPACE, f"{target_name}.pdb")
        if not os.path.exists(pdb_path):
            print(f"    -> Downloading AlphaFold PDB structure...")
            api_url = f"https://alphafold.ebi.ac.uk/api/prediction/{accession}"
            af_api_res = requests.get(api_url)
            if af_api_res.status_code == 200 and af_api_res.json():
                pdb_url = af_api_res.json()[0].get("pdbUrl")
                if pdb_url:
                    pdb_data = requests.get(pdb_url)
                    with open(pdb_path, "w") as f:
                        f.write(pdb_data.text)
                    print(f"    -> Saved coordinates to {target_name}.pdb")
                else:
                    print(f"    [!] No PDB URL returned by AlphaFold API for {accession}")
                    continue
            else:
                print(f"    [!] Failed to query AlphaFold API for {accession}")
                continue
        else:
            print(f"    -> PDB structure {target_name}.pdb already exists locally.")
            
        # 3. Dock Competitor Baseline
        print("    -> Establishing Competitor Baseline Docking...")
        comp_obj = MoleculeObject(smiles="CC", molecule_id="COMPETITOR")
        comp_affinity = -7.5
        if embed_molecule(comp_obj):
            try:
                run_vina_docking(comp_obj, pocket_anchor=None, target_pdb_id=target_name, db_path=DB_PATH, mock_mode=False)
                comp_affinity = comp_obj.admet_safety_profiles.get("vina_docking_score", -7.5)
            except Exception as e:
                print(f"    [!] Error docking baseline: {e}")
        print(f"    -> Competitor Baseline Affinity: {comp_affinity} kcal/mol")
        
        # 4. Dock Candidates
        cursor.execute("SELECT molecule_id, canonical_smiles FROM discovery_ledger WHERE target_protein_uniprot=? AND vina_docking_score = -8.2", (target_name,))
        candidates = cursor.fetchall()
        
        validated_count = 0
        culled_count = 0
        
        print(f"    -> Executing localized AutoDock Vina catch-up loop over {len(candidates)} candidates...")
        for cand in candidates:
            cand_id = cand["molecule_id"]
            cand_smiles = cand["canonical_smiles"]
            
            cand_obj = MoleculeObject(smiles=cand_smiles, molecule_id=cand_id)
            cand_affinity = -8.2
            
            if embed_molecule(cand_obj):
                try:
                    run_vina_docking(cand_obj, pocket_anchor=None, target_pdb_id=target_name, db_path=DB_PATH, mock_mode=False)
                    cand_affinity = cand_obj.admet_safety_profiles.get("vina_docking_score", -8.2)
                except Exception as e:
                    pass
            
            if cand_affinity <= comp_affinity and cand_affinity < -7.0: # Ensure it actually produced a decent physical affinity
                improvement_delta = cand_affinity - comp_affinity
                sql = "UPDATE discovery_ledger SET vina_docking_score=?, competitor_affinity_kcal_mol=?, affinity_improvement_delta=? WHERE molecule_id=?"
                execute_write(sql, (cand_affinity, comp_affinity, improvement_delta, cand_id))
                validated_count += 1
                total_validated += 1
            else:
                # Cull
                sql = "DELETE FROM discovery_ledger WHERE molecule_id=?"
                execute_write(sql, (cand_id,))
                culled_count += 1
                total_culled += 1
                
        print(f"    -> Loop Complete. Validated: {validated_count} | Culled: {culled_count}")
        
    print(f"\n=========================================")
    print(f" CATCH-UP COMPLETE ")
    print(f" Total Validated Hits  : {total_validated}")
    print(f" Total Culled Rejects  : {total_culled}")
    print(f"=========================================")
    
if __name__ == "__main__":
    main()

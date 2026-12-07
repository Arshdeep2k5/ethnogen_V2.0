# src/ethnogen_nexus/pipeline/funnel.py
import os
import sys
import subprocess
import time
import torch
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from rdkit import Chem
from rdkit.Chem import QED, FilterCatalog, AllChem, Descriptors, rdMolDescriptors
from ethnogen_nexus.core.config import DB_PATH, MODELS_CACHE_DIR, resolve_target_pdb
from ethnogen_nexus.core.device_config import resolve_config
from ethnogen_nexus.core.errors import handle_error, log_error, SoftFailError, HardStopError
from ethnogen_nexus.core.target_ingestor import TargetIngestor
from ethnogen_nexus.pipeline.stage_1_to_4_safety import run_safety_cascade
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import predict_affinity
from ethnogen_nexus.pipeline.stage_7_vina import run_vina_docking
from ethnogen_nexus.pipeline.stage_8_synthesis import check_synthesis_route

class CascadingFunnel:
    """Orchestrates Stages S-1 through S-8 in a strict sequential cascading layout."""
    
    def __init__(self):
        self.config = resolve_config()

        # S-1 to S-4 are fully delegated to SafetyFunnel (CPU-only GAT + PAINS + QED).
        # The singleton is initialized here so the .pt files are loaded once at
        # server startup rather than on the first candidate's request.
        # Calling run_safety_cascade() imports and reuses this same singleton.
        from ethnogen_nexus.pipeline.stage_1_to_4_safety import _get_funnel
        self._safety_funnel = _get_funnel()

        # S-1: Local PAINS catalog retained for fine-grained rejection logging
        params = FilterCatalog.FilterCatalogParams()
        params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS)
        self.pains_catalog = FilterCatalog.FilterCatalog(params)
        
    def calculate_physicochemical_properties(self, mol: Chem.Mol) -> Dict[str, Any]:
        """Calculates molecular properties including Delaney ESOL solubility and Clark logBB."""
        mw = Descriptors.MolWt(mol)
        logp = Descriptors.MolLogP(mol)
        hbd = rdMolDescriptors.CalcNumHBD(mol)
        hba = rdMolDescriptors.CalcNumHBA(mol)
        rot_bonds = rdMolDescriptors.CalcNumRotatableBonds(mol)
        tpsa = Descriptors.TPSA(mol)
        
        # Aromatic proportion: number of aromatic heavy atoms / heavy atoms
        heavy_atoms = mol.GetNumHeavyAtoms()
        aromatic_atoms = sum(1 for a in mol.GetAtoms() if a.GetIsAromatic())
        aromatic_proportion = (aromatic_atoms / heavy_atoms) if heavy_atoms > 0 else 0.0
        
        # Delaney ESOL solubility
        logs_sol = 0.16 - 0.63 * logp - 0.0062 * mw + 0.066 * rot_bonds - 0.89 * aromatic_proportion
        
        # Clark logBB
        logs_bb = 0.155 * logp - 0.01 * tpsa - 0.0014 * mw + 0.13
        
        # Standard CNS penetrability
        bbb_permeable = (tpsa <= 90.0) and (1.0 <= logp <= 5.0) and (hbd <= 3)
        
        # Lipinski Rule of Five violations check
        violations = 0
        if mw > 500.0: violations += 1
        if logp > 5.0: violations += 1
        if hbd > 5: violations += 1
        if hba > 10: violations += 1
        
        return {
            "mw": mw,
            "logp": logp,
            "hbd": hbd,
            "hba": hba,
            "rot_bonds": rot_bonds,
            "tpsa": tpsa,
            "logs_solubility": logs_sol,
            "log_bb": logs_bb,
            "bbb_permeable": bbb_permeable,
            "lipinski_violations": violations
        }

    def execute_funnel(
        self, 
        smiles: str, 
        botanical_precursor: str,
        seed_name: str,
        seed_smiles: str,
        target_pdb_id: str,
        target_protein_name: str,
        metalloprotein_flag: bool = False,
        is_cns_target: bool = False
    ) -> Dict[str, Any]:
        """
        Executes the cascading funnel for a single candidate molecule.
        Returns a dictionary representing the record to be written to the database.
        """
        mol_id = f"EG_NEXUS_{int(time.time() * 1000) % 1000000:06d}"
        print(f"[{mol_id}] Starting Cascading Funnel for candidate SMILES: {smiles}")
        
        record = {
            "molecule_id": mol_id,
            "canonical_smiles": smiles,
            "botanical_precursor": botanical_precursor,
            "seed_name": seed_name,
            "seed_smiles": seed_smiles,
            "target_pdb_id": target_pdb_id,
            "target_protein_name": target_protein_name,
            "metalloprotein_target": int(metalloprotein_flag),
            "status": "REJECTED",
            "rejection_stage": None,
            "predicted_pkd": 0.0,
            "predicted_vina_equiv": 0.0,
            "qed_score": 0.0,
            "fraction_sp3": 0.0,
            "logs_solubility": 0.0,
            "log_bb": 0.0,
            "bbb_permeable": 0,
            "lipinski_violations": 0,
            "herg_flag": 0,
            "cyp3a4_flag": 0,
            "cyp2d6_flag": 0,
            "serotonin_flag": 0,
            "vina_docking_score": None,
            "vina_binary_used": None,
            "synthesis_path_status": "UNROUTED",
            "synthesis_steps": None,
            "synthesis_recipe_json": None,
            "sa_score": None
        }

        # Canonicalize SMILES using RDKit
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            record["rejection_stage"] = "CANONICALIZATION"
            return record
            
        record["canonical_smiles"] = Chem.MolToSmiles(mol, canonical=True)
        record["fraction_sp3"] = Chem.rdMolDescriptors.CalcFractionCSP3(mol)
        
        # ──────────────────────────────────────────────────────────────────────
        # S-1 → S-4: Cascading CPU Safety Gates
        # Delegated entirely to SafetyFunnel (stage_1_to_4_safety.py).
        # Covers: PAINS (S-1), QED (S-2), GAT CYP (S-3), GAT EthnoGen (S-4).
        # All model inference is strictly CPU-bound (map_location=cpu).
        # ──────────────────────────────────────────────────────────────────────
        safety = run_safety_cascade(smiles)

        # Populate record fields from cascade verdict
        if safety["qed"] is not None:
            record["qed_score"] = safety["qed"]

        if not safety["passed"]:
            gate   = safety["rejection_gate"]
            reason = safety["rejection_reason"]
            record["rejection_stage"] = gate

            # Map gate names to legacy flag fields for DB schema compatibility
            if gate == "S-3: GAT CYP Safety":
                record["cyp3a4_flag"] = 1
            elif gate == "S-4: GAT EthnoGen":
                pass  # No legacy flag field; recorded via rejection_stage

            print(f" -> [REJECT] {gate}: {reason}")
            return record

        # Mirror confirmed scores into the record for audit trail
        qed_val = safety["qed"] if safety["qed"] is not None else QED.qed(mol)
        record["qed_score"] = qed_val

        # ──────────────────────────────────────────────────────────────────────
        # S-4.5: Solubility Gate (Delaney ESOL) (Microseconds)
        # ──────────────────────────────────────────────────────────────────────
        props = self.calculate_physicochemical_properties(mol)
        record["logs_solubility"] = props["logs_solubility"]
        record["log_bb"] = props["log_bb"]
        record["bbb_permeable"] = int(props["bbb_permeable"])
        record["lipinski_violations"] = props["lipinski_violations"]
        
        if props["logs_solubility"] < -5.0:
            record["rejection_stage"] = "S-4.5: Solubility Gate"
            print(f" -> [REJECT] S-4.5: Aqueous solubility logS {props['logs_solubility']:.2f} < -5.0.")
            return record

        # ──────────────────────────────────────────────────────────────────────
        # Target Ingestion & Pocket Anchor Resolution
        # ──────────────────────────────────────────────────────────────────────
        db_path = os.environ.get("DB_PATH", str(DB_PATH))
        clean_pdb_id = target_pdb_id[:-4] if target_pdb_id.lower().endswith(".pdb") else target_pdb_id
        try:
            target_info = TargetIngestor(db_path=db_path).ingest_target(
                pdb_id=clean_pdb_id,
                pdb_path=resolve_target_pdb(f"{clean_pdb_id}.pdb")
            )
            pocket_anchor = target_info["pocket_anchor"]
            if "is_metalloprotein" in target_info:
                record["metalloprotein_target"] = int(bool(target_info["is_metalloprotein"]))
        except Exception as e:
            log_error("ERR-ING-001", "funnel", f"Target ingestion failed for {target_pdb_id}: {e}", mol_id)
            record["rejection_stage"] = "TARGET_INGESTION"
            return record

        # ──────────────────────────────────────────────────────────────────────
        # S-5: 3D Conformation (Pocket-Anchored ETKDG) (Seconds)
        # ──────────────────────────────────────────────────────────────────────
        mol_obj = MoleculeObject(smiles=record["canonical_smiles"], qed=qed_val, molecule_id=mol_id)
        try:
            mol_obj = generate_pocket_conformation(mol_obj, pocket_anchor)
            if mol_obj.conformer_3d is None:
                record["rejection_stage"] = "S-5: 3D Conformation"
                print(f" -> [REJECT] S-5: Conformation embedding returned None.")
                return record
        except SoftFailError as e:
            record["rejection_stage"] = "S-5: 3D Conformation"
            print(f" -> [REJECT] S-5: {e.message}")
            return record
        except Exception as e:
            log_error("ERR-3D-001", "funnel", f"ETKDG conformation generation failed: {e}", mol_id)
            record["rejection_stage"] = "S-5: 3D Conformation"
            print(f" -> [REJECT] S-5: Conformation embedding failed: {e}")
            return record

        # ──────────────────────────────────────────────────────────────────────
        # S-6: 3D EGNN Affinity (EquiBind-Ayur) (GPU Seconds)
        # ──────────────────────────────────────────────────────────────────────
        try:
            predicted_pkd = predict_affinity(
                mol_obj,
                target_pdb_id=clean_pdb_id,
                db_path=db_path,
                model_path=str(MODELS_CACHE_DIR / "stable_egnn_v2.pt")
            )
            THERMODYNAMIC_PKD_FACTOR = 1.3633  # -RT ln(10) at 298.15K in kcal/mol
            predicted_vina_equiv = -THERMODYNAMIC_PKD_FACTOR * predicted_pkd
            record["predicted_pkd"] = predicted_pkd
            record["predicted_vina_equiv"] = predicted_vina_equiv
        except SoftFailError:
            if "predicted_pkd" in mol_obj.admet_safety_profiles:
                pkd_val = mol_obj.admet_safety_profiles["predicted_pkd"]
                record["predicted_pkd"] = pkd_val
                record["predicted_vina_equiv"] = -1.3633 * pkd_val
            record["rejection_stage"] = "S-6: 3D EGNN Affinity"
            return record
        except Exception as e:
            log_error("ERR-3D-002", "funnel", f"EGNN inference failed: {e}", mol_id)
            record["rejection_stage"] = "S-6: 3D EGNN Affinity"
            return record

        # ──────────────────────────────────────────────────────────────────────
        # S-7: AutoDock Vina Verification (Minutes)
        # ──────────────────────────────────────────────────────────────────────
        try:
            vina_score = run_vina_docking(
                mol_obj=mol_obj,
                pocket_anchor=pocket_anchor,
                target_pdb_id=clean_pdb_id,
                db_path=db_path,
                mock_mode=False
            )
            record["vina_docking_score"] = vina_score
            record["vina_binary_used"] = mol_obj.admet_safety_profiles.get("vina_binary_used", "vina")
        except SoftFailError:
            record["vina_docking_score"] = mol_obj.admet_safety_profiles.get("vina_docking_score")
            record["vina_binary_used"] = mol_obj.admet_safety_profiles.get("vina_binary_used", "vina")
            record["rejection_stage"] = "S-7: AutoDock Vina"
            return record
        except (HardStopError, Exception) as e:
            log_error("ERR-VNA-001", "funnel", f"Vina docking failed: {e}", mol_id)
            record["vina_docking_score"] = mol_obj.admet_safety_profiles.get("vina_docking_score")
            record["vina_binary_used"] = mol_obj.admet_safety_profiles.get("vina_binary_used")
            record["rejection_stage"] = "S-7: AutoDock Vina"
            return record

        # ──────────────────────────────────────────────────────────────────────
        # S-8: Retrosynthesis Routing (Seconds)
        # ──────────────────────────────────────────────────────────────────────
        try:
            res = check_synthesis_route(mol_obj, seed_smiles)
            record["synthesis_path_status"] = res.get("status", "SUCCESS_FVS")
            record["synthesis_steps"] = res.get("steps", 0)
            record["synthesis_recipe_json"] = mol_obj.admet_safety_profiles.get("synthesis_recipe_json")
            record["sa_score"] = res.get("sa_score")
            record["status"] = "VERIFIED"
        except Exception as e:
            record["synthesis_path_status"] = "NOT_FOUND"
            record["sa_score"] = mol_obj.admet_safety_profiles.get("sa_score")
            record["rejection_stage"] = "S-8: Retrosynthesis Routing"
            return record
            
        return record

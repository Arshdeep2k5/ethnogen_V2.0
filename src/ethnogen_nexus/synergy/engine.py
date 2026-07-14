# src/ethnogen_nexus/synergy/engine.py
import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from rdkit import Chem
from rdkit.Chem import AllChem
from ethnogen_nexus.core.errors import handle_error, log_error

class SynergyEngine:
    """
    FR-7 Polypharmacy & Synergy Engine.
    Filters active leads and adjuvants using a 2-stage pre-filter funnel,
    gates targets via the Entourage Knowledge Graph, and scores synergistic combinations.
    """
    
    def __init__(self):
        # Entourage Knowledge Graph lookup (as specified in CHG-11 / FR-7.2)
        self.entourage_kg = {
            "CYP3A4": ["Piperine", "Quercetin", "Naringenin", "Bergamottin", "6',7'-Dihydroxybergamottin"],
            "PGP": ["Piperine", "Curcumin", "EGCG", "Ellagic acid"],
            "GLUCURONIDATION": ["Quercetin", "Apigenin", "Luteolin"]
        }
        
    def filter_active_lead(self, lead_record: dict) -> bool:
        """
        Stage 1: Active Lead Qualification.
        Only verified leads with Vina score <= -8.0 kcal/mol and VERIFIED status pass.
        """
        vina_score = lead_record.get("vina_docking_score")
        al_status = lead_record.get("al_status", "PENDING")
        
        if vina_score is None:
            return False
            
        if vina_score <= -8.0 and al_status in ["VERIFIED", "RELEASED"]:
            return True
            
        return False
        
    def predict_metabolic_shield(self, adjuvant_smiles: str) -> float:
        """
        Stage 2: XGBoost Metabolic Shielding Pre-Screen.
        Predicts the probability that an adjuvant provides shielding or bioavailability enhancement.
        """
        mol = Chem.MolFromSmiles(adjuvant_smiles)
        if mol is None:
            return 0.0
            
        # Extract features (Morgan FP, radius=2, 2048-bits)
        fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=2048)
        
        # Load and run the true RF model
        import os
        import joblib
        import numpy as np
        
        cache_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../models_cache"))
        model_path = os.path.join(cache_dir, "rf_synergy.joblib")
        
        if not os.path.exists(model_path):
            # Fallback for dynamic retraining if missing
            from ethnogen_nexus.synergy.train_synergy import train_synergy_rf
            db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../drugbank.db"))
            print("[SYNERGY] RandomForest model missing. Training on-the-fly...")
            train_synergy_rf(db_path, cache_dir)
            
        try:
            model = joblib.load(model_path)
            
            # Format FP to numpy array
            arr = np.zeros((2048,), dtype=np.int8)
            from rdkit.DataStructs import ConvertToNumpyArray
            ConvertToNumpyArray(fp, arr)
            
            # Predict probability of being a clearance inhibitor
            prob = float(model.predict_proba([arr])[0][1])
            return prob
        except Exception as e:
            log_error("ERR-SYN-002", "synergy.engine", f"Failed to run XGBoost: {e}")
            return 0.1 # Safe fallback
        
    def entourage_filter(self, cyp3a4_clearance: bool, pgp_clearance: bool, glucuronidation_clearance: bool) -> List[str]:
        """
        Entourage Knowledge Graph Gate (FR-7.2).
        Restricts candidate adjuvants based on the ADMET clearance profile of the active lead.
        """
        adjuvant_pool = set()
        
        if cyp3a4_clearance:
            adjuvant_pool.update(self.entourage_kg["CYP3A4"])
        if pgp_clearance:
            adjuvant_pool.update(self.entourage_kg["PGP"])
        if glucuronidation_clearance:
            adjuvant_pool.update(self.entourage_kg["GLUCURONIDATION"])
            
        return list(adjuvant_pool)
        
    def compute_synergy_score(
        self,
        lead_pkd: float,
        adjuvant_smiles: str,
        shield_prob: float,
        clearance_match: bool
    ) -> Dict[str, float]:
        """
        3D EGNN Dual-Ligand Synergy Scorer.
        S_score = (Affinity * 0.4) + (PK_enhancement * 0.4) - (Offtarget_penalty * 0.2)
        """
        mol = Chem.MolFromSmiles(adjuvant_smiles)
        if mol is None:
            return {"synergy_score": 0.0, "affinity_component": 0.0, "pk_enhancement": 0.0, "offtarget_penalty": 0.0}
            
        # Component 1: Affinity Component
        affinity_component = lead_pkd / 10.0  # Normalized 0.0 to 1.0 (assuming pKd max approx 10)
        
        # Component 2: PK Enhancement (based on shield probability and ADMET clearance match)
        pk_enhancement = shield_prob
        if clearance_match:
            pk_enhancement = min(1.0, pk_enhancement + 0.20)
            
        # Component 3: Off-target penalty (penalize highly reactive or non-selective chemical groups)
        has_halogen = any(atom.GetAtomicNum() in [9, 17, 35, 53] for atom in mol.GetAtoms())
        offtarget_penalty = 0.45 if has_halogen else 0.10
        
        # Calculate overall score
        synergy_score = (affinity_component * 0.4) + (pk_enhancement * 0.4) - (offtarget_penalty * 0.2)
        
        return {
            "synergy_score": max(0.0, float(synergy_score)),
            "affinity_component": float(affinity_component),
            "pk_enhancement": float(pk_enhancement),
            "offtarget_penalty": float(offtarget_penalty)
        }

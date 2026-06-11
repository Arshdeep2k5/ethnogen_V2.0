# src/ethnogen_nexus/pipeline/stage_3_herg_cyp.py
import os
import sqlite3
import time
import numpy as np
import joblib
from typing import Dict, Tuple, List, Optional
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors
from sklearn.ensemble import RandomForestClassifier

# Define the models cache directory default
DEFAULT_CACHE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "models_cache"))
DEFAULT_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "drugbank.db"))

def get_morgan_fp(mol: Chem.Mol, radius: int = 2, n_bits: int = 2048) -> Optional[np.ndarray]:
    """Computes Morgan Fingerprint (radius=2 by default) as a 2048-bit numpy array."""
    if mol is None:
        return None
    try:
        fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius, nBits=n_bits)
        arr = np.zeros((n_bits,), dtype=np.int8)
        from rdkit.DataStructs import ConvertToNumpyArray
        ConvertToNumpyArray(fp, arr)
        return arr
    except Exception:
        return None

def get_physicochemical_descriptors(mol: Chem.Mol) -> Optional[np.ndarray]:
    """Computes all 200+ standard RDKit descriptors as a features array."""
    if mol is None:
        return None
    vals = []
    for name, func in Descriptors._descList:
        try:
            val = func(mol)
            if val is None or not np.isfinite(val):
                val = 0.0
            val = float(val)
            val = max(-1e9, min(1e9, val))
            vals.append(val)
        except Exception:
            vals.append(0.0)
    return np.array(vals, dtype=np.float32)

def train_and_cache_models(db_path: str = DEFAULT_DB_PATH, cache_dir: str = DEFAULT_CACHE_DIR):
    """
    Queries drugbank.db to train scikit-learn RandomForestClassifier models
    for hERG and 5 CYP450 isoforms, and caches them to disk.
    """
    os.makedirs(cache_dir, exist_ok=True)
    print(f"[TRAINER] Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Load all valid SMILES
        cursor.execute("SELECT id, smiles FROM drugs WHERE smiles IS NOT NULL AND smiles != ''")
        rows = cursor.fetchall()
        print(f"[TRAINER] Loaded {len(rows)} drugs from DB.")

        # Compute representations
        valid_compounds = []  # List of tuples: (drug_id, mol, fp, descriptors)
        for drug_id, smiles in rows:
            try:
                mol = Chem.MolFromSmiles(smiles)
                if mol is None:
                    continue
                fp = get_morgan_fp(mol, radius=2, n_bits=2048)
                desc = get_physicochemical_descriptors(mol)
                if fp is not None and desc is not None:
                    valid_compounds.append((drug_id, fp, desc))
            except Exception:
                continue

        print(f"[TRAINER] Features computed for {len(valid_compounds)} compounds.")
        if not valid_compounds:
            raise ValueError("No valid compounds with SMILES found in database to train models.")

        # ── 1. Train hERG Classifier (Q12809) ──────────────────────────────────
        print("[TRAINER] Training hERG Classifier...")
        cursor.execute("SELECT DISTINCT drug_id FROM targets WHERE uniprot_id = 'Q12809'")
        herg_drugs = set(r[0] for r in cursor.fetchall())

        X_herg = np.array([item[1] for item in valid_compounds])
        y_herg = np.array([1 if item[0] in herg_drugs else 0 for item in valid_compounds])

        rf_herg = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42, class_weight='balanced')
        rf_herg.fit(X_herg, y_herg)
        herg_path = os.path.join(cache_dir, "rf_herg.joblib")
        joblib.dump(rf_herg, herg_path)
        print(f"[TRAINER] Trained and cached hERG model to {herg_path} (positive class count: {sum(y_herg)})")

        # ── 2. Train CYP450 Classifiers (CYP1A2, 2C9, 2C19, 2D6, 3A4) ────────
        cyp_isoforms = ["CYP1A2", "CYP2C9", "CYP2C19", "CYP2D6", "CYP3A4"]
        X_cyp = np.array([item[2] for item in valid_compounds])

        for cyp in cyp_isoforms:
            print(f"[TRAINER] Training {cyp} Classifier...")
            short_cyp = cyp.replace("CYP", "")
            cursor.execute(
                "SELECT DISTINCT drug_id FROM enzymes WHERE enzyme_name = ? AND actions LIKE '%inhibitor%'",
                (f"Cytochrome P450 {short_cyp}",)
            )
            cyp_drugs = set(r[0] for r in cursor.fetchall())
            y_cyp = np.array([1 if item[0] in cyp_drugs else 0 for item in valid_compounds])

            rf_cyp = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42, class_weight='balanced')
            rf_cyp.fit(X_cyp, y_cyp)
            cyp_path = os.path.join(cache_dir, f"rf_cyp_{cyp}.joblib")
            joblib.dump(rf_cyp, cyp_path)
            print(f"[TRAINER] Trained and cached {cyp} model to {cyp_path} (positive class count: {sum(y_cyp)})")

    finally:
        conn.close()

class HergProfiler:
    """Manages prediction for the 2D hERG Cardiotoxicity Classifier."""
    def __init__(self, db_path: str = DEFAULT_DB_PATH, cache_dir: str = DEFAULT_CACHE_DIR):
        self.cache_dir = cache_dir
        self.db_path = db_path
        self.model_path = os.path.join(self.cache_dir, "rf_herg.joblib")
        self.model = None
        self._load_or_train()

    def _load_or_train(self):
        if not os.path.exists(self.model_path):
            print(f"[hERG] Model file not found at {self.model_path}. Starting dynamic training...")
            train_and_cache_models(self.db_path, self.cache_dir)
        
        try:
            self.model = joblib.load(self.model_path)
        except Exception as e:
            print(f"[hERG] Failed to load model: {e}. Re-training...")
            train_and_cache_models(self.db_path, self.cache_dir)
            self.model = joblib.load(self.model_path)

    def predict_blockade(self, smiles: str) -> Tuple[float, float]:
        """
        Returns a tuple: (predicted_blockade_probability, predicted_ic50_um).
        Rejection threshold: predicted_ic50_um < 1.0 or predicted_blockade_probability > 0.70.
        """
        mol = Chem.MolFromSmiles(smiles)
        if mol is None or self.model is None:
            return 1.0, 0.01  # Safe fallback (reject)
        
        fp = get_morgan_fp(mol, radius=2, n_bits=2048)
        if fp is None:
            return 1.0, 0.01
        
        prob = float(self.model.predict_proba([fp])[0][1])
        # Monotonic mapping of probability to IC50 in micromolar:
        # If prob = 0.5 -> ic50 = 1 uM
        # If prob = 0.7 -> ic50 = 0.25 uM
        # If prob = 0.0 -> ic50 = 31 uM
        ic50_um = float(10 ** (1.5 - 3 * prob))
        return prob, ic50_um

class CypProfiler:
    """Manages predictions for the 5 independent CYP450 isoforms."""
    def __init__(self, db_path: str = DEFAULT_DB_PATH, cache_dir: str = DEFAULT_CACHE_DIR):
        self.cache_dir = cache_dir
        self.db_path = db_path
        self.isoforms = ["CYP1A2", "CYP2C9", "CYP2C19", "CYP2D6", "CYP3A4"]
        self.models = {}
        self._load_or_train()

    def _load_or_train(self):
        missing_any = any(not os.path.exists(os.path.join(self.cache_dir, f"rf_cyp_{iso}.joblib")) for iso in self.isoforms)
        if missing_any:
            print("[CYP] Some model files missing. Starting dynamic training...")
            train_and_cache_models(self.db_path, self.cache_dir)
            
        for iso in self.isoforms:
            path = os.path.join(self.cache_dir, f"rf_cyp_{iso}.joblib")
            try:
                self.models[iso] = joblib.load(path)
            except Exception:
                print(f"[CYP] Failed to load {iso} model. Re-training all...")
                train_and_cache_models(self.db_path, self.cache_dir)
                self.models[iso] = joblib.load(path)

    def predict_inhibition(self, smiles: str) -> Dict[str, float]:
        """Returns predicted probability of strong inhibition for all 5 isoforms."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {iso: 1.0 for iso in self.isoforms}
            
        desc = get_physicochemical_descriptors(mol)
        if desc is None:
            return {iso: 1.0 for iso in self.isoforms}
            
        results = {}
        for iso in self.isoforms:
            model = self.models.get(iso)
            if model is None:
                results[iso] = 1.0
            else:
                results[iso] = float(model.predict_proba([desc])[0][1])
        return results

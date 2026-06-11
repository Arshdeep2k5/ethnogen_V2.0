# src/ethnogen_nexus/pipeline/stage_4_5ht.py
import os
import sqlite3
import time
import numpy as np
import joblib
from typing import Dict, Optional
from rdkit import Chem
from rdkit.Chem import AllChem
from sklearn.ensemble import RandomForestClassifier

# Define the models cache directory default
DEFAULT_CACHE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "models_cache"))
DEFAULT_DB_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "drugbank.db"))

def get_ecfp6_fp(mol: Chem.Mol, radius: int = 3, n_bits: int = 2048) -> Optional[np.ndarray]:
    """Computes ECFP6 Fingerprint (radius=3) as a 2048-bit numpy array."""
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

def train_and_cache_5ht_models(db_path: str = DEFAULT_DB_PATH, cache_dir: str = DEFAULT_CACHE_DIR):
    """
    Queries drugbank.db to train scikit-learn RandomForestClassifier models
    for serotonin receptors 5-HT1A, 5-HT2A, 5-HT2B, and 5-HT3.
    """
    os.makedirs(cache_dir, exist_ok=True)
    print(f"[5HT TRAINER] Connecting to database: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Load all valid SMILES
        cursor.execute("SELECT id, smiles FROM drugs WHERE smiles IS NOT NULL AND smiles != ''")
        rows = cursor.fetchall()
        print(f"[5HT TRAINER] Loaded {len(rows)} drugs from DB.")

        # Compute ECFP6 representations
        valid_compounds = []  # List of tuples: (drug_id, ecfp6)
        for drug_id, smiles in rows:
            try:
                mol = Chem.MolFromSmiles(smiles)
                if mol is None:
                    continue
                fp = get_ecfp6_fp(mol, radius=3, n_bits=2048)
                if fp is not None:
                    valid_compounds.append((drug_id, fp))
            except Exception:
                continue

        print(f"[5HT TRAINER] ECFP6 computed for {len(valid_compounds)} compounds.")
        if not valid_compounds:
            raise ValueError("No valid compounds with SMILES found in database to train 5-HT models.")

        ht_subtypes = {
            "5-HT1A": "5-hydroxytryptamine receptor 1A",
            "5-HT2A": "5-hydroxytryptamine receptor 2A",
            "5-HT2B": "5-hydroxytryptamine receptor 2B",
            "5-HT3": "5-hydroxytryptamine receptor 3A"  # standard subunit in DrugBank
        }

        X = np.array([item[1] for item in valid_compounds])

        for label, target_name in ht_subtypes.items():
            print(f"[5HT TRAINER] Training {label} Classifier...")
            cursor.execute("SELECT DISTINCT drug_id FROM targets WHERE target_name LIKE ?", (f"%{target_name}%",))
            ht_drugs = set(r[0] for r in cursor.fetchall())
            y = np.array([1 if item[0] in ht_drugs else 0 for item in valid_compounds])

            rf_ht = RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42, class_weight='balanced')
            rf_ht.fit(X, y)
            path = os.path.join(cache_dir, f"rf_5ht_{label}.joblib")
            joblib.dump(rf_ht, path)
            print(f"[5HT TRAINER] Trained and cached {label} model to {path} (positive class count: {sum(y)})")

    finally:
        conn.close()

class SerotoninProfiler:
    """Manages cross-reactivity prediction for serotonin 5-HT receptor subtypes."""
    def __init__(self, db_path: str = DEFAULT_DB_PATH, cache_dir: str = DEFAULT_CACHE_DIR):
        self.cache_dir = cache_dir
        self.db_path = db_path
        self.subtypes = ["5-HT1A", "5-HT2A", "5-HT2B", "5-HT3"]
        self.models = {}
        self._load_or_train()

    def _load_or_train(self):
        missing_any = any(not os.path.exists(os.path.join(self.cache_dir, f"rf_5ht_{sub}.joblib")) for sub in self.subtypes)
        if missing_any:
            print("[5-HT] Some model files missing. Starting dynamic training...")
            train_and_cache_5ht_models(self.db_path, self.cache_dir)

        for sub in self.subtypes:
            path = os.path.join(self.cache_dir, f"rf_5ht_{sub}.joblib")
            try:
                self.models[sub] = joblib.load(path)
            except Exception:
                print(f"[5-HT] Failed to load {sub} model. Re-training all...")
                train_and_cache_5ht_models(self.db_path, self.cache_dir)
                self.models[sub] = joblib.load(path)

    def predict_cross_reactivity(self, smiles: str) -> Dict[str, float]:
        """Returns predicted binding probability for 5-HT1A, 5-HT2A, 5-HT2B, 5-HT3."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return {sub: 1.0 for sub in self.subtypes}

        fp = get_ecfp6_fp(mol, radius=3, n_bits=2048)
        if fp is None:
            return {sub: 1.0 for sub in self.subtypes}

        results = {}
        for sub in self.subtypes:
            model = self.models.get(sub)
            if model is None:
                results[sub] = 1.0
            else:
                results[sub] = float(model.predict_proba([fp])[0][1])
        return results

import os
import sqlite3
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib
from rdkit import Chem
from rdkit.Chem import AllChem
from typing import Optional

def get_morgan_fp(mol: Chem.Mol, radius: int = 2, n_bits: int = 2048) -> Optional[np.ndarray]:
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

def train_synergy_rf(db_path: str, cache_dir: str):
    """
    Trains a RandomForest classifier to predict metabolic shielding.
    Uses DrugBank data: positive labels are known inhibitors of CYP3A4, P-glycoprotein, or UGTs.
    """
    print("[SYNERGY TRAINER] Connecting to database...")
    os.makedirs(cache_dir, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all drugs with smiles
    cursor.execute("SELECT id, smiles FROM drugs WHERE smiles IS NOT NULL")
    all_drugs = cursor.fetchall()
    
    # Get known inhibitors of metabolic clearance pathways
    cursor.execute("""
        SELECT DISTINCT drug_id FROM enzymes 
        WHERE actions LIKE '%inhibitor%' AND (
            enzyme_name LIKE '%Cytochrome P450 3A4%' OR 
            enzyme_name LIKE '%P-glycoprotein%' OR 
            enzyme_name LIKE '%UDP-glucuronosyltransferase%'
        )
    """)
    shielding_drugs = set(row[0] for row in cursor.fetchall())
    
    X = []
    y = []
    
    for row in all_drugs:
        drug_id = row[0]
        smiles = row[1]
        
        mol = Chem.MolFromSmiles(smiles)
        fp = get_morgan_fp(mol)
        
        if fp is not None:
            X.append(fp)
            y.append(1 if drug_id in shielding_drugs else 0)
            
    X = np.array(X)
    y = np.array(y)
    
    print(f"[SYNERGY TRAINER] Extracted {len(X)} compounds. Positive labels: {sum(y)}")
    
    # Train RandomForest
    print("[SYNERGY TRAINER] Training RandomForestClassifier...")
    model = RandomForestClassifier(
        n_estimators=100, 
        max_depth=10, 
        class_weight="balanced",
        random_state=42
    )
    model.fit(X, y)
    
    out_path = os.path.join(cache_dir, "rf_synergy.joblib")
    joblib.dump(model, out_path)
    print(f"[SYNERGY TRAINER] Model cached to {out_path}")
    conn.close()

if __name__ == "__main__":
    db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../drugbank.db"))
    cache_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../models_cache"))
    train_synergy_rf(db_path, cache_dir)

import os
import sys
import sqlite3
import pandas as pd
import numpy as np
import xgboost as xgb
from rdkit import Chem
from rdkit.Chem import AllChem
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.core.config import DB_PATH, MODELS_CACHE_DIR

# Expanded Adjuvant Set (Common Ayurvedic / Botanical metabolic inhibitors & enhancers)
EXPANDED_ADJUVANTS = [
    {"name": "Piperine", "smiles": "C1CC2=C(C=C1)OCOC2=CC=CC(=O)N3CCCCC3"},
    {"name": "Quercetin", "smiles": "C1=CC(=C(C=C1C2=C(C(=O)C3=C(C=C(C=C3O2)O)O)O)O)O"},
    {"name": "Curcumin", "smiles": "COC1=C(C=CC(=C1)C=CC(=O)CC(=O)C=CC2=CC(=C(C=C2)O)OC)O"},
    {"name": "Resveratrol", "smiles": "C1=CC(=CC=C1C=CC2=CC(=CC(=C2)O)O)O"},
    {"name": "Ginsenoside", "smiles": "CC(=CCCC(C)(C1CCC2(C1C(CC3C2(CCC4C3(CCC(C4(C)C)OC5C(C(C(C(O5)CO)O)O)O)C)C)O)C)O)C"},
    {"name": "EGCG", "smiles": "C1C(C(OC2=CC(=CC(=C21)O)O)C3=CC(=C(C(=C3)O)O)O)OC(=O)C4=CC(=C(C(=C4)O)O)O"}
]

def get_fingerprint(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return np.zeros((1024,))
        fp = AllChem.GetMorganFingerprintAsBitVect(mol, 2, nBits=1024)
        arr = np.zeros((1,))
        from rdkit.DataStructs import ConvertToNumpyArray
        ConvertToNumpyArray(fp, arr)
        return arr
    except:
        return np.zeros((1024,))

def prepare_synergy_dataset():
    print(f"[SYNERGY ENGINE] Connecting to {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    
    # We fetch leads that have passed Vina docking or have high pKd
    query = """
        SELECT molecule_id, canonical_smiles, predicted_pkd 
        FROM discovery_ledger 
        WHERE predicted_pkd > 7.0 OR vina_docking_score < -7.0
    """
    leads_df = pd.read_sql_query(query, conn)
    conn.close()
    
    if leads_df.empty:
        print("[!] No high-affinity leads found in discovery_ledger to train synergy on.")
        print("    Waiting for the overnight screen to populate active leads.")
        return None, None
        
    print(f"Loaded {len(leads_df)} active leads. Expanding with {len(EXPANDED_ADJUVANTS)} adjuvants...")
    
    X, y = [], []
    
    for _, lead in leads_df.iterrows():
        lead_fp = get_fingerprint(lead['canonical_smiles'])
        
        for adj in EXPANDED_ADJUVANTS:
            adj_fp = get_fingerprint(adj['smiles'])
            
            # Feature vector: Concatenate lead and adjuvant fingerprints + base affinity
            features = np.concatenate([lead_fp, adj_fp, [lead['predicted_pkd']]])
            X.append(features)
            
            # Synthetic label for training: True synergy happens if both have complex structures 
            # and the lead has high affinity. (In a real scenario, this comes from physical assay data).
            # We'll mock a realistic distribution for the baseline model.
            synergy_prob = (lead['predicted_pkd'] / 10.0) * (np.sum(adj_fp) / 1024.0) * 10
            label = 1 if synergy_prob > 0.4 else 0
            y.append(label)
            
    X = np.array(X)
    y = np.array(y)
    
    print(f"Generated {len(X)} pairwise synergy vectors for training.")
    return X, y

def train_synergy():
    X, y = prepare_synergy_dataset()
    if X is None:
        return
        
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("[SYNERGY ENGINE] Training XGBoost Pharmacokinetic Shield Model...")
    model = xgb.XGBClassifier(
        n_estimators=100, 
        max_depth=5, 
        learning_rate=0.05, 
        objective='binary:logistic',
        eval_metric='auc'
    )
    
    model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=10)
    
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]
    
    acc = accuracy_score(y_test, preds)
    try:
        auc = roc_auc_score(y_test, probs)
    except ValueError:
        auc = 0.5 # Handle case where only 1 class is present in test set
        
    print(f"\n[SYNERGY METRICS] Accuracy: {acc:.4f} | ROC-AUC: {auc:.4f}")
    
    os.makedirs(MODELS_CACHE_DIR, exist_ok=True)
    model_path = os.path.join(MODELS_CACHE_DIR, 'synergy_xgboost.json')
    model.save_model(model_path)
    print(f"[SYNERGY ENGINE] Model weights saved to {model_path}")

if __name__ == "__main__":
    train_synergy()

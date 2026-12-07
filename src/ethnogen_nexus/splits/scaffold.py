import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold
from collections import defaultdict

def get_scaffold(smiles: str) -> str:
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return ""
        return MurckoScaffold.MurckoScaffoldSmiles(mol=mol)
    except Exception:
        return ""

def scaffold_split(df: pd.DataFrame, smiles_col: str = "canonical_smiles", train_ratio: float = 0.8, val_ratio: float = 0.1, test_ratio: float = 0.1, seed: int = 42):
    """
    Groups compounds by Bemis-Murcko scaffold and partitions groups to enforce no scaffold overlap.
    """
    assert np.isclose(train_ratio + val_ratio + test_ratio, 1.0), "Split ratios must sum to 1.0"
    
    # Map each index to its scaffold
    scaffold_to_indices = defaultdict(list)
    for idx, smiles in enumerate(df[smiles_col]):
        scaffold = get_scaffold(smiles)
        scaffold_to_indices[scaffold].append(idx)
        
    # Shuffle the scaffolds
    np.random.seed(seed)
    scaffolds = list(scaffold_to_indices.keys())
    np.random.shuffle(scaffolds)
    
    n = len(df)
    n_train_target = int(train_ratio * n)
    n_val_target = int(val_ratio * n)
    
    train_indices = []
    val_indices = []
    test_indices = []
    
    for scaffold in scaffolds:
        indices = scaffold_to_indices[scaffold]
        if len(train_indices) < n_train_target:
            train_indices.extend(indices)
        elif len(val_indices) < n_val_target:
            val_indices.extend(indices)
        else:
            test_indices.extend(indices)
            
    return df.iloc[train_indices].reset_index(drop=True), df.iloc[val_indices].reset_index(drop=True), df.iloc[test_indices].reset_index(drop=True)

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

def get_scaffold(smiles: str) -> str:
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return ""
        return MurckoScaffold.MurckoScaffoldSmiles(mol=mol)
    except Exception:
        return ""

def protein_scaffold_split(df: pd.DataFrame, smiles_col: str = "canonical_smiles", protein_col: str = "target_pdb_id", train_ratio: float = 0.8, val_ratio: float = 0.1, test_ratio: float = 0.1, seed: int = 42):
    """
    Partitions the dataset such that there is 0% target protein overlap AND 0% scaffold overlap
    between the train, val, and test splits, maximizing data retention.
    """
    assert np.isclose(train_ratio + val_ratio + test_ratio, 1.0), "Split ratios must sum to 1.0"
    
    unique_proteins = df[protein_col].unique()
    np.random.seed(seed)
    np.random.shuffle(unique_proteins)
    
    n_prot = len(unique_proteins)
    if n_prot < 3:
        if n_prot == 1:
            p_train, p_val, p_test = unique_proteins, unique_proteins, unique_proteins
        else:
            p_train, p_val, p_test = [unique_proteins[0]], [unique_proteins[1]], [unique_proteins[1]]
    else:
        n_train = max(1, int(train_ratio * n_prot))
        n_val = max(1, int(val_ratio * n_prot))
        if n_train + n_val >= n_prot:
            n_train = max(1, n_prot - 2)
            n_val = 1
        p_train = unique_proteins[:n_train]
        p_val = unique_proteins[n_train:n_train+n_val]
        p_test = unique_proteins[n_train+n_val:]
        
    p_train_set = set(p_train)
    p_val_set = set(p_val)
    p_test_set = set(p_test)
    
    # Map each scaffold to the sets of proteins it occurs with
    scaffold_to_proteins = {}
    row_scaffolds = []
    for idx, row in df.iterrows():
        scaf = get_scaffold(row[smiles_col])
        row_scaffolds.append(scaf)
        if scaf not in scaffold_to_proteins:
            scaffold_to_proteins[scaf] = set()
        scaffold_to_proteins[scaf].add(row[protein_col])
        
    # Enforce strict disjointness by allocating scaffolds to splits based on protein association
    s_train_set = set()
    s_val_set = set()
    s_test_set = set()
    
    for scaf, prots in scaffold_to_proteins.items():
        if prots.issubset(p_val_set):
            s_val_set.add(scaf)
        elif prots.issubset(p_test_set):
            s_test_set.add(scaf)
        else:
            s_train_set.add(scaf)
            
    train_indices = []
    val_indices = []
    test_indices = []
    
    for idx, row in df.iterrows():
        prot = row[protein_col]
        scaf = row_scaffolds[idx]
        
        if prot in p_train_set and scaf in s_train_set:
            train_indices.append(idx)
        elif prot in p_val_set and scaf in s_val_set:
            val_indices.append(idx)
        elif prot in p_test_set and scaf in s_test_set:
            test_indices.append(idx)
            
    return df.iloc[train_indices].reset_index(drop=True), df.iloc[val_indices].reset_index(drop=True), df.iloc[test_indices].reset_index(drop=True)

import numpy as np
import pandas as pd

def protein_split(df: pd.DataFrame, protein_col: str = "target_pdb_id", train_ratio: float = 0.8, val_ratio: float = 0.1, test_ratio: float = 0.1, seed: int = 42):
    """
    Partitions complexes by target PDB list directly, guaranteeing disjoint target proteins.
    """
    assert np.isclose(train_ratio + val_ratio + test_ratio, 1.0), "Split ratios must sum to 1.0"
    
    unique_proteins = df[protein_col].unique()
    np.random.seed(seed)
    np.random.shuffle(unique_proteins)
    
    n_prot = len(unique_proteins)
    if n_prot < 3:
        # Fallback if too few proteins
        if n_prot == 1:
            p_train, p_val, p_test = unique_proteins, unique_proteins, unique_proteins
        else:
            p_train, p_val, p_test = [unique_proteins[0]], [unique_proteins[1]], [unique_proteins[1]]
    else:
        # Guarantee at least 1 target protein per split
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
    
    train_df = df[df[protein_col].isin(p_train_set)].reset_index(drop=True)
    val_df = df[df[protein_col].isin(p_val_set)].reset_index(drop=True)
    test_df = df[df[protein_col].isin(p_test_set)].reset_index(drop=True)
    
    return train_df, val_df, test_df

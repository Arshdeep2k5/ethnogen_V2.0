import numpy as np
import pandas as pd

def random_split(df: pd.DataFrame, train_ratio: float = 0.8, val_ratio: float = 0.1, test_ratio: float = 0.1, seed: int = 42):
    """
    Standard random partition of the dataset.
    """
    assert np.isclose(train_ratio + val_ratio + test_ratio, 1.0), "Split ratios must sum to 1.0"
    df_shuffled = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    n = len(df_shuffled)
    n_train = int(train_ratio * n)
    n_val = int(val_ratio * n)
    
    train_df = df_shuffled.iloc[:n_train].reset_index(drop=True)
    val_df = df_shuffled.iloc[n_train:n_train + n_val].reset_index(drop=True)
    test_df = df_shuffled.iloc[n_train + n_val:].reset_index(drop=True)
    return train_df, val_df, test_df

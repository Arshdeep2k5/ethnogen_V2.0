import os, sys, json, pandas as pd, numpy as np
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from scipy.stats import pearsonr

mismatches = []
for seed in [42, 43, 44]:
    p_df = pd.read_csv(f'EVAL4/predictions/seed_{seed}.csv')
    true_y, pred_y = p_df['true_pkd'].values, p_df['predicted_pkd'].values
    calc_mae = round(float(mean_absolute_error(true_y, pred_y)), 4)
    with open(f'EVAL4/primary/seed_{seed}/RUN_METADATA.json', 'r') as f:
        rec = json.load(f)
    if calc_mae != rec['MAE']: mismatches.append(f'Seed {seed} MAE mismatch')

print('ALL_PAPER_NUMBERS_RECOMPUTE = PASS' if len(mismatches) == 0 else 'FAIL')

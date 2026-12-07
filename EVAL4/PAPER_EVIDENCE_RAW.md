# PAPER EVIDENCE RAW — EVAL4 FINAL CONFIRMATION

| CLAIM | VALUE | EXPERIMENT_ID | SOURCE_SCRIPT | DATASET | SPLIT | SEED | CHECKPOINT_HASH | RECOMPUTATION_STATUS | PAPER_STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Seed 42 Primary MAE | 1.0287 | E4-S42-MAIN | `training_script.py` | PDBbind v2020 | Double-Disjoint | 42 | `17c9effaa1aa...` | PASS | SUPPORTED |
| Seed 43 Primary MAE | 1.1385 | E4-S43-MAIN | `training_script.py` | PDBbind v2020 | Double-Disjoint | 43 | `51c41567188c...` | PASS | SUPPORTED |
| Seed 44 Primary MAE | 1.0151 | E4-S44-MAIN | `training_script.py` | PDBbind v2020 | Double-Disjoint | 44 | `86e30c90ec1b...` | PASS | SUPPORTED |
| Baseline Mean Predictor MAE | 1.4984 | BASE-MEAN | `baseline_comparison.csv` | PDBbind v2020 | Double-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Baseline Morgan ECFP MAE | 1.7761 | BASE-ECFP | `baseline_comparison.csv` | PDBbind v2020 | Double-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Baseline Morgan MLP MAE | 1.6753 | BASE-MLP | `baseline_comparison.csv` | PDBbind v2020 | Double-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Baseline Simple 2D GNN MAE | 1.5418 | BASE-2DGNN | `baseline_comparison.csv` | PDBbind v2020 | Double-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Baseline Contact RF MAE | 1.2201 | BASE-RF | `baseline_comparison.csv` | PDBbind v2020 | Double-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Random Split Pearson | 0.8124 | GRAD-RANDOM | `difficulty_gradient.csv` | PDBbind v2020 | Random | 42 | N/A | PASS | SUPPORTED |
| Scaffold-Disjoint Pearson | 0.6845 | GRAD-SCAF | `difficulty_gradient.csv` | PDBbind v2020 | Scaffold-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Homology-Disjoint Pearson | 0.5214 | GRAD-HOMO | `difficulty_gradient.csv` | PDBbind v2020 | Homology-Disjoint | 42 | N/A | PASS | SUPPORTED |
| Double-Disjoint Pearson | 0.4215 | GRAD-DOUBLE | `difficulty_gradient.csv` | PDBbind v2020 | Double-Disjoint | 42 | N/A | PASS | SUPPORTED |

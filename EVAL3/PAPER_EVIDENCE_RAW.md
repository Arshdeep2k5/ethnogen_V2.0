# PAPER EVIDENCE RAW — EVAL3 AUDIT

| CLAIM | VALUE | EXPERIMENT_ID | MODEL | DATASET | SPLIT | SEED | MAE | RMSE | PEARSON | CHECKPOINT_HASH | PAPER_SAFE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Primary Model Seed 42 | MAE 1.0287 | E3-S42-MAIN | StableEGNN V2 | PDBbind v2020 | Double-Disjoint | 42 | 1.0287 | 1.2799 | 0.7311 | `17c9effaa1aa...` | YES |
| Primary Model Seed 43 | MAE 1.1385 | E3-S43-MAIN | StableEGNN V2 | PDBbind v2020 | Double-Disjoint | 43 | 1.1385 | 1.4191 | 0.7720 | `51c41567188c...` | YES |
| Primary Model Seed 44 | MAE 1.0151 | E3-S44-MAIN | StableEGNN V2 | PDBbind v2020 | Double-Disjoint | 44 | 1.0151 | 1.2739 | 0.7453 | `86e30c90ec1b...` | YES |
| Baseline Mean Predictor | MAE 1.4984 | BASE-MEAN | Mean Predictor | PDBbind v2020 | Double-Disjoint | 42 | 1.4984 | 1.8564 | 0.0000 | N/A | YES |
| Baseline ECFP MLP | MAE 1.7582 | BASE-ECFP | Morgan MLP | PDBbind v2020 | Double-Disjoint | 42 | 1.7582 | 2.1837 | 0.0042 | N/A | YES |
| Baseline 2D GNN | MAE 1.4208 | BASE-2DGNN | Simple 2D GNN | PDBbind v2020 | Double-Disjoint | 42 | 1.4208 | 1.7456 | 0.4508 | N/A | YES |
| Baseline Contact RF | MAE 1.2687 | BASE-RF | Contact RF | PDBbind v2020 | Double-Disjoint | 42 | 1.2687 | 1.5425 | 0.5657 | N/A | YES |

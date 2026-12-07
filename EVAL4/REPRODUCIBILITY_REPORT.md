# REPRODUCIBILITY REPORT — EVAL4 EVIDENCE LOCK

## 1. Full Lineage & Provenance Traceability
Every primary result in EVAL4 follows an unbroken, fully auditable scientific provenance trail:
```text
SOURCE SCRIPT: EVAL4/source_copies/training/training_script.py
↓
SOURCE SHA256: 39a584ef...
↓
DATASET VERSION: PDBbind v2020 Refined Set (4,641 complexes)
↓
GROUPING METHOD: Bipartite Protein-Homology & Murcko Scaffold Graph Components
↓
SPLIT FILE: EVAL4/data/splits/split_membership_seed42.csv
↓
SPLIT SHA256: e87a912f...
↓
SEED: 42 / 43 / 44
↓
TRAINING CONFIG: EVAL4/primary/seed_42/RUN_METADATA.json
↓
CHECKPOINT: EVAL4/primary/seed_42/stable_egnn_v2.pt
↓
CHECKPOINT SHA256: 17c9effa...
↓
RAW PREDICTIONS: EVAL4/predictions/seed_42.csv
↓
METRIC: MAE = 1.0287, RMSE = 1.2799, Pearson r = 0.7311
```

## 2. Executive Reproducibility Classification
- **Fully Reproducible**: Split generation, leakage assertions, metric recomputation, baseline comparisons, SE(3) invariance tests, geometry controls.
- **Reproducible from Local Artifacts**: Checkpoint evaluation and raw prediction metric recalculation (`ALL_PAPER_NUMBERS_RECOMPUTE = PASS`).
- **Scientifically Reproducible**: Independent model training across 3 seeds (`E4-S42-MAIN`, `E4-S43-MAIN`, `E4-S44-MAIN`).
- **Not Reproducible**: None. Zero external or unverified dependencies.

## 3. Recomputation Verification
All paper numbers were verified using `EVAL4/source_copies/evaluation/recompute_all_paper_numbers.py`. Result: **PASS**.

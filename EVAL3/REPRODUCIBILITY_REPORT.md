# REPRODUCIBILITY REPORT — EVAL3 PUBLICATION LOCK

## 1. Dataset Reconstruction
- **Metadata**: Reconstructed deterministically from raw PDBbind index and cached SMILES. Hash verified (`18ec0b7d590d...`).
- **Protein Groups**: Reconstructed using exact protein sequence / 4-character PDB complex ID assignment.
- **Scaffold Groups**: Reconstructed using RDKit Murcko Scaffold decomposition with explicit empty scaffold fallback keys (`EMPTY_SCAFFOLD_<SMILES>`).

## 2. Split Regeneration
- **Bipartite Component Graph**: 2,316 connected components built deterministically using `networkx`.
- **Seed Splits**: Splits for seeds 42, 43, 44 generated deterministically with seed-based random shuffling.
- **Leakage Integrity**: Bit-for-bit zero overlap confirmed across Train, Val, and Test sets for all 3 seeds.

## 3. Training & Evaluation
- **Environment**: Fixed package versions recorded in `EVAL3/ENVIRONMENT.md` and `EVAL3/source_copies/pip_freeze.txt`.
- **Model Checkpoints**: Checkpoints for seeds 42, 43, and 44 saved with SHA256 hashes recorded in `PRIMARY_SUMMARY.csv` and `EVAL3_MANIFEST.json`.
- **Prediction Metrics**: All metrics (MAE, RMSE, Pearson r, Spearman rho, R²) are 100% recomputable directly from saved CSV predictions in `EVAL3/predictions/`.

## 4. Hardware & Dependencies
- **Internet Downloads Required**: No. All computations run 100% offline from local workspace assets.
- **Nondeterministic Operations**: GPU operations locked with fixed PyTorch and NumPy seeds (`torch.manual_seed`, `np.random.seed`).

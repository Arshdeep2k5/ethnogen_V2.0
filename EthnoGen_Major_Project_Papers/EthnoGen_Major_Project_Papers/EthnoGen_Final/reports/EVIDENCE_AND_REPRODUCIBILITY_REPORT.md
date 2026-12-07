# EthnoGen Evidence and Reproducibility Report

This archive combines the final anonymous manuscript with the recovered forensic evidence documents. The strongest directly supported results are:

- 2,000-candidate pilot reduced to 27 candidates at S-6.
- 4,641 usable PDBbind v2020 complexes retained for affinity evaluation.
- StableEGNN double-disjoint three-seed MAE 1.3067 +/- 0.0225 pKd and Pearson 0.3488 +/- 0.0399.
- Contact Random Forest MAE 1.2654 and Pearson 0.4605 on the same strict benchmark.
- Fixed-test active-learning MAE 1.5143 -> 1.4764 after two 100-example acquisition rounds.

The package also records the evidence boundary explicitly: target-specific docking/lead claims are excluded from the headline results because the archived runners contain fallback scoring paths and the pilot metadata contains a target-identity inconsistency.

The report is based on recovered manuscript/evidence files; it is not a substitute for the original EthnoGen repository, raw candidate CSVs, raw target structures, checkpoints, or execution logs.

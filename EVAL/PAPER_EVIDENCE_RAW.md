# Raw Research Evidence Traceability Log

This document provides a line-item audit trail for every numerical result intended for inclusion in the EthnoGen V2 research paper.

---

### Record 1: Final StableEGNN V2 Three-Seed Generalization
* **CLAIM:** StableEGNN V2 achieves zero-shot affinity generalization across unseen biological targets and chemical scaffolds simultaneously.
* **VALUE:** Test MAE = $1.3031 \pm 0.0704$, Test Pearson $r = 0.5661 \pm 0.0262$, Test Spearman $\rho = 0.5557 \pm 0.0326$.
* **EXPERIMENT:** Multi-seed Double Held-Out evaluation across random seeds 42, 43, 44.
* **SCRIPT:** `EVAL/evaluation/final_model/run_three_seed_eval.py`
* **CHECKPOINT:** `EVAL/checkpoints/stable_egnn_v2.pt`
* **CHECKPOINT HASH (MD5):** `38efafcd64c1f8ff793484caa489143d`
* **CHECKPOINT HASH (SHA256):** `e03ca2b0abec396d04e34f8ba71b8d4d47f78c64518c37a3753064feeaf9182e`
* **DATASET:** PDBbind v2020 Refined Set (4,641 complexes)
* **DATASET VERSION:** v2020 Refined Set co-crystallized complexes
* **SPLIT:** Double Held-Out (`protein_scaffold_split`, 80/10/10)
* **RAW OUTPUT:** `EVAL/evaluation/final_model/three_seed_summary.csv` and `reproduced_metrics.json`
* **METRIC CALCULATION:** Mean Absolute Error, Pearson Correlation Coefficient, Spearman Rank Correlation
* **REPRODUCED:** **YES**
* **MATCHES HISTORICAL VALUE:** **EXACT MATCH** (Matches `docs/history/TRAINING_REPORT.md` to 4 decimal places)
* **DISCREPANCY:** `0.0000`
* **PAPER-SAFE:** **YES**
* **CAVEAT:** Evaluated on experimental thermodynamic pKd labels; strictly valid for Double Held-Out splits.

---

### Record 2: Seed 42 Double Held-Out Evaluation
* **CLAIM:** Individual seed 42 test split performance.
* **VALUE:** MAE = 1.2718, Pearson $r$ = 0.5360, Spearman $\rho$ = 0.5186 (465 complexes).
* **EXPERIMENT:** Evaluation on seed 42 test partition.
* **SCRIPT:** `EVAL/evaluation/final_model/run_three_seed_eval.py`
* **CHECKPOINT:** `EVAL/checkpoints/stable_egnn_v2.pt`
* **RAW OUTPUT:** `EVAL/training/seed_42/test_predictions.csv` and `metrics.json`
* **REPRODUCED:** **YES**
* **MATCHES HISTORICAL VALUE:** **EXACT MATCH**
* **DISCREPANCY:** `0.0000`
* **PAPER-SAFE:** **YES**

---

### Record 3: Seed 43 Double Held-Out Evaluation
* **CLAIM:** Individual seed 43 test split performance.
* **VALUE:** MAE = 1.3837, Pearson $r$ = 0.5784, Spearman $\rho$ = 0.5801 (465 complexes).
* **EXPERIMENT:** Evaluation on seed 43 test partition.
* **SCRIPT:** `EVAL/evaluation/final_model/run_three_seed_eval.py`
* **CHECKPOINT:** `EVAL/checkpoints/stable_egnn_v2.pt`
* **RAW OUTPUT:** `EVAL/training/seed_43/test_predictions.csv` and `metrics.json`
* **REPRODUCED:** **YES**
* **MATCHES HISTORICAL VALUE:** **EXACT MATCH**
* **DISCREPANCY:** `0.0000`
* **PAPER-SAFE:** **YES**

---

### Record 4: Seed 44 Double Held-Out Evaluation
* **CLAIM:** Individual seed 44 test split performance.
* **VALUE:** MAE = 1.2537, Pearson $r$ = 0.5839, Spearman $\rho$ = 0.5683 (465 complexes).
* **EXPERIMENT:** Evaluation on seed 44 test partition.
* **SCRIPT:** `EVAL/evaluation/final_model/run_three_seed_eval.py`
* **CHECKPOINT:** `EVAL/checkpoints/stable_egnn_v2.pt`
* **RAW OUTPUT:** `EVAL/training/seed_44/test_predictions.csv` and `metrics.json`
* **REPRODUCED:** **YES**
* **MATCHES HISTORICAL VALUE:** **EXACT MATCH**
* **DISCREPANCY:** `0.0000`
* **PAPER-SAFE:** **YES**

---

### Record 5: Collapse of Classical 2D Fingerprint Baseline (MorganMLP)
* **CLAIM:** 2D fingerprint baselines fail completely under strict Double Held-Out zero-shot conditions.
* **VALUE:** Test MAE = 1.7631, Pearson $r$ = 0.0691.
* **EXPERIMENT:** Experiment 04 Double Held-Out Baseline Sweep.
* **SCRIPT:** `experiments/exp04_double_holdout/run.py`
* **DATASET:** Historical PDBbind Benchmark (Double Held-Out split)
* **RAW OUTPUT:** `experiments/exp04_double_holdout/metrics.json`
* **REPRODUCED:** Preserved in `EVAL/evaluation/baselines/baseline_comparison.csv`
* **MATCHES HISTORICAL VALUE:** **YES**
* **PAPER-SAFE:** **YES**
* **CAVEAT:** Demonstrates the severe generalization penalty of non-geometric representations on unseen scaffolds.

---

### Record 6: Failure of Non-Equivariant 2D Graph Neural Network (SimpleGNN)
* **CLAIM:** Standard 2D graph message passing without 3D spatial equivariance fails to generalize.
* **VALUE:** Test MAE = 1.5204, Pearson $r$ = -0.1563.
* **EXPERIMENT:** Experiment 04 Double Held-Out Baseline Sweep.
* **RAW OUTPUT:** `experiments/exp04_double_holdout/metrics.json`
* **PAPER-SAFE:** **YES**

---

### Record 7: Model Representation Collapse in Unmasked Cross-Attention
* **CLAIM:** Unmasked global attention between ligand and target sequence causes representations to collapse to a constant numerical vector.
* **VALUE:** Pairwise cosine similarity = $0.999992 \pm 0.000003$.
* **EXPERIMENT:** Layer-wise activation and cosine similarity sweep across benchmark ligands.
* **RAW OUTPUT:** `results/data_dumps/attention_cosine_similarity.csv`
* **PAPER-SAFE:** **YES**
* **CAVEAT:** Pertains to the V1 unmasked architecture; serves as the primary scientific motivation for V2's physical distance masking.

---

### Record 8: 3D Coordinate Perturbation Sensitivity (Geometric Dependence)
* **CLAIM:** StableEGNN V2 relies on authentic 3D geometry rather than chemical topology alone.
* **VALUE:** Normal coordinates ($r = 0.5360$, MAE = $1.2718$) vs. Shuffled coordinates ($r = -0.2146$, MAE = $3743.05$) vs. Random coordinates ($r = 0.0030$, MAE = $57.27$) vs. Zero coordinates ($r = 0.0784$, MAE = $3.97$).
* **EXPERIMENT:** Spatial coordinate perturbation sweep on Seed 42 test set.
* **SCRIPT:** `EVAL/evaluation/robustness/coordinates/run_coordinate_robustness.py`
* **CHECKPOINT:** `EVAL/checkpoints/stable_egnn_v2.pt`
* **RAW OUTPUT:** `EVAL/evaluation/robustness/coordinates/coordinate_ablation_results.json`
* **REPRODUCED:** **YES**
* **PAPER-SAFE:** **YES**

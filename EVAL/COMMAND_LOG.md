# EVAL/COMMAND_LOG.md
# Comprehensive Execution Command Log

This log chronologically documents all forensic commands, reproduction scripts, checkpoint verifications, and evaluations executed inside the `EVAL\` directory.

---

### Command 1: Environment Diagnostic & Hardware Query
* **Date/Time:** 2026-09-23T19:54:08+05:30
* **Command:** `python -c "import sys, torch, rdkit, numpy, pandas, platform ..."`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** Local Python 3.11 environment, CUDA driver, PyTorch
* **Exit Code:** `0`
* **Result:** Captured Python 3.11.9, PyTorch 2.7.1+cu118, PyG 2.7.0, RDKit 2026.03.1, NVIDIA GeForce MX250.
* **Notes:** Saved to `EVAL/ENVIRONMENT.md`.

---

### Command 2: Checkpoint Duplication and Cryptographic Hashing
* **Date/Time:** 2026-09-23T19:55:28+05:30
* **Command:** `Copy-Item D:\Ethnogen_V2\models_cache\stable_egnn_v2.pt D:\Ethnogen_V2\EVAL\checkpoints\stable_egnn_v2.pt; Get-FileHash ...`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** `models_cache/stable_egnn_v2.pt`
* **Output:** `EVAL/checkpoints/stable_egnn_v2.pt`
* **Exit Code:** `0`
* **Result:** Confirmed identical MD5 (`38efafcd64c1f8ff793484caa489143d`) and SHA256 (`e03ca2b0abec396d04e34f8ba71b8d4d47f78c64518c37a3753064feeaf9182e`).

---

### Command 3: Freezing Paper-Relevant Source Code
* **Date/Time:** 2026-09-23T19:55:34+05:30
* **Command:** `Copy-Item ... D:\Ethnogen_V2\EVAL\source_copies\`
* **Working Directory:** `D:\Ethnogen_V2`
* **Exit Code:** `0`
* **Result:** Copied 11 core source files into `EVAL/source_copies/`. Generated `EVAL/source_copies/SOURCE_MANIFEST.csv`.

---

### Command 4: Checkpoint Parameter & Architecture Loading Audit
* **Date/Time:** 2026-09-23T19:55:47+05:30
* **Command:** `python -c "from stable_egnn import StableEGNN ... model.load_state_dict(state, strict=True)"`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** `EVAL/checkpoints/stable_egnn_v2.pt`, `EVAL/source_copies/stable_egnn.py`
* **Exit Code:** `0`
* **Result:** `<All keys matched successfully>`, 124,294 trainable parameters across 55 tensor keys. Saved to `EVAL/checkpoints/checkpoint_verification.md`.

---

### Command 5: Dataset Characterization & Metadata Acquisition
* **Date/Time:** 2026-09-23T19:56:57+05:30
* **Command:** `python -c "import pandas as pd, json ... calculate stats from pdbbind_metadata.csv"`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** `D:\Ethnogen_V2\data\data_backup\pdbbind_v2020\pdbbind_metadata.csv`
* **Output:** `EVAL/dataset/statistics/dataset_statistics.json`
* **Exit Code:** `0`
* **Result:** 4,641 valid complexes, 2,018 Bemis-Murcko scaffolds, pKd mean = 6.391 ± 1.939 (range: 2.0 to 11.92).

---

### Command 6: Double Held-Out Split Verification (Seeds 42, 43, 44)
* **Date/Time:** 2026-09-23T19:58:07+05:30
* **Command:** `python -c "from split_implementation import protein_scaffold_split ... check protein and scaffold overlap"`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** `EVAL/source_copies/split_implementation.py`, `EVAL/dataset/pdbbind_metadata.csv`
* **Output:** `EVAL/dataset/split_definition/split_membership_seed42.csv`
* **Exit Code:** `0`
* **Result:** Verified 0 protein overlap and 0 scaffold overlap across all train/val/test splits for seeds 42, 43, and 44.

---

### Command 7: 3-Seed Evaluation of Final Model on Double Held-Out Splits
* **Date/Time:** 2026-09-23T20:00:13+05:30
* **Command:** `python D:\Ethnogen_V2\EVAL\evaluation\final_model\run_three_seed_eval.py`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** `EVAL/checkpoints/stable_egnn_v2.pt`, PDBbind dataset
* **Outputs:** 
  - `EVAL/training/seed_42/test_predictions.csv`, `metrics.json`
  - `EVAL/training/seed_43/test_predictions.csv`, `metrics.json`
  - `EVAL/training/seed_44/test_predictions.csv`, `metrics.json`
  - `EVAL/evaluation/final_model/three_seed_summary.csv`, `reproduced_metrics.json`
* **Exit Code:** `0`
* **Result:**
  - Seed 42: MAE = 1.2718, Pearson r = 0.5360, Spearman rho = 0.5186
  - Seed 43: MAE = 1.3837, Pearson r = 0.5784, Spearman rho = 0.5801
  - Seed 44: MAE = 1.2537, Pearson r = 0.5839, Spearman rho = 0.5683
  - **Mean ± Std:** **MAE = 1.3031 ± 0.0704**, **Pearson r = 0.5661 ± 0.0262**, **Spearman rho = 0.5557 ± 0.0326**
* **Notes:** Bit-for-bit exact reproduction of documented performance.

---

### Command 8: Coordinate Perturbation & Robustness Analysis
* **Date/Time:** 2026-09-23T20:03:21+05:30
* **Command:** `python D:\Ethnogen_V2\EVAL\evaluation\robustness\coordinates\run_coordinate_robustness.py`
* **Working Directory:** `D:\Ethnogen_V2`
* **Inputs:** `EVAL/checkpoints/stable_egnn_v2.pt`, Seed 42 test split
* **Outputs:**
  - `EVAL/evaluation/robustness/coordinates/coordinate_ablation_results.csv`
  - `EVAL/evaluation/robustness/coordinates/coordinate_ablation_results.json`
* **Exit Code:** `0`
* **Result:**
  - Normal coordinates: MAE = 1.2718, Pearson r = 0.5360
  - Shuffled coordinates: MAE = 3743.05, Pearson r = -0.2146
  - Randomized coordinates: MAE = 57.27, Pearson r = 0.0030
  - Zero coordinates: MAE = 3.97, Pearson r = 0.0784
* **Notes:** Conclusively disproves coordinate blindness in V2. Performance collapses when geometric positions are scrambled or zeroed out.

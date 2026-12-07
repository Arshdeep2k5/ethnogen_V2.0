# EVAL2 Command & Reproducibility Execution Log

This log chronologically tracks every operation, dataset generation, model training, evaluation script, and metric computation for the **EVAL2** scientific evaluation package.

---

### Command 1: Environment Diagnostic & Hardware Architecture Capture
* **Timestamp:** 2026-09-23T20:30:30 IST
* **Script:** `EVAL2/scratch/record_environment.py`
* **Working Directory:** `D:\Ethnogen_V2`
* **Output Artifact:** `EVAL2/ENVIRONMENT.md`
* **Findings:** Captured Python 3.11.9, PyTorch 2.7.1+cu118, PyTorch Geometric 2.7.0, RDKit 2026.03.1, NumPy 1.26.4, pandas 2.3.3, scipy 1.17.1, scikit-learn 1.8.0, NVIDIA GeForce MX250 (2.0 GB VRAM).

---

### Command 2: Git Repository Forensic State Snapshot
* **Timestamp:** 2026-09-23T20:32:00 IST
* **Working Directory:** `D:\Ethnogen_V2`
* **Output Artifact:** `EVAL2/local_git_state.md`
* **Findings:** Branch `main`, HEAD `fdd0e5a1a6d6fd4c19d9a09f323ce9d82a6ab4ca`, all `EVAL/` and `EVAL2/` artifacts isolated strictly as local uncommitted packages.

---

### Command 3: Freezing Paper-Relevant Source Code
* **Timestamp:** 2026-09-23T20:33:00 IST
* **Working Directory:** `D:\Ethnogen_V2`
* **Target Directory:** `EVAL2/source_copies/`
* **Output Artifact:** `EVAL2/source_copies/SOURCE_MANIFEST.csv`
* **Findings:** Copied 7 core source files bit-for-bit into `EVAL2/source_copies/`. Generated `pip_freeze.txt` for absolute environmental reproducibility.

---

### Command 4: Downstream Capability and Discovery State Audit
* **Timestamp:** 2026-09-23T20:46:00 IST
* **Working Directory:** `D:\Ethnogen_V2`
* **Target Directory:** `EVAL2/evaluation/`
* **Output Artifact:** `EVAL2/evaluation/downstream_capability_audit.md`
* **Findings:** Audited `drugbank.db` (1.08 GB). Confirmed 50 screened leads, 0 verified leads, 100% routed to `ANOMALY_QUARANTINE` by the active learning $|\Delta| > 2.0$ gate. Classified components into REAL vs HEURISTIC vs DEMO-ONLY.

---

### Command 5: Protein Sequence Normalization & Murcko Scaffold Extraction
* **Timestamp:** 2026-09-23T20:47:00 IST
* **Script:** `EVAL2/scratch/extract_groups.py`
* **Inputs:** `data/data_backup/pdbbind_v2020/pdbbind_metadata.csv` (4,641 complexes), `{pdb_id}_protein.pdb`, `{pdb_id}_pocket.pdb`
* **Target Directory:** `EVAL2/dataset/`
* **Output Artifacts:**
  - `EVAL2/dataset/protein_groups.csv`
  - `EVAL2/dataset/scaffold_groups.csv`
  - `EVAL2/dataset/molecular_metadata.csv`
  - `EVAL2/dataset/dataset_statistics.json`
  - `EVAL2/dataset/dataset_provenance.md`
* **Objective:** Fix Methodological Weakness #2 (canonical Murcko SMILES strings) and #3 (biological protein sequence groups instead of naive PDB IDs).

---

### Command 6: Double-Disjoint Split Generation (Seeds 42, 43, 44)
* **Timestamp:** 2026-09-23T21:34:00 IST
* **Script:** `EVAL2/scratch/run_splits.py`
* **Target Directory:** `EVAL2/dataset/split_definition/`
* **Output Artifacts:**
  - `seed_{42,43,44}/membership.csv`
  - `seed_{42,43,44}/split_integrity.json`
  - `split_summary.json`
  - `methodology.md`
* **Findings:** Zero protein and scaffold leakage asserted and verified mathematically across all three seed partitions.

---

### Command 7: Multi-Modal Data Leakage Audit
* **Timestamp:** 2026-09-23T21:34:30 IST
* **Script:** `EVAL2/scratch/run_leakage_audit.py`
* **Output Artifact:** `EVAL2/evaluation/statistics/leakage_audit.md`
* **Findings:** All three splits passed with zero overlap across complex IDs, normalized protein sequences, Murcko scaffolds, and canonical SMILES.


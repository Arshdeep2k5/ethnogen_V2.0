# Pipeline Authenticity Audit: Dual-Reality Architecture Analysis

**Evaluation Date:** 2026-09-23  
**Auditor:** Antigravity Forensic Intelligence  
**Focus:** Scientific vs Demonstration Path Verification  

---

## 1. Executive Summary

An exhaustive code audit of the EthnoGen V2 runtime execution paths reveals **two fundamentally distinct pipeline implementations**:
1. **The Headless Production Screening Path (`run_production_screen.py`):** **`[RESEARCH-SAFE]`**  
   Executes authentic physical docking via native C++ binaries (`bin/vina.exe`), 3D steric pocket clash checking, and genuine neural affinity inference using `models_cache/stable_egnn_v2.pt`.
2. **The FastAPI / Web UI Interactive Path (`funnel.py`):** **`[DEMO-ONLY / NOT FOR PUBLICATION]`**  
   Explicitly mocks AutoDock Vina physical docking using randomized normal noise. Results originating from the Web UI must not be quoted as empirical evidence in any research publication.

---

## 2. Forensic Code Walkthrough

### 2.1 The Headless Production Screening Path (`run_production_screen.py`)
* **Status:** `[RESEARCH-SAFE]`
* **Affinity Model:** Invokes `predict_affinity()` in `src/ethnogen_nexus/pipeline/stage_6_affinity.py`. This loads the real 518 KB checkpoint `models_cache/stable_egnn_v2.pt` into memory and executes a true 3D forward pass on GPU.
* **AutoDock Vina Docking:** Directly constructs command-line arguments and launches `bin/vina.exe` via `subprocess.run()`. It generates true PDBQT ligand and receptor files in temporary working directories and parses binding free energy ($\Delta G$ in kcal/mol) directly from the Vina stdout output log.
* **Steric Pocket Clash Check:** Calls `stage_5_conformation.py` with 100 random seeds, checking pairwise ligand-to-pocket atom distances to ensure a minimum clearance $\ge 1.8 \text{ \AA}$.

### 2.2 The FastAPI / Web UI Funnel (`funnel.py`)
* **Status:** `[DEMO-ONLY / NOT FOR PUBLICATION]`
* **Evidence of Mocked Vina:**
  In `src/ethnogen_nexus/pipeline/funnel.py`, lines 240–243:
  ```python
  if metalloprotein_flag:
      record["vina_binary_used"] = "autodock4_zn"
      vina_score = predicted_vina_equiv + 0.5  # Add a little noise
  else:
      record["vina_binary_used"] = "vina"
      vina_score = predicted_vina_equiv + (np.random.randn() * 0.2)
  ```
* **Implication:** The Web UI was engineered as a rapid, interactive demo for presentations where waiting 2–5 minutes for a full AutoDock Vina subprocess would hang the browser.

---

## 3. Classification Summary for Manuscript Authors

| Pipeline Component | Entrypoint | Physical Execution Status | Publication Suitability |
|---|---|---|---|
| **Headless Production Batch** | `run_production_screen.py` | 100% Real Subprocess & Checkpoint | **RESEARCH-SAFE** |
| **Active Learning Active Fine-Tuning** | `scripts/v2/fine_tune_active.py` | Real PyTorch Backpropagation | **RESEARCH-SAFE** |
| **Interactive Research Dashboard** | `api_unified.py` / `funnel.py` | Mocked Vina Docking ($\pm 0.2$ noise) | **DEMO-ONLY (DO NOT CITE)** |
| **Quarantine Anomaly Table** | `drugbank.db` (`discovery_ledger`) | Real outputs of production screen | **RESEARCH-SAFE (With Caveat: 0 Verified)** |

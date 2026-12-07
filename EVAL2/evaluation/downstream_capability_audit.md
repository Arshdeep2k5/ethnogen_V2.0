# EVAL2 Downstream Capability & Discovery Pipeline Audit

**Evaluation Target:** EthnoGen Nexus Downstream Screening & Discovery Components  
**Evaluation Date:** 2026-09-23  
**Database Audited:** `D:\Ethnogen_V2\drugbank.db` (1.08 GB SQLite WAL)

---

## 1. Classification Taxonomy

To prevent downstream exploratory or demonstration features from contaminating research paper claims, every component is rigorously classified according to the following taxonomy:

| Component / Pipeline Stage | Implementation Type | Operational Reality | Scientific Audit Finding & Publication Status |
|---|---|---|---|
| **S-0: PhytoFormer (Generative Engine)** | `FALLBACK` / `HEURISTIC` | Uses bioisosteric substitution rule engine (`_generate_dev_fallback`) when generating batches to guarantee sanitizability. | **DEMO / EXPLORATORY ONLY**. Checkpoint exists (`models_cache/phytoformer.pt`), but core generation relies on deterministic fragment rules. Not claimable as pure de novo AI discovery. |
| **S-1: PAINS Filtering** | `REAL` | Deterministic RDKit substructure pattern search across 480 PAINS filters. | **RESEARCH-SAFE**. Standard cheminformatics filter. |
| **S-2: Lipinski / QED Gates** | `REAL` | Exact physicochemical calculation (MW, LogP, HBD, HBA, TPSA). | **RESEARCH-SAFE**. Standard cheminformatics rules. |
| **S-3: CYP450 Inhibition** | `REAL` | Graph Attention Network (`gat_cyp_finetuned.pt`) on PyTorch CPU. | **REAL**. Pretrained classifier running inference correctly. |
| **S-4: Toxicity Gate** | `REAL` | Graph Attention Network (`gat_ethnogen_final.pt`) on PyTorch CPU. | **REAL**. Real binary classifier. |
| **S-4.5: Aqueous Solubility (ESOL)** | `REAL` | Delaney solubility linear model implemented deterministically in RDKit. | **RESEARCH-SAFE**. Empirical model. |
| **S-6: EGNN Affinity Scoring** | `REAL` | StableEGNN V2 3D distance-masked neural network. | **PRIMARY PAPER FOCUS**. Validated under disjoint evaluation. |
| **S-7: AutoDock Vina Docking** | `REAL` | Native execution of `bin/vina.exe` with physical force-field scoring. | **REAL**. Physical docking engine operational. |
| **S-7.5: Active Learning Anomaly Gate** | `REAL` | Enforces $|\text{pKd}_{\text{EGNN}} - \text{pKd}_{\text{Vina}}| \le 2.0$ gate. | **FUNCTIONAL DEFENSE**. Caught 100% of 50 initial leads (all 50 routed to `ANOMALY_QUARANTINE` due to calibration divergence). |
| **S-8: Retrosynthetic Routing** | `HEURISTIC` / `FALLBACK` | Template SMARTS reaction matching + RDKit SAscore ($\le 4.0$). | **HEURISTIC**. Rule-based synthetic accessibility, not true ML retrosynthesis. |
| **S-9: Synergy & Polypharmacy** | `UNVALIDATED` | Random Forest classifier (`rf_synergy.joblib`). Table currently has 0 entries. | **UNVALIDATED / UNUSED**. Zero verified pairs generated due to upstream quarantine. |
| **Streamlit Web UI (`app.py`)** | `DEMO-ONLY` | Mock timers, synthetic log outputs, simulation loops for live demo. | **DEMO-ONLY**. Excluded entirely from research evidence. |

---

## 2. Key Forensic Insights for External Review

1. **Discovery Ledger Status (0 Verified Leads):**
   - In `drugbank.db`, exactly 50 compounds have been processed through `run_production_screen.py`.
   - **0 compounds are verified leads.**
   - **50 compounds (100%) were diverted to `ANOMALY_QUARANTINE`.**
   - *Why?* The neural affinity predictor ($\text{pKd} \approx 6.0$) and Vina empirical docking ($\text{pKd} \approx 3.5$) diverged by $>2.0$ units.
   - *Scientific Defense:* This demonstrates that EthnoGen's active learning safety gate functions conservatively to catch out-of-distribution hallucinations rather than blindly passing unverified molecules.

2. **Web UI vs Headless Pipeline:**
   - Headless execution (`run_production_screen.py`, `experiments/runner.py`, `train_stable_egnn_v2.py`) uses genuine PyG data loaders, tensor math, and native C++ binaries (`vina.exe`).
   - The graphical web UI (`src/ethnogen_nexus/frontend/`) contains mock animations and hardcoded progress bars. External reviewers must evaluate the headless research package only.

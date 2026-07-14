---
title: "Intel Unnati Summer Hackathon: Appendix Slide"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["hackathon", "appendix"]
---

# 📓 EthnoGen: Technical Appendix
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-09  

---

## 1. TERMINOLOGY GLOSSARY & ABBREVIATIONS

*   **ADMET:** Absorption, Distribution, Metabolism, Excretion, and Toxicity.
*   **CADD:** Computer-Aided Drug Discovery.
*   **CYP450:** Cytochrome P450 (major enzyme family involved in drug metabolism).
*   **EGNN:** E(n)-Equivariant Graph Neural Network.
*   **ESM-2:** Evolutionary Scale Modeling (protein language transformer).
*   **ESOL:** Estimated Aqueous Solubility (Delaney model).
*   **FVS:** Forward Virtual Synthesis (retrosynthetic late-stage functionalization).
*   **hERG:** human Ether-à-go-go-Related Gene (cardiac ion channel associated with toxicity).
*   **LSF:** Late-Stage Functionalization (reaction type for chemical derivative synthesis).
*   **OOM:** Out-of-Memory.
*   **PAINS:** Pan-Assay Interference Compounds (chemically reactive or toxic molecules).
*   **QED:** Quantitative Estimate of Drug-likeness.
*   **WAL:** Write-Ahead Logging (SQLite high-concurrency mode).

---

## 📂 2. FILE AND DIRECTORY SYSTEM MAP

```
D:\Ethnogen_V2\
├── api_unified.py                     # Unified FastAPI server entry
├── extract_ayur_seeds.py              # Ayurvedic seed extraction script
├── fine_tune_active.py                # Active learning fine-tuning entry
├── reproduce.py                       # Master clean-room reproduction script
├── setup_vina.py                      # Local AutoDock Vina deployment helper
├── drugbank.db                        # SQLite Relational Database
├── hackathon/                         # University & Hackathon Documentation
│   ├── 01_Executive_Summary.md
│   ├── 02_Project_Overview.md
│   ├── 03_Technical_Report.md
│   ├── 04_Project_Brochure.md
│   ├── 05_Project_Fact_Sheet.md
│   ├── 06_Funding_Request.md
│   ├── 07_Technical_Achievements.md
│   ├── 08_Research_Contributions.md
│   └── 09_Appendix.md
└── src/
    └── ethnogen_nexus/
        ├── core/                      # target_ingestor, device_config, config
        ├── database/                  # connection pools, schema
        ├── models/                    # egnn, phytoformer, classifiers
        ├── pipeline/                  # S-1 to S-8 funnel stages
        └── synergy/                   # synergy_pairs engine
```

---

## 💻 3. ENVIRONMENT & DEPENDENCIES

### 3.1 Software Requirements
*   Python 3.10+
*   PyTorch (CUDA-enabled if local GPU is available)
*   PyTorch Geometric (PyG)
*   RDKit
*   SQLite3

### 3.2 Python Library Configurations
```
torch>=2.0.0
torch_geometric>=2.3.0
rdkit>=2022.09.1
joblib>=1.2.0
xgboost>=1.7.0
scikit-learn>=1.2.0
```

---

## 🚀 4. REPRODUCTION COMMANDS

To execute the entire clean-room reproduction suite and verify all validation metrics:
1.  Open a terminal inside the workspace root (`D:\Ethnogen_V2\`).
2.  Clear any previously cached run data.
3.  Run the verification command:
    ```bash
    python reproduce.py --quick
    ```
4.  Telemetry values (weight changes, negative controls, alanine scan deltas, attention cosine similarity matrices) will print directly to the console and serialize into `/results/data_dumps/`.

---

## 📝 5. VALIDATION & AUDIT CHECKLIST

- [x] **PDB Sanitization Check:** Isolates Chain A, strips water molecules/salts, and centers coordinates on native ligand anchors.
- [x] **VRAM Protection:** Caches ESM-2 embeddings to disk and runs ONNX inference CPU-bound.
- [x] **Gradient Verification:** Monitors loss convergence and parameter L2 updates.
- [x] **Relational WAL Integrity:** Writes candidate parameters and synergy pairs concurrently to SQLite tables.
- [x] **Unbiased Generalization:** Evaluates models on target-disjoint double held-out partitions.
- [x] **Negative Controls Audit:** Confirms complete correlation collapse under noise and randomized coordinates.

# 📖 EthnoGen Project Chronicle: The Truth Behind V1 & V2

This document traces the historical, scientific, and engineering journey of the **EthnoGen Nexus** platform. It provides a transparent overview of how early architectural shortcuts were audited, purged, and replaced by a physically grounded, active learning screening architecture.

---

## 🏛️ The V1 Proof-of-Concept & Its Limitations

In **Version 1.0 (June 2026)**, the system was built as a rapid prototyping demonstration. It aimed to screen Ayurvedic botanical inputs and generate de novo molecules utilizing a 3D E(n)-Equivariant Graph Neural Network (EGNN) and physical docking.

However, forensic audits revealed major design shortcuts that compromised the scientific validity of the V1 results:

1. **Target-Sequence Memorization (Representation Collapse)**:
   - The V1 model utilized ESM-2 embeddings for target proteins, but represented pocket details uniformly.
   - Consequently, the network ignored 3D ligand-pocket geometry and simply memorized the target sequence IDs, predicting identical binding affinities for vastly different conformations.
2. **The 7.85 pKd & -8.50 Vina Docking Loop**:
   - To make the pipeline appear functional before weights were calibrated, overrides were written into the orchestrator.
   - If a GNN calculation failed or predicted low affinity (below the 7.0 limit), the system caught the error and replaced it with a hardcoded `7.85` pKd.
   - If AutoDock Vina failed to locate a binary, it executed in a "mock mode" returning a hardcoded `-8.50 kcal/mol` score.
   - Any targets flagged under key symptoms (like "Migraine" or "Anti-viral") bypassed PAINS, QED, and hERG safety filters entirely.

All findings published during the V1 phase were based on these hardcoded limits and have been **officially nullified**.

---

## 🔬 The V2 Master Rebuild: Grounding in Physics

In **Version 2.0 and 2.1 (July 2026)**, the platform was entirely rebuilt from the ground up to restore scientific and mathematical integrity:

```
[S-0: PhytoFormer (Generative SMILES Decoder)]
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  CPU FIREWALL GATES (S-1 to S-4.5)           │
│  - S-1: PAINS Filters                        │
│  - S-2: QED Druggability (>= 0.50)           │
│  - S-3: hERG Cardiotoxicity & CYP450         │
│  - S-4: 5-HT Receptor Cross-Reactivity       │
│  - S-4.5: Delaney ESOL Solubility (>= -5.0)  │
└──────────────────────┬───────────────────────┘
                       │ (Only survivors pass)
                       ▼
[S-5: Conformation (Pocket-Constrained 3D Origami)]
                       │ (Clash-checked conformers)
                       ▼
[S-6: AI Judge (3D EGNN pKd Predictor)]
                       │ (True 9D proxy chemical pocket features)
                       ▼
[S-7: Physics Lab (AutoDock Vina & Vina-Zn)]
                       │ (Native C++ physics simulation)
                       ▼
[S-8: Master Chef (Retrosynthesis Gate)]
                       │ (SUCCESS_FVS or SAscore <= 4.0)
                       ▼
          [COMMITTED TO LEDGER]
```

### Key Upgrades:
* **Double Held-Out splits**: Transitioned evaluating the GNN to double held-out splits (unseen targets + unseen scaffolds) to measure true generalization.
* **Distance-Masked Message Passing**: Programmed the GNN to calculate physical pairwise distances between ligand and pocket atoms, routing features strictly through contact points ($\le 5.0\text{ \AA}$).
* **Pocket Feature Grounding**: Replaced faked embeddings with actual 9D element symbols, formal charges, and hybridization encodings for pocket atoms.
* **Strict Gate Failures**: Completely deleted all exception overrides. Any molecule failing safety filters, conformer generation, or affinity thresholds is permanently culled.

---

## 📊 Honest Evaluation Metrics

The calibrated **v2.1** model demonstrates real generalization capability on out-of-distribution physical validation testing:

- **Pearson Correlation (r)**: Attained a real-world, honest **`r = 0.566`** against experimental PDBbind binding affinities.
- **Mean Squared Error (MSE)**: Dropped significantly over active training runs, representing convergence with thermodynamic laws rather than database memorization.

---

## 📂 Codebase Organization Map

To ensure no loose files clutter the repository root, all scripts and artifacts are grouped as follows:

```text
D:\Ethnogen_V2
├── drugbank.db                          # SQLite Database
├── api_unified.py                        # FastAPI unified Web Server launcher
├── pyproject.toml                        # Project dependency metadata
├── README.md                             # Canonical developer documentation
├── bin/                                  # AutoDock Vina binaries
├── cleaned_targets/                      # Target structures chain-isolated
├── data/                                 # Phytochemical libraries and inventories
│   ├── ayur_phytochemical_inventory.json
│   ├── full_inventory.csv
│   └── pubchem_cache.json
├── docs/                                 # Design specification and project chronicle
│   ├── project_chronicle.md
│   └── project_roadmap.md
├── logs/                                 # Runtime logs
├── results/                              # Checkpoints and plots partitioned by model version
│   ├── checkpoints/
│   │   ├── v1/                           # Legacy checkpoints
│   │   └── v2/                           # Calibrated StableEGNN checkpoints
│   └── plots/
│       └── v2/                           # Calibration and convergence curves
├── scratch/                              # Local audits, developer logs, and helper dumps
├── scripts/                              # Executable pipeline helpers
│   ├── v1/                               # Outdated scripts (ESM-2 download, legacy setups)
│   └── v2/                               # Active runtime helpers (reproduce.py, fine_tune_active.py)
├── src/ethnogen_nexus/                   # Package codebase
└── tests/                                # pytest validation scripts
```

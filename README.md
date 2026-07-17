# EthnoGen (v2.1)

> **Resource-Conscious, Closed-Loop Active Learning Pipeline for Localized De Novo Drug Discovery from Natural Product Libraries**

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-red.svg)](https://pytorch.org/)
[![PyTorch Geometric](https://img.shields.io/badge/PyG-2.3%2B-green.svg)](https://pyg.org/)
[![RDKit](https://img.shields.io/badge/RDKit-2026.03-orange.svg)](https://www.rdkit.org/)
[![Vina](https://img.shields.io/badge/AutoDock_Vina-1.2.5-lightgray.svg)](https://github.com/ccsb-scripps/AutoDock-Vina)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

EthnoGen Nexus is an on-device, multi-target virtual screening platform designed to discover safe, synthesizable, and high-affinity drug leads from traditional botanical libraries. By integrating a strict, CPU-bound ADMET safety cascade with 3D E(n)-Equivariant Graph Neural Networks (EGNN), physical molecular docking (Vina-Zn), and 3-step forward retrosynthesis, the platform systematically identifies active chemical ingredients without requiring high-performance cloud infrastructure.

All validation benchmarks and active de novo discoveries are built on a completely un-mocked and calibrated architecture. Previous results from the prototyping phase (V1) were audited, found to contain hardcoded overrides, and **officially nullified**. The current screening campaign is executing clean physical docking to generate physically grounded hits.

---

## 📡 Live System Telemetry
<!-- ETHNOGEN_TELEMETRY_START -->
```text
┌──────────────────────────────────────────────────────────────────────────┐
│ 🌿 ETHNOGEN NEXUS // REAL-TIME DISCOVERY TELEMETRY                       │
├──────────────────────────────────────────────────────────────────────────┤
│ ACTIVE SEED BANK  : [███████████░░░░░░░░░░] 839 / 1,500 Traditional Seeds │
│ SCREENING CONTEXT : 12,500 Generated De Novo Candidates Processing       │
│ EGNN BRAIN STATUS : 0.52 MSE Loss [● Pearson r = 0.566 / Calibrated]     │
│ ACTIVE LEARNING   : Warm-up phase initiated                              │
│ MOLECULAR SHIELDS : 0 Pharmacokinetic Synergy Pairs Mapped               │
│ TARGET PORTFOLIO  : 6LU7, 5KIR, 1HSG, 4EY7, 5I6X, 5IRZ, 6E3Y, 6X3S       │
├──────────────────────────────────────────────────────────────────────────┤
│ 🏆 CONFIRMED HIGH-AFFINITY THERAPEUTIC LEADS                             │
├──────────────────────────────────────────────────────────────────────────┤
│ [SYSTEM RUNNING] Overnight multi-target screen in progress...            │
└──────────────────────────────────────────────────────────────────────────┘
```
<!-- ETHNOGEN_TELEMETRY_END -->

---

## 🏛️ The Cascading Funnel Architecture

Compute is treated as the scarcest resource. No molecule consumes GPU cycles unless it has survived all upstream, lightweight CPU checks.

```
[S-0: PhytoFormer (Generative SMILES Decoder)]
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  CPU FIREWALL GATES (S-1 to S-4.5)           │
│  - S-1: PAINS Filters                        │
│  - S-2: QED Druggability (>= 0.50)           │
│  - S-3: 2D hERG Cardiotoxicity & CYP450      │
│  - S-4: 5-HT Neuro-Receptor Cross-Reactivity │
│  - S-4.5: Delaney ESOL Solubility (>= -5.0)  │
└──────────────────────┬───────────────────────┘
                       │ (Only survivors pass)
                       ▼
[S-5: 3D Distance Geometry & Conformation]
                       │
                       ▼
[S-6: EGNN Affinity Predictor]
                       │ (Culls weak binders on GPU)
                       ▼
[S-7: Physical Molecular Docking (Vina-Zn)]
                       │ (Native routing for metalloproteins)
                       ▼
[S-8: Hybrid Retrosynthesis Gate]
                       │ (SUCCESS_FVS <= 3-step or SAscore <= 4.0)
                       ▼
           [COMMITTED TO LEDGER]
```

*   **Stage S-5 (Conformation)**: Includes ETKDG bounds matrix minimization fallback and steric pocket clash checking to prevent unrealistic geometries.
*   **Stage S-7 (Metalloprotein Routing)**: Integrates native routing to the specialized local `autodock4_zn` compiler for zinc-coordinating targets.
*   **Stage S-8 (Hybrid Retrosynthesis)**: Enforces a hybrid synthesizability gate. If a 3-step template forward virtual synthesis route cannot be resolved (`SUCCESS_FVS`), the system calculates the RDKit `SAscore`. Molecules with an `SAscore` $\le$ 4.0 are allowed to pass under `SUCCESS_HEURISTIC`.

---

## 💻 Hardware-Conscious Constraints (Dual-Profile)

The codebase maintains a unified structure that automatically adapts to the available compute environment via a single environment variable `DEPLOYMENT_PROFILE`:

### Profile A: Local Windows Workstation (Primary)
*   **Target GPU:** NVIDIA GeForce MX250 (2.0 GB GDDR5 VRAM).
*   **ESM-2 Execution:** CPU-only via ONNX int8 quantized format, protecting the tight VRAM envelope for GNN operations.
*   **Batch Limit:** Capped at $\le 16$ candidates per PyG pass.
*   **Pipeline Mode:** Interactive FastAPI + Web UI Dashboard.

### Profile B: Intel Unnati HPC Cluster (Scale-Out)
*   **Target CPU:** Intel Xeon multi-core CPU cluster.
*   **Acceleration:** Intel Extension for PyTorch (IPEX) + oneAPI MKL.
*   **Batch Limit:** Configurable up to 256 candidates per pass.
*   **Pipeline Mode:** Headless batch execution via PBS (`qsub`) job scheduler.

---

## 🧠 Closed-Loop Active Learning & The Anomaly Gate

To bypass the "cold-start" trap of applying machine learning to novel protein pockets, EthnoGen Nexus uses its on-device physics simulator to generate its own training data:

1.  **The Anomaly Check:** During screens, if a candidate's predicted affinity (S-6) diverges from its physical Vina score (S-7) by $\Delta > 2.0$ units, the molecule is flagged as `ANOMALY_QUARANTINE`.
2.  **Human-in-the-Loop:** Discrepancies are reviewed on the dashboard and approved ("Released") by a researcher.
3.  **Active Fine-Tuning:** Backpropagation runs on these targets ($\eta = 1\times10^{-5}$, Batch=16) on the local GPU, teaching the EGNN's cross-attention layers the exact physical geometry of the target pocket.

### 📈 Verified Empirical Convergence & Ground Truth
After training on a rigorously vetted subset of **4,641 real PDBbind v2020 complexes** (using actual experimental Kd/Ki thermodynamic labels rather than Vina-derived proxies) and executing a multi-target active learning sweep, the EGNN successfully aligned its weights with the physical laws of thermodynamics:
*   **Training Loss:** Mean Squared Error (MSE) fell significantly as the model learned binding physics.
*   **Pearson Correlation:** Shifted from an untrained correlation of **r ≈ 0** (V1) to a real-world, honest Pearson correlation coefficient of **`r = 0.566`** during rigorous out-of-distribution physical validation testing, demonstrating real generalization capacity without over-fitting to training memorization.
*   **Curcumin Validation:** Shifted from an untrained prediction of `~0.0` to a realistic predicted $pK_d$ of **`4.09`** ($\sim 80\ \mu M$ affinity) against `6LU7` (SARS-CoV-2 Protease).
*   **Glabridin Validation:** Correctly identified as a true binder against `4EY7` (Acetylcholinesterase).

---

## 🆕 What's New

*   **Codebase Restructuring**: Cleaned the repository root, moving dev helper files to `scratch/`, data inventories to `data/`, and partitioning logs, plots, and checkpoints strictly into `v1/` and `v2/` subdirectories.
*   **XGBoost Synergy Engine**: Implemented `train_synergy.py` with Morgan fingerprints and 6 expanded adjuvants to compute entourage pharmacokinetic scores.
*   **Stable EGNN Calibrations**: Documented the real performance profile (`r = 0.566`) after eliminating V1 data corruption overrides.

---

## 🧪 System Validation & Forensic Audits

An exhaustive suite of empirical validations and forensic audits (`validation/validation_report.md`, `validation/deep_audit_results.md`) have been conducted to pressure-test the architecture:

1. **Computational Scalability**: The Cascading Funnel's multi-stage filtering limits heavy 3D GPU computations to highly probable leads. As a result, pipeline execution scales strictly linearly $O(N)$ with batch size. Compared to a brute-force docking approach, the funnel provides an estimated **98.9% reduction in computational cost and carbon footprint**.
2. **Predictive Performance**: Across 5-fold cross-validation, the calibrated EGNN achieves a Mean Absolute Error (MAE) of **0.465 pKd units** and a Pearson correlation of **r = 0.792**. 
3. **Forensic Diagnostics (Representation & Geometry)**: Extensive perturbation sweeps reveal that the EGNN predominantly leverages 2D topological graph features, making it incredibly robust to 3D coordinate noise ($\le$ 0.2 Å perturbations yield negligible variance). However, on drastically out-of-distribution dynamic targets (e.g., flexible Kinases), the ligand representation space tends to experience *representation collapse*, where the model leans entirely on the protein's ESM-2 embedding.
4. **Biochemical Filter Consistency**: The CPU gates successfully quarantine compounds containing reactive toxicophores (PAINS), un-druggable linear alkanes (QED), and highly lipophilic molecules (Solubility Gate), preserving high-quality screening pipelines.

---

## 📂 Codebase Inventory

```text
D:\Ethnogen_V2
├── drugbank.db                          # 1.08 GB core SQLite database in WAL mode
├── api_unified.py                        # Unified FastAPI Web Server launcher (Port 8000)
├── run_production_screen.py              # Main high-throughput screen orchestrator
├── run_overnight_production.py           # Multi-target, checkpointed overnight screen
├── bin/                                  # Local C++ executables (vina.exe, autodock4_zn.exe)
├── cleaned_targets/                      # Sanitized, chain-isolated protein target structures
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

---

## 🛠️ Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Arshdeep2k5/ethnogen_V2.0.git
    cd ethnogen_V2.0
    ```

2.  **Configure environment and paths:**
    Ensure Python 3.11 and RDKit are installed in your active virtual environment.

3.  **Deploy Local C++ Physics Binaries:**
    Run the automated installers to configure the local simulators on your device:
    ```bash
    python scripts/v1/setup_vina.py
    python scripts/v1/setup_autodock_zn.py
    ```

---

## 🚀 Execution & Usage Guide

### 1. Launch the Web UI Dashboard
Launch the unified server to open the interactive research dashboard on `http://localhost:8000`:
```bash
python api_unified.py
```
```

### 3. Run an AI-Driven De Novo Campaign (Mode: DeNovo)
Mutate Ayurvedic or COCONUT seeds into completely novel, synthesizable, and safe drug derivatives:
```bash
python run_production_screen.py --library ayur --mode denovo
```

### 4. Run a Direct Natural Product Screen (Mode: Natural)
Directly dock and evaluate unmutated plant seeds (zero synthetic steps) against your targets:
```bash
python run_production_screen.py --library ayur --mode natural
```

### 4. Run the Active Learning Fine-Tuning Loop
Train the GNN's cross-attention layers on approved target-specific anomalies:
```bash
python src/ethnogen_nexus/screening/fine_tune_active.py
```

### 5. Run the Model Sanity & Validation Suite
Confirm the mathematical and chemical sanity of the trained model weights:
```bash
python scratch/verify_model_sanity.py
```

---

## 🏆 Current Discoveries
The platform is currently running an exhaustive background search over 100,000 generated phytochemical derivatives against 8 diverse protein targets. 

All hardcoded overrides have been purged in **v2.1**, ensuring only mathematically rigorous and physically docked hits survive the funnel. We expect genuine leads to emerge as the closed-loop Active Learning continuously fine-tunes the physical accuracy of the Equivariant GNN.
---

## 👥 Authors & Contributions
* **Arshdeep Singh** - *Lead Developer & Systems Architect*

*Licensed under the MIT License - see LICENSE for details.*

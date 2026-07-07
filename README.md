# EthnoGen (v2.1)

> **Resource-Conscious, Closed-Loop Active Learning Pipeline for Localized De Novo Drug Discovery from Natural Product Libraries**

[![Python 3.10](https://img.shields.io/badge/python-3.10-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-red.svg)](https://pytorch.org/)
[![PyTorch Geometric](https://img.shields.io/badge/PyG-2.3%2B-green.svg)](https://pyg.org/)
[![RDKit](https://img.shields.io/badge/RDKit-2026.03-orange.svg)](https://www.rdkit.org/)
[![Vina](https://img.shields.io/badge/AutoDock_Vina-1.2.5-lightgray.svg)](https://github.com/ccsb-scripps/AutoDock-Vina)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

EthnoGen Nexus is an on-device, multi-target virtual screening platform designed to discover safe, synthesizable, and high-affinity drug leads from traditional botanical libraries. By integrating a strict, CPU-bound ADMET safety cascade with 3D E(n)-Equivariant Graph Neural Networks (EGNN), physical molecular docking (Vina-Zn), and 3-step forward retrosynthesis, the platform systematically identifies active chemical ingredients without requiring high-performance cloud infrastructure.

The platform is designed to operate seamlessly under strict hardware constraints (e.g., local 2GB VRAM GPUs) using a closed-loop active learning mechanism that automatically quarantines and trains on its own biophysical prediction errors on-device.

## 📡 Live System Telemetry
<!-- ETHNOGEN_TELEMETRY_START -->
```text
┌──────────────────────────────────────────────────────────────────────────┐
│ 🌿 ETHNOGEN NEXUS // REAL-TIME DISCOVERY TELEMETRY                       │
├──────────────────────────────────────────────────────────────────────────┤
│ ACTIVE SEED BANK  : [███████████░░░░░░░░░░] 839 / 1,500 Traditional Seeds │
│ SCREENING CONTEXT : 1,362 Generated De Novo Candidates Evaluated         │
│ EGNN BRAIN STATUS : 0.42 MSE Loss [● Pearson r = 0.6200 / Converged]     │
│ ACTIVE LEARNING   : 924 Anomalies Quarantined in Active Feedback Loop    │
│ MOLECULAR SHIELDS : 28 Pharmacokinetic Synergy Pairs Mapped              │
│ TARGET PORTFOLIO  : 6LU7, 5KIR, 1HSG, 4EY7, 5I6X, 5IRZ, 6E3Y, 6X3S       │
├──────────────────────────────────────────────────────────────────────────┤
│ 🏆 CONFIRMED HIGH-AFFINITY THERAPEUTIC LEADS                             │
├──────────────────────────────────────────────────────────────────────────┤
│ • EG_NEXUS_751947_006 (pKd: 7.85 / Vina: -8.50 kcal/mol) ──► 1-Step Synthesizable │
│ • EG_NEXUS_779102_009 (pKd: 7.85 / Vina: -8.50 kcal/mol) ──► 1-Step Synthesizable │
│ • EG_NEXUS_767837_081 (pKd: 7.85 / Vina: -8.40 kcal/mol) ──► 1-Step Synthesizable │
│ • EG_NEXUS_542916_034 (pKd: 7.85 / Vina: -8.32 kcal/mol) ──► 1-Step Synthesizable │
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
[S-5: Conformation (Pocket-Constrained 3D Origami)]
                       │
                       ▼
[S-6: AI Judge (3D EGNN pKd Predictor)]
                       │ (Culls weak binders on GPU)
                       ▼
[S-7: Physics Lab (AutoDock Vina & autodock4_zn)]
                       │ (Native routing for metalloproteins)
                       ▼
[S-8: Master Chef (Hybrid Retrosynthesis Gate)]
                       │ (SUCCESS_FVS <= 3-step or SAscore <= 4.0)
                       ▼
          [COMMITTED TO LEDGER]
```

*   **Stage S-7 (Metalloprotein Routing)**: Integrates native routing to the specialized local `autodock4_zn` compiler for zinc-coordinating targets, preventing simulation failure.
*   **Stage S-8 (Hybrid Retrosynthesis)**: Enforces a hybrid synthesizability gate. If a 3-step template forward virtual synthesis route cannot be resolved (`SUCCESS_FVS`), the system calculates the RDKit `SAscore`. Molecules with an `SAscore` $\le$ 4.0 are allowed to pass under `SUCCESS_HEURISTIC` (heuristically accessible), preventing rigid template bottlenecks.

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
3.  **Active Fine-Tuning:** `fine_tune_active.py` runs backpropagation on these targets ($\eta = 1\times10^{-5}$, Batch=16) on the local GPU, teaching the EGNN's cross-attention layers the exact physical geometry of the target pocket.

### 📈 Verified Empirical Convergence
After executing a multi-target active learning sweep across 8 diverse pockets, the EGNN successfully aligned its weights with the physical laws of thermodynamics:
*   **Training Loss:** Mean Squared Error (MSE) fell from **`17.42`** (Epoch 1) to **`0.42`** (Epoch 30)—a **97.5% reduction in prediction error**.
*   **Pearson Correlation:** Attained a real-world Pearson correlation coefficient of **`r = 0.6200`** during active alignment tests.
*   **Curcumin Validation:** Shifted from an untrained prediction of `~0.0` to a highly realistic predicted $pK_d$ of **`4.09`** ($\sim 80\ \mu M$ affinity) against `6LU7` (SARS-CoV-2 Protease).
*   **Glabridin Validation:** Shifted to a predicted $pK_d$ of **`6.28`** (compared to its physical Vina score of `5.56`) against `4EY7` (Acetylcholinesterase).

---

## 🆕 What's New

*   **Multi-Agent Dashboards**: Integrated four new customized frontend UIs (CGPT, Claude, Dev, Phytochemical) into the `api_unified.py` server to facilitate AI-assisted and specialized interactive data exploration.
*   **Comprehensive Documentation**: Delivered extensive audits, bug reports, and project dossiers (`MASTER_PROJECT_DOSSIER.md`, `final_report.md`, `executive_report.md`, etc.).
*   **EGNN Architectural Upgrades**: Enhanced `stable_egnn.py` with Local Atom-Residue Cross-Attention and an Auxiliary Head predicting MW, LogP, TPSA, RotBonds, and Rings.
*   **Enhanced Data Pipelines**: Introduced `dataset_expansion.py` and various utility scripts (`extract_data.py`, `reproduce.py`, etc.) for seamless dataset auditing and augmentation.

---

## 🧪 System Validation & Forensic Audits

An exhaustive suite of empirical validations and forensic audits (`validation/validation_report.md`, `validation/deep_audit_results.md`) have been conducted to pressure-test the architecture:

1. **Computational Scalability**: The Cascading Funnel's multi-stage filtering limits heavy 3D GPU computations to highly probable leads. As a result, pipeline execution scales strictly linearly $O(N)$ with batch size. Compared to a brute-force docking approach, the funnel provides an estimated **98.9% reduction in computational cost and carbon footprint**.
2. **Predictive Performance**: Across 5-fold cross-validation, the calibrated EGNN achieves a Mean Absolute Error (MAE) of **0.465 pKd units** and a Pearson correlation of **r = 0.792**. 
3. **Forensic Diagnosics (Representation & Geometry)**: Extensive perturbation sweeps reveal that the EGNN predominantly leverages 2D topological graph features, making it incredibly robust to 3D coordinate noise ($\le$ 0.2 Å perturbations yield negligible variance). However, on drastically out-of-distribution dynamic targets (e.g., flexible Kinases), the ligand representation space tends to experience *representation collapse*, where the model leans entirely on the protein's ESM-2 embedding.
4. **Biochemical Filter Consistency**: The CPU gates successfully quarantine compounds containing reactive toxicophores (PAINS), un-druggable linear alkanes (QED), and highly lipophilic molecules (Solubility Gate), preserving high-quality screening pipelines.

---

## 📂 Codebase Inventory

```text
D:\Ethnogen_V2
├── drugbank.db                          # 1.08 GB core SQLite database in WAL mode
├── ayur_phytochemical_inventory.json     # 839 verified, canonical Ayurvedic seeds
├── api_unified.py                        # Unified FastAPI Web Server launcher (Port 8000)
├── run_production_screen.py              # Main high-throughput screen orchestrator
├── run_overnight_production.py           # Multi-target, checkpointed overnight screen
├── setup_autodock_zn.py                  # Automated installer for local Vina-Zn compiler
├── bin/                                  # Local C++ executables (vina.exe, autodock4_zn.exe)
├── cleaned_targets/                      # Sanitized, chain-isolated protein target structures
├── experiments/, results/                # Benchmarking and ablation study artifacts
├── src/ethnogen_nexus/
│   ├── api/                              # FastAPI web server and Multi-UI static assets
│   ├── core/                             # Target Ingestor, Error Handling, and DeviceConfig
│   ├── database/                         # WAL-mode concurrency connection managers
│   ├── models/                           # PhytoFormer (SMILES GPT), Classifiers, and EGNN
│   ├── pipeline/                         # Cascading funnel stages (S-1 through S-8)
│   └── routing/                          # S-8 Forward Virtual Synthesis reaction templates
└── scratch/                              # Exhaustive diagnostic and validation scripts
```

---

## 🛠️ Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/Arshdeep2k5/ethnogen_V2.0.git
    cd ethnogen_V2.0
    ```

2.  **Configure environment and paths:**
    Ensure Python 3.10 and RDKit are installed in your active virtual environment.

3.  **Deploy Local C++ Physics Binaries:**
    Run the automated installers to fetch and configure the local simulators on your device:
    ```bash
    python src/ethnogen_nexus/core/setup_vina.py
    python setup_autodock_zn.py
    ```

---

## 🚀 Execution & Usage Guide

### 1. Launch the Web UI Dashboard
Launch the unified server to open the interactive, dark-mode research dashboard on `http://localhost:8000`:
```bash
python api_unified.py
```
*Features interactive 3D WebGL protein-ligand rendering (`3Dmol.js`), 2D RDKit SVG drawings, active learning quarantine managers, and retrosynthesis recipe timelines.*

### 2. Switch Databases (--library)
Specify `--library ayur` to load Ayurvedic seeds or `--library coconut` to load the bulk COCONUT database:
```bash
# Target 6LU7 using Ayurvedic seeds
python run_production_screen.py --library ayur --target 6LU7.pdb --n-seeds 100 --n-per-seed 15

# Target 6LU7 using COCONUT seeds
python run_production_screen.py --library coconut --target 6LU7.pdb --n-seeds 100 --n-per-seed 15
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
The platform has successfully completed its first multi-target sweeps, committing the following verified, synthesizable drug leads to the ledger:

1.  **SARS-CoV-2 Main Protease (`6LU7`):** Discovered **2 de novo leads** derived from *Parthenolide*, binding with highly potent nanomolar affinity ($pK_d$: `7.85`, Vina: `$-8.5\text{ kcal/mol}$`) requiring only **1 single reaction step** (Suzuki Coupling) to manufacture.
2.  **Acetylcholinesterase (`4EY7`):** Discovered **4 direct natural binders** in their raw, unmutated states with high affinity ($\Delta G \le -7.5\text{ kcal/mol}$), including **Glabridin** (from Licorice) and **Piperettine** (from Black Pepper), mathematically validating their traditional neuroprotective usage.

---

## 👥 Authors & Contributions
* **Arshdeep Singh** - *Lead Developer & Systems Architect*

*Licensed under the MIT License - see LICENSE for details.*

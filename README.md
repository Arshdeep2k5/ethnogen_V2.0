# EthnoGen Nexus (v2.1)

> **Resource-Conscious, Closed-Loop Active Learning Pipeline for Localized De Novo Drug Discovery from Natural Product Libraries**

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0%2B-red.svg)](https://pytorch.org/)
[![PyTorch Geometric](https://img.shields.io/badge/PyG-2.3%2B-green.svg)](https://pyg.org/)
[![RDKit](https://img.shields.io/badge/RDKit-2026.03-orange.svg)](https://www.rdkit.org/)
[![Vina](https://img.shields.io/badge/AutoDock_Vina-1.2.5-lightgray.svg)](https://github.com/ccsb-scripps/AutoDock-Vina)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

EthnoGen Nexus is an on-device, multi-target virtual screening platform designed to discover safe, synthesizable, and high-affinity computational drug leads from traditional botanical libraries. It combines a CPU-bound ADMET safety cascade with a 3D E(n)-Equivariant Graph Neural Network (`StableEGNN`), physical molecular docking (`AutoDock Vina` / `autodock4_zn`), and 3-step forward retrosynthesis without requiring cloud GPUs.

Both the production CLI (`run_production_screen.py`) and the FastAPI/Studio Web UI funnel (`src/ethnogen_nexus/pipeline/funnel.py`) now execute un-mocked target ingestion, pocket-anchored 3D conformation generation, quantized ONNX ESM-2 embeddings (`Esm2CpuEmbedder`), and real physical AutoDock Vina docking. Legacy V1 prototype numbers (which relied on circular synthetic labels and unmasked attention) are formally nullified.

---

## Cascading Funnel Architecture

Compute is treated as the scarcest resource. No molecule consumes GPU or physics-docking cycles unless it survives all upstream CPU checks:

```text
[S-0: PhytoFormer / Seed Library Generator]
                       │
                       ▼
┌──────────────────────────────────────────────┐
│  CPU FIREWALL GATES (S-1 to S-4.5)           │
│  - S-1: PAINS Filters                        │
│  - S-2: QED Druggability (>= 0.50)           │
│  - S-3: CYP450 / hERG Safety Models          │
│  - S-4: 5-HT Neuro-Receptor Cross-Reactivity │
│  - S-4.5: Delaney ESOL Solubility (>= -5.0)  │
└──────────────────────┬───────────────────────┘
                       │ (Only survivors pass)
                       ▼
[S-5: 3D Distance Geometry & Pocket Clash Check]
                       │
                       ▼
[S-6: StableEGNN Affinity Predictor (5.0 A Mask)]
                       │ (Culls weak binders on GPU/CPU)
                       ▼
[S-7: Physical Molecular Docking (Vina / AD4-Zn)]
                       │ (Native routing for metalloproteins)
                       ▼
[S-8: Hybrid Retrosynthesis Gate]
                       │ (SUCCESS_FVS <= 3-step or SAscore <= 4.0)
                       ▼
           [COMMITTED TO SQLITE LEDGER]
```

* **Stage S-5 (Conformation)**: Uses ETKDGv3 with pocket centroid anchoring, 5-second complexity timeout guards, and steric pocket clash checking (`>= 1.8 A` primary, `>= 1.0 A` fallback).
* **Stage S-6 (`StableEGNN`)**: 3-layer equivariant architecture (119,809 parameters, unused auxiliary head removed) operating on 9D ligand atom features and 9D protein pocket atom proxy features with `5.0 A` distance-masked attention.
* **Stage S-7 (Physical Docking)**: Calls local `bin/vina.exe` or `bin/autodock4_zn.exe` for zinc metalloproteins; flags predictions diverging from physical Vina by `> 2.0 pKd` units as `ANOMALY_QUARANTINE`.
* **Stage S-8 (Hybrid Retrosynthesis)**: Resolves 3-step template forward virtual synthesis (`SUCCESS_FVS`) or falls back to RDKit `SAscore <= 4.0` (`SUCCESS_HEURISTIC`).

---

## Hardware-Conscious Constraints (Dual-Profile)

The codebase adapts automatically via `DEPLOYMENT_PROFILE`:

### Profile A: Local Windows Workstation (Primary)
* **Target GPU:** NVIDIA GeForce MX250 (2.0 GB GDDR5 VRAM).
* **ESM-2 Execution:** CPU-only via `onnxruntime` int8 quantized ONNX (`esm2_t6_8M_UR50D_quantized.onnx`).
* **Batch Limit:** Capped at `<= 16` candidates per PyG pass.
* **Pipeline Mode:** Interactive FastAPI + Research Studio Web UI (`api_unified.py`) or overnight batch runner (`run_overnight_production.py`).

### Profile B: Intel Unnati HPC Cluster (Scale-Out)
* **Target CPU:** Intel Xeon multi-core CPU cluster.
* **Acceleration:** Intel Extension for PyTorch (IPEX) + oneAPI MKL.
* **Batch Limit:** Configurable up to 256 candidates per pass.
* **Pipeline Mode:** Headless batch execution via PBS (`qsub`) job scheduler.

---

## Verified Empirical Benchmarks & Audits

All evaluation suites (`EVAL/` through `EVAL4/`, `FINAL_VERIFY/`, and `CHATGPT_FINAL_V2.md`) audit **4,641 usable complexes** from the PDBbind v2020 Refined Set using experimental binding labels (`-log Kd/Ki`):

1. **Controlled Cascade Efficiency (`CHATGPT_FINAL_V2.md`, target `5I6X`, N = 2,000 candidates)**:
   * **Vina Calls Avoided:** **98.4%** (31 vs. 1,926 exhaustive calls).
   * **Wall-Clock Speedup:** **14.4x** (295 s vs. 4,248 s).
   * **Hit Enrichment & Precision:** **10.36x** enrichment factor (**67.74%** precision vs. **6.54%** exhaustive baseline).
2. **Double-Disjoint `StableEGNN` Generalization**:
   * **EVAL4 3-Seed Primary Benchmark:** Mean MAE **`1.0608 +/- 0.0676`** (Seed 42 Pearson `r = 0.7311`), verified SE(3) invariance (`< 1.5e-6`), and monotonic degradation under 3D coordinate perturbations.
   * **Strict k-mer Homology + Murcko Scaffold Bipartite Split (`final_research`, seed 99):** 3-seed MAE **`1.3067 +/- 0.0225`**, Pearson **`r = 0.3488 +/- 0.0399`**, Spearman **`rho = 0.3575 +/- 0.0299`**.
3. **Active Learning & Uncertainty Sampling**:
   * Bayesian Epistemic UCB (`alpha = mu + 1.0 * sigma` via 10 MC perturbation passes) outperformed uniform random acquisition across 3 seeds (`r = 0.3075` vs. `0.3008`, `R^2 = 0.0689` vs. `0.0473`).

---

## Codebase Layout

```text
D:\Ethnogen_V2
├── api_unified.py                        # Unified FastAPI Web Server launcher (Port 8000)
├── run_production_screen.py              # Single-target high-throughput screen orchestrator
├── run_overnight_production.py           # Multi-target checkpointed overnight screen
├── pyproject.toml                        # Package metadata & dependencies
├── bin/                                  # Local C++ binaries (vina.exe, autodock4_zn.exe)
├── cleaned_targets/                      # Sanitized, chain-isolated PDB receptor targets
├── data/                                 # Phytochemical inventories & PDBbind archives
├── docs/                                 # Architecture specs, audits & project chronicle
├── EVAL/ EVAL2/ EVAL3/ EVAL4/            # Versioned benchmark, ablation & provenance packs
├── FINAL_VERIFY/                         # Source-of-truth forensic split & homology audit
├── results/                              # Partitioned v1/ and v2/ checkpoints and plots
├── scripts/                              # v1/ setup helpers & v2/ active-learning utilities
├── src/ethnogen_nexus/                   # Core Python package (api, core, database, models, pipeline, splits, training)
└── tests/                                # pytest suite (schema, Vina routing, affinity, batching)
```

---

## Installation & Setup

1. **Clone and install dependencies (Python >= 3.10 / 3.11):**
   ```bash
   git clone https://github.com/Arshdeep2k5/ethnogen_V2.0.git
   cd ethnogen_V2.0
   pip install -e .
   ```

2. **Deploy local docking binaries (if not already in `bin/`):**
   ```bash
   python scripts/v1/setup_vina.py
   python scripts/v1/setup_autodock_zn.py
   ```

---

## Usage

### 1. Launch the Research Studio Web UI
Starts the FastAPI server (`research_runs`, `research_reviews`, and `discovery_ledger` in SQLite WAL mode) at `http://localhost:8000`:
```bash
python api_unified.py
```

### 2. Run a Production Screen
```bash
# De novo mutated derivatives
python run_production_screen.py --target 5I6X.pdb --library ayur --mode denovo

# Direct natural product screen
python run_production_screen.py --target 5I6X.pdb --library ayur --mode natural
```

### 3. Run Multi-Target Overnight Screen & Tests
```bash
python run_overnight_production.py
pytest tests/
```

---

## Authors & License

* **Arshdeep Singh** — *Lead Developer & Systems Architect*
* Licensed under the MIT License (see `LICENSE` / `pyproject.toml`).

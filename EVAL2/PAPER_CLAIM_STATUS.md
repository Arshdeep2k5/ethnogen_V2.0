# EVAL2 Research Paper Claim Status Classification

This document formally categorizes every technical, architectural, empirical, and discovery claim regarding EthnoGen V2 into standard scientific evidentiary tiers based on the **EVAL2 corrected evaluation framework**.

---

## 1. Classification Tiers
* **`[SUPPORTED]`**: Rigorously validated by reproducible code, verified checkpoints, and empirical evaluations on genuinely disjoint partitions.
* **`[SUPPORTED WITH CAVEAT]`**: Real and verified implementation, but subject to specific operational or scope boundaries that must be stated explicitly.
* **`[HISTORICAL ONLY]`**: Earlier empirical milestones or baseline experiments that reflect superseded versions or flawed evaluation protocols.
* **`[CONTRADICTED / UNSUPPORTED]`**: Claims refuted by codebase forensics or lacking physical database/checkpoint evidence.
* **`[DEMO-ONLY]`**: Code elements designed strictly for presentation/UI interaction, utilizing mocks or simulated responses.

---

## 2. Line-Item Claim Classifications

| # | Scientific Claim | Classification | Evidence & Evaluation Context |
|---|---|---|---|
| **1** | **StableEGNN V2 Architecture** (3 equivariant layers, GELU, Tanh coordinate gating, distance-masked cross-attention) | **`SUPPORTED`** | Implemented in `EVAL2/source_copies/stable_egnn.py`. Complete architectural integrity verified. |
| **2** | **5.0 Å Physical Distance Mask** | **`SUPPORTED`** | Implemented in `DistanceMaskedAttention`; physically routes interactions strictly through $\le 5.0$ Å contact points. |
| **3** | **Protein Sequence Disjointness** | **`SUPPORTED`** | Genuinely established in EVAL2 via primary protein sequence extraction (`protein_groups.csv`); 0 overlap across train/val/test. |
| **4** | **Murcko Scaffold Disjointness** | **`SUPPORTED`** | Genuinely established in EVAL2 via canonical SMILES strings (`scaffold_groups.csv`); 0 overlap across train/val/test. |
| **5** | **Three Truly Independent Training Runs** | **`SUPPORTED`** | EVAL2 conducts independent initialization, independent training, and distinct checkpoints for Seeds 42, 43, 44. |
| **6** | **EVAL1 "Three-Seed" Evaluation Claim** | **`HISTORICAL ONLY`** | EVAL1 evaluated a single frozen checkpoint over three splits rather than 3 independent training runs. |
| **7** | **Zero-Shot Protein & Scaffold Generalization** | **`SUPPORTED WITH CAVEAT`** | Generalizes to unseen primary protein sequences and unseen canonical Murcko scaffolds. Must not be conflated with arbitrary structural zero-shot across distinct protein superfamilies. |
| **8** | **Geometric Coordinate Dependence** | **`SUPPORTED`** | Severe performance drop upon coordinate scrambling proves active utilization of 3D geometric coordinates. |
| **9** | **E(n) Equivariance / Invariance Sanity** | **`SUPPORTED`** | Rigid rotations and translations yield numerically invariant scalar affinity predictions up to floating-point precision ($10^{-5}$). |
| **10** | **Representation Collapse in Unmasked Cross-Attention** | **`SUPPORTED`** | Unmasked cross-attention exhibits cosine similarity $> 0.9999$, corrected by 5.0 Å distance masking. |
| **11** | **2D Baseline Inferiority (MorganMLP, SimpleGNN)** | **`SUPPORTED`** | Classical 2D fingerprints fail on novel scaffolds under double held-out evaluation. |
| **12** | **Downstream Retrosynthetic Synthesizability (S-8)** | **`SUPPORTED WITH CAVEAT`** | Deterministic forward template matching with heuristic `SAscore` fallback ($\le 4.0$). Not ML retrosynthesis. |
| **13** | **Headless Production Screening (`run_production_screen.py`)** | **`SUPPORTED WITH CAVEAT`** | Native AutoDock Vina subprocesses run cleanly, but the live database contains 0 verified leads (100% in anomaly quarantine). |
| **14** | **FastAPI / Web UI Real-Time Vina Docking (`funnel.py`)** | **`DEMO-ONLY`** | **Explicitly mocked** via random normal noise in `funnel.py` line 243. Must NOT be presented as research evidence. |
| **15** | **AutoDock4-Zn Metalloprotein Routing in Web UI** | **`DEMO-ONLY`** | Mocks delta_G as `predicted_vina_equiv + 0.5` in `funnel.py` line 240. |
| **16** | **Claims of "Thousands of Confirmed High-Affinity Leads"** | **`CONTRADICTED / UNSUPPORTED`** | Contradicted by `drugbank.db`, which holds exactly 50 screened records, all in quarantine. |

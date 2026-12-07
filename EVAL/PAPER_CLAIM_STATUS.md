# Research Paper Claim Status Classification

This document formally categorizes every technical and empirical claim regarding EthnoGen V2 into standard scientific evidentiary tiers.

---

## 1. Classification Tiers
* **`[SUPPORTED]`**: Backed by reproducible code, verified checkpoint weights, and empirical test data on disk.
* **`[SUPPORTED WITH CAVEAT]`**: Real and operational, but subject to specific constraints or limitations that must be explicitly acknowledged.
* **`[HISTORICAL ONLY]`**: Real experimental findings from earlier project phases that have been superseded by subsequent architectural rebuilds.
* **`[DEMO-ONLY]`**: Implemented solely for rapid interactive presentation purposes; mocked or bypassed in UI code.
* **`[UNSUPPORTED / CONTRADICTED]`**: Inconsistent with current code or lacking physical verification artifacts; must not be claimed in the manuscript.

---

## 2. Line-Item Claim Classifications

| # | Scientific Claim | Classification | Evidence & Evaluation Context |
|---|---|---|---|
| **1** | **StableEGNN V2 Architecture** (3 equivariant layers, GELU, Tanh coordinate gating, distance-masked cross-attention) | **`SUPPORTED`** | Verified in `EVAL/source_copies/stable_egnn.py` and strict loading of `stable_egnn_v2.pt`. |
| **2** | **5.0 Å Physical Distance Mask** | **`SUPPORTED`** | Implemented in `DistanceMaskedAttention` class; strictly gates message passing to intermolecular contacts $\le 5.0$ Å. |
| **3** | **9-Dimensional Atomic Features** | **`SUPPORTED`** | Verified for both ligand atoms and protein pocket point cloud atoms. |
| **4** | **Exclusion of ESM-2 Sequence Embeddings in V2 Forward Pass** | **`SUPPORTED`** | Forward pass in `stable_egnn.py` strictly takes `(x, pos, edge_index, x_protein, pos_protein)`; 1D sequence embeddings were purged. |
| **5** | **PDBbind v2020 Experimental Dataset** | **`SUPPORTED`** | Complete Refined Set present on disk with official experimental thermodynamic labels ($- \log K_d/K_i$). |
| **6** | **4,641 Usable Co-Crystallized Complexes** | **`SUPPORTED`** | Successfully parsed and cataloged in `EVAL/dataset/pdbbind_metadata.csv` (from 5,318 raw complex folders). |
| **7** | **Double Held-Out Split Protocol** | **`SUPPORTED`** | Verified 0% target protein overlap and 0% Bemis-Murcko scaffold overlap across train, val, and test partitions. |
| **8** | **Three-Seed Generalization Performance** ($r = 0.5661 \pm 0.0262$, $\text{MAE} = 1.3031 \pm 0.0704$) | **`SUPPORTED`** | Bit-for-bit exact reproduction on test sets (Seeds 42, 43, 44) recorded in `EVAL/evaluation/final_model/`. |
| **9** | **Failure of Classical 2D Fingerprint Baseline (MorganMLP)** | **`SUPPORTED`** | Independent benchmark demonstrates collapse to $r = 0.0691$ on unseen scaffolds under double holdout. |
| **10** | **Failure of Non-Equivariant 2D Graph Networks (SimpleGNN)** | **`SUPPORTED`** | Standard GCN collapses to $r = -0.1563$ under double holdout zero-shot evaluation. |
| **11** | **Discovery of Model Representation Collapse in Unmasked Cross-Attention** | **`SUPPORTED`** | Verified cosine similarity of $0.999992 \pm 0.000003$ across diverse ligands in V1 unmasked attention. |
| **12** | **Geometric Coordinate Dependence** | **`SUPPORTED`** | Coordinate perturbation sweep proves severe performance collapse when coordinates are shuffled ($r = -0.2146$) or randomized ($r = 0.0030$). |
| **13** | **Downstream Retrosynthetic Synthesizability (S-8)** | **`SUPPORTED WITH CAVEAT`** | Real RDKit SMARTS reaction templates cover 4 major reaction types; unmapped compounds fall back to heuristic `SAscore` ($\le 4.0$). |
| **14** | **Steric Pocket Clash Filtering (S-5)** | **`SUPPORTED WITH CAVEAT`** | 100-attempt random seed sweep enforces $d \ge 1.8$ Å clearance; tight pockets fall back to best conformer $\ge 1.0$ Å. |
| **15** | **Headless Production Docking (`run_production_screen.py`)** | **`SUPPORTED WITH CAVEAT`** | Native AutoDock Vina subprocesses run cleanly, but the live database currently contains 0 verified leads (100% in anomaly quarantine). |
| **16** | **FastAPI / Web UI Real-Time Vina Docking (`funnel.py`)** | **`DEMO-ONLY`** | **Explicitly mocked** via random normal noise in `funnel.py` line 243. Must NOT be presented as research evidence. |
| **17** | **AutoDock4-Zn Metalloprotein Routing in Web UI** | **`DEMO-ONLY`** | Mocks delta_G as `predicted_vina_equiv + 0.5` in `funnel.py` line 240. |
| **18** | **Claims of $r \approx 0.792$ / $\text{MAE} \approx 0.465$ on PDBbind** | **`HISTORICAL ONLY`** | Result of V1 5-fold cross-validation on a biased 3-target subset; invalid for publication. |
| **19** | **Claims of "Thousands of Confirmed High-Affinity Leads"** | **`UNSUPPORTED`** | Contradicted by `drugbank.db`, which holds exactly 50 screened records, all in quarantine. |

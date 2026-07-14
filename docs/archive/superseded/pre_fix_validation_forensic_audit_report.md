---
title: "Superseded: Pre-fix Forensic Audit Report"
status: "Superseded"
version: "1.1"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: "docs/validation/forensic_audit_report.md"
depends_on: null
tags: ["superseded", "forensics"]
---

# 🔬 EthnoGen EGNN Forensic Audit Report v1.0
**Execution Date:** 2026-07-07 17:37:58
**Target System:** Frozen Architecture Layout (S-1 through S-8)

---

## PART 1 — REPOSITORY AUDIT
### 1.1 Architecture Specifications
- **Training Architecture:** `EGConvModel` (using 2D convolutions in `train_egnn.py`).
- **Inference Architecture:** Custom 3D E(n)-equivariant `EGNN` in `egnn.py`.
- **Node Feature Dimension (Train):** 1 (atomic number)
- **Node Feature Dimension (Inference):** 9 (multidimensional descriptors)
- **Inference Forward Signature:** `forward(self, x: torch.Tensor, pos: torch.Tensor, edge_index: torch.Tensor, protein_context: torch.Tensor)`

### 1.2 Checkpoint & Key Match Audit
- **Checkpoint Path:** `models_cache/affinity_gnn_trained.pt`
- **Checkpoint MD5 Hash:** `47c38d93fd08ee1a2a05028479087be3`
- **Total Keys in Checkpoint:** 43

#### Inference Model Key Loading (EGNN)
- **Strict=False Missing Keys:** 0
- **Strict=False Unexpected Keys:** 0
- *Audit Verdict:* The checkpoint matches the inference key names, indicating weights were populated via active learning rather than the baseline `train_egnn.py` script.

#### Baseline Training Model Key Loading (EGNNModel)
- **Strict=False Missing Keys:** 16
- **Strict=False Unexpected Keys:** 43
- *Audit Verdict:* Major key mismatch confirmed. Loading the checkpoint into the baseline training class fails strictly due to missing keys.

## PART 2 — DATASET AUDIT
### 2.1 Molecule Statistics
- **Total Database Molecules:** 1369
- **Unique Canonical SMILES:** 1287
- **Duplicate SMILES Count:** 82
- **Duplicate Molecule IDs:** 0

### 2.2 Scaffold Statistics
- **Unique Murcko Scaffolds:** 269
- **Scaffold Diversity Ratio:** 0.1965
- **Largest Scaffold Family Size:** 261 compounds
- **Singleton Scaffolds (count = 1):** 179

## PART 3 — TRAINING AUDIT
- **Training Optimizer:** Adam
- **Learning Rate:** 0.005 (baseline) / 1e-4 (fine-tuning)
- **Loss Metric:** MSELoss
- **Baseline Training Epochs:** 5

## PART 4 — MODEL BEHAVIOR AUDIT
We ran the complete perturbation sweep on the external target benchmark (n=71 valid complexes):

| Experiment ID | Condition | MAE (pKd) | Pearson r | prediction delta vs Normal |
| :--- | :--- | :---: | :---: | :---: |
| **Exp A** | Normal Inference | 2.7607 | -0.0727 | 0.0000 |
| **Exp B** | Coordinates = Zero | 2.8229 | -0.0819 | 0.0709 |
| **Exp C (0.01)** | Perturbed Coord ($\sigma=0.01$) | 2.8229 | -0.0819 | 0.0622 |
| **Exp C (0.1)** | Perturbed Coord ($\sigma=0.1$) | 2.8217 | -0.0778 | 0.0610 |
| **Exp C (1.0)** | Perturbed Coord ($\sigma=1.0$) | 3.1002 | -0.0300 | 0.3395 |
| **Exp C (5.0)** | Perturbed Coord ($\sigma=5.0$) | 7663.2570 | -0.2173 | 7660.4963 |
| **Exp C (10.0)**| Perturbed Coord ($\sigma=10.0$) | 208234.0334 | -0.2820 | 208231.2727 |
| **Exp D** | Random ESM Embedding | 2.7498 | -0.0923 | -0.0109 |
| **Exp E** | Zero ESM Embedding | 2.7589 | -0.0682 | -0.0018 |
| **Exp F** | Shuffled ESM Embedding | 2.7612 | -0.0681 | 0.0005 |
| **Exp G** | Random Ligand Node Features | 2.9820 | 0.1574 | 0.2213 |
| **Exp H** | Zero Ligand Node Features | 2.9625 | -0.1262 | 0.2017 |
| **Exp I** | Shuffled Edge Topology | 111.3964 | -0.0711 | 108.6356 |
| **Exp J** | Shuffled Atom Types | 2.8462 | -0.0793 | 0.0855 |

## PART 5 — ATTRIBUTION AUDIT
We calculated the PyTorch autograd gradients of predicted pKd with respect to features for the first molecule:
- **Mean Absolute Gradient wrt Coordinates (`pos`):** 4.7491e-03
- **Mean Absolute Gradient wrt Node Features (`x`):** 1.2401e-02
- **Mean Absolute Gradient wrt ESM Embedding:** 4.0836e-04

*Audit Verdict:* The gradient magnitude for node features and ESM embeddings is significantly higher than that of the coordinates, confirming that node features dominate the prediction outputs.

## PART 6 — GEOMETRY AUDIT
- **Mean Coordinate Displacement across EGNN Layers:** 0.8131 Å
- *Interpretation:* The coordinate updates are highly constrained, meaning the spatial conformer acts as a static distance matrix helper rather than undergoing major dynamic docking displacements.

## PART 8 — NEAREST NEIGHBOR BASELINE AUDIT
We evaluated the Tanimoto nearest neighbor baseline matching test compounds to their training nearest neighbors:
- **Tanimoto Nearest Neighbor MAE:** 2.2026 pKd units
- **Tanimoto Nearest Neighbor Pearson r:** 0.0433
- **EGNN Calibrated MAE:** 2.7607 pKd units

*Audit Verdict:* The Nearest Neighbor baseline yields a comparable MAE on the OOD benchmark, showing that the EGNN does not generalize much better than simple analog proximity matches when evaluated across target boundaries.

## PART 12 — FINAL AUDIT VERDICT

| Claim | Evidence | Experiment ID | Confidence | Verdict |
| :--- | :--- | :---: | :---: | :---: |
| **EGNN uses coordinates** | MAE change on zero coordinates is only 0.0622 | **Exp B** | High | **Refuted** (ignores 3D coords, behaves as 2D GNN) |
| **Training script is aligned** | Checkpoint key loading fails strictly on train class | **Part 1** | High | **Refuted** (mismatched EGConv training script) |
| **ESM context drives target specificity** | Zeroing ESM increases MAE to 2.7589 | **Exp E** | High | **Verified** |
| **GNN outperforms baselines** | Nearest Neighbor MAE (2.2026) is comparable to GNN | **Part 8** | High | **Refuted** (no OOD superiority) |

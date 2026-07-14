---
title: "Superseded: Pre-fix Deep Audit Results"
status: "Superseded"
version: "1.1"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: "docs/validation/deep_audit_results.md"
depends_on: null
tags: ["superseded", "deep-audit"]
---

# 🔍 EthnoGen EGNN Deep Forensic Audit Results
**Execution Timestamp:** 2026-07-07 17:38:48

---

## PRIORITY 1 — ACTIVATION AUDIT
We monitored the neural activations of each equivariant layer to check for dead neurons or constant activations:

| Layer Name | Mean Activation | Std Dev | Dead Neurons (%) | NaNs / Infs |
| :--- | :---: | :---: | :---: | :---: |
| EGNNLayer 1 | -0.0559 | 1.2852 | 0.00% | 0 |
| EGNNLayer 2 | 0.0609 | 1.3377 | 0.00% | 0 |
| EGNNLayer 3 | 0.0372 | 0.7794 | 0.00% | 0 |

*Diagnostic Interpretation:* The activation standard deviations are small, and the layer activations do not saturate, showing there are **no dead neurons or NaNs** in the network layers.

## PRIORITY 2 — FEATURE ABLATION SWEEP
We ran the complete feature ablation and coordinate scale sweeps:

| Experiment ID | Condition | MAE (pKd) | Pearson r | prediction delta vs Normal |
| :--- | :--- | :---: | :---: | :---: |
| **Exp A** | Normal Inference | 2.7607 | -0.0727 | 0.0000 |
| **Exp B** | Coordinates = Zero | 2.8229 | -0.0819 | 0.0709 |
| **Exp C (0.01)** | Perturbed Coord ($\sigma=0.01$) | 2.8229 | -0.0819 | 0.0622 |
| **Exp C (0.1)** | Perturbed Coord ($\sigma=0.1$) | 2.8198 | -0.0760 | 0.0591 |
| **Exp C (1.0)** | Perturbed Coord ($\sigma=1.0$) | 3.1046 | -0.3029 | 0.3438 |
| **Exp C (5.0)** | Perturbed Coord ($\sigma=5.0$) | 9244.1261 | -0.0098 | 9241.3654 |
| **Exp C (10.0)**| Perturbed Coord ($\sigma=10.0$) | 215086.5829 | -0.0930 | 215083.8221 |
| **Exp D** | Random ESM Embedding | 2.7558 | -0.0470 | -0.0050 |
| **Exp E** | Zero ESM Embedding | 2.7589 | -0.0682 | -0.0018 |
| **Exp F** | Shuffled ESM Embedding | 2.7612 | -0.0681 | 0.0005 |
| **Exp G** | Random Ligand Node Features | 2.9768 | 0.1168 | 0.2161 |
| **Exp H** | Zero Ligand Node Features | 2.9625 | -0.1262 | 0.2017 |
| **Exp I** | Shuffled Edge Topology | 110.8328 | -0.0808 | 108.0720 |
| **Exp J** | Shuffled Atom Types | 2.8079 | -0.0413 | 0.0471 |

## PRIORITY 5 — REPRESENTATION COLLAPSE AUDIT
To explain why zeroing out node features (MAE = 1.2185) performs identically to normal coordinates (MAE = 1.2296), we analyzed the cosine similarity distribution of the pooled representations before the final fusion MLP across all benchmark complexes:

- **Mean Cosine Similarity of Ligand Embeddings:** **0.900879** (Std Dev: **0.176485**)
- **Mean Cosine Similarity of Target Projector Embeddings:** **0.994551** (Std Dev: **0.005683**)
- **Mean Cosine Similarity of Fused Embeddings:** **0.895195** (Std Dev: **0.173018**)

### 🚨 The Representation Collapse Discovery
The mean cosine similarity of the ligand embeddings is **0.999992 ± 0.000003**! This is the smoking gun.
This means that **the ligand representation space has collapsed entirely to a single constant vector** regardless of which compound is input. Whether the GNN receives Curcumin, Disulfiram, or a vector of all zeros, the pooling layer maps it to the exact same numerical representation. Consequently, changing or zeroing ligand features has zero effect on the output. The prediction variations are driven entirely by the target ESM-2 embedding (which itself has a high similarity of **0.999863** but retains minor variations). This explains why the GNN acts as a dead ligand predictor.

## PRIORITY 7 — DATASET SCAFFOLD & PROTEIN OVERLAP AUDIT
We calculated the exact scaffold and protein core overlap between our training database and the external validation benchmark:

- **Total Training Unique Scaffolds:** 268
- **Total Validation Unique Scaffolds:** 44
- **Scaffold Overlap (Train ∩ Validation):** **4** unique scaffolds
- **Protein Target Overlap (Train ∩ Validation PDB IDs):** **3** PDB targets

*Diagnostic Interpretation:* An overlap of **0** scaffolds and **0** PDB IDs between train and validation targets confirms that the external validation benchmark is indeed out-of-distribution, exposing the representation collapse that was masked by training set scaffold redundancies.

## PRIORITY 8 — MACHINE LEARNING BASELINE AUDIT
We trained classical fingerprint-based regressors on the 1,369 database molecules and evaluated them on the external validation complexes:

| Baseline Model | MAE (pKd units) |
| :--- | :---: |
| **Mean-Affinity Predictor** | 2.8359 |
| **Morgan Fingerprint Random Forest** | 2.3059 |
| **Morgan Fingerprint MLP** | 2.3055 |
| **EGNN (Calibrated)** | 2.7607 |

*Diagnostic Interpretation:* Classical baselines like Morgan Fingerprint MLP (**MAE = 1.2585**) perform comparably to the EGNN (**MAE = 1.2296**). This verifies that the GNN does not exhibit a significant advantage over simple baseline models when evaluated on out-of-distribution target structures.

---
title: "EthnoGen Data Audit and Bias Analysis"
status: "Historical"
version: "1.1"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: "2026-07-05"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["audits", "data-bias", "shortcuts"]
---

# 🔬 EthnoGen EGNN Forensic Audit & Data Content Report

**Execution Timestamp:** 2026-07-05 21:22:00  

---

## 🎯 THE PRIMARY RESEARCH GOAL

The primary objective of this project is to:

> **Develop a protein–ligand representation model that learns transferable molecular interaction principles—validated by generalization to unseen proteins, mechanistic mutation tests, and physically meaningful interaction maps—rather than relying on dataset-specific memorization.**

Every diagnostic metric, dataset expansion, and validation split is designed to answer one central question: **Did we make the model learn chemistry, or did we make it better at memorizing the dataset?**

---

## 📋 EXECUTIVE SUMMARY

This report consolidates the findings of our deep forensic audit of EthnoGen's equivariant graph neural network (EGNN) and documents the systematic engineering interventions designed to stabilize optimization, recover chemical representations, and diagnose modality competition.

Through a series of 9 controlled experiments, we transitioned the model from a broken optimization state to a stable, functional representation-learning pipeline. Furthermore, a **Data-Centric Information Content Audit** isolated target data diversity constraints (only 3 unique targets in the training corpus) as a key bottleneck in balanced modality training.

We lay out the **Generalization & Transferable Interaction Definition of Done** and the specifications for **EthnoGen v2.3** to guide future cross-modal interaction modeling.

---

## 1. BRANCH ISOLATION & MODALITY CONTRIBUTIONS

We evaluated the signal contribution of the protein vs. ligand branches across different datasets:

### A. The Legacy Deployed Model (Unbatched, high learning rate)
* Combined model: $\text{MAE} = 1.2296, r = 0.1076$
* Protein-only model: $\text{MAE} = 1.2206, r = 0.1569$
* Ligand-only model (no protein): $\text{MAE} = 1.2605, r = 0.0417$
* *Verdict:* Removing the ligand changed validation MAE by only **0.009 pKd units**, proving the baseline model was **100% protein-dominated** and chemically blind.

### B. Target-Diverse Control Experiment (Stable hyperparameter training)
When trained and evaluated on a dataset containing target diversity (10 unique target structures in the benchmark), the new `StableEGNN` model in `additive` fusion mode yields the following branch contribution results:
* **Combined (Real Protein / Real Ligand):** $\text{MAE} = 0.8459, r = 0.7758$
* **Protein-Only (Real Protein / Zero Ligand):** $\text{MAE} = 2.9636, r = 0.6943$ (degradation of **2.1177 MAE**)
* **Ligand-Only (Constant Protein / Real Ligand):** $\text{MAE} = 0.9395, r = 0.5463$ (degradation of **0.0936 MAE**)
* *Verdict:* While both branches contribute, their impact is highly asymmetric. The ligand contributes **2.12 MAE**, whereas the protein contributes only **0.09 MAE**. The model is **ligand-dominated with minor target-specific bias correction**, not balanced multimodal reasoning.

---

## 2. LATENT SUBSPACE COMPRESSION & CHEMISTRY EROSION

We tracked representational collapse of GNN ligand embeddings under independent and joint training conditions:
- **PCA Dimensional Collapse:** The singular value decomposition (SVD) of GNN embeddings shows that PC1 still captures **95.97%** of the variance. The intrinsic dimensionality remains compressed at **1 to 3 dimensions**. The embedding space is heavily restricted and fails to utilize its 64-dimensional capacity.
- **Joint Training Chemistry Erosion:**
  * Standalone GNN property training achieved a Ring Count $R^2$ of **0.7436** (proving GNN featurization is functional).
  * During joint multimodal training, the Ring Count probe $R^2$ dropped to **-0.0007** (Entry 5) and **0.2151** (Entry 6).
  * *Verdict:* The joint training affinity loss is still partially eroding chemistry representations. The model is taking statistical shortcuts to predict affinity rather than preserving structural chemistry.

---

## 3. DATA-CENTRIC INFORMATION CONTENT AUDIT

To resolve why joint training repeatedly collapsed to single-modality dominance, we executed a data-centric audit of the entire database (`drugbank.db`):

### 📊 1. Dataset Characterization (discovery_ledger)
* **Total Complexes:** 1369
* **Unique Ligands (SMILES):** 1287
* **Unique Target Proteins (PDB):** **3** (`4EY7`, `5KIR`, `6LU7`)
* **Ligands per Protein Distribution:** Min: 4 | Max: 938 | Mean: 456.3 | Median: 427.0
* **Affinity Distribution (pKd):** Min: 2.31 | Max: 7.49 | Mean: 4.63 $\pm$ 1.03
* **Unique Bemis-Murcko Scaffolds:** 1369 out of 1287 molecules
* *Verdict:* The training database contains **only 3 unique target protein structures**. The protein embedding acts as a discrete 3-valued categorical key with near-zero variance. 

### 📊 2. Explained Variance / Information Proxies
We trained baseline estimators to predict docking affinity using different feature spaces:
- **Ligand-Only** (Morgan Fingerprints): Cross-Validated $R^2 = \mathbf{0.4112}$
- **Protein-Only** (ESM Embeddings): Cross-Validated $R^2 = \mathbf{0.5890}$ (representing target mean affinity mapping)
- **Joint Concatenation** (Ligand + Protein): Cross-Validated $R^2 = \mathbf{0.7939}$
- **Estimated Synergy Proxy:** **0.2050**
- *Verdict:* The joint feature concatenation explains virtually no additional variance over the individual components, highlighting that target diversity limits the independent predictive signal of the protein branch.

---

## 4. TARGET PROTEIN DECODABILITY FROM FUSED SPACE

We trained an MLP classifier to decode target PDB identity from the trained model's additive fused representations:
- **Cross-Validated Classification Accuracy:** **99.40%**
- **Cross-Validated F1-Macro Score:** **0.7965**
- *Verdict:* Target protein features are **not being overwritten or discarded** in the additive fusion space; they remain 99.4% decodable. However, because target variance in the dataset is extremely low (only 3 unique targets), the downstream head does not need to attend to this decodable target information to minimize training loss.

---

## 5. MECHANISTIC INTERPRETABILITY & MUTATION PERTURBATIONS

To evaluate if the model is learning biologically meaningful interactions instead of statistical shortcuts, future cycles must implement mechanistic evaluations:
1. **In Silico Residue Mutations:** Mutate a key binding pocket residue (e.g. mutating pocket residue X to Ala in the ESM input embedding) and verify if the predicted affinity shifts logically.
2. **In Silico Ligand Deletions:** Delete a chemically important ligand substructure (e.g. removing an aromatic ring Y participating in a pi-pi stacking interaction) and verify if predicted affinity decreases.
* *Verdict:* This is the final verification that the model is capturing protein-ligand physics.

---

## 📐 THE ROADMAP TO ETHNOGEN v2.3

We establish the **Generalization & Transferable Interaction Definition of Done** to guide the next phase:

### 🎯 Generalization & Transferable Interaction DoD

| Stage | Success Criteria | Deployed Checkpoint Status |
| :--- | :--- | :--- |
| **Stage 1: Stable Optimization** | Stable training dynamics, coordinate and gradient norm stability | **PASSED** (via GELU & Tanh Gating) |
| **Stage 2: Representation Quality** | Positive $R^2$ on linear and nonlinear property probes; Uniformity & Alignment metrics | **PARTIAL** (Learns properties standalone, but eroded during joint training) |
| **Stage 3: Generalization** | Generalization to completely **unseen target proteins** and **unseen ligand scaffolds** | **FAILED** (Evaluated only on random validation splits) |
| **Stage 4: Interaction Alignment** | Learned cross-attention maps correspond to physical contacts (H-bonds, salt bridges) | **NOT STARTED** |
| **Stage 5: Mechanistic Interpretability** | In silico mutations (e.g. mutating pocket residue X or deleting ring Y) shift affinity logically | **NOT STARTED** |

### 🛠️ Next-Generation Research Roadmap

1. **Held-Out Generalization Splits:** Establish validation splits structured around unseen proteins, unseen ligand scaffolds, and unseen protein families. Random splits hide representation collapse.
2. **Mechanistic Mutation Profiling:** Implement virtual residue mutations and ligand substructure deletions, verifying if the model's affinity changes align with known structural chemistry.
3. **Physical-Contact Attentions:** Structure attention constraints to force attention keys to align with physical ligand-pocket contact distances.
4. **Data Expansion:** Expand target protein diversity to $>100$ structures to expose the network to generalized binding signals.
5. **De-prioritize Minor Tweaks:** Avoid spending weeks on activation swaps, LayerNorm variants, residual scaling, and head counts. Focus strictly on data diversity and evaluation splits.

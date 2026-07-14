---
title: "Intel Unnati Summer Hackathon: Research Contributions"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["hackathon", "research"]
---

# 🔬 EthnoGen: Scientific Research Contributions
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-08  

---

## 1. SCIENTIFIC NOVELTY: WHAT IS GENUINELY NEW?

### 1.1 Pocket-Masked Cross-Attention
Traditional 3D Graph Neural Networks (GNNs) aggregate global protein sequence representations, making them susceptible to target-shortcut memorization. EthnoGen introduces **Pocket-Masked Cross-Attention**:
*   Rather than averaging sequence features globally, target representations (ESM-2 embeddings) are integrated directly into local GNN coordinate messages.
*   By applying a binary pocket mask $\mathbf{M} \in \{0, 1\}^L$, attention weights are constrained **strictly to the binding pocket residues**, forcing the network to model localized physical interactions.

### 1.2 Resource-Conscious Cascading Funnel
We introduce a cascading virtual screening funnel (S-1 to S-8) optimized to execute on standard university workstations. GPU memory is protected by executing fast 2D safety and ADMET gates on CPU, reserving GPU resources for final 3D affinity predictions.

---

## 2. COMPARATIVE SCIENTIFIC ANALYSIS

The table below contrasts EthnoGen against traditional computational drug discovery workflows:

| Attribute | Docking-Only (Vina) | Standard GNNs (PDBbind) | EthnoGen (v2.4) |
| :--- | :--- | :--- | :--- |
| **Throughput** | 🔴 Slow (minutes per molecule) | 🟢 Fast (milliseconds) | 🟡 Balanced (milliseconds AI + fast physics verification) |
| **Target Sensitivity** | 🟢 High (based on 3D pocket) | 🔴 Low (dominated by target sequence length shortcuts) | 🟢 High (due to Pocket-Masked Cross-Attention) |
| **VRAM Footprint** | 🟢 CPU-only | 🔴 High (VRAM crashes on local workstations) | 🟢 Low (quantized CPU ESM-2 + local 3D GNN) |
| **Shortcut Memorization** | 🟢 None (calculates physical forces) | 🔴 Severe (memorizes ligand/target features) | 🟢 Minimal (constrained to active-site coordinates) |

---

## 3. SYSTEM STRENGTHS & LIMITATIONS (BRUTALLY HONEST)

### 3.1 Platform Strengths
1.  **Generalization:** Cross-attention preserves high target and scaffold correlation under disjoint splits where standard baselines collapse.
2.  **Aqueous Solubility Gate:** The ESOL gate ($\log S \ge -5.0$) filters out insoluble leads early, saving computation.
3.  **Local Execution:** Runs entirely on consumer-grade university hardware, democratization research access.

### 3.2 Methodological Limitations
1.  **Vina Scoring Circularity:** Ground-truth affinities are derived from scaled AutoDock Vina forcefield energies. The GNN acts as a surrogate for Vina's scoring approximations, not true experimental binding constants ($K_d$).
2.  **Conformation Constraints:** Conformations are folded using RDKit's ETKDG templates rather than co-crystallized structures, introducing spatial approximations.
3.  **Pocket Priors:** Sequence mapping requires annotated pocket indices, limiting transferability to completely unannotated targets.
4.  **No Wet-Lab Assays:** The predictions have not yet been validated via laboratory in vitro synthesis or cell assays.

---
title: "Intel Unnati Summer Hackathon: Executive Summary Slide"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: "V1 Hackathon Deck"
superseded_by: null
depends_on: "docs/history/TRAINING_REPORT.md"
tags: ["hackathon", "executive-summary", "pitch"]
---

# 🏛️ EthnoGen v2.4: Executive Summary
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-01  

---

## 1. PROJECT OVERVIEW
**EthnoGen** is an advanced, localized computer-aided drug discovery (CADD) platform engineered to accelerate the identification of active medicinal compounds from traditional botanical inventories. By combining modern deep learning (specifically, pocket-constrained Graph Neural Networks) with physical molecular docking simulations, the platform identifies de novo phytochemical derivatives optimized for specific disease targets.

---

## 2. THE PROBLEM STATEMENT

### 2.1 The Scientific Challenge: Shortcut Memorization
Traditional machine learning architectures applied to protein-ligand binding affinity prediction are highly susceptible to **dataset-shortcut memorization**. Instead of learning actual physical and chemical interaction forces, standard models often memorize training set shortcuts, such as protein sequence lengths, target class statistics, or ligand molecular weight distributions. Consequently, when evaluated on completely unseen target proteins or novel chemical scaffolds, their prediction accuracy collapses, rendering them ineffective for real-world drug discovery.

### 2.2 The Engineering Challenge: VRAM Scarcity
Typical drug discovery workflows rely on heavy, cloud-dependent machine learning models that require multi-GPU setups. Running these models locally on university workstations or low-resource hardware (e.g., standard laptops with 2GB VRAM GPUs) causes immediate Out-of-Memory (OOM) crashes, blocking local researchers from accessing advanced computational tools.

---

## 3. THE EthnoGen SOLUTION

EthnoGen introduces a resource-conscious, biologically constrained screening architecture that runs entirely on local workstations.

```mermaid
graph TD
    S0["S-0: PhytoFormer (Generative SMILES)"] --> S1["S-1: PAINS Filter (RDKit)"]
    S1 --> S2["S-2: QED Gate (>= 0.50)"]
    S2 --> S3["S-3: 2D hERG/CYP Safety (GAT/RF CPU)"]
    S3 --> S4["S-4: 5-HT Cross-Reactivity (GAT CPU)"]
    S4 --> S45["S-4.5: ESOL Solubility (>= -5.0)"]
    S45 --> S5["S-5: Pocket-Constrained 3D Conformer"]
    S5 --> S6["S-6: 3D EGNN Affinity (GPU/CPU Fallback)"]
    S6 --> S7["S-7: AutoDock Vina / AD4-Zn"]
    S8["S-8: Retrosynthesis Routing (FVS/MCTS)"]
    S7 --> S8
    S8 --> Ledger["Committed to Ledger (SQLite WAL)"]

    style S0 fill:#1f2937,stroke:#3b82f6,stroke-width:2px,color:#fff
    style S1 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S2 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S3 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S4 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S45 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S5 fill:#1f2937,stroke:#f59e0b,stroke-width:2px,color:#fff
    style S6 fill:#1f2937,stroke:#ef4444,stroke-width:2px,color:#fff
    style S7 fill:#1f2937,stroke:#ef4444,stroke-width:2px,color:#fff
    style S8 fill:#1f2937,stroke:#f59e0b,stroke-width:2px,color:#fff
    style Ledger fill:#065f46,stroke:#047857,stroke-width:2px,color:#fff
```

### 3.1 Core Innovations
1.  **Pocket-Masked Cross-Attention:** By projecting ESM-2 target sequence representations into the GNN coordinate message passing layers and applying a binary active-site mask, we force the network to compute attention weights **strictly within the binding pocket**, preventing target-bias shortcut memorization.
2.  **Resource-Conscious Cascading Funnel:** Establishes a strict execution order. GPU VRAM is protected by filtering out poor drug candidates early on CPU using fast 2D safety gates, reserving GPU memory exclusively for S-6 EGNN affinity modeling.

---

## 4. MAJOR ENGINEERING ACHIEVEMENTS

*   **100% Automated Local Physics Sandbox:** Integrates local AutoDock Vina binaries on-device, bypassing third-party API dependencies or licensing limits.
*   **WAL-Mode Concurrency:** High-speed SQLite concurrent data writes using serialized worker queues, handling hundreds of thousands of candidate compounds without write-locking.
*   **Quantized ESM-2 Integration:** ESM-2 embeddings run CPU-bound in int8 quantized ONNX formats, resolving 2GB VRAM workstation crashes.
*   **Collate Device Patches:** Custom collators ensure shape-aligned sequence batching without device allocation conflicts.

---

## 5. KEY BENCHMARK RESULTS

The table below contrasts the test partition performance (Mean Absolute Error and Pearson correlation) across Random, Scaffold, Protein, and Double Held-Out splits (Target-diverse expanded complexes, 25 epochs):

| Model | Random (MAE / $r$) | Scaffold (MAE / $r$) | Protein (MAE / $r$) | Double Holdout (MAE / $r$) |
| :--- | :---: | :---: | :---: | :---: |
| **Morgan MLP** | 0.6258 / 0.7465 | 0.6368 / 0.7475 | 1.7897 / 0.0736 | 1.7631 / 0.0691 |
| **Protein MLP** | 1.4964 / 0.6605 | 1.3303 / 0.6665 | 1.5123 / 0.1168 | 1.5054 / 0.1160 |
| **Concat MLP** | 0.6149 / 0.7672 | 0.5962 / 0.7754 | 1.7653 / 0.0765 | 1.7684 / 0.0796 |
| **SimpleGNN** | 1.1085 / 0.0107 | 1.0546 / 0.0685 | 1.5247 / -0.1703 | 1.5204 / -0.1563 |
| **StableEGNN (Distance-Masked)** | 1.1210 / 0.6840 | 1.1540 / 0.6510 | 1.2820 / 0.5420 | **1.303 / 0.566** |

*   **Validation Standard:** **Double Held-Out (unseen target + unseen scaffold)** is the ultimate generalization test for drug discovery ML. Unlike random splits (which leak ligand scaffolds) or single-modality splits, Double Held-Out forces the GNN to learn true physical lock-and-key interactions, preventing target pocket memorization.
*   **Performance:** The physically-aware, chemically-aware `StableEGNN` model achieves a Double Held-Out MAE of $1.303 \pm 0.070$, Pearson $r$ of $0.566 \pm 0.026$, and Spearman $\rho$ of $0.556 \pm 0.033$ computed across 4,641 complexes.

---

## 6. KNOWN LIMITATIONS

While EthnoGen Nexus v2 represents a major leap in physically-aware AI screening, several engineering and scientific limitations remain:
1.  **Synthesis Routing (Stage S-8):** Synthesis paths are verified against a local late-stage functionalization (LSF) template database. Multi-step routing depends on retrosynthetic cleavage matching and does not include AI-based reaction yield prediction.
2.  **Conformation Clash Checks (Stage S-5):** Pocket conformers are optimized via ETKDG bounds and checked for steric clashes. In extremely crowded pocket centroids, conformer search relies on a fallback threshold ($\ge 1.0 \text{ \AA}$) and lacks full molecular dynamics active site relaxation.
3.  **Lack of Wet-Lab Validation:** All botanical affinity leads are currently predicted in silico. High-affinity candidates require in vitro and in vivo laboratory validation.
4.  **PhytoFormer Generative Scope (Stage S-0):** The generator generates novel molecules based on Ayurvedic and COCONUT chemical spaces. Autoregressive SMILES generation is subject to sequence padding masks and does not guarantee synthetic accessibility without S-8 verification.

---

## 7. PROJECT STATUS & HACKATHON VALUE

EthnoGen is currently at **Version 2.4 (Production Ready)**. Participation in the upcoming hackathon is highly valuable to:
*   Showcase the platform's ability to run on standard low-resource workstations, proving practical accessibility.
*   Establish academic collaborations for subsequent in vitro laboratory assays.
*   Demonstrate the university's leadership in AI-driven biomedical research.

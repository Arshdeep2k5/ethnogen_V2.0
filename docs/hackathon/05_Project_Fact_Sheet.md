---
title: "Intel Unnati Summer Hackathon: Project Fact Sheet"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: "docs/history/TRAINING_REPORT.md"
tags: ["hackathon", "fact-sheet"]
---

# 📊 EthnoGen: Project Fact Sheet
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-05  

---

## 👥 TEAM & HACKATHON METADATA
*   **Project Name:** EthnoGen (v2.4)
*   **Team Name:** EthnoGen Research Group
*   **Team Members:** Arshdeep (Primary Developer / Student)
*   **Project Mentor:** Department Coordinator
*   **Deployment Target:** Intel Unnati Summer Hackathon / University Research

---

## 🛠️ TECHNICAL SPECIFICATIONS

| Component | Technology | Details / Parameters |
| :--- | :--- | :--- |
| **Languages** | Python | Version 3.10+ |
| **Deep Learning** | PyTorch, PyTorch Geometric | Model configuration: 3-layer GNN |
| **Cheminformatics** | RDKit | Conformation: ETKDGv3 + MMFF94 |
| **Target Embeddings** | ESM-2 | quantized ONNX CPU: `esm2_t6_8M` |
| **Physics Engine** | AutoDock Vina | Version 1.2.5 (Local C++ executable) |
| **Database & Queue** | SQLite | WAL-mode, serialized background worker queue |
| **GNN Fusion Mode** | Cross-Attention | Local pocket-masked sequence attention |

---

## 📈 KEY PERFORMANCE METRICS (v2.4)
*   **Double Held-Out Split MAE:** `1.3031 +- 0.0704` (unseen targets and scaffolds)
*   **Double Held-Out Pearson $r$:** `0.5661 +- 0.0262` (true locks-and-keys generalization)
*   **Double Held-Out Spearman $\rho$:** `0.5557 +- 0.0326`
*   **Attention-Contact Overlap:** **`60.0%`** (12/20 attended atoms within $6.0\text{ \AA}$ contact distance)
*   **Biophysical alanine scan delta:** `-0.00516` (highly localized active-site sensitivity)
*   **Reproduction execution time:** `94.60 seconds` (quick validation mode)
*   **Trainable Parameters:** `124,294` (StableEGNN_DistanceMasked)

---

## 🛑 KNOWN LIMITATIONS
1.  **Synthesis Routing (Stage S-8):** Paths are verified against local LSF templates and retrosynthetic cleavage. Does not predict reaction yield.
2.  **Conformation Clash Checks (Stage S-5):** Pocket conformer generation utilizes ETKDG bounds and clash checks. Relies on fallback threshold ($\ge 1.0 \text{ \AA}$) in crowded active sites without MD relaxation.
3.  **Lack of Wet-Lab Validation:** Leads are strictly in silico predictions and require biological assays.
4.  **PhytoFormer Generative Scope (Stage S-0):** Generates novel natural-like SMILES. Susceptible to padding mask constraints without S-8 verification.

---

## 💡 KEY INNOVATIONS & HIGHLIGHTS
1.  **Pocket-Masked Cross-Attention:** Bypasses target-bias shortcut memorization by restricting GNN attention weights to residues within the active pocket.
2.  **Resource-Conscious Cascading Funnel:** A pipeline design that filters out poor drug candidates early on CPU using fast 2D safety gates, reserving GPU VRAM exclusively for final 3D affinity predictions.
3.  **Autonomous Local Docking Sandbox:** Local AutoDock Vina execution enables physical simulations on-device, bypassing third-party server queues.

---

## 🔮 FUTURE SCOPE
*   Integrating true experimental databases (PDBbind, BindingDB) to replace Vina synthetic labels.
*   Implementing dynamic pocket cavity detection (e.g., Fpocket) to automatically compute pocket masks for novel proteins.
*   Conducting laboratory in vitro verification of top Ayurvedic botanical leads.

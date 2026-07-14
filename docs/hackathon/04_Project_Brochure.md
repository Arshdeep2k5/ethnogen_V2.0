---
title: "Intel Unnati Summer Hackathon: Project Brochure Slide"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["hackathon", "brochure"]
---

# 🌿 EthnoGen: AI-Driven Phytochemical Drug Discovery
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-04  

---

## 🔬 THE VISION
EthnoGen bridges **traditional botanical knowledge** and **modern machine learning** to accelerate the discovery of safe, effective, and target-specific drug candidates. By digitizing natural product chemistry, we translate ancient herbal recipes into modern, validated therapeutic formulations.

---

## ⚠️ THE PROBLEM
Traditional drug discovery is a slow, costly, and resource-intensive process, often taking over 10 years and costing upwards of $2 billion per approved drug. While artificial intelligence can accelerate this timeline, standard models:
1.  **Require Expensive Cloud Compute:** High-parameter models crash on standard university computers.
2.  **Suffer from Target Bias:** They predict binding affinity based on shortcuts (like sequence length) rather than learning actual chemical interactions.

---

## 💡 THE SOLUTION
**EthnoGen** is a localized, resource-conscious virtual screening pipeline. It enables local researchers to design, fold, and evaluate de novo phytochemical derivatives against critical disease targets on-device using consumer-grade hardware.

```
 Traditional Botanicals ──► [ PhytoFormer AI Chemist ] ──► [ 2D Safety Cascade ]
                                                                 │
                                                                 ▼
[ SQLite Ledgers ] ◄── [ Retrosynthesis ] ◄── [ 3D Docking ] ◄── [ 3D EGNN Affinity ]
```

---

## 🌟 CORE INNOVATIONS

*   **Pocket-Masked Cross-Attention:** Directs the model's attention strictly to the protein binding pocket, forcing the AI to evaluate true spatial and chemical interactions.
*   **The Cascading Funnel:** A resource-efficient pipeline that filters out poor candidates early on CPU, saving GPU memory for the final 3D affinity predictions.
*   **Autonomous Physics Sandbox:** Local AutoDock Vina execution enables physical simulations on-device, bypassing third-party server queues.

---

## 🛠️ THE TECHNOLOGY STACK
*   **Programming Language:** Python 3.10+
*   **Deep Learning Frameworks:** PyTorch, PyTorch Geometric (PyG)
*   **Cheminformatics Libraries:** RDKit
*   **Protein Embeddings:** ESM-2 (ONNX CPU Quantized)
*   **Simulation Engine:** AutoDock Vina v1.2.5, AutoDock4-Zn
*   **Storage & Concurrency:** SQLite WAL-mode
*   **Hardware Compatibility:** Dual-Profile (NVIDIA CUDA Workstation or Intel Unnati HPC CPU clusters)

---

## 📈 POTENTIAL IMPACT
1.  **Accelerating Botanical Medicine:** Formally validates ancient Ayurvedic and botanical formulations against modern disease targets (such as SARS-CoV-2, COX-2, or HIV-1 Protease).
2.  **Democratizing Research:** Enables small research laboratories and universities to participate in AI drug discovery without expensive supercomputing setups.

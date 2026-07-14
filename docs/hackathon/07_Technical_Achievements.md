---
title: "Intel Unnati Summer Hackathon: Technical Achievements"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["hackathon", "achievements"]
---

# 🛠️ EthnoGen: Technical & Engineering Achievements
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-07  

---

## 1. PIPELINE AUTOMATION & REPRODUCIBILITY

### 1.1 Clean-Room Validation Suite
EthnoGen features an automated validation suite (`reproduce.py`) that clears all previous caches and executes the entire pipeline from scratch:
*   **Target Ingestion & Embedding:** Ingests PDB files, isolates primary chains, calculates pocket centroids, and extracts quantized ESM-2 embeddings.
*   **Independent Ablations:** Trains and evaluates 5 distinct ablation conditions from scratch.
*   **Ten Negative Controls:** Automatically evaluates 10 negative control scenarios to verify model sensitivity.
*   **File Exports:** Programmatically generates CSV prediction dumps, training histories, attention similarity matrices, and plots.

### 1.2 Training & Gradient Verification
The reproduction script checks for active weight updates by tracking:
*   Initial and final loss values per epoch.
*   L2 coordinate changes and maximum parameter differences between initial and trained checkpoints.
*   MD5 checksum shifts of checkpoint weights, confirming active parameter learning.

---

## 2. HARDWARE OPTIMIZATION & WORKSTATION SUPPORT

### 2.1 The Cascading Funnel Architecture
To run advanced deep learning models locally on standard university workstations (e.g., standard laptops with 2GB VRAM GPUs like the GeForce MX250) without OOM crashes, we implement a **Resource-Conscious Cascading Funnel**:
*   **CPU Safety Gates (Stages S-1 to S-4.5):** PAINS, QED, hERG cardiotoxicity, CYP450 metabolism, 5-HT cross-reactivity, and Delaney ESOL solubility calculations are executed entirely on CPU, filtering out poor candidates early.
*   **GPU Affinity Modeling (Stage S-6):** GPU memory is reserved exclusively for the 3D EGNN binding affinity calculations.
*   **Quantized ESM-2 CPU Inference:** We quantize the ESM-2 transformer using ONNX int8 rules, permanently executing it on CPU to prevent GPU memory depletion.

### 2.2 PyTorch Geometric Sequence Collation Patch
During DataLoader batching of diverse protein sequences, PyG’s default collators flatten variables of different lengths, causing device assignment mismatches. We resolved this by overriding PyG's collation, forcing padding tensors to map to the correct device:
```python
padding = torch.zeros((max_len - seq_len, dim), dtype=data.protein_emb.dtype, device=data.protein_emb.device)
```

---

## 3. DATABASE OPTIMIZATION & CONCURRENCY

Virtual screening runs write hundreds of thousands of candidate compounds to disk. To prevent SQLite write-lock errors under concurrent multi-target production runs:
*   **WAL Mode Concurrency:** Write-Ahead Logging is enabled, allowing concurrent reads and writes.
*   **Serialized Write Queue:** All database write transactions are routed through a single serialized background worker thread, eliminating lock contention.
*   **Page Caching:** Configured a `64MB` RAM page cache (`PRAGMA cache_size=-64000;`) and enabled foreign keys (`PRAGMA foreign_keys=ON;`).

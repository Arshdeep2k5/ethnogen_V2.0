---
title: "Intel Unnati Summer Hackathon: Project Overview Slide"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["hackathon", "overview", "pitch"]
---

# 🌿 EthnoGen: Project History and Evolution Case Study
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-02  

---

## 1. HISTORICAL TIMELINE & VERSION EVOLUTION

The development of **EthnoGen** progressed through four major structural phases, evolving from a simple machine learning script into a fully integrated, resource-conscious virtual screening pipeline:

```
        V1 Prototype (May 2026)
                   │
                   ▼
       V2 Demotion & Optimization
                   │
                   ▼
       V2.1 Funnel Integration
                   │
                   ▼
    v2.4 Production Audits (Current)
```

### 1.1 V1 Prototype: The Initial Attempt (May 2026)
*   **Concept:** A basic 3D Graph Neural Network (GNN) trained on raw PDB structures and ligand graphs.
*   **Outcome:** Frequent Out-of-Memory (OOM) crashes on standard 2GB VRAM GPUs. The model suffered from target-bias dominance, making identical predictions across different proteins because it failed to resolve pocket coordinates.

### 1.2 V2: Optimization and Cascade Design
*   **Concept:** Re-engineered the pipeline to protect the VRAM envelope.
*   **Major Milestones:**
    *   Demoted the safety profiler from a 3D EGNN to a CPU-bound 2D GAT/Random Forest cascade.
    *   Moved the ESM-2 protein language transformer permanently to CPU, running int8 quantized ONNX weights.
    *   Implemented static target embedding caches.

### 1.3 V2.1: Ingestion and conformer Bounding Box
*   **Concept:** Structured ingestion and physical cavity boundary constraint.
*   **Major Milestones:**
    *   Implemented PDB sanitization middleware (water/salt stripping, chain isolation, native ligand centroid anchor mapping).
    *   Added pocket-constrained conformer generation (ETKDGv3 with MMFF94 energy minimization).
    *   Integrated local AutoDock Vina binary sandbox execution.
    *   Ingested **`432`** unique Ayurvedic phytochemical seeds from Dr. Duke's ethnobotanical database.

### 1.4 V2.4: Production validation and audits (Current Version)
*   **Concept:** Systematic validation, debugging, and statistical sweeps.
*   **Major Milestones:**
    *   Resolved PyTorch Geometric sequence collation device conflicts.
    *   Corrected active learning target-anchoring contamination in `fine_tune_active.py`.
    *   Implemented pocket-masked cross-attention, constraining attention map queries.
    *   Conducted multi-seed statistical evaluation sweeps on double held-out partitions.

---

## 2. MAJOR BREAKTHROUGHS & CORE REPAIRS

### 2.1 The Target Ingestor Repair
During early validation runs, the model produced near-identical binding affinity predictions across different targets (e.g., Cox-2 vs. HIV-1 Protease yielding `5.75`). 
*   **Discovery:** The ingestor silently triggered a random noise mock embedding generator because the quantized ESM-2 ONNX weight files were missing.
*   **Fix:** Placed the `esm2_t6_8M_UR50D_quantized.onnx` file into `models_cache`. The model successfully generated real target-specific sequence representations, restoring target sensitivity.

### 2.2 Active Learning Anchoring Patch
*   **Discovery:** The active learning script `fine_tune_active.py` hardcoded the pocket anchor and embedding to target `4EY7` (AChE) across all ledger records. This contaminated parameter updates by associating different pocket properties with the AChE target.
*   **Fix:** Re-engineered the database fetch queries to dynamically map each record to its true target structure and cached embedding, resolving model contamination.

### 2.3 Collation Device Mismatch Fix
*   **Discovery:** PyTorch Geometric batch collation crashed with device mismatch errors because padding tensors were created on CPU by default, while batch data tensors were on GPU.
*   **Fix:** Modified `custom_collate` inside `experiments/runner.py` to create padding on `data.protein_emb.device` explicitly.

---

## 3. LESSONS LEARNED & RESEARCH ROADMAP

### 3.1 Lessons Learned
1.  **Hardware Contours Matter:** Deep learning models in biology must be co-designed with local hardware constraints. Moving ESM-2 to CPU and caching embeddings on ingest resolved VRAM bottlenecks.
2.  **Explicit Spatial Priors are Mandatory:** Without pocket masking, sequence embeddings are averaged globally, leading to target-insensitivity. Masking attention to active sites forces the model to learn localized physical interactions.

### 3.2 Future Technical Roadmap
*   **Short-term (Q3 2026):** Integrate true experimental databases (PDBbind, BindingDB) to replace Vina synthetic labels.
*   **Medium-term (Q4 2026):** Implement dynamic pocket cavity detection algorithms to automatically mask targets lacking co-crystallized structural coordinates.
*   **Long-term (2027):** Conduct laboratory in vitro verification of top Ayurvedic botanical leads.

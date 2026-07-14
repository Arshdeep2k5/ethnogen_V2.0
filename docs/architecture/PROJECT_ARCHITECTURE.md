---
title: "EthnoGen Nexus Project Architecture Map"
status: "Canonical"
version: "2.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: "V1 Architecture Map"
superseded_by: null
depends_on: "docs/srs/EthnoGen_Nexus_SRS_v2_1.md"
tags: ["architecture", "pipeline", "dataflow"]
---

# 🏗️ EthnoGen Nexus v2.1 Architecture Map

This document defines the structural layout, module responsibilities, and directory relationships of the **EthnoGen Nexus v2.1** codebase.

---

## 📂 Root Directory
*System Path: `/`*
* **Purpose:** High-level screen orchestrators, local execution entries, and environment specifications.

### 📄 Core Entry Scripts
- `api_unified.py`: Unified API server launcher that exposes REST endpoints and packages the frontend research dashboard.
- `run_production_screen.py`: Main high-throughput screen orchestrator. Operates the cascading funnel (S-1 through S-8) and commits results to the ledger.
- `run_overnight_production.py`: Multi-target screen scheduler with recovery checkpoints, allowing sequential screening across 8 target proteins.
- `fine_tune_active.py`: Active learning fine-tuning loop that optimizes 3D EGNN model weights using verified pocket anomalies.
- `extract_ayur_seeds.py`: Extraction utility that parses Dr. Duke's ethnobotanical CSV files to build the botanical precursor library.
- `setup_autodock_zn.py`: Platform compiler setup script for AutoDock4-Zn local installation.

### 📄 Central Data & Config
- `drugbank.db`: Central SQLite relational database containing integrated compound metadata, precomputed target caches, and screening outcomes.
- `ayur_phytochemical_inventory.json`: 839 verified, canonical Ayurvedic chemical structures used as screen seeds.
- `.env.example`: Template for local configurations (`DEPLOYMENT_PROFILE`, `BATCH_SIZE_CAP`, `DB_PATH`).

---

## 📂 System Source Code
*System Path: `/src/ethnogen_nexus`*

### 📁 core — Infrastructure Foundation
- `config.py`: Centralized configuration module. Dynamically resolves all directory and executable binary paths relative to the repository root.
- `device_config.py`: Determines execution parameters (batch limit caps, thread configurations, and device placement) according to the active `DEPLOYMENT_PROFILE`.
- `target_ingestor.py`: Ingests and sanitizes target proteins—performs chain isolation, heteroatom/salt stripping, ligand pocket anchor calculation, and ESM-2 sequence embedding.
- `setup_vina.py`: Handles autonomous downloading and setup of AutoDock Vina binaries.
- `errors.py`: Custom exception definitions for pipeline control flow (`SoftFailError`, `HardStopError`).
- `molecule_object.py`: Data envelope representing candidate molecules, storing coordinates, properties, and safety profiles.

### 📁 database — Persistance & Concurrency
- `connection.py`: Thread-safe database access layer utilizing performance-tuned SQLite WAL-mode configurations and serialized background write queues.
- `migrate.py`: Applies SQLite schema migrations to bootstrap system tables (`discovery_ledger`, `synergy_pairs`, `protein_embedding_cache`).
- `schema.sql`: Structural SQL definition file containing system database table structures.

### 📁 models — Deep Learning Architectures
- `egnn.py`: Pocket-constrained E(n)-Equivariant Graph Neural Network (EGNN) for predicting 3D binding affinity ($pK_d$).
- `phytoformer.py`: Generative autoregressive chemistry transformer (PhytoFormer) for generating de novo derivatives from seed SMILES.
- `classifiers.py`: RDKit descriptor calculator and quantized CPU-only ESM-2 sequence embedder.

### 📁 pipeline — Cascading Funnel Stages
- `funnel.py`: Stage orchestrator. Loops de novo candidates through the sequential filters and logs rejections or commits passes.
- `stage_1_to_4_safety.py`: S-1 to S-4.5 CPU safety firewall (PAINS, QED, GAT-based hERG cardiotoxicity/CYP450 activity, 5-HT neuro-receptors cross-reactivity, and ESOL solubility).
- `stage_5_conformation.py`: Pocket-constrained 3D conformer generation utilizing RDKit's ETKDG conformer generator.
- `stage_6_affinity.py`: 3D EGNN affinity predictor invoking GPU/CPU routing logic.
- `stage_7_vina.py`: Physical molecular docking verifier executing AutoDock Vina and AutoDock4-Zn.
- `stage_8_synthesis.py`: Forward retrosynthesis router validating candidate synthetic accessibility.

### 📁 routing — Retrosynthesis Mapping
- `synthesis.py`: Forward Virtual Synthesis (FVS) search engine checking reaction mappings.

### 📁 synergy — Adjuvant Pairing
- `engine.py`: Botanical synergy evaluator computing entourage gate interaction scores and adjuvant enhancements.

### 📁 api — Presentation & Web Application
- `server.py`: FastAPI server exposing HTTP endpoints for dashboard UI, structure rendering, active learning, and database query utilities.
- `static/`: Frontend dashboard UI assets (HTML, CSS, JS) featuring 3D WebGL protein-ligand visualizer.

---

## 📂 Local Storage & Local Cache (Ignored/Untracked)
- `bin/`: Platform-specific compiled binaries for AutoDock Vina (`vina.exe`) and AutoDock4-Zn (`autodock4_zn.exe`).
- `cleaned_targets/`: Isolated, cleaned protein PDB structures.
- `models_cache/`: Trained model checkpoints (e.g. `affinity_gnn_trained.pt`).
- `embeddings_cache/`: Saved `.pt` files containing pocket-specific ESM-2 embeddings.
- `checkpoints/`: Local checkpoints managing screening progress.
- `logs/`: Process output logs.
- `scratch/`: Dev testing and verification scripts.
- `.docs/`: Private research logs and developmental progress diaries.

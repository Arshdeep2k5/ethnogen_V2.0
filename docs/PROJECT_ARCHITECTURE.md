# 🏗️ EthnoGen Architecture Map

## 📂 Root Directory
*System Path: `/`*
* **Purpose:** Orchestration, API entry points, and top-level pipeline management for the entire EthnoGen system.

- 🎯 **Layer Responsibility:** Main application entry and master pipeline control.
- 📄 **Contained Files:**
  - `main.py`: FastAPI application serving the interaction prediction endpoints.
  - `gat_unified_pipeline.py`: Orchestrator for pre-training, fine-tuning, and batch inference phases.
  - `gnn_training_pipeline.py`: Logic for molecular graph conversion and GNN training loops.
  - `drugbank.db`: Central SQLite database storing all integrated compound and interaction data.
  - `gat_ethnogen_final.pt`: Production model weights for the Siamese Graph Attention Network.
  - `PROJECT_KNOWLEDGE_BASE.md`: Documentation of system-wide research and findings.
  - `RESULTS.md`: Synthesis of phase 4 results and model performance metrics.

---

## 📂 discovery_platform
*System Path: `/discovery_platform`*
* **Purpose:** Advanced scientific computing layer focused on de novo drug discovery, lead generation, and physics-based verification.

### 📁 Subfolder: `/discovery_platform/admet`
- 🎯 **Layer Responsibility:** ADMET (Absorption, Distribution, Metabolism, Excretion, and Toxicity) profiling and literature-based evidence grounding.
- 📄 **Contained Files:**
  - `admet_profiler.py`: Computational module for estimating pharmacokinetic properties.
  - `literature_grounding.py`: Scripts for cross-referencing leads against published medical literature.

### 📁 Subfolder: `/discovery_platform/bin`
- 🎯 **Layer Responsibility:** Binary executables and environmental setup for external scientific tools.
- 📄 **Contained Files:**
  - `vina.exe`: AutoDock Vina engine for 3D molecular docking simulations.
  - `setup_vina.py`: Script to configure the Vina environment on the local host.

### 📁 Subfolder: `/discovery_platform/core`
- 🎯 **Layer Responsibility:** Foundation services including database bootstrapping, knowledge graph expansion, and external API clients.
- 📄 **Contained Files:**
  - `bootstrap_db.py`: Initializes the discovery-specific database and schema.
  - `discovery_ledger.py`: Maintains a transactional record of all discovery attempts and results.
  - `opentargets_client.py`: Client for fetching target-disease associations from Open Targets.

### 📁 Subfolder: `/discovery_platform/data`
- 🎯 **Layer Responsibility:** Heavy persistence layer for raw scientific datasets, docking results, and system logs.
- 📄 **Contained Files:**
  - `discovery_results.db`: SQLite database storing validated leads and docking scores.
  - `BindingDB_All.tsv`: Reference dataset for protein-ligand binding affinities.
  - `phyto_vae.pt`: Model weights for the Variational Autoencoder used in novel compound generation.

#### 🌿 Nested Subfolder: `/discovery_platform/data/docking_results`
- 🔍 **Granular Scope:** Individual output files from 3D simulations, including ligand poses and Vina logs.
- 📄 **Contained Files:**
  - `Rimboxa_docked.pdbqt`: Resultant 3D pose for the Rimboxa lead.
  - `verification_summary.json`: Aggregated metrics across all docking simulations.

#### 🌿 Nested Subfolder: `/discovery_platform/data/graph_cache`
- 🔍 **Granular Scope:** Sharded binary storage of molecular graphs (1,302 shards) for high-speed I/O during AI training.
- 📄 **Contained Files:**
  - `shard_0000.pt` ... `shard_1301.pt`: Binary PyTorch tensors representing molecular sub-graphs.
  - `metadata.json`: Indexing and mapping file for the sharded cache.

### 📁 Subfolder: `/discovery_platform/models`
- 🎯 **Layer Responsibility:** Registry for trained discovery-specific models (Affinity GNN, VAE).
- 📄 **Contained Files:**
  - `affinity_gnn_trained.pt`: GNN optimized for protein-ligand binding affinity prediction.
  - `pkd_stats.json`: Statistical normalization factors for model inputs.

### 📁 Subfolder: `/discovery_platform/screening`
- 🎯 **Layer Responsibility:** AI inference engines for batch screening and generative chemistry.
- 📄 **Contained Files:**
  - `batch_discover.py`: High-throughput screening script for large compound libraries.
  - `molecule_generator.py`: Generative engine using the VAE to propose novel chemical structures.
  - `synergy_ranker.py`: Logic for identifying synergistic herb-drug combinations.

---

## 📂 Ayurved files
*System Path: `/Ayurved files`*
* **Purpose:** Domain Knowledge Layer integrating traditional Ayurvedic medicine with modern pharmacological data.

### 📁 Subfolder: `/Ayurved files/duke_csvs`
- 🎯 **Layer Responsibility:** Raw data mirror of Dr. Duke's Ethnobotanical database.
- 📄 **Contained Files:**
  - `CHEMICALS.csv`: Master list of phytochemicals and their traditional sources.
  - `ACTIVITIES.csv`: Mapping of chemicals to specific biological activities.
  - `FARMACY.csv`: Traditional herbal formulations and usage data.

---

## 📂 molecular_graphs
*System Path: `/molecular_graphs`*
* **Purpose:** Data Persistence Layer for serialized graph checkpoints.

- 🎯 **Layer Responsibility:** Incremental checkpointing of the 651K molecular graph dataset.
- 📄 **Contained Files:**
  - `checkpoint_50000.json` ... `checkpoint_651619.json`: JSON-serialized snapshots of graph structures during processing.
  - `failed_smiles.json`: Log of chemical structures that could not be converted to graphs.

---

## 📂 gat_checkpoints_backup
*System Path: `/gat_checkpoints_backup`*
* **Purpose:** System Recovery Layer.

- 🎯 **Layer Responsibility:** Safe storage of historical model versions.
- 📄 **Contained Files:**
  - `gat_finetuned.pt.old`: Backup of the previous fine-tuned GNN version.
  - `gat_pretrained.pt.old`: Backup of the base unsupervised model weights.

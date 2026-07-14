# 🗂️ EthnoGen Nexus — Complete Project Directory Audit

> **Purpose:** Full classification of every item in `D:\Ethnogen_V2` so they can be properly moved and labelled.
> **Key principle:** The project is on **V2.4** (hardened). Everything V1 is legacy. Some V2 experiment subfolders represent superseded intermediate runs.

---

## 🔴 Legend

| Icon | Meaning |
|---|---|
| ✅ **ACTIVE** | Currently used in production pipeline |
| 🗄️ **DATA** | Raw/processed data, databases, PDB structures |
| 🧪 **EXPERIMENT** | Historical training run — checkpoint + metrics stored |
| 📜 **DOCS** | Documentation (may be authoritative or superseded) |
| 🚫 **LEGACY** | V1 / dead code — safe to archive |
| 🔧 **DIAGNOSTIC** | One-off debug/query scripts |
| 📸 **SNAPSHOT** | Frozen copy of the workspace at a prior point in time |

---

## 📂 Root-Level Files

### ✅ ACTIVE — Entry Point Scripts

| File | What it does |
|---|---|
| `run_production_screen.py` | **THE main screen runner.** Configurable via `--target`, `--library`, `--n-seeds`, `--n-per-seed`. Used by `run_overnight_production.py`. |
| `run_overnight_production.py` | Orchestrator that calls `run_production_screen.py` sequentially across 8 targets. *Partially complete (3/8 targets finished per checkpoint).* |
| `api_unified.py` | FastAPI web server entry point (`uvicorn`). Serves `src/ethnogen_nexus/api/server.py`. |
| `pyproject.toml` | Package definition. Declares `ethnogen_nexus` as the installable package from `src/`. |

### 🚫 LEGACY / REDUNDANT — Root Run Scripts (near-duplicates of `run_production_screen.py`)

All of the following share the **same docstring** (`run_production_screen.py`) — their headers were never updated. They are variations with different hardcoded thresholds, target lists, or seed counts. None is "the one to use" — `run_production_screen.py` with CLI args handles all these cases.

| File | Hardcoded Config | Targets | Status |
|---|---|---|---|
| `run_master_discovery_sweep.py` | 30 seeds × 20 mut, pKd≥6.0, Vina≤-7.5 | 8 targets (all) | 🚫 Superseded by `run_overnight_production.py` |
| `run_generalist_warmup_sweep.py` | 15 seeds × 30 mut, pKd≥5.0 (lowered warm-up), Vina≤-8.0 | 8 targets (all) | 🚫 Warm-up experiment, superseded |
| `run_al_warmup_screen.py` | 50 seeds × 50 mut, pKd≥5.5 (warm-up), Vina≤-8.0, single target (6LU7) | 1 target | 🚫 AL warm-up sweep, superseded |
| `run_phase2_double_screen.py` | 839 seeds × 10 mut, pKd≥7.0 (strict), Vina≤-8.0 | 2 targets (6LU7, 5KIR) | 🚫 Phase 2 experiment, superseded |
| `run_natural_product_screen.py` | 30 seeds × 20 mut, pKd≥0.0 (bypassed!), Vina≤-7.5 | 2 targets (5KIR, 4EY7) | 🚫 Natural product only screen, superseded |

### 🔧 DIAGNOSTIC — Root-Level Scripts

| File | Purpose |
|---|---|
| `investigate.py` | Queries `drugbank.db` for docking score distributions and AL status. |
| `reproduce.py` | Large validation runner: verifies split disjointness, weight checksums, calibration. |
| `test_metalloprotein_vina.py` | Tests physical Vina docking on metalloprotein 5KIR with AutoDock4-Zn routing. |
| `scratch_db_check.py` | Minimal one-liner to peek at DB. |
| `setup_autodock_zn.py` | Helper to configure AutoDock4-Zn paths. |
| `temp_count_files.ps1` | PowerShell file counter. |

### 🔧 DATA PROCESSING — Root-Level Scripts

| File | Purpose |
|---|---|
| `extract_ayur_seeds.py` | Extracts Ayurvedic compounds from raw data into `ayur_phytochemical_inventory.json`. |
| `parse_coconut_bulk.py` | Parses COCONUT natural product database into the SQLite DB. |
| `batch_ingest_targets.py` | Ingests PDB target files into `drugbank.db` protein_embedding_cache. |
| `inventory_targets.py` | Lists ingested target PDB IDs. |
| `extract_data.py` | Generic data extraction helper. |
| `download_esm2.py` | Downloads ESM-2 model weights. |
| `populate_markdowns.py` | Generates the `files/*.md` report exports from DB queries. |
| `fix_markdowns.py` | Fixes formatting in generated markdown files. |
| `fine_tune_active.py` | Active learning fine-tuning entry point (trains EGNN on new verified hits). |
| `update_readme_telemetry.py` | Updates README with current DB statistics. |

### 🗄️ DATA — Root-Level Files

| File | What it is |
|---|---|
| `drugbank.db` | **Primary unified database** (1.08GB). Contains: DrugBank drugs/targets/interactions, Ayurvedic phytochemicals (737k), `discovery_ledger` (1,375 screened molecules), `synergy_pairs` (60), `protein_embedding_cache` (508 targets), `expanded_discovery_ledger` (1,500), competitive benchmarks (3,761). |
| `discovery_ledger.db` | ⚠️ **Empty ghost file** — tables were consolidated into `drugbank.db`. Safe to delete. |
| `ayur_phytochemical_inventory.json` | Primary Ayurvedic seed library (compounds + botanical metadata). |
| `pubchem_cache.json` | Small PubChem fetch cache. |
| `error_log.jsonl` | 70MB JSONL of all pipeline soft-fail errors across screening runs. |
| `affinity_gnn_trained.pt` | 🚫 **Duplicate** of `models_cache/affinity_gnn_trained.pt`. Stale root-level copy. |

### 📸 SNAPSHOT — Root-Level

| File | What it is |
|---|---|
| `full_tree_20260714.txt` | Full directory tree dump (5.2MB), today's date. |
| `ethnogen_tree_after_phase2.txt` | Directory tree after Phase 2 screening run. |
| `ethnogen_tree_verify_20261407.txt` | Another tree verification dump. |

### 📜 DOCS — Root-Level

| File | Status |
|---|---|
| `README.md` | Active project README. |
| `CHANGELOG.md` | Authoritative version history (V1.0 → V2.0 → V2.4). |
| `TIMELINE.md` | Chronological project timeline. |
| `INDEX.md` | Master documentation index / reading guide. |
| `DOCUMENT_MAP.md` | Visual graph of document relationships. |
| `PHASE_2_COMPLETION_REPORT.md` | Phase 2 run summary report. |
| `PRE_FIX_SNAPSHOT_STATUS.md` | Status report before the V2 hardening fixes. |
| `cross_reference_report.md` | Cross-reference of pipeline stages vs. code modules. |

---

## 📂 `src/` — Source Code

```
src/
├── ethnogen_nexus/     ✅ ACTIVE — The main Python package
├── data_migration/     🔧 DIAGNOSTIC/utility scripts for data migration
├── models/             🚫 LEGACY — V1 ligand-only GNN
└── pipeline/           🚫 LEGACY — V1 production sweep script
```

### ✅ `src/ethnogen_nexus/` — Active Package (V2.4)

| Module | Contents |
|---|---|
| `core/config.py` | All path constants (BASE_DIR, DB_PATH, VINA_BIN, etc.) |
| `core/device_config.py` | GPU/CPU device resolution |
| `core/target_ingestor.py` | Parses PDB files, extracts pocket anchors, writes to DB |
| `core/errors.py` | Structured error codes (SoftFailError, HardStopError) |
| `core/molecule_object.py` | MoleculeObject dataclass |
| `core/setup_vina.py` | Auto-downloads Vina binary if missing |
| `database/schema.sql` | SQLite schema (discovery_ledger, protein_embedding_cache, synergy_pairs) |
| `database/connection.py` | WAL-mode connection pool + serialized write worker |
| `database/migrate.py` | Schema migration runner |
| `models/stable_egnn.py` | ✅ **Production EGNN model** — StableEGNNLayer + DistanceMaskedAttention |
| `models/phytoformer.py` | ✅ **De novo molecule generator** — autoregressive SMILES transformer |
| `models/classifiers.py` | 2D safety classifiers (hERG, CYP, Serotonin) + `get_atom_features()` |
| `models/egnn.py` | 🚫 **Older EGNN** — simpler additive fusion, superseded by `stable_egnn.py` |
| `pipeline/stage_1_to_4_safety.py` | PAINS filter → QED → GAT hERG/CYP → ESOL |
| `pipeline/stage_3_herg_cyp.py` | GAT hERG/CYP standalone profiler |
| `pipeline/stage_4_5ht.py` | Serotonin receptor filter |
| `pipeline/stage_5_conformation.py` | ETKDG 3D conformer with pocket clash tolerance |
| `pipeline/stage_6_affinity.py` | StableEGNN pKd prediction + 3D pocket fetching |
| `pipeline/stage_7_vina.py` | AutoDock Vina subprocess + metalloprotein routing |
| `pipeline/stage_8_synthesis.py` | Retrosynthesis: FVS / MCTS / Heuristic templates |
| `pipeline/funnel.py` | Orchestrates S-1 → S-8 cascade |
| `pipeline/dataset_expansion.py` | Expands `discovery_ledger` → `expanded_discovery_ledger` |
| `splits/random.py` | Random 80/10/10 split |
| `splits/scaffold.py` | Bemis-Murcko scaffold split |
| `splits/protein.py` | Protein target held-out split |
| `splits/protein_scaffold.py` | ✅ Double held-out split (unseen targets + unseen scaffolds) |
| `synergy/engine.py` | Synergy scoring (RF model + pharmacokinetic enhancement) |
| `synergy/train_synergy.py` | Trains the RF synergy model |
| `training/train_egnn_v3.py` | ✅ Current EGNN training loop (PDBbind, WAL, 25 epochs) |
| `training/train_phytoformer.py` | PhytoFormer training script |
| `training/init_egnn.py` | Initializes fresh EGNN weights |
| `routing/synthesis.py` | Route synthesis planning |
| `api/server.py` | FastAPI server (REST endpoints for pipeline) |
| `batch_screen.py` | Batch screening entry point |
| `run_discovery.py` | Extended discovery run script (inside package) |

### 🚫 `src/models/` — Legacy (V1)

| File | What it is |
|---|---|
| `train_egnn.py` | V1 GNN: ligand-only, uses `EGConv`, no protein pocket, no batching |
| `dataset.py` | V1 dataset loader for synthetic Vina-scored data |

### 🚫 `src/pipeline/` — Legacy (V1)

| File | What it is |
|---|---|
| `run_production_sweep.py` | V1 pipeline sweep — no cascade stages, no conformer clash, no AL |

### 🔧 `src/data_migration/` — Utilities

| File | Purpose |
|---|---|
| `bootstrap_legacy_bridge.py` | Migrates old V1 DB data into new schema |
| `clean_target_docking.py` | Cleans up docking result artifacts |

---

## 📂 `experiments/` — Model Evaluation History

All experiments use the PDBbind v2020 refined set and the `StableEGNN` architecture with various splitting strategies.

| Folder | Split Type | Dataset Size | Notes |
|---|---|---|---|
| `exp01_stable_baseline/` | Random split | 204 complexes | 🧪 Tiny subset — used to validate architecture before scaling |
| `exp02_scaffold_split/` | Bemis-Murcko scaffold | 204 complexes | 🧪 Same small subset |
| `exp03_protein_split/` | Protein held-out | 1,500 complexes | 🧪 Larger; tests generalization to unseen proteins |
| `exp04_double_holdout/` | Double held-out (protein + scaffold) | 1,500 complexes | 🧪 Hardest split; EGNN r≈0.07 on test — confirmed representation collapse at this scale |
| `exp05_cross_attention/` | Double held-out (3 seeds) | 1,500 complexes | 🧪 Additive vs. Local Cross-Attention comparison |
| `exp06_mutagenesis/` | — | — | 🧪 Mutagenesis sensitivity analysis |
| `exp07_interpretability/` | — | — | 🧪 Attention weight interpretability |
| `PDBbind_DoubleHeldOut_V2/` | Double held-out | ~4,641 complexes | ✅ **Current best model.** Distance-masked fusion, r=0.50 on test. Checkpoint: `stable_egnn_v2_checkpoint.pt` |

> ⚠️ **Important:** `exp01–exp07` checkpoints are **superseded** by `PDBbind_DoubleHeldOut_V2`. The production model is `models_cache/stable_egnn_v2.pt`.

---

## 📂 `models_cache/` — Production Model Weights ✅

| File | What it is |
|---|---|
| `stable_egnn_v2.pt` | ✅ **Production EGNN** — used by `stage_6_affinity.py` in all screens |
| `phytoformer.pt` | ✅ **Production PhytoFormer** — generates de novo SMILES |
| `affinity_gnn_active_v1.pt` | 🚫 Old V1 GNN checkpoint (same architecture as `src/models/train_egnn.py`) |
| `affinity_gnn_trained.pt` | 🚫 Intermediate checkpoint, superseded by `stable_egnn_v2.pt` |
| `esm2_t6_8M_UR50D_quantized.onnx` | ESM-2 ONNX model (used for protein embeddings — may be vestigial in V2) |
| `rf_herg.joblib` | RF classifier for hERG S-3 |
| `rf_cyp_*.joblib` (×5) | RF classifiers for 5 CYP isoforms S-4 |
| `rf_5ht_*.joblib` (×4) | RF classifiers for 4 serotonin receptor subtypes S-4 |
| `rf_synergy.joblib` | RF synergy predictor for `synergy/engine.py` |

---

## 📂 `data/` — Datasets

| Folder | Contents |
|---|---|
| `pdbbind_v2020/` | ✅ Full PDBbind v2020 dataset (refined set + NL + PN + PP + other PL). ~5,316 complexes. Used for EGNN training. |
| `egnn_dataset/` | 🚫 V1 synthetic Vina-scored dataset used in `src/models/dataset.py` |
| `coconut/` | COCONUT natural product database (parsed form) |

---

## 📂 PDB Files at Root

These are the 8 target protein structures used in screening. They are the receptor files for AutoDock Vina.

| File | Target |
|---|---|
| `6LU7.pdb` | SARS-CoV-2 Main Protease |
| `5KIR.pdb` | COX-2 (metalloprotein → AutoDock4-Zn) |
| `1hsg.pdb` | HIV-II Protease |
| `4EY7.pdb` | Acetylcholinesterase |
| `5i6x.pdb` | Serotonin Transporter |
| `5IRZ.pdb` | TRPV1 |
| `6E3Y.pdb` | CGRP Receptor |
| `6X3S.pdb` | GABAA Receptor |

**AlphaFold predicted structures (not used in screening):**

`ADA1B_HUMAN.pdb`, `AOFB_HUMAN.pdb`, `CAH6_HUMAN.pdb`, `CNR1_HUMAN.pdb`, `CXCR1_HUMAN.pdb`, `IL2_HUMAN.pdb`, `NCK1_HUMAN.pdb`, `SIR1_HUMAN.pdb`, `TRFM_HUMAN.pdb`, `VKOR1_HUMAN.pdb`

---

## 📂 `checkpoints/` — Screening Run Checkpoints ✅

Progress files for `run_production_screen.py` (per-seed resumability).

| File | Meaning |
|---|---|
| `6LU7_checkpoint.json` | Tracks completed seeds for 6LU7 run (18 bytes = nearly empty) |
| `1HSG_checkpoint.json` | 1HSG completed seeds |
| `5KIR_checkpoint.json` | 5KIR completed seeds |
| `4EY7_checkpoint.json` | 4EY7 completed seeds (partial) |
| `master_production_checkpoint.json` | Records fully finished targets: `["5KIR","1HSG","6LU7"]` — **3 of 8 targets completed** |

---

## 📂 `cleaned_targets/` — Preprocessed PDB Files 🗄️

Pre-stripped PDB files (HETATM/water removed) for Vina docking. Created by `target_ingestor.py`.

---

## 📂 `embeddings_cache/` / `protein_embedding_cache/` 🗄️

Local `.pt` tensor files for cached ESM-2 protein embeddings. Metadata tracked in `drugbank.db/protein_embedding_cache`.

---

## 📂 `files/` — Exported Reports 📜

Markdown exports generated by `populate_markdowns.py` from DB queries.

| File | Contents |
|---|---|
| `Discovery_Ledger.md` | Full 1,375-row discovery ledger export |
| `Docking_Results.md` | Docking scores summary |
| `Active_Learning_Log.md` | AL status tracking |
| `Synergy_Results.md` | 60 synergy pairs |
| `Final_Lead_Report.md` | Top lead candidates |
| `Retrosynthesis_Report.md` | Synthesis route summaries |
| `Database_Export.md` | DB schema snapshot |
| `Training_Logs.md` | Training run logs |

---

## 📂 `docs/` — Documentation 📜

| Folder | Contents |
|---|---|
| `srs/` | System Requirements Specification v2.1 (authoritative) |
| `architecture/` | Pipeline architecture diagrams |
| `experiments/` | Experiment conclusions |
| `validation/` | Validation plans and results |
| `audits/` | Red team audit, forensic appendix, data bias analysis |
| `history/` | Rebuild chronicles, training report, intervention log |
| `hackathon/` | Slide decks and brochure submissions |
| `references/` | Agent execution guidelines, salvage notes |
| `archive/` | Superseded V1 reports |

---

## 📂 `pre_fix_snapshot/` — Full V1 Workspace Snapshot 📸

A **complete frozen copy** of the workspace before the V2 hardening fixes. Contains all V1 scripts, old DB, old docs, etc. This is an archive — should be moved to `docs/archive/` or zipped.

## 📂 `post_fix_validation/` — V2 Verification Reports 📜

| File | Contents |
|---|---|
| `SESSION_2_VERIFICATION_REPORT.md` | Verification proof that Stage 5 (conformer clash) and Stage 8 (retrosynthesis) bugs were fixed |
| `README.md` | Describes the post-fix validation scope |

---

## 📂 `logs/` — Production Run Logs 🗄️

| File | Contents |
|---|---|
| `production_run_overnight.log` | 5.3MB log from the overnight production run |
| `production_run_partial.log` | 3.3MB log from an earlier partial run |

---

## ⚠️ Key Issues Discovered

1. **427 molecules with exact `-8.0` docking score** — All are `target=5KIR`, `binary=autodock4_zn`. This is a **mock fallback** from `stage_7_vina.py` line 159-161: when AutoDock4-Zn binary is missing, it returns `-8.0` and marks `al_status='VERIFIED_NATURAL'`. **These are NOT real docking results.**

2. **`discovery_ledger.db` is empty** — All ledger data is in `drugbank.db`. The separate file is a ghost.

3. **3 of 8 overnight targets completed** — `master_production_checkpoint.json` shows `["5KIR","1HSG","6LU7"]` done. 4EY7, 5I6X, 5IRZ, 6E3Y, 6X3S still pending.

4. **The 5 `run_*.py` scripts at root** — all near-duplicates with stale docstrings. Only `run_production_screen.py` + `run_overnight_production.py` are needed.

5. **`affinity_gnn_trained.pt` in root** — duplicate of `models_cache/affinity_gnn_trained.pt`, safe to delete.

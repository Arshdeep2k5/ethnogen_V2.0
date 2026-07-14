---
title: "EthnoGen Forensic Inventory Audit"
status: "Historical"
version: "1.1"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: "2026-07-05"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["forensics", "inventories", "faked-metrics"]
---

# EthnoGen V2 — Complete Forensic Inventory Report

**Generated:** 2026-07-08T16:33 IST
**Methodology:** Direct file reads, SQLite queries, PyTorch tensor inspection, source code tracing
**Scope:** D:\Ethnogen_V2 (all non-.git files)

---

## PART 1 — Repository Inventory

### 1.1 PDB Structures

| Name | Location | Size (KB) | Purpose | Referenced By | Actually Used? |
|------|----------|-----------|---------|---------------|----------------|
| `1hsg.pdb` | root | 166.2 | HIV-1 Protease (raw, RCSB) | `batch_ingest_targets.py:15` | YES |
| `4EY7.pdb` | root | 776 | Acetylcholinesterase (raw) | `batch_ingest_targets.py:16` | YES |
| `5i6x.pdb` | root | 1280.8 | Serotonin Transporter (raw) | `batch_ingest_targets.py:17` | YES |
| `5IRZ.pdb` | root | 1338.6 | TRPV1 (raw) | `batch_ingest_targets.py:18` | YES |
| `5KIR.pdb` | root | 2239.7 | COX-2 (raw) | `batch_ingest_targets.py:14` | YES |
| `6E3Y.pdb` | root | 832.8 | CGRP Receptor (raw) | `batch_ingest_targets.py:19` | YES |
| `6LU7.pdb` | root | 236.4 | SARS-CoV-2 Mpro (raw) | `batch_ingest_targets.py:13` | YES |
| `6X3S.pdb` | root | 1556 | GABAA Receptor (raw) | `batch_ingest_targets.py:20` | YES |
| `ADA1B_HUMAN.pdb` | root | 327.6 | Adrenergic receptor alpha1B (AlphaFold) | none | **NO — orphan** |
| `AOFB_HUMAN.pdb` | root | 338.2 | Monoamine oxidase B (AlphaFold) | none | **NO — orphan** |
| `CAH6_HUMAN.pdb` | root | 206 | Carbonic anhydrase 6 (AlphaFold) | none | **NO — orphan** |
| `CNR1_HUMAN.pdb` | root | 304 | Cannabinoid receptor 1 (AlphaFold) | none | **NO — orphan** |
| `CXCR1_HUMAN.pdb` | root | 230.4 | CXCR1 (AlphaFold) | none | **NO — orphan** |
| `IL2_HUMAN.pdb` | root | 103.5 | Interleukin-2 (AlphaFold) | none | **NO — orphan** |
| `NCK1_HUMAN.pdb` | root | 248 | NCK1 (AlphaFold) | none | **NO — orphan** |
| `SIR1_HUMAN.pdb` | root | 467.6 | Sirtuin-1 (AlphaFold) | none | **NO — orphan** |
| `TRFM_HUMAN.pdb` | root | 459.4 | Serotransferrin (AlphaFold) | none | **NO — orphan** |
| `VKOR1_HUMAN.pdb` | root | 107.7 | VKOR1 (AlphaFold) | none | **NO — orphan** |
| `cleaned_targets/1hsg_clean.pdb` | cleaned_targets/ | 60.7 | Sanitized 1HSG | `target_ingestor.py` | YES |
| `cleaned_targets/4ey7_clean.pdb` | cleaned_targets/ | 330.8 | Sanitized 4EY7 | `target_ingestor.py` | YES |
| `cleaned_targets/5i6x_clean.pdb` | cleaned_targets/ | 338.1 | Sanitized 5I6X | `target_ingestor.py` | YES |
| `cleaned_targets/5irz_clean.pdb` | cleaned_targets/ | 236.4 | Sanitized 5IRZ | `target_ingestor.py` | YES |
| `cleaned_targets/5kir_clean.pdb` | cleaned_targets/ | 710.2 | Sanitized 5KIR | `target_ingestor.py` | YES |
| `cleaned_targets/6e3y_clean.pdb` | cleaned_targets/ | 126.5 | Sanitized 6E3Y | `target_ingestor.py` | YES |
| `cleaned_targets/6lu7_clean.pdb` | cleaned_targets/ | 189.6 | Sanitized 6LU7 | `target_ingestor.py` | YES |
| `cleaned_targets/6x3s_clean.pdb` | cleaned_targets/ | 218.9 | Sanitized 6X3S | `target_ingestor.py` | YES |

> **Note:** All root PDB files are duplicated identically in `pre_fix_snapshot/`. Those copies are snapshot-only and are not referenced.

### 1.2 FASTA Sequences

**No standalone FASTA files exist anywhere in the repository.** Protein sequences are stored exclusively as the `fasta_sequence` TEXT column inside `drugbank.db → protein_embedding_cache`.

### 1.3 SQLite Databases

| Name | Location | Size | Actually Used? |
|------|----------|------|----------------|
| `drugbank.db` | root | 1,037 MB | YES — central database; contains all production tables |
| `discovery_ledger.db` | root | 0 bytes | **NO — empty placeholder, zero tables** |

> **Critical Finding:** The standalone `discovery_ledger.db` is an empty zero-byte placeholder. The real `discovery_ledger` table lives inside `drugbank.db`.

### 1.4 Embeddings

| Cache Directory | File Count | Tensor Shape | Purpose | Used? |
|----------------|-----------|-------------|---------|-------|
| `protein_embedding_cache/` | 8 | [L, 320] per target | ESM-2 embeddings for canonical PDB targets | YES |
| `embeddings_cache/` | 506 (6 named + 500 EXP###) | [L, 320] | Experiment-level embedding cache | UNKNOWN for EXP###; YES for 6 named |

### 1.5 Checkpoints and Model Files

| Name | Location | Created By | Read By | Used? |
|------|----------|-----------|---------|-------|
| `affinity_gnn_trained.pt` | root (481 KB) | `fine_tune_active.py:133` | `stage_6_affinity.py:84`, `funnel.py:214` | YES |
| `results/checkpoints/StableEGNN_Additive_checkpoint.pt` | results/ (519 KB) | `reproduce.py:340` | reproduce.py eval | YES |
| `results/checkpoints/StableEGNN_CrossAttention_checkpoint.pt` | results/ (715 KB) | `reproduce.py:341` | reproduce.py eval | YES |
| `models_cache/rf_herg.joblib` | models_cache/ | `stage_3_herg_cyp.py:91` | `stage_3_herg_cyp.py:132` | YES |
| `models_cache/rf_cyp_*.joblib x5` | models_cache/ | `stage_3_herg_cyp.py:110` | `stage_3_herg_cyp.py:177` | YES |
| `models_cache/esm2_t6_8M_UR50D_quantized.onnx` | models_cache/ | `download_esm2.py` | `target_ingestor.py:218` | YES — critical |
| `D:\EthnoGen\gat_cyp_finetuned.pt` | External PoC | Old PoC | `stage_1_to_4_safety.py:54` | **BROKEN — external path** |
| `D:\EthnoGen\gat_ethnogen_final.pt` | External PoC | Old PoC | `stage_1_to_4_safety.py:55` | **BROKEN — external path** |
| `checkpoints/1HSG_checkpoint.json` | checkpoints/ (10.9 KB) | production screen | production scripts | YES |
| `checkpoints/4EY7_checkpoint.json` | checkpoints/ (1.9 KB) | production screen | — | EXCLUDED from master |
| `checkpoints/5KIR_checkpoint.json` | checkpoints/ (10.9 KB) | production screen | production scripts | YES |
| `checkpoints/6LU7_checkpoint.json` | checkpoints/ (1.9 KB) | production screen | production scripts | YES |
| `checkpoints/master_production_checkpoint.json` | checkpoints/ (36 B) | orchestrator | production scripts | YES — `["5KIR","1HSG","6LU7"]` |

### 1.6 CSV Datasets and Outputs

| Name | Location | Rows | Purpose | Used? |
|------|----------|------|---------|-------|
| `residual_scatter_data.csv` | validation/tables/ | 1,369 | Full pKd scatter | YES (validation) |
| `fold_by_fold_metrics.csv` | validation/tables/ | 12 | Cross-fold metrics | YES (validation) |
| `funnel_attrition.csv` | validation/tables/ | 11 | Stage attrition | YES (validation) |
| `alanine_scan_raw_values.csv` | results/data_dumps/ | 314 | Alanine scan | YES (reproduce.py) |
| `StableEGNN_*_raw_test_predictions.csv` | results/data_dumps/ | 12 each | Test predictions | YES (reproduce.py) |
| All 26 CSVs in `pre_fix_validation/tables/` | pre_fix_validation/ | — | Stale snapshots | **NO — explicitly marked invalid** |

### 1.7 Other Biological Data Assets

| Name | Location | Size | Content | Used? |
|------|----------|------|---------|-------|
| `ayur_phytochemical_inventory.json` | root | 171 KB | Ayurvedic seed inventory | YES — pipeline source |
| `src/ethnogen_nexus/data/coconut_phytochemical_inventory.json` | src/ | 2,984 KB | COCONUT library | YES — screening source |
| `pubchem_cache.json` | root | 18.7 KB | PubChem property cache | YES — extract_ayur_seeds.py |
| `error_log.jsonl` | root | 66.5 MB | Production runtime errors | NO (audit only) |

---

## PART 2 — Target Inventory

| Target | Protein | PDB? | Clean PDB? | Embedding (file)? | Embedding (DB)? | In discovery_ledger? | In expanded_ledger? | In Checkpoints? | In reproduce.py? |
|--------|---------|------|-----------|------------------|----------------|---------------------|--------------------|-----------------|--------------------|
| **6LU7** | SARS-CoV-2 Mpro | YES | YES | YES [306,320] | YES | YES | NO | YES (100 cpds) | YES |
| **5KIR** | COX-2 | YES | YES | YES [551,320] | YES | YES | NO | YES (250 cpds) | YES |
| **4EY7** | AChE | YES | YES | YES [530,320] | YES | YES | NO | YES (excl.) | YES |
| **1HSG** | HIV-1 Protease | YES | YES | YES [99,320] | YES | NO | NO | YES (250 cpds) | YES |
| **5I6X** | SERT | YES | YES | YES [544,320] | YES | NO | NO | NO | YES |
| **5IRZ** | TRPV1 | YES | YES | prot_cache only [394,320] | YES | NO | NO | NO | YES |
| **6E3Y** | CGRP Receptor | YES | YES | prot_cache only [188,320] | YES | NO | NO | NO | YES |
| **6X3S** | GABAA | YES | YES | YES [334,320] | YES | NO | NO | NO | YES |
| **EXP000-499** | 500 synthetic | NO | NO | YES (all 500) | YES (508 rows) | NO | YES (100 unique) | NO | NO |
| **ADA1B_HUMAN** | Adreno-alpha1B | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **AOFB_HUMAN** | MAO-B | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **CAH6_HUMAN** | CA-6 | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **CNR1_HUMAN** | CB1R | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **CXCR1_HUMAN** | CXCR1 | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **IL2_HUMAN** | IL-2 | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **NCK1_HUMAN** | NCK1 | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **SIR1_HUMAN** | SIRT1 | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **TRFM_HUMAN** | Transferrin | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |
| **VKOR1_HUMAN** | VKOR1 | YES (AlphaFold) | NO | NO | NO | NO | NO | NO | NO |

**Summary:** 27 unique biological entities identified. Only 3 have full pipeline representation (PDB + embedding + ligand data + training). 10 AlphaFold files are complete orphans. 500 EXP targets have embeddings only.

---

## PART 3 — Database Audit

### 3.1 discovery_ledger.db

- **Size:** 0 bytes (zero-byte file)
- **Tables:** NONE
- **Status:** EMPTY SHELL. This file name exists on disk but contains no SQLite data whatsoever. Evidence: `sqlite3.connect()` returns `Tables: []`.

### 3.2 drugbank.db (1,037 MB) — 27 Tables

#### Drug Knowledge Tables
| Table | Rows | Notes |
|-------|------|-------|
| `drugs` | 19,842 | Full DrugBank records |
| `interactions` | 2,911,156 | Drug-drug interactions |
| `targets` | 24,244 | Drug-target links with UniProt IDs |
| `enzymes` | 9,848 | CYP/enzyme inhibition |
| `pathways` | 205,292 | SMPDB pathway links |
| `food_interactions` | 2,552 | Food-drug interactions |

#### Ayurveda Tables
| Table | Rows | Notes |
|-------|------|-------|
| `ayur_herbs` | 2,321 | Herb catalog with Sanskrit/Latin/regional names, AYUSH codes |
| `ayur_phytochemicals` | **737,140** | Compound-per-herb with SMILES, InChI, logP — NEVER SCREENED |
| `ayur_formulations` | **0** | EMPTY |
| `ayur_formulation_herbs` | **0** | EMPTY |
| `ayur_dosha_profiles` | 7 | Minimal |
| `ayur_diseases` | **0** | EMPTY |
| `ayur_seasons` | 6 | Ritucharya seasons |
| `ayur_evidence` | 2 | Only 2 evidence records |
| `ayur_herb_drug_interactions` | 8 | Only 8 records |
| `ayur_herb_herb_interactions` | **0** | EMPTY |
| `ayur_contraindications` | **0** | EMPTY |

#### Pipeline Operational Tables
| Table | Rows | Key Columns | Notes |
|-------|------|-------------|-------|
| `discovery_ledger` | **1,369** | molecule_id, canonical_smiles, target_pdb_id, predicted_pkd, vina_docking_score, al_status, al_trained | Primary pipeline output |
| `expanded_discovery_ledger` | **1,500** | canonical_smiles, target_pdb_id, vina_docking_score | Training source for reproduce.py |
| `protein_embedding_cache` | **508** | pdb_id, fasta_sequence, esm2_model_used, embedding_dim, cache_file_path | Embedding metadata for all 8 + 500 EXP targets |
| `synergy_pairs` | **36** | active_lead_id, adjuvant_name, synergy_score | Entourage synergy candidates |
| `shard_lookup_registry` | **5,000** | canonical_smiles, shard_id, internal_index | Compound sharding registry |
| `symptom_target_map` | **11,745** | symptom, target_protein_uniprot, target_name | Ethnobotanical indication-to-target map |
| `competitive_benchmarks` | **3,761** | symptom, approved_drug_name, ttd_drug_id | TTD comparators |
| `gnn_predictions` | **0** | phyto_id, drug_id, probability | EMPTY — GNN never ran |
| `pgx_alleles` | 4 | gene_name, allele_name | Minimal PGx data |

#### discovery_ledger Detailed Metrics
| Metric | Value |
|--------|-------|
| Total rows | 1,369 |
| Unique molecule_id | 1,369 (no duplicates) |
| Unique canonical_smiles | 1,287 (82 collisions) |
| Unique target_pdb_id | **3** (4EY7, 5KIR, 6LU7) |
| al_trained = 0 | **1,369 — ALL rows** |
| al_trained = 1 | **0** |
| pKd range | -0.22 to 7.85 (mean 1.08) |
| Vina score range | -10.27 to -3.16 (mean -6.34 kcal/mol) |
| QED range | 0.0 to 0.927 (mean 0.621) |
| Synthesis SUCCESS rows | Majority |

> **Critical:** al_trained = 0 for every single row. No molecule has ever been formally flagged as used in fine-tuning.

#### expanded_discovery_ledger Metrics
| Metric | Value |
|--------|-------|
| Total rows | 1,500 |
| Unique canonical_smiles | 890 |
| Unique target_pdb_id | **100 EXP-coded synthetic targets** |
| Vina score range | -11.99 to -4.01 (mean -7.91) |

This table is the **actual training source for reproduce.py** via `load_and_preprocess_dataset(use_expanded=True)`. Its targets are EXP-coded synthetic identifiers, not real PDB IDs.

---

## PART 4 — Embedding Audit

### 4.1 protein_embedding_cache/ (8 files — canonical targets)

| PDB ID | File | Tensor Shape | ESM-2 Model | Present? | Referenced? |
|--------|------|-------------|------------|---------|------------|
| 1HSG | `1HSG.pt` | [99, 320] | 8M (320-dim) | YES | YES |
| 4EY7 | `4EY7.pt` | [530, 320] | 8M | YES | YES |
| 5I6X | `5I6X.pt` | [544, 320] | 8M | YES | YES |
| 5IRZ | `5IRZ.pt` | [394, 320] | 8M | YES | YES |
| 5KIR | `5KIR.pt` | [551, 320] | 8M | YES | YES |
| 6E3Y | `6E3Y.pt` | [188, 320] | 8M | YES | YES |
| 6LU7 | `6LU7.pt` | [306, 320] | 8M | YES | YES |
| 6X3S | `6X3S.pt` | [334, 320] | 8M | YES | YES |

All 8 canonical targets have valid 320-dimensional ESM-2 embeddings. No missing embeddings for registered targets.

### 4.2 embeddings_cache/ (506 files)

| Category | Count | Notes |
|----------|-------|-------|
| Named PDB IDs (1HSG, 4EY7, 5I6X, 5KIR, 6LU7, 6X3S) | 6 | Same shapes as protein_embedding_cache; **5IRZ and 6E3Y absent** |
| EXP000–EXP499 | 500 | Synthetic experiment targets, shapes vary per sequence length |

**Orphan EXP Embeddings:** All 500 EXP### files exist and have protein_embedding_cache DB records, but:
- No PDB source files exist for any EXP### target
- Only 100 of 500 appear in expanded_discovery_ledger per run
- 400 embeddings are never referenced in any training run

**Missing Embeddings:**
- 5IRZ and 6E3Y absent from embeddings_cache (only in protein_embedding_cache/)
- All 10 _HUMAN AlphaFold targets have no embeddings anywhere

**Stale Embeddings:** UNKNOWN — no modification timestamps are stored inside the .pt files.

---

## PART 5 — Dataset Audit

### Primary Dataset (discovery_ledger)
| Metric | Value |
|--------|-------|
| Total complexes | 1,369 |
| Unique ligands (SMILES) | 1,287 |
| Duplicate SMILES | 82 |
| Unique proteins | **3** (4EY7, 5KIR, 6LU7) |
| Affinity label | Vina score → pKd (via /1.36 or /1.37 — inconsistent) |
| Scaffolds | 1,369 reported (anomaly — likely computation error) |

### Extended Dataset (expanded_discovery_ledger)
| Metric | Value |
|--------|-------|
| Total complexes | 1,500 |
| Unique SMILES | 890 |
| Unique proteins | 100 EXP synthetic targets |
| Missing metadata | botanical source, seed name, al_status |

### Dead Datasets
- `data/egnn_dataset/processed/` — directory exists, zero files
- `gnn_predictions` table — 0 rows
- `ayur_formulations`, `ayur_diseases`, `ayur_herb_herb_interactions`, `ayur_contraindications` — all empty

---

## PART 6 — Pipeline Trace

```
[1] PDB SOURCE
    e.g. 6LU7.pdb (root, 236.4 KB)
        -> batch_ingest_targets.py -> target_ingestor.ingest_target()

[2] STRUCTURE CLEANING
    cleaned_targets/6lu7_clean.pdb (chain A isolated, waters stripped)
        -> ESM-2 ONNX inference (models_cache/esm2_t6_8M_UR50D_quantized.onnx)

[3] PROTEIN EMBEDDING
    protein_embedding_cache/6LU7.pt [306, 320]
    drugbank.db -> protein_embedding_cache (1 row added)
        -> run_production_screen.py / run_al_warmup_screen.py

[4] LIGAND GENERATION
    ayur_phytochemical_inventory.json -> 432 Ayurvedic seeds
    -> extract_ayur_seeds.py -> 11,505 starting SMILES
    -> dataset_expansion.py -> compound generation

[5] CASCADE FUNNEL (CascadingFunnel / funnel.py)
    S-1: ADMET GAT safety  [BROKEN: loads D:\EthnoGen\ — silent PASS-ALL if absent]
    S-2: Lipinski + QED filter
    S-3: hERG/CYP RF classifiers (rf_herg.joblib, rf_cyp_*.joblib)
    S-4: 5-HT serotonin gate
    S-5: ETKDG conformation
    S-6: EGNN affinity prediction (affinity_gnn_trained.pt) [MOCKED in funnel.py]
    S-7: AutoDock Vina docking (bin/vina.exe) [real docking]
    S-8: Synthesis routing
        -> Survivors written to drugbank.db -> discovery_ledger

[6] DATABASE WRITE
    drugbank.db -> discovery_ledger (1,369 rows; only 3 targets covered)

[7] ACTIVE LEARNING FINE-TUNE (fine_tune_active.py)
    SELECT WHERE al_status='VERIFIED'
    -> 40 epochs, Adam lr=1e-4, MSELoss
    -> SAVE affinity_gnn_trained.pt [OK]
    -> al_trained column NOT updated [BUG]

[8] EVALUATION (reproduce.py)
    load_and_preprocess_dataset(use_expanded=True)
    -> expanded_discovery_ledger (1,500 rows, 100 EXP targets)
    -> StableEGNN Additive + CrossAttention, 25 epochs
    -> SAVE results/checkpoints/*.pt
    -> EXPORT results/data_dumps/*.csv
```

### Target Disappearance Map

| Target | Last Stage Reached | Evidence |
|--------|-------------------|---------|
| 6LU7 | Stage 8 (discovery_ledger) | 3 unique target_pdb_id in DB |
| 5KIR | Stage 8 (discovery_ledger) | Same |
| 4EY7 | Stage 8 (excluded from production) | BUG-03 contamination |
| 1HSG | Stage 3 (embedding only) | protein_embedding_cache row; zero discovery_ledger rows |
| 5I6X | Stage 3 (embedding only) | Same |
| 5IRZ | Stage 3 (embedding only) | Same |
| 6E3Y | Stage 3 (embedding only) | Same |
| 6X3S | Stage 3 (embedding only) | Same |
| All _HUMAN | Stage 0 (downloaded) | PDB file only, never ingested |

---

## PART 7 — Experiment Coverage

### reproduce.py Experiments

| Experiment | Split | Models | Checkpoint | Status |
|-----------|-------|--------|-----------|--------|
| exp01_stable_baseline | Random | 7 | 731 KB max | COMPLETE |
| exp02_scaffold_split | Scaffold | 7 | 731 KB max | COMPLETE |
| exp03_protein_split | Protein | 7 | 731 KB max | COMPLETE |
| exp04_double_holdout | Protein+Scaffold | 7 | 731 KB max | COMPLETE |
| exp05_cross_attention | CrossAttn only | 2 | 731 KB | COMPLETE |
| exp06_mutagenesis | — | **0** | None | **INCOMPLETE** |
| exp07_interpretability | — | **0** | None | **INCOMPLETE** |

All 5 completed experiments used `expanded_discovery_ledger` (100 EXP synthetic targets). No experiment used real PDB target IDs directly.

### Production Screens

| Target | Log Evidence | Checkpoint | Status |
|--------|-------------|-----------|--------|
| 6LU7 | production_run_overnight.log (5 MB) | 6LU7_checkpoint.json | COMPLETE |
| 5KIR | Same | 5KIR_checkpoint.json | COMPLETE |
| 1HSG | Same | 1HSG_checkpoint.json | COMPLETE |
| 4EY7 | Partial run log | 4EY7_checkpoint.json | EXCLUDED (BUG-03) |
| 5IRZ | None | None | NEVER RUN |
| 6E3Y | None | None | NEVER RUN |
| 5I6X | None | None | NEVER RUN |
| 6X3S | None | None | NEVER RUN |

---

## PART 8 — Missing Assets

### 8.1 Orphan PDB Files (Downloaded, Never Used)

`ADA1B_HUMAN.pdb`, `AOFB_HUMAN.pdb`, `CAH6_HUMAN.pdb`, `CNR1_HUMAN.pdb`,
`CXCR1_HUMAN.pdb`, `IL2_HUMAN.pdb`, `NCK1_HUMAN.pdb`, `SIR1_HUMAN.pdb`,
`TRFM_HUMAN.pdb`, `VKOR1_HUMAN.pdb`

All 10: downloaded, not ingested, no embedding, no DB registration, referenced by no script.

### 8.2 Missing Embeddings

| Target | Missing From | Present In |
|--------|-------------|-----------|
| 5IRZ | embeddings_cache/ | protein_embedding_cache/ only |
| 6E3Y | embeddings_cache/ | protein_embedding_cache/ only |
| All _HUMAN targets | Both caches | Nowhere |

### 8.3 Targets With Structure But No Ligand Data

**1HSG, 5I6X, 5IRZ, 6E3Y, 6X3S** — all have PDB + cleaned structure + embedding, but zero rows in discovery_ledger.

### 8.4 Dead/Stale Files

| File | Status |
|------|--------|
| `discovery_ledger.db` (root) | Empty placeholder — remove or populate |
| `pre_fix_validation/tables/` (all 26 CSVs) | SALVAGE_NOTES.md: explicitly invalid |
| `pre_fix_snapshot/` (entire directory) | Pre-fix snapshot — superseded |
| `D:\EthnoGen\gat_cyp_finetuned.pt` | Hardcoded broken path in stage_1_to_4_safety.py:54 |
| `D:\EthnoGen\gat_ethnogen_final.pt` | Hardcoded broken path in stage_1_to_4_safety.py:55 |
| `train_egnn.py` training weights | Never saved — no torch.save() call exists |
| `data/egnn_dataset/processed/` | Empty directory — PyG cache never populated |
| `gnn_predictions` table | 0 rows — GNN has never predicted or stored results |
| 400 of 500 EXP embeddings | Generated but not sampled in any training run |

---

## PART 9 — Final Assessment

### Q1: How many biological targets does EthnoGen actually contain?

**27 unique entities** across all repository assets:
- 8 canonical RCSB PDB targets with structures + embeddings
- 10 AlphaFold structure downloads (orphaned)
- 500 EXP synthetic targets (embeddings only, no PDB files)
- Remainder (symptom_target_map) are metadata annotations only

### Q2: How many are actually used for training?

**2–3 real targets** contribute data to any training:
- `6LU7`, `5KIR`, `4EY7` → discovery_ledger (1,369 complexes)
- Production pipeline uses `5KIR`, `1HSG`, `6LU7` (4EY7 excluded post BUG-03)
- reproduce.py trains against 100 EXP synthetic phantom targets, not real biology

### Q3: What percentage of available biological data reaches the model?

| Category | Available | Reaching Model | Pct |
|----------|-----------|----------------|-----|
| Canonical PDB targets | 8 | 2–3 | 25–37% |
| AlphaFold targets | 10 | 0 | 0% |
| EXP synthetic targets | 500 | 100 (per run) | 20% |
| Ayurvedic phytochemicals (DB) | 737,140 | 11,505 screened | 1.6% |
| Passing the funnel | 11,505 | 1,369 | 12% of screened |

**Overall: less than 0.2% of available phytochemical data, 25–37% of structural data.**

### Q4: What is preventing the remaining targets from being used?

1. **10 AlphaFold targets** never passed through `batch_ingest_targets.py` — no cleaning, no embedding, no registration.
2. **5 ingested targets with no ligand data** (1HSG, 5I6X, 5IRZ, 6E3Y, 6X3S) — structure+embedding exist but no production screen was ever run against them.
3. **Broken GAT safety models** — `stage_1_to_4_safety.py:54-55` hard-codes `D:\EthnoGen\` paths; if absent, S-1 silently passes all molecules.
4. **Empty discovery_ledger.db** — may confuse scripts that open it by name.
5. **al_trained governance gap** — `fine_tune_active.py` never sets `al_trained=1`, making active learning iteration impossible.
6. **737,140 Ayurvedic phytochemicals unscreened** — only the 11,505-compound JSON inventory ever entered the funnel.

### Q5: What should be done next?

**Immediate:**
1. Add all 10 `_HUMAN` PDB files to `batch_ingest_targets.py` and run it.
2. Run `run_production_screen.py` for all 8 canonical targets (not just 3).
3. Fix `stage_1_to_4_safety.py:54-55` — replace `D:\EthnoGen\` with `models_cache/` relative path.
4. Fix `fine_tune_active.py` to `UPDATE discovery_ledger SET al_trained=1 WHERE ...` after training.
5. Delete or replace the empty `discovery_ledger.db`.

**Medium-term:**
6. Screen `ayur_phytochemicals` table (737,140 rows) against at least the 8 canonical targets.
7. Add CXCR1, SIR1, VKOR1, CNR1 to production screens — all have AlphaFold structures and appear in symptom_target_map.

**Long-term:**
8. Fix pKd constant inconsistency (use `/1.36` everywhere).
9. Replace Vina→pKd circular training signal with experimental Ki/Kd from ChEMBL.
10. Implement proper al_trained tracking to enable true active learning iteration.

---

## Appendix: Evidence Index

| Claim | Source |
|-------|--------|
| discovery_ledger.db empty | `sqlite3.connect()` → `Tables: []` |
| 27 tables in drugbank.db | `python scratch/query_dbs.py` output |
| Only 3 unique targets in discovery_ledger | `data audit results.md` + direct DB query |
| al_trained = 0 for all 1,369 rows | DB audit task-76 log |
| 10 AlphaFold orphans | `Get-ChildItem` listing; grep confirms zero references in any .py |
| EXP000 shape [551,320] | `scratch/inspect_embeddings.py` output |
| master_production excludes 4EY7 | `checkpoints/master_production_checkpoint.json` = `["5KIR","1HSG","6LU7"]` |
| GAT broken paths | `src/ethnogen_nexus/pipeline/stage_1_to_4_safety.py` lines 54–55 |
| train_egnn.py discards weights | Source code review — no `torch.save()` call |
| reproduce.py uses expanded_discovery_ledger | `reproduce.py:155` |
| 737,140 ayur_phytochemicals | DB audit output: `ayur_phytochemicals Rows: 737140` |
| data/egnn_dataset/processed/ empty | Dataset subagent: `contain zero files` |
| Test set = 12 rows | `StableEGNN_*_raw_test_predictions.csv` |
| 500 EXP embeddings, 506 total | `Get-ChildItem` + count |
| protein_embedding_cache = 508 rows in DB | DB audit task-76 |

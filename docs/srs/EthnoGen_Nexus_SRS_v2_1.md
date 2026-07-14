---
title: "EthnoGen Nexus System Requirements Specification v2.1"
status: "Canonical"
version: "2.1"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: "v1.0 System Specification"
superseded_by: null
depends_on: "docs/architecture/PROJECT_ARCHITECTURE.md"
tags: ["srs", "requirements", "architecture"]
---

# ETHNOGEN_NEXUS
## Software Requirements Specification
### v2.1 — Reconciliation & Architecture Freeze

**Supersedes:** SRS v2.0 (May 20 2026) + Red Team Analysis  
**Published:** May 21, 2026  
**Status:** 🔒 FROZEN — Implementation-Ready

> ⚠️ **THIS DOCUMENT SUPERSEDES ALL PRIOR SRS VERSIONS AND RED TEAM NOTES.**

---

## Table of Contents

1. [Change Register — v2.0 → v2.1](#0-change-register)
2. [Revised Master Pipeline Architecture](#1-pipeline-architecture)
3. [Amended Functional Requirements](#2-amended-frs)
4. [Section 10 — Database Schema Contract](#3-database-schema)
5. [Section 12 — Deployment Environment Architecture](#4-deployment-environments)
6. [Section 11 — Error Handling & Graceful Degradation Protocol](#5-error-handling)
7. [Final Architecture Sign-Off](#6-sign-off)

---

## 0. Change Register — v2.0 → v2.1

This section formally records every amendment made to the original frozen SRS v2.0. All changes originate from the 10-Iteration Red Team Architectural Stress Test. Each item below carries a traceability reference to the original FR or NFR it amends, the Red Team iteration that triggered the change, and the resolution.

| Change ID | Amends | Red Team Ref | Severity | Summary |
|-----------|--------|--------------|----------|---------|
| CHG-01 | FR-4.1–4.3 | Iteration 7 | 🔴 Critical | Safety Profiler demoted from 3D EGNN to 2D cascade |
| CHG-02 | FR-2 (new FR-2.0) | Iteration 10 + 2 | 🟠 High | PhytoFormer training corpus + validity metric formally specified |
| CHG-03 | New Section 10 | Iteration 9 | 🟠 High | discovery_ledger SQL DDL schema contract added |
| CHG-04 | SRS §2.4 + NFR-3 | Intel Unnati doc | 🟠 High | Deployment target ambiguity resolved: dual-mode architecture |
| CHG-05 | FR-5.1–5.4 | Iteration 8 | 🟡 Medium | FR-5 formalized: Forward Virtual Synthesis replaces blind MCTS |
| CHG-06 | New Section 11 | Iterations 1,3,4,6 | 🟡 Medium | Error handling & graceful degradation contracts added |
| CHG-07 | FR-1 (PDB ingestion) | Iteration 1 | 🟠 High | PDB sanitization middleware + ligand-directed pocket targeting |
| CHG-08 | FR-2.1 (scaffold) | Iteration 2 | 🟡 Medium | PAINS pre-filter + bioisosteric soft-scaffold replacement |
| CHG-09 | NFR-1 + FR-3.1 | Iteration 3 | 🔴 Critical | ESM-2 permanently CPU-only; embedding pre-computed on ingest |
| CHG-10 | FR-3.2 | Iteration 4 | 🟡 Medium | ETKDG conditioned on pocket bounding box; DiffDock scoring integration noted |
| CHG-11 | FR-7.1–7.3 | Iteration 5 | 🟠 High | Synergy engine: XGBoost 2D pre-filter + Entourage Knowledge Graph gate |
| CHG-12 | FR-6.1–6.4 | Iteration 6 | 🟡 Medium | Metalloprotein detector + Active Learning anomaly confidence gate |
| CHG-13 | FR-2.3–2.4 | Iteration 10 | 🟡 Medium | PhytoFormer: Temperature scaling + Top-p nucleus + Tanimoto diversity penalty |

---

## 1. Revised Master Pipeline Architecture

The most important architectural change introduced by the Red Team analysis is the replacement of a brute-force 3D-first approach with a strict Cascading Funnel. Compute is treated as the scarcest resource. No molecule earns the right to consume GPU cycles unless it has already survived all upstream lightweight checks.

### 1.1 The Cascading Funnel — Mandatory Execution Order

| Stage | Module | Technology | Rejection Criterion | Compute Cost |
|-------|--------|------------|---------------------|--------------|
| S-1 | PAINS & Scaffold Alert Filter | RDKit FilterCatalog | Known toxic substructure in seed scaffold | ⚡ Microseconds |
| S-2 | 1D QED Gate | RDKit QED | QED < 0.50 | ⚡ Microseconds |
| S-3 | 2D hERG / CYP Safety | 2D GAT / Random Forest on Morgan FP | hERG IC50 < 1μM or CYP inhibition > 80% | 🟡 Milliseconds |
| S-4 | 2D 5-HT Cross-Reactivity | 2D GAT on ECFP4 fingerprints | CNS receptor cross-reactivity flag | 🟡 Milliseconds |
| S-5 | 3D Conformation (ETKDG) | RDKit ETKDG + MMFF94 pocket-constrained | Embedding failure after 3 retries | 🟠 Seconds |
| S-6 | 3D EGNN Affinity (EquiBind-Ayur) | E(n)-Equivariant GNN on GPU | pKd < 7.0 (< -9.5 kcal/mol equivalent) | 🔴 GPU Seconds |
| S-7 | AutoDock Vina Verification | vina.exe via subprocess | ΔG > -8.0 kcal/mol | 🔴 Minutes |
| S-8 | Retrosynthesis Routing | Forward Virtual Synthesis | No valid path ≤ 3 steps from plant seed | 🟠 Seconds |

> 🔴 **MANDATORY CONTRACT:** Stages S-1 through S-4 run on CPU exclusively. A molecule may NOT enter Stage S-5 (ETKDG 3D folding) unless it has passed all four upstream gates. VRAM is reserved exclusively for S-6 (EGNN). Violation of this ordering is an architectural defect.

---

## 2. Amended Functional Requirements

### CHG-01: FR-4 — Multi-Target Safety & Interaction Profiler (Amended)

> ⚠️ **AMENDMENT NOTICE:** FR-4.1, FR-4.2, and FR-4.3 as written in SRS v2.0 are SUPERSEDED. The 3D EGNN-based anti-target screening is replaced by the 2D cascade architecture below. The original specification mandated running 3D spatial graph predictions against hERG, CYP450, and 5-HT protein structures for every generated molecule — this is computationally infeasible within the 2GB VRAM envelope.

#### FR-4.1 (Revised): 2D hERG Cardiotoxicity Classifier

- The profiler SHALL train or load a pre-trained binary classifier (Random Forest or 2D Graph Attention Network) on RDKit ECFP4/Morgan Fingerprints (radius=2, nBits=2048).
- Training data: ChEMBL hERG dataset (minimum 10,000 compounds, balanced positive/negative class distribution).
- Inference SHALL complete in under 5ms per molecule on CPU.
- Rejection threshold: predicted hERG IC50 < 1μM OR predicted blockade probability > 0.70.
- The 3D hERG topological model specified in SRS v2.0 FR-4.1 is DEPRECATED and SHALL NOT be implemented.

#### FR-4.2 (Revised): 2D CYP450 Metabolic Stability Classifier

- The profiler SHALL implement five independent binary classifiers (one per isoform: CYP1A2, CYP2C9, CYP2C19, CYP2D6, CYP3A4) using RDKit descriptor vectors (200-dimension physicochemical feature set).
- Training data: PubChem BioAssay CYP inhibition datasets per isoform.
- A molecule is flagged for rejection if it is predicted as a strong inhibitor (probability > 0.80) of CYP3A4 OR any two or more of the remaining isoforms simultaneously.
- These classifiers SHALL execute as a vectorized batch operation over the entire generated library in a single inference pass.

#### FR-4.3 (Revised): 2D 5-HT Neuro-Receptor Cross-Reactivity Filter

- The profiler SHALL deploy a multi-label classifier targeting 5-HT receptor families (5-HT1A, 5-HT2A, 5-HT2B, 5-HT3) using ECFP6 fingerprints.
- Training data: ExCAPE-DB and ChEMBL neuro-receptor binding datasets.
- Rejection criterion: predicted binding probability > 0.65 for any single 5-HT subtype when the molecule's primary target is a non-CNS peripheral indication.

---

### CHG-02: FR-2.0 — PhytoFormer Pre-Training Data Specification (New)

> 🟠 **GAP NOTICE:** SRS v2.0 FR-2 specified the PhytoFormer architecture without defining the training corpus or the validity metric. This FR-2.0 closes that gap. No >80% validity claim can be evaluated without the definitions below.

#### FR-2.0.1: Primary Pre-Training Corpus

The PhytoFormer model SHALL be pre-trained on a curated SMILES dataset assembled from the following sources, in priority order:

- **COCONUT Database** (Collection of Open Natural Products): minimum 400,000 validated natural product SMILES strings filtered to MW ≤ 700 Da.
- **ChEMBL natural product-like subset:** compounds annotated with natural product likeness score (NP-score) ≥ 0.5.
- **ZINC15 natural product subset:** purchasable lead-like compounds with Fsp3 ≥ 0.3.
- **Internal Ayurvedic Seed Structures:** the full ayur_knowledge_graph SMILES inventory used as domain-specific fine-tuning data after primary pre-training.

#### FR-2.0.2: Validity Metric Definition

- The >80% validity target SHALL be measured as: the percentage of generated SMILES strings that pass RDKit `Chem.MolFromSmiles()` without returning None, after stripping whitespace and canonicalizing.
- Validity SHALL be measured on a held-out test set of 1,000 unconstrained generation samples at inference temperature T=1.0.
- A secondary uniqueness metric SHALL also be tracked: percentage of valid molecules that are structurally unique (Tanimoto similarity < 0.95 against all other molecules in the same batch).
- Target uniqueness: ≥ 70% unique within any batch of 50 generated molecules.

#### FR-2.0.3: PAINS Pre-Filter on Scaffold Lock (CHG-08)

- Before the scaffold isolation step (FR-2.1), the system SHALL pass the seed SMILES through RDKit's FilterCatalog using the PAINS_A, PAINS_B, and PAINS_C catalogs.
- If the Maximum Common Substructure (MCS) scaffold contains one or more flagged PAINS alerts, the scaffold lock SHALL automatically expand outward to the next largest stable ring system that does not trigger a PAINS alert.
- The bioisosteric soft-scaffold replacement SHALL be available as a configurable generation mode: when enabled, the Transformer is permitted to substitute ring atoms using a predefined bioisostere table (benzene ↔ thiophene, pyridine ↔ pyrimidine, furan ↔ oxazole) if the swap demonstrably improves predicted QED score by ≥ 0.05.

#### FR-2.3–2.4 (Revised): Anti-Collapse Diversity Enforcement (CHG-13)

- Greedy decoding is PROHIBITED in the PhytoFormer generation loop.
- The generation routine SHALL implement Temperature Scaling with T = 1.2 as the default inference temperature.
- The generation routine SHALL implement Top-p (Nucleus) Sampling with p = 0.9, truncating the token probability distribution at the 90th percentile cumulative mass.
- A dynamic Tanimoto Diversity Penalty SHALL be applied during batch generation: if a newly generated molecule achieves Tanimoto similarity ≥ 0.95 (using Morgan FP radius=2) against any molecule already accepted in the current batch, the logit scores of the continuing token path SHALL be penalized by a factor of -2.0, forcing structural divergence.

---

### CHG-07: FR-1 — PDB Ingestion & Sanitization (Amended)

> 🟠 **AMENDMENT NOTICE:** FR-1.3 in SRS v2.0 assumed clean PDB inputs. Raw PDB files from the Protein Data Bank contain water molecules, co-crystallized salts, multiple chains, and alternate conformations. Blind alpha-shape cavity detection on unsanitized structures will identify incorrect binding sites.

#### FR-1.3 (Revised): PDB Sanitization Middleware

The ingestion pipeline SHALL execute the following mandatory pre-processing steps on every uploaded .PDB file, in sequence, before any downstream operation:

1. **Step 1 — Chain Isolation:** Extract Chain A (primary functional chain). If Chain A is absent, select the chain with the highest residue count.
2. **Step 2 — Heteroatom Stripping:** Remove all HETATM records corresponding to water molecules (HOH, DOD), common buffer salts (SO4, PO4, GOL, EDO), and crystallographic additives.
3. **Step 3 — Native Ligand Capture:** Before deleting co-crystallized native ligands, record their centroid X, Y, Z coordinates into a `pocket_anchor` variable. This anchor REPLACES alpha-shape detection as the binding pocket locator.
4. **Step 4 — Alternate Conformation Resolution:** Retain only the primary (A) alternate conformation for all residues with ALTLOC flags.
5. **Step 5 — Metalloprotein Classification:** Scan the cleaned HETATM records for transition metal ions (Zn, Fe, Mg, Cu, Mn, Co, Ni). If detected, set `metalloprotein_flag = True` and route the structure to the appropriate simulation backend (see CHG-12).

The `pocket_anchor` coordinates SHALL define the AutoDock Vina grid box center (±15Å radius) and the EGNN spatial graph bounding box.

---

### CHG-09: FR-3.1 — ESM-2 Protein Embedding (Critical Amendment)

> 🔴 **CRITICAL AMENDMENT — 2GB VRAM PROTECTION:** Running ESM-2 inference on the MX250 GPU during the generation loop will cause an immediate Out-of-Memory crash. This amendment permanently relocates ESM-2 execution to CPU and decouples it from the real-time inference loop.

#### FR-3.1 (Revised): Pre-Computed Static Protein Embeddings

- ESM-2 model weights SHALL be loaded in ONNX int8 quantized format exclusively. PyTorch fp32 ESM-2 inference on the MX250 GPU is PROHIBITED.
- ESM-2 inference SHALL execute on CPU only (`torch.device('cpu')`). The GPU context SHALL NOT be acquired for protein language model operations under any circumstances.
- Embedding computation SHALL occur once, at the time of .PDB / .FASTA file drag-and-drop ingestion (FR-1.3), not during molecule generation or prediction loops.
- The computed protein embedding tensor SHALL be serialized to disk as a static `.pt` file in the local cache directory (`./embeddings_cache/{pdb_id}.pt`).
- All downstream EGNN calls SHALL load the cached `.pt` embedding from disk. If the cache file for a target does not exist, the pipeline SHALL compute and cache it before proceeding. Re-computation of an already-cached embedding is PROHIBITED.
- Recommended ESM-2 model tier: `esm2_t6_8M_UR50D` (8M parameters) for standard targets. `esm2_t12_35M_UR50D` (35M parameters) permitted only for targets with sequence length > 1,000 amino acids, with mandatory CPU-only execution.

---

### CHG-10: FR-3.2 — 3D Conformation Generation (Amended)

#### FR-3.2 (Revised): Pocket-Constrained ETKDG Conformer Generation

- RDKit ETKDG SHALL be executed with pocket-shape bias: the conformer sampling SHALL be conditioned on a distance constraint matrix derived from the binding pocket bounding box (`pocket_anchor` ± 12Å).
- Post-ETKDG, a brief MMFF94 energy minimization SHALL be applied (maximum 500 steps) to relieve steric strain introduced by vacuum folding.
- The system SHALL attempt conformer embedding up to 3 times for any molecule that fails initial ETKDG embedding (common for macrocycles and heavily fused ring systems). After 3 failures, the molecule SHALL be flagged as `CONFORMER_FAILURE` and removed from the active batch.
- A DiffDock-style flexible docking refinement module is NOTED as a future enhancement (v2.2) but is NOT a v2.1 implementation requirement due to VRAM constraints.

---

### CHG-12: FR-6 — Verification & Active Learning (Amended)

> 🟠 **AMENDMENT NOTICE:** AutoDock Vina's standard scoring function produces unreliable energies for metalloprotein targets. Additionally, the naive Active Learning loop in SRS v2.0 would propagate physics errors into the neural network if anomalous Vina scores are blindly backpropagated.

#### FR-6.1 (Revised): Metalloprotein Simulation Routing

- Before invoking `vina.exe`, the pipeline SHALL check the `metalloprotein_flag` set during PDB sanitization (CHG-07).
- If `metalloprotein_flag = False`: invoke standard `vina.exe` with the configured grid box.
- If `metalloprotein_flag = True`: invoke AutoDock4-Zn scoring function variant. If AutoDock4-Zn binary is not available on the host system, log a `METALLOPROTEIN_ROUTING_WARNING`, skip the Vina simulation for this target, and prompt the user to install the appropriate binary. DO NOT run standard Vina on a metalloprotein target.

#### FR-6.4 (Revised): Anomaly-Gated Active Learning

- Before writing a Vina result to the discovery_ledger for backpropagation, the pipeline SHALL compute the prediction divergence: **Δ = |predicted_pKd_from_EGNN − vina_derived_pKd|**
- If **Δ ≤ 2.0** pKd units: accept the data point. Write to `discovery_ledger` with `status = 'VERIFIED'`. Schedule for next backpropagation batch.
- If **Δ > 2.0** pKd units: QUARANTINE the data point. Write to `discovery_ledger` with `status = 'ANOMALY_QUARANTINE'`. Do NOT include this data point in any backpropagation pass.
- Quarantined entries SHALL be displayed in the user dashboard under a dedicated 'Anomaly Review Queue' panel. A human reviewer must manually approve ('RELEASE') or reject ('DISCARD') each entry before it enters the training loop.
- The backpropagation learning rate SHALL remain clamped at η = 1×10⁻⁵ as specified in SRS v2.0. The batch size for active learning replay SHALL NOT exceed 16 samples per pass (NFR-1 compliance).

---

### CHG-05: FR-5 — Semi-Synthetic Retrosynthesis Router (Formalized)

> 🟠 **AMENDMENT NOTICE:** FR-5 in SRS v2.0 relied on AiZynthFinder MCTS operating backward from AI-generated structures to natural product seeds. Red Team Iteration 8 identified that AiZynthFinder's commercial reaction templates have no coverage of complex Ayurvedic natural product stereochemistry, causing >95% MCTS failure rates. This amendment replaces backward MCTS with Forward Virtual Synthesis as the primary routing engine.

#### FR-5.0: Routing Architecture Decision

- The primary retrosynthetic engine SHALL be **Forward Virtual Synthesis (FVS)**, NOT backward AiZynthFinder MCTS.
- AiZynthFinder MCTS SHALL be retained as a SECONDARY fallback, invoked only when FVS fails to find a matching path. When invoked in fallback mode, AiZynthFinder SHALL use the LSF-augmented template library (FR-5.2).

#### FR-5.1 (Revised): Forward Virtual Synthesis Engine

The system SHALL maintain a local Late-Stage Functionalization (LSF) Reaction Template Library containing at minimum the following reaction classes:

- C-H borylation (Ir-catalyzed, sp3 and sp2)
- Pd-catalyzed C-H arylation / C-H alkylation
- Minisci radical alkylation on heteroaromatics
- Chan-Lam N- and O-arylation
- Suzuki-Miyaura and Buchwald-Hartwig cross-coupling on pre-functionalized scaffolds
- Oxidative dearomatization
- Ring-opening / ring-closing metathesis (Grubbs-class)
- Reductive amination on natural product ketones

#### FR-5.2: FVS Execution Protocol

- The FVS engine SHALL take the top 10 natural product seeds from the `ayur_phytochemical_inventory` as starting points.
- For each seed, the engine SHALL apply all LSF templates from FR-5.1, generating a virtual product library of projected synthetic derivatives.
- The engine SHALL compute Tanimoto similarity (Morgan FP, radius=2) between each virtual derivative and the AI-generated target molecule.
- If any virtual derivative achieves Tanimoto ≥ 0.85 against the target molecule, that derivative's synthetic path is declared a SUCCESS and returned as the reaction recipe.
- A match is reported as: `Seed → [Reaction Step 1] → [Reaction Step 2 if needed] → Target`
- Maximum path depth: 3 LSF steps from the natural product seed.

#### FR-5.3: AiZynthFinder Fallback (LSF-Augmented)

If FVS finds no Tanimoto ≥ 0.85 match within 3 steps, AiZynthFinder SHALL be invoked with the following mandatory template augmentations injected into its reaction database:

- All LSF templates from FR-5.1 added as high-priority reaction rules.
- The starting material inventory locked to `ayur_phytochemical_inventory` (FR-5.1 original spec retained).
- Maximum MCTS tree depth: 5 steps.

If AiZynthFinder also fails, the molecule is flagged `SYNTHESIS_PATH_NOT_FOUND` and excluded from the final export.

---

### CHG-11: FR-7 — Polypharmacy & Synergy Engine (Amended)

> 🟠 **AMENDMENT NOTICE:** The combinatorial pairing of 50 active leads × 1,000 adjuvants for 3D EGNN synergy scoring equals 50,000 full GPU predictions — computationally infeasible. This amendment inserts a mandatory 2-stage pre-filter before any 3D evaluation.

#### FR-7.1 (Revised): 2-Stage Synergy Pre-Filter Gate

- **Stage 1 — Active Lead Qualification:** Only molecules with verified Vina Energy ≤ −8.0 kcal/mol AND Anomaly status = 'VERIFIED' in the `discovery_ledger` SHALL enter the synergy pipeline. Predicted-only (unverified) leads are EXCLUDED.
- **Stage 2 — XGBoost Metabolic Shielding Pre-Screen:** A pre-trained XGBoost classifier (Morgan FP radius=2 features) SHALL predict the probability that each adjuvant molecule provides metabolic shielding or bioavailability enhancement to the active lead. Only adjuvants with predicted shielding probability > 0.60 SHALL advance to 3D EGNN dual-ligand scoring.
- The expected funnel reduction: 50 leads × ~1,000 adjuvants = 50,000 pairs → after XGBoost filter → ≤ 500 pairs → 3D EGNN scoring. This is a **99% search space reduction.**

#### FR-7.2 (Revised): Entourage Knowledge Graph Gate

An Entourage Knowledge Graph SHALL be hardcoded as a static lookup table mapping primary metabolic clearance routes to known natural product inhibitors/enhancers:

- If **CYP3A4** clears the active lead → adjuvant pool restricted to: Piperine, Quercetin, Naringenin, Bergamottin, 6',7'-Dihydroxybergamottin.
- If **P-glycoprotein efflux** reduces bioavailability → adjuvant pool: Piperine, Curcumin, EGCG, Ellagic acid.
- If **rapid glucuronidation** clears the lead → adjuvant pool: Quercetin, Apigenin, Luteolin.

This gate executes before the XGBoost stage and operates on the ADMET clearance profile stored in `MoleculeObject.admet_safety_profiles`, reducing the candidate adjuvant pool to a maximum of 20 compounds per active lead.

---

## 3. Section 10 — Database Schema Contract (New)

> 🟠 **GAP CLOSURE:** SRS v2.0 FR-6.3 referenced the `discovery_ledger` table without specifying its schema. This section provides the complete, frozen DDL contract. All database access code must be written against this schema exactly.

### 10.1 discovery_ledger — Primary Discovery Table

```sql
-- EthnoGen_Nexus / database / schema.sql
-- All tables use INTEGER PRIMARY KEY (rowid alias) for SQLite performance.
-- WAL mode MUST be enabled before first write: PRAGMA journal_mode=WAL;

CREATE TABLE IF NOT EXISTS discovery_ledger (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,

    -- Molecule Identity
    molecule_id             TEXT NOT NULL UNIQUE,         -- e.g. EG_NEXUS_2026_001
    canonical_smiles        TEXT NOT NULL,                -- RDKit canonicalized SMILES
    inchi_key               TEXT,                         -- InChI Key for deduplication

    -- Botanical Lineage
    botanical_precursor     TEXT NOT NULL,                -- e.g. 'Curcuma longa'
    seed_name               TEXT NOT NULL,                -- e.g. 'Curcumin'
    seed_smiles             TEXT NOT NULL,                -- Parent compound SMILES

    -- Target Context
    target_pdb_id           TEXT NOT NULL,                -- e.g. '6LU7'
    target_protein_name     TEXT,

    -- AI Prediction Metrics
    predicted_pkd           REAL NOT NULL DEFAULT 0.0,    -- EGNN output (pKd units)
    predicted_vina_equiv    REAL,                         -- pKd converted to kcal/mol
    qed_score               REAL NOT NULL DEFAULT 0.0,    -- 0.0 - 1.0
    fraction_sp3            REAL,                         -- Fsp3 value
    logs_solubility         REAL,                         -- Predicted LogS

    -- Safety Flags (2D cascade outputs)
    herg_flag               INTEGER NOT NULL DEFAULT 0,   -- 0=clear, 1=flagged
    cyp3a4_flag             INTEGER NOT NULL DEFAULT 0,
    cyp2d6_flag             INTEGER NOT NULL DEFAULT 0,
    serotonin_flag          INTEGER NOT NULL DEFAULT 0,

    -- Physical Simulation Results
    vina_docking_score      REAL,                         -- kcal/mol, NULL if unverified
    metalloprotein_target   INTEGER NOT NULL DEFAULT 0,   -- boolean flag
    vina_binary_used        TEXT,                         -- 'vina' or 'autodock4_zn'

    -- Active Learning Governance
    al_status               TEXT NOT NULL DEFAULT 'PENDING',
                            -- PENDING | VERIFIED | ANOMALY_QUARANTINE | DISCARD | RELEASED
    prediction_divergence   REAL,                         -- |predicted_pKd - vina_pKd|
    al_trained              INTEGER NOT NULL DEFAULT 0,   -- 0=not used in training, 1=used

    -- Synthesis
    synthesis_path_status   TEXT DEFAULT 'UNROUTED',
                            -- UNROUTED | SUCCESS_FVS | SUCCESS_MCTS | NOT_FOUND
    synthesis_steps         INTEGER,
    synthesis_recipe_json   TEXT,                         -- JSON-encoded step list

    -- Provenance
    generation_batch_id     TEXT,
    worker_id               TEXT,
    created_at              TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at              TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Indexes for the most frequent query patterns
CREATE INDEX IF NOT EXISTS idx_dl_status     ON discovery_ledger(al_status);
CREATE INDEX IF NOT EXISTS idx_dl_target     ON discovery_ledger(target_pdb_id);
CREATE INDEX IF NOT EXISTS idx_dl_vina       ON discovery_ledger(vina_docking_score);
CREATE INDEX IF NOT EXISTS idx_dl_pkd        ON discovery_ledger(predicted_pkd);
CREATE INDEX IF NOT EXISTS idx_dl_created    ON discovery_ledger(created_at);
```

### 10.2 protein_embedding_cache — ESM-2 Pre-Computed Vectors

```sql
CREATE TABLE IF NOT EXISTS protein_embedding_cache (
    pdb_id              TEXT PRIMARY KEY,
    fasta_sequence      TEXT NOT NULL,
    esm2_model_used     TEXT NOT NULL,           -- e.g. 'esm2_t6_8M_UR50D'
    embedding_dim       INTEGER NOT NULL,         -- e.g. 320, 480, 1280
    cache_file_path     TEXT NOT NULL,            -- Absolute path to .pt file on disk
    sequence_length     INTEGER NOT NULL,
    computed_at         TEXT NOT NULL DEFAULT (datetime('now')),
    is_metalloprotein   INTEGER NOT NULL DEFAULT 0
);
```

### 10.3 synergy_pairs — Dual-Ligand Entourage Results

```sql
CREATE TABLE IF NOT EXISTS synergy_pairs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    active_lead_id      TEXT NOT NULL REFERENCES discovery_ledger(molecule_id),
    adjuvant_name       TEXT NOT NULL,
    adjuvant_smiles     TEXT NOT NULL,
    xgboost_shield_prob REAL NOT NULL,
    entourage_gate      TEXT,                     -- CYP3A4 | PGP | GLUCURONIDATION
    synergy_score       REAL,                     -- S_score from FR-7.4
    affinity_component  REAL,
    pk_enhancement      REAL,
    offtarget_penalty   REAL,
    computed_at         TEXT NOT NULL DEFAULT (datetime('now'))
);
```

### 10.4 SQLite Runtime Pragmas — MANDATORY on Every Connection

```python
# database/connection.py
# These pragmas MUST be executed immediately on every new SQLite connection.
# Failure to set WAL mode will cause database locking errors under concurrent access.

import sqlite3
import queue
import threading

_write_queue: queue.Queue = queue.Queue()

def get_connection(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")       # Prevent write-lock contention
    conn.execute("PRAGMA synchronous=NORMAL;")     # Balance safety vs. I/O speed
    conn.execute("PRAGMA cache_size=-64000;")      # 64MB page cache in RAM
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.row_factory = sqlite3.Row
    return conn

# All WRITE operations must be routed through this single serialized worker thread.
def _db_write_worker(db_path: str):
    conn = get_connection(db_path)
    while True:
        sql, params, result_event = _write_queue.get()
        if sql is None:
            break
        try:
            conn.execute(sql, params)
            conn.commit()
        except Exception as e:
            print(f"[DB WRITE ERROR] {e}")
        finally:
            if result_event:
                result_event.set()
            _write_queue.task_done()
```

---

## 4. Section 12 — Deployment Environment Architecture (New)

> 🔴 **GAP CLOSURE — CRITICAL:** SRS v2.0 §2.4 specified Windows 10/11 + CUDA 11.8 as the sole deployment environment. The Intel Unnati HPC document described a conflicting Linux PBS cluster environment. This section formally resolves the conflict by defining two named deployment profiles. Both must be supported simultaneously by the codebase.

### 12.1 Profile A: Local Windows Workstation (Primary Development Target)

| Parameter | Specification |
|-----------|---------------|
| OS | Windows 10/11 Professional x64 |
| Python | 3.10.x (Anaconda or venv) |
| GPU | NVIDIA GeForce MX250 — 2.0 GB GDDR5 VRAM |
| CUDA | 11.8+ (PyTorch CUDA build) |
| RAM | 16 GB System RAM |
| Shell | PowerShell 7+ (native) |
| Vina Binary | vina.exe — local x64 Windows build |
| ESM-2 Execution | CPU-only (ONNX int8 quantized) |
| Pipeline Mode | Interactive real-time via FastAPI + Dashboard |
| Batch Limit | ≤ 16 molecules per inference pass (NFR-1 hard cap) |

### 12.2 Profile B: Intel Unnati HPC Cluster (Summer Scale-Out Target)

| Parameter | Specification |
|-----------|---------------|
| OS | Linux (RHEL/CentOS cluster image) |
| Python | 3.10.x (cluster conda environment) |
| Compute | Intel Xeon multi-core CPU cluster — NO NVIDIA GPU assumed |
| AI Acceleration | Intel Extension for PyTorch (IPEX) + oneAPI MKL |
| Environment Init | `source /opt/intel/oneapi/setvars.sh` (mandatory in PBS script) |
| Job Scheduler | PBS (Portable Batch System) — jobs submitted via `qsub` |
| Vina Binary | vina (Linux x64 build) — same subprocess interface |
| ESM-2 Execution | CPU (IPEX-optimized) — same ONNX int8 quantized weights |
| Pipeline Mode | Headless batch job — no interactive dashboard |
| Batch Limit | Configurable up to 256 per pass (NFR-1 lifted for cluster) |
| Prototyping | Jupyter Notebook via SSH tunnel (MobaXterm) |

### 12.3 Codebase Compatibility Contract

- The codebase SHALL maintain a single unified Python package that runs correctly under both profiles without code changes.
- Profile selection SHALL be controlled entirely via a `DEPLOYMENT_PROFILE` environment variable (`'LOCAL_WIN'` or `'HPC_INTEL'`) read at application startup.
- Platform-specific branches (GPU vs CPU, interactive vs headless, `vina.exe` vs `vina`) SHALL be isolated inside a single `DeviceConfig` class that resolves device, batch size cap, and binary path based on the `DEPLOYMENT_PROFILE` variable.
- No conditional platform logic is permitted outside of the `DeviceConfig` class.

```python
# core/device_config.py
import os
from dataclasses import dataclass

@dataclass(frozen=True)
class DeviceConfig:
    profile: str
    torch_device: str
    vina_binary: str
    batch_size_cap: int
    esm2_on_gpu: bool
    interactive_mode: bool

def resolve_config() -> DeviceConfig:
    profile = os.environ.get("DEPLOYMENT_PROFILE", "LOCAL_WIN")
    if profile == "LOCAL_WIN":
        return DeviceConfig(
            profile="LOCAL_WIN",
            torch_device="cuda",
            vina_binary="vina.exe",
            batch_size_cap=16,
            esm2_on_gpu=False,    # ALWAYS CPU regardless of profile
            interactive_mode=True,
        )
    elif profile == "HPC_INTEL":
        return DeviceConfig(
            profile="HPC_INTEL",
            torch_device="cpu",   # IPEX-optimized XPU path handled inside IPEX
            vina_binary="vina",
            batch_size_cap=256,
            esm2_on_gpu=False,
            interactive_mode=False,
        )
    else:
        raise ValueError(f"Unknown DEPLOYMENT_PROFILE: {profile}")
```

---

## 5. Section 11 — Error Handling & Graceful Degradation Protocol (New)

> 🟠 **GAP CLOSURE:** SRS v2.0 specified only happy-path flows. Production pipelines require defined failure contracts. This section specifies the expected behavior for every known failure mode across all pipeline modules.

### 11.1 Error Taxonomy

| Error Code | Module | Trigger Condition | System Response |
|------------|--------|-------------------|-----------------|
| ERR-PDB-001 | FR-1.3 Ingestion | PDB file contains no Chain A records | Select highest-residue chain. Log WARNING. Continue. |
| ERR-PDB-002 | FR-1.3 Ingestion | No native co-crystallized ligand found in PDB | Fall back to alpha-shape cavity detection. Log WARNING. |
| ERR-PDB-003 | FR-1.3 Ingestion | PDB file is malformed / unparseable | HARD STOP. Return error to user: 'Invalid PDB structure.' |
| ERR-SMI-001 | FR-2.3 Generation | Tokenizer encounters unknown character in SMILES | Skip token, resample from previous position. Max 3 retries then discard molecule. |
| ERR-SMI-002 | FR-2.4 Validity | Generated SMILES fails RDKit MolFromSmiles() | Discard silently. Increment invalid_count metric. Do NOT propagate downstream. |
| ERR-3D-001 | FR-3.2 ETKDG | ETKDG embedding fails for macrocycle after 3 retries | Flag CONFORMER_FAILURE. Remove from batch. Log molecule_id. |
| ERR-3D-002 | FR-3.3 EGNN | CUDA OOM during EGNN inference | Immediate torch.cuda.empty_cache(). Reduce batch by half. Retry once. If fails, abort run. |
| ERR-EMB-001 | FR-3.1 ESM-2 | ESM-2 cache file missing or corrupt | Recompute embedding on CPU. Overwrite cache. Log recomputation event. |
| ERR-VNA-001 | FR-6.2 Vina | Vina returns positive ΔG (unfavorable binding) | Accept result. Record in ledger. Set al_status=ANOMALY_QUARANTINE if |Δ|>2.0. |
| ERR-VNA-002 | FR-6.1 Vina | vina.exe binary not found at configured path | HARD STOP on verification step. Log BINARY_NOT_FOUND. Dashboard alert. |
| ERR-VNA-003 | FR-6.1 Vina | Metalloprotein detected, AutoDock4-Zn not installed | Skip Vina for this target. Log METALLOPROTEIN_ROUTING_WARNING. Dashboard alert. |
| ERR-DB-001 | FR-6.3 SQLite | "database is locked" error on write | Retry via write queue after 200ms backoff. Max 5 retries. If all fail, log DB_WRITE_FAILURE and queue to in-memory buffer. |
| ERR-SYN-001 | FR-5 Synthesis | FVS and MCTS both fail to find path | Flag SYNTHESIS_PATH_NOT_FOUND. Exclude from export. Do not halt pipeline. |
| ERR-MEM-001 | NFR-1 VRAM | VRAM usage exceeds 1.8GB during any operation | Log VRAM_WARNING. Trigger torch.cuda.empty_cache(). If >1.95GB: halt current inference, reduce batch to 8, restart. |

### 11.2 Global Error Handling Principles

- **HARD STOP** errors (ERR-PDB-003, ERR-VNA-002) require immediate pipeline halt and must display a clear user-facing error message in the dashboard. They may not be silently swallowed.
- **SOFT FAIL** errors (all others) must be logged with full context (timestamp, molecule_id, module name, error class) but must not halt the overall pipeline batch.
- All error events SHALL be written to a local `error_log.jsonl` file in append mode, with one JSON object per line: `{timestamp, error_code, module, molecule_id, details}`.
- The dashboard SHALL display an Errors panel showing the count of each error code encountered in the current session, with drill-down to individual error detail records.

---

## 6. Final Architecture Sign-Off

### 6.1 v2.1 Compliance Summary

| Module | v2.0 Status | v2.1 Status | CHG Ref |
|--------|-------------|-------------|---------|
| PDB Sanitization Middleware | Missing | ✅ Specified | CHG-07 |
| PhytoFormer Training Corpus | Unspecified | ✅ Specified | CHG-02 |
| PAINS Scaffold Pre-Filter | Missing | ✅ Specified | CHG-08 |
| Anti-Collapse Diversity (Top-p + Tanimoto) | Missing | ✅ Specified | CHG-13 |
| ESM-2 CPU-Only + Pre-Cache | Undefined | ✅ Mandated | CHG-09 |
| Pocket-Constrained ETKDG | Vacuum-only | ✅ Constrained | CHG-10 |
| 2D Safety Profiler (hERG/CYP/5-HT) | 3D EGNN (infeasible) | ✅ 2D GAT/RF Cascade | CHG-01 |
| Safety Profiler + Cascading Funnel | Missing | ✅ Mandated | CHG-01 |
| Metalloprotein Vina Routing | Missing | ✅ Specified | CHG-12 |
| Anomaly-Gated Active Learning | Naive backprop | ✅ Quarantine Gate | CHG-12 |
| Forward Virtual Synthesis | Undefined concept | ✅ Fully Specified | CHG-05 |
| Synergy XGBoost Pre-Filter | Missing | ✅ Specified | CHG-11 |
| discovery_ledger SQL Schema | Referenced, undefined | ✅ Full DDL Contract | CHG-03 |
| Deployment Profile Resolution | Conflicted (Win vs HPC) | ✅ Dual-Profile Contract | CHG-04 |
| Error Handling Contracts | Absent | ✅ Full Error Taxonomy | CHG-06 |

---

> 🔒 **SRS v2.1 IS FROZEN — IMPLEMENTATION MAY BEGIN**
>
> All 13 change items from the Red Team analysis have been formally specified. All 6 audit gaps have been closed. The MoleculeObject dataclass, DiscoveryContext, and BotanicalPrecursor schemas from SRS v2.0 Section 6 remain valid and unchanged. No further architectural changes are permitted without issuing SRS v2.2 with a new change register entry.

---

**Approved By:** ____________________________________  
*Principal Investigator / Product Owner*

**Approved By:** ____________________________________  
*Systems Architect / Technical Lead*

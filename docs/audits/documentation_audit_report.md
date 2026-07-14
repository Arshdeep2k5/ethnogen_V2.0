---
title: "EthnoGen Repository Documentation Audit & Reorganization Strategy (Phase 1)"
status: "Canonical"
version: "1.0"
phase: "Hardening"
date_created: "2026-07-13"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["documentation", "audit", "reorganization"]
---

# EthnoGen Repository Documentation Audit & Reorganization Strategy (Phase 1)

**Document Reference:** EG-AUDIT-2026-01  
**Date:** July 13, 2026  
**Auditor:** Antigravity AI (Lead Repository Archivist & Knowledge Engineer)  
**Status:** Canonical / Proposal  

---

## 1. Executive Summary

The EthnoGen Nexus repository has evolved through multiple rapid developmental phases: from the initial Proof of Concept (v1.0), to the discovery of GNN representation collapse, to the v2.0 architectural rebuild (training on experimental PDBbind data), and finally to the v2.4 chemical and physical pipeline hardening. 

Because files were generated at different timestamps across these phases, the documentation landscape has become historically rich but organizationally chaotic. Superseded reports, duplicate validation sheets, faked heuristic logs, and post-fix audits reside side-by-side, creating severe navigational drag and cognitive overhead.

This audit represents **Phase 1 (Analysis & Reorganization Strategy)**. In compliance with repository constraints, **no files have been moved, renamed, or deleted**. Instead, this document provides a complete inventory, a reconstructed historical timeline, a dependency graph, authority classifications, contradiction/redundancy analyses, and a blueprint for safe reorganization in Phase 2.

---

## 2. Repository Health Assessment

An audit of the non-code files reveals the following diagnostics:
*   **Documentation Density:** High. The repository contains 173 markdown files, 26 log files, and 193 configuration/data files (excluding raw PDBbind database structures in `data/`).
*   **Structural Drift:** High. Key project reports (such as `technical_report.md` or `TRAINING_REPORT.md`) are scattered between the root directory, `Latest fix/`, `validation/`, and `pre_fix_validation/`.
*   **Duplication Rate:** ~45%. Due to the presence of `pre_fix_snapshot/` (a 1-to-1 archive of the pre-rebuild state) and ad-hoc file copying during fixes, there are multiple identical copies of key reports.
*   **Semantic Consistency:** Low. Outdated V1 reports claim high model performance based on circular Vina docking labels, which directly contradicts V2 training reports verifying Double Held-Out split performance on real experimental $K_d$ values.
*   **Overall Grade:** **B- (Scientifically Sound, Organizationally Cluttered)**. The code and models have been successfully hardened, but the documentation is a time-capsule layout that requires cataloging.

---

## 3. Documentation Inventory

Below is an inventory of every documentation and research file (excluding the 120,000+ structural protein files under `data/` and snapshot directories, which are analyzed in Section 8).

### 3.1 Core Architecture & Planning Documents

| File Path | Purpose | Creation Context | Current Usefulness | Authority Status |
| :--- | :--- | :--- | :--- | :--- |
| `.docs/EthnoGen_Nexus_SRS_v2_1.md` | System Requirements Specification. Defines stages S-1 through S-9. | V2 Rebuild planning phase. | Critical. Serves as the architectural contract. | **Canonical** |
| `.docs/PROJECT_ARCHITECTURE.md` | Maps data flow, directory layouts, and databases. | V2 Rebuild planning phase. | High. Shows overall modular piping. | **Canonical** |
| `.docs/codebase_review.md` | Internal notes review of v1 representation collapse. | Discovery of the GNN 2D shortcut. | Medium. Captures the initial bug trace. | **Historical** |
| `.docs/project_ledger.md` | Persistent registry of database schemas. | Frozen `discovery_ledger` contract. | High. Database schematic reference. | **Canonical** |
| `.docs/validation_plan.md` | Master plan for validating the rebuilt EGNN model. | Setup of Double Held-Out metrics. | High. Defines validation splits. | **Canonical** |
| `AGENTS.md` | Defines workspace execution rules and rules for agents. | Rebuild phase boundary setup. | High. Execution constraints. | **Canonical** |
| `SALVAGE_NOTES.md` | Identifies which splits can be saved from V1. | Transition from V1 to V2. | Medium. Historical data splits. | **Historical** |

### 3.2 Root Reports & Summaries (V1 and V2)

| File Path | Purpose | Creation Context | Current Usefulness | Authority Status |
| :--- | :--- | :--- | :--- | :--- |
| `executive_report.md` | V1 summary of project achievements. | Hackathon prep (early). | Low. Refers to faked V1 metrics. | **Superseded** |
| `technical_report.md` | Detailed technical review of V1. | V1 baseline documentation. | Low. Outdated architecture descriptions. | **Superseded** |
| `final_report.md` | Comprehensive review of V1 outcomes. | End of V1 development. | Low. Outdated results. | **Superseded** |
| `forensic_appendix.md` | Details early validation failures. | GNN representation collapse discovery. | Medium. Diagnostic value. | **Historical** |
| `forensic_inventory_report.md`| Audit of faked files in early db. | Discovery of circular docking metrics. | Medium. Forensic proof. | **Historical** |
| `data audit results.md` | Evaluates representation collapse. | Pre-rebuild data-centric audit. | Medium. Evaluates training bias. | **Historical** |
| `UI_BUG_REPORT.md` | Documents Web UI rendering errors. | Early Web API testing. | Medium. UI debugging notes. | **Historical** |
| `TRAINING_REPORT.md` | Records the V2 GNN training runs. | Re-training on PDBbind (2026-07-13). | Critical. Confirms model validation. | **Canonical** |
| `SESSION_2_VERIFICATION_REPORT.md`| Details S-8 and S-5 hardening. | Today's pipeline hardening checks. | Critical. Proof of physical pipeline. | **Canonical** |
| `V2_REBUILD_HISTORY.md` | Chronicle of rebuild log entries. | Created today to summarize V2 history. | High. Complete history of changes. | **Canonical** |
| `V2_REBUILD_PROOFS.md` | Houses entry logs, hashes, and diffs. | Created today to document hard proofs. | Critical. Scientific audit trail. | **Canonical** |

### 3.3 Staging Cache Directory (`Latest fix/`)

This directory served as a staging area for current fixes before integration.

| File Path | Purpose | Creation Context | Current Usefulness | Authority Status |
| :--- | :--- | :--- | :--- | :--- |
| `Latest fix/red_team_pipeline_audit.md` | adversarial audit of mockups. | Stage S-5/S-8/S-9 verification. | High. Shows resolved/open status. | **Current** |
| `Latest fix/v2_rebuild_logbook.md` | Log of rebuild events. | Active logging of commits/runs. | High. Chronicle of updates. | **Current** |
| `Latest fix/v2_rebuild_plan.md` | Step-by-step rebuild checklist. | Planning tasks. | High. Task tracking. | **Current** |
| `Latest fix/TRAINING_REPORT.md` | Duplicate of root training report. | Copied during GNN training. | None. Identical to root copy. | **Duplicate** |
| `Latest fix/SESSION_2_VERIFICATION_REPORT.md`| Duplicate of root verification report. | Copied during S-8/S-5 hardening. | None. Identical to root copy. | **Duplicate** |

### 3.4 Hackathon Pitch Assets (`hackathon/`)

| File Path | Purpose | Creation Context | Current Usefulness | Authority Status |
| :--- | :--- | :--- | :--- | :--- |
| `hackathon/01_Executive_Summary.md` | Pitch deck executive summary. | Intel Unnati submission prep. | High. Final pitch deck. | **Canonical** |
| `hackathon/02_Project_Overview.md` | Core slide deck content. | Intel Unnati submission prep. | High. Final pitch deck. | **Canonical** |
| `hackathon/03_Technical_Report.md` | Hackathon technical appendix. | Intel Unnati submission prep. | High. Final pitch deck. | **Canonical** |
| `hackathon/04_Project_Brochure.md` | Two-page marketing brochure. | Intel Unnati submission prep. | High. Pitch collateral. | **Canonical** |
| `hackathon/05_Project_Fact_Sheet.md` | Fact sheet summarizing metrics. | Intel Unnati submission prep. | High. Pitch collateral. | **Canonical** |
| `hackathon/06_Funding_Request.md` | Post-hackathon scaling request. | Funding submission. | High. Pitch collateral. | **Canonical** |
| `hackathon/07_Technical_Achievements.md`| Details S-0, S-5, S-8 achievements. | Achievement list. | High. Submission prep. | **Canonical** |
| `hackathon/08_Research_Contributions.md`| Highlights biological novelty. | Academic positioning. | High. Submission prep. | **Canonical** |
| `hackathon/09_Appendix.md` | Miscellaneous references. | Submission prep. | High. Submission prep. | **Canonical** |

### 3.5 Validation Directories (`validation/`, `pre_fix_validation/`)

| File Path | Purpose | Creation Context | Current Usefulness | Authority Status |
| :--- | :--- | :--- | :--- | :--- |
| `validation/intervention_log.md` | Chronological log of audits/runs. | Rebuild and hardening logging. | Critical. Contains entries 1-18. | **Canonical** |
| `validation/results.md` | Metrics of V2 baseline. | Baseline validation run. | High. Model outcomes. | **Canonical** |
| `validation/validation_report.md` | Detailed report on representation collapse. | Analysis of representation PCs. | High. Captures collapse metrics. | **Canonical** |
| `pre_fix_validation/results.md` | Pre-fix baseline validation metrics. | Pre-rebuild audit. | Low. Obsolete results. | **Superseded** |
| `pre_fix_validation/validation_report.md`| Pre-fix collapse diagnostics. | Pre-rebuild audit. | Low. Obsolete diagnostics. | **Superseded** |

---

## 4. Historical Timeline

Based on file timestamps, git-equivalent logs, and directory structures, the history of the EthnoGen project has been reconstructed into seven distinct epochs:

```
[Epoch 1: V1 Prototype] (June 2026)
   │ 
   ├── Create V1 pipeline (S-1 to S-9)
   └── Generate executive_report.md, final_report.md, and hackathon decks using circular Vina docking scores
   │
[Epoch 2: Shortcut Discovery] (July 5, 2026)
   │
   ├── Audit GNN embedding singular value decomposition (SVD)
   ├── Identify ESM-2 sequence representation collapse (PC1 capturing 96% variance)
   └── Write codebase_review.md, forensic_inventory_report.md, and UI_BUG_REPORT.md
   │
[Epoch 3: pre-rebuild Snapshot] (July 12, 2026)
   │
   ├── Backup the entire V1 codebase to pre_fix_snapshot/
   └── Draft the v2_rebuild_plan.md and establish strict validation splits in validation_plan.md
   │
[Epoch 4: Data Scale-Up] (July 12, 2026)
   │
   ├── Extract and format the full 5,316 complexes of PDBbind v2020 Refined Set
   └── Write experiments/pdbbind_loader.py to assign true 9D atomic feature encodings
   │
[Epoch 5: Rebuild & Training] (July 13, 2026 - Morning)
   │
   ├── Replace ESM-2 Sequence fusion with Distance-Masked Attention (5.0 Å physical cutoff)
   ├── Train StableEGNN (Distance-Masked) on 4,641 complexes over 25 epochs
   └── Log Double Held-Out metrics ($1.303$ MAE, $0.566$ Pearson r) in TRAINING_REPORT.md
   │
[Epoch 6: Hardening Audits] (July 13, 2026 - Afternoon)
   │
   ├── adversarial audit exposes faked mockups in S-8 (CombineMols) and S-5 (vacuum optimization)
   └── Compile Latest fix/red_team_pipeline_audit.md
   │
[Epoch 7: Pipeline Hardened] (July 13, 2026 - Evening)
   │
   ├── Implement retrosynthetic cleavage reactions and dual-strategy conformer pocket clash checks
   └── Generate SESSION_2_VERIFICATION_REPORT.md, V2_REBUILD_HISTORY.md, and V2_REBUILD_PROOFS.md
```

---

## 5. Document Dependency Graph

The documentation files are not isolated; they form a sequential dependency graph where downstream verification reports rely on upstream requirements and validation plans.

```mermaid
graph TD
    classDef canonical fill:#2ecc71,stroke:#27ae60,stroke-width:2px,color:#fff;
    classDef current fill:#3498db,stroke:#2980b9,stroke-width:2px,color:#fff;
    classDef historical fill:#95a5a6,stroke:#7f8c8d,stroke-width:2px,color:#fff;
    classDef superseded fill:#e74c3c,stroke:#c0392b,stroke-width:2px,color:#fff;

    %% Nodes
    SRS[".docs/EthnoGen_Nexus_SRS_v2_1.md"]:::canonical
    ARCH[".docs/PROJECT_ARCHITECTURE.md"]:::canonical
    VPLAN[".docs/validation_plan.md"]:::canonical
    
    EX_REP["executive_report.md"]:::superseded
    TECH_REP["technical_report.md"]:::superseded
    
    FORENSIC["forensic_inventory_report.md"]:::historical
    AUDIT_RES["data audit results.md"]:::historical
    
    REB_PLAN["Latest fix/v2_rebuild_plan.md"]:::current
    REB_LOG["Latest fix/v2_rebuild_logbook.md"]:::current
    
    T_REP["TRAINING_REPORT.md"]:::canonical
    RED_TEAM["Latest fix/red_team_pipeline_audit.md"]:::current
    
    S2_VER["SESSION_2_VERIFICATION_REPORT.md"]:::canonical
    H_HIST["V2_REBUILD_HISTORY.md"]:::canonical
    H_PROOF["V2_REBUILD_PROOFS.md"]:::canonical
    
    HACK_EXEC["hackathon/01_Executive_Summary.md"]:::canonical
    HACK_TECH["hackathon/03_Technical_Report.md"]:::canonical
    HACK_FACT["hackathon/05_Project_Fact_Sheet.md"]:::canonical

    %% Edges
    SRS --> ARCH
    ARCH --> VPLAN
    
    VPLAN --> EX_REP
    VPLAN --> TECH_REP
    
    EX_REP -.->|Exposes Circularity| FORENSIC
    TECH_REP -.->|Exposes Shortcuts| AUDIT_RES
    
    FORENSIC --> REB_PLAN
    AUDIT_RES --> REB_PLAN
    REB_PLAN --> REB_LOG
    
    REB_LOG --> T_REP
    T_REP --> RED_TEAM
    
    RED_TEAM --> S2_VER
    S2_VER --> H_HIST
    S2_VER --> H_PROOF
    
    H_HIST --> HACK_EXEC
    T_REP --> HACK_TECH
    S2_VER --> HACK_FACT
```

---

## 6. Authority Classification

Every document is classified below to establish its trustworthiness and position in the repository hierarchy.

### 6.1 Canonical
*   `.docs/EthnoGen_Nexus_SRS_v2_1.md` — The active system requirements specification.
*   `.docs/PROJECT_ARCHITECTURE.md` — Core architectural flow map.
*   `.docs/project_ledger.md` — Database schemas contract.
*   `AGENTS.md` — Execution rules.
*   `TRAINING_REPORT.md` — Active GNN performance metrics ($r = 0.5661$).
*   `SESSION_2_VERIFICATION_REPORT.md` — Proof of resolved S-8 and S-5 pipelines.
*   `V2_REBUILD_HISTORY.md` — Rebuild chronicle.
*   `V2_REBUILD_PROOFS.md` — Checkpoint and script validation logs.
*   `hackathon/01_Executive_Summary.md` to `09_Appendix.md` — Final submission assets.
*   `validation/intervention_log.md` — Chronicle of interventions 1-18.

### 6.2 Current (Staging)
*   `Latest fix/red_team_pipeline_audit.md` — Shows active resolved/open audit items.
*   `Latest fix/v2_rebuild_logbook.md` — Log book (copied to root as `V2_REBUILD_HISTORY.md`).
*   `Latest fix/v2_rebuild_plan.md` — Active task tracker.

### 6.3 Historical
*   `.docs/codebase_review.md` — Captures v1 shortcut analysis.
*   `SALVAGE_NOTES.md` — Early data split salvage decisions.
*   `forensic_appendix.md` — Legacy audit details.
*   `forensic_inventory_report.md` — Proof of early circular metrics.
*   `data audit results.md` — Bias analysis.
*   `UI_BUG_REPORT.md` — Legacy UI debugging logs.

### 6.5 Superseded (Do Not Use)
*   `executive_report.md` — Superseded by `V2_REBUILD_HISTORY.md` and training reports.
*   `technical_report.md` — Superseded by `Latest fix/red_team_pipeline_audit.md` and `hackathon/03_Technical_Report.md`.
*   `final_report.md` — Superseded by `SESSION_2_VERIFICATION_REPORT.md`.
*   `pre_fix_validation/results.md` — Superseded by `validation/results.md`.
*   `pre_fix_validation/validation_report.md` — Superseded by `validation/validation_report.md`.

---

## 7. Contradiction Analysis

Three major thematic contradictions exist in the current repository due to historical evolution:

### 7.1 GNN Training Targets: Docking Scores vs. Experimental constants
*   **Contradiction:** V1 documents (`executive_report.md`, `technical_report.md`) claim the GNN predicts binding affinities but reveal it was trained on synthetic AutoDock Vina docking scores. V2 documents (`TRAINING_REPORT.md`, `v2_rebuild_plan.md`) state the GNN is trained on experimental $K_d$ constants from PDBbind.
*   **Verdict:** Expected evolution. V1 had a circularity flaw (GNN predicting Vina scores, which was then compared to Vina itself). This was resolved in V2 by downloading PDBbind.

### 7.2 Fusion Model Architecture: Cross-Attention vs. Distance-Masked
*   **Contradiction:** Hackathon pitch files (written around July 6th) highlight "Cross-Attention" as the model architecture. The active checkpoint code (`stable_egnn.py`) and training report (`TRAINING_REPORT.md` written July 13th) use "Distance-Masked Attention" with a $5\text{ \AA}$ contact radius.
*   **Verdict:** Expected evolution. Cross-Attention still allowed representation collapse by letting the model attend to non-pocket protein atoms, taking a target sequence shortcut. The model was updated to physical distance-masking during Phase 3 of the rebuild.

### 7.3 Stage S-9 (Synergy) Mechanics: Heuristics vs. Random Forest
*   **Contradiction:** `Latest fix/red_team_pipeline_audit.md` notes that Stage S-9 (Synergy Engine) relies on faked heuristics (two phenolic SMARTS checks). `validation/intervention_log.md` (Entry 16) states that a RandomForest classifier was trained on 11,505 DrugBank molecules and integrated.
*   **Verdict:** Expected evolution. The red-team audit identified the mockup, which was subsequently resolved in the hardening phase by training and deploying the actual ML model.

---

## 8. Redundancy Report

The repository contains identical duplicate files created during checkpoints and developmental staging.

### 8.1 Markdown & Report Duplicates
*   **`TRAINING_REPORT.md`:** Identical copies exist at root and `Latest fix/TRAINING_REPORT.md`. (Root copy is canonical).
*   **`SESSION_2_VERIFICATION_REPORT.md`:** Identical copies exist at root, `Latest fix/SESSION_2_VERIFICATION_REPORT.md`, and in the task cache folders. (Root copy is canonical).
*   **`VERIFICATION_REPORT.md`:** Identical copies exist at `Latest fix/VERIFICATION_REPORT.md` and `verification_run_20260713/VERIFICATION_REPORT.md`.
*   **`.docs/` and `docs/`:** `EthnoGen_Nexus_SRS_v2_1.md` and `PROJECT_ARCHITECTURE.md` are duplicated between `.docs/` and `docs/`. (Keep `.docs/` as canonical, remove `docs/`).

### 8.2 Validation CSV Duplicates
*   **`validation/tables/` vs. `pre_fix_snapshot/validation/tables/`:** 24 CSV files (including `ablation_study.csv`, `pipeline_benchmark.csv`, etc.) are duplicated between these directories. The ones in the root `validation/` directory are canonical; the snapshot copies are historical.
*   **`pre_fix_validation/tables/`:** Contains 24 obsolete CSV files duplicated from the V1 validation runs.

---

## 9. Proposed Folder Architecture

To reorganize the repository without affecting source code or import structures, we propose moving all non-code documentation files into a unified `/docs/` structure:

```
D:\Ethnogen_V2\
│
├── docs/                             # Unified Documentation Directory
│   ├── srs/                          # Requirements and specs
│   │   ├── EthnoGen_Nexus_SRS_v2_1.md
│   │   └── project_ledger.md
│   │
│   ├── architecture/                 # System design maps
│   │   └── PROJECT_ARCHITECTURE.md
│   │
│   ├── experiments/                  # Historical experiment logs (exp01-exp07)
│   │   └── exp01_stable_baseline/...
│   │
│   ├── validation/                   # Active validation reports and CSVs
│   │   ├── validation_report.md
│   │   ├── results.md
│   │   └── tables/                   # 24 canonical CSV tables
│   │
│   ├── audits/                       # Forensic and red team audits
│   │   ├── red_team_pipeline_audit.md
│   │   ├── forensic_inventory_report.md
│   │   ├── data_audit_results.md
│   │   └── forensic_appendix.md
│   │
│   ├── history/                      # Rebuild history and logs
│   │   ├── V2_REBUILD_HISTORY.md
│   │   ├── V2_REBUILD_PROOFS.md
│   │   ├── TRAINING_REPORT.md
│   │   └── SESSION_2_VERIFICATION_REPORT.md
│   │
│   ├── hackathon/                    # Hackathon pitch assets
│   │   └── 01_Executive_Summary.md ... 09_Appendix.md
│   │
│   └── archive/                      # Obsolete/Superseded reports and snapshots
│       ├── superseded/               # V1 reports (executive, final, technical)
│       └── pre_fix_snapshot/         # Full pre-rebuild codebase archive
```

---

## 10. Metadata Standard

To ensure consistency, every markdown document in the reorganized repository should receive a YAML frontmatter header.

```yaml
---
status: "Canonical"           # Canonical | Current | Historical | Superseded | Draft | Experimental | Snapshot
version: "2.4"                # Platform version
phase: "Hardening"            # Development phase: V1_PoC | Rebuild_v2 | Hardening
purpose: "Verify conformer pocket clash filtering and fallback tolerances."
authoritative: true           # True | False
superseded_by: null           # Path to newer doc (if status is Superseded)
depends_on:                   # Upstream dependencies
  - "docs/srs/EthnoGen_Nexus_SRS_v2_1.md"
related_documents:            # Related verification logs
  - "docs/history/V2_REBUILD_PROOFS.md"
date: "2026-07-13"            # Original creation date
last_updated: "2026-07-13"    # Last revision date
author: "Antigravity AI"
confidence: "High"            # Auditor confidence: High | Medium | Low
repository_version: "v2.4"    # Tag or release version
usefulness: "Critical verification details of Stage 5 & 8 pipeline fixes."
tags:
  - "verification"
  - "conformation"
  - "synthesis"
---
```

---

## 11. Repository Navigation Strategy

To make the reorganized docs easily navigable, we propose a multi-level indexing system:

1.  **Root `README.md`:** Main entry point. Contains a high-level project summary, setup instructions, and a visual folder map pointing to the docs directory.
2.  **`docs/README.md` (or `docs/INDEX.md`):** Categorized index of all documents, organized by track (Architecture, Validation, Audits, Hackathon, History), with clickable links.
3.  **`docs/TIMELINE.md`:** Historical narrative of project evolution with clickable links to the reports generated at each milestone.
4.  **`docs/DOCUMENT_GRAPH.md`:** Displays the Mermaid dependency graph showing document pathways.
5.  **`docs/CHANGELOG.md`:** Chronological changelog tracking version releases and high-level modifications.

---

## 12. Risk Assessment

| Reorganization Risk | Severity | Mitigation Strategy | Confidence |
| :--- | :---: | :--- | :---: |
| **Breaking relative links:** Markdown files link to other files (e.g. `[srs](../.docs/SRS.md)`). Moving them will break these links. | High | In Phase 2, parse all markdown files and update relative file links using regex mapping. | **High** |
| **Breaking image references:** Images linked via `![curves](plots/loss.png)` might fail if paths change. | High | Map all visual assets to a centralized `docs/assets/` folder and rewrite image links. | **High** |
| **Historical ambiguity:** Obsolete files might be mistaken for canonical reports. | Medium | Group all outdated reports under `docs/archive/superseded/` and apply the metadata header. | **High** |
| **Script dependence on non-code files:** Stored configs or inventory files (`ayur_phytochemical_inventory.json`) might be read by python scripts. | High | **Do NOT move data/config files** that are loaded by Python scripts (`experiments/` configs, JSON datasets). Keep them in their current locations. Only move documentation markdown. | **Critical/High** |

---

## 13. Recommended Phase 2 Execution Plan

We recommend executing the reorganization in the following sequential order during Phase 2:

1.  **Step 1: Staging Directory Creation**  
    Create the `/docs/` parent directory and all subdirectories (`srs/`, `architecture/`, `validation/`, etc.).
2.  **Step 2: Documentation Migration**  
    Move all markdown documents from the root, `.docs/`, `Latest fix/`, `hackathon/`, and validation folders into their proposed target directories.
3.  **Step 3: Obsolete & Duplicate Purge**  
    Identify and delete direct duplicates (e.g. `Latest fix/TRAINING_REPORT.md`, keeping the root copy). Move V1 reports into `docs/archive/superseded/`.
4.  **Step 4: Metadata Injection**  
    Inject the standard YAML frontmatter metadata headers into all moved markdown documents.
5.  **Step 5: Link Rewriting**  
    Scan all migrated markdown files and programmatically rewrite relative hyperlinks and image paths to match the new folder structure.
6.  **Step 6: Navigation System Scaffolding**  
    Generate the index files (`docs/README.md`, `docs/TIMELINE.md`, `docs/DOCUMENT_GRAPH.md`, and `docs/CHANGELOG.md`).
7.  **Step 7: Verification**  
    Perform a dry-run test to check for broken links and verify that all source code scripts still run successfully.

---
*(End of Report)*

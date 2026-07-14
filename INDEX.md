# 🧭 EthnoGen Nexus: Master Documentation Index

Welcome to the EthnoGen documentation archive. This file serves as the entry point for understanding the system's requirements, technical architecture, validation history, experiments, and hackathon collateral.

---

## 🗺️ Documentation Directory Map

All project documentation has been consolidated under the `/docs/` directory to preserve code integrity while offering clear paths to every piece of the project's history.

```
D:\Ethnogen_V2\docs\
├── srs/                  # Active System Requirements & Database contracts
├── architecture/         # High-level pipeline design maps
├── experiments/          # Conclusions of V2 target splitting experiments
├── validation/           # Active validation reports & raw metrics tables
├── audits/               # Adversarial and forensic audit reports
├── hackathon/            # Slide decks and brochure submissions
├── history/              # Rebuild chronicles, training reports, and migration logs
├── references/           # Execution guidelines and agent instructions
└── archive/              # Superseded V1 reports and codebase backups
```

---

## 🚀 Recommended Reading Paths

### 1. For a New Researcher (Getting Started)
*   **What is EthnoGen?** Read the [Project Overview](file:///D:/Ethnogen_V2/docs/hackathon/02_Project_Overview.md) and [Executive Summary](file:///D:/Ethnogen_V2/docs/hackathon/01_Executive_Summary.md).
*   **System Specifications:** Read the [System Requirements Specification v2.1](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md) to understand stages S-1 through S-9.
*   **Pipeline Design:** See the [Project Architecture Map](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md).

### 2. For an Auditor (Checking Technical Validity)
*   **Rebuild Proofs:** Check [V2_REBUILD_PROOFS.md](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md) for checkpoint hashes, parameter counts, and training metrics.
*   **Training & Benchmarks:** Read the [V2 Checkpoint Training Report](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md) to see metrics across scaffold splits.
*   **Pipeline Hardening:** Read [SESSION_2_VERIFICATION_REPORT.md](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md) for detailed proof of S-8 and S-5 fixes.
*   **Adversarial Audits:** Inspect the [Red Team Pipeline Audit](file:///D:/Ethnogen_V2/docs/audits/red_team_pipeline_audit.md) which highlights resolved vulnerabilities.
*   **Intervention Trail:** Trace all 18 entries in the persistent [Intervention Log](file:///D:/Ethnogen_V2/docs/history/intervention_log.md).

### 3. For a Historian (Understanding the V1 to V2 Rebuild)
*   **Representation Collapse Discovery:** Read [forensic_appendix.md](file:///D:/Ethnogen_V2/docs/audits/forensic_appendix.md) and [data_audit_results.md](file:///D:/Ethnogen_V2/docs/audits/data_audit_results.md).
*   **Timeline of Rebuild:** Read [TIMELINE.md](file:///D:/Ethnogen_V2/TIMELINE.md) and [v2_rebuild_logbook](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_HISTORY.md).
*   **Legacy Snapshots:** Inspect the full pre-rebuild codebase in the [Snapshot Directory](file:///D:/Ethnogen_V2/docs/archive/snapshots/pre_fix_snapshot).

---

## 🗂️ Complete Document Index by Authority

### Canonical (Authoritative & Current)
*   [EthnoGen Nexus SRS v2.1](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md) — System requirements contract.
*   [Database Contract Schema](file:///D:/Ethnogen_V2/docs/srs/project_ledger.md) — SQL ledger details.
*   [Project Architecture Map](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md) — Data flow diagram.
*   [Validation Plan](file:///D:/Ethnogen_V2/docs/validation/validation_plan.md) — Validation criteria.
*   [Validation Report](file:///D:/Ethnogen_V2/docs/validation/validation_report.md) — Embedding dimensions evaluation.
*   [Validation Results](file:///D:/Ethnogen_V2/docs/validation/results.md) — Baseline metrics.
*   [V2 Checkpoint Training Report](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md) — Trained GNN performance metrics ($r = 0.5661$).
*   [Hardened Pipeline Verification Report](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md) — Verification of Stage 5 and 8 fixes.
*   [V2 Rebuild Chronicle](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_HISTORY.md) — Logbook.
*   [V2 Rebuild Proofs](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md) — Code diffs, verification runs, and hashes.
*   [Persistent Intervention Log](file:///D:/Ethnogen_V2/docs/history/intervention_log.md) — Chronicle of interventions 1-18.
*   [Hackathon Submissions](file:///D:/Ethnogen_V2/docs/hackathon/) — 9 slide deck documents.

### Historical (Contextual Artifacts)
*   [Codebase Review Notes](file:///D:/Ethnogen_V2/docs/audits/codebase_review.md) — Analysis of V1 representation collapse.
*   [Data Audit & Bias Analysis](file:///D:/Ethnogen_V2/docs/audits/data_audit_results.md) — Bias and categorical key diagnostics.
*   [Forensic Appendix](file:///D:/Ethnogen_V2/docs/audits/forensic_appendix.md) — SVD and PCA evaluations.
*   [Forensic Inventory Report](file:///D:/Ethnogen_V2/docs/audits/forensic_inventory_report.md) — Details early metrics errors.
*   [UI Bug Report](file:///D:/Ethnogen_V2/docs/audits/UI_BUG_REPORT.md) — Dev UI logs.
*   [Salvage Notes](file:///D:/Ethnogen_V2/docs/references/SALVAGE_NOTES.md) — Legacy split isolation keys.
*   [Master Project Dossier](file:///D:/Ethnogen_V2/docs/references/MASTER_PROJECT_DOSSIER.md) — Inventories and schemas.

### Superseded (Historical Interest Only)
*   [V1 Executive Report](file:///D:/Ethnogen_V2/docs/archive/superseded/executive_report.md) — Superseded by rebuild histories.
*   [V1 Technical Report](file:///D:/Ethnogen_V2/docs/archive/superseded/technical_report.md) — Superseded by Hackathon Technical Report.
*   [V1 Final Report](file:///D:/Ethnogen_V2/docs/archive/superseded/final_report.md) — Superseded by verification reports.
*   [Pre-fix Validation Results](file:///D:/Ethnogen_V2/docs/archive/superseded/pre_fix_validation_results.md) — Superseded by rebuilt validation.

---
*For a detailed timeline of events, see [TIMELINE.md](file:///D:/Ethnogen_V2/TIMELINE.md).*  
*For document relations and visual graphs, see [DOCUMENT_MAP.md](file:///D:/Ethnogen_V2/DOCUMENT_MAP.md).*  
*For the list of file movements, check the [Migration Log](file:///D:/Ethnogen_V2/docs/history/migration_log.md).*

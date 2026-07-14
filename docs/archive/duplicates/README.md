# docs/archive/duplicates/ — Explicit Duplicate Resolution Register

This directory holds **all known duplicate copies** of documents that existed in more than one location in the repository at the time of the Phase 2 reorganization. Every file here has a single **canonical (authoritative) copy** elsewhere in the repository.

**This is NOT a staging area. This is the permanent archive of resolved duplicates.** Each duplicate is explicitly mapped to its canonical location below. No file here should be treated as authoritative.

---

## Resolution Table

| File in this directory | Why it existed | Canonical copy (authoritative) | Notes |
| :--- | :--- | :--- | :--- |
| `Latest_fix_TRAINING_REPORT.md` | Copied into `Latest fix/` staging cache during GNN training run on 2026-07-13. | **[docs/history/TRAINING_REPORT.md](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md)** | Identical content. Duplicate retained for provenance. |
| `Latest_fix_SESSION_2_VERIFICATION_REPORT.md` | Copied into `Latest fix/` staging cache during S-8/S-5 hardening on 2026-07-13. | **[docs/history/SESSION_2_VERIFICATION_REPORT.md](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md)** | Identical content. Duplicate retained for provenance. |
| `Latest_fix_VERIFICATION_REPORT.md` | An earlier verification report placed in `Latest fix/` staging during initial pipeline audit. | **[docs/history/SESSION_2_VERIFICATION_REPORT.md](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md)** | Older version; superseded by Session 2 report. |
| `Latest_fix_v2_rebuild_logbook.md` | The active rebuild logbook that lived in `Latest fix/` staging. Promoted to canonical location. | **[docs/history/V2_REBUILD_HISTORY.md](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_HISTORY.md)** | Canonical is the promoted root copy with same content. |
| `Latest_fix_v2_rebuild_plan.md` | The active rebuild checklist that lived in `Latest fix/` staging. | **[docs/history/V2_REBUILD_HISTORY.md](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_HISTORY.md)** | Rebuild plan; subsumed by history chronicle. |
| `Latest_fix_intervention_log.md` | Intervention log copy that was staged in `Latest fix/` in parallel with the canonical log in `validation/`. | **[docs/history/intervention_log.md](file:///D:/Ethnogen_V2/docs/history/intervention_log.md)** | Canonical is the history copy (migrated from `validation/`). |
| `verification_run_20260713_VERIFICATION_REPORT.md` | A verification report output from the `verification_run_20260713/` run directory. | **[docs/history/SESSION_2_VERIFICATION_REPORT.md](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md)** | Older run output; superseded by Session 2 report. |
| `docs_EthnoGen_Nexus_SRS_v2_1.md` | A duplicate of the SRS that was present in `docs/` (a flat folder) alongside the authoritative copy in `.docs/`. | **[docs/srs/EthnoGen_Nexus_SRS_v2_1.md](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md)** | Duplicate from old flat `docs/` layout. |
| `docs_PROJECT_ARCHITECTURE.md` | A duplicate of the architecture map present in flat `docs/` alongside the authoritative `.docs/` copy. | **[docs/architecture/PROJECT_ARCHITECTURE.md](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md)** | Duplicate from old flat `docs/` layout. |

---

## Duplicate Resolution Policy

Every file in this directory has been explicitly resolved as follows:
1. **One canonical copy** identified (linked in the table above).
2. This copy is the **unambiguous historical duplicate**, preserved unmodified.
3. The canonical copy is the **single source of truth** for future reference.

Files in this directory:
- **Must not** be edited or updated.
- **Must not** be used as references in new documentation.
- **Will not** be deleted — they are permanent provenance records.
- **Are explicitly marked** as historical duplicates with clear canonical paths.
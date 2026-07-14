---
title: "EthnoGen V1 Salvage Notes & Split Isolation Keys"
status: "Historical"
version: "1.0"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: null
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["history", "data-salvage", "splits"]
---

# Salvage Notes

The following files/modules are known good, safe to reuse as-is:
- `src/ethnogen_nexus/splits/random.py`
- `src/ethnogen_nexus/splits/scaffold.py`
- `src/ethnogen_nexus/splits/protein.py`
- `src/ethnogen_nexus/splits/protein_scaffold.py`
- `validation/reproducibility/test_reproducibility.py`
- `validation/reproducibility/run_statistics.py`
- `results/data_dumps/ten_negative_controls.csv` (as a reference format only, not as valid data)
- `validation/egnn/forensic_deep_audit.py` and `run_forensic_audit.py` (methodology/structure only — these scripts must be re-pointed at the new StableEGNN checkpoint and re-run fresh, never reused with old outputs)

The following files correspond to either the pre-fix model or the untrained random-head run, and must be regenerated only. Do not reuse:
- every CSV/table under `validation/tables/`
- every figure under `validation/figures/`
- every file under `post_fix_validation/` (pre-cleanup)

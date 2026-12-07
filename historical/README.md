# Historical Evidence Archive

These directories are **immutable forensic records**. Do not modify, delete, or use their
numerical claims as inputs to the final paper.

| Directory | Purpose | Scientific status |
|---|---|---|
| `../EVAL/` | First evaluation round | Historical |
| `../EVAL2/` | Second evaluation round | Historical |
| `../EVAL3/` | Third evaluation round | Historical |
| `../EVAL4/` | Fourth evaluation round — contains homology leakage | Historical — LEAKAGE CONFIRMED |
| `../FINAL_VERIFY/` | Forensic audit of EVAL4 — confirmed leakage, validated methodology | Forensic verdict |

## Why EVAL4 cannot be used as the paper source

- `EVAL4/eval4_recheck/eval4_actual_leakage.csv` documents seed 42→3, 43→7, 44→4
  real protein-group overlaps, despite EVAL4's own split gate reporting 0.
- Root cause: EVAL4 used 3-character PDB ID prefixes as protein proxies, not real
  biological sequences. The cluster IDs in `homology_clusters_90.csv` are of the form
  `HOMOLOGY_90_2r5` — derived from PDB ID truncation, not sequence similarity.
- The three "seed" training scripts are byte-for-byte identical. They represent one
  trained model evaluated on three different test populations, not three independent
  trainings.

## What FINAL_VERIFY established (safe to carry forward)

- Real protein sequences can be extracted from the raw PDBs (validated on 100 complexes).
- 5Å physical contact distances correctly identify contacting chains.
- The bipartite protein×scaffold connected-component graph construction is sound.
- SE(3) invariance and 3D geometry dependence results are paper-safe.

## Source of truth for the paper

`D:\Ethnogen_V2\final_research\evidence\` — populated by the final research pipeline.
Every paper number traces back to that directory.

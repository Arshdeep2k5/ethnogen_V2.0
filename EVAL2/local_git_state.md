# EVAL2 Local Git State

**Recorded:** 2026-09-23T20:30 IST

## Branch
- Current: main
- HEAD: fdd0e5a1a6d6fd4c19d9a09f323ce9d82a6ab4ca
- Remote: origin/main
- Commit message: feat(screen): lower thresholds to pKd>=5.0, Vina<=-7.0 to capture true 10uM hits

## Recent Commits
```
fdd0e5a (HEAD -> main) feat(screen): lower thresholds to pKd>=5.0, Vina<=-7.0 to capture true 10uM hits
2f880fd perf(S-5): drop prescreen to >3 rings, >50 heavy atoms
ab30ba3 perf(S-5): tighten complexity prescreen to >5 rings or >60 atoms
81d6306 perf(S-5): ring/atom complexity pre-screen + retries 30->5; relax gates to pKd>=6.5 / Vina<=-7.5
e81238f fix(S-5): add 5-second strict timeout to ETKDG embedding to prevent macrocycle hangs
```

## Working Tree Status
```
 M run_overnight_production.py
?? .chronos/
?? ETHNOGEN_V2_CURRENT_MANIFEST.json
?? ETHNOGEN_V2_LOCAL_FORENSIC_AUDIT.md
?? EVAL/
?? ayur_phytochemical_inventory.json
?? biothon2026_demo_audit.md
```

## Local-Only / Untracked Files
All files under `EVAL/` and `EVAL2/` are local-only (not pushed to GitHub).

## Staged Changes
None (no `git diff --cached` output).

## Modified Files
- `run_overnight_production.py` — modified but not staged

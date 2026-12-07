# EVAL2 — EthnoGen V2 Corrected Evaluation Package

**Version:** EVAL2
**Date:** 2026-09-24
**Status:** COMPLETE

## Purpose
EVAL2 corrects three methodological weaknesses from EVAL:
1. Three-seed: truly independent training runs (not frozen checkpoint re-evaluated).
2. Scaffold grouping: canonical SMILES strings (eliminates Python object identity bugs).
3. Protein grouping: normalized sequences (not PDB IDs), ensuring no sequence leakage.

## Key Files
- ENVIRONMENT.md: Exact runtime environment
- FINAL_EVAL2_SUMMARY.md: Complete summary of all experiments
- PAPER_EVIDENCE_RAW.md: Paper-ready claim-to-evidence matrix
- EVAL2_MANIFEST.json: Machine-readable complete manifest
- hashes/SHA256SUMS.txt: File integrity verification
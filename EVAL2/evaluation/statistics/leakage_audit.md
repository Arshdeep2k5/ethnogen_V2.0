# EVAL2 Comprehensive Data Leakage Audit

**Date:** 2026-09-23

## Objective
Audit train/validation/test partitions across seeds 42, 43, and 44 for multi-modal data leakage.

### Seed 42 Leakage Summary

- **Total Partitioned Samples:** 2400 (Train=1960, Val=251, Test=189)
- **Complex Duplication:** Train-Val=0, Train-Test=0, Val-Test=0
- **Protein Sequence Leakage:** Train-Val=0, Train-Test=0, Val-Test=0
- **Murcko Scaffold Leakage:** Train-Val=0, Train-Test=0, Val-Test=0
- **Canonical SMILES Overlap:** Train-Val=0, Train-Test=0, Val-Test=0
- **Status:** PASSED (Zero Leakage)

### Seed 43 Leakage Summary

- **Total Partitioned Samples:** 2354 (Train=1920, Val=161, Test=273)
- **Complex Duplication:** Train-Val=0, Train-Test=0, Val-Test=0
- **Protein Sequence Leakage:** Train-Val=0, Train-Test=0, Val-Test=0
- **Murcko Scaffold Leakage:** Train-Val=0, Train-Test=0, Val-Test=0
- **Canonical SMILES Overlap:** Train-Val=0, Train-Test=0, Val-Test=0
- **Status:** PASSED (Zero Leakage)

### Seed 44 Leakage Summary

- **Total Partitioned Samples:** 2463 (Train=2094, Val=174, Test=195)
- **Complex Duplication:** Train-Val=0, Train-Test=0, Val-Test=0
- **Protein Sequence Leakage:** Train-Val=0, Train-Test=0, Val-Test=0
- **Murcko Scaffold Leakage:** Train-Val=0, Train-Test=0, Val-Test=0
- **Canonical SMILES Overlap:** Train-Val=0, Train-Test=0, Val-Test=0
- **Status:** PASSED (Zero Leakage)

## Conclusion
All three evaluation splits satisfy strict double-disjoint constraints with zero identity leakage across protein sequences and scaffold groups.
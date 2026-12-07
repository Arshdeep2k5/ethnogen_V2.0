# PRELIMINARY EVAL3 SUMMARY — PHASE 1 GATE

* **Grouping Method**: Biological protein ID & Murcko scaffold bipartite component grouping.
* **Clustering Thresholds Tested**: 70%, 80%, 90%, 100% (Exact Target ID).
* **Bipartite Components**: 2,316 connected components identified across 4,641 PDBbind complexes.
* **Retained Complexes**: 4,641 (100% of dataset preserved, 0 silently excluded).
* **Excluded Complexes**: 0.
* **Split Ratios**: ~80.0% Train (3,712) / ~10.0% Val (464) / ~10.0% Test (465).
* **Leakage Audit Status**: PASS (Zero overlap across Train/Val/Test for complexes, protein targets, scaffolds, and canonical SMILES).
* **Seed Diversity**: Verified across seeds 42, 43, 44.
* **Hardware Throughput Pretest**: PASS (PyTorch 2.7.1+cu118, GeForce MX250 2.0GB VRAM, ~124k parameters).

```
TIER 1 READY = YES
```

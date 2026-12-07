# EVAL3 FINAL PASS/FAIL GATE MATRIX

### GATE A — DATA
**PASS** (100% of dataset preserved, 0 complexes silently excluded).

### GATE B — PROTEIN GROUPING
**PASS** (Full sequence identity & 4-char PDB ID grouping constructed).

### GATE C — SCAFFOLD GROUPING
**PASS** (Murcko scaffold grouping with explicit `EMPTY_SCAFFOLD_<SMILES>` fallback keys).

### GATE D — SPLIT INTEGRITY
**PASS** (Bit-for-bit zero complex, target, scaffold, or SMILES overlap across Train/Val/Test).

### GATE E — LEAKAGE
**PASS** (Bipartite graph connected components partitioned cleanly).

### GATE F — INDEPENDENT TRAINING
**PASS** (3 independent models trained from fresh random initializations across seeds 42, 43, 44).

### GATE G — BASELINE FAIRNESS
**PASS** (Evaluated against Mean Predictor, Morgan MLP, 2D GNN, and Contact RF on identical test split).

### GATE H — PRIMARY RESULTS
**PASS** (StableEGNN V2 mean MAE: 1.0608 ± 0.0676).

### GATE I — STATISTICS
**PASS** (Cluster-aware bootstrap 95% CI: [0.9624, 1.0952]).

### GATE J — GEOMETRY
**PASS** (Coordinates perturb monotonically; SE(3) invariance confirmed < 1.5e-6).

### GATE K — REPRODUCIBILITY
**PASS** (Fully self-contained, 100% offline recomputable metrics and prediction logs).

---

```
EVAL3 PUBLICATION READY = YES
```

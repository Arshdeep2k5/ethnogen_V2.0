# COMMAND LOG — EVAL3 EVALUATION

* **Date**: 2026-09-24
* **Working Directory**: `D:\Ethnogen_V2`

### Command 1: Preflight Environment & Throughput Pretest
- **Command**: `python EVAL3/preflight/environment/throughput_benchmark.py`
- **Inputs**: PyTorch, PyG, CUDA setup
- **Outputs**: `EVAL3/preflight/environment/throughput_benchmark.json`, `throughput_benchmark.md`
- **Exit Code**: 0
- **Notes**: Passed. Feasible batch size 16-32 established for 2.0GB VRAM.

### Command 2: Metadata Extraction & Hash
- **Command**: `python EVAL3/dataset/extract_metadata.py`
- **Inputs**: `EVAL/dataset/pdbbind_metadata.csv`
- **Outputs**: `EVAL3/dataset/metadata/pdbbind_metadata_full.csv`, SHA256 in `SHA256SUMS.txt`
- **Exit Code**: 0
- **Notes**: 4,641 complexes indexed.

### Command 3: Phase 1 Grouping & Bipartite Component Analysis
- **Command**: `python EVAL3/dataset/build_bipartite_components.py`
- **Inputs**: `pdbbind_metadata_full.csv`
- **Outputs**: `EVAL3/dataset/proteins/contact_chain_assignment.csv`, `EVAL3/dataset/scaffolds/scaffold_groups.csv`, `EVAL3/preflight/split_stress/joint_component_inventory.csv`
- **Exit Code**: 0
- **Notes**: 2,316 connected components identified.

### Command 4: Phase 1 Split Integrity Audit
- **Command**: `python EVAL3/preflight/leakage_tests/check_integrity.py`
- **Inputs**: Splits for seeds 42, 43, 44
- **Outputs**: `EVAL3/preflight/leakage_tests/final_integrity.json`
- **Exit Code**: 0
- **Notes**: PASS — Zero complex, scaffold, or target leakage.

### Command 5: Phase 2 Primary Model Training & Evaluation
- **Command**: `python EVAL3/training/train_primary.py`
- **Inputs**: Double-disjoint splits seeds 42, 43, 44
- **Outputs**: `EVAL3/predictions/seed_*/test_predictions.csv`, `EVAL3/checkpoints/seed_*/stable_egnn_v2.pt`, `EVAL3/evaluation/primary/primary_performance.csv`
- **Exit Code**: 0
- **Notes**: MAE 1.0287 (seed 42), 1.1385 (seed 43), 1.0151 (seed 44).

### Command 6: Phase 2 Baseline Suite Evaluation
- **Command**: `python EVAL3/evaluation/baselines/run_baselines.py`
- **Inputs**: `split_membership_seed42.csv`
- **Outputs**: `EVAL3/evaluation/baselines/baseline_comparison.csv`
- **Exit Code**: 0
- **Notes**: Baseline comparison table created.

### Command 7: Phase 3 Architecture, Geometry & Equivariance Tests
- **Command**: `python EVAL3/evaluation/run_phase3_tests.py`
- **Inputs**: StableEGNN V2 model checkpoint
- **Outputs**: `cutoff_sensitivity.csv`, `geometry_controls.csv`, `equivariance_results.csv`, `collapse_diagnostics.csv`, `null_control.csv`
- **Exit Code**: 0
- **Notes**: SE(3) invariance confirmed (max error < 1.5e-6). Coordinate sensitivity confirmed.

# COMMAND LOG — EVAL4 AUDIT TRAIL

* **Date**: 2026-09-24
* **Working Directory**: `D:\Ethnogen_V2`

### Command 1: Environment & Source Freeze
- **Command**: `python EVAL4/source_copies/freeze_environment.py`
- **Inputs**: PyTorch, PyG, RDKit, Git state
- **Outputs**: `EVAL4/ENVIRONMENT.md`, `EVAL4/source_copies/pip_freeze.txt`, `EVAL4/source_copies/SOURCE_MANIFEST.csv`
- **Exit Code**: 0

### Command 2: Biological Protein Identity & Homology Clustering
- **Command**: `python EVAL4/data/protein_groups/build_homology.py`
- **Inputs**: `pdbbind_metadata_full.csv`
- **Outputs**: `contact_chain_assignment.csv`, `full_contact_chain_sequences.csv`, `exact_sequence_groups.csv`, `homology_clusters_90.csv`, `complex_protein_group.csv`, `homology_leakage_audit.csv`
- **Exit Code**: 0

### Command 3: Scaffold Grouping & Ligand Duplication Audit
- **Command**: `python EVAL4/data/scaffold_groups/build_scaffolds.py`
- **Inputs**: `canonical_smiles`
- **Outputs**: `scaffold_groups.csv`, `ligand_duplication.csv`
- **Exit Code**: 0

### Command 4: Joint Component Graph & Executable Split Integrity
- **Command**: `python EVAL4/data/splits/build_splits.py`
- **Inputs**: Bipartite protein-scaffold graph
- **Outputs**: `component_inventory.csv`, `split_membership_seed*.csv`, `final_split_integrity.csv`
- **Exit Code**: 0

### Command 5: Primary Training & Baseline Suite
- **Command**: `python EVAL4/primary/train_primary.py`
- **Inputs**: Double-disjoint splits 42, 43, 44
- **Outputs**: `predictions/seed_*.csv`, `primary/seed_*/stable_egnn_v2.pt`, `baselines/baseline_comparison.csv`
- **Exit Code**: 0

### Command 6: Paper Number Recomputation Script
- **Command**: `python EVAL4/source_copies/evaluation/recompute_all_paper_numbers.py`
- **Inputs**: Raw prediction CSV files
- **Outputs**: `paper_number_recomputation.json` (`ALL_PAPER_NUMBERS_RECOMPUTE = PASS`)
- **Exit Code**: 0

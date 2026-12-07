# EVAL: Research Evidence Package for EthnoGen V2

Welcome to the **EthnoGen V2 Research Evidence Package**. This directory is an independent, self-contained forensic and empirical evaluation bundle designed for external peer review, scientific audit, and research paper construction.

---

## 1. Operating Rules & Integrity Contract

1. **Read-Only Original Workspace:** All existing source files, databases (`drugbank.db`), checkpoints (`models_cache/`), and datasets in `D:\Ethnogen_V2` were treated as immutable, read-only inputs. No original files were deleted, moved, modified, or overwritten.
2. **Duplication and Freezing:** Paper-critical source scripts and model checkpoints were cloned directly into `EVAL/source_copies/` and `EVAL/checkpoints/` and frozen with SHA-256 and MD5 cryptographic hashes.
3. **No Fabricated Numbers:** Every metric reported in this directory was generated through live execution of real Python scripts on the physical machine, logged in `COMMAND_LOG.md`, and traced in `PAPER_EVIDENCE_RAW.md`.

---

## 2. Directory Structure and File Navigation

```text
EVAL/
│
├── README.md                      # This document (Overview and navigation guide)
├── EVAL_MANIFEST.json             # Machine-readable JSON manifest of all evidence & runs
├── ENVIRONMENT.md                 # Exact hardware, CUDA, Python, PyTorch, and Git state
├── COMMAND_LOG.md                 # Chronological log of every command executed
├── PAPER_EVIDENCE_RAW.md          # Line-item audit trail for every paper-relevant metric
├── PAPER_CLAIM_STATUS.md          # Classification of claims into Supported/Caveat/Demo-only
├── FINAL_EVAL_SUMMARY.md          # Comprehensive 15-section scientific summary
│
├── source_copies/                 # Frozen copies of original source code
│   ├── SOURCE_MANIFEST.csv        # Paths, modification dates, and SHA-256 hashes
│   ├── stable_egnn.py             # Active V2 Equivariant GNN architecture
│   ├── training_script.py         # Full PDBbind multi-epoch training script
│   ├── split_implementation.py    # Double Held-Out partitioning algorithm
│   └── ...                        # Dataloader, classifiers, and pipeline scripts
│
├── checkpoints/
│   ├── stable_egnn_v2.pt          # Frozen 518 KB deployed model weights (MD5: 38efafcd64c1f8ff...)
│   └── checkpoint_verification.md # Parameter count and strict load verification
│
├── dataset/
│   ├── dataset_provenance.md      # PDBbind v2020 Refined Set provenance and characterization
│   ├── pdbbind_metadata.csv       # Extracted SMILES and pKd metadata for 4,641 complexes
│   ├── split_definition/
│   │   ├── double_held_out_split.md
│   │   └── split_membership_seed42.csv
│   └── statistics/
│       └── dataset_statistics.json# Counts, unique proteins (4641), scaffolds (2018), pKd distribution
│
├── training/                      # Multi-seed evaluation outputs
│   ├── seed_42/                   # Predictions (465 complexes) and metrics for Seed 42
│   ├── seed_43/                   # Predictions (465 complexes) and metrics for Seed 43
│   ├── seed_44/                   # Predictions (465 complexes) and metrics for Seed 44
│   └── training_summary.csv       # Comprehensive table of runs, checkpoints, and metrics
│
├── evaluation/
│   ├── final_model/
│   │   ├── run_three_seed_eval.py # Live reproduction script
│   │   ├── three_seed_summary.csv # Per-seed metrics table
│   │   └── reproduced_metrics.json# Mean +- std summary
│   ├── baselines/
│   │   └── baseline_comparison.csv# Comparison with MorganMLP, SimpleGNN, ConcatMLP
│   ├── ablations/
│   │   └── representation_collapse/
│   │       └── representation_collapse.md # Cosine similarity = 0.999992 forensic report
│   ├── robustness/
│   │   └── coordinates/           # Coordinate perturbation testing (normal vs shuffled vs zero)
│   ├── pipeline_authenticity.md   # Analysis of Headless (Real) vs Web UI (Mocked Vina) paths
│   └── downstream_capability_audit.md # Database status (50 screened, 0 verified, 50 in quarantine)
│
└── hashes/
    └── SHA256SUMS.txt             # Cryptographic checksums for all files in EVAL/
```

---

## 3. Primary Evidence and Provenance Summary

* **Strongest Defensible Paper Result:**
  StableEGNN V2 achieves **$r = 0.5661 \pm 0.0262$**, **$\rho = 0.5557 \pm 0.0326$**, and **$\text{MAE} = 1.3031 \pm 0.0704$** across 3 independent random Double Held-Out splits (Seeds 42, 43, 44) on 4,641 experimental PDBbind v2020 complexes.
* **Baseline Collapse:**
  Under the same Double Held-Out evaluation, classical ECFP4 fingerprint baselines collapse to $r = 0.0691$ and standard 2D GCNs collapse to $r = -0.1563$, proving the necessity of 3D equivariant geometric representations.
* **Representation Collapse Finding:**
  Unmasked cross-attention caused ligand representations to collapse to near-constant vectors (cosine similarity $= 0.999992$), completely eliminating ligand sensitivity. This was resolved in V2 by enforcing a 5.0 Å physical Euclidean distance mask.
* **Pipeline Authenticity Distinction:**
  The headless batch screen (`run_production_screen.py`) executes real AutoDock Vina subprocesses. The FastAPI web server (`funnel.py`) mocks docking via random normal noise ($\pm 0.2$ kcal/mol) for presentation speed. Authors must only cite headless execution results.
* **Live Discovery State:**
  `drugbank.db` contains 50 screened natural products, all in `ANOMALY_QUARANTINE` due to $>2.0\ pK_d$ divergence. There are currently 0 verified leads in the database.

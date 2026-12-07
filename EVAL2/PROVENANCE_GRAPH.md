# EVAL2 Provenance Graph

```mermaid
flowchart TD
    subgraph Data [Raw PDBbind v2020 Refined Set]
        PDB[4,641 Protein-Ligand 3D Complexes]
        PDB_SDF[Ligand SDF 3D Coordinates]
        PDB_PROT[Protein Pocket 3D Point Clouds]
        PDB_PKD[Experimental Affinity pKd / Ki]
    end

    subgraph Feature_Extraction [Canonical Grouping Protocol]
        PROT_EXTRACT[Normalized Primary Protein Sequence Extraction]
        SCAF_EXTRACT[Canonical Murcko Scaffold Canonical SMILES]
        PROT_GRP[Unique Protein Sequence Groups: Train/Val/Test Disjoint]
        SCAF_GRP[Canonical Murcko Scaffold Groups: Train/Val/Test Disjoint]
    end

    subgraph Splitting [Mathematically Verified Disjoint Splits]
        SPLIT_42[Seed 42 Membership: Disjoint Protein & Scaffold]
        SPLIT_43[Seed 43 Membership: Disjoint Protein & Scaffold]
        SPLIT_44[Seed 44 Membership: Disjoint Protein & Scaffold]
        AUDIT[Automated Split Leakage Audit: 0 Overlap Asserted]
    end

    subgraph Independent_Training [Three Independent Training Runs]
        TRAIN_42[Seed 42: Fresh Init, Adam, lr=3e-4, 25 Epochs]
        TRAIN_43[Seed 43: Fresh Init, Adam, lr=3e-4, 25 Epochs]
        TRAIN_44[Seed 44: Fresh Init, Adam, lr=3e-4, 25 Epochs]
        CKPT_42[Checkpoint: EVAL2/checkpoints/seed_42/stable_egnn_v2_seed42.pt]
        CKPT_43[Checkpoint: EVAL2/checkpoints/seed_43/stable_egnn_v2_seed43.pt]
        CKPT_44[Checkpoint: EVAL2/checkpoints/seed_44/stable_egnn_v2_seed44.pt]
    end

    subgraph Scientific_Audits [Comprehensive Evaluation Protocols]
        BASELINES[Matched Baselines: MorganMLP, SimpleGNN, ConcatMLP]
        ABLATIONS[Ablations: Masked vs Unmasked, Cutoff Sensitivity 3-8A]
        GEOM[Geometric Robustness: Normal vs Shuffled vs Random vs Zero]
        EQUIV[E-n Invariance Sanity: SO3 Rotation & Translation Numerical Stability]
        SUBGROUP[Subgroup & Error Analysis: Quartiles, Heaviest Outliers]
        STATS[Bootstrap 95% CI & Paired Wilcoxon Tests]
    end

    subgraph External_Deliverables [Publication-Grade Research Package]
        PREDS[Raw Predictions CSVs: Seed 42, 43, 44]
        PAPER_EVID[PAPER_EVIDENCE_RAW.md Matrix]
        CLAIM_STATUS[PAPER_CLAIM_STATUS.md Status Taxonomy]
        FINAL_SUMMARY[FINAL_EVAL2_SUMMARY.md with 24 Strict Sections]
        MANIFEST[EVAL2_MANIFEST.json & SHA256SUMS.txt]
    end

    PDB --> PROT_EXTRACT
    PDB --> SCAF_EXTRACT
    PROT_EXTRACT --> PROT_GRP
    SCAF_EXTRACT --> SCAF_GRP

    PROT_GRP --> SPLIT_42 & SPLIT_43 & SPLIT_44
    SCAF_GRP --> SPLIT_42 & SPLIT_43 & SPLIT_44
    SPLIT_42 & SPLIT_43 & SPLIT_44 --> AUDIT

    SPLIT_42 --> TRAIN_42 --> CKPT_42
    SPLIT_43 --> TRAIN_43 --> CKPT_43
    SPLIT_44 --> TRAIN_44 --> CKPT_44

    CKPT_42 & CKPT_43 & CKPT_44 --> BASELINES & ABLATIONS & GEOM & EQUIV & SUBGROUP & STATS
    BASELINES & ABLATIONS & GEOM & EQUIV & SUBGROUP & STATS --> PREDS
    PREDS --> PAPER_EVID & CLAIM_STATUS & FINAL_SUMMARY & MANIFEST
```

## Traceability Summary
Every reported metric in EVAL2 traces directly back to:
`Raw Files` -> `Normalized Protein Sequence / Canonical Scaffold` -> `Disjoint Split Membership` -> `Independent Model Initialization & Checkpoint` -> `Per-sample Prediction` -> `Exact Metric Formula`.

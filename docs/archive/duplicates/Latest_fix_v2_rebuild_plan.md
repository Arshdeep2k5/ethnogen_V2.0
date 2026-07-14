---
title: "Staging Cache Copy: Rebuild Checklist"
status: "Duplicate"
version: "2.0"
phase: "Rebuild_v2"
date_created: "2026-07-13"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: null
depends_on: null
tags: ["duplicate", "cache"]
---

# EthnoGen Nexus: EGNN Rebuild & Recovery Plan

## Phase 1: Deep Clean & Architecture Teardown
- [x] **Gut `runner.py`**: Remove the biased, hardcoded 3-target dataset loader. *(CRITICAL: Preserve the valid splitting logic mapped in `SALVAGE_NOTES.md` such as `splits/protein.py` and `protein_scaffold.py`).*
- [x] **Strip `stable_egnn.py`**: Remove the flawed global `fusion_mode="cross_attention"` that allowed the network to ignore 3D coordinates.
- [x] **Clean Data Directories**: Wipe legacy small-scale embeddings and prepare the `data/egnn_dataset/` folder for a massive external dataset.

## Phase 2: Data Acquisition (The PDBbind Scale-up)
- [x] **Dataset Diversity Target**: Minimum 100 structurally distinct targets across ≥5 protein families (kinases, GPCRs, proteases, nuclear receptors, enzymes).
- [x] **Label Source Decision**: Use **PDBbind refined/core set (real experimental Kd/Ki/IC50 data)** as the primary source to break the Vina-circularity flaw. CrossDocked2020 will only be used as supplementary volume if strictly necessary.
- [x] **Acquire Data**: Locate and download the datasets. *(If datasets are gated or too massive for automated download scripts, request the USER to download and place them in the `data/` folder).*
- [x] **Build New Dataloader**: Write a robust PyTorch Geometric dataloader that handles tens of thousands of diverse target pockets.

## Phase 3: Rebuilding the EGNN (Physics-Informed Architecture)
- [x] **Distance-Capped Attention**: Implement K-Nearest Neighbor (KNN) or radial cutoff distance-masking between the ligand and protein so the network *must* route information through physical contact points.
- [x] **Hard Negative Sampling**: Modify the training loop to feed the model decoy protein pockets, forcing it to learn specific physical interactions.
- [x] **Coordinate Jittering**: Add random Gaussian noise (e.g., $0.1 \text{ \AA}$) to coordinates during training to force the model to rely on robust 3D distances rather than 2D topology.
- [x] **Auxiliary 3D Loss (Optional but recommended)**: Add a loss head that forces the latent space to reconstruct pairwise distances.

## Phase 4: Training & Benchmarking
- [x] **Train the New EGNN**: Run the training pipeline on the massive dataset.
- [x] **Strict Checkpoint Diagnostics**: Print missing/unexpected key counts on every checkpoint load; fail loudly if strict loading doesn't succeed (to prevent random-weight regressions).
- [x] **Validation Tests**: Re-run the Mutagenesis (Alanine Scanning) and Interpretability (Probing) scripts.
- [x] **Approval Gate (Generalization)**: Evaluate on **Double Held-Out (unseen target + unseen scaffold)** as the primary approval metric, not random or scaffold split.
- [x] **Production Integration**: Plug the fixed EGNN back into `stage_6_affinity.py`.

## Phase 5 & 6: Production Hardening & Red Team Vulnerability Fixes
- [x] **S-6 Chemical Blindness Fixed**: RDKit 9-dimensional atomic feature parsing implemented for protein pocket.
- [x] **S-8 Virtual Synthesis Fixed**: RDKit `rxn.RunReactants` implemented for true SMARTS chemical synthesis simulation.
- [x] **S-9 Synergy Heuristics Fixed**: RandomForestClassifier trained on 11,505 real DrugBank pathway inhibitors to infer actual metabolic shielding.
- [x] **S-5 Conformer Clashes Fixed**: Removed vacuum MMFF optimization to preserve un-clashed ETKDG distance bounds.
- [x] **V2 End-to-End Test Passed**: `batch_screen.py` ran seamlessly without geometry mismatches.

## S-8 & S-5 Hardening (Completed 2026-07-13)
- [x] **S-8 Retrosynthesis Routing Hardened**: Added explicit hydrogens (`Chem.AddHs`), retrosynthetic target cleavage partner extraction, and dual reactant order checks. Verified 100% success on 8/8 benchmark cases.
- [x] **S-5 Conformation Clash Hardened**: Implemented pocket atomic coordinates import, pairwise distance calculations, 100 random seed trials, and best-conformer fallback strategy. Verified 100% success on 5 real complexes.

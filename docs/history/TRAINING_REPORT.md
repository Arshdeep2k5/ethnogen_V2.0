---
title: "EthnoGen Nexus V2 Training Report (PDBbind Splits)"
status: "Canonical"
version: "2.0"
phase: "Rebuild_v2"
date_created: "2026-07-13"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: "V1 Training Log"
superseded_by: null
depends_on: "docs/validation/validation_plan.md"
tags: ["history", "training-report", "gnn", "pdbbind"]
---

# EthnoGen Nexus: V2 Checkpoint Training Report

**Verification Date:** 2026-07-13T10:43:34Z  
**Total Training Runtime:** 982.30 seconds  
**Training Device:** cuda  

## 1. Step 1: Data Inventory
- Refined set directory: `D:\Ethnogen_V2\data\pdbbind_v2020\refined-set`
- Total folders found: `5318`
- Successfully parsed complexes: `4641`
- Failed to parse complexes: `675`

### Standalone Loader Verification Examples
- **Example 1:** PDB ID = `2r58`, Ligand Atoms = `12`, Pocket Atoms = `249`, pKd label = `2.0000`
- **Example 2:** PDB ID = `3c2f`, Ligand Atoms = `22`, Pocket Atoms = `484`, pKd label = `2.0000`
- **Example 3:** PDB ID = `3pce`, Ligand Atoms = `11`, Pocket Atoms = `423`, pKd label = `2.0000`

## 2. Step 2: Checkpoint/Architecture Match
- Deployed checkpoint path: `D:\Ethnogen_V2\models_cache\stable_egnn_v2.pt`
- strict=True load matches: **YES**
- Missing keys count: `0`
- Unexpected keys count: `0`
- Trainable parameter count: `124294`

## 3. Step 3: Per-Epoch Training History Table
| Epoch | Timestamp | Train Loss | Val Loss | Val MAE | Val r | Val Rho | Epoch Time |
|---|---|---|---|---|---|---|---|
| 1 | 2026-07-13T10:27:39Z | 8.1900 | 3.6326 | 1.5586 | 0.1300 | 0.1331 | 41.83s |
| 2 | 2026-07-13T10:28:22Z | 3.7578 | 4.2460 | 1.6823 | 0.2139 | 0.1963 | 42.25s |
| 3 | 2026-07-13T10:29:02Z | 3.5267 | 3.2711 | 1.4791 | 0.3391 | 0.3199 | 39.59s |
| 4 | 2026-07-13T10:29:45Z | 3.5824 | 3.3378 | 1.5046 | 0.3777 | 0.3594 | 39.86s |
| 5 | 2026-07-13T10:30:25Z | 3.5176 | 3.1653 | 1.4659 | 0.4355 | 0.4324 | 39.32s |
| 6 | 2026-07-13T10:31:02Z | 3.2910 | 2.9920 | 1.4134 | 0.4656 | 0.4633 | 37.52s |
| 7 | 2026-07-13T10:31:39Z | 3.1511 | 2.7838 | 1.3486 | 0.4943 | 0.4979 | 36.82s |
| 8 | 2026-07-13T10:32:18Z | 3.0474 | 2.8229 | 1.3553 | 0.5056 | 0.5030 | 39.01s |
| 9 | 2026-07-13T10:32:55Z | 3.0032 | 2.6446 | 1.3229 | 0.5314 | 0.5278 | 37.08s |
| 10 | 2026-07-13T10:33:33Z | 2.9614 | 2.6711 | 1.3192 | 0.5345 | 0.5259 | 37.59s |
| 11 | 2026-07-13T10:34:10Z | 2.9778 | 2.7250 | 1.3394 | 0.5201 | 0.5161 | 37.40s |
| 12 | 2026-07-13T10:34:47Z | 2.8853 | 2.6930 | 1.3398 | 0.5355 | 0.5284 | 37.02s |
| 13 | 2026-07-13T10:35:29Z | 2.8520 | 2.9255 | 1.3935 | 0.5367 | 0.5325 | 41.98s |
| 14 | 2026-07-13T10:36:08Z | 2.8668 | 2.6789 | 1.3262 | 0.5430 | 0.5376 | 39.01s |
| 15 | 2026-07-13T10:36:46Z | 2.7876 | 2.5992 | 1.3121 | 0.5516 | 0.5431 | 38.05s |
| 16 | 2026-07-13T10:37:25Z | 2.7678 | 2.6989 | 1.3342 | 0.5393 | 0.5371 | 38.51s |
| 17 | 2026-07-13T10:38:03Z | 2.7002 | 2.6933 | 1.3395 | 0.5356 | 0.5284 | 37.99s |
| 18 | 2026-07-13T10:38:40Z | 2.7600 | 2.6390 | 1.3176 | 0.5386 | 0.5315 | 37.49s |
| 19 | 2026-07-13T10:39:19Z | 2.6963 | 2.7807 | 1.3562 | 0.5348 | 0.5348 | 38.32s |
| 20 | 2026-07-13T10:39:57Z | 2.6499 | 2.6557 | 1.3234 | 0.5585 | 0.5502 | 38.13s |
| 21 | 2026-07-13T10:40:39Z | 2.6105 | 2.6460 | 1.3239 | 0.5535 | 0.5479 | 41.66s |
| 22 | 2026-07-13T10:41:18Z | 2.5978 | 2.7770 | 1.3551 | 0.5587 | 0.5551 | 39.13s |
| 23 | 2026-07-13T10:41:57Z | 2.5772 | 2.6903 | 1.3356 | 0.5344 | 0.5317 | 39.63s |
| 24 | 2026-07-13T10:42:36Z | 2.5685 | 2.5588 | 1.2991 | 0.5645 | 0.5511 | 38.77s |
| 25 | 2026-07-13T10:43:20Z | 2.5530 | 2.5386 | 1.2919 | 0.5703 | 0.5584 | 43.58s |

## 4. Step 4: Final Verification & Provenance
- **Original Checkpoint MD5 Hash:** `5588e737a8f278e010159ac1f1bd0ec9`
- **Final Trained Checkpoint MD5 Hash:** `38efafcd64c1f8ff793484caa489143d`
- **Weights updated correctly (Hash changed)?** `YES`

### Multi-Seed Double Held-Out Split Evaluation
| Seed | MAE | Pearson r | Spearman rho |
|---|---|---|---|
| 42 | 1.2718 | 0.5360 | 0.5186 |
| 43 | 1.3837 | 0.5784 | 0.5801 |
| 44 | 1.2537 | 0.5839 | 0.5683 |

- **Mean +- Std MAE:** `1.3031 +- 0.0704`
- **Mean +- Std Pearson r:** `0.5661 +- 0.0262`
- **Mean +- Std Spearman rho:** `0.5557 +- 0.0326`

### Loss Curve Generation
- Newly generated loss curve plot: [loss_curves_v2_trained.png](file:///D:/Ethnogen_V2/results/plots/loss_curves_v2_trained.png)

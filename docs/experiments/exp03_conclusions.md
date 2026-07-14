---
title: "Experiment 3 Conclusions: Protein Target Split Evaluation"
status: "Canonical"
version: "1.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["experiments", "protein-split"]
---

# Conclusions: Experiment 03 - Protein Held-Out Split

## Performance Table
| Model | Train MAE | Val MAE | Test MAE | Test Pearson $r$ | Output Std Dev |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **MorganMLP** | 0.9497 | 1.7636 | 1.7897 | 0.0736 | 1.2530 |
| **ProteinMLP** | 1.4880 | 1.4448 | 1.5123 | 0.1168 | 0.1041 |
| **ConcatMLP** | 0.9308 | 1.7742 | 1.7653 | 0.0765 | 1.2653 |
| **SimpleGNN** | 1.4985 | 1.4591 | 1.5247 | -0.1703 | 0.0959 |
| **StableEGNN_Additive** | 1.6827 | 1.6450 | 1.6133 | -0.0425 | 0.0700 |
| **StableEGNN_CrossAttention** | 1.6643 | 1.6482 | 1.6065 | 0.0674 | 0.1202 |

## Scientific Observations
1. **Modal Dominance Check:** Check if ConcatMLP or ProteinMLP outperforms MorganMLP, which indicates how much protein context is utilized.
2. **Representation Generalization:** Compare SimpleGNN vs StableEGNN to evaluate coordinate-gated equivariant geometry updates.
3. **Generalization Split Penalty:** Compare performance drops across splits (Random -> Scaffold -> Protein -> Double Held-out) to check for memorization vs. generalization.
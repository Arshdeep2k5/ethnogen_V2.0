---
title: "Experiment 4 Conclusions: Double Held-Out splits"
status: "Canonical"
version: "1.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["experiments", "double-holdout"]
---

# Conclusions: Experiment 04 - Double Held-Out Split

## Performance Table
| Model | Train MAE | Val MAE | Test MAE | Test Pearson $r$ | Output Std Dev |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **MorganMLP** | 0.9469 | 1.7624 | 1.7631 | 0.0691 | 1.2748 |
| **ProteinMLP** | 1.4892 | 1.4443 | 1.5054 | 0.1160 | 0.0960 |
| **ConcatMLP** | 0.9339 | 1.7690 | 1.7684 | 0.0796 | 1.2642 |
| **SimpleGNN** | 1.5052 | 1.4596 | 1.5204 | -0.1563 | 0.1151 |
| **StableEGNN_Additive** | 1.7499 | 1.7235 | 1.6699 | -0.0570 | 0.0503 |
| **StableEGNN_CrossAttention** | 1.7160 | 1.7064 | 1.6551 | -0.0005 | 0.0893 |

## Scientific Observations
1. **Modal Dominance Check:** Check if ConcatMLP or ProteinMLP outperforms MorganMLP, which indicates how much protein context is utilized.
2. **Representation Generalization:** Compare SimpleGNN vs StableEGNN to evaluate coordinate-gated equivariant geometry updates.
3. **Generalization Split Penalty:** Compare performance drops across splits (Random -> Scaffold -> Protein -> Double Held-out) to check for memorization vs. generalization.
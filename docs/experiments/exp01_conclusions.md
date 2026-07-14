---
title: "Experiment 1 Conclusions: Stable Baseline GNN"
status: "Canonical"
version: "1.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["experiments", "baseline", "gnn"]
---

# Conclusions: Experiment 01 - Random Split Baselines

## Performance Table
| Model | Train MAE | Val MAE | Test MAE | Test Pearson $r$ | Output Std Dev |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **MorganMLP** | 0.4137 | 0.6556 | 0.6258 | 0.7465 | 1.2625 |
| **ProteinMLP** | 1.5530 | 1.4476 | 1.4964 | 0.6605 | 0.3750 |
| **ConcatMLP** | 0.3656 | 0.5889 | 0.6149 | 0.7672 | 1.2789 |
| **SimpleGNN** | 0.9725 | 0.9426 | 1.1085 | 0.0107 | 0.4188 |
| **StableEGNN_Additive** | 1.8013 | 2.0091 | 1.9067 | 0.5578 | 0.1502 |
| **StableEGNN_CrossAttention** | 1.6166 | 1.7485 | 1.7312 | 0.8982 | 0.4255 |

## Scientific Observations
1. **Modal Dominance Check:** Check if ConcatMLP or ProteinMLP outperforms MorganMLP, which indicates how much protein context is utilized.
2. **Representation Generalization:** Compare SimpleGNN vs StableEGNN to evaluate coordinate-gated equivariant geometry updates.
3. **Generalization Split Penalty:** Compare performance drops across splits (Random -> Scaffold -> Protein -> Double Held-out) to check for memorization vs. generalization.
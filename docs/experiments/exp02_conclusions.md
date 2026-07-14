---
title: "Experiment 2 Conclusions: Scaffold Split Evaluation"
status: "Canonical"
version: "1.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["experiments", "scaffold-split"]
---

# Conclusions: Experiment 02 - Bemis-Murcko Scaffold Split

## Performance Table
| Model | Train MAE | Val MAE | Test MAE | Test Pearson $r$ | Output Std Dev |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **MorganMLP** | 0.4550 | 0.6558 | 0.6368 | 0.7475 | 1.2724 |
| **ProteinMLP** | 1.3543 | 1.2923 | 1.3303 | 0.6665 | 0.4149 |
| **ConcatMLP** | 0.4257 | 0.6626 | 0.5962 | 0.7754 | 1.2744 |
| **SimpleGNN** | 0.9458 | 0.9509 | 1.0546 | 0.0685 | 0.3231 |
| **StableEGNN_Additive** | 1.6158 | 1.8110 | 1.7289 | 0.1904 | 0.1483 |
| **StableEGNN_CrossAttention** | 1.6019 | 1.7393 | 1.7118 | 0.9116 | 0.4286 |

## Scientific Observations
1. **Modal Dominance Check:** Check if ConcatMLP or ProteinMLP outperforms MorganMLP, which indicates how much protein context is utilized.
2. **Representation Generalization:** Compare SimpleGNN vs StableEGNN to evaluate coordinate-gated equivariant geometry updates.
3. **Generalization Split Penalty:** Compare performance drops across splits (Random -> Scaffold -> Protein -> Double Held-out) to check for memorization vs. generalization.
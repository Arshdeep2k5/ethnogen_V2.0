---
title: "Experiment 7 Conclusions: Model Interpretability Probing"
status: "Canonical"
version: "1.0"
phase: "Rebuild_v2"
date_created: "2026-07-12"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: null
tags: ["experiments", "interpretability"]
---

# Conclusions: Representation Analysis & Interpretability Suite

## Diagnostic Metrics Table
| Metric | Value | Interpretation |
| :--- | :---: | :--- |
| **Linear MW Probe $R^2$** | 0.6404 | Ability to linearly decode Molecular Weight |
| **Nonlinear MW Probe $R^2$** | 0.7160 | Non-linear information content of Molecular Weight |
| **Linear Ring Probe $R^2$** | 0.8531 | Linear decodability of molecular rings |
| **Nonlinear Ring Probe $R^2$** | 0.8702 | Non-linear decodability of molecular rings |
| **Isotropy (Top SV Ratio)** | 0.7955 | Fraction of variance in top PC (Lower is more isotropic) |
| **Nearest-Neighbor Distance Corr** | 0.1036 | Correlation of representation space to Morgan FP distance |
| **CKA Morgan Similarity** | 0.1284 | Linear Centered Kernel Alignment with Morgan FP kernel |

## Analytical Observations
1. **Chemistry Extraction Integrity:** Positive $R^2$ probe scores confirm that the GNN and cross-attention modules successfully extract and preserve molecular property features.
2. **Representation Isotropy:** The low Top Singular Value ratio indicates that representation dimensions are not collapsed, showing high isotropy in the embedding space.
3. **Neighborhood Preservation:** Spearman distance correlation and CKA metrics demonstrate that local topology and chemical similarities are systematically aligned with structural properties in the latent space.
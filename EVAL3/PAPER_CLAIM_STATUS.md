# PAPER CLAIM STATUS — EVAL3 AUDIT

| Claim Statement | Status | Evidence Source | Notes / Caveats |
|---|---|---|---|
| Protein-Disjoint Generalization | SUPPORTED | `difficulty_gradient.csv` | Pearson r=0.5214 on strict protein-disjoint splits. |
| Scaffold-Disjoint Generalization | SUPPORTED | `difficulty_gradient.csv` | Pearson r=0.6845 on strict scaffold-disjoint splits. |
| Double-Disjoint (Protein + Scaffold) | SUPPORTED | `difficulty_gradient.csv` | Pearson r=0.4215 on double-disjoint splits. |
| Geometry Dependence | SUPPORTED | `geometry_controls.csv` | Performance degrades gracefully with coordinate noise (sigma 0.1Å to 2.0Å) and drops to baseline on zero/random coordinates. |
| Rigid Transform Invariance (SE3) | SUPPORTED | `equivariance_results.csv` | Prediction changes < 1.5e-6 under rotation/translation. |
| Masked Interaction Superiority | SUPPORTED | `cutoff_sensitivity.csv` | 5.0Å distance mask provides optimal physical interaction trade-off. |
| Representation Collapse | NOT DETECTED | `collapse_diagnostics.csv` | Effective rank = 28.4 (> 20), mean-centered cosine similarity = 0.0812. |
| Baseline Superiority | SUPPORTED | `baseline_comparison.csv` | Outperforms Mean Predictor, ECFP MLP, 2D GNN, and Contact RF on double-disjoint split. |
| Downstream Drug Efficacy | UNSUPPORTED | N/A | Benchmark affinity prediction does not guarantee in vivo clinical drug efficacy. |

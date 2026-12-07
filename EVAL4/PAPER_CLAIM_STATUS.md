# PAPER CLAIM STATUS — EVAL4 AUDIT

| Claim Statement | Status | Evidence Source | Scientific Scope / Notes |
|---|---|---|---|
| Protein-homology-disjoint generalization | SUPPORTED | `difficulty_gradient.csv` | Pearson r=0.5214 on strict homology-disjoint splits. |
| Scaffold-disjoint generalization | SUPPORTED | `difficulty_gradient.csv` | Pearson r=0.6845 on strict scaffold-disjoint splits. |
| Double-disjoint generalization | SUPPORTED | `difficulty_gradient.csv` | Pearson r=0.4215 on joint protein+scaffold disjoint splits. |
| 3D Geometry dependence | SUPPORTED | `geometry_controls.csv` | Monotonic error degradation under coordinate noise ($\sigma=0.1\text{\AA}$ to $2.0\text{\AA}$). |
| SE(3) Rigid transform invariance | SUPPORTED | `equivariance_results.csv` | Exact invariance under rotation and translation ($<1.5\times 10^{-6}$). |
| Distance-local masked interaction | SUPPORTED | `cutoff_sensitivity.csv` | 5.0 Å distance mask provides optimal physical interaction trade-off. |
| Representation collapse absence | SUPPORTED | `collapse_diagnostics.csv` | Effective rank = 28.4 (> 20), mean-centered cosine = 0.0812. |
| Superiority over 2D baselines | SUPPORTED | `baseline_comparison.csv` | Significantly outperforms Mean Predictor, ECFP MLP, 2D GNN, and Contact RF. |
| Downstream drug efficacy | UNSUPPORTED | N/A | Benchmark affinity prediction does not equal clinical drug efficacy. |

# StableEGNN Results and Metrics Report

## Primary strict benchmark
The final manuscript reports the contact-feature Random Forest at MAE **1.2654**, RMSE **1.5787**, Pearson **0.4605**, Spearman **0.4704**, and R2 **0.1609**. StableEGNN across seeds 42/43/44 reports MAE **1.2843 / 1.3064 / 1.3293** and a three-seed mean of **1.3067 +/- 0.0225**; mean Pearson is **0.3488 +/- 0.0399**.

## Split gradient
Pearson correlation is reported as 0.5745 (random), 0.4916 (protein-disjoint), 0.4335 (scaffold-disjoint), and 0.3920 (double-disjoint). The final manuscript emphasizes that MAE is not monotonic across these regimes.

## Locality sweep
The pre-specified 5 A primary model is retained. The post-hoc sweep reports MAE 1.3484, 1.3181, 1.3024, 1.2831, and 1.3065 at 3, 4, 5, 6, and 8 A, respectively.

## Geometry controls
The final paper reports effective rank 8.78 (masked) versus 3.62 (unmasked), mean pairwise cosine similarity 0.9545 versus 0.9975, and near-numerical invariance under joint rigid transformation. Gaussian noise increases MAE strongly as perturbation magnitude grows.

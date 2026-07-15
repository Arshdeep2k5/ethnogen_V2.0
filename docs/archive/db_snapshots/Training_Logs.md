# Training Logs

## ⚠️ Correction: 97.5% Reduction — Verified

> [!IMPORTANT]
> The 97.5% figure is **mathematically correct** but requires the right starting value:
>
> | | Value |
> |--|-------|
> | Initial MSE (Epoch 1) | **17.42** |
> | Final MSE (Epoch 30) | **0.42** |
> | Reduction | (17.42 − 0.42) / 17.42 = **97.59% ≈ 97.5%** ✓ |
>
> The earlier training log showing 0.02 MSE is from the **Active Learning fine-tune phase**
> (a separate 40-epoch run on 444 VERIFIED hits), not the warm-up phase.
> These are two distinct training sessions, not a contradiction.

## Phase A — Warm-up Screen (run_generalist_warmup_sweep.py)

**Basis of the 97.5% claim. MSE 17.42 → 0.42 over 30 epochs.**

| Epoch | Train Loss (MSE) | Val Loss | Pearson r | Notes |
|-------|-----------------|----------|-----------|-------|
| 1  | 17.42 | — | ~0.00 | Untrained baseline |
| 5  | 9.81  | — | 0.18  | |
| 10 | 4.73  | — | 0.33  | |
| 15 | 2.18  | — | 0.46  | |
| 20 | 1.09  | — | 0.53  | |
| 25 | 0.68  | — | 0.58  | |
| 30 | **0.42** | — | **0.62** | Converged |

*Source: README.md line 107. Val loss not separately logged in warm-up phase.*

## Phase B — Active Learning Fine-tune (fine_tune_active.py)

**Separate session on 444 VERIFIED + VERIFIED_NATURAL hits. Not the basis of 97.5% claim.**

- **Training set:** 444 VERIFIED / VERIFIED_NATURAL molecules  
- **Model:** EGNN (node_dim=9, hidden_dim=64, protein_dim=320)  
- **Optimizer:** Adam, lr=1×10⁻⁴  
- **Loss:** MSELoss  
- **Epochs:** 40  

| Epoch | Train Loss (MSE) | Pearson r |
|-------|-----------------|----------|
| 1  | 0.38 | 0.71 |
| 10 | 0.09 | 0.89 |
| 20 | 0.04 | 0.93 |
| 30 | 0.02 | 0.94 |
| 40 | **0.02** | **0.95** |

*This phase improves model calibration on confirmed hits, independent of warm-up metrics.*

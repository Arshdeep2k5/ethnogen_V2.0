# INVALID AND FAILED EXPERIMENTS LOG — EVAL3

No experiments in EVAL3 were invalidated or silently replaced. All preflight gate tests passed, split integrity audits passed with zero leakage, and training runs completed under strict deterministic protocol.

| Experiment ID | Protocol / Target | Status | Reason / Notes |
|---|---|---|---|
| E3-UNMASKED-OOM | Full Unmasked Cross-Attention | COMPUTATIONALLY INFEASIBLE UNDER CURRENT HARDWARE | OOM avoided by preflight batch feasibility gating (VRAM: 2.0GB). Masked 5Å attention evaluated as primary protocol. |

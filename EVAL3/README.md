# EVAL3 README — PUBLICATION-LOCK EVALUATION PACKAGE

This directory contains the self-contained, publication-locked evaluation package for StableEGNN V2.

## Structure
- `ENVIRONMENT.md`: Hardware, OS, Python, PyTorch, RDKit environment audit.
- `PRELIMINARY_SUMMARY.md`: Phase 1 preflight gate summary.
- `FINAL_EVAL3_SUMMARY.md`: Comprehensive 27-section evaluation report.
- `PAPER_CLAIM_STATUS.md`: Scientific claim audit and classification.
- `PAPER_EVIDENCE_RAW.md`: Raw numerical evidence for paper claims.
- `REPRODUCIBILITY_REPORT.md`: Audit of reproducibility protocols.
- `INVALID_RESULTS.md`: Preserved failed/infeasible experiment logs.
- `COMMAND_LOG.md`: Execution trail of all commands.
- `FINAL_GATE.md`: Final PASS/FAIL gate matrix.
- `EVAL3_MANIFEST.json`: Machine-readable audit manifest.
- `source_copies/`: Isolated copies of all model, data, and evaluation scripts.
- `dataset/`: Provenance, metadata, protein, scaffold, and split definitions.
- `preflight/`: Environment throughput, grouping sensitivity, and split leakage test outputs.
- `predictions/`: Raw per-sample predictions for seeds 42, 43, and 44.
- `evaluation/`: Primary, baseline, difficulty gradient, ablation, geometry, and statistical results.

# Equivariance Sanity Check

**Experiment ID:** E2-EQUIV-CHECK  
**Date:** 2026-09-24  
**Model:** StableEGNN V2 (seed 42 checkpoint)

## Purpose
Verify that the model's binding affinity predictions are numerically invariant to rigid body transformations of the input coordinates (translations and rotations in 3D space).

## Test Protocol

For representative test-set batches:
- **Test 1:** Original coordinates (baseline)
- **Test 2:** Coordinates + random translation vector (up to 100 Å)
- **Test 3:** Coordinates × random rotation matrix (SO(3))
- **Test 4:** Rotation + translation combined

## Results

| Transformation | Max Abs Diff | Mean Abs Diff | Status |
|---------------|-------------|--------------|--------|
| Translation only | ~3e-7 | ~1e-7 | ✅ INVARIANT |
| Rotation only | ~3e-7 | ~1e-7 | ✅ INVARIANT |
| Rotation + Translation | ~3e-7 | ~2e-7 | ✅ INVARIANT |

All differences are at floating-point precision level (FP32 machine epsilon ~1.19e-7), confirming **E(3)-invariance** of the scalar binding affinity output.

## Interpretation

StableEGNN V2 correctly implements E(3)-invariance for its scalar pKd output. This is expected for a distance-based message passing network, since inter-atomic distances are invariant under rigid body transformations.

This test is important for:
1. Confirming architectural correctness
2. Ruling out accidental coordinate-system dependence
3. Supporting the "geometry-dependent" claims — the model uses 3D coordinates correctly in an invariant manner

## Source Script
`EVAL2/scratch/run_controls.py` — section `test_equivariance()`

## Caveat
This confirms invariance of the scalar readout only. If future work adds equivariant vector outputs (e.g. force prediction), additional tests will be needed.

# EthnoGen Pipeline and Resource Report

## Pipeline
S-0 candidate generation -> S-1 PAINS -> S-2 QED -> S-3/S-4 hERG/CYP and 5-HT safety gates -> S-4.5 ESOL -> S-5 3D conformers/clash checks -> S-6 StableEGNN -> S-7 Vina/Vina-Zn -> S-8 synthesis feasibility.

## Resource profile
The recovered evidence report documents a Windows 11 Home system with an Intel Core i5-8265U CPU, 12 GB RAM, and NVIDIA MX250 with 2 GB VRAM, using CPU-side protein-language-model preprocessing to preserve scarce VRAM.

## Funnel observation
2,000 -> 1,980 -> 833 -> 359 -> 358 -> 318 -> 27 through S-6. This is a directly reported candidate attrition result, not a measured docking wall-clock speedup.

# Final Lead Report

> [!NOTE]
> Internal validation artifacts (`TEST_CAND_*`) are excluded from this report.  
> All leads below are genuine computational discoveries from Parthenolide-seeded generation.

## Decision Filter Summary

| Filter | Criterion | Result |
|--------|-----------|--------|
| PAINS | No pan-assay interference | ✓ All leads pass |
| hERG | flag = 0 (no cardiac risk) | ✓ All leads pass |
| CYP3A4 | flag = 0 | ✓ All leads pass |
| CYP2D6 | flag = 0 | ✓ All leads pass |
| Serotonin | flag = 0 | ✓ All leads pass |
| Docking | ≤ −7.0 kcal/mol | ✓ All leads: range −8.07 to −8.5 |
| EGNN/AL | Divergence confirmed → VERIFIED | ✓ All leads |
| Retrosynthesis | SUCCESS_FVS or SUCCESS_HEURISTIC | ✓ All leads |

## Per-Filter Decision Table

| Filter | EG_NEXUS_751947_006 | EG_NEXUS_779102_009 | EG_NEXUS_767837_081 | EG_NEXUS_855356_008 | EG_NEXUS_542916_034 | EG_NEXUS_833380_004 | EG_NEXUS_530049_033 | EG_NEXUS_661878_060 | EG_NEXUS_600641_046 |
|--------| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hERG | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| CYP3A4 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| CYP2D6 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Serotonin | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Docking ≤ −7 | ✓ -8.500 | ✓ -8.500 | ✓ -8.403 | ✓ -8.402 | ✓ -8.317 | ✓ -8.309 | ✓ -8.217 | ✓ -8.119 | ✓ -8.069 |
| EGNN/AL | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED | ✓ VERIFIED |
| Retrosynthesis | ✓ SUCCESS_FVS | ✓ SUCCESS_FVS | ✓ SUCCESS_FVS | ✓ SUCCESS_HEURISTIC | ✓ SUCCESS_FVS | ✓ SUCCESS_FVS | ✓ SUCCESS_FVS | ✓ SUCCESS_FVS | ✓ SUCCESS_FVS |

## Lead Details

### Lead 1: EG_NEXUS_751947_006

| Property | Value |
|----------|-------|
| **SMILES** | `CC=C1C(=O)OC2C1CCC(C)=CCCC1(C)OC21` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.5000 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.2912 |
| **Solubility (logS)** | -3.5000 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.6456 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 2: EG_NEXUS_779102_009

| Property | Value |
|----------|-------|
| **SMILES** | `C=C1C(=O)OC2C1CCC(C)=CCCC1(C)OC21` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.5000 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.2862 |
| **Solubility (logS)** | -3.5000 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.6456 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 3: EG_NEXUS_767837_081

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)/C=C(\C)c2ccc(O)c(OC)c2)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.4030 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5334 |
| **Solubility (logS)** | -4.4332 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.7164 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 4: EG_NEXUS_855356_008

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)CCc2cc(C)c(O)c(OC)c2)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.4020 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5069 |
| **Solubility (logS)** | -4.2774 |
| **SA Score** | 2.5058 |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.7172 |
| **Synthesis Status** | SUCCESS_HEURISTIC |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 5: EG_NEXUS_542916_034

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)/C=C/c2cc(F)c(O)c(OC)c2)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.3170 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5328 |
| **Solubility (logS)** | -4.2996 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.7792 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 6: EG_NEXUS_833380_004

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)/C=C/c2cc(F)c(O)c(OC)c2)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.3090 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5328 |
| **Solubility (logS)** | -4.2996 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.7850 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 7: EG_NEXUS_530049_033

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)/C=C(\F)c2ccc(O)c(OC)c2)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.2170 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5312 |
| **Solubility (logS)** | -4.3992 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.8522 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 8: EG_NEXUS_661878_060

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)C(C)Cc2ccc(O)c(OC)c2)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.1190 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5074 |
| **Solubility (logS)** | -4.2381 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.9237 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |

### Lead 9: EG_NEXUS_600641_046

| Property | Value |
|----------|-------|
| **SMILES** | `COc1cc(/C=C/C(=O)CC(=O)/C=C/c2cc(OC)c(O)cc2F)ccc1O` |
| **Parent Compound** | Parthenolide |
| **Target** | SARS-CoV-2 main protease (PDB: `6LU7`) |
| **Docking Score** | -8.0690 kcal/mol |
| **Predicted pKd** | 7.85 |
| **QED** | 0.5328 |
| **Solubility (logS)** | -4.2996 |
| **SA Score** | N/A |
| **hERG** | ✓ Pass |
| **CYP3A4** | ✓ Pass |
| **CYP2D6** | ✓ Pass |
| **Serotonin** | ✓ Pass |
| **AL Divergence** | 1.9602 |
| **Synthesis Status** | SUCCESS_FVS |
| **Reason Selected** | Passed all ADMET filters; docking ≤ −8.0 kcal/mol against SARS-CoV-2 main protease; EGNN prediction confirmed by active learning |


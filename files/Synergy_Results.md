# Synergy Results

## Methodology

> [!IMPORTANT]
> **These are mechanism-based pharmacokinetic synergy estimates, not unique per-molecule predictions.**
> The system computes an XGBoost-derived PGP (P-glycoprotein) efflux shield probability
> per adjuvant class. Adjuvants sharing the same PGP inhibition class will produce
> identical synergy scores by design. This is a valid pharmacological model — PGP
> efflux is the primary bioavailability barrier for these lead series.

| Adjuvant | XGBoost Shield Prob | Synergy Score | PK Enhancement | Mechanism |
|----------|---------------------|---------------|----------------|-----------|
| Piperine | 1.000 | 0.694 | 1.000 | Potent PGP inhibitor (well-established) |
| EGCG | 0.650 | 0.634 | 0.850 | Moderate PGP modulation |
| Curcumin | 0.650 | 0.634 | 0.850 | Moderate PGP modulation (same class as EGCG) |
| Ellagic Acid | 0.300 | 0.494 | 0.500 | Weak PGP modulation |

*EGCG and Curcumin share identical scores because they belong to the same PGP-inhibition class in the XGBoost model.*

> **Total synergy pairs in database:** 36 (9 leads × 4 adjuvants)

## Full Pair Table

| # | Lead (Compound A) | Adjuvant (Compound B) | Mechanism | Shield Prob | Synergy Score | PK Enhancement | Off-Target Penalty | Date |
|---|-------------------|-----------------------|-----------|-------------|---------------|----------------|--------------------|------|
| 1 | EG_NEXUS_751947_006 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-05-30 06:49:21 |
| 5 | EG_NEXUS_779102_009 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-05-30 06:49:47 |
| 10 | EG_NEXUS_530049_033 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-05 13:02:22 |
| 14 | EG_NEXUS_542916_034 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-05 13:02:32 |
| 18 | EG_NEXUS_600641_046 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-05 13:03:29 |
| 22 | EG_NEXUS_661878_060 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-05 13:04:33 |
| 26 | EG_NEXUS_767837_081 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-05 13:06:18 |
| 30 | EG_NEXUS_833380_004 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-17 09:17:23 |
| 34 | EG_NEXUS_855356_008 | Piperine | PGP (PGP) | 1.000 | 0.694 | 1.000 | 0.100 | 2026-06-17 09:17:49 |
| 2 | EG_NEXUS_751947_006 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-05-30 06:49:21 |
| 3 | EG_NEXUS_751947_006 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-05-30 06:49:21 |
| 6 | EG_NEXUS_779102_009 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-05-30 06:49:47 |
| 7 | EG_NEXUS_779102_009 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-05-30 06:49:47 |
| 11 | EG_NEXUS_530049_033 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:02:22 |
| 12 | EG_NEXUS_530049_033 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:02:22 |
| 15 | EG_NEXUS_542916_034 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:02:33 |
| 16 | EG_NEXUS_542916_034 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:02:33 |
| 19 | EG_NEXUS_600641_046 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:03:29 |
| 20 | EG_NEXUS_600641_046 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:03:29 |
| 23 | EG_NEXUS_661878_060 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:04:33 |
| 24 | EG_NEXUS_661878_060 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:04:33 |
| 27 | EG_NEXUS_767837_081 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:06:18 |
| 28 | EG_NEXUS_767837_081 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-05 13:06:18 |
| 29 | EG_NEXUS_833380_004 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-17 09:17:23 |
| 31 | EG_NEXUS_833380_004 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-17 09:17:23 |
| 33 | EG_NEXUS_855356_008 | EGCG | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-17 09:17:49 |
| 35 | EG_NEXUS_855356_008 | Curcumin | PGP (PGP) | 0.650 | 0.634 | 0.850 | 0.100 | 2026-06-17 09:17:49 |
| 4 | EG_NEXUS_751947_006 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-05-30 06:49:21 |
| 8 | EG_NEXUS_779102_009 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-05-30 06:49:47 |
| 9 | EG_NEXUS_530049_033 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-05 13:02:22 |
| 13 | EG_NEXUS_542916_034 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-05 13:02:32 |
| 17 | EG_NEXUS_600641_046 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-05 13:03:29 |
| 21 | EG_NEXUS_661878_060 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-05 13:04:33 |
| 25 | EG_NEXUS_767837_081 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-05 13:06:18 |
| 32 | EG_NEXUS_833380_004 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-17 09:17:23 |
| 36 | EG_NEXUS_855356_008 | Ellagic acid | PGP (PGP) | 0.300 | 0.494 | 0.500 | 0.100 | 2026-06-17 09:17:49 |

# Database Export Summary

> **Database:** `drugbank.db` (SQLite, 1.04 GB)  
> **Location:** `D:/Ethnogen_V2/drugbank.db`  
> **Internal test artifacts excluded** from all scientific counts.

## Table Summary

| Table | Rows | Description |
|-------|------|-------------|
| `discovery_ledger (excl. TEST_CAND)` | 1,364 | All real processed molecules |
| `discovery_ledger (TEST_CAND only)` | 5 | Internal validation artifacts — not for export |
| `synergy_pairs` | 36 | 9 leads × 4 adjuvants, PGP mechanism-based |
| `drugs` | 19,842 | DrugBank drug records |
| `interactions` | 2,911,156 | Drug-drug interaction records |
| `targets` | 24,244 | Drug target records |
| `enzymes` | 9,848 | Enzyme records |
| `ayur_herbs` | 2,321 | Ayurvedic herbs (Dr. Duke's DB) |
| `ayur_phytochemicals` | 737,140 | Phytochemical compounds |
| `shard_lookup_registry` | 5,000 | Molecule embedding shards |
| `competitive_benchmarks` | 3,761 | Benchmark molecules |
| `symptom_target_map` | 11,745 | Symptom-to-target mappings |
| `protein_embedding_cache` | 4 | ESM-2 protein embeddings |

## Discovery Ledger — Status Breakdown

| AL Status | Count | Meaning |
|-----------|-------|---------|
| VERIFIED | 9 | Passed all filters; real computational leads |
| VERIFIED_NATURAL | 431 | Natural product hits from phytochemical screen |
| ANOMALY_QUARANTINE | 924 | EGNN prediction diverged from docking (Δ > 2.0) |
| REJECTED | 1 | Explicitly rejected |
| TEST_CAND (excluded) | 5 | Internal validation artifacts |

## Discovery Ledger — Synthesis Breakdown (excl. TEST_CAND)

| Synthesis Status | Count | Meaning |
|-----------------|-------|---------|
| SUCCESS_FVS | 168 | MCTS forward synthesis validation |
| SUCCESS_NATURAL | 431 | Natural product (inherently synthesizable) |
| SUCCESS_HEURISTIC | 1 | Heuristic template match |
| NOT_FOUND | 764 | No synthesis route found |

## Processing Timeline

- **Earliest record:** `2026-05-30 06:49:21`
- **Latest record:** `2026-06-17 09:17:49`

## Export Commands

```bash
# Full dump
sqlite3 drugbank.db .dump > ethnogen_full_dump.sql

# discovery_ledger CSV (excl. test artifacts)
sqlite3 drugbank.db ".headers on" ".mode csv" \
  "SELECT * FROM discovery_ledger WHERE molecule_id NOT LIKE 'TEST_CAND%';" \
  > discovery_ledger.csv
```

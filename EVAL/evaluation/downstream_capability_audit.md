# Downstream Capability and Discovery State Audit

**Evaluation Target:** EthnoGen Nexus Downstream Discovery Components  
**Evaluation Date:** 2026-09-23  
**Database Audited:** `D:\Ethnogen_V2\drugbank.db` (1.08 GB SQLite in WAL mode)  

---

## 1. Discovery Ledger Status: The "0 Verified Leads" Reality

Direct inspection of `drugbank.db` via `scratch/db_check.py` establishes the current physical state of the virtual screening pipeline:

| Database Table | Metric | Value | Verification Finding |
|---|---|---|---|
| `discovery_ledger` | Total Screened Records | **50** | All compounds screened against target `5I6X` (COCONUT library) |
| `discovery_ledger` | Confirmed / `VERIFIED` Leads | **0** | **0 leads currently verified** |
| `discovery_ledger` | `ANOMALY_QUARANTINE` Records | **50 (100%)** | All 50 records triggered the Active Learning quarantine gate |
| `synergy_pairs` | Computed Synergy Pairs | **0** | Empty table (awaits verified leads) |

### Why Did 100% of Candidates Land in Quarantine?
In `run_production_screen.py`, candidate leads undergo two physical affinity evaluations:
1. **EGNN Neural Prediction (S-6):** Outputs predicted $pK_d \approx 5.8 - 6.3$.
2. **AutoDock Vina Docking (S-7):** Yields physical binding energy $\Delta G \approx -4.7 \text{ to } -5.1$ kcal/mol (which converts to a Vina-equivalent $pK_d = -\Delta G / 1.37 \approx 3.4 - 3.7$).

Because the prediction divergence:
$$\Delta = |pK_d^{\text{EGNN}} - pK_d^{\text{Vina}}| > 2.0\text{ units}$$
the Active Learning gate automatically flagged every compound as an anomaly for human-in-the-loop review.

*Publication Recommendation:* Acknowledge this honestly as evidence of the Active Learning anomaly filter functioning as designed, rather than claiming thousands of approved leads.

---

## 2. Downstream Component Operational Inventory

### 2.1 S-0: PhytoFormer (Candidate Generation)
* **Weights Checkpoint:** `models_cache/phytoformer.pt` (12.7 MB) exists and loads successfully.
* **Operational Reality:** In `src/ethnogen_nexus/models/phytoformer.py`, when generating candidate batches, the code defaults to the bioisosteric substitution rule engine (`_generate_dev_fallback`) to ensure valid, sanitizable SMILES structures.

### 2.2 S-1 to S-4.5: ADMET Safety Cascade
* **PAINS (S-1) & QED (S-2):** Fully operational deterministic RDKit filters.
* **CYP450 (S-3) & EthnoGen (S-4):** Real Graph Attention Network (GAT) models running strictly on CPU (`gat_cyp_finetuned.pt` and `gat_ethnogen_final.pt`).
* **Delaney Solubility (S-4.5):** Deterministic ESOL equation gating compounds with $\log S < -5.0$.

### 2.3 S-7: AutoDock Vina Docking
* **Native Executable:** `bin/vina.exe` exists and executes normally in headless mode (`run_production_screen.py`).
* **AutoDock4-Zn Metalloprotein Routing:** Binary exists at `bin/autodock4_zn.exe`, but fallback code exists in `stage_7_vina.py` if compilation issues occur.

### 2.4 S-8: Retrosynthetic Routing
* **Forward Virtual Synthesis (FVS):** Template-based SMARTS reaction execution (`rxn.RunReactants`) covering 4 reaction classes.
* **Heuristic Fallback:** If template matching fails, routes through RDKit `SAscore` ($\le 4.0$).

### 2.5 S-9: Entourage Polypharmacy & Synergy Engine
* **Trained Classifier:** `models_cache/rf_synergy.joblib` (1.7 MB) exists.
* **Training Context:** Trained on 11,505 structural clearance inhibitors from DrugBank.
* **Runtime Status:** The model runs cleanly, but the `synergy_pairs` table is currently empty because it only accepts leads with `status = 'VERIFIED'`.

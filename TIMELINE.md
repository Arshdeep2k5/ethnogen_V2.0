# ⏳ EthnoGen Nexus: Project Evolution Timeline

This timeline traces the historical milestones of the EthnoGen project, linking relevant documentation and validation reports at each key event.

---

## 📅 Chronological Milestones

### 1. Prototype Conception (V1.0)
*   **Date:** June 2026
*   **Description:** Conception of the EthnoGen pipeline (stages S-1 through S-9). Early models were trained on synthetic AutoDock Vina docking scores.
*   **Key Decisions:** GNN and ESM-2 sequence fusion mode; using simulated clearance/synergy rules to speed up screening.
*   **Associated Documents:**
    *   [V1 Executive Report (Superseded)](file:///D:/Ethnogen_V2/docs/archive/superseded/executive_report.md)
    *   [V1 Technical Report (Superseded)](file:///D:/Ethnogen_V2/docs/archive/superseded/technical_report.md)
    *   [V1 Final Report (Superseded)](file:///D:/Ethnogen_V2/docs/archive/superseded/final_report.md)

---

### 2. GNN Shortcut & Collapse Discovery
*   **Date:** July 5, 2026
*   **Description:** SVD and PCA evaluations revealed that the GNN fused embedding space had collapsed to 1-3 dimensions (PC1 capturing 96% variance). The GNN was taking a 2D shortcut, ignoring target protein sequences because the ESM-2 sequence features acted as a categorical key due to data bias (only 3 unique protein structures).
*   **Key Decisions:** Freeze the model, audit the entire data pipeline, and isolate salvageable splits.
*   **Associated Documents:**
    *   [Codebase Review Notes](file:///D:/Ethnogen_V2/docs/audits/codebase_review.md)
    *   [Forensic Appendix](file:///D:/Ethnogen_V2/docs/audits/forensic_appendix.md)
    *   [Forensic Inventory Report](file:///D:/Ethnogen_V2/docs/audits/forensic_inventory_report.md)
    *   [Data Audit & Bias Analysis](file:///D:/Ethnogen_V2/docs/audits/data_audit_results.md)
    *   [Salvage Notes](file:///D:/Ethnogen_V2/docs/references/SALVAGE_NOTES.md)

---

### 3. Codebase Snapshot & Rebuild Planning (V2.0 Initiation)
*   **Date:** July 12, 2026
*   **Description:** The entire V1 codebase was snapshotted to preserve history. A rebuild plan was drafted to replace synthetic Vina docking targets with real experimental constants from the PDBbind database.
*   **Key Decisions:** Transition to PDBbind Refined Set; validate model performance strictly on Double Held-Out (unseen target + unseen scaffold) splits.
*   **Associated Documents:**
    *   [Validation Plan](file:///D:/Ethnogen_V2/docs/validation/validation_plan.md)
    *   [V2 Rebuild Plan](file:///D:/Ethnogen_V2/docs/archive/duplicates/Latest_fix_v2_rebuild_plan.md)
    *   [Pre-Fix Snapshot Archive](file:///D:/Ethnogen_V2/docs/archive/snapshots/pre_fix_snapshot)

---

### 4. Rebuilding GNN & PDBbind loader
*   **Date:** July 12, 2026 (Late Night)
*   **Description:** Downloaded and extracted the 5,316 complexes of PDBbind v2020. Wrote a new PyTorch Geometric dataloader to parse true 3D ligand coordinates and 3D protein pocket atom coordinate point clouds.
*   **Key Decisions:** Replaced 1D Sequence cross-attention with Distance-Masked Attention, restricting GNN attention weights to residues within a physical $5.0 \text{ \AA}$ contact radius of the ligand.
*   **Associated Documents:**
    *   [System Requirements Specification v2.1](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md)
    *   [Project Architecture Map](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md)
    *   [V2 Rebuild Logbook](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_HISTORY.md)

---

### 5. Checkpoint Training & Validation (v2.2)
*   **Date:** July 13, 2026 (Morning)
*   **Description:** Trained the distance-masked model (`StableEGNN_DistanceMasked`) on 4,641 complexes. 
*   **Key Decisions:** Run training over 25 epochs. Evaluate across 3 seeds.
*   **Outcomes:** Successfully trained the model. Checkpoint weights updated to `models_cache/stable_egnn_v2.pt` (MD5: `38efafcd64c1f8ff793484caa489143d`). Achieved a Double Held-Out Pearson $r$ of $0.5661 \pm 0.0262$ (breaking the collapse).
*   **Associated Documents:**
    *   [V2 Checkpoint Training Report](file:///D:/Ethnogen_V2/docs/history/TRAINING_REPORT.md)
    *   [Persistent Intervention Log](file:///D:/Ethnogen_V2/docs/history/intervention_log.md) (Entry 17)

---

### 6. Pipeline Adversarial Auditing & Hardening (v2.4)
*   **Date:** July 13, 2026 (Evening)
*   **Description:** A red-team pipeline audit identified critical loopholes: Stage S-8 retrosynthesis used a disjoint string mockup (`CombineMols`), and Stage S-5 conformation generated vacuum conformers that clashed with pocket walls.
*   **Key Decisions:** Rewrite S-8 to use actual retrosynthetic cleavage matching and dual-reactant SMARTS verification. Rewrite S-5 to use pocket coords distance-clash checking (threshold $1.8\text{ \AA}$), 100 random seed retries, and best-conformer fallback tolerances ($\ge 1.0\text{ \AA}$).
*   **Outcomes:** 100% success on 8/8 synthesis routes and 5/5 complexes (including `185l` direct-embedding fallback fix).
*   **Associated Documents:**
    *   [Red Team Pipeline Audit](file:///D:/Ethnogen_V2/docs/audits/red_team_pipeline_audit.md)
    *   [SESSION_2_VERIFICATION_REPORT.md](file:///D:/Ethnogen_V2/docs/history/SESSION_2_VERIFICATION_REPORT.md)
    *   [V2 Rebuild Proofs & Logs](file:///D:/Ethnogen_V2/docs/history/V2_REBUILD_PROOFS.md)
    *   [Persistent Intervention Log](file:///D:/Ethnogen_V2/docs/history/intervention_log.md) (Entry 18)

---
*For folder directory navigation, see [INDEX.md](file:///D:/Ethnogen_V2/INDEX.md).*

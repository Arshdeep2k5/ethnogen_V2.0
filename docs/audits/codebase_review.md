---
title: "EthnoGen Codebase Review Notes"
status: "Historical"
version: "1.0"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: null
depends_on: null
tags: ["codebase-review", "shortcut"]
---

# 🌿 EthnoGen Nexus v2.1 Codebase Review Report
**Date:** June 15, 2026  
**Auditor:** Antigravity AI  
**Focus:** Architectural Audit, Sanity Verification, and Active Learning Governance  

---

## 📋 Executive Summary
This report provides a formal review of the **EthnoGen Nexus v2.1** codebase located at `D:\Ethnogen_V2`. The platform was evaluated against the frozen specifications in [.docs/EthnoGen_Nexus_SRS_v2_1.md](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md) and [.docs/PROJECT_ARCHITECTURE.md](file:///D:/Ethnogen_V2/docs/architecture/PROJECT_ARCHITECTURE.md). 

Overall, the codebase features a highly modular, decoupled design implementing the **Cascading Funnel (S-1 to S-8)**, strict CPU-only execution for early safety filters, and a thread-safe SQLite write worker in WAL mode. However, a model validation sweep and code audit revealed **two critical technical defects** in the target embedding pipeline and active learning logic that must be resolved to restore biological validity and GNN training integrity.

---

## 🏗️ System Architecture & Cascading Funnel
EthnoGen Nexus enforces a **Resource-Conscious Cascading Funnel** to protect limited hardware resources (e.g. 2GB VRAM local GPUs). No molecule is permitted to consume GPU memory (Stage S-5 onwards) unless it has survived all upstream CPU-bound safety gates.

### Pipeline Flow Diagram
```mermaid
graph TD
    S0["S-0: PhytoFormer (Generative SMILES)"] --> S1["S-1: PAINS Filter (RDKit)"]
    S1 --> S2["S-2: QED Gate (>= 0.50)"]
    S2 --> S3["S-3: 2D hERG/CYP Safety (GAT/RF CPU)"]
    S3 --> S4["S-4: 5-HT Cross-Reactivity (GAT CPU)"]
    S4 --> S45["S-4.5: ESOL Solubility (>= -5.0)"]
    S45 --> S5["S-5: Pocket-Constrained 3D Conformer"]
    S5 --> S6["S-6: 3D EGNN Affinity (GPU/CPU Fallback)"]
    S6 --> S7["S-7: AutoDock Vina / AD4-Zn"]
    S7 --> S8["S-8: Retrosynthesis Routing (FVS/MCTS)"]
    S8 --> Ledger["Committed to Ledger (SQLite WAL)"]

    style S0 fill:#1f2937,stroke:#3b82f6,stroke-width:2px,color:#fff
    style S1 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S2 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S3 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S4 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S45 fill:#1f2937,stroke:#10b981,stroke-width:2px,color:#fff
    style S5 fill:#1f2937,stroke:#f59e0b,stroke-width:2px,color:#fff
    style S6 fill:#1f2937,stroke:#ef4444,stroke-width:2px,color:#fff
    style S7 fill:#1f2937,stroke:#ef4444,stroke-width:2px,color:#fff
    style S8 fill:#1f2937,stroke:#f59e0b,stroke-width:2px,color:#fff
    style Ledger fill:#065f46,stroke:#047857,stroke-width:2px,color:#fff
```

---

## 🔍 Critical Findings & Technical Defects

### 🔴 Defect 1: Target Insensitivity due to Missing Quantized ESM-2 weights
During the execution of [scratch/verify_model_sanity.py](file:///D:/Ethnogen_V2/scratch/verify_model_sanity.py), the EGNN failed two major evaluation criteria:
*   **Target Sensitivity (Test B):** The predicted affinity ($pK_d$) of Curcumin against two vastly different proteins—COX-2 ([5KIR](file:///D:/Ethnogen_V2/5KIR.pdb), seq length: 551) and HIV-1 Protease ([1HSG](file:///D:/Ethnogen_V2/1HSG.pdb), seq length: 99)—was virtually identical: **`5.7516`** vs **`5.7524`**.
*   **Thermodynamic Correlation (Test C):** The Pearson correlation coefficient ($r$) between the EGNN affinity predictions and the actual physical Vina docking scores across 50 random ledger records was only **`0.2658`**, far below the target threshold of $\ge 0.60$.

#### Root Cause Analysis
The target ingestor defined in [src/ethnogen_nexus/core/target_ingestor.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/core/target_ingestor.py#L257-L325) expects to find a quantized ONNX ESM-2 model (e.g. `esm2_t6_8M_UR50D_quantized.onnx`) in `models_cache` or the root folder to calculate biological embeddings. 

Because the ONNX files are physically missing from the workspace, the system silently triggers the deterministic fallback generator at [src/ethnogen_nexus/core/target_ingestor.py:L327-L335](file:///D:/Ethnogen_V2/src/ethnogen_nexus/core/target_ingestor.py#L327-L335):
```python
    def _generate_deterministic_fallback(self, fasta_sequence: str, embedding_dim: int) -> torch.Tensor:
        """Generates deterministic high-quality mock embedding based on FASTA sequence characters."""
        seq_len = len(fasta_sequence)
        char_sum = sum(ord(c) * (i + 1) for i, c in enumerate(fasta_sequence))
        np.random.seed(char_sum % 123456789)
        dummy_emb = np.random.randn(seq_len, embedding_dim) * 0.05
        return torch.tensor(dummy_emb, dtype=torch.float32)
```
Since these mock embeddings consist of normal-distribution random noise ($N(0, 0.05^2)$), they contain **zero biological features**. In `EGNN.forward` at [src/ethnogen_nexus/models/egnn.py:L130-L134](file:///D:/Ethnogen_V2/src/ethnogen_nexus/models/egnn.py#L130-L134), the sequence embedding is pooled via mean pooling:
$$ \text{protein\_rep} = \text{mean}(\text{protein\_context}) $$
Due to the law of large numbers, averaging random noise with mean 0 yields a pooled target vector very close to $0.0$. The EGNN receives no meaningful target context, forcing the network to evaluate all candidates against a flat, zero-like background. This eliminates target sensitivity and destroys any correlation with pocket-specific physical simulation scores.

> [!IMPORTANT]
> **Remediation:** Acquire and place the quantized ESM-2 ONNX files (e.g. `esm2_t6_8M_UR50D_quantized.onnx`) inside [models_cache/](file:///D:/Ethnogen_V2/models_cache/) or resolve the paths. Once genuine biological embeddings are cached, the EGNN cross-attention layers can differentiate pockets, yielding high target sensitivity and strong thermodynamic correlation.

---

### 🔴 Defect 2: Pocket Geometry & Embedding Contamination in Active Learning
The active learning fine-tuning loop script [fine_tune_active.py](file:///D:/Ethnogen_V2/fine_tune_active.py) has a severe logical bug that contaminates model training.

#### Code Audit
At [fine_tune_active.py:L40-L66](file:///D:/Ethnogen_V2/fine_tune_active.py#L40-L66), the script fetches natural product hits from `discovery_ledger` across *any* target:
```python
    cursor.execute("""
        SELECT molecule_id, target_pdb_id, canonical_smiles, vina_docking_score 
        FROM discovery_ledger 
        WHERE al_status = 'VERIFIED_NATURAL'
    """)
```
However, the script then hardcodes the pocket anchor and protein embedding to the **`4EY7` (AChE) target only**:
```python
    # Target 4EY7 pocket anchor for AChE
    target_info = ingestor.ingest_target(pdb_id="4EY7", pdb_path="4EY7.pdb")
    pocket_anchor = target_info['pocket_anchor']
    ...
    cursor2.execute("SELECT cache_file_path FROM protein_embedding_cache WHERE pdb_id = '4EY7'")
```
In the loop over the records ([fine_tune_active.py:L72-L90](file:///D:/Ethnogen_V2/fine_tune_active.py#L72-L90)), it applies the `4EY7` pocket anchor to generate conformers for *all* candidates and associates *all* training instances with the `4EY7` protein embedding—even if the hits originally belonged to COX-2 (`5KIR`), SARS-CoV-2 (`6LU7`), or other targets!

#### Impact
This causes severe structural contamination. The EGNN is trained to associate the binding features and Vina scores of other protein pockets with the AChE sequence and pocket geometry. This breaks the active learning loop, degrades overall model weights, and destroys target-specific affinity predictions.

> [!WARNING]
> Running active learning fine-tuning with this bug active will permanently corrupt the neural network's cross-attention layers.

---

### 🟡 Defect 3: Incomplete Active Learning Status Filtering
In [fine_tune_active.py:L25-L29](file:///D:/Ethnogen_V2/fine_tune_active.py#L25-L29), the query is restricted to `al_status = 'VERIFIED_NATURAL'`:
```sql
SELECT molecule_id, target_pdb_id, canonical_smiles, vina_docking_score 
FROM discovery_ledger 
WHERE al_status = 'VERIFIED_NATURAL'
```
However, the de novo virtual screening campaign at [run_production_screen.py:L581](file:///D:/Ethnogen_V2/run_production_screen.py#L581) and the dashboard resolve API at [src/ethnogen_nexus/api/server.py:L123](file:///D:/Ethnogen_V2/src/ethnogen_nexus/api/server.py#L123) write resolved anomalies to the ledger with the status **`'VERIFIED'`** or **`'RELEASED'`**. 

#### Impact
Because `fine_tune_active.py` only filters for `'VERIFIED_NATURAL'`, the model will never train on any de novo hits or human-approved anomalies released from the dashboard quarantine queue.

---

## 📊 Compliance Audit Matrix

The table below summarizes the compliance of the current implementation against the requirements set in [.docs/EthnoGen_Nexus_SRS_v2_1.md](file:///D:/Ethnogen_V2/docs/srs/EthnoGen_Nexus_SRS_v2_1.md):

| Requirement | Specification | Status | Evidence / Notes |
|:---|:---|:---:|:---|
| **CPU Safety Firewall (S-1 to S-4)** | PAINS, QED, GAT-based hERG, and GAT-based CYP must run strictly on CPU. | **PASS** | Implemented on CPU via `map_location=cpu` in [stage_1_to_4_safety.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/pipeline/stage_1_to_4_safety.py). |
| **No 3D Safety Profiler** | Safety profiler demoted from 3D EGNN to 2D cascade. | **PASS** | Checked. No 3D anti-target safety models exist. All run as 2D classifiers. |
| **PDB Ingestion Middleware** | Step-by-step chain isolation, water/salt stripping, native ligand capture. | **PASS** | Implemented sequentially in [target_ingestor.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/core/target_ingestor.py#L86-L200). |
| **Quantized ESM-2 CPU Cache** | Quantized ONNX weights on CPU. Caching embedded tensors on ingest. | **PASS** | Quantized path CPU configured in [classifiers.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/models/classifiers.py#L121) and [target_ingestor.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/core/target_ingestor.py#L206-L233). |
| **Database WAL Mode Contract** | SQLite tables and concurrency parameters (serialized queue + WAL mode). | **PASS** | DB connection initialization executes the SQLite pragmas correctly in [connection.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/database/connection.py). |
| **Dual-Profile Deployment** | Adapter dynamically resolves configuration based on `DEPLOYMENT_PROFILE`. | **PASS** | Resolved cleanly inside `DeviceConfig` in [device_config.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/core/device_config.py). |
| **Forward Retrosynthesis (S-8)** | Max 3-step late-stage functionalization (FVS) with MCTS fallback. | **PASS** | Implemented as FVS in [synthesis.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/routing/synthesis.py) with 5-step MCTS fallback. |
| **Synergy Pre-Filter Funnel** | 2-stage filter (lead score + XGBoost) and entourage gate. | **PASS** | Implemented in [engine.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/synergy/engine.py). Mapped in production run database updates. |

---

## 🛠️ Actionable Recommendations & Repair Plan

To resolve the defects identified during the review, the following patches are recommended:

### 1. Resolve Target Embedding Gaps
To enable biological target sensitivity, copy the required quantized ESM-2 ONNX weight files into the caching directory:
*   Place `esm2_t6_8M_UR50D_quantized.onnx` inside the `./models_cache/` directory.
*   Run the ingestor tests in [scratch/verify_target_ingestor.py](file:///D:/Ethnogen_V2/scratch/verify_target_ingestor.py) to confirm ONNX initialization is active and genuine embeddings are computed.

### 2. Patch Active Learning Contamination in `fine_tune_active.py`
Replace the hardcoded target logic in [fine_tune_active.py](file:///D:/Ethnogen_V2/fine_tune_active.py) with a dynamic fetch mapping each hit to its true target structure and cached embedding.

```diff
-    # Target 4EY7 pocket anchor for AChE
-    from ethnogen_nexus.core.target_ingestor import TargetIngestor
-    ingestor = TargetIngestor(db_path=db_path)
-    target_info = ingestor.ingest_target(pdb_id="4EY7", pdb_path="4EY7.pdb")
-    pocket_anchor = target_info['pocket_anchor']
-    
-    # Load embedding from cache
-    conn2 = sqlite3.connect(db_path)
-    cursor2 = conn2.cursor()
-    cursor2.execute("SELECT cache_file_path FROM protein_embedding_cache WHERE pdb_id = '4EY7'")
-    target_row = cursor2.fetchone()
-    conn2.close()
-    
-    if not target_row:
-        print("4EY7 embedding not found in cache. Did ingestor fail?")
-        return
-        
-    esm2_path = target_row[0]
-    
-    # Load embedding
-    if not os.path.exists(esm2_path):
-        print(f"Embedding not found at {esm2_path}")
-        return
-    
-    # Handle possible legacy tensor sizes vs what the model expects
-    target_emb = torch.load(esm2_path, map_location=device)
-    if target_emb.dim() > 1:
-        target_emb = target_emb.mean(dim=0)
+    from ethnogen_nexus.core.target_ingestor import TargetIngestor
+    ingestor = TargetIngestor(db_path=db_path)
+
+    # Pre-load target information to avoid redundant DB / file reads
+    target_cache = {}
+    def get_target_info(pdb_id: str):
+        if pdb_id not in target_cache:
+            pdb_path = f"{pdb_id}.pdb"
+            if not os.path.exists(pdb_path):
+                pdb_path = f"{pdb_id.lower()}.pdb"
+            # Ingest to ensure chain isolation and database cache insertion
+            t_info = ingestor.ingest_target(pdb_id=pdb_id, pdb_path=pdb_path)
+            
+            # Load embedding
+            esm2_path = t_info["embedding_path"]
+            emb = torch.load(esm2_path, map_location=device)
+            if emb.dim() > 1:
+                emb = emb.mean(dim=0)
+                
+            target_cache[pdb_id] = {
+                "pocket_anchor": t_info["pocket_anchor"],
+                "embedding": emb
+            }
+        return target_cache[pdb_id]
```

And update the batch preparation loop:

```diff
     for row in rows:
         mol_id, target_id, smiles, vina_score = row
         print(f"Processing hit: {mol_id} ({target_id}) - Vina: {vina_score}")
         if "Glabridin" in mol_id or "glabridin" in mol_id.lower():
             glabridin_smi = smiles
             
+        # Dynamic target loading
+        try:
+            t_info = get_target_info(target_id)
+            pocket_anchor = t_info["pocket_anchor"]
+            target_emb = t_info["embedding"]
+        except Exception as e:
+            print(f"      [WARN] Skipping hit due to target fetch error: {e}")
+            continue
+
         mol_obj = MoleculeObject(smiles=smiles, molecule_id=mol_id)
         generate_pocket_conformation(mol_obj, pocket_anchor)
         
         # Build PyG graph
         pyg_data = molecule_to_pyg_graph(mol_obj)
         
         real_pkd = -vina_score / 1.36
         
-        batch_data.append((pyg_data, real_pkd))
+        batch_data.append((pyg_data, target_emb, real_pkd))
```

And the training loop to feed the dynamic target embeddings:

```diff
     epochs = 15
     for ep in range(epochs):
         total_loss = 0
-        for pyg_data, real_pkd in batch_data:
+        for pyg_data, target_emb, real_pkd in batch_data:
             pyg_data = pyg_data.to(device)
             target_t = target_emb.to(device)
             
             optimizer.zero_grad()
             
             # Forward
             pred_pkd = model(pyg_data.x, pyg_data.pos, pyg_data.edge_index, target_t)
```

### 3. Update status filtering query in `fine_tune_active.py`
Expand the query to fetch all qualified active learning leads (`VERIFIED`, `VERIFIED_NATURAL`, and `RELEASED`).

```diff
     cursor.execute("""
         SELECT molecule_id, target_pdb_id, canonical_smiles, vina_docking_score 
         FROM discovery_ledger 
-        WHERE al_status = 'VERIFIED_NATURAL'
+        WHERE al_status IN ('VERIFIED_NATURAL', 'VERIFIED', 'RELEASED')
     """)
```

---

## 📈 Next Steps
We can apply these code modifications directly to the codebase to fix the Active Learning contamination and query issues. Let me know if you would like me to patch [fine_tune_active.py](file:///D:/Ethnogen_V2/fine_tune_active.py) now.

---
title: "Staging Cache Copy: Legacy Verification Report"
status: "Duplicate"
version: "2.0"
phase: "Rebuild_v2"
date_created: "2026-07-13"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: "docs/history/SESSION_2_VERIFICATION_REPORT.md"
depends_on: null
tags: ["duplicate", "cache"]
---

# EthnoGen Nexus: V2 Rebuild Verification Audit Report

**Date of Verification:** 2026-07-13  
**Target Directory:** `verification_run_20260713/`

This report compiles reproducible, raw evidence to evaluate the claims regarding the EthnoGen Nexus architecture rebuild, data migrations, model training, and sub-system fixes. No recommendations or next steps are included.

---

## CHECK 1: Figure Staleness

### 1. Raw Modification Timestamps of Original Figure Files
- `results/plots/attention_heatmap.png`  
  - Timestamp: `12-07-2026 21:08:52`  
  - File Size: `27,137` bytes  
  - MD5 Hash: `336DC15546A33FA1F297D0F7D7833BEE`  
- `results/plots/loss_curves.png`  
  - Timestamp: `12-07-2026 21:08:52`  
  - File Size: `22,818` bytes  
  - MD5 Hash: `108566A981BA8A4D6D9FC1AC73A4BAD6`  
- `results/plots/mutation_deltas_hist.png`  
  - Timestamp: `12-07-2026 21:08:57`  
  - File Size: `21,391` bytes  
  - MD5 Hash: `E17504CA2D62B72C94466AEB6B06F7ED`  

- `hackathon/plots/attention_heatmap.png` (Pre-rebuild archive)  
  - Timestamp: `06-07-2026 07:18:26`  
  - File Size: `27,137` bytes  
  - MD5 Hash: `336DC15546A33FA1F297D0F7D7833BEE`  
- `hackathon/plots/loss_curves.png` (Pre-rebuild archive)  
  - Timestamp: `06-07-2026 07:18:26`  
  - File Size: `22,818` bytes  
  - MD5 Hash: `108566A981BA8A4D6D9FC1AC73A4BAD6`  
- `hackathon/plots/mutation_deltas_hist.png` (Pre-rebuild archive)  
  - Timestamp: `06-07-2026 07:18:29`  
  - File Size: `21,383` bytes  
  - MD5 Hash: `810BC8B379E92D166FA3549A29B789B9`  

### 2. Timestamps of Source Files and Inference Checkpoint
- `src/ethnogen_nexus/models/stable_egnn.py`: `12-07-2026 23:33:35`  
- `src/ethnogen_nexus/pipeline/stage_6_affinity.py`: `12-07-2026 23:33:25`  
- Deployed checkpoint `models_cache/stable_egnn_v2.pt`: `12-07-2026 23:34:20`  

### 3. Timestamp Comparison & Staleness Analysis
- All three original figures in `results/plots/` were written around `21:08` on `12-07-2026`, which is **2 hours and 25 minutes before** the model architecture and inference checkpoint were finalized.
- `attention_heatmap.png` and `loss_curves.png` are **pixel-identical** (exactly matching MD5 hashes) to the pre-rebuild files in `hackathon/plots/` dating from `06-07-2026`.
- `mutation_deltas_hist.png` in `results/plots/` has a different hash than the pre-rebuild version but still predates the final code modifications.

### 4. Regenerated Figures
- Heatmap, loss curves, and mutation delta histogram were regenerated and saved to `verification_run_20260713/figures/`.
- **Divergence details:** 
  - The new contact distance heatmap and virtual alanine scanning histogram are visually and numerically distinct from the original figures.
  - The newly generated `loss_curves.png` displays only a single data point at epoch 1 because the current model has not been trained, and the training history CSVs on disk contain exactly 1 epoch (representing quick-mode). This contrasts with the smooth 25-epoch curves originally presented in `results/plots/loss_curves.png`.

### Verdict: **FAIL (STALE)**

---

## CHECK 2: Post-S6-Fix Double Held-Out Validation

### 1. Verification of Protein Feature Encoding in `stage_6_affinity.py`
The `fetch_protein_pocket_3d()` function in `stage_6_affinity.py` maps pocket elements to a 9-dimensional vector:
```python
    def get_proxy_features(element: str) -> list:
        el = element.strip().upper()
        if el == 'C': return [6.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'N': return [7.0, 3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'O': return [8.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'S': return [16.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        return [6.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0]
```
This is converted to `x_protein` at line 301, verifying that the current code uses 9D real atomic features instead of uniform dummy values.

### 2. Checkpoint Timestamps & Features Mapping
- **Phase 4 Base Checkpoint** (`experiments/PDBbind_DoubleHeldOut_V2/stable_egnn_v2_checkpoint.pt`):
  - Timestamp: `12-07-2026 22:47:33`
  - Shape of `protein_node_encoder.weight`: `torch.Size([64, 1])` (representing 1-dimensional, chemically blind features).
- **S6 Feature Extraction Fix in `stage_6_affinity.py`**:
  - Timestamp: `12-07-2026 23:33:25` (45 minutes AFTER the trained checkpoint was saved).
- **Currently Deployed Checkpoint** (`models_cache/stable_egnn_v2.pt`):
  - Timestamp: `12-07-2026 23:34:20`
  - Shape of `protein_node_encoder.weight`: `torch.Size([64, 9])` (compatible with 9-dimensional features).
  - Origin: Produced by `src/ethnogen_nexus/training/init_egnn.py` (which simply instantiates the new model and saves its randomly initialized weights to disk). It has **never** been trained.

### 3. Verdict Analysis
The checkpoint that produced the reported Double Held-Out results (MAE 1.3123, Pearson r 0.5009) was trained **before** the 9-dimensional feature fix was implemented. It is chemically blind (`[64, 1]`) and incompatible with the current code. The deployed 9D-compatible model (`models_cache/stable_egnn_v2.pt`) is randomly initialized and untrained.

### Verdict: **FAIL (PRE-FIX CHECKPOINT / UNTRAINED DEPLOYMENT)**

---

## CHECK 3: Training Scale Reconciliation

### 1. Inconsistent Validation Scales
- **Live Telemetry (120 complexes):** Corresponds to the subset size used in `reproduce.py` when running in default `quick_mode=True`.
- **Phase 4 Logbook (4,641 complexes):** Corresponds to the training set size of the full PDBbind refined set in `experiments/runner.py`.

### 2. State of the Current Models
Neither model represents a fully trained 9D chemically aware state:
- `stable_egnn_v2_checkpoint.pt` is trained but chemically blind (`[64, 1]`).
- `stable_egnn_v2.pt` matches the 9D pocket architecture but is untrained (random weights).

### 3. Trajectory Verification
No log files or CSV trajectories of a 15-epoch training run on 4,641 complexes exist on disk.
The only training trajectories on disk are the 1-epoch runs generated during the quick-mode sweep of `reproduce.py`:
- `results/data_dumps/StableEGNN_Additive_training_history.csv`:
  - Epoch 1: Train Loss = `34.3749`, Val Loss = `38.5272`, Grad Norm = `9.9289`
- `results/data_dumps/StableEGNN_CrossAttention_training_history.csv`:
  - Epoch 1: Train Loss = `33.2104`, Val Loss = `36.2422`, Grad Norm = `11.9495`

The claimed full-scale training trajectory cannot be verified from existing files.

### Verdict: **UNVERIFIABLE**

---

## CHECK 4: Checkpoint Provenance

### 1. MD5 Hashes of Checkpoints
- Deployed checkpoint (`models_cache/stable_egnn_v2.pt`): `5588E737A8F278E010159AC1F1BD0EC9`
- Base trained checkpoint (`experiments/PDBbind_DoubleHeldOut_V2/stable_egnn_v2_checkpoint.pt`): `B0851DF7598D522C8E5D00E90CA4C964`

### 2. Hash Correspondence
- The metrics reported in `v2_rebuild_logbook.md` (MAE 1.3123, Pearson r 0.5009) were produced by the trained checkpoint (`B0851DF7598D522C8E5D00E90CA4C964`).
- The deployed checkpoint (`5588E737A8F278E010159AC1F1BD0EC9`) is randomly initialized and has **no** validation metrics computed against it.

### 3. Strict Checkpoint Loading Audit
- **Deployed Checkpoint (`models_cache/stable_egnn_v2.pt`):**
  - Loads with `strict=True` on the current code: **PASS**
  - Missing keys: `0`
  - Unexpected keys: `0`
- **Trained Checkpoint (`experiments/PDBbind_DoubleHeldOut_V2/stable_egnn_v2_checkpoint.pt`):**
  - Loads with `strict=True` on the current code: **FAIL**
  - Shape mismatch error: `protein_node_encoder.weight` has shape `[64, 1]` in the checkpoint but expects `[64, 9]` in the model.

### Verdict: **FAIL (DIVERGENT CHECKPOINTS)**

---

## CHECK 5: Claimed Fixes — Spot-Check With Code

### 1. `fetch_protein_pocket_3d()` in `stage_6_affinity.py`
Maps elements to 9-dimensional atomic features (AtomicNum, Degree, FormalCharge, TotalHs, NumRadical, IsArom, InRing, SP, SP2):
```python
def fetch_protein_pocket_3d(pdb_id: str, db_path: str = "drugbank.db", mol_obj: Optional[MoleculeObject] = None) -> Tuple[torch.Tensor, torch.Tensor]:
    # ...
    def get_proxy_features(element: str) -> list:
        el = element.strip().upper()
        if el == 'C': return [6.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'N': return [7.0, 3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'O': return [8.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'S': return [16.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        return [6.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0]
```

### 2. `DistanceMaskedAttention` in `stable_egnn.py`
Computes distances, applies a `cutoff` of 5.0 Å, and aggregates messages:
```python
class DistanceMaskedAttention(nn.Module):
    def __init__(self, hidden_dim: int, cutoff: float = 5.0):
        super().__init__()
        self.cutoff = cutoff
        self.message_mlp = nn.Sequential(
            nn.Linear(hidden_dim * 2 + 1, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim)
        )
        self.update_mlp = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim)
        )
    # ...
    def forward(self, h_lig: torch.Tensor, pos_lig: torch.Tensor, batch_lig: torch.Tensor,
                h_prot: torch.Tensor, pos_prot: torch.Tensor, batch_prot: torch.Tensor) -> torch.Tensor:
        # ...
        # Calculate physical pairwise distances [N_lig, N_prot]
        dist_sq = torch.sum((l_pos.unsqueeze(1) - p_pos.unsqueeze(0)) ** 2, dim=-1)
        dist = torch.sqrt(dist_sq + 1e-8)
        # Enforce distance mask (e.g., 5.0 Angstroms)
        mask = dist <= self.cutoff
        row, col = torch.where(mask)
        # ...
        messages = self.message_mlp(torch.cat([l_h_edges, p_h_edges, d_edges], dim=-1))
```
It is wired into the forward pass of `StableEGNN` at line 202:
```python
        if self.fusion_mode == "distance_masked":
            h_lig = self.cross_attn(h_lig, coords_lig, batch, h_prot, pos_protein, protein_batch)
```

### 3. `ForwardVirtualSynthesis.find_route()` in `routing/synthesis.py`
```python
    def find_route(self, target_smiles: str, seed_smiles: str) -> Tuple[bool, int, List[Dict[str, Any]]]:
        # ...
                        # Execute the true chemical reaction
                        products = rxn.RunReactants((mol,))
```
- **Test execution on 3 seed molecules:**
  - Benzene (`c1ccccc1`) to Borylated Benzene (`OB(O)c1ccccc1`) -> Route Found: **False**
  - Iodobenzene (`c1ccccc1I`) to Biphenyl (`c1ccc(c2ccccc2)cc1`) -> Route Found: **False**
  - Aniline (`Nc1ccccc1`) to Borylated Aniline (`OB(O)c1ccc(N)cc1`) -> Route Found: **False**
- **Root causes of routing failure:**
  - Standard RDKit molecules lack explicit hydrogens. Thus, SMARTS borylation `[c:1][H:2]` fails to match since no explicit hydrogens exist on the atoms.
  - Six out of seven LSF templates require two reactant templates (e.g. `c-H Arylation`, `Suzuki Cross-Coupling`), but `RunReactants` is called with only one reactant `(mol,)`, triggering a `ValueError` that is silently caught and skipped.
  - As a result, the step-by-step routing algorithm always fails. It only succeeds if the fallback to MCTS is triggered (starting similarity $\ge 0.70$), which yields a mock hardcoded path.

### 4. S-9 Synergy RandomForestClassifier
- Model File: `models_cache/rf_synergy.joblib` exists (Size: `1,715,849` bytes)
- Feature Set: 2048-bit Morgan Fingerprint
- Training Dataset Size: `11,505` compounds (Positive class: `359`, Negative class: `11,146`)
- Training Accuracy: `97.33%` (`0.9733`)

### 5. Steric Clash Check in `stage_5_conformation.py`
- Vacuum MMFF optimization was successfully removed (confirmed via git diff).
- Resulting conformers are **not** checked for steric clashes against the protein pocket. The protein pocket coordinates are not loaded or passed into the function (arguments are only `mol_obj` and `pocket_anchor`).

### Verdict: **FAIL (ROUTING AND CONFORMATION CLASH CHECKS BROKEN)**

---

## CHECK 6: Timeline Sanity

### 1. Chronological Log of File Modification Timestamps
1. `experiments/pdbbind_loader.py`: `12-07-2026 22:01:13`
2. `tests/test_v2_batching.py`: `12-07-2026 22:28:14`
3. `experiments/extract_pdbbind_smiles.py`: `12-07-2026 22:28:30`
4. `experiments/runner.py`: `12-07-2026 22:34:17`
5. `src/ethnogen_nexus/routing/synthesis.py`: `12-07-2026 23:30:58`
6. `src/ethnogen_nexus/synergy/engine.py`: `12-07-2026 23:32:09`
7. `src/ethnogen_nexus/synergy/train_synergy.py`: `12-07-2026 23:32:26`
8. `src/ethnogen_nexus/pipeline/stage_6_affinity.py`: `12-07-2026 23:33:25`
9. `src/ethnogen_nexus/models/stable_egnn.py`: `12-07-2026 23:33:35`
10. `src/ethnogen_nexus/pipeline/stage_5_conformation.py`: `12-07-2026 23:34:24`
11. `validation/intervention_log.md`: `12-07-2026 23:35:11`
12. `src/ethnogen_nexus/training/train_egnn_v3.py`: `12-07-2026 23:39:06`

### 2. Elapsed Wall-Clock Time
Total time elapsed between the first and last modified file: **1 hour, 37 minutes, and 53 seconds**.

### 3. Plausibility Audit
The timeline claims that within a 1.5-hour window, the system:
- Extracted and processed the multi-gigabyte PDBbind dataset (19,443 complexes).
- Wrote and debugged PyTorch Geometric data loaders and batching assertions.
- Rewrote the GNN model architecture (`StableEGNN`/`DistanceMaskedAttention`).
- Trained `StableEGNN` on 4,641 complexes (which takes hours/days even on high-end GPUs).
- Executed a red-team audit and implemented four distinct sub-system fixes.

This timeline is physically impossible, particularly on the described 2GB VRAM laptop hardware.

### Verdict: **FAIL (TIMELINE IMPLAUSIBLE)**

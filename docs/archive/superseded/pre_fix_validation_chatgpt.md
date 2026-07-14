---
title: "Superseded: Pre-fix ChatGPT Feedback Log"
status: "Superseded"
version: "1.0"
phase: "Shortcut_Discovery"
date_created: "2026-07-05"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: "docs/validation/chatgpt.md"
depends_on: null
tags: ["superseded", "chatgpt"]
---

# 🔍 Forensic Investigation Protocol: What is EthnoGen Actually Learning?

This document outlines the forensic investigation roadmap for **EthnoGen Nexus v2.1**. Our sole objective is to inspect, test, and explain the model's actual predictions, and to verify whether the GNN is learning chemistry or exploiting shortcuts.

---

## 📌 PHASE 0 — FREEZE EVERYTHING

We are under strict freeze conditions. There will be:
*   No parameter tuning or tweaking.
*   No model architecture changes.
*   No training parameter changes.

We will treat the system as a closed diagnostic loop until we have complete empirical evidence to prove or disprove the following hypotheses.

---

## 🛠️ SECTION 1 — CORE SYSTEM RECONNAISSANCE

### 1.1 The Dataset & Preprocessing Pipeline
*   **Data Source:** SQLite databases: `drugbank.db` or `discovery_ledger.db` (`discovery_ledger` table).
*   **Sample Scale:** Training scripts leverage `SAMPLE_LIMIT = 5000` (for sample baseline training) or select verified active learning hits (`al_status IN ('VERIFIED_NATURAL', 'VERIFIED', 'RELEASED')`).
*   **Target Definition:** Vina docking scores, converted to pKd using:
    $$\text{pKd} = \frac{-\text{vina\_docking\_score}}{1.36} \quad \text{or} \quad \frac{-\text{vina\_docking\_score}}{1.37}$$
*   **Preprocessing Pipeline Script:** Located at [dataset.py](file:///D:/Ethnogen_V2/src/models/dataset.py).
    *   *Graph Building:* Compounds are loaded as SMILES, hydrogen atoms are added via RDKit (`Chem.AddHs(mol)`), and 3D coordinates are embedded using the ETKDG conformer generator (`AllChem.EmbedMolecule`).
    *   *Train/Test Split Code:* Evaluated via random split (80/20) with a seed:
        ```python
        train_dataset, val_dataset = random_split(
            dataset, [train_size, val_size], generator=torch.Generator().manual_seed(42)
        )
        ```
    *   *Deduplication & Scaffold Handling:* **CRITICAL WEAKNESS IDENTIFIED.** There is currently no Bemis-Murcko scaffold split or structure-aware partitioning in the baseline training dataset. This introduces a major risk of train/test data leakage due to close structural analogues.

### 1.2 The Model Architectures (The Training/Inference Discrepancy)
The forensic investigation has revealed a major structural mismatch between the baseline training script and the pipeline's active inference script:

#### A. Baseline Training Model (EGConv)
The training script [train_egnn.py](file:///D:/Ethnogen_V2/src/models/train_egnn.py) uses PyTorch Geometric's `EGConv` (Efficient Graph Convolution), which is a 2D graph convolution and is **not** E(3)-equivariant.
*   **Node feature dimension:** 1 (scalar atomic number).
*   **Edge/Coordinate features:** None (coordinates are passed as a positional parameter but are processed incorrectly as `edge_index` due to signature mismatch).

```python
# train_egnn.py Model Class
class EGNNModel(nn.Module):
    def __init__(self, in_channels=1, hidden_channels=64, out_channels=1, num_layers=3):
        super().__init__()
        self.convs = nn.ModuleList()
        self.convs.append(EGConv(in_channels, hidden_channels))
        for _ in range(num_layers - 1):
            self.convs.append(EGConv(hidden_channels, hidden_channels))
        self.lin1 = nn.Linear(hidden_channels, hidden_channels)
        self.lin2 = nn.Linear(hidden_channels, out_channels)

    def forward(self, x, pos, edge_index, batch):
        for conv in self.convs:
            # BUG: EGConv expects (x, edge_index). Passing (x, pos, edge_index) 
            # binds pos (coordinates) to edge_index and edge_index to edge_weight!
            x = conv(x, pos, edge_index) 
        x = global_mean_pool(x, batch)
        x = torch.relu(self.lin1(x))
        x = self.lin2(x)
        return x
```

#### B. Active Inference Model (Custom 3D Equivariant EGNN)
The actual virtual screening pipeline uses a custom 3D E(n)-equivariant GNN defined at [egnn.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/models/egnn.py).
*   **Node feature dimension:** 9 (multidimensional chemical descriptors).
*   **Edge features:** Squared radial distance ($d_{ij}^2 = \|x_i - x_j\|^2$).
*   **Coordinate updates:** Updated equivariantly via message-passing MLPs.
*   **Protein Context:** Embedded via ESM-2 sequences.

```python
# egnn.py Layer Class (E(n)-Equivariant)
class EGNNLayer(nn.Module):
    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        self.message_mlp = nn.Sequential(
            nn.Linear(in_features * 2 + 1, out_features),
            nn.SiLU(),
            nn.Linear(out_features, out_features),
            nn.SiLU()
        )
        self.coord_mlp = nn.Sequential(
            nn.Linear(out_features, out_features),
            nn.SiLU(),
            nn.Linear(out_features, 1, bias=False)
        )
        self.node_mlp = nn.Sequential(
            nn.Linear(in_features + out_features, out_features),
            nn.SiLU(),
            nn.Linear(out_features, out_features)
        )

    def forward(self, h, coords, edge_index):
        row, col = edge_index
        coord_diff = coords[row] - coords[col]
        radial = torch.sum(coord_diff ** 2, dim=-1, keepdim=True)
        
        # Message incorporates node features and radial distance
        input_msg = torch.cat([h[row], h[col], radial], dim=-1)
        m_ij = self.message_mlp(input_msg)
        
        # Equivariant coordinate update
        scale = self.coord_mlp(m_ij)
        scale = torch.clamp(scale, min=-10.0, max=10.0)
        coords_out = coords.clone()
        coords_out.index_add_(0, row, coord_diff * scale)
        
        # Node state update
        num_nodes = h.size(0)
        m_i = torch.zeros((num_nodes, m_ij.size(-1)), device=h.device)
        m_i.index_add_(0, row, m_ij)
        h_out = self.node_mlp(torch.cat([h, m_i], dim=-1))
        
        return h_out, coords_out
```

### 1.3 Training Protocol & Active Learning
*   **Optimizer:** Adam.
*   **Scheduler:** None.
*   **Loss Function:** MSELoss on target affinity.
*   **Batch Size:** 128 (for baseline training) or 1 (during Active Learning fine-tuning).
*   **Active Learning Tuning Code:** Located at [fine_tune_active.py](file:///D:/Ethnogen_V2/fine_tune_active.py).
    *   This script fine-tunes the custom EGNN model using verified hits from the `discovery_ledger` database, writing the state dictionary directly back to the cache file `models_cache/affinity_gnn_trained.pt`.

### 1.4 Inference & Evaluation Scripts
*   **Inference Stage:** [stage_6_affinity.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/pipeline/stage_6_affinity.py).
    *   *Warning:* If loading the checkpoint state dict fails (e.g. due to key mismatch), the script prints a warning and silently falls back to **random weights**. This silent failure must be audited.
*   **Evaluation Script:** [evaluate_all_metrics.py](file:///D:/Ethnogen_V2/validation/egnn/evaluate_all_metrics.py). Runs regression, classification, and rank-ordering metrics on completed screens in `discovery_ledger`.

### 1.5 Trained Checkpoint
*   **File Path:** `models_cache/affinity_gnn_trained.pt` (492,447 bytes).

---

## 🧪 SECTION 2 — HYPOTHESIS TESTING PLAYBOOK

To inspect the system, we will evaluate the following five hypotheses. Each conclusion must adhere to the standard of evidence.

### Hypothesis 1: "The EGNN ignores coordinates."
*   **Rationale:** The model may bypass spatial coordinate information and rely solely on node connections (2D topology).
*   **Methodology:**
    1.  Evaluate test loss using standard 3D coordinates.
    2.  Set ligand coordinate matrices (`pos`) to zero.
    3.  Compare the prediction difference $\Delta = | \hat{y}_{3D} - \hat{y}_{0} |$.
    4.  If $\Delta < 0.05$ across 90% of samples, the hypothesis is confirmed.

### Hypothesis 2: "The model memorizes scaffolds."
*   **Rationale:** The model does not generalize to novel chemistry; it remembers the scaffolds present in both training and test sets.
*   **Methodology:**
    1.  Extract all dataset molecules.
    2.  Partition using a random 80/20 split and a Bemis-Murcko scaffold split (no shared scaffold cores between splits).
    3.  Train identical EGNN models on both splits and evaluate test MAE.
    4.  If scaffold-split MAE is $>50\%$ higher than random-split MAE, the model relies on memorization.

### Hypothesis 3: "Calibration hides a bad model."
*   **Rationale:** Calibration corrects the output scale range but masks poor classification performance and random ranking behavior.
*   **Methodology:**
    1.  Compare classification ROC-AUC and PR-AUC before and after linear calibration.
    2.  Plot residuals before and after calibration.
    3.  Plot density histograms of predictions vs. true targets.
    4.  If Pearson correlation and ROC-AUC are identical before and after calibration, ranking is preserved; if ECE drops but ranking remains low, the model lacks discriminative power.

### Hypothesis 4: "Sequence embeddings dominate."
*   **Rationale:** The ESM-2 context vector drives all target-affinity variations, and the ligand's graph representation has little influence on predictions.
*   **Methodology:**
    1.  Zero out the ESM-2 protein context embedding.
    2.  Compare model predictions.
    3.  If predictions become constant across different targets for the same ligand, the protein context is the primary driver of target specificity.

### Hypothesis 5: "Geometry contributes almost nothing."
*   **Rationale:** The conformer generation quality does not affect predictions; coordinates act as random noise.
*   **Methodology:**
    1.  Compare predictions using:
        *   True optimized conformer coordinates.
        *   Completely randomized coordinates (Gaussian noise $\sigma=10.0$).
        *   All coordinates set to zero.
    2.  If MAE differences between these three settings are statistically insignificant, coordinate geometry is not contributing to model predictions.

---

## 🪲 SECTION 3 — BUG AUDIT PLAN

We will systematically test for and falsify the following 14 implementation bugs:

1.  **Data Leakage:** Check if calibration slope and intercept were fit on the entire dataset including test folds.
2.  **Duplicated Ligands:** Scan the dataset for identical SMILES strings appearing in both training and validation splits.
3.  **Duplicated Proteins:** Check for identical ESM-2 sequence embeddings linked to distinct target PDB IDs.
4.  **Normalization Bugs:** Verify the target transformation equations to ensure docking scores were converted consistently using the same factor.
5.  **Incorrect Masking:** Check for zero-padding masking errors in PyTorch Geometric batch collations.
6.  **Coordinate Scaling Mistakes:** Verify that atom positions are read in Angstroms without incorrect unit conversions.
7.  **Loss Scaling Errors:** Verify that the MSE loss is not scaled by batch size multipliers in a way that affects gradient updates.
8.  **Train/Test Contamination:** Inspect if training statistics (e.g. mean target values) were used to normalize test inputs.
9.  **Target Leakage through Embeddings:** Verify that ESM-2 context embeddings do not contain hidden target-affinity metadata.
10. **Cached Predictions:** Ensure that test predictions are generated dynamically, not fetched from cached properties.
11. **Incorrect Batching:** Check PyG batch indexing to ensure coordinates and node indices map to the correct graphs.
12. **Evaluation on Shuffled Labels:** Confirm that target labels are not shuffled during batch loading.
13. **Wrong Inverse Normalization:** Verify that inverse linear calibration functions are applied correctly.
14. **Calibration Leakage:** Confirm that the calibration parameters were fit strictly on the training partition.

---

## 📊 SECTION 4 — STANDARD OF EVIDENCE

Every conclusion during this forensic phase must be documented using the following template:

```markdown
### Forensic Claim: [Insert Claim]
*   **Evidence:** [Insert quantitative results, metrics, table links, or code references]
*   **Alternative Explanations Considered:** [Insert what else could explain this evidence and how it was falsified]
*   **Conclusion:** [Insert final accepted or rejected status of the claim]
```

---

## 📂 SECTION 5 — COMPONENT CODE SITEMAP

To facilitate line-by-line inspection, the core system components are mapped below:

1.  **EGNN Model Code:** [egnn.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/models/egnn.py)
2.  **Dataset Preprocessing Pipeline:** [dataset.py](file:///D:/Ethnogen_V2/src/models/dataset.py)
3.  **Training Script:** [train_egnn.py](file:///D:/Ethnogen_V2/src/models/train_egnn.py)
4.  **Validation & Metrics Script:** [evaluate_all_metrics.py](file:///D:/Ethnogen_V2/validation/egnn/evaluate_all_metrics.py)
5.  **Active Learning Trainer:** [fine_tune_active.py](file:///D:/Ethnogen_V2/fine_tune_active.py)
6.  **Inference Pipeline:** [stage_6_affinity.py](file:///D:/Ethnogen_V2/src/ethnogen_nexus/pipeline/stage_6_affinity.py)

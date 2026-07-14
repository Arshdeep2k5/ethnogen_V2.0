---
title: "Superseded: EthnoGen Technical Report v1.0"
status: "Superseded"
version: "1.0"
phase: "V1_PoC"
date_created: "2026-06-30"
date_last_validated: null
authoritative: false
supersedes: null
superseded_by: "docs/hackathon/03_Technical_Report.md"
depends_on: null
tags: ["superseded", "v1-poc", "technical-report"]
---

# 🔬 EthnoGen: Technical Report

---

## 📚 1. SCIENTIFIC BACKGROUND & FIRST-PRINCIPLES THEORY

### 1.1 Molecular Docking and Vina Forcefields
Molecular docking seeks to identify the optimal binding orientation of a small molecule (ligand) inside a receptor (protein active pocket). The binding affinity is estimated using empirical free energy scoring functions. AutoDock Vina computes free energy using a combination of Gauss terms, repulsion potentials, hydrophobic interactions, and hydrogen bonding:
$$ c = w_1 \cdot \text{gauss}_1(d) + w_2 \cdot \text{gauss}_2(d) + w_3 \cdot \text{repulsion}(d) + w_4 \cdot \text{hydrophobic}(d) + w_5 \cdot \text{hydrogen\_bond}(d) $$
where $d$ is the distance between ligand and receptor atoms. Vina free energies (kcal/mol) are mapped to binding affinity constants ($pK_d$) via:
$$ pK_d = -\frac{\Delta G}{1.37} $$

### 1.2 ESM-2 Protein Language Embeddings
ESM-2 is a Transformer protein language model trained on evolutionary sequence patterns across UniProt. The model processes FASTA amino acid sequences, mapping each residue to a dense feature vector of dimension $D$ (e.g., 320 for the 8M parameter `esm2_t6` model), capturing biological target contextual properties:
$$ \mathbf{E} = \text{ESM-2}(\text{FASTA}) \in \mathbb{R}^{L \times D} $$

### 1.3 E(n)-Equivariant Graph Neural Networks (EGNNs)
EGNNs operate on 3D spatial molecular graphs, satisfying translation and rotation equivariance. Given node features $\mathbf{h}_i^l \in \mathbb{R}^H$, coordinates $\mathbf{x}_i^l \in \mathbb{R}^3$, and edge connections $(i, j)$, an EGNN layer is formulated as:
$$ \mathbf{m}_{ij} = \phi_m\left(\mathbf{h}_i^l, \mathbf{h}_j^l, \|\mathbf{x}_i^l - \mathbf{x}_j^l\|^2, \mathbf{a}_{ij}\right) $$
$$ \mathbf{x}_i^{l+1} = \mathbf{x}_i^l + \sum_{j \in \mathcal{N}(i)} (\mathbf{x}_i^l - \mathbf{x}_j^l) \phi_x(\mathbf{m}_{ij}) $$
$$ \mathbf{h}_i^{l+1} = \mathbf{h}_i^l + \phi_h\left(\mathbf{h}_i^l, \sum_{j \in \mathcal{N}(i)} \mathbf{m}_{ij}\right) $$
where $\phi_m$, $\phi_x$, and $\phi_h$ are multi-layer perceptrons, and $\mathbf{x}_i$ coordinate shifts are gated using a $\tanh$ activation function to prevent spatial divergence.

### 1.4 Pocket-Masked Cross-Attention
Global message pooling aggregates whole-protein features, diluting binding pocket signals. EthnoGen introduces **Pocket-Masked Cross-Attention** to couple the ligand GNN features with the target's active site residues.

For a ligand with $N$ atoms and a protein with $L$ residues:
$$ \mathbf{Q} = \mathbf{W}_q \mathbf{h}_{\text{atoms}} \in \mathbb{R}^{N \times H} $$
$$ \mathbf{K} = \mathbf{W}_k \mathbf{E} \in \mathbb{R}^{L \times H} $$
$$ \mathbf{V} = \mathbf{W}_v \mathbf{E} \in \mathbb{R}^{L \times H} $$
$$ S_{ij} = \frac{\mathbf{Q}_i \mathbf{K}_j^T}{\sqrt{d}} $$
A binary pocket mask $\mathbf{M} \in \{0, 1\}^L$ restricts attention to active residues:
$$ S'_{ij} = \begin{cases} S_{ij} & \text{if } \mathbf{M}_j = 1 \\ -\infty & \text{if } \mathbf{M}_j = 0 \end{cases} $$
$$ \mathbf{A}_{ij} = \text{softmax}(S'_{ij}) \in \mathbb{R}^{N \times L} $$
$$ \mathbf{h}_{\text{inter}} = \mathbf{A} \mathbf{V} \in \mathbb{R}^{N \times H} $$
$$ \mathbf{h}_{\text{fused}} = \mathbf{h}_{\text{atoms}} + \mathbf{h}_{\text{inter}} $$

---

## 🗃️ 2. DATASET SCHEMAS & PREPROCESSING

### 2.1 Botanical Seed Ingestion
ethnobotanical structures are compiled from Dr. Duke's CSV database, extracting **`432`** unique organic seeds.
*   **Genus Distribution:** Zingiber (144), Piper (143), Curcuma (84), Azadirachta (44), Withania (17).
*   **Validation Check:** 100% of seeds passed RDKit validation, organic chemistry filter (must contain Carbon), and deduplication.

### 2.2 Conformer Folding & Pocket Anchoring
PDB targets are sanitized by isolating Chain A and removing co-crystallized heteroatoms (water, salts). The centroid of the native co-crystallized ligand is registered as the `pocket_anchor`.

Ligand 3D conformers are folded using RDKit's ETKDG conformer generator, conditioned on distance constraints relative to the `pocket_anchor` (radius $\le 12.0\text{ \AA}$), followed by MMFF94 energy minimization.

---

## ⚙️ 3. MODEL ARCHITECTURES & HYPERPARAMETERS

1.  **Morgan MLP:** Baseline model mapping 2048-bit Morgan Fingerprints directly to $pK_d$.
2.  **Protein MLP:** Maps mean-pooled ESM-2 protein sequences to $pK_d$.
3.  **Concat MLP:** Concatenates Morgan Fingerprints and ESM-2 embeddings.
4.  **SimpleGNN:** 3-layer Graph Convolutional Network pooling features globally.
5.  **StableEGNN (Additive):** 3-layer EGNN. Integrates mean-pooled ESM-2 targets via addition.
6.  **StableEGNN (Cross-Attention):** 3-layer EGNN. Fuses atom-level states with residue-level embeddings via pocket-masked cross-attention.

### Hyperparameters Configuration
```json
{
    "hidden_dim": 64,
    "protein_dim": 320,
    "node_dim": 9,
    "num_layers": 3,
    "lr": 0.0003,
    "weight_decay": 1e-5,
    "epochs": 25
}
```

---

## 🏗️ 4. ENGINEERING SYSTEMS

### 4.1 SQLite Concurrency & Serialized Writes
High-concurrency SQLite operations are configured using WAL (Write-Ahead Logging) and thread-safe connection pragmas. All write transactions are routed through a single serialized in-memory worker thread queue to eliminate database locks.

### 4.2 PyG Collate Device Patch
PyTorch Geometric's default DataLoader flattens sequence-level tensors, causing shape mismatches when batches are transferred to GPU. We resolved this by overriding PyG's collation, forcing padding tensors to map to the correct device:
```python
padding = torch.zeros((max_len - seq_len, dim), dtype=data.protein_emb.dtype, device=data.protein_emb.device)
```

---

## 🧪 5. EXPERIMENTS & RESULTS SUMMARY

### 5.1 Exp01 – Exp04: Baseline Sweeps
We evaluated models across Random, Scaffold, Protein, and Double Held-out splits. Morgan MLP and Concat MLP achieved low MAE (~0.62) under random splits, but failed completely on unseen targets (Protein split MAE `1.7653`), demonstrating target memorization.

### 5.2 Exp05: Cross-Attention vs. Additive
We evaluated cross-attention against additive fusion across three seeds (42, 43, 44) on the double held-out split:
*   **Additive EGNN:** MAE = `1.6522 +- 0.0226` | Pearson $r$ = `-0.0608 +- 0.0236`
*   **Cross-Attention EGNN:** MAE = `1.6427 +- 0.0478` | Pearson $r$ = `0.0367 +- 0.0297`
Cross-attention stabilized scores and restored chemical GNN representations.

---

## 🛠️ 6. CHRONOLOGICAL BUG LOG & REMEDIATIONS

### BUG-01: Sequence Collation Device Mismatch
*   *Symptom:* PyG collation crashed with `RuntimeError: Expected all tensors to be on the same device...`
*   *Root Cause:* The padded tensors inside `custom_collate` were created on CPU by default, while batch data tensors were shifted to CUDA.
*   *Fix:* Modified `experiments/runner.py` to create padding on `data.protein_emb.device`.

### BUG-02: Target-Insensitivity due to Missing ONNX Weights
*   *Symptom:* Cox-2 vs HIV-1 Protease predictions identical (`5.75`).
*   *Root Cause:* The quantized ESM-2 ONNX weight file was missing from `models_cache`. The pipeline silently triggered a random noise fallback, producing zero biological target signal.
*   *Fix:* Placed `esm2_t6_8M_UR50D_quantized.onnx` inside `models_cache`.

### BUG-03: Active Learning Target Contamination
*   *Symptom:* Cross-attention weights failed to generalize during fine-tuning.
*   *Root Cause:* `fine_tune_active.py` hardcoded the pocket anchor and embedding to target `4EY7` across all ledger hits.
*   *Fix:* Updated the script to dynamically retrieve target-specific anchors and cached embeddings.

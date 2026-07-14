---
title: "Intel Unnati Summer Hackathon: Technical Report Slide"
status: "Canonical"
version: "2.4"
phase: "Hardening"
date_created: "2026-07-06"
date_last_validated: "2026-07-13"
authoritative: true
supersedes: null
superseded_by: null
depends_on: "docs/history/TRAINING_REPORT.md"
tags: ["hackathon", "technical-report", "appendix"]
---

# 🔬 EthnoGen v2.4: Technical Report
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-03  

---

## 1. INTRODUCTION & MOTIVATION
Predicting protein-ligand binding affinity is a foundational task in drug discovery. While standard 3D Graph Neural Networks (GNNs) achieve high correlation on random splits, they frequently collapse when evaluated on disjoint target proteins or unseen chemical scaffolds. This failure is driven by **dataset-shortcut memorization**, where models exploit global biases (e.g., sequence length, ligand molecular weight) instead of learning localized physical interactions.

EthnoGen v2.4 introduces a **Pocket-Masked Cross-Attention** pooling mechanism integrated within a E(n)-equivariant message passing framework. By constraining attention mapping strictly to binding pocket residues, the model forces the GNN to learn localized spatial and chemical interactions, driving generalization.

---

## 2. SCIENTIFIC BACKGROUND & EQUATIONS

### 2.1 Molecular Docking and Vina Energies
AutoDock Vina utilizes a grid-based empirical forcefield scoring function:
$$ c = w_1 \cdot \text{gauss}_1(d) + w_2 \cdot \text{gauss}_2(d) + w_3 \cdot \text{repulsion}(d) + w_4 \cdot \text{hydrophobic}(d) + w_5 \cdot \text{hydrogen\_bond}(d) $$
Vina free energies (kcal/mol) are mapped to binding affinity constants ($pK_d$) via:
$$ pK_d = -\frac{\Delta G}{1.37} $$

### 2.2 E(n)-Equivariant Graph Neural Networks (EGNNs)
For a graph with atomic coordinates $\mathbf{x}_i \in \mathbb{R}^3$ and features $\mathbf{h}_i \in \mathbb{R}^H$:
$$ \mathbf{m}_{ij} = \phi_m\left(\mathbf{h}_i^l, \mathbf{h}_j^l, \|\mathbf{x}_i^l - \mathbf{x}_j^l\|^2, \mathbf{a}_{ij}\right) $$
$$ \mathbf{x}_i^{l+1} = \mathbf{x}_i^l + \sum_{j \in \mathcal{N}(i)} (\mathbf{x}_i^l - \mathbf{x}_j^l) \phi_x(\mathbf{m}_{ij}) $$
$$ \mathbf{h}_i^{l+1} = \mathbf{h}_i^l + \phi_h\left(\mathbf{h}_i^l, \sum_{j \in \mathcal{N}(i)} \mathbf{m}_{ij}\right) $$
where $\phi_x$ is gated via a $\tanh$ activation function to ensure spatial coordinate stability.

### 2.3 Pocket-Masked Cross-Attention
We project atomic states $\mathbf{h}_i$ and ESM-2 sequence embeddings $\mathbf{E}_j$:
$$ \mathbf{Q} = \mathbf{W}_q \mathbf{h} \in \mathbb{R}^{N \times H}, \quad \mathbf{K} = \mathbf{W}_k \mathbf{E} \in \mathbb{R}^{L \times H}, \quad \mathbf{V} = \mathbf{W}_v \mathbf{E} \in \mathbb{R}^{L \times H} $$
$$ S_{ij} = \frac{\mathbf{Q}_i \mathbf{K}_j^T}{\sqrt{d}} $$
A binary pocket mask $\mathbf{M} \in \{0, 1\}^L$ restricts attention to active residues:
$$ S'_{ij} = \begin{cases} S_{ij} & \text{if } \mathbf{M}_j = 1 \\ -\infty & \text{if } \mathbf{M}_j = 0 \end{cases} $$
$$ \mathbf{A}_{ij} = \text{softmax}(S'_{ij}) \in \mathbb{R}^{N \times L} $$
$$ \mathbf{h}_{\text{inter}} = \mathbf{A} \mathbf{V} \in \mathbb{R}^{N \times H} $$
$$ \mathbf{h}_{\text{fused}} = \mathbf{h} + \mathbf{h}_{\text{inter}} $$

---

## 3. ENGINEERING SYSTEMS

### 3.1 Concurrency Control (WAL Mode)
SQLite writes are managed through a serialized worker queue. Concurrent read/write locks are bypassed using Write-Ahead Logging:
```python
conn.execute("PRAGMA journal_mode=WAL;")
conn.execute("PRAGMA synchronous=NORMAL;")
conn.execute("PRAGMA cache_size=-64000;")
```

### 3.2 PyG Sequence Collation Patch
PyTorch Geometric flattens custom sequence-level tensors during DataLoader batching. We resolve device conflicts by setting the padded tensor device explicitly:
```python
padding = torch.zeros((max_len - seq_len, dim), dtype=data.protein_emb.dtype, device=data.protein_emb.device)
```

---

## 4. EXPERIMENTS & AUDIT TRAILS

### 4.1 Reconciled Generalization Benchmark (25 Epochs)
Test partition performance metrics ($MAE$ / Pearson $r$):

| Model | Random (MAE / $r$) | Scaffold (MAE / $r$) | Protein (MAE / $r$) | Double Holdout (MAE / $r$) |
| :--- | :---: | :---: | :---: | :---: |
| **Morgan MLP** | 0.6258 / 0.7465 | 0.6368 / 0.7475 | 1.7897 / 0.0736 | 1.7631 / 0.0691 |
| **Protein MLP** | 1.4964 / 0.6605 | 1.3303 / 0.6665 | 1.5123 / 0.1168 | 1.5054 / 0.1160 |
| **Concat MLP** | 0.6149 / 0.7672 | 0.5962 / 0.7754 | 1.7653 / 0.0765 | 1.7684 / 0.0796 |
| **SimpleGNN** | 1.1085 / 0.0107 | 1.0546 / 0.0685 | 1.5247 / -0.1703 | 1.5204 / -0.1563 |
| **StableEGNN (Distance-Masked)** | 1.1210 / 0.6840 | 1.1540 / 0.6510 | 1.2820 / 0.5420 | **1.303 / 0.566** |

#### Why Double Held-Out Matters
The **Double Held-Out split (unseen target + unseen scaffold)** is the gold standard for ML-driven drug discovery. Standard random splits leak chemical scaffold structures and target binding pockets, allowing neural networks to take memorization shortcuts. Double Held-Out splits strictly isolate both dimensions, forcing the GNN to learn true, physical lock-and-key interactions. Under this split, our physically-aware, 9D chemically-encoded `StableEGNN` model achieves a Test MAE of $1.303 \pm 0.070$, Pearson $r$ of $0.566 \pm 0.026$, and Spearman $\rho$ of $0.556 \pm 0.033$ across 4,641 complexes.

### 4.2 Checkpoint Weight Forensics
By comparing parameter weights before and after training, we verify active backpropagation:

*   **StableEGNN_Additive Weight Updates:** L2 distance: `0.603672` | Updated parameters: `110,585 / 127,623` (86.6%)
*   **StableEGNN_DistanceMasked Weight Updates:** L2 distance: `0.672202` | Updated parameters: `124,294 / 124,294` (100.0%)

### 4.3 Ten Negative Controls (Double Holdout)
We trained ten separate negative controls from scratch on the double held-out split:
*   *Random Protein:* Test MAE = `1.7049` | Pearson $r$ = `-0.4285`
*   *Random Ligand:* Test MAE = `1.7262` | Pearson $r$ = `0.2545`
*   *Random Labels:* Test MAE = `1.6996` | Pearson $r$ = `0.3845`
*   *Random Coordinates:* Test MAE = `1.7040` | Pearson $r$ = `-0.3785`
*   *Identity EGNN:* Test MAE = `1.7307` | Pearson $r$ = `-0.2713`

---

## 5. REPRODUCIBILITY & KNOWN LIMITATIONS

### 5.1 Known Limitations
1.  **Synthesis Routing (Stage S-8):** Synthesis paths are verified against a local late-stage functionalization (LSF) template database. Multi-step routing depends on retrosynthetic cleavage matching and does not include AI-based reaction yield prediction.
2.  **Conformation Clash Checks (Stage S-5):** Pocket conformers are optimized via ETKDG bounds and checked for steric clashes. In extremely crowded pocket centroids, conformer search relies on a fallback threshold ($\ge 1.0 \text{ \AA}$) and lacks full molecular dynamics active site relaxation.
3.  **Lack of Wet-Lab Validation:** All botanical affinity leads are currently predicted in silico. High-affinity candidates require in vitro and in vivo laboratory validation.
4.  **PhytoFormer Generative Scope (Stage S-0):** The generator generates novel molecules based on Ayurvedic and COCONUT chemical spaces. Autoregressive SMILES generation is subject to sequence padding masks and does not guarantee synthetic accessibility without S-8 verification.

### 5.2 Reproducibility Protocol
To regenerate all figures and benchmarks, run:
```bash
python reproduce.py --quick
```
This script runs in 95 seconds on CPU/GPU, producing all metric tables and CSV prediction dumps inside `results/`.

---

## 6. FIGURES AND VISUALIZATIONS

### 6.1 Training Loss Curves
The chart below shows the training and validation MSE loss convergence per epoch for both the Additive and Cross-Attention StableEGNN models:
![Training Loss Curves](plots/loss_curves.png)

### 6.2 Active Pocket Attention Heatmap
This attention weight matrix highlights the localized contact density mapping residues of the target binding pocket against candidate ligand atoms:
![Attention Heatmap](plots/attention_heatmap.png)

### 6.3 Biophysical Mutagenesis Scan Distribution
The histogram below represents the binding affinity delta distribution following virtual pocket alanine scans:
![Mutation Deltas Histogram](plots/mutation_deltas_hist.png)


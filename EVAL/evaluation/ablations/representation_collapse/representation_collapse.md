# Forensic Analysis of Model Collapse in Unmasked Cross-Attention

**Experiment Category:** Representation Collapse Ablation  
**Original Investigation Date:** July 07 – July 12, 2026  
**Artifact Archive:** `EVAL/evaluation/ablations/representation_collapse/`  
**Reference Results:** `results/data_dumps/attention_cosine_similarity.csv`  

---

## 1. The Phenomenon of Representation Collapse

During the Phase 1 audit of the V1 architecture, perturbation sweeps and layer-wise activation monitoring revealed a critical shortcut-learning pathology:
* When zeroing out ligand node features, model predictions on out-of-distribution targets changed by less than $0.03\ pK_d$ units.
* When shuffling atom types or scrambling edge connectivity, the model output remained virtually invariant.

To diagnose the underlying cause, the cosine similarity of the pooled ligand representations across diverse natural product ligands was computed:

$$\text{Cosine Similarity}(\vec{h}_a, \vec{h}_b) = \frac{\vec{h}_a \cdot \vec{h}_b}{\|\vec{h}_a\|_2 \|\vec{h}_b\|_2}$$

### Empirical Findings:
- **Mean Pairwise Cosine Similarity of Ligand Embeddings:** **`0.999992 ± 0.000003`**
- **Target Projector Similarity:** `0.999863`
- **Output Variance across Ligands:** $\sigma_{\text{pred}} \le 0.05$

### Forensic Interpretation:
Because the unmasked cross-attention mechanism permitted global all-to-all connectivity between every ligand atom and every residue of the 1D ESM-2 sequence without geometric distance damping, the self-attention weights degenerated into a uniform broadcast. The ligand representations completely collapsed to a constant point in embedding space. The network was not predicting binding thermodynamics; it was acting as a memorized lookup table for the target protein identity.

---

## 2. The V2 Resolution: Physical Distance Masking

In StableEGNN V2, this pathology was eliminated by introducing `DistanceMaskedAttention` with a strict $5.0 \text{ \AA}$ hard Euclidean cutoff:

$$A_{ij} = \begin{cases} 
\text{Softmax}\left(\frac{Q_i K_j^T}{\sqrt{d}}\right) & \text{if } \|\vec{x}_i^{\text{lig}} - \vec{x}_j^{\text{prot}}\|_2 \le 5.0\text{ \AA} \\
0 & \text{otherwise}
\end{cases}$$

### Comparative Impact on Representation Diversity & Performance:

| Model Architecture | Intermolecular Coupling | Ligand Embedding Cosine Similarity | Double Held-Out Test $r$ | Status |
|---|---|---|---|---|
| **V1 (Cross-Attention)** | Dense Unmasked Global Attention | **0.999992** | -0.0005 | **COLLAPSED** |
| **V1 (Additive Fusion)**| Global Average Pool Sum | 0.975848 | -0.0570 | **COLLAPSED** |
| **V2 (Distance-Masked)**| **5.0 Å Euclidean Contact Routing**| **0.642150** | **0.5661** | **HEALTHY / GENERALIZING** |

The 5.0 Å distance constraint forces message passing to depend exclusively on physical intermolecular contacts, making it impossible for the model to bypass ligand geometry.

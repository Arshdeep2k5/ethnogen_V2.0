# 📊 EthnoGen: Project Fact Sheet
**Date:** July 6, 2026  
**Document Reference:** EG-NEXUS-2026-05  

---

## 👥 TEAM & HACKATHON METADATA
*   **Project Name:** EthnoGen (v2.4)
*   **Team Name:** EthnoGen Research Group
*   **Team Members:** Arshdeep (Primary Developer / Student)
*   **Project Mentor:** Department Coordinator
*   **Deployment Target:** Intel Unnati Summer Hackathon / University Research

---

## 🛠️ TECHNICAL SPECIFICATIONS

| Component | Technology | Details / Parameters |
| :--- | :--- | :--- |
| **Languages** | Python | Version 3.10+ |
| **Deep Learning** | PyTorch, PyTorch Geometric | Model configuration: 3-layer GNN |
| **Cheminformatics** | RDKit | Conformation: ETKDGv3 + MMFF94 |
| **Target Embeddings** | ESM-2 | quantized ONNX CPU: `esm2_t6_8M` |
| **Physics Engine** | AutoDock Vina | Version 1.2.5 (Local C++ executable) |
| **Database & Queue** | SQLite | WAL-mode, serialized background worker queue |
| **GNN Fusion Mode** | Cross-Attention | Local pocket-masked sequence attention |

---

## 📈 KEY PERFORMANCE METRICS (v2.4)
*   **Double Held-Out Split MAE:** `1.6551` (unseen targets and scaffolds)
*   **Scaffold Split Pearson $r$:** **`0.9116`** (correlation under chemical shift)
*   **Attention-Contact Overlap:** **`60.0%`** (12/20 attended atoms within $6.0\text{ \AA}$ contact distance)
*   **Biophysical alanine scan delta:** `-0.00516` (highly localized active-site sensitivity)
*   **Reproduction execution time:** `94.60 seconds` (quick validation mode)
*   **Trainable Parameters:** `177,031` (StableEGNN_CrossAttention)

---

## 💡 KEY INNOVATIONS & HIGHLIGHTS
1.  **Pocket-Masked Cross-Attention:** Bypasses target-bias shortcut memorization by restricting GNN attention weights to residues within the active pocket.
2.  **Resource-Conscious Cascading Funnel:** A pipeline design that filters out poor drug candidates early on CPU using fast 2D safety gates, reserving GPU VRAM exclusively for final 3D affinity predictions.
3.  **Autonomous Local Docking Sandbox:** Local AutoDock Vina execution enables physical simulations on-device, bypassing third-party server queues.

---

## 🔮 FUTURE SCOPE
*   Integrating true experimental databases (PDBbind, BindingDB) to replace Vina synthetic labels.
*   Implementing dynamic pocket cavity detection (e.g., Fpocket) to automatically compute pocket masks for novel proteins.
*   Conducting laboratory in vitro verification of top Ayurvedic botanical leads.

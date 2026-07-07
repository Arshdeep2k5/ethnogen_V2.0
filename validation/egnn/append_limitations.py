import os
import shutil

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
results_path = os.path.join(WORKSPACE_ROOT, "validation", "results.md")
artifact_path = r"C:\Users\arshd\.gemini\antigravity-cli\brain\aa776b2b-8d24-43dd-a11e-e1e394b26723\results.md"

def main():
    print("[*] Loading results.md to append Limitations & Causal Interpretability...")
    with open(results_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Check if section 9 already exists to avoid duplicate appends
    if "## 9. LIMITATIONS & CAUSAL INTERPRETABILITY" in content:
        print("[!] Limitations section already appended. Skipping.")
        return

    limitations_section = """

---

## 9. LIMITATIONS & CAUSAL INTERPRETABILITY

### ⚠️ Observational vs. Causal Inference
While the convergence of evidence across branch isolation, representational SVD spectra, non-linear probing, and training dynamics is highly consistent, we note that these findings remain **observational**. The audit identifies strong correlations between:

$$\\text{Dead ReLUs (Node MLP)} \\implies \\text{Gradient Imbalance} \\implies \\text{Protein Dominance} \\implies \\text{Subspace Collapse} \\implies \\text{Decodability Loss}$$

However, the current evidence does not isolate each individual causal link. These phenomena could be parallel symptoms of a common optimization failure rather than a directed causal chain.

### 🧪 Proposed Causal Intervention Experiments
To transition from observational correlation to definitive causal proof, we propose the following targeted intervention experiments for future cycles:

1. **Dead Neuron Activation Rescue:** Retrain the model replacing all `ReLU` activations in the node MLPs with `SiLU`, `GELU`, or `LeakyReLU`. If the intrinsic dimensionality of ligand embeddings increases and chemical descriptors become decodable, it establishes the dead activation path as causal.
2. **Protein Branch Modality Ablation:** Train a ligand-only model ($\\text{Ligand} \\to \\text{Affinity}$) under the same settings. If performance collapses to baseline mean prediction, it confirms that the ligand GNN architecture itself is incapable of mapping chemistry under the current featurization.
3. **Modality Optimization Isolation:** Freeze the protein branch projector and train only the GNN ligand encoder on target predictions. This isolates whether ligand gradients recover when competing target signals are removed.
4. **Representational Similarity Analysis (RSA):** Track the Centered Kernel Alignment (CKA) or SVCCA/PWCCA metrics of ligand embeddings layer-by-layer across training epochs to identify the exact layer and epoch where structural information is discarded.
"""

    updated_content = content + limitations_section
    with open(results_path, "w", encoding="utf-8") as f:
        f.write(updated_content)

    print("[*] Copying updated results.md to artifacts folder...")
    shutil.copy(results_path, artifact_path)
    print("[*] Limitations section appended and results.md synchronized successfully!")

if __name__ == "__main__":
    main()

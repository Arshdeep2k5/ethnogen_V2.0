# 📜 EthnoGen Nexus: Change Log & Release Ledger

All major scientific, engineering, and architectural modifications across the EthnoGen pipeline are documented chronologically in this release ledger.

---

## 🚀 [Version 2.4] - 2026-07-13
### Hardening Phase (Conformation and Retrosynthesis)

#### 🔬 Scientific Updates
*   **Steric Pocket Clash Filtering:** Stage S-5 conformer generator updated to calculate pairwise distances between ligand and pocket atom coordinate clouds. Implemented conformer rejection for poses with distances below a $1.8\text{ \AA}$ clash threshold.
*   **Dual-Strategy Conformer Search:** Added direct ETKDG embedding + centroid translation as a fallback strategy for ring systems (like Indole in `185l`) where RDKit's dummy-atom bounds modification fails due to aromatic/dative bond constraints.
*   **Conformer Clash Tolerance Fallback:** Implemented a best-conformer fallback that keeps the conformer with the maximum minimum-distance (tolerance $\ge 1.0\text{ \AA}$) if all 100 random seed trials fail to clear the $1.8\text{ \AA}$ threshold.
*   **Explicit Hydrogen Mapping in Synthesis:** Added explicit hydrogens (`Chem.AddHs`) before running SMARTS retrosynthesis templates, resolving failures in templates containing explicit hydrogens (e.g. `[c:1][H:2]`).

#### 🛠️ Engineering Updates
*   **Dual Reactant Deconvolution:** Replaced the faked `Chem.CombineMols` mockup in Stage S-8 retrosynthesis. Wrote a retrosynthetic cleavage engine that cuts bonds in targets to extract partner reactants and runs SMARTS templates in both reactant permutations `(r1, r2)` and `(r2, r1)`.
*   **Sanitization and Canonical SMILES Verification:** Added canonicalization step (`Chem.CanonSmiles`) to retrosynthesis product matching to avoid string discrepancies. Verified that all generated routes produce single connected and RDKit-sanitizable molecules.

#### 🐛 Bug Fixes
*   **Conformer Origin Leakage Fix:** Fixed a critical bug in Strategy 2 (direct embedding) where `EmbedMolecule` modified `mol` in-place by adding conformer ID `0` at `(0, 0, 0)`. The code now embeds on a temporary copy `temp_mol` and calls `mol.RemoveAllConformers()` before adding the final translated conformer, preventing coordinate leakage.

---

## 🚀 [Version 2.0] - 2026-07-12
### The V2 Master Rebuild

#### 🔬 Scientific Updates
*   **Experimental Label Grounding:** Replaced synthetic AutoDock Vina docking energy targets with real experimental binding affinities ($-logKd/Ki$) from the PDBbind database, resolving the V1 circular validation loop.
*   **Double Held-Out splits:** Transitioned the GNN evaluation protocol to strictly Double Held-Out target-diverse splits (unseen targets + unseen scaffolds) as the primary validation standard.
*   **Distance-Masked Message Passing:** Programmed `StableEGNN` to calculate physical pairwise distances between ligand and pocket atoms, routing information strictly through physical contact points within a $5.0\text{ \AA}$ cutoff.

#### 🛠️ Engineering Updates
*   **PDBbind Loader:** Programmed a custom PyTorch Geometric Dataset loader (`experiments/pdbbind_loader.py`) to parse 5,316 complexes of PDBbind, extracting 3D ligand coordinates and 3D pocket atom coordinate clouds.
*   **True Chemical Node Featurization:** Replaced ESM-2 sequence-faked target vectors (uniform 1.0 scalar) with actual 9D element symbols, formal charges, and hybridization encodings (`[C, N, O, S]` mapping).

#### 🐛 Bug Fixes
*   **GNN Representation Collapse Resolution:** Resolved the ESM-2 target seq bias shortcut where the GNN ignored 3D geometry and memorized the 3 target sequences.
*   **PyG sequence collation patch:** Wrote custom collators to resolve PyG device tensor allocation errors during batching.

---

## 🚀 [Version 1.0] - 2026-06-30
### The V1 Proof of Concept

#### 🔬 Scientific Updates
*   Conception of EthnoGen pipeline (stages S-1 through S-9).
*   GNN and ESM-2 sequence fusion model trained on AutoDock Vina synthetic scores.
*   Autoregressive SMILES generation (PhytoFormer) trained on Ayurvedic Inventories.

#### 🛠️ Engineering Updates
*   Created basic web interface and staging databases.
*   Basic AutoDock Vina local sandbox setup.

---
*For navigation, see [INDEX.md](file:///D:/Ethnogen_V2/INDEX.md).*

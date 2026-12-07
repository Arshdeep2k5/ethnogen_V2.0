# 📜 EthnoGen Nexus: Change Log & Release Ledger

All major scientific, engineering, and architectural modifications across the EthnoGen pipeline are documented chronologically in this release ledger.

---

## [2026-12-07] Research Freeze, Un-mocked Web Funnel & Audit Sync

### Added
- Added `research_runs` and `research_reviews` tables plus `run_id` tracking in `src/ethnogen_nexus/database/schema.sql` and `connection.py`.
- Added `ResearchRunRequest` and `ResearchReviewRequest` endpoints with run-progress tracking in `src/ethnogen_nexus/api/server.py`, paired with the updated Studio Web UI (`static/index.html`, `static/app.js`, `static/styles.css`).
- Added formal evaluation, provenance, and forensic audit suites (`EVAL/`, `EVAL2/`, `EVAL3/`, `EVAL4/`, `FINAL_VERIFY/`, `ETHNOGEN_V2_LOCAL_FORENSIC_AUDIT.md`, `CHATGPT_FINAL_V2.md`, `biothon2026_demo_audit.md`).
- Added explicit `torch-geometric>=2.3.0` and `biopython>=1.80` dependencies in `pyproject.toml`.

### Changed
- Removed the unused auxiliary head from `StableEGNN` (`src/ethnogen_nexus/models/stable_egnn.py`, 119,809 parameters) and documented the 9D ligand and 9D protein proxy atom feature schemas.
- Replaced mocked docking in `src/ethnogen_nexus/pipeline/funnel.py` with `TargetIngestor`, `generate_pocket_conformation`, and physical `run_vina_docking(..., mock_mode=False)`.
- Replaced pseudo-random ESM-2 fallback in `Esm2CpuEmbedder` (`src/ethnogen_nexus/models/classifiers.py`) with quantized ONNX runtime inference (`esm2_t6_8M_UR50D_quantized.onnx`), failing closed if weights are missing.
- Updated `run_overnight_production.py` (`main()` entrypoint, pKd >= 7.0, Vina <= -8.0 kcal/mol), `run_production_screen.py`, `scripts/v2/fine_tune_active.py`, and `src/ethnogen_nexus/run_discovery.py`.

### Fixed
- Updated `tests/test_metalloprotein_vina.py`, `tests/test_stage_6_affinity.py`, and `tests/test_v2_batching.py` for 9D pocket features, metalloprotein routing, and V2 batching.

### Performance / Metrics
- Audited PDBbind v2020 refined set (4,641 usable complexes): 3-seed double-disjoint `StableEGNN` evaluation achieved MAE `1.0608 +/- 0.0676` (`EVAL4`) and MAE `1.3067 +/- 0.0225` / Pearson `r = 0.3488 +/- 0.0399` under strict 90% k-mer-overlap homology + Murcko scaffold splits (`final_research` seed 99).
- Controlled 2,000-candidate `5I6X` cascade benchmark (`CHATGPT_FINAL_V2.md`): 98.4% Vina calls avoided (31 vs. 1,926), 14.4x wall-clock speedup (295 s vs. 4,248 s), and 10.36x hit enrichment (67.74% vs. 6.54% precision).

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

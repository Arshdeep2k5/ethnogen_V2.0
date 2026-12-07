# PDBbind v2020 Dataset Provenance and Characterization

**Dataset Target:** PDBbind v2020 Refined Set  
**Primary Archive Location on Disk:** `D:\Ethnogen_V2\data\data_backup\pdbbind_v2020\refined-set`  
**Metadata Archive:** `D:\Ethnogen_V2\EVAL\dataset\pdbbind_metadata.csv`  
**Statistics File:** `D:\Ethnogen_V2\EVAL\dataset\statistics\dataset_statistics.json`  

---

## 1. Provenance and Acquisition Context
In the V1 prototyping phase, the system suffered from severe target identity bias and representation collapse due to training on a tiny subset of 3 targets (`1HSG`, `4EY7`, `6LU7`) using AutoDock Vina-predicted binding affinities as surrogate labels.

On July 12, 2026, the complete **PDBbind v2020 database** was acquired and extracted into the workspace:
* Refined Set: `data/data_backup/pdbbind_v2020/refined-set`
* General Set (PL): `data/data_backup/pdbbind_v2020/v2020-other-PL`
* Official thermodynamic index: `data/data_backup/pdbbind_v2020/index/INDEX_refined_data.2020`

---

## 2. Parsing and Usability Statistics

| Attribute | Quantitative Count / Value | Forensic Notes |
|---|---|---|
| **Total Directories in Refined Set** | 5,318 | Co-crystallized protein-ligand complexes |
| **Valid Index Rows** | 5,316 | In `INDEX_refined_data.2020` with valid column entries |
| **Successfully Parsed by RDKit/PyG** | 4,641 | 100% paired with 3D ligand SDF and 3D pocket PDB |
| **Excluded / Unparseable Complexes** | 675 | Failures due to non-standard valences or unresolvable dative bonds in older SDF files |
| **Final Complexes Used for V2 Training** | 4,641 | Complete population in `pdbbind_metadata.csv` |
| **Unique Biological Protein Targets** | 4,641 | Indexed by individual PDB entry IDs |
| **Unique Bemis-Murcko Scaffolds** | 2,018 | Calculated via RDKit `MurckoScaffold.GetScaffoldForMol` |

---

## 3. Label Definition and Thermodynamic Scale
* **Label Source:** Column 4 of `INDEX_refined_data.2020`
* **Physical Quantity:** True experimental thermodynamic dissociation constant:
  $$\text{pKd} = -\log_{10}(K_d \text{ or } K_i) \quad [M]$$
* **No Surrogate / Vina Proxies:** No docking scores or synthetic surrogates are mixed into these labels.
* **Label Distribution:**
  - Minimum: `2.000` (e.g. millimolar weak binders)
  - Maximum: `11.920` (picomolar sub-nanomolar tight binders)
  - Mean: `6.391 ± 1.939`
  - Median: `6.370`

---

## 4. Representation Specifications

### 4.1 Ligand Point Cloud & Topology
* **Source:** `{pdb_id}_ligand.sdf` (co-crystallized crystal coordinates)
* **Atom Representation:** 9-dimensional atomic features (`AtomicNum`, `Degree`, `FormalCharge`, `TotalHs`, `NumRadical`, `IsAromatic`, `IsInRing`, `Hybridization_SP`, `Hybridization_SP2`).
* **Topology:** Undirected molecular graph built from covalent bonds parsed from SDF.

### 4.2 Protein Binding Pocket
* **Source:** `{pdb_id}_pocket.pdb` (all protein residues within 10.0 Å of the crystallographic ligand)
* **Atom Representation:** 9-dimensional atomic feature vector matching the ligand feature space.
* **Coordinate Usage:** Real 3D Cartesian coordinates (`[x, y, z]`).
* **Distance Masking:** Intermolecular cross-modal attention is strictly filtered by physical Euclidean distance:
  $$d_{ij} = \| \vec{x}_i^{\text{lig}} - \vec{x}_j^{\text{prot}} \|_2 \le 5.0\text{ \AA}$$

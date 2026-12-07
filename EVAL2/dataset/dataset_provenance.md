# PDBbind v2020 Refined Set: Dataset Provenance (EVAL2)

## 1. Overview
- **Source:** PDBbind-CN v2020 Refined Set
- **Local Path:** `D:\Ethnogen_V2\data\data_backup\pdbbind_v2020\refined-set`
- **Metadata File:** `D:\Ethnogen_V2\data\data_backup\pdbbind_v2020\pdbbind_metadata.csv`
- **Total Encountered Complexes:** 4641
- **Parsed & Usable Complexes:** 4641
- **Excluded Complexes:** 0

## 2. Protein Sequence Grouping Protocol
- For each complex, the primary protein chain sequence is extracted from `{pdb_id}_protein.pdb` (falling back to `{pdb_id}_pocket.pdb` if needed).
- Residues are converted using standard 3-to-1 letter amino acid IUPAC codes (non-standard MSE/SEC/PYL mapped appropriately).
- Complexes sharing identical normalized primary protein sequences are assigned to the exact same `protein_group_id`.
- **Result:** 4641 PDB entries map to **2788 unique protein groups**.

## 3. Murcko Scaffold Grouping Protocol
- Ligand SMILES are parsed into RDKit `Mol` objects.
- Murcko scaffolds are extracted and canonicalized via `Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol), canonical=True)`.
- Acyclic molecules lacking ring scaffolds are assigned group `NO_SCAFFOLD`.
- **Result:** 2060 unique canonical Murcko scaffolds identified.

## 4. Summary Statistics
- **Unique PDB IDs:** 4641
- **Unique Protein Groups:** 2788
- **Unique Canonical Scaffolds:** 2060
- **Acyclic / No-Scaffold Molecules:** 473
- **pKd Range:** [2.00, 11.92]
- **pKd Mean ± Std:** 6.3912 ± 1.9390

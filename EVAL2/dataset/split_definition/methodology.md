# EVAL2 Double-Disjoint Split Methodology

**Generated:** 2026-09-23T16:04:11Z

## Objective

Create train/validation/test splits with **zero data leakage** across both:
1. Protein sequence identity (normalized sequence grouping)
2. Murcko scaffold identity (canonical SMILES grouping)

## Grouping Strategy

### Protein Grouping
- Extract longest chain sequence from `{pdb_id}_protein.pdb` (fallback: `_pocket.pdb`)
- Normalize: 3-letter to 1-letter AA codes, MSE→M, SEC→U, PYL→O
- Complexes with identical normalized sequences → same protein_group_id
- Result: 2788 unique protein groups from 4641 complexes

### Scaffold Grouping
- Compute Murcko scaffold: `MurckoScaffold.GetScaffoldForMol(mol)`
- Canonicalize: `Chem.MolToSmiles(scaffold, canonical=True)`
- Complexes with identical canonical scaffold SMILES → same scaffold_group_id
- Molecules without a valid scaffold → assigned `NO_SCAFFOLD` group
- Result: 2060 unique scaffold groups

## Split Algorithm

1. **Partition protein groups** into train/val/test by 80/10/10 ratio (shuffled by seed)
2. **Assign scaffolds strictly**: A scaffold is assigned to a split *only if ALL* of its associated protein groups belong to that same split partition
3. **Assign complexes**: A complex is included *only if BOTH* its protein group and scaffold group are assigned to the same split
4. **Boundary exclusion**: Complexes at protein-scaffold boundary intersections are excluded to guarantee mathematical disjointness

## Verification

After assignment, the algorithm asserts:
- `len(train_proteins ∩ val_proteins) == 0`
- `len(train_proteins ∩ test_proteins) == 0`
- `len(val_proteins ∩ test_proteins) == 0`
- `len(train_scaffolds ∩ val_scaffolds) == 0`
- `len(train_scaffolds ∩ test_scaffolds) == 0`
- `len(val_scaffolds ∩ test_scaffolds) == 0`

## Per-Seed Results

| Seed | Train | Val | Test | Excluded | Train% | Val% | Test% |
|------|-------|-----|------|----------|--------|------|-------|
| 42 | 1960 | 251 | 189 | 2241 | 81.7% | 10.5% | 7.9% |
| 43 | 1920 | 161 | 273 | 2287 | 81.6% | 6.8% | 11.6% |
| 44 | 2094 | 174 | 195 | 2178 | 85.0% | 7.1% | 7.9% |

## Leakage Verification (All Seeds)

| Seed | Prot TV | Prot TT | Prot VT | Scaf TV | Scaf TT | Scaf VT | Pass |
|------|---------|---------|---------|---------|---------|---------|------|
| 42 | 0 | 0 | 0 | 0 | 0 | 0 | ✅ |
| 43 | 0 | 0 | 0 | 0 | 0 | 0 | ✅ |
| 44 | 0 | 0 | 0 | 0 | 0 | 0 | ✅ |

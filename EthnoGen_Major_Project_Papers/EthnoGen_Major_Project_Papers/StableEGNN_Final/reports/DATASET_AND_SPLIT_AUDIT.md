# StableEGNN Dataset and Split Audit

This report consolidates the dataset/split values used in the final StableEGNN manuscript. It is a documentation artifact generated from the recovered final LaTeX and paper evidence note; it is not a replacement for the raw PDBbind audit files.

## Recovered values
- Indexed refined-set complexes: **5,316**
- Excluded after ligand parsing/sanitization: **675**
- Usable complexes: **4,641**
- Extracted polypeptide chains: **7,881**
- Protein homology groups: **1,510**
- Unique Bemis-Murcko scaffolds: **2,016**
- Protein/scaffold bipartite connected components: **388**
- Frozen split: **3,712 / 464 / 465** (train/validation/test)

## Split construction
Protein groups and canonical ligand scaffolds form a bipartite graph. Connected components are allocated as indivisible units to preserve the intended disjointness constraints. The final paper describes the protein grouping method as deterministic k-mer-overlap clustering and explicitly notes that it is not a substitute for full pairwise sequence alignment.

## Reproducibility note
The final paper reports zero overlap in complexes, protein groups, and scaffold hashes under its nominal split construction. The earlier evidence note in `history/StableEGNN_earlier_evidence_note.txt` contains additional historical audit language and should not override the final manuscript's reconciled wording.

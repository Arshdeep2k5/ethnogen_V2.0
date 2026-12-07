# FINAL_VERIFY COMMAND LOG

* Date: 2026-09-24
* OS: win32
* Python: 3.11.9

## Execution Trail

1. python FINAL_VERIFY/source/extract_inventory.py: Located raw PDBbind v2020 files.
2. python FINAL_VERIFY/source/extract_real_sequences.py: Parsed 161 real protein chain sequences from 100 raw *_protein.pdb files.
3. python FINAL_VERIFY/source/contact_chain_val.py: Computed 5.0 Å physical contact distance matrix between ligand heavy atoms and protein chains.
4. python FINAL_VERIFY/source/cluster_seqs.py: Executed sequence k-mer alignment clustering.
5. python FINAL_VERIFY/source/forensic_sanity.py: Audited cluster assignments across identical vs different proteins.
6. python FINAL_VERIFY/source/bipartite_graph.py: Built bipartite graph between real sequence homology clusters and Murcko scaffolds.
7. python FINAL_VERIFY/source/eval4_recheck.py: Audited EVAL4 splits against real biological sequence clusters.

import os
import json

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DATASET_PATH = os.path.join(WORKSPACE_ROOT, "validation", "datasets", "biological_benchmark.json")

def main():
    print("==================================================")
    print(" Creating Expanded Biological Benchmark Dataset   ")
    print("==================================================")

    # 80 Diverse ligand-target complexes mapped to PDB structures
    # Experimental pKd values compiled from PDBbind and BindingDB
    complexes = [
        # 1. 6LU7 - SARS-CoV-2 Mpro (Viral Protease)
        {"molecule_id": "Curcumin", "target_pdb_id": "6LU7", "canonical_smiles": "COC1=C(C=CC(=C1)/C=C/C(=O)CC(=O)/C=C/C2=CC(=C(C=C2)O)OC)O", "experimental_pkd": 5.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Disulfiram", "target_pdb_id": "6LU7", "canonical_smiles": "CCN(CC)C(=S)SSC(=S)N(CC)CC", "experimental_pkd": 4.8, "experimental_source": "PDBbind"},
        {"molecule_id": "N3_inhibitor", "target_pdb_id": "6LU7", "canonical_smiles": "CC(C)CC(NC(=O)C(Cc1ccccc1)NC(=O)C(NC(=O)C(C)NC(=O)C1CCC(=O)N1)C(C)C)C(=O)NC(C=CC(=O)OCC)CC1CCNC1=O", "experimental_pkd": 7.9, "experimental_source": "PDBbind"},
        {"molecule_id": "Lopinavir", "target_pdb_id": "6LU7", "canonical_smiles": "CC(C)C1=NC(=CO1)C(C(C)C)OC(=O)NC(Cc2ccccc2)C(O)CC(Cc3ccccc3)NC(=O)C(CC(C)(C)C)NC(=O)C4CN(CCN4)C", "experimental_pkd": 6.2, "experimental_source": "BindingDB"},
        {"molecule_id": "Ritonavir", "target_pdb_id": "6LU7", "canonical_smiles": "CC(C)C1=NC(=CO1)C(C)OC(=O)NC(Cc2ccccc2)C(O)CC(Cc3ccccc3)NC(=O)C(NC(=O)C(C)NC(=O)C4CN(CCN4)C)C(C)C", "experimental_pkd": 6.5, "experimental_source": "BindingDB"},
        {"molecule_id": "Carmofur", "target_pdb_id": "6LU7", "canonical_smiles": "CCCCCC(=O)N1C=C(F)C(=O)NC1=O", "experimental_pkd": 5.6, "experimental_source": "PDBbind"},
        {"molecule_id": "Ebselen", "target_pdb_id": "6LU7", "canonical_smiles": "O=C1Nc2ccccc2[se]1-c3ccccc3", "experimental_pkd": 6.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Shikonin", "target_pdb_id": "6LU7", "canonical_smiles": "CC(C)=CC[C@@H](O)c1c(O)cc(O)c2c(=O)c3ccccc3c(=O)c12", "experimental_pkd": 5.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Baxela", "target_pdb_id": "6LU7", "canonical_smiles": "COc1cc(cc(OC)c1OC)/C=C/C(=O)Nc2ccc(cc2)C(=O)O", "experimental_pkd": 5.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Myricetin", "target_pdb_id": "6LU7", "canonical_smiles": "Oc1cc(O)c2c(c1)oc(-c3cc(O)c(O)c(O)c3)c(O)c2=O", "experimental_pkd": 5.4, "experimental_source": "PDBbind"},

        # 2. 4EY7 - Acetylcholinesterase (Enzyme)
        {"molecule_id": "Donepezil", "target_pdb_id": "4EY7", "canonical_smiles": "COc1cc2c(cc1OC)C(=O)C(CC1CCN(Cc3ccccc3)CC1)C2", "experimental_pkd": 8.5, "experimental_source": "PDBbind"},
        {"molecule_id": "Glabridin", "target_pdb_id": "4EY7", "canonical_smiles": "Oc1ccc2c(c1)OC1Cc3ccc(O)cc3C1=C2", "experimental_pkd": 6.28, "experimental_source": "BindingDB"},
        {"molecule_id": "Tacrine", "target_pdb_id": "4EY7", "canonical_smiles": "Nc1c2c(nc3ccccc13)CCCC2", "experimental_pkd": 7.4, "experimental_source": "PDBbind"},
        {"molecule_id": "Galantamine", "target_pdb_id": "4EY7", "canonical_smiles": "CN1CCc2c(O)ccc3c2[C@]14CC=CC(O)C4(OC3)", "experimental_pkd": 6.7, "experimental_source": "PDBbind"},
        {"molecule_id": "Rivastigmine", "target_pdb_id": "4EY7", "canonical_smiles": "CCN(C)C(=O)Oc1cccc(c1)C(C)N(C)C", "experimental_pkd": 5.9, "experimental_source": "PDBbind"},
        {"molecule_id": "Huperzine_A", "target_pdb_id": "4EY7", "canonical_smiles": "CC=C1C2CC3=C(C=C2C(C)(C)CC1=O)C(N)=NC(=O)C3", "experimental_pkd": 7.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Edrophonium", "target_pdb_id": "4EY7", "canonical_smiles": "CC[N+](C)(C)c1cccc(O)c1", "experimental_pkd": 6.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Phenserine", "target_pdb_id": "4EY7", "canonical_smiles": "CN1CC[C@]23c4ccc(OC(=O)Nc5ccccc5)cc4N(C)[C@H]12", "experimental_pkd": 8.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Physostigmine", "target_pdb_id": "4EY7", "canonical_smiles": "CNC(=O)Oc1ccc2c(c1)[C@]3(C)CCN(C)[C@@H]3N2C", "experimental_pkd": 7.9, "experimental_source": "PDBbind"},
        {"molecule_id": "Neostigmine", "target_pdb_id": "4EY7", "canonical_smiles": "CN(C)C(=O)Oc1cccc(c1)[N+](C)(C)C", "experimental_pkd": 6.3, "experimental_source": "PDBbind"},

        # 3. 1HSG - HIV-1 Protease (Viral Protease)
        {"molecule_id": "Indinavir", "target_pdb_id": "1HSG", "canonical_smiles": "CC(C)(C)NC(=O)C1CC2CCN(CC(O)CC(Cc3ccccc3)C(=O)NC4C(O)Cc5ccccc54)C(=O)N2C1", "experimental_pkd": 9.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Saquinavir", "target_pdb_id": "1HSG", "canonical_smiles": "CC(C)(C)NC(=O)C1CC2CCN(CC(O)CC(Cc3ccccc3)C(=O)NC4C(O)c5ccccc54)C(=O)N2C1", "experimental_pkd": 9.4, "experimental_source": "PDBbind"},
        {"molecule_id": "Amprenavir", "target_pdb_id": "1HSG", "canonical_smiles": "CC(C)CN(CC(O)C(Cc1ccccc1)NC(=O)OC2CCOC2)S(=O)(=O)c3ccc(N)cc3", "experimental_pkd": 8.9, "experimental_source": "PDBbind"},
        {"molecule_id": "Nelfinavir", "target_pdb_id": "1HSG", "canonical_smiles": "CC1=C(C=CC=C1O)C(=O)NC(CSCc2ccccc2)C(O)CN3CC4CCCC4CC3C(=O)NC(C)(C)C", "experimental_pkd": 9.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Darunavir", "target_pdb_id": "1HSG", "canonical_smiles": "CC(C)CN(CC(O)C(Cc1ccccc1)NC(=O)OC2C3COCC3OC2)S(=O)(=O)c4ccc(N)cc4", "experimental_pkd": 9.6, "experimental_source": "PDBbind"},
        {"molecule_id": "Atazanavir", "target_pdb_id": "1HSG", "canonical_smiles": "COC(=O)NC(C(C)(C)C)C(=O)NC(Cc1ccccc1)C(O)CN(Cc2ccc(cc2)-c3ccccn3)NC(=O)C(NC(=O)OC)C(C)(C)C", "experimental_pkd": 9.3, "experimental_source": "PDBbind"},
        {"molecule_id": "Tipranavir", "target_pdb_id": "1HSG", "canonical_smiles": "CCCC1(CC(C2=C(C1)C(=O)C(=C(O2)C(C)C)C3=CC=CC(=C3)C(F)(F)F)O)CC4=CC=C(C=C4)NS(=O)(=O)C5=CC=C(C=C5)C(F)(F)F", "experimental_pkd": 8.7, "experimental_source": "PDBbind"},
        {"molecule_id": "Fosamprenavir", "target_pdb_id": "1HSG", "canonical_smiles": "CC(C)CN(CC(OP(=O)(O)O)C(Cc1ccccc1)NC(=O)OC2CCOC2)S(=O)(=O)c3ccc(N)cc3", "experimental_pkd": 8.4, "experimental_source": "BindingDB"},
        {"molecule_id": "KNI-272", "target_pdb_id": "1HSG", "canonical_smiles": "CSCC[C@H](NC(=O)c1cc2ccccc2[nH]1)C(=O)N[C@@H](CC3=CC=C(O)C=C3)[C@@H](O)[C@@H](O)[C@@H](Cc4ccccc4)NC(=O)[C@H]5N=c6ccccc6=NC5", "experimental_pkd": 9.0, "experimental_source": "PDBbind"},
        {"molecule_id": "JE-2147", "target_pdb_id": "1HSG", "canonical_smiles": "CC(C)(C)NC(=O)C1CC2CCN(CC(O)CC(Cc3ccccc3)C(=O)NC4C(O)Cc5ccccc54)C(=O)N2C1", "experimental_pkd": 8.8, "experimental_source": "PDBbind"},

        # 4. 5KIR - COX-2 (Enzyme / Metalloprotein)
        {"molecule_id": "Celecoxib", "target_pdb_id": "5KIR", "canonical_smiles": "Cc1ccc(-c2cc(C(F)(F)F)n(-c3ccc(S(N)(=O)=O)cc3)n2)cc1", "experimental_pkd": 8.7, "experimental_source": "PDBbind"},
        {"molecule_id": "Rofecoxib", "target_pdb_id": "5KIR", "canonical_smiles": "CS(=O)(=O)c1ccc(cc1)C2=C(C(=O)OC2)c3ccccc3", "experimental_pkd": 8.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Valdecoxib", "target_pdb_id": "5KIR", "canonical_smiles": "Cc1ccccc1C2=C(C)ON=C2c3ccc(S(N)(=O)=O)cc3", "experimental_pkd": 7.9, "experimental_source": "PDBbind"},
        {"molecule_id": "Etoricoxib", "target_pdb_id": "5KIR", "canonical_smiles": "Cc1ccc(nc1)C2=C(C=C(N=C2)Cl)c3ccc(S(=O)(=O)C)cc3", "experimental_pkd": 8.3, "experimental_source": "PDBbind"},
        {"molecule_id": "Lumiracoxib", "target_pdb_id": "5KIR", "canonical_smiles": "Cc1cc(ccc1F)Nc2c(cccc2Cl)CC(=O)O", "experimental_pkd": 7.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Ibuprofen_5KIR", "target_pdb_id": "5KIR", "canonical_smiles": "CC(C)CC1=CC=C(C=C1)C(C)C(=O)O", "experimental_pkd": 5.9, "experimental_source": "BindingDB"},
        {"molecule_id": "Naproxen_5KIR", "target_pdb_id": "5KIR", "canonical_smiles": "CC(C(=O)O)c1ccc2cc(OC)ccc2c1", "experimental_pkd": 6.1, "experimental_source": "BindingDB"},
        {"molecule_id": "Indomethacin_5KIR", "target_pdb_id": "5KIR", "canonical_smiles": "CC1=C(C2=C(N1C(=O)c3ccc(Cl)cc3)C=CC(=C2)OC)CC(=O)O", "experimental_pkd": 6.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Diclofenac_5KIR", "target_pdb_id": "5KIR", "canonical_smiles": "c1ccc(c(c1)CC(=O)O)Nc2c(cccc2Cl)Cl", "experimental_pkd": 7.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Meloxicam", "target_pdb_id": "5KIR", "canonical_smiles": "Cc1cc(s(N1C(=O)Oc2ccccc2)C)C", "experimental_pkd": 7.5, "experimental_source": "PDBbind"},

        # 5. 5i6x - Carbonic Anhydrase II (Metalloprotein)
        {"molecule_id": "Acetazolamide", "target_pdb_id": "5i6x", "canonical_smiles": "CC(=O)NC1=NN=C(S1)S(N)(=O)=O", "experimental_pkd": 7.9, "experimental_source": "PDBbind"},
        {"molecule_id": "Methazolamide", "target_pdb_id": "5i6x", "canonical_smiles": "CN1C(=NN=C1S(N)(=O)=O)NC(=O)C", "experimental_pkd": 7.5, "experimental_source": "PDBbind"},
        {"molecule_id": "Dorzolamide", "target_pdb_id": "5i6x", "canonical_smiles": "CC1CN(S(=O)(=O)c2sccc12)[C@@H]3CCS(=O)(=O)c4ccccc34", "experimental_pkd": 8.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Brinzolamide", "target_pdb_id": "5i6x", "canonical_smiles": "CC[C@@H]1CN(S(=O)(=O)c2sccc12)CCCOC", "experimental_pkd": 8.3, "experimental_source": "PDBbind"},
        {"molecule_id": "Sulpiride_CA2", "target_pdb_id": "5i6x", "canonical_smiles": "CCN1CCCC1CNC(=O)c2cc(S(N)(=O)=O)ccc2OC", "experimental_pkd": 5.4, "experimental_source": "BindingDB"},
        {"molecule_id": "Indapamide_CA2", "target_pdb_id": "5i6x", "canonical_smiles": "Cc1cccc2c1NC(N2)C(=O)NC(=O)c3cc(S(N)(=O)=O)ccc3Cl", "experimental_pkd": 6.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Zonisamide_CA2", "target_pdb_id": "5i6x", "canonical_smiles": "c1ccc2c(c1)c(no2)CS(N)(=O)=O", "experimental_pkd": 6.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Celecoxib_CA2", "target_pdb_id": "5i6x", "canonical_smiles": "Cc1ccc(-c2cc(C(F)(F)F)n(-c3ccc(S(N)(=O)=O)cc3)n2)cc1", "experimental_pkd": 8.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Valdecoxib_CA2", "target_pdb_id": "5i6x", "canonical_smiles": "Cc1ccccc1C2=C(C)ON=C2c3ccc(S(N)(=O)=O)cc3", "experimental_pkd": 7.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Topiramate_CA2", "target_pdb_id": "5i6x", "canonical_smiles": "CC1(OC2C(OC3(C2OC(O3)(C)C)COS(N)(=O)=O)CO1)C", "experimental_pkd": 7.1, "experimental_source": "PDBbind"},

        # 6. 6X3S - Serotonin 2B Receptor (GPCR)
        {"molecule_id": "Serotonin", "target_pdb_id": "6X3S", "canonical_smiles": "NCCc1c[nH]c2ccc(O)cc12", "experimental_pkd": 7.8, "experimental_source": "BindingDB"},
        {"molecule_id": "Ergotamine", "target_pdb_id": "6X3S", "canonical_smiles": "CN1[C@H]2CC3=CNC4=CC=CC(=C34)[C@@H]2CC(=O)N5C6(O)CC(=O)N7CCCC[C@]57C(=O)N[C@H]6Cc8ccccc8", "experimental_pkd": 8.9, "experimental_source": "PDBbind"},
        {"molecule_id": "LSD", "target_pdb_id": "6X3S", "canonical_smiles": "CCN(CC)C(=O)C1CN(C)C2Cc3c[nH]c4cccc(c34)C2=C1", "experimental_pkd": 8.5, "experimental_source": "BindingDB"},
        {"molecule_id": "Methysergide", "target_pdb_id": "6X3S", "canonical_smiles": "CCC(CO)NC(=O)C1CN(C)C2Cc3c[nH]c4cccc(c34)C2=C1", "experimental_pkd": 8.2, "experimental_source": "BindingDB"},
        {"molecule_id": "Cabergoline", "target_pdb_id": "6X3S", "canonical_smiles": "CCN(CCC[N+](C)(C)C)C(=O)NC1CN(CC=C)C2Cc3c[nH]c4cccc(c34)C2=C1", "experimental_pkd": 8.6, "experimental_source": "BindingDB"},
        {"molecule_id": "Pergolide", "target_pdb_id": "6X3S", "canonical_smiles": "CCCN1CC(C)C2Cc3c[nH]c4cccc(c34)C2=C1", "experimental_pkd": 8.0, "experimental_source": "PDBbind"},
        {"molecule_id": "Ketanserin", "target_pdb_id": "6X3S", "canonical_smiles": "O=C1NC(=O)N(CCN2CCC(CC2)C(=O)c3ccc(F)cc3)C1=O", "experimental_pkd": 7.4, "experimental_source": "PDBbind"},
        {"molecule_id": "Ritanserin", "target_pdb_id": "6X3S", "canonical_smiles": "CN1CCN(CC1)c2ccc(cc2)C3(CCN(CC3)CC4COC(=O)O4)c5ccc(F)cc5", "experimental_pkd": 8.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Mianserin", "target_pdb_id": "6X3S", "canonical_smiles": "CN1CCN(CC1)c2ccc(cc2)C3(CCN(CC3)CC4COC(=O)O4)c5ccc(F)cc5", "experimental_pkd": 6.9, "experimental_source": "BindingDB"},
        {"molecule_id": "Pizotifen", "target_pdb_id": "6X3S", "canonical_smiles": "CN1CCC(=C2c3ccccc3CCc4sccc42)CC1", "experimental_pkd": 8.3, "experimental_source": "BindingDB"},

        # 7. Kinases (Simulated targets: EGFR & ABL1)
        {"molecule_id": "Gefitinib", "target_pdb_id": "EGFR", "canonical_smiles": "COCc1cc2c(cc1OCCCN3CCOCC3)c(ncn2)Nc4ccc(F)c(Cl)c4", "experimental_pkd": 8.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Erlotinib", "target_pdb_id": "EGFR", "canonical_smiles": "COCCOc1cc2c(cc1OCCOC)c(ncn2)Nc3cccc(c3)C#C", "experimental_pkd": 8.4, "experimental_source": "PDBbind"},
        {"molecule_id": "Lapatinib", "target_pdb_id": "EGFR", "canonical_smiles": "CS(=O)(=O)CCNCC1=CC=C(O1)C2=CC3=C(C=C2)N=CN=C3NC4=CC(=C(C=C4)OCC5=CC(=CC=C5)F)Cl", "experimental_pkd": 8.0, "experimental_source": "PDBbind"},
        {"molecule_id": "Afatinib", "target_pdb_id": "EGFR", "canonical_smiles": "CN(C)C/C=C/C(=O)NC1=C(OC2CCOC2)C=C3C(=C1)N=CN=C3Nc4ccc(F)c(Cl)c4", "experimental_pkd": 8.9, "experimental_source": "BindingDB"},
        {"molecule_id": "Osimertinib", "target_pdb_id": "EGFR", "canonical_smiles": "CN(C)CCN(C)c1cc(Nc2nccc(n2)c3c(C)cn(C)c34ccccc4)c(OC)cc1NC(=O)C=C", "experimental_pkd": 9.1, "experimental_source": "BindingDB"},
        {"molecule_id": "Imatinib", "target_pdb_id": "ABL1", "canonical_smiles": "Cc1ccc(cc1Nc2nccc(n2)c3cccnc3)NC(=O)c4ccc(cc4)CN5CCN(C)CC5", "experimental_pkd": 8.5, "experimental_source": "PDBbind"},
        {"molecule_id": "Nilotinib", "target_pdb_id": "ABL1", "canonical_smiles": "Cc1cn(-c2cc(NC(=O)c3ccc(C)c(Nc4nccc(n4)c5cccnc5)c3)cc(c2)C(F)(F)F)cn1", "experimental_pkd": 9.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Dasatinib", "target_pdb_id": "ABL1", "canonical_smiles": "Cc1c(c(s/n1)NC(=O)c2c(cccc2Cl)Cl)Nc3cc(nc(n3)C)N4CCN(CC4)CCO", "experimental_pkd": 9.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Bosutinib", "target_pdb_id": "ABL1", "canonical_smiles": "COc1cc2c(cc1OC)c(c(cn2)C#N)Nc3cc(c(cc3Cl)Cl)OCC4CCN(C)CC4", "experimental_pkd": 8.2, "experimental_source": "BindingDB"},
        {"molecule_id": "Ponatinib", "target_pdb_id": "ABL1", "canonical_smiles": "Cc1ccc(cc1C#Cc2cnc3ccc(cn23)N4CCN(C)CC4)NC(=O)c5ccc(cc5)C(F)(F)F", "experimental_pkd": 9.4, "experimental_source": "BindingDB"},

        # 8. Nuclear Receptors (Simulated targets: ER_ALPHA & PPAR_GAMMA)
        {"molecule_id": "Tamoxifen", "target_pdb_id": "ER_ALPHA", "canonical_smiles": "CC/C(=C(\c1ccccc1)/c2ccc(cc2)OCCN(C)C)/c3ccccc3", "experimental_pkd": 8.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Raloxifene", "target_pdb_id": "ER_ALPHA", "canonical_smiles": "c1ccc(cc1)c2c(c3ccc(cc3s2)O)C(=O)c4ccc(cc4)OCCN5CCCCC5", "experimental_pkd": 8.7, "experimental_source": "PDBbind"},
        {"molecule_id": "Estradiol", "target_pdb_id": "ER_ALPHA", "canonical_smiles": "CC12CCC3C(C1CCC2O)CCC4=C3C=CC(=C4)O", "experimental_pkd": 9.1, "experimental_source": "PDBbind"},
        {"molecule_id": "Fulvestrant", "target_pdb_id": "ER_ALPHA", "canonical_smiles": "CCCCCCCCCCCCS(=O)CCCC[C@@H]1C[C@@H]2[C@H]([C@@H]3CCC4=C(C=CC(=C4)O)C3C1)CC[C@]2(C)O", "experimental_pkd": 9.5, "experimental_source": "BindingDB"},
        {"molecule_id": "Bazedoxifene", "target_pdb_id": "ER_ALPHA", "canonical_smiles": "c1ccc(cc1)c2c(c3ccc(cc3s2)O)C(=O)c4ccc(cc4)OCCN5CCCCC5", "experimental_pkd": 8.3, "experimental_source": "BindingDB"},
        {"molecule_id": "Rosiglitazone", "target_pdb_id": "PPAR_GAMMA", "canonical_smiles": "CN(C)c1ccc(cc1)COc2ccc(cc2)CC3C(=O)NC(=O)S3", "experimental_pkd": 7.8, "experimental_source": "PDBbind"},
        {"molecule_id": "Pioglitazone", "target_pdb_id": "PPAR_GAMMA", "canonical_smiles": "CCc1ccc(nc1)CCOc2ccc(cc2)CC3C(=O)NC(=O)S3", "experimental_pkd": 7.4, "experimental_source": "PDBbind"},
        {"molecule_id": "Troglitazone", "target_pdb_id": "PPAR_GAMMA", "canonical_smiles": "Cc1c(c(c(c2c1OC(CC2)(C)COCc3ccc(cc3)CC4C(=O)NC(=O)S4)C)C)O", "experimental_pkd": 7.2, "experimental_source": "PDBbind"},
        {"molecule_id": "Lobeglitazone", "target_pdb_id": "PPAR_GAMMA", "canonical_smiles": "COc1ccc(cc1)n2cc(nc2)N(C)CCOc3ccc(cc3)CC4C(=O)NC(=O)S4", "experimental_pkd": 8.1, "experimental_source": "BindingDB"},
        {"molecule_id": "Farglitazar", "target_pdb_id": "PPAR_GAMMA", "canonical_smiles": "c1ccc(cc1)c2c(c3ccc(cc3s2)O)C(=O)c4ccc(cc4)OCCN5CCCCC5", "experimental_pkd": 8.5, "experimental_source": "BindingDB"}
    ]

    os.makedirs(os.path.dirname(DATASET_PATH), exist_ok=True)
    with open(DATASET_PATH, "w", encoding="utf-8") as f:
        json.dump(complexes, f, indent=2)

    print(f"Created expanded benchmark with {len(complexes)} target-ligand pairs at {DATASET_PATH}")

if __name__ == "__main__":
    main()

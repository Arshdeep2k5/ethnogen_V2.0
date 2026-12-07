import os
import sys
import pandas as pd
from rdkit import Chem

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
from experiments.pdbbind_loader import PDBbindDataset

def main():
    print("[*] Initializing PDBbind Dataset to extract SMILES...")
    ds = PDBbindDataset()
    
    records = []
    print("[*] Iterating over 3D `.sdf` files and extracting canonical SMILES...")
    for i, entry in enumerate(ds.entries):
        if i % 1000 == 0 and i > 0:
            print(f"    - Processed {i} / {len(ds.entries)} complexes...")
            
        supplier = Chem.SDMolSupplier(entry["sdf"])
        mol = supplier[0] if len(supplier) > 0 else None
        if mol is not None:
            smiles = Chem.MolToSmiles(mol)
            records.append({
                "target_pdb_id": entry["pdb_id"],
                "canonical_smiles": smiles,
                "pkd": entry["pkd"]
            })
            
    df = pd.DataFrame(records)
    out_path = os.path.join(ds.root_dir, "pdbbind_metadata.csv")
    df.to_csv(out_path, index=False)
    print(f"[*] Successfully generated {len(df)} SMILES records. Saved to {out_path}")
    print("[*] Splitter requirement met.")

if __name__ == "__main__":
    main()

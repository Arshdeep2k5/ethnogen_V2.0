import os
import sys
import torch
from rdkit import Chem
from torch_geometric.data import Data, Dataset

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.models.classifiers import get_atom_features

class PDBbindDataset(Dataset):
    """
    V2 Dataloader for the PDBbind v2020 Refined Set.
    Parses true experimental binding affinities (-logKd/Ki) and extracts 
    true 3D physical coordinates for both the ligand and the protein pocket.
    """
    def __init__(self, root_dir="D:/Ethnogen_V2/data/data_backup/pdbbind_v2020", split="refined", transform=None, pre_transform=None):
        super().__init__(root_dir, transform, pre_transform)
        self.root_dir = root_dir
        self.split = split
        self.index_file = os.path.join(root_dir, "index", "INDEX_refined_data.2020")
        self.data_dir = os.path.join(root_dir, "refined-set")
        
        self.entries = []
        self._parse_index()

    def _parse_index(self):
        print(f"[*] Parsing PDBbind index: {self.index_file}")
        with open(self.index_file, 'r') as f:
            for line in f:
                if line.startswith("#"): continue
                parts = line.strip().split()
                if len(parts) < 5: continue
                
                pdb_id = parts[0]
                pkd = float(parts[3]) # column 4 is -logKd/Ki (pKd)
                
                sdf_path = os.path.join(self.data_dir, pdb_id, f"{pdb_id}_ligand.sdf")
                pocket_path = os.path.join(self.data_dir, pdb_id, f"{pdb_id}_pocket.pdb")
                
                if os.path.exists(sdf_path) and os.path.exists(pocket_path):
                    self.entries.append({
                        "pdb_id": pdb_id,
                        "pkd": pkd,
                        "sdf": sdf_path,
                        "pocket": pocket_path
                    })
        print(f"[*] Successfully indexed {len(self.entries)} valid 3D complexes in the {self.split} set.")

    def len(self):
        return len(self.entries)
        
    def get(self, idx):
        entry = self.entries[idx]
        
        # ---------------------------------------------------------
        # 1. Ligand PyG Graph (True 3D Coordinates)
        # ---------------------------------------------------------
        supplier = Chem.SDMolSupplier(entry["sdf"])
        mol = supplier[0] if len(supplier) > 0 else None
        if mol is None:
            # Fallback for RDKit parsing failure
            return None
            
        x_list = [get_atom_features(atom) for atom in mol.GetAtoms()]
        x_ligand = torch.tensor(x_list, dtype=torch.float32)
        
        conf = mol.GetConformer()
        pos_list = [[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y, conf.GetAtomPosition(i).z] for i in range(mol.GetNumAtoms())]
        pos_ligand = torch.tensor(pos_list, dtype=torch.float32)
        
        edges = []
        for bond in mol.GetBonds():
            i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            edges.extend([[i, j], [j, i]])
        edge_index_ligand = torch.tensor(edges, dtype=torch.long).t().contiguous() if edges else torch.zeros((2, 0), dtype=torch.long)
        
        # ---------------------------------------------------------
        # 2. Protein Pocket Point Cloud (V2 Upgrade)
        # ---------------------------------------------------------
        pocket_coords = []
        pocket_features = []
        
        def get_proxy_features(element: str) -> list:
            el = element.strip().upper()
            if el == 'C': return [6.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
            if el == 'N': return [7.0, 3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
            if el == 'O': return [8.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
            if el == 'S': return [16.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
            return [6.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0]
            
        with open(entry["pocket"], 'r') as f:
            for line in f:
                if line.startswith("ATOM  ") or line.startswith("HETATM"):
                    try:
                        # Standard PDB fixed-width format extraction
                        x = float(line[30:38].strip())
                        y = float(line[38:46].strip())
                        z = float(line[46:54].strip())
                        element = line[76:78].strip()
                        if not element:
                            element = line[12:16].strip()[0]
                        pocket_coords.append([x, y, z])
                        pocket_features.append(get_proxy_features(element))
                    except ValueError:
                        continue
        
        pos_protein = torch.tensor(pocket_coords, dtype=torch.float32)
        x_protein = torch.tensor(pocket_features, dtype=torch.float32) 
        
        y_pkd = torch.tensor([entry["pkd"]], dtype=torch.float32)
        
        data = Data(
            x=x_ligand, 
            pos=pos_ligand, 
            edge_index=edge_index_ligand,
            x_protein=x_protein,
            pos_protein=pos_protein,
            y=y_pkd,
            pdb_id=entry["pdb_id"]
        )
        return data

if __name__ == "__main__":
    print("[*] Testing new PDBbind Dataloader...")
    ds = PDBbindDataset()
    if len(ds) > 0:
        data = ds[0]
        while data is None:
            # Handle possible RDKit fail on first mol
            data = ds[1]
        print(f"Sample 0 Success: PDB {data.pdb_id}, Target pKd = {data.y.item()}")
        print(f"Ligand Tensor Shape: Nodes={data.x.shape[0]}, Coords={data.pos.shape}")
        print(f"Pocket Tensor Shape: Nodes={data.x_protein.shape[0]}, Coords={data.pos_protein.shape}")

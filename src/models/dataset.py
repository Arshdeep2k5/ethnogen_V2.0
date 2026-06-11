import os
import sys
import sqlite3
import torch
import contextlib
import io
from torch_geometric.data import InMemoryDataset, Data
from rdkit import Chem, RDLogger
from rdkit.Chem import AllChem

# Suppress all RDKit UFFTYPER and other C++ warnings to stderr
RDLogger.DisableLog('rdApp.*')

WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_PATH = os.path.join(WORKSPACE, "drugbank.db")

# Cap dataset at 5000 for the 5-epoch test run (statistically representative sample)
SAMPLE_LIMIT = 5000

class NaturalProductAffinityDataset(InMemoryDataset):
    def __init__(self, root, transform=None, pre_transform=None):
        self.db_path = DB_PATH
        super().__init__(root, transform, pre_transform)
        self.load(self.processed_paths[0])

    @property
    def processed_file_names(self):
        return ['data.pt']

    def process(self):
        print(f"[*] Extracting up to {SAMPLE_LIMIT} verified candidates from discovery_ledger...")
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT canonical_smiles, vina_docking_score FROM discovery_ledger "
            "WHERE affinity_improvement_delta IS NOT NULL LIMIT ?",
            (SAMPLE_LIMIT,)
        )
        rows = cursor.fetchall()
        conn.close()

        total = len(rows)
        print(f"[*] Retrieved {total} candidates. Building E(3) graphs...")

        data_list = []
        skipped = 0

        for idx, (smiles, score) in enumerate(rows):
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                skipped += 1
                continue

            mol = Chem.AddHs(mol)
            result = AllChem.EmbedMolecule(mol, randomSeed=42)
            if result != 0:
                result = AllChem.EmbedMolecule(mol, useRandomCoords=True)
            if result != 0:
                skipped += 1
                continue

            conf = mol.GetConformer()

            # Node features: atomic number (E(3)-invariant scalar)
            x, pos = [], []
            for i, atom in enumerate(mol.GetAtoms()):
                x.append([atom.GetAtomicNum()])
                p = conf.GetAtomPosition(i)
                pos.append([p.x, p.y, p.z])

            x = torch.tensor(x, dtype=torch.float)
            pos = torch.tensor(pos, dtype=torch.float)

            # Build undirected edge_index from bond topology
            edge_indices = []
            for bond in mol.GetBonds():
                i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                edge_indices += [[i, j], [j, i]]

            edge_index = (
                torch.tensor(edge_indices, dtype=torch.long).t().contiguous()
                if edge_indices else torch.empty((2, 0), dtype=torch.long)
            )

            y = torch.tensor([[score]], dtype=torch.float)
            data_list.append(Data(x=x, pos=pos, edge_index=edge_index, y=y))

            if (idx + 1) % 500 == 0:
                pct = 100 * (idx + 1) / total
                print(f"    -> [{idx+1}/{total}] {pct:.0f}% complete | Graphs built: {len(data_list)} | Skipped: {skipped}")

        print(f"[*] Graph compilation complete: {len(data_list)} valid E(3) graphs ({skipped} skipped).")
        self.save(data_list, self.processed_paths[0])

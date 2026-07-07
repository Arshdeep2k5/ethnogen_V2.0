import os
import sys
import sqlite3
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# Patch DeviceConfig to avoid workspace error
import ethnogen_nexus.core.device_config as dc
from ethnogen_nexus.core.config import BASE_DIR
_orig_resolve_config = dc.resolve_config
dc.resolve_config = lambda: type('PatchedConfig', (), {**_orig_resolve_config().__dict__, 'workspace': str(BASE_DIR)})()

from ethnogen_nexus.models.egnn import EGNN
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import molecule_to_pyg_graph

class GNNPropertyPredictor(nn.Module):
    def __init__(self, node_dim=9, hidden_dim=64, num_layers=3, out_dim=5):
        super().__init__()
        self.node_encoder = nn.Linear(node_dim, hidden_dim)
        from ethnogen_nexus.models.egnn import EGNNLayer
        self.layers = nn.ModuleList([
            EGNNLayer(hidden_dim, hidden_dim) for _ in range(num_layers)
        ])
        self.head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, out_dim)
        )
    def forward(self, x, pos, edge_index):
        h = self.node_encoder(x)
        coords = pos.clone()
        for layer in self.layers:
            h, coords = layer(h, coords, edge_index)
        return self.head(h.mean(dim=0))

def main():
    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    # Load 5 training complexes
    conn = sqlite3.connect(db_path)
    df_db = pd.read_sql_query(
        "SELECT canonical_smiles FROM discovery_ledger WHERE vina_docking_score IS NOT NULL LIMIT 5", 
        conn
    )
    conn.close()

    default_anchor = [129.911, 123.632, 136.833]
    train_data = []
    for idx, row in df_db.iterrows():
        smiles = row["canonical_smiles"]
        try:
            mol_obj = MoleculeObject(smiles=smiles, molecule_id=f"TraceTrain_{idx}")
            generate_pocket_conformation(mol_obj, default_anchor)
            pyg_data = molecule_to_pyg_graph(mol_obj)
            train_data.append((pyg_data, smiles))
        except Exception:
            continue

    def extract_props(complexes_list):
        y_list = []
        for x in complexes_list:
            mol = Chem.MolFromSmiles(x[1])
            mw = Descriptors.MolWt(mol)
            logp = Descriptors.MolLogP(mol)
            tpsa = Descriptors.TPSA(mol)
            rot = Descriptors.NumRotatableBonds(mol)
            ring = Descriptors.RingCount(mol)
            y_list.append([mw, logp, tpsa, rot, ring])
        return np.array(y_list)

    y_train = extract_props(train_data)
    y_mean = y_train.mean(axis=0)
    y_std = y_train.std(axis=0) + 1e-8
    y_train_norm = (y_train - y_mean) / y_std

    model = GNNPropertyPredictor().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    criterion = nn.MSELoss()

    print("[*] Tracking first 10 parameter updates in Epoch 1:")
    for step in range(10):
        # Repeat the 5 complexes
        idx = step % len(train_data)
        pyg, smiles = train_data[idx]
        
        optimizer.zero_grad()
        out = model(pyg.x.to(device), pyg.pos.to(device), pyg.edge_index.to(device))
        loss = criterion(out, torch.tensor(y_train_norm[idx], dtype=torch.float32, device=device))
        loss.backward()
        
        print(f"Step {step:02d} | Target: {y_train_norm[idx]} | Pred: {out.detach().cpu().numpy()} | Loss: {loss.item():.4f}")
        optimizer.step()

if __name__ == "__main__":
    main()

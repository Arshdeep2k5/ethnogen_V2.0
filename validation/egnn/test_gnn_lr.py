import os
import sys
import sqlite3
import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors
from torch_geometric.loader import DataLoader
from torch_geometric.nn import global_mean_pool
from torch_geometric.data import Data

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

# Patch DeviceConfig to avoid workspace error
import ethnogen_nexus.core.device_config as dc
from ethnogen_nexus.core.config import BASE_DIR
_orig_resolve_config = dc.resolve_config
dc.resolve_config = lambda: type('PatchedConfig', (), {**_orig_resolve_config().__dict__, 'workspace': str(BASE_DIR)})()

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_6_affinity import molecule_to_pyg_graph

class ResidualEGNNLayer(nn.Module):
    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        self.message_mlp = nn.Sequential(
            nn.Linear(in_features * 2 + 1, out_features),
            nn.GELU(),
            nn.Linear(out_features, out_features),
            nn.GELU()
        )
        self.coord_mlp = nn.Sequential(
            nn.Linear(out_features, out_features),
            nn.GELU(),
            nn.Linear(out_features, 1, bias=False),
            nn.Tanh()
        )
        self.node_mlp = nn.Sequential(
            nn.Linear(in_features + out_features, out_features),
            nn.GELU(),
            nn.Linear(out_features, out_features)
        )
    def forward(self, h, coords, edge_index):
        row, col = edge_index
        coord_diff = coords[row] - coords[col]
        radial = torch.sum(coord_diff ** 2, dim=-1, keepdim=True)
        
        input_msg = torch.cat([h[row], h[col], radial], dim=-1)
        m_ij = self.message_mlp(input_msg)
        
        scale = self.coord_mlp(m_ij)
        coord_update = coord_diff * scale
        coords_out = coords.clone()
        coords_out.index_add_(0, row, coord_update)
        
        num_nodes = h.size(0)
        m_i = torch.zeros((num_nodes, m_ij.size(-1)), device=h.device, dtype=h.dtype)
        m_i.index_add_(0, row, m_ij)
        
        node_input = torch.cat([h, m_i], dim=-1)
        h_out = h + self.node_mlp(node_input)
        return h_out, coords_out

class ResidualGNNPropertyPredictor(nn.Module):
    def __init__(self, node_dim=9, hidden_dim=64, num_layers=3, out_dim=5):
        super().__init__()
        self.node_encoder = nn.Linear(node_dim, hidden_dim)
        self.layers = nn.ModuleList([
            ResidualEGNNLayer(hidden_dim, hidden_dim) for _ in range(num_layers)
        ])
        self.head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, out_dim)
        )
    def forward(self, x, pos, edge_index, batch):
        h = self.node_encoder(x)
        coords = pos.clone()
        for layer in self.layers:
            h, coords = layer(h, coords, edge_index)
        return self.head(global_mean_pool(h, batch))

def main():
    print("==================================================")
    print(" GNN Property Learning with Stable Hyperparameters ")
    print("==================================================")

    db_path = os.path.join(WORKSPACE_ROOT, "drugbank.db")
    if not os.path.exists(db_path):
        db_path = os.path.join(WORKSPACE_ROOT, "discovery_ledger.db")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    conn = sqlite3.connect(db_path)
    df_db = pd.read_sql_query(
        "SELECT canonical_smiles FROM discovery_ledger WHERE vina_docking_score IS NOT NULL LIMIT 150", 
        conn
    )
    conn.close()

    default_anchor = [129.911, 123.632, 136.833]
    train_data = []
    for idx, row in df_db.iterrows():
        smiles = row["canonical_smiles"]
        try:
            mol_obj = MoleculeObject(smiles=smiles, molecule_id=f"ResTrain_{idx}")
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

    # Build batched PyG Dataset
    pyg_dataset = []
    for idx, (pyg, _) in enumerate(train_data):
        pyg.y = torch.tensor(y_train_norm[idx], dtype=torch.float32).unsqueeze(0)
        pyg_dataset.append(pyg)

    loader = DataLoader(pyg_dataset, batch_size=32, shuffle=True)

    model = ResidualGNNPropertyPredictor().to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-4) # Stable learning rate: 1e-4
    criterion = nn.MSELoss()

    print("[*] Training Residual GNN on Standalone Properties with Batching & Stable LR...")
    for epoch in range(1, 101): # Train for 100 epochs
        model.train()
        epoch_loss = 0.0
        
        for batch in loader:
            batch = batch.to(device)
            optimizer.zero_grad()
            out = model(batch.x, batch.pos, batch.edge_index, batch.batch)
            loss = criterion(out, batch.y)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item() * batch.num_graphs
            
        if epoch == 1 or epoch % 20 == 0:
            print(f"    Epoch {epoch:03d} | Loss: {epoch_loss/len(train_data):.6f}")

    # Evaluate R2 on the training set
    model.eval()
    train_preds = []
    train_targets = []
    with torch.no_grad():
        for batch in loader:
            batch = batch.to(device)
            out = model(batch.x, batch.pos, batch.edge_index, batch.batch)
            pred = out.cpu().numpy() * y_std + y_mean
            train_preds.append(pred)
            train_targets.append(batch.y.cpu().numpy() * y_std + y_mean)
            
    train_preds = np.concatenate(train_preds, axis=0)
    train_targets = np.concatenate(train_targets, axis=0)

    from sklearn.metrics import r2_score
    print("\nTraining Set R2 (Memorization Check):")
    prop_names = ["Molecular Weight", "LogP", "TPSA", "Rotatable Bonds", "Ring Count"]
    for i, name in enumerate(prop_names):
        r2 = r2_score(train_targets[:, i], train_preds[:, i])
        print(f"    - {name} R2: {r2:.4f}")

if __name__ == "__main__":
    main()

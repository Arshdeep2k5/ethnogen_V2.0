import os
import argparse
from pathlib import Path
import torch
import torch.nn as nn
from torch.optim import Adam
import pandas as pd
import numpy as np
from rdkit import Chem
from torch_geometric.data import Data
from torch_geometric.loader import DataLoader
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.models.classifiers import get_atom_features
from ethnogen_nexus.core.config import MODELS_CACHE_DIR, CLEANED_TARGETS_DIR

PROTECTED_CHECKPOINT_NAME = "stable_egnn_v2.pt"
DEFAULT_CANDIDATE_NAME = "stable_egnn_v2_candidate.pt"


def resolve_output_path(out_path=None, overwrite_checkpoint: bool = False) -> Path:
    """Default to the candidate file; refuse to clobber the production checkpoint unless explicitly allowed."""
    out_path = Path(out_path) if out_path else Path(MODELS_CACHE_DIR) / DEFAULT_CANDIDATE_NAME
    if out_path.name == PROTECTED_CHECKPOINT_NAME and out_path.exists() and not overwrite_checkpoint:
        raise FileExistsError(
            f"Refusing to overwrite existing {out_path}. Pass --overwrite-checkpoint to allow this."
        )
    return out_path

def extract_protein_features(pdb_path: str, ligand_coords: np.ndarray, cutoff: float = 10.0):
    """
    Parses the PDBbind complex and extracts 9-dim atomic features for the protein pocket.
    """
    pocket_coords = []
    pocket_features = []
    
    def get_proxy_features(element: str) -> list:
        el = element.strip().upper()
        if el == 'C': return [6.0, 3.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'N': return [7.0, 3.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'O': return [8.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        if el == 'S': return [16.0, 2.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0]
        return [6.0, 4.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0]

    with open(pdb_path, 'r') as f:
        for line in f:
            if line.startswith("ATOM  ") or line.startswith("HETATM"):
                try:
                    x, y, z = float(line[30:38].strip()), float(line[38:46].strip()), float(line[46:54].strip())
                    element = line[76:78].strip() or line[12:16].strip()[0]
                    coord = np.array([x, y, z])
                    feat = get_proxy_features(element)
                    
                    if ligand_coords is not None:
                        if np.min(np.linalg.norm(ligand_coords - coord, axis=1)) <= cutoff:
                            pocket_coords.append([x, y, z])
                            pocket_features.append(feat)
                except ValueError:
                    continue
                    
    if not pocket_coords:
        return None, None
        
    return torch.tensor(pocket_coords, dtype=torch.float32), torch.tensor(pocket_features, dtype=torch.float32)

def build_ligand_graph(smiles: str):
    mol = Chem.MolFromSmiles(smiles)
    if not mol: return None, None
    mol = Chem.AddHs(mol)
    from rdkit.Chem import AllChem
    if AllChem.EmbedMolecule(mol) < 0: return None, None
    
    conf = mol.GetConformer()
    x = torch.tensor([get_atom_features(a) for a in mol.GetAtoms()], dtype=torch.float32)
    pos = torch.tensor([[conf.GetAtomPosition(i).x, conf.GetAtomPosition(i).y, conf.GetAtomPosition(i).z] 
                       for i in range(mol.GetNumAtoms())], dtype=torch.float32)
                       
    edges = []
    for bond in mol.GetBonds():
        i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        edges.extend([[i, j], [j, i]])
    edge_index = torch.tensor(edges, dtype=torch.long).t().contiguous() if edges else torch.zeros((2, 0), dtype=torch.long)
    return Data(x=x, pos=pos, edge_index=edge_index), pos.numpy()

def train_stable_egnn(out_path=None, overwrite_checkpoint: bool = False):
    out_path = resolve_output_path(out_path, overwrite_checkpoint)
    print("[EGNN TRAINER] Initializing Training Sequence for StableEGNN (9-dim)...")
    
    # 1. Load PDBbind dataset
    metadata_path = r"D:\Ethnogen_V2\data\pdbbind_v2020\pdbbind_metadata.csv"
    if not os.path.exists(metadata_path):
        print(f"Error: {metadata_path} not found. Please download PDBbind v2020.")
        return
        
    df = pd.read_csv(metadata_path)
    print(f"Loaded {len(df)} complexes from PDBbind.")
    
    # 2. Build Model & Optimizer
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked").to(device)
    optimizer = Adam(model.parameters(), lr=1e-4, weight_decay=1e-5)
    criterion = nn.MSELoss()
    
    epochs = 50
    model.train()
    
    for epoch in range(epochs):
        total_loss = 0.0
        valid_samples = 0
        
        for idx, row in df.iterrows():
            pdb_id = row['target_pdb_id'].lower()
            smiles = row['canonical_smiles']
            true_pkd = float(row['pkd'])
            
            pdb_path = os.path.join(CLEANED_TARGETS_DIR, f"{pdb_id}_clean.pdb")
            if not os.path.exists(pdb_path):
                continue
                
            ligand_data, lig_coords = build_ligand_graph(smiles)
            if ligand_data is None:
                continue
                
            pos_protein, x_protein = extract_protein_features(pdb_path, lig_coords)
            if pos_protein is None or len(pos_protein) == 0:
                continue
                
            ligand_data = ligand_data.to(device)
            pos_protein = pos_protein.to(device)
            x_protein = x_protein.to(device)
            y = torch.tensor([true_pkd], dtype=torch.float32, device=device)
            
            optimizer.zero_grad()
            out = model(
                x=ligand_data.x, 
                pos=ligand_data.pos, 
                edge_index=ligand_data.edge_index,
                x_protein=x_protein, 
                pos_protein=pos_protein
            )
            pred_pkd = out[0] if isinstance(out, tuple) else out
            
            loss = criterion(pred_pkd, y)
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            valid_samples += 1
            
            if valid_samples % 100 == 0:
                print(f"Epoch {epoch+1} | Sample {valid_samples} | Loss: {loss.item():.4f}")
                
        avg_loss = total_loss / max(1, valid_samples)
        print(f"==== Epoch {epoch+1}/{epochs} Complete | Avg Loss: {avg_loss:.4f} ====")
        
        # Save Checkpoint
        os.makedirs(out_path.parent, exist_ok=True)
        torch.save(model.state_dict(), out_path)
        print(f"Saved Checkpoint to {out_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train StableEGNN on PDBbind.")
    parser.add_argument("--output", default=None, help="Output path (default: models_cache/stable_egnn_v2_candidate.pt)")
    parser.add_argument("--overwrite-checkpoint", action="store_true",
                        help="Allow overwriting an existing models_cache/stable_egnn_v2.pt")
    args = parser.parse_args()
    train_stable_egnn(args.output, args.overwrite_checkpoint)

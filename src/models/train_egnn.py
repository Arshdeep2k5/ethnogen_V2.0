import os
import torch
import torch.nn as nn
from torch_geometric.loader import DataLoader
from torch_geometric.nn import EGConv, global_mean_pool
from torch.utils.data import random_split
from dataset import NaturalProductAffinityDataset

WORKSPACE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_ROOT = os.path.join(WORKSPACE, "data", "egnn_dataset")

class EGNNModel(nn.Module):
    def __init__(self, in_channels=1, hidden_channels=64, out_channels=1, num_layers=3):
        super().__init__()
        self.convs = nn.ModuleList()
        # Ensure our invariant node features (atomic numbers) process cleanly alongside spatial coords
        self.convs.append(EGConv(in_channels, hidden_channels))
        for _ in range(num_layers - 1):
            self.convs.append(EGConv(hidden_channels, hidden_channels))
            
        self.lin1 = nn.Linear(hidden_channels, hidden_channels)
        self.lin2 = nn.Linear(hidden_channels, out_channels)

    def forward(self, x, pos, edge_index, batch):
        # E(3) Equivariant Message Passing
        for conv in self.convs:
            x = conv(x, pos, edge_index)
            
        # Global pooling to flatten graph components
        x = global_mean_pool(x, batch)
        
        # MLP terminal outputs for Vina Affinity regression mapping
        x = torch.relu(self.lin1(x))
        x = self.lin2(x)
        return x

def main():
    print("[*] Initializing EGNN Pipeline...")
    dataset = NaturalProductAffinityDataset(root=DATA_ROOT)
    
    total_size = len(dataset)
    train_size = int(0.8 * total_size)
    val_size = total_size - train_size
    print(f"[*] Dataset completely compiled. Performing 80/20 split:")
    print(f"    -> Train set: {train_size} graphs")
    print(f"    -> Val set:   {val_size} graphs")
    
    train_dataset, val_dataset = random_split(
        dataset, [train_size, val_size], generator=torch.Generator().manual_seed(42)
    )
    
    train_loader = DataLoader(train_dataset, batch_size=128, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=128, shuffle=False)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = EGNNModel(in_channels=1, hidden_channels=64, out_channels=1).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.005)
    criterion = nn.MSELoss()
    
    print(f"[*] Executing 5-Epoch EGNN Training loop on device: {device}")
    
    epochs = 5
    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0
        for batch in train_loader:
            batch = batch.to(device)
            optimizer.zero_grad()
            out = model(batch.x, batch.pos, batch.edge_index, batch.batch)
            loss = criterion(out, batch.y)
            loss.backward()
            optimizer.step()
            train_loss += loss.item() * batch.num_graphs
            
        train_loss /= len(train_loader.dataset)
        
        model.eval()
        val_loss = 0
        with torch.no_grad():
            for batch in val_loader:
                batch = batch.to(device)
                out = model(batch.x, batch.pos, batch.edge_index, batch.batch)
                loss = criterion(out, batch.y)
                val_loss += loss.item() * batch.num_graphs
        val_loss /= len(val_loader.dataset)
        
        print(f"    -> Epoch {epoch:02d} | Train MSE: {train_loss:.4f} | Val MSE: {val_loss:.4f}")

    print("[*] 5-Epoch Equivariant Model Test Run Complete.")

if __name__ == "__main__":
    main()

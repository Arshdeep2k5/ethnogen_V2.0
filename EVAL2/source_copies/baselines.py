import torch
import torch.nn as nn
from torch_geometric.nn import GCNConv, global_mean_pool

class MorganMLP(nn.Module):
    def __init__(self, fp_dim=2048, hidden_dim=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(fp_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )
    def forward(self, fp):
        return self.net(fp).squeeze(-1)

class ProteinMLP(nn.Module):
    def __init__(self, protein_dim=320, hidden_dim=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(protein_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )
    def forward(self, protein_emb):
        return self.net(protein_emb).squeeze(-1)

class ConcatMLP(nn.Module):
    def __init__(self, fp_dim=2048, protein_dim=320, hidden_dim=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(fp_dim + protein_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )
    def forward(self, fp, protein_emb):
        x = torch.cat([fp, protein_emb], dim=-1)
        return self.net(x).squeeze(-1)

class SimpleGNN(nn.Module):
    def __init__(self, node_dim=9, hidden_dim=64, num_layers=3):
        super().__init__()
        self.convs = nn.ModuleList()
        for i in range(num_layers):
            in_dim = node_dim if i == 0 else hidden_dim
            self.convs.append(GCNConv(in_dim, hidden_dim))
        self.head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )
    def forward(self, x, edge_index, batch):
        h = x
        for conv in self.convs:
            h = conv(h, edge_index)
            h = torch.nn.functional.gelu(h)
        pooled = global_mean_pool(h, batch)
        return self.head(pooled).squeeze(-1)

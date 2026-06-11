# src/ethnogen_nexus/models/egnn.py
import torch
import torch.nn as nn

class EGNNLayer(nn.Module):
    """
    A single layer of an E(n)-Equivariant Graph Neural Network (EGNN).
    Equivariantly updates coordinates x and invariant node features h.
    """
    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        # Message MLP: input is (h_i, h_j, d_ij^2)
        # Size: in_features + in_features + 1 (radial distance squared)
        self.message_mlp = nn.Sequential(
            nn.Linear(in_features * 2 + 1, out_features),
            nn.SiLU(),
            nn.Linear(out_features, out_features),
            nn.SiLU()
        )
        
        # Coordinate MLP: maps message m_ij to a scalar coefficient for the vector (x_i - x_j)
        self.coord_mlp = nn.Sequential(
            nn.Linear(out_features, out_features),
            nn.SiLU(),
            nn.Linear(out_features, 1, bias=False)
        )
        
        # Node feature update MLP: input is (h_i, aggregated_m_i)
        self.node_mlp = nn.Sequential(
            nn.Linear(in_features + out_features, out_features),
            nn.SiLU(),
            nn.Linear(out_features, out_features)
        )
        
        # Initialize coordinate MLP to make initial updates small
        nn.init.xavier_uniform_(self.coord_mlp[-1].weight, gain=0.001)

    def forward(self, h: torch.Tensor, coords: torch.Tensor, edge_index: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # h: [N, F]
        # coords: [N, 3]
        # edge_index: [2, E]
        row, col = edge_index
        
        # 1. Calculate squared distances: ||x_i - x_j||^2
        coord_diff = coords[row] - coords[col]
        radial = torch.sum(coord_diff ** 2, dim=-1, keepdim=True) # [E, 1]
        
        # 2. Compute edge messages
        h_i = h[row]
        h_j = h[col]
        input_msg = torch.cat([h_i, h_j, radial], dim=-1)
        m_ij = self.message_mlp(input_msg) # [E, F_out]
        
        # 3. Coordinate update
        scale = self.coord_mlp(m_ij) # [E, 1]
        # Clamp scale to prevent coordinate explosion during random initialization
        scale = torch.clamp(scale, min=-10.0, max=10.0)
        coord_update = coord_diff * scale
        
        # Accumulate coordinate updates for each target node
        coords_out = coords.clone()
        coords_out.index_add_(0, row, coord_update)
        
        # 4. Node feature update
        num_nodes = h.size(0)
        m_i = torch.zeros((num_nodes, m_ij.size(-1)), device=h.device, dtype=h.dtype)
        m_i.index_add_(0, row, m_ij)
        
        node_input = torch.cat([h, m_i], dim=-1)
        h_out = self.node_mlp(node_input)
        
        return h_out, coords_out


class EGNN(nn.Module):
    """
    E(n)-Equivariant Graph Neural Network for predicting binding affinity (pKd).
    """
    def __init__(self, node_dim: int = 9, hidden_dim: int = 64, protein_dim: int = 320, num_layers: int = 3):
        super().__init__()
        self.node_dim = node_dim
        self.hidden_dim = hidden_dim
        self.protein_dim = protein_dim
        
        # Encoder for ligand node features (RDKit 9-dimensional features)
        self.node_encoder = nn.Linear(node_dim, hidden_dim)
        
        # Stack of EGNN layers
        self.layers = nn.ModuleList([
            EGNNLayer(hidden_dim, hidden_dim) for _ in range(num_layers)
        ])
        
        # Projector for the global protein representation
        self.protein_projector = nn.Linear(protein_dim, hidden_dim)
        
        # Fusion and prediction MLP
        self.fusion_mlp = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.SiLU(),
            nn.Linear(hidden_dim // 2, 1)
        )

    def forward(self, x: torch.Tensor, pos: torch.Tensor, edge_index: torch.Tensor, protein_context: torch.Tensor) -> torch.Tensor:
        """
        Forward pass for EGNN affinity prediction.
        
        Parameters:
        - x: Ligand node features, tensor of shape [N, node_dim]
        - pos: Ligand 3D coordinates, tensor of shape [N, 3]
        - edge_index: Ligand graph edges, tensor of shape [2, E]
        - protein_context: Protein embedding, tensor of shape [seq_len, esm_dim] or [esm_dim]
        
        Returns:
        - pKd: Scalar predicted affinity value (pKd units)
        """
        # 1. Encode ligand node features
        h = self.node_encoder(x)
        coords = pos.clone()
        
        # 2. Propagate through EGNN layers
        for layer in self.layers:
            h, coords = layer(h, coords, edge_index)
            
        # 3. Pool ligand representations (Mean pooling)
        ligand_rep = h.mean(dim=0) # [hidden_dim]
        
        # 4. Pool and project protein context
        if len(protein_context.shape) == 2:
            # shape [seq_len, esm_dim] -> [esm_dim]
            protein_rep = protein_context.mean(dim=0)
        else:
            protein_rep = protein_context
            
        # Check if protein dimension matches projected layer, handle dynamically if mismatch
        esm_dim = protein_rep.size(-1)
        if esm_dim != self.protein_dim:
            attr_name = f"_dyn_proj_{esm_dim}"
            if not hasattr(self, attr_name):
                proj = nn.Linear(esm_dim, self.hidden_dim).to(protein_context.device)
                self.add_module(attr_name, proj)
            protein_proj = getattr(self, attr_name)(protein_rep)
        else:
            protein_proj = self.protein_projector(protein_rep)
            
        # 5. Fuse representations and predict pKd
        combined = torch.cat([ligand_rep, protein_proj], dim=-1)
        pKd = self.fusion_mlp(combined) # [1]
        
        return pKd.squeeze(-1)

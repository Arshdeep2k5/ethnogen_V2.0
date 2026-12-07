# src/ethnogen_nexus/models/stable_egnn.py
import torch
import torch.nn as nn
from torch_geometric.nn import global_mean_pool

class StableEGNNLayer(nn.Module):
    """
    Stabilized E(n)-Equivariant Graph Neural Network Layer.
    Uses GELU activations, residual node feature connections, and Tanh-gated coordinate updates.
    """
    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        # Message MLP: GELU-based
        self.message_mlp = nn.Sequential(
            nn.Linear(in_features * 2 + 1, out_features),
            nn.GELU(),
            nn.Linear(out_features, out_features),
            nn.GELU()
        )
        
        # Coordinate MLP: maps message to gated scalar shift coefficient
        self.coord_mlp = nn.Sequential(
            nn.Linear(out_features, out_features),
            nn.GELU(),
            nn.Linear(out_features, 1, bias=False),
            nn.Tanh() # Bounded spatial step gating
        )
        
        # Node update MLP: GELU-based
        self.node_mlp = nn.Sequential(
            nn.Linear(in_features + out_features, out_features),
            nn.GELU(),
            nn.Linear(out_features, out_features)
        )

    def forward(self, h: torch.Tensor, coords: torch.Tensor, edge_index: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        row, col = edge_index
        
        # 1. Calculate bounded coordinate difference vectors
        coord_diff = coords[row] - coords[col]
        radial = torch.sum(coord_diff ** 2, dim=-1, keepdim=True)
        
        # 2. Extract edge messages
        h_i = h[row]
        h_j = h[col]
        input_msg = torch.cat([h_i, h_j, radial], dim=-1)
        m_ij = self.message_mlp(input_msg)
        
        # 3. Equivariant coordinate update (Tanh bounded)
        scale = self.coord_mlp(m_ij)
        coord_update = coord_diff * scale
        
        coords_out = coords.clone()
        coords_out.index_add_(0, row, coord_update)
        
        # 4. Aggregated node message pooling
        num_nodes = h.size(0)
        m_i = torch.zeros((num_nodes, m_ij.size(-1)), device=h.device, dtype=h.dtype)
        m_i.index_add_(0, row, m_ij)
        
        # 5. Node feature update with residual connection
        node_input = torch.cat([h, m_i], dim=-1)
        h_out = h + self.node_mlp(node_input)
        
        return h_out, coords_out

class DistanceMaskedAttention(nn.Module):
    """
    V2 Architecture (Phase 3): Distance-Masked Attention.
    Routes information from the protein pocket to the ligand strictly through physical contact points (<= 5.0A).
    """
    def __init__(self, hidden_dim: int, cutoff: float = 5.0):
        super().__init__()
        self.cutoff = cutoff
        self.message_mlp = nn.Sequential(
            nn.Linear(hidden_dim * 2 + 1, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim)
        )
        self.update_mlp = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim)
        )

    def forward(self, h_lig: torch.Tensor, pos_lig: torch.Tensor, batch_lig: torch.Tensor,
                h_prot: torch.Tensor, pos_prot: torch.Tensor, batch_prot: torch.Tensor) -> torch.Tensor:
        if batch_lig is None:
            batch_lig = torch.zeros(h_lig.size(0), dtype=torch.long, device=h_lig.device)
        if batch_prot is None:
            batch_prot = torch.zeros(h_prot.size(0), dtype=torch.long, device=h_prot.device)
            
        h_lig_out = h_lig.clone()
        unique_batches = torch.unique(batch_lig)
        
        for b in unique_batches:
            lig_mask = batch_lig == b
            prot_mask = batch_prot == b
            
            l_pos = pos_lig[lig_mask]
            p_pos = pos_prot[prot_mask]
            l_h = h_lig[lig_mask]
            p_h = h_prot[prot_mask]
            
            if len(p_pos) == 0 or len(l_pos) == 0:
                continue
                
            # Calculate physical pairwise distances [N_lig, N_prot]
            dist_sq = torch.sum((l_pos.unsqueeze(1) - p_pos.unsqueeze(0)) ** 2, dim=-1)
            dist = torch.sqrt(dist_sq + 1e-8)
            
            # Enforce distance mask (e.g., 5.0 Angstroms)
            mask = dist <= self.cutoff
            row, col = torch.where(mask)
            
            if len(row) > 0:
                l_h_edges = l_h[row]
                p_h_edges = p_h[col]
                d_edges = dist[row, col].unsqueeze(-1)
                
                # Compute physical contact messages
                messages = self.message_mlp(torch.cat([l_h_edges, p_h_edges, d_edges], dim=-1))
                
                # Aggregate messages to ligand atoms
                aggr_messages = torch.zeros_like(l_h)
                aggr_messages.index_add_(0, row, messages)
                
                # Update ligand features based on pocket contact
                node_input = torch.cat([l_h, aggr_messages], dim=-1)
                h_lig_out[lig_mask] = l_h + self.update_mlp(node_input)
                
        return h_lig_out

class StableEGNN(nn.Module):
    """
    Stabilized EGNN with Gated Modality Fusion and Auxiliary Chemical Predictor.
    """
    def __init__(self, node_dim: int = 9, hidden_dim: int = 64, protein_dim: int = 320, num_layers: int = 3, fusion_mode: str = "distance_masked"):
        super().__init__()
        self.node_dim = node_dim
        self.hidden_dim = hidden_dim
        self.protein_dim = protein_dim
        self.fusion_mode = fusion_mode
        
        # Encoder for ligand node features
        self.node_encoder = nn.Linear(node_dim, hidden_dim)
        
        # Stack of stabilized layers
        self.layers = nn.ModuleList([
            StableEGNNLayer(hidden_dim, hidden_dim) for _ in range(num_layers)
        ])
        
        # V2: Encoder for protein 3D node features (now matching ligand node_dim)
        self.protein_node_encoder = nn.Linear(node_dim, hidden_dim)
        
        # Auxiliary Head (predicts 5 molecular properties: MW, LogP, TPSA, RotBonds, Rings)
        self.aux_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, 5)
        )
        
        # Distance-Masked Attention (Replaces the broken fusion gate)
        if self.fusion_mode == "distance_masked":
            self.cross_attn = DistanceMaskedAttention(hidden_dim=hidden_dim, cutoff=5.0)
        else:
            raise ValueError("V1 fusion modes are deprecated. Use 'distance_masked'.")
        
        # Final prediction head
        self.affinity_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )

    def forward(self, x: torch.Tensor, pos: torch.Tensor, edge_index: torch.Tensor, 
                x_protein: torch.Tensor, pos_protein: torch.Tensor, 
                batch: torch.Tensor = None, protein_batch: torch.Tensor = None) -> tuple[torch.Tensor, torch.Tensor]:
        """
        V2 Forward pass taking TRUE 3D modalities for both ligand and protein pocket.
        """
        h_lig = self.node_encoder(x)
        coords_lig = pos.clone()
        
        # 1. Ligand Intramolecular GNN propagation
        for layer in self.layers:
            h_lig, coords_lig = layer(h_lig, coords_lig, edge_index)
            
        if batch is None:
            batch = torch.zeros(h_lig.size(0), dtype=torch.long, device=h_lig.device)
            
        if protein_batch is None:
            protein_batch = torch.zeros(x_protein.size(0), dtype=torch.long, device=x_protein.device)
            
        # 2. Encode Protein Pocket Point Cloud
        h_prot = self.protein_node_encoder(x_protein)
        
        # 3. Intermolecular Physics: Distance-Masked Attention (Ligand <-> Pocket)
        if self.fusion_mode == "distance_masked":
            h_lig = self.cross_attn(h_lig, coords_lig, batch, h_prot, pos_protein, protein_batch)
        else:
            raise ValueError("V1 fusion modes are deprecated.")
            
        # 4. Global pooling of physically-aware ligand representation
        ligand_rep = global_mean_pool(h_lig, batch) # [batch_size, hidden_dim]
        
        # 5. Predictions
        aux_props = self.aux_head(ligand_rep)
        affinity = self.affinity_head(ligand_rep).squeeze(-1)
        
        return affinity, aux_props

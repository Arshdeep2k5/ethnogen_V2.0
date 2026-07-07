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

class LocalAtomResidueAttention(nn.Module):
    def __init__(self, hidden_dim=64, esm_dim=320, num_heads=1):
        super().__init__()
        self.num_heads = num_heads
        self.head_dim = hidden_dim // num_heads
        
        self.q_proj = nn.Linear(hidden_dim, hidden_dim)
        self.k_proj = nn.Linear(esm_dim, hidden_dim)
        self.v_proj = nn.Linear(esm_dim, hidden_dim)
        self.out_proj = nn.Linear(hidden_dim, hidden_dim)
        
    def forward(self, h, protein_context, batch, pocket_mask=None):
        # Ensure protein_context is [batch_size, seq_len, esm_dim]
        if protein_context.dim() == 1:
            protein_context = protein_context.unsqueeze(0).unsqueeze(0)
        elif protein_context.dim() == 2:
            if batch.max() == 0:
                protein_context = protein_context.unsqueeze(0) # [1, seq_len, esm_dim]
            else:
                protein_context = protein_context.unsqueeze(1) # [batch_size, 1, esm_dim]
            
        K = self.k_proj(protein_context) # [batch_size, seq_len, hidden_dim]
        V = self.v_proj(protein_context) # [batch_size, seq_len, hidden_dim]
        Q = self.q_proj(h)               # [num_atoms, hidden_dim]
        
        # Batch index maps each atom's query to its corresponding protein sequence
        K_atom = K[batch] # [num_atoms, seq_len, hidden_dim]
        V_atom = V[batch] # [num_atoms, seq_len, hidden_dim]
        
        Q_atom = Q.unsqueeze(1) # [num_atoms, 1, hidden_dim]
        
        scores = torch.bmm(Q_atom, K_atom.transpose(1, 2)) / (self.head_dim ** 0.5)
        
        if pocket_mask is not None:
            if pocket_mask.dim() == 1:
                pocket_mask = pocket_mask.unsqueeze(0)
            mask_atom = pocket_mask[batch].unsqueeze(1) # [num_atoms, 1, seq_len]
            scores = scores.masked_fill(~mask_atom, -1e9)
            
        attn_weights = torch.softmax(scores, dim=-1)
        
        context = torch.bmm(attn_weights, V_atom).squeeze(1) # [num_atoms, hidden_dim]
        out = self.out_proj(context)
        
        return h + out

class StableEGNN(nn.Module):
    """
    Stabilized EGNN with Gated Modality Fusion and Auxiliary Chemical Predictor.
    """
    def __init__(self, node_dim: int = 9, hidden_dim: int = 64, protein_dim: int = 320, num_layers: int = 3, fusion_mode: str = "additive"):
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
        
        # Protein projector
        self.protein_projector = nn.Linear(protein_dim, hidden_dim)
        
        # Auxiliary Head (predicts 5 molecular properties: MW, LogP, TPSA, RotBonds, Rings)
        self.aux_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, 5)
        )
        
        # Gated Modality Fusion
        self.fusion_gate = nn.Sequential(
            nn.Linear(hidden_dim * 2, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, 1),
            nn.Sigmoid()
        )
        
        # Local Atom-Residue Cross-Attention
        if self.fusion_mode == "cross_attention":
            self.cross_attn = LocalAtomResidueAttention(hidden_dim=hidden_dim, esm_dim=protein_dim)
        
        # Final prediction head
        self.affinity_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )

    def forward(self, x: torch.Tensor, pos: torch.Tensor, edge_index: torch.Tensor, protein_context: torch.Tensor, batch: torch.Tensor = None, pocket_mask: torch.Tensor = None) -> tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass.
        Returns:
            affinity: [batch_size] predicted affinity
            aux_properties: [batch_size, 5] predicted molecular properties for auxiliary loss
        """
        h = self.node_encoder(x)
        coords = pos.clone()
        
        # GNN propagation
        for layer in self.layers:
            h, coords = layer(h, coords, edge_index)
            
        if batch is None:
            batch = torch.zeros(h.size(0), dtype=torch.long, device=h.device)
            
        if self.fusion_mode == "cross_attention":
            h_inter = self.cross_attn(h, protein_context, batch, pocket_mask)
            fused = global_mean_pool(h_inter, batch)
            
            # Predict auxiliary properties from pooled ligand features
            ligand_rep = global_mean_pool(h, batch)
            aux_props = self.aux_head(ligand_rep)
        else:
            # Global pooling
            ligand_rep = global_mean_pool(h, batch) # [batch_size, hidden_dim]
            
            # Pool protein sequence representation robustly
            if len(protein_context.shape) == 2:
                if protein_context.size(0) == ligand_rep.size(0):
                    protein_rep = protein_context
                else:
                    protein_rep = protein_context.mean(dim=0, keepdim=True)
            elif len(protein_context.shape) == 3:
                protein_rep = protein_context.mean(dim=1)
            elif len(protein_context.shape) == 1:
                protein_rep = protein_context.unsqueeze(0)
            else:
                protein_rep = protein_context
                
            protein_proj = torch.nn.functional.gelu(self.protein_projector(protein_rep)) # [batch_size, hidden_dim]
            aux_props = self.aux_head(ligand_rep)
            
            if self.fusion_mode == "gated":
                fusion_input = torch.cat([ligand_rep, protein_proj], dim=-1)
                gate = self.fusion_gate(fusion_input)
                fused = gate * ligand_rep + (1 - gate) * protein_proj
            else:
                fused = ligand_rep + protein_proj
            
        # Predict affinity
        affinity = self.affinity_head(fused).squeeze(-1)
        
        return affinity, aux_props

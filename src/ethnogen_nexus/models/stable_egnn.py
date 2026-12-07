# src/ethnogen_nexus/models/stable_egnn.py
#
# StableEGNN v2 — Final Research Architecture
# Auxiliary head removed (confirmed unused in all training objectives, 2026-09-27 audit).
# Parameter count updated in FINAL_RESEARCH_MANIFEST.json after architecture freeze.
#
# ATOM FEATURE SCHEMA (9-dimensional, both modalities share the same input dim)
# ─────────────────────────────────────────────────────────────────────────────
# LIGAND ATOMS — get_atom_features() in experiments/pdbbind_loader.py → classifiers.py
#   [0] AtomicNum            float   element identity
#   [1] Degree               float   number of heavy-atom neighbours
#   [2] FormalCharge         float   ionic state
#   [3] TotalNumHs           float   implicit + explicit H count
#   [4] NumRadicalElectrons  float   radical state
#   [5] IsAromatic           0/1     aromaticity flag
#   [6] IsInRing             0/1     ring membership
#   [7] SP_hybridization     0/1     1 if sp, else 0
#   [8] SP2_hybridization    0/1     1 if sp2, else 0
#
# PROTEIN ATOMS — get_proxy_features() in experiments/pdbbind_loader.py
#   [0] atomic_number        float   C=6, N=7, O=8, S=16, unknown=6
#   [1] default_valence      float   C=3, N=3, O=2, S=2, unknown=4
#   [2] reserved_zero_a      0.0     always zero
#   [3] is_nitrogen          0/1     1 if N else 0
#   [4] reserved_zero_b      0.0     always zero
#   [5] reserved_zero_c      0.0     always zero
#   [6] reserved_zero_d      0.0     always zero
#   [7] is_unknown_element   0/1     1 if element not in {C,N,O,S}
#   [8] is_known_element     0/1     1 if element in {C,N,O,S}
#
# NOTE FOR PAPER: protein features are element-level proxy encodings only.
# They do not include per-residue context, secondary structure, or B-factors.
# ─────────────────────────────────────────────────────────────────────────────

import torch
import torch.nn as nn
from torch_geometric.nn import global_mean_pool


class StableEGNNLayer(nn.Module):
    """
    Stabilized E(n)-Equivariant Graph Neural Network Layer.

    Implements one message-passing step with:
      - GELU-activated message MLP operating on (h_i, h_j, ||x_i - x_j||^2)
      - Tanh-gated equivariant coordinate update
      - Residual node feature connection
    """

    def __init__(self, in_features: int, out_features: int):
        super().__init__()
        # Message MLP: concatenates sender, receiver, and squared distance
        self.message_mlp = nn.Sequential(
            nn.Linear(in_features * 2 + 1, out_features),
            nn.GELU(),
            nn.Linear(out_features, out_features),
            nn.GELU()
        )
        # Coordinate MLP: maps message to a bounded scalar shift coefficient
        self.coord_mlp = nn.Sequential(
            nn.Linear(out_features, out_features),
            nn.GELU(),
            nn.Linear(out_features, 1, bias=False),
            nn.Tanh()  # Bounded: prevents coordinate explosion
        )
        # Node update MLP with residual connection
        self.node_mlp = nn.Sequential(
            nn.Linear(in_features + out_features, out_features),
            nn.GELU(),
            nn.Linear(out_features, out_features)
        )

    def forward(
        self,
        h: torch.Tensor,
        coords: torch.Tensor,
        edge_index: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """
        Args:
            h:          Node features  [N, in_features]
            coords:     3D coordinates [N, 3]
            edge_index: Graph edges    [2, E]

        Returns:
            h_out:      Updated node features  [N, out_features]
            coords_out: Updated 3D coordinates [N, 3]
        """
        row, col = edge_index

        # 1. Squared coordinate distance (SE(3)-invariant radial)
        coord_diff = coords[row] - coords[col]
        radial = torch.sum(coord_diff ** 2, dim=-1, keepdim=True)

        # 2. Compute edge messages
        input_msg = torch.cat([h[row], h[col], radial], dim=-1)
        m_ij = self.message_mlp(input_msg)

        # 3. Equivariant coordinate update (Tanh-bounded)
        scale = self.coord_mlp(m_ij)
        coord_update = coord_diff * scale
        coords_out = coords.clone()
        coords_out.index_add_(0, row, coord_update)

        # 4. Aggregate messages at receiving nodes
        num_nodes = h.size(0)
        m_i = torch.zeros((num_nodes, m_ij.size(-1)), device=h.device, dtype=h.dtype)
        m_i.index_add_(0, row, m_ij)

        # 5. Node feature update with residual
        h_out = h + self.node_mlp(torch.cat([h, m_i], dim=-1))

        return h_out, coords_out


class DistanceMaskedAttention(nn.Module):
    """
    Distance-Masked Cross-Attention (5Å cutoff).

    Routes information from the protein pocket to ligand atoms strictly
    through physical contact points (Euclidean distance <= cutoff).
    This is the key architectural component supporting the locality hypothesis.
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

    def forward(
        self,
        h_lig: torch.Tensor,
        pos_lig: torch.Tensor,
        batch_lig: torch.Tensor,
        h_prot: torch.Tensor,
        pos_prot: torch.Tensor,
        batch_prot: torch.Tensor
    ) -> torch.Tensor:
        """
        Args:
            h_lig, pos_lig, batch_lig:   Ligand node features, coords, batch index
            h_prot, pos_prot, batch_prot: Protein pocket features, coords, batch index

        Returns:
            h_lig_out: Updated ligand features [N_lig, hidden_dim]
        """
        if batch_lig is None:
            batch_lig = torch.zeros(h_lig.size(0), dtype=torch.long, device=h_lig.device)
        if batch_prot is None:
            batch_prot = torch.zeros(h_prot.size(0), dtype=torch.long, device=h_prot.device)

        h_lig_out = h_lig.clone()

        for b in torch.unique(batch_lig):
            lig_mask = batch_lig == b
            prot_mask = batch_prot == b

            l_pos = pos_lig[lig_mask]
            p_pos = pos_prot[prot_mask]
            l_h = h_lig[lig_mask]
            p_h = h_prot[prot_mask]

            if len(p_pos) == 0 or len(l_pos) == 0:
                continue

            # Physical pairwise distances [N_lig, N_prot]
            dist = torch.sqrt(
                torch.sum((l_pos.unsqueeze(1) - p_pos.unsqueeze(0)) ** 2, dim=-1) + 1e-8
            )

            # Strict distance gate — only contacts within cutoff carry information
            mask = dist <= self.cutoff
            row, col = torch.where(mask)

            if len(row) > 0:
                d_edges = dist[row, col].unsqueeze(-1)
                messages = self.message_mlp(
                    torch.cat([l_h[row], p_h[col], d_edges], dim=-1)
                )

                aggr = torch.zeros_like(l_h)
                aggr.index_add_(0, row, messages)

                h_lig_out[lig_mask] = l_h + self.update_mlp(
                    torch.cat([l_h, aggr], dim=-1)
                )

        return h_lig_out


class StableEGNN(nn.Module):
    """
    StableEGNN v2 — Distance-Masked E(n)-Equivariant GNN for Protein–Ligand Affinity.

    Architecture:
        Ligand atoms (9-dim)
              ↓ node_encoder (Linear 9→hidden_dim)
              ↓ num_layers × StableEGNNLayer
              ↓ (updated ligand node features + coordinates)

        Protein pocket atoms (9-dim proxy)
              ↓ protein_node_encoder (Linear 9→hidden_dim)

        Cross-modal fusion:
              ↓ DistanceMaskedAttention (5Å cutoff)
                  ligand ← protein pocket [via physical contact only]

        Global pooling:
              ↓ global_mean_pool over ligand atoms

        Affinity head:
              ↓ Linear(hidden_dim → hidden_dim) → GELU
              ↓ Linear(hidden_dim → hidden_dim//2) → GELU
              ↓ Linear(hidden_dim//2 → 1)
              ↓ scalar pKd prediction

    Note: auxiliary head removed 2026-09-27. Architecture confirmed frozen before
    final training. Parameter count recorded in FINAL_RESEARCH_MANIFEST.json.
    """

    def __init__(
        self,
        node_dim: int = 9,
        hidden_dim: int = 64,
        num_layers: int = 3,
        cutoff: float = 5.0,
        protein_dim: int = 320,
        fusion_mode: str = "distance_masked",
    ):
        super().__init__()
        if fusion_mode != "distance_masked":
            raise ValueError("V1 fusion modes are deprecated. Use 'distance_masked'.")
        self.protein_dim = protein_dim
        self.fusion_mode = fusion_mode
        self.node_dim = node_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        self.cutoff = cutoff

        # Ligand atom encoder
        self.node_encoder = nn.Linear(node_dim, hidden_dim)

        # Ligand intramolecular EGNN layers
        self.layers = nn.ModuleList([
            StableEGNNLayer(hidden_dim, hidden_dim) for _ in range(num_layers)
        ])

        # Protein pocket atom encoder (same input dim as ligand)
        self.protein_node_encoder = nn.Linear(node_dim, hidden_dim)

        # Distance-masked cross-modal attention (protein → ligand, 5Å)
        self.cross_attn = DistanceMaskedAttention(hidden_dim=hidden_dim, cutoff=cutoff)

        # Affinity prediction head
        self.affinity_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.GELU(),
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.GELU(),
            nn.Linear(hidden_dim // 2, 1)
        )

    def load_state_dict(self, state_dict, strict: bool = True, assign: bool = False):
        """Load weights, silently dropping legacy ``aux_head.*`` keys (removed 2026-09-27)."""
        cleaned = {k: v for k, v in state_dict.items() if not k.startswith("aux_head.")}
        return super().load_state_dict(cleaned, strict=strict, assign=assign)

    def forward(
        self,
        x: torch.Tensor,
        pos: torch.Tensor,
        edge_index: torch.Tensor,
        x_protein: torch.Tensor,
        pos_protein: torch.Tensor,
        batch: torch.Tensor = None,
        protein_batch: torch.Tensor = None
    ) -> torch.Tensor:
        """
        Args:
            x:             Ligand atom features     [N_lig, 9]
            pos:           Ligand atom coordinates  [N_lig, 3]
            edge_index:    Ligand bond graph        [2, E]
            x_protein:     Protein atom features    [N_prot, 9]
            pos_protein:   Protein atom coordinates [N_prot, 3]
            batch:         Ligand batch index       [N_lig]
            protein_batch: Protein batch index      [N_prot]

        Returns:
            affinity:  Predicted pKd scalar(s)  [batch_size]
        """
        if batch is None:
            batch = torch.zeros(x.size(0), dtype=torch.long, device=x.device)
        if protein_batch is None:
            protein_batch = torch.zeros(x_protein.size(0), dtype=torch.long, device=x_protein.device)

        # 1. Encode and propagate ligand intramolecular features
        h_lig = self.node_encoder(x)
        coords_lig = pos.clone()
        for layer in self.layers:
            h_lig, coords_lig = layer(h_lig, coords_lig, edge_index)

        # 2. Encode protein pocket
        h_prot = self.protein_node_encoder(x_protein)

        # 3. Distance-masked protein→ligand cross-attention (5Å physical contacts only)
        h_lig = self.cross_attn(h_lig, coords_lig, batch, h_prot, pos_protein, protein_batch)

        # 4. Global mean pooling over ligand atoms → molecular representation
        ligand_rep = global_mean_pool(h_lig, batch)  # [batch_size, hidden_dim]

        # 5. Predict binding affinity
        affinity = self.affinity_head(ligand_rep).squeeze(-1)  # [batch_size]

        return affinity

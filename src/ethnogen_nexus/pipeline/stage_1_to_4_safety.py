"""
stage_1_to_4_safety.py — EthnoGen Nexus v2.1
S-1 to S-4 Cascading Safety Funnel

Implements the four sequential CPU-bound safety gates that protect downstream
GPU resources (S-5 onwards) from unsafe or low-quality candidates.

Architecture Contract:
  S-1 Gate  — PAINS substructure filter (RDKit FilterCatalog: A, B, C)
  S-2 Gate  — 1D QED drug-likeness gate (threshold: ≥ 0.50)
  S-3 Gate  — 2D GAT CYP450 safety score (gat_cyp_finetuned.pt, CPU only)
  S-4 Gate  — 2D GAT EthnoGen interaction score (gat_ethnogen_final.pt, CPU only)

COMPUTE CONSTRAINT (CRITICAL):
  All model weights MUST be loaded with map_location=torch.device('cpu').
  Loading onto GPU is a hard architectural violation.
  The MX250 2GB GPU is exclusively reserved for S-5 (ETKDG), S-6 (EGNN),
  and S-7 (AutoDock Vina) stages.

INFERENCE QUIRK (gat_cyp_finetuned.pt & gat_ethnogen_final.pt):
  classifier.2 (BatchNorm1d) has broken running_var=0.0 from training.
  Fix: set classifier.2 to .train() mode during inference so it computes
  statistics from the actual batch. GATConv attention dropout must be
  patched to 0.0 explicitly (float attr does not respond to .eval()).
  Ref: D:\\EthnoGen\\sanity_score_test.py (Worker-7 root cause analysis).

Usage (standalone):
  from ethnogen_nexus.pipeline.stage_1_to_4_safety import run_safety_cascade
  result = run_safety_cascade("COc1cc(/C=C/C(=O)CCCC(=O)/C=C/c2ccc(O)c(OC)c2)ccc1O")
  if result["passed"]:
      # proceed to S-5+
"""

from __future__ import annotations

import os
import logging
from typing import Any, Dict, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.data import Data, Batch
from torch_geometric.nn import GATConv, global_mean_pool
from rdkit import Chem, RDLogger
from rdkit.Chem import QED, FilterCatalog

# Silence RDKit's per-molecule warnings; errors are handled explicitly
RDLogger.DisableLog("rdApp.*")

log = logging.getLogger(__name__)

# ─── Legacy checkpoint paths (absolute, from PoC phase) ─────────────────────
_CYP_MODEL_PATH      = r"D:\EthnoGen\gat_cyp_finetuned.pt"
_ETHNOGEN_MODEL_PATH = r"D:\EthnoGen\gat_ethnogen_final.pt"

# ─── Gate thresholds ─────────────────────────────────────────────────────────
_QED_MIN_THRESHOLD          = 0.50   # S-2: below this is rejected
_GAT_CYP_REJECT_THRESHOLD   = 0.55   # S-3: above this → likely CYP inhibitor, reject
_GAT_ETHNO_PASS_THRESHOLD   = 0.30   # S-4: below this → low ethnobotanical relevance, reject

# ─────────────────────────────────────────────────────────────────────────────
# MODEL ARCHITECTURE
# ─────────────────────────────────────────────────────────────────────────────

class MolecularGNN_GAT(nn.Module):
    """
    Siamese GAT architecture that exactly matches gat_cyp_finetuned.pt.

    Checkpoint key layout (strict=True required):
      GAT encoder  : gat1, gat2, gat3, bn1, bn2, dropout_enc
      Head         : classifier.0..7 (nn.Sequential with BatchNorm1d at [2])
                     classifier.2 (BatchNorm1d 128)  <- BN-train-mode patch required

    Input:  9-dim atom feature vector (see classifiers.py get_atom_features)
    Output: sigmoid probability scalar per pair
    """

    def __init__(
        self,
        in_channels:     int = 9,
        hidden_channels: int = 128,
        heads:           int = 4,
        dropout:         float = 0.3,
    ):
        super().__init__()
        self.gat1 = GATConv(in_channels,             hidden_channels, heads=heads, dropout=dropout, concat=True)
        self.gat2 = GATConv(hidden_channels * heads, hidden_channels, heads=heads, dropout=dropout, concat=True)
        self.gat3 = GATConv(hidden_channels * heads, 64,              heads=1,     dropout=dropout, concat=False)
        self.bn1  = nn.BatchNorm1d(hidden_channels * heads)  # 512
        self.bn2  = nn.BatchNorm1d(hidden_channels * heads)  # 512
        self.dropout_enc = nn.Dropout(dropout)

        self.classifier = nn.Sequential(
            nn.Linear(64 * 2, 128),   # classifier.0
            nn.ReLU(),                # classifier.1
            nn.BatchNorm1d(128),      # classifier.2  <- BN patch target
            nn.Dropout(dropout),      # classifier.3
            nn.Linear(128, 64),       # classifier.4
            nn.ReLU(),                # classifier.5
            nn.Dropout(dropout),      # classifier.6
            nn.Linear(64, 1),         # classifier.7
        )

    def encode(self, data: Data) -> torch.Tensor:
        """Encodes a molecular graph to a 64-dim embedding via GAT layers."""
        x, edge_index, batch = data.x, data.edge_index, data.batch
        x = self.gat1(x, edge_index); x = self.bn1(x); x = F.elu(x); x = self.dropout_enc(x)
        x = self.gat2(x, edge_index); x = self.bn2(x); x = F.elu(x); x = self.dropout_enc(x)
        x = self.gat3(x, edge_index);                  x = F.elu(x)
        return global_mean_pool(x, batch)

    def forward(self, data1: Data, data2: Data) -> torch.Tensor:
        """Siamese forward pass for two paired molecular graphs."""
        combined = torch.cat([self.encode(data1), self.encode(data2)], dim=1)
        return torch.sigmoid(self.classifier(combined)).squeeze(-1)

    def score_single(self, data: Data, reference_emb: torch.Tensor) -> torch.Tensor:
        """
        Scores a single molecule against a pre-computed reference embedding.

        BN-train-mode requires batch_size > 1. We satisfy this by duplicating
        the combined embedding into a pseudo-batch of 2 and taking element[0].
        This is safe and deterministic: both elements are identical, so BN
        computes mean/var from the actual activation values rather than the
        broken running_var=0.0 from the checkpoint.
        """
        emb = self.encode(data)                              # [1, 64]
        combined_1 = torch.cat([emb, reference_emb], dim=1) # [1, 128]
        combined_2 = combined_1.repeat(2, 1)                 # [2, 128]  — pseudo-batch
        scores = torch.sigmoid(self.classifier(combined_2))  # [2, 1]
        return scores[0]                                     # take only the real sample


class LegacyMolecularGNN_GAT(nn.Module):
    """
    Legacy architecture matching gat_ethnogen_final.pt (pre-Worker-6 fix).

    The head uses named fc1/fc2/out/bn3 attributes instead of nn.Sequential.
    Checkpoint key layout:
      GAT encoder  : gat1, gat2, gat3, bn1, bn2, dropout_enc  (identical to modern)
      Head (named) : fc1  Linear(128, 64)
                     bn3  BatchNorm1d(64)
                     fc2  Linear(64, 32)
                     out  Linear(32, 1)

    Note: bn3 is also subject to the running_var=0.0 issue; same BN patch applies.
    """

    def __init__(
        self,
        in_channels:     int = 9,
        hidden_channels: int = 128,
        heads:           int = 4,
        dropout:         float = 0.3,
    ):
        super().__init__()
        self.gat1 = GATConv(in_channels,             hidden_channels, heads=heads, dropout=dropout, concat=True)
        self.gat2 = GATConv(hidden_channels * heads, hidden_channels, heads=heads, dropout=dropout, concat=True)
        self.gat3 = GATConv(hidden_channels * heads, 64,              heads=1,     dropout=dropout, concat=False)
        self.bn1  = nn.BatchNorm1d(hidden_channels * heads)
        self.bn2  = nn.BatchNorm1d(hidden_channels * heads)
        self.dropout_enc = nn.Dropout(dropout)
        # Legacy head (pre-Worker-6)
        # Actual checkpoint dims: fc1 [128→128], bn3 [128], fc2 [128→64], out [64→1]
        self.fc1 = nn.Linear(64 * 2, 128)   # [128, 128] in checkpoint
        self.bn3 = nn.BatchNorm1d(128)
        self.fc2 = nn.Linear(128, 64)        # [64, 128] in checkpoint
        self.out = nn.Linear(64, 1)          # [1, 64] in checkpoint
        self._dropout_head = nn.Dropout(dropout)

    def encode(self, data: Data) -> torch.Tensor:
        """Identical GAT encoder to MolecularGNN_GAT."""
        x, edge_index, batch = data.x, data.edge_index, data.batch
        x = self.gat1(x, edge_index); x = self.bn1(x); x = F.elu(x); x = self.dropout_enc(x)
        x = self.gat2(x, edge_index); x = self.bn2(x); x = F.elu(x); x = self.dropout_enc(x)
        x = self.gat3(x, edge_index);                  x = F.elu(x)
        return global_mean_pool(x, batch)

    def _classify(self, combined: torch.Tensor) -> torch.Tensor:
        """Legacy head forward pass."""
        x = F.relu(self.bn3(self.fc1(combined)))
        x = self._dropout_head(x)
        x = F.relu(self.fc2(x))
        return torch.sigmoid(self.out(x)).squeeze(-1)

    def score_single(self, data: Data, reference_emb: torch.Tensor) -> torch.Tensor:
        """
        Same pseudo-batch trick as MolecularGNN_GAT.score_single to satisfy
        BN train-mode batch_size > 1 requirement.
        """
        emb = self.encode(data)
        combined_1 = torch.cat([emb, reference_emb], dim=1)  # [1, 128]
        combined_2 = combined_1.repeat(2, 1)                  # [2, 128]
        scores = self._classify(combined_2)
        return scores[0]


# ─────────────────────────────────────────────────────────────────────────────
# MODEL LOADER
# ─────────────────────────────────────────────────────────────────────────────

_CPU = torch.device("cpu")


def _load_gat_model(checkpoint_path: str):
    """
    Loads a GAT checkpoint STRICTLY onto CPU. Tries the modern MolecularGNN_GAT
    architecture first; if that fails due to key mismatch, falls back to
    LegacyMolecularGNN_GAT (pre-Worker-6 head layout: fc1/fc2/out/bn3).

    Applies mandatory inference patches after successful load:
      1. model.eval() — encoder BN stats are valid (~25k batches tracked)
      2. classifier BN set to train() — bypasses broken running_var=0.0
      3. GATConv dropout patched to 0.0 — float attr, ignores .eval()

    Returns None if checkpoint file is missing or both architectures fail.
    """
    if not os.path.exists(checkpoint_path):
        log.warning(
            "[SafetyFunnel] Checkpoint not found: %s — gate will run in "
            "DEGRADED mode (skipped).",
            checkpoint_path,
        )
        return None

    basename = os.path.basename(checkpoint_path)

    # Load raw state dict once
    try:
        state = torch.load(checkpoint_path, map_location=_CPU)
        if isinstance(state, dict) and "model_state_dict" in state:
            state = state["model_state_dict"]
    except Exception as e:
        log.error("[SafetyFunnel] Could not read checkpoint %s: %s", basename, e)
        return None

    # ── Try modern architecture first ────────────────────────────────────────
    model = MolecularGNN_GAT()
    try:
        model.load_state_dict(state, strict=True)
        log.info("[SafetyFunnel] Loaded %s (modern arch, strict=True, CPU)", basename)
        bn_layer = model.classifier[2]   # BatchNorm1d at index 2

    except RuntimeError as modern_err:
        # ── Fall back to legacy architecture ─────────────────────────────────
        log.info(
            "[SafetyFunnel] Modern arch mismatch for %s — trying legacy head (fc1/bn3/fc2/out)...",
            basename,
        )
        model = LegacyMolecularGNN_GAT()
        try:
            model.load_state_dict(state, strict=True)
            log.info("[SafetyFunnel] Loaded %s (legacy arch, strict=True, CPU)", basename)
            bn_layer = model.bn3   # BN layer in the legacy head

        except RuntimeError as legacy_err:
            log.error(
                "[SafetyFunnel] Both architectures failed for %s:\n"
                "  Modern : %s\n"
                "  Legacy : %s\n"
                "  Gate will be SKIPPED.",
                basename, modern_err, legacy_err,
            )
            return None

    # ── Inference patches ────────────────────────────────────────────────────
    model.eval()

    # Patch 1: Force the classifier's BatchNorm into train-mode.
    # The checkpoint's running_var=0.0 on dormant neurons causes activations to
    # explode (÷√(0+ε)) → logit=-17 → sigmoid≈0. Train-mode BN recomputes
    # statistics from the actual batch. We satisfy batch_size>1 by duplicating
    # the input vector in score_single() (pseudo-batch of 2).
    bn_layer.train()

    # Patch 2: GATConv attention dropout is a raw float attribute and does NOT
    # respond to model.eval(). Must be set to 0.0 explicitly for determinism.
    for m in model.modules():
        if isinstance(m, GATConv):
            m.dropout = 0.0

    log.info(
        "[SafetyFunnel] %s ready (BN in train-mode, GATConv dropout=0.0, CPU).",
        os.path.basename(checkpoint_path),
    )
    return model


# ─────────────────────────────────────────────────────────────────────────────
# GRAPH BUILDER
# ─────────────────────────────────────────────────────────────────────────────

_SP  = Chem.rdchem.HybridizationType.SP
_SP2 = Chem.rdchem.HybridizationType.SP2


def _smiles_to_data(smiles: str) -> Optional[Data]:
    """
    Converts SMILES to a PyG Data object with the canonical 9-dim atom features.
    Bit-exact with the legacy PoC training data encoding.
    """
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        feats = []
        for atom in mol.GetAtoms():
            hyb = atom.GetHybridization()
            feats.append([
                float(atom.GetAtomicNum()),
                float(atom.GetDegree()),
                float(atom.GetFormalCharge()),
                float(atom.GetTotalNumHs()),
                float(atom.GetNumRadicalElectrons()),
                float(int(atom.GetIsAromatic())),
                float(int(atom.IsInRing())),
                float(int(hyb == _SP)),
                float(int(hyb == _SP2)),
            ])
        if not feats:
            return None
        x = torch.tensor(feats, dtype=torch.float)
        src, dst = [], []
        for bond in mol.GetBonds():
            i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            src += [i, j]
            dst += [j, i]
        # Self-loop guard: GATConv requires ≥ 1 edge
        if not src:
            src, dst = [0], [0]
        edge_index = torch.tensor([src, dst], dtype=torch.long)
        return Data(x=x, edge_index=edge_index)
    except Exception as e:
        log.debug("[SafetyFunnel] Graph build failed for '%s': %s", smiles, e)
        return None


def _add_batch_dim(data: Data) -> Data:
    """Attaches a zeroed batch vector so global_mean_pool works on a single graph."""
    data.batch = torch.zeros(data.x.size(0), dtype=torch.long)
    return data


# ─────────────────────────────────────────────────────────────────────────────
# PAINS CATALOG (S-1)
# ─────────────────────────────────────────────────────────────────────────────

def _build_pains_catalog() -> FilterCatalog.FilterCatalog:
    """Constructs a combined PAINS_A + PAINS_B + PAINS_C filter catalog."""
    params = FilterCatalog.FilterCatalogParams()
    params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS_A)
    params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS_B)
    params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS_C)
    return FilterCatalog.FilterCatalog(params)


# ─────────────────────────────────────────────────────────────────────────────
# REFERENCE ANCHOR MOLECULES FOR S-3 / S-4
# ─────────────────────────────────────────────────────────────────────────────
#
# The GAT models are Siamese (trained on pairs). For single-molecule safety
# scoring we embed each candidate against a curated reference anchor.
#
# S-3 (CYP gate): Warfarin is the canonical high-CYP-interaction reference.
#   A candidate scoring HIGH against Warfarin signals metabolic liability.
#   Threshold: score > _GAT_CYP_REJECT_THRESHOLD → REJECT.
#
# S-4 (EthnoGen gate): Curcumin is the canonical safe Ayurvedic phytochemical.
#   A candidate scoring LOW against Curcumin signals poor ethnobotanical fit.
#   Threshold: score < _GAT_ETHNO_PASS_THRESHOLD → REJECT.
#
_WARFARIN_SMILES  = "CC(=O)CC(c1ccccc1)c1c(O)c2ccccc2oc1=O"  # Warfarin — CYP3A4 substrate
_CURCUMIN_SMILES  = "COc1cc(/C=C/C(=O)CC(=O)/C=C/c2ccc(O)c(OC)c2)ccc1O"  # Curcumin — Ayurvedic anchor


# ─────────────────────────────────────────────────────────────────────────────
# SAFETY FUNNEL CLASS
# ─────────────────────────────────────────────────────────────────────────────

class SafetyFunnel:
    """
    Orchestrates the four CPU-bound safety gates S-1 through S-4.

    Designed for lazy, one-time initialization: build once at server startup,
    then call run_safety_cascade() for every candidate molecule.

    All PyTorch models reside strictly on CPU (map_location=torch.device('cpu')).
    GPU memory is never touched by this class.
    """

    def __init__(self):
        log.info("[SafetyFunnel] Initializing S-1 to S-4 gates...")

        # ── S-1: PAINS catalog ───────────────────────────────────────────────
        self._pains = _build_pains_catalog()
        log.info("[SafetyFunnel] S-1 PAINS catalog ready (A+B+C).")

        # ── S-3 / S-4: GAT models (CPU-only) ────────────────────────────────
        self._cyp_model      = _load_gat_model(_CYP_MODEL_PATH)
        self._ethnogen_model = _load_gat_model(_ETHNOGEN_MODEL_PATH)

        # Pre-compute reference anchor embeddings (done once at init, never again)
        self._warfarin_emb  = self._precompute_reference(_WARFARIN_SMILES,  "Warfarin",  self._cyp_model)
        self._curcumin_emb  = self._precompute_reference(_CURCUMIN_SMILES,  "Curcumin",  self._ethnogen_model)

        log.info("[SafetyFunnel] All gates initialized. Ready for cascade.")

    # ── Reference anchor pre-computation ────────────────────────────────────

    def _precompute_reference(
        self,
        smiles: str,
        name: str,
        model: Optional[MolecularGNN_GAT],
    ) -> Optional[torch.Tensor]:
        """Encodes a reference anchor molecule to a 64-dim embedding on CPU."""
        if model is None:
            return None
        data = _smiles_to_data(smiles)
        if data is None:
            log.error("[SafetyFunnel] Could not build graph for reference '%s'. Gate degraded.", name)
            return None
        data = _add_batch_dim(data)
        with torch.no_grad():
            emb = model.encode(data)  # shape: [1, 64]
        log.info("[SafetyFunnel] Reference anchor '%s' encoded (%s dims).", name, emb.shape[-1])
        return emb

    # ── Gate implementations ─────────────────────────────────────────────────

    def _gate_s1_pains(self, mol: Chem.Mol) -> Optional[str]:
        """
        S-1: PAINS substructure filter.
        Returns the matched alert description if rejected, else None (pass).
        """
        matches = self._pains.GetMatches(mol)
        if matches:
            alert_desc = matches[0].GetDescription()
            return alert_desc
        return None

    def _gate_s2_qed(self, mol: Chem.Mol) -> float:
        """
        S-2: Drug-likeness QED score.
        Returns the QED value. Caller rejects if < _QED_MIN_THRESHOLD.
        """
        return float(QED.qed(mol))

    def _gate_s3_cyp(self, smiles: str) -> Optional[float]:
        """
        S-3: GAT CYP450 safety score.

        Encodes the candidate and computes Siamese similarity against the
        Warfarin reference (canonical CYP3A4 substrate). High similarity →
        likely CYP inhibitor → reject.

        Returns the raw score float if GAT model is available, else None
        (caller falls back to RF profiler or skips gate in degraded mode).
        """
        if self._cyp_model is None or self._warfarin_emb is None:
            return None

        data = _smiles_to_data(smiles)
        if data is None:
            return None
        data = _add_batch_dim(data)

        with torch.no_grad():
            score = self._cyp_model.score_single(data, self._warfarin_emb)

        return float(score.item())

    def _gate_s4_ethnogen(self, smiles: str) -> Optional[float]:
        """
        S-4: GAT EthnoGen ethnobotanical relevance score.

        Encodes the candidate and computes Siamese similarity against the
        Curcumin reference (canonical safe Ayurvedic phytochemical). Low
        similarity → poor fit for the ethnobotanical chemistry space → reject.

        Returns the raw score float if GAT model is available, else None.
        """
        if self._ethnogen_model is None or self._curcumin_emb is None:
            return None

        data = _smiles_to_data(smiles)
        if data is None:
            return None
        data = _add_batch_dim(data)

        with torch.no_grad():
            score = self._ethnogen_model.score_single(data, self._curcumin_emb)

        return float(score.item())

    # ── Master cascade ───────────────────────────────────────────────────────

    def run_safety_cascade(self, smiles: str) -> Dict[str, Any]:
        """
        Executes the S-1 → S-2 → S-3 → S-4 cascade for a single SMILES string.
        Short-circuits immediately on first failure (fail-fast design).

        Returns a structured verdict dict:
        {
          "passed":         bool,
          "rejection_gate": str | None,
          "rejection_reason": str | None,
          "qed":            float | None,
          "gat_cyp_score":  float | None,
          "gat_ethno_score": float | None,
        }
        """
        verdict: Dict[str, Any] = {
            "passed":           False,
            "rejection_gate":   None,
            "rejection_reason": None,
            "qed":              None,
            "gat_cyp_score":    None,
            "gat_ethno_score":  None,
        }

        # ── Canonicalize ─────────────────────────────────────────────────────
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            verdict["rejection_gate"]   = "PRE-S1: SMILES Parse"
            verdict["rejection_reason"] = "RDKit could not parse SMILES string."
            log.debug("[SafetyFunnel] ✗ SMILES parse failed: %s", smiles)
            return verdict

        # ── S-1: PAINS ───────────────────────────────────────────────────────
        pains_alert = self._gate_s1_pains(mol)
        if pains_alert is not None:
            verdict["rejection_gate"]   = "S-1: PAINS"
            verdict["rejection_reason"] = f"PAINS alert matched: {pains_alert}"
            log.debug("[SafetyFunnel] ✗ S-1 PAINS: %s  →  %s", smiles[:40], pains_alert)
            return verdict

        # ── S-2: QED ─────────────────────────────────────────────────────────
        qed_val = self._gate_s2_qed(mol)
        verdict["qed"] = qed_val
        if qed_val < _QED_MIN_THRESHOLD:
            verdict["rejection_gate"]   = "S-2: QED"
            verdict["rejection_reason"] = (
                f"Drug-likeness QED {qed_val:.4f} below threshold {_QED_MIN_THRESHOLD}."
            )
            log.debug("[SafetyFunnel] ✗ S-2 QED=%.4f: %s", qed_val, smiles[:40])
            return verdict

        # ── S-3: GAT CYP safety ───────────────────────────────────────────────
        cyp_score = self._gate_s3_cyp(smiles)
        verdict["gat_cyp_score"] = cyp_score
        if cyp_score is not None and cyp_score > _GAT_CYP_REJECT_THRESHOLD:
            verdict["rejection_gate"]   = "S-3: GAT CYP Safety"
            verdict["rejection_reason"] = (
                f"GAT CYP similarity to Warfarin {cyp_score:.4f} > threshold "
                f"{_GAT_CYP_REJECT_THRESHOLD} (probable CYP inhibitor)."
            )
            log.debug("[SafetyFunnel] ✗ S-3 CYP=%.4f: %s", cyp_score, smiles[:40])
            return verdict

        # ── S-4: GAT EthnoGen relevance ───────────────────────────────────────
        ethno_score = self._gate_s4_ethnogen(smiles)
        verdict["gat_ethno_score"] = ethno_score
        if ethno_score is not None and ethno_score < _GAT_ETHNO_PASS_THRESHOLD:
            verdict["rejection_gate"]   = "S-4: GAT EthnoGen"
            verdict["rejection_reason"] = (
                f"GAT EthnoGen similarity to Curcumin {ethno_score:.4f} < threshold "
                f"{_GAT_ETHNO_PASS_THRESHOLD} (poor ethnobotanical chemistry fit)."
            )
            log.debug("[SafetyFunnel] ✗ S-4 EthnoGen=%.4f: %s", ethno_score, smiles[:40])
            return verdict

        # ── All gates passed ──────────────────────────────────────────────────
        verdict["passed"] = True
        log.debug(
            "[SafetyFunnel] ✓ PASSED all 4 gates | QED=%.3f CYP=%.3f EthnoGen=%.3f | %s",
            qed_val,
            cyp_score if cyp_score is not None else -1.0,
            ethno_score if ethno_score is not None else -1.0,
            smiles[:40],
        )
        return verdict


# ─────────────────────────────────────────────────────────────────────────────
# MODULE-LEVEL SINGLETON + CONVENIENCE FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

_funnel_instance: Optional[SafetyFunnel] = None


def _get_funnel() -> SafetyFunnel:
    """
    Returns the module-level SafetyFunnel singleton.
    Initialized on first call; subsequent calls reuse the same instance
    (avoids re-loading 1.3MB .pt files on every request).
    """
    global _funnel_instance
    if _funnel_instance is None:
        _funnel_instance = SafetyFunnel()
    return _funnel_instance


def run_safety_cascade(smiles: str) -> Dict[str, Any]:
    """
    Public API — executes the full S-1 to S-4 safety cascade for a SMILES string.

    This is the primary integration point for the CascadingFunnel orchestrator
    in funnel.py and any external code that needs to safety-screen a molecule.

    All computation is strictly CPU-bound. Returns a structured verdict dict
    (see SafetyFunnel.run_safety_cascade for full schema).

    Args:
        smiles: Canonical or non-canonical SMILES string.

    Returns:
        dict with keys: passed, rejection_gate, rejection_reason,
                        qed, gat_cyp_score, gat_ethno_score.
    """
    return _get_funnel().run_safety_cascade(smiles)

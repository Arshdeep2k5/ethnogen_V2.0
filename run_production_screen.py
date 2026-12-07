"""
run_production_screen.py
========================
EthnoGen Nexus v2.1 — Mass Production Virtual Screening
Target : SARS-CoV-2 Main Protease (6LU7)
Seeds  : 20 diverse Ayurvedic phytochemicals from ayur_phytochemical_inventory.json
Goal   : Generate 1,000 de novo candidates → cascade S-1..S-8 → commit hits to DB

Usage (from workspace root):
    python run_production_screen.py

Architecture Contract:
  - S-1..S-4.5  : CPU-bound safety cascade (PAINS, QED, hERG/CYP GAT, Serotonin, ESOL)
  - S-5          : RDKit ETKDG pocket-constrained 3D conformer (CPU)
  - S-6          : EGNN pKd prediction  (GPU if available, CPU fallback)
  - S-7          : AutoDock Vina        (bin/vina.exe, ΔG ≤ -8.0 kcal/mol)
  - S-8          : Forward Virtual Synthesis (≤ 3 steps)
  - DB           : SQLite WAL discovery_ledger + synergy_pairs
"""

from __future__ import annotations

import os
import sys
import json
import time
import shutil
import random
import argparse
import datetime
import textwrap
from typing import Dict, List, Optional, Tuple, Any

# ── stdout UTF-8 on Windows ──────────────────────────────────────────────────
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ── Workspace root on sys.path ────────────────────────────────────────────────
WORKSPACE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR   = os.path.join(WORKSPACE, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from ethnogen_nexus.core.config import AYUR_SEEDS_PATH, COCONUT_SEEDS_PATH, DB_PATH as CONFIG_DB_PATH, resolve_target_pdb

# ── Config constants ──────────────────────────────────────────────────────────
# Variables resolved via argparse later
TARGET_PDB_PATH   = ""
TARGET_PDB_ID     = ""
TARGET_NAME       = ""
SEED_INVENTORY    = ""
DB_PATH           = str(CONFIG_DB_PATH)
VINA_BINARY       = os.path.join(WORKSPACE, "bin", "vina.exe")
MODELS_CACHE      = os.path.join(WORKSPACE, "models_cache")

N_SEEDS           = 10          # Default quick 10-seed run
N_PER_SEED        = 1           # 1 candidate per seed for quick run
N_TOTAL           = N_SEEDS * N_PER_SEED

PKD_THRESHOLD     = 7.0         # S-6 gate: pKd ≥ 7.0
VINA_THRESHOLD    = -8.0        # S-7 gate: ΔG ≤ -8.0 kcal/mol
QED_THRESHOLD     = 0.50        # S-2 gate
ESOL_THRESHOLD    = -5.0        # S-4.5 gate: logS ≥ -5.0
ALLOW_MOCK_VINA   = False
SYNERGY_ADJUVANTS = {
    "Piperine":                    "C1CCN(C(=O)/C=C/C=C/C2=CC3=C(C=C2)OCO3)CC1",
    "Quercetin":                   "C1=CC(=C(C=C1C2=C(C(=O)C3=C(C=C(C=C3O2)O)O)O)O)O",
    "Bergamottin":                 "CC(=CCCC(=CCOC1=C2C=CC(=O)OC2=CC3=C1C=CO3)C)C",
    "Curcumin":                    "COC1=C(C=CC(=C1)/C=C/C(=O)CC(=O)/C=C/C2=CC(=C(C=C2)O)OC)O",
    "EGCG":                        "C1C(C(OC2=CC(=CC(=C12)O)O)C3=CC(=C(C(=C3)O)O)O)OC(=O)C4=CC(=C(C(=C4)O)O)O",
    "Resveratrol":                 "C1=CC(=CC=C1/C=C/C2=CC(=CC(=C2)O)O)O",
    "Naringenin":                  "C1C(OC2=CC(=CC(=C2C1=O)O)O)C3=CC=C(C=C3)O",
    "6',7'-Dihydroxybergamottin":  "CC(C)(O)C(O)CCC(=CCOC1=C2C=CC(=O)OC2=CC3=C1C=CO3)C",
    "Ellagic acid":                "C1=C2C3=C(C(=C1O)O)OC(=O)C4=CC(=C(C(=C43)OC2=O)O)O",
    "Apigenin":                    "C1=CC(=CC=C1C2=CC(=O)C3=C(C=C(C=C3O2)O)O)O",
    "Luteolin":                    "C1=CC(=C(C=C1C2=CC(=O)C3=C(C=C(C=C3O2)O)O)O)O",
}

# ── Pretty-print helpers ──────────────────────────────────────────────────────
_W = 76
_BOLD  = "\033[1m"
_GREEN = "\033[92m"
_YELLOW= "\033[93m"
_RED   = "\033[91m"
_CYAN  = "\033[96m"
_RESET = "\033[0m"

def _rule(char: str = "-") -> None:
    print(char * _W)

def _header(title: str) -> None:
    _rule("=")
    print(f"  {_BOLD}{title}{_RESET}")
    _rule("=")

def _section(title: str) -> None:
    print(f"\n{_CYAN}{_BOLD}>>> {title}{_RESET}")
    _rule("-")


# =============================================================================
# STEP 1 — Load the Ayurvedic seed inventory
# =============================================================================

def load_seeds(path: str) -> List[Dict[str, str]]:
    """Loads ayur_phytochemical_inventory.json and returns the full list."""
    if not os.path.exists(path):
        print(f"{_RED}[FATAL] Seed inventory not found: {path}{_RESET}", file=sys.stderr)
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print(f"  Loaded {len(data)} verified Ayurvedic seed records.")
    return data


def sample_diverse_seeds(
    seeds: List[Dict[str, str]],
    n: int = N_SEEDS,
    rng_seed: int = 42,
) -> List[Dict[str, str]]:
    """
    Selects `n` seeds ensuring maximum genera diversity.
    Extracts the genus token from `botanical_precursor` (first word of the
    parenthetical binomial, e.g. 'Zingiber officinale' → 'Zingiber'),
    groups seeds by genus, then round-robins across genera until n seeds are
    chosen.  Falls back to random sampling if there are fewer than n genera.
    """
    from rdkit import Chem

    random.seed(rng_seed)

    # Build genus → seeds mapping; skip seeds with unparseable SMILES
    genus_map: Dict[str, List[Dict]] = {}
    for s in seeds:
        smiles = s.get("canonical_smiles", "")
        if not smiles or Chem.MolFromSmiles(smiles) is None:
            continue
        # Parse genus from botanical_precursor, e.g. "Zingiber officinale (Ginger)"
        bp = s.get("botanical_precursor", "")
        # Extract first binomial in string (may contain multiple species)
        tokens = bp.split()
        genus = tokens[0] if tokens else "Unknown"
        genus_map.setdefault(genus, []).append(s)

    print(f"  Distinct genera available: {len(genus_map)}")

    # Round-robin across genera
    selected: List[Dict] = []
    genera_order = sorted(genus_map.keys())
    random.shuffle(genera_order)
    gen_iters = {g: iter(random.sample(v, len(v))) for g, v in genus_map.items()}

    while len(selected) < n:
        progress = False
        for genus in genera_order:
            if len(selected) >= n:
                break
            it = gen_iters.get(genus)
            if it is None:
                continue
            try:
                seed = next(it)
                selected.append(seed)
                progress = True
            except StopIteration:
                gen_iters.pop(genus, None)
        if not progress:
            break   # exhausted all genera

    if len(selected) < n:
        # Fill remaining from unused records
        used_smiles = {s["canonical_smiles"] for s in selected}
        pool = [s for s in seeds if s.get("canonical_smiles") not in used_smiles
                and Chem.MolFromSmiles(s.get("canonical_smiles", "") or "") is not None]
        random.shuffle(pool)
        selected.extend(pool[:n - len(selected)])

    return selected[:n]


# =============================================================================
# STEP 2 — Initialize pipeline components
# =============================================================================

def init_pipeline():
    """
    Imports and initialises all pipeline components once. Returns a dict of
    singletons used throughout the screen run to avoid repeated cold-starts.
    """
    _section("Initialising Pipeline Components")

    # Safety funnel (S-1..S-4 GAT cascade — strictly CPU)
    print("  [S-1..S-4] Loading SafetyFunnel (PAINS + GAT CPU models)...")
    from ethnogen_nexus.pipeline.stage_1_to_4_safety import SafetyFunnel, run_safety_cascade
    safety_funnel = SafetyFunnel()          # singleton; lazy-loads .pt once
    print("  [S-1..S-4] SafetyFunnel ready.")

    # Legacy safety classifiers (hERG / CYP / Serotonin) used in run_discovery logic
    from ethnogen_nexus.models.classifiers import HergClassifier, CypClassifier, SerotoninFilter
    print("  [S-3]      Loading legacy hERG / CYP / Serotonin classifiers...")
    herg_clf   = HergClassifier()
    cyp_clf    = CypClassifier()
    sero_clf   = SerotoninFilter()
    print("  [S-3]      Classifiers ready.")

    # PhytoFormer generator (S-0)
    print("  [S-0]      Initialising PhytoFormer generator...")
    from ethnogen_nexus.models.phytoformer import PhytoFormer
    phytoformer = PhytoFormer()
    weights = os.path.join(MODELS_CACHE, "phytoformer.pt")
    if os.path.exists(weights):
        phytoformer.load_weights(weights)
        print(f"  [S-0]      PhytoFormer weights loaded from {weights}.")
    else:
        print(f"  [S-0]      No weights found at {weights} — dev/bioisosteric fallback active.")

    # Target ingestor → pocket anchor + ESM-2 embedding
    print(f"  [TARGET]   Ingesting {TARGET_PDB_ID} ({TARGET_PDB_PATH})...")
    from ethnogen_nexus.core.target_ingestor import TargetIngestor
    ingestor    = TargetIngestor(db_path=DB_PATH)
    target_info = ingestor.ingest_target(pdb_id=TARGET_PDB_ID, pdb_path=TARGET_PDB_PATH)
    pocket_anchor    = target_info["pocket_anchor"]
    is_metalloprotein = target_info["is_metalloprotein"]
    print(f"  [TARGET]   Pocket anchor: {pocket_anchor}  |  Metalloprotein: {is_metalloprotein}")

    # Vina binary check
    vina_ok   = os.path.exists(VINA_BINARY)
    vina_path = VINA_BINARY if vina_ok else shutil.which("vina") or shutil.which("vina.exe")
    if vina_path is None and not ALLOW_MOCK_VINA:
        raise RuntimeError("Vina binary not found; pass --allow-mock-vina to run mock mode")
    mock_vina = vina_path is None
    if mock_vina:
        print(f"  {_YELLOW}[S-7]      Vina binary not found — MOCK mode active (--allow-mock-vina).{_RESET}")
    else:
        print(f"  [S-7]      Vina binary: {vina_path}")

    # DB write worker
    from ethnogen_nexus.database.connection import start_write_worker
    start_write_worker(DB_PATH)
    print(f"  [DB]       WAL write-worker started on {DB_PATH}.")

    print(f"\n  {_GREEN}All components initialised successfully.{_RESET}")

    return {
        "safety_funnel":    safety_funnel,
        "run_safety_cascade": run_safety_cascade,
        "herg_clf":         herg_clf,
        "cyp_clf":          cyp_clf,
        "sero_clf":         sero_clf,
        "phytoformer":      phytoformer,
        "pocket_anchor":    pocket_anchor,
        "is_metalloprotein": is_metalloprotein,
        "vina_path":        vina_path,
        "mock_vina":        mock_vina,
    }


# =============================================================================
# STEP 3 — Generate candidates with per-seed diversity
# =============================================================================

def generate_candidates(
    seeds: List[Dict[str, str]],
    phytoformer,
    n_per_seed: int = N_PER_SEED,
) -> List[Dict[str, Any]]:
    """
    Calls PhytoFormer.generate_batch(seed_smiles, batch_size=n_per_seed) for
    each seed, collecting up to n_per_seed unique valid derivatives per seed.
    Returns a flat list of candidate dicts with traceability metadata.
    """
    _section(f"S-0  De Novo Generation  ({len(seeds)} seeds × {n_per_seed} = {N_TOTAL} targets)")

    all_candidates: List[Dict[str, Any]] = []
    global_seen: set = set()

    for i, seed in enumerate(seeds, 1):
        seed_name  = seed["seed_name"]
        seed_smi   = seed["canonical_smiles"]
        botanical  = seed["botanical_precursor"]

        print(f"  [{i:02d}/{len(seeds)}] Seed: {seed_name:<36s} | {botanical[:40]}")

        try:
            batch = phytoformer.generate_batch(
                seed_smiles=seed_smi,
                batch_size=n_per_seed,
                temperature=1.15,
                top_p=0.92,
                diversity_penalty=-2.0,
                dev_fallback=True,
            )
        except Exception as exc:
            print(f"           {_YELLOW}[WARN] Generation failed: {exc}{_RESET}")
            batch = []

        added = 0
        for smi in batch:
            if smi and smi not in global_seen:
                global_seen.add(smi)
                all_candidates.append({
                    "smiles":     smi,
                    "seed_name":  seed_name,
                    "seed_smiles": seed_smi,
                    "botanical":  botanical,
                })
                added += 1

        print(f"           Generated {added} unique candidates.")

    print(f"\n  Total unique candidates queued: {_BOLD}{len(all_candidates)}{_RESET}")
    return all_candidates


# =============================================================================
# STEP 4 — Full cascade: S-1..S-8 per candidate
# =============================================================================

def _calc_physicochemical(mol) -> Dict[str, Any]:
    """Delaney ESOL + Clark logBB + Lipinski (mirror of run_discovery logic)."""
    from rdkit.Chem import Descriptors, rdMolDescriptors
    mw       = Descriptors.MolWt(mol)
    logp     = Descriptors.MolLogP(mol)
    hbd      = rdMolDescriptors.CalcNumHBD(mol)
    hba      = rdMolDescriptors.CalcNumHBA(mol)
    rot_bonds= rdMolDescriptors.CalcNumRotatableBonds(mol)
    tpsa     = Descriptors.TPSA(mol)
    n_heavy  = mol.GetNumHeavyAtoms()
    n_arom   = sum(1 for a in mol.GetAtoms() if a.GetIsAromatic())
    arom_prop= (n_arom / n_heavy) if n_heavy > 0 else 0.0
    logs_sol = 0.16 - 0.63 * logp - 0.0062 * mw + 0.066 * rot_bonds - 0.89 * arom_prop
    log_bb   = 0.155 * logp - 0.01 * tpsa - 0.0014 * mw + 0.13
    bbb_perm = (tpsa <= 90.0) and (1.0 <= logp <= 5.0) and (hbd <= 3)
    viol = sum([mw > 500, logp > 5, hbd > 5, hba > 10])
    return {
        "mw": mw, "logp": logp, "hbd": hbd, "hba": hba,
        "rot_bonds": rot_bonds, "tpsa": tpsa,
        "logs_solubility": logs_sol, "log_bb": log_bb,
        "bbb_permeable": bbb_perm, "lipinski_violations": viol,
    }


def screen_candidates(
    candidates: List[Dict[str, Any]],
    components: Dict[str, Any],
) -> Tuple[List[Dict], Dict[str, int]]:
    """
    Runs every candidate through S-1..S-8 in sequence.
    Returns (survivors, attrition_counters).
    """
    from rdkit import Chem
    from rdkit.Chem import QED, FilterCatalog, Descriptors, rdMolDescriptors

    from ethnogen_nexus.core.molecule_object import MoleculeObject
    from ethnogen_nexus.core.errors import SoftFailError, HardStopError
    from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
    from ethnogen_nexus.pipeline.stage_6_affinity import predict_affinity
    from ethnogen_nexus.pipeline.stage_7_vina import run_vina_docking
    from ethnogen_nexus.pipeline.stage_8_synthesis import check_synthesis_route

    run_safety_cascade = components["run_safety_cascade"]
    herg_clf           = components["herg_clf"]
    cyp_clf            = components["cyp_clf"]
    sero_clf           = components["sero_clf"]
    pocket_anchor      = components["pocket_anchor"]
    is_metalloprotein  = components["is_metalloprotein"]
    mock_vina          = components["mock_vina"]
    vina_path          = components["vina_path"]

    # PAINS catalog
    pains_params = FilterCatalog.FilterCatalogParams()
    pains_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS_A)
    pains_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS_B)
    pains_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS_C)
    pains_catalog = FilterCatalog.FilterCatalog(pains_params)

    _section(f"Cascading Funnel  S-1 → S-8  ({len(candidates)} candidates)")

    # Attrition counters
    cnt: Dict[str, int] = {
        "generated":      len(candidates),
        "smiles_invalid": 0,
        "s1_pains":       0,
        "s2_qed":         0,
        "s3_herg":        0,
        "s3_cyp":         0,
        "s4_serotonin":   0,
        "s45_esol":       0,
        "s5_conformer":   0,
        "s6_egnn":        0,
        "s7_vina":        0,
        "s8_synthesis":   0,
        "committed":      0,
        "quarantined":    0,
    }

    survivors: List[Dict] = []

    for idx, cand in enumerate(candidates, 1):
        smiles   = cand["smiles"]
        seed_id  = "".join(c for c in cand["seed_name"] if c.isalnum())[:12].upper() or "SEED"
        mol_id   = f"EGN_PROD_{TARGET_PDB_ID}_{datetime.datetime.utcnow().strftime('%Y%m%d')}_{seed_id}_{idx:04d}"
        seed_tag = f"[{cand['seed_name'][:22]}]"

        prefix = f"  [{idx:04d}/{len(candidates)}] {seed_tag:<24s}"

        # ── PRE-CHECK: parse SMILES ─────────────────────────────────────────
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            cnt["smiles_invalid"] += 1
            print(f"{prefix} REJECT PRE  SMILES parse failed")
            continue
        canonical = Chem.MolToSmiles(mol, canonical=True)

        mol_obj = MoleculeObject(smiles=canonical, molecule_id=mol_id)

        # ── S-1: PAINS ─────────────────────────────────────────────────────
        if pains_catalog.HasMatch(mol):
            cnt["s1_pains"] += 1
            mol_obj.safety_flags["PAINS_FAILURE"] = 1
            print(f"{prefix} REJECT S-1  PAINS alert")
            continue
        mol_obj.safety_flags["PAINS_FAILURE"] = 0

        # ── S-2: QED ───────────────────────────────────────────────────────
        qed_val = QED.qed(mol)
        mol_obj.qed = qed_val
        if qed_val < QED_THRESHOLD:
            cnt["s2_qed"] += 1
            mol_obj.safety_flags["QED_FAILURE"] = 1
            print(f"{prefix} REJECT S-2  QED={qed_val:.3f}")
            continue
        mol_obj.safety_flags["QED_FAILURE"] = 0

        # ── S-3a: hERG ─────────────────────────────────────────────────────
        try:
            herg_prob = herg_clf.predict_blockade_prob(canonical)
            herg_ic50 = herg_clf.predict_ic50(canonical)
        except Exception:
            herg_prob, herg_ic50 = 0.0, 10.0
        mol_obj.admet_safety_profiles["herg_prob"] = herg_prob
        mol_obj.admet_safety_profiles["herg_ic50"] = herg_ic50
        if herg_prob > 0.70 or herg_ic50 < 1.0:
            cnt["s3_herg"] += 1
            mol_obj.safety_flags["HERG_FAILURE"] = 1
            print(f"{prefix} REJECT S-3a hERG prob={herg_prob:.2f} IC50={herg_ic50:.1f}")
            continue
        mol_obj.safety_flags["HERG_FAILURE"] = 0

        # ── S-3b: CYP450 ───────────────────────────────────────────────────
        try:
            cyp_probs = cyp_clf.predict_inhibition(canonical)
        except Exception:
            cyp_probs = {}
        for iso, p in cyp_probs.items():
            mol_obj.admet_safety_profiles[f"cyp_{iso.lower()}_prob"] = p
        cyp3a4_hit     = cyp_probs.get("CYP3A4", 0.0) > 0.80
        other_cyp_hits = sum(1 for k, p in cyp_probs.items() if k != "CYP3A4" and p > 0.80)
        if cyp3a4_hit or other_cyp_hits >= 2:
            cnt["s3_cyp"] += 1
            mol_obj.safety_flags["CYP_FAILURE"] = 1
            print(f"{prefix} REJECT S-3b CYP3A4={cyp_probs.get('CYP3A4', 0):.2f} others={other_cyp_hits}")
            continue
        mol_obj.safety_flags["CYP_FAILURE"] = 0

        # ── S-4: Serotonin cross-reactivity (non-CNS target) ───────────────
        try:
            sero_probs = sero_clf.predict_cross_reactivity(canonical)
        except Exception:
            sero_probs = {}
        for sub, p in sero_probs.items():
            mol_obj.admet_safety_profiles[f"serotonin_{sub.lower()}_prob"] = p
        if any(p > 0.65 for p in sero_probs.values()):
            cnt["s4_serotonin"] += 1
            mol_obj.safety_flags["SEROTONIN_FAILURE"] = 1
            print(f"{prefix} REJECT S-4  Serotonin cross-reactivity")
            continue
        mol_obj.safety_flags["SEROTONIN_FAILURE"] = 0

        # ── S-4.5: ESOL Solubility ─────────────────────────────────────────
        props = _calc_physicochemical(mol)
        logs  = props["logs_solubility"]
        for k, v in props.items():
            mol_obj.admet_safety_profiles[k] = v
        if logs < ESOL_THRESHOLD:
            cnt["s45_esol"] += 1
            mol_obj.safety_flags["SOLUBILITY_FAILURE"] = 1
            print(f"{prefix} REJECT S-4.5 logS={logs:.2f}")
            continue
        mol_obj.safety_flags["SOLUBILITY_FAILURE"] = 0

        print(f"{prefix} S-1..S-4.5 PASS  QED={qed_val:.3f} logS={logs:.2f}")

        # ── S-5: 3D Pocket-constrained Conformer ──────────────────────────
        try:
            mol_obj = generate_pocket_conformation(mol_obj, pocket_anchor)
        except SoftFailError as e:
            cnt["s5_conformer"] += 1
            print(f"{prefix} REJECT S-5  Conformer: {e.message[:60]}")
            continue
        except Exception as e:
            cnt["s5_conformer"] += 1
            print(f"{prefix} REJECT S-5  Conformer error: {e}")
            continue

        # ── S-6: EGNN pKd Affinity ─────────────────────────────────────────
        try:
            predicted_pkd = predict_affinity(
                mol_obj,
                target_pdb_id=TARGET_PDB_ID,
                db_path=DB_PATH,
                model_path=os.path.join(MODELS_CACHE, "stable_egnn_v2.pt"),
                threshold=PKD_THRESHOLD,
            )
        except SoftFailError as e:
            cnt["s6_egnn"] += 1
            print(f"{prefix} REJECT S-6  EGNN: {e.message[:60]}")
            continue
        except Exception as e:
            cnt["s6_egnn"] += 1
            print(f"{prefix} REJECT S-6  EGNN error: {e}")
            continue

        predicted_pkd = mol_obj.admet_safety_profiles.get("predicted_pkd", predicted_pkd)
        print(f"{prefix} S-6 PASS    pKd={predicted_pkd:.3f}")

        # ── S-7: AutoDock Vina ─────────────────────────────────────────────
        try:
            run_vina_docking(
                mol_obj=mol_obj,
                pocket_anchor=pocket_anchor,
                target_pdb_id=TARGET_PDB_ID,
                db_path=DB_PATH,
                mock_mode=mock_vina,
                threshold=VINA_THRESHOLD,
            )
        except SoftFailError as e:
            cnt["s7_vina"] += 1
            print(f"{prefix} REJECT S-7  Vina: {e.message[:60]}")
            if mol_obj.admet_safety_profiles.get("al_status") == "ANOMALY_QUARANTINE":
                print(f"{prefix} {_YELLOW}[AL QUARANTINE] Backgrounding anomaly to Ledger...{_RESET}")
                survivors.append({
                    "mol_obj":        mol_obj,
                    "mol_id":         mol_id,
                    "smiles":         canonical,
                    "seed_name":      cand["seed_name"],
                    "seed_smiles":    cand["seed_smiles"],
                    "botanical":      cand["botanical"],
                    "predicted_pkd":  predicted_pkd,
                    "vina_score":     mol_obj.admet_safety_profiles.get("vina_docking_score"),
                    "qed":            qed_val,
                    "logs":           logs,
                    "al_status":      "ANOMALY_QUARANTINE",
                    "divergence":     mol_obj.admet_safety_profiles.get("prediction_divergence"),
                })
                cnt["quarantined"] += 1
            continue
        except Exception as e:
            cnt["s7_vina"] += 1
            print(f"{prefix} REJECT S-7  Vina error: {e}")
            continue

        vina_score = mol_obj.admet_safety_profiles.get("vina_docking_score")
        if vina_score > VINA_THRESHOLD:
            cnt["s7_vina"] += 1
            print(f"{prefix} REJECT S-7  Vina ΔG {vina_score:.2f} kcal/mol fails threshold {VINA_THRESHOLD}.")
            continue
        print(f"{prefix} S-7 PASS    ΔG={vina_score:.2f} kcal/mol")

        # ── S-8: Retrosynthesis ≤3 steps ──────────────────────────────────
        try:
            check_synthesis_route(mol_obj, cand["seed_smiles"])
        except SoftFailError as e:
            cnt["s8_synthesis"] += 1
            print(f"{prefix} REJECT S-8  Synthesis: {e.message[:60]}")
            continue
        except Exception as e:
            cnt["s8_synthesis"] += 1
            print(f"{prefix} REJECT S-8  Synthesis error: {e}")
            continue

        synth_steps = mol_obj.admet_safety_profiles.get("synthesis_steps", "?")
        print(f"{prefix} {_GREEN}S-8 PASS    steps={synth_steps}  >>> LEAD <<<{_RESET}")

        # ── Divergence / AL status ─────────────────────────────────────────
        al_status  = "PENDING"
        divergence = None
        THERMODYNAMIC_PKD_FACTOR = 1.3633  # -RT ln(10) at 298.15K in kcal/mol
        if vina_score is not None:
            pKd_vina   = -vina_score / THERMODYNAMIC_PKD_FACTOR
            divergence = abs(predicted_pkd - pKd_vina)
            al_status  = "ANOMALY_QUARANTINE" if divergence > 2.0 else "VERIFIED"
        else:
            al_status = "VERIFIED"
        mol_obj.admet_safety_profiles["al_status"]            = al_status
        mol_obj.admet_safety_profiles["prediction_divergence"] = divergence

        survivors.append({
            "mol_obj":        mol_obj,
            "mol_id":         mol_id,
            "smiles":         canonical,
            "seed_name":      cand["seed_name"],
            "seed_smiles":    cand["seed_smiles"],
            "botanical":      cand["botanical"],
            "predicted_pkd":  predicted_pkd,
            "vina_score":     vina_score,
            "qed":            qed_val,
            "logs":           logs,
            "al_status":      al_status,
            "divergence":     divergence,
        })
        cnt["committed"] += 1

    return survivors, cnt


# =============================================================================
# STEP 5 — Persist leads and synergy pairs
# =============================================================================

def persist_leads(survivors: List[Dict], components: Dict) -> None:
    """
    Writes every surviving lead to discovery_ledger and computes synergy pairs
    for VERIFIED leads via SynergyEngine.  Uses WAL write-worker queue.
    """
    from rdkit import Chem
    from rdkit.Chem import rdMolDescriptors
    from ethnogen_nexus.database.connection import execute_write
    from ethnogen_nexus.synergy.engine import SynergyEngine

    if not survivors:
        return

    _section(f"Database Commit  ({len(survivors)} leads → discovery_ledger)")

    syn_engine = SynergyEngine()

    for rec in survivors:
        mol_obj       = rec["mol_obj"]
        mol_id        = rec["mol_id"]
        canonical     = rec["smiles"]
        predicted_pkd = rec["predicted_pkd"]
        vina_score    = rec["vina_score"]
        al_status     = rec["al_status"]
        divergence    = rec["divergence"]

        mol            = Chem.MolFromSmiles(canonical)
        fsp3           = Chem.rdMolDescriptors.CalcFractionCSP3(mol) if mol else 0.0
        inchi_key      = Chem.MolToInchiKey(mol) if mol else None
        predicted_vina = -1.3633 * predicted_pkd

        cyp3a4_flag = 1 if mol_obj.admet_safety_profiles.get("cyp_cyp3a4_prob", 0.0) > 0.80 else 0
        cyp2d6_flag = 1 if mol_obj.admet_safety_profiles.get("cyp_cyp2d6_prob", 0.0) > 0.80 else 0

        sql = """
        INSERT OR REPLACE INTO discovery_ledger (
            molecule_id, canonical_smiles, inchi_key, botanical_precursor, seed_name, seed_smiles,
            target_pdb_id, target_protein_name, predicted_pkd, predicted_vina_equiv, qed_score,
            fraction_sp3, logs_solubility, herg_flag, cyp3a4_flag, cyp2d6_flag, serotonin_flag,
            vina_docking_score, metalloprotein_target, vina_binary_used, al_status,
            prediction_divergence, synthesis_path_status, synthesis_steps, synthesis_recipe_json,
            generation_batch_id, worker_id, sa_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            mol_id,
            canonical,
            inchi_key,
            rec["botanical"],
            rec["seed_name"],
            rec["seed_smiles"],
            TARGET_PDB_ID,
            TARGET_NAME,
            predicted_pkd,
            predicted_vina,
            mol_obj.qed,
            fsp3,
            mol_obj.admet_safety_profiles.get("logs_solubility"),
            mol_obj.safety_flags.get("HERG_FAILURE", 0),
            cyp3a4_flag,
            cyp2d6_flag,
            mol_obj.safety_flags.get("SEROTONIN_FAILURE", 0),
            vina_score,
            1 if components["is_metalloprotein"] else 0,
            mol_obj.admet_safety_profiles.get("vina_binary_used", "vina"),
            al_status,
            divergence,
            mol_obj.admet_safety_profiles.get("synthesis_path_status"),
            mol_obj.admet_safety_profiles.get("synthesis_steps"),
            mol_obj.admet_safety_profiles.get("synthesis_recipe_json"),
            f"PROD_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M')}",
            "run_production_screen",
            mol_obj.admet_safety_profiles.get("sa_score"),
        )

        ev = execute_write(sql, params)
        ev.wait()
        print(f"  [DB] Committed {mol_id}  al_status={al_status}")

        # ── Synergy pairs for VERIFIED leads ──────────────────────────────
        if al_status == "VERIFIED":
            lead_rec = {
                "vina_docking_score": vina_score,
                "al_status": al_status,
            }
            if not syn_engine.filter_active_lead(lead_rec):
                continue   # lead doesn't meet synergy qualification (vina > -8.0)

            cyp3a4_clr = cyp3a4_flag == 1
            adjuvants  = syn_engine.entourage_filter(
                cyp3a4_clearance=cyp3a4_clr,
                pgp_clearance=True,
                glucuronidation_clearance=False,
            )
            if not adjuvants:
                adjuvants = list(SYNERGY_ADJUVANTS.keys())[:2]

            for adj_name in adjuvants:
                adj_smi = SYNERGY_ADJUVANTS.get(adj_name)
                if not adj_smi:
                    continue
                shield_p  = syn_engine.predict_metabolic_shield(adj_smi)
                syn_res   = syn_engine.compute_synergy_score(
                    lead_pkd=predicted_pkd,
                    adjuvant_smiles=adj_smi,
                    shield_prob=shield_p,
                    clearance_match=True,
                )
                syn_sql = """
                INSERT OR REPLACE INTO synergy_pairs (
                    active_lead_id, adjuvant_name, adjuvant_smiles, xgboost_shield_prob,
                    entourage_gate, synergy_score, affinity_component, pk_enhancement,
                    offtarget_penalty
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                syn_params = (
                    mol_id, adj_name, adj_smi, shield_p,
                    "CYP3A4" if cyp3a4_clr else "PGP",
                    syn_res["synergy_score"], syn_res["affinity_component"],
                    syn_res["pk_enhancement"], syn_res["offtarget_penalty"],
                )
                sev = execute_write(syn_sql, syn_params)
                sev.wait()
                print(f"       Synergy pair: {mol_id} + {adj_name:<14s} score={syn_res['synergy_score']:.3f}")


# =============================================================================
# STEP 6 — Telemetry report
# =============================================================================

def print_telemetry(
    survivors: List[Dict],
    cnt: Dict[str, int],
    t_start: float,
    seeds_used: List[Dict],
) -> None:
    """Prints the comprehensive attrition funnel report to console."""
    elapsed = time.time() - t_start
    gen     = cnt["generated"]

    _header("EthnoGen Nexus v2.1 — Production Screen Telemetry Report")

    print(f"\n  Target           : {TARGET_NAME} ({TARGET_PDB_ID})")
    print(f"  Seeds sampled    : {len(seeds_used)}")
    print(f"  Run timestamp    : {datetime.datetime.utcnow().isoformat()}Z")
    print(f"  Wall-clock time  : {elapsed:.1f}s  ({elapsed/60:.1f} min)")
    print()

    # Genera breakdown
    genera = {}
    for s in seeds_used:
        g = s.get("botanical_precursor", "").split()[0]
        genera.setdefault(g, 0)
        genera[g] += 1
    print("  Seeds by Genus:")
    for g, n in sorted(genera.items()):
        print(f"    {g:<22s}  {n} seed(s)")
    print()

    # Funnel attrition table
    _rule("-")
    stages = [
        ("Total Generated",               gen,                      None),
        ("  PRE  SMILES Invalid",          cnt["smiles_invalid"],    gen),
        ("  S-1  PAINS Rejected",          cnt["s1_pains"],          gen),
        ("  S-2  QED < 0.50",              cnt["s2_qed"],            gen),
        ("  S-3a hERG Flagged",            cnt["s3_herg"],           gen),
        ("  S-3b CYP450 Flagged",          cnt["s3_cyp"],            gen),
        ("  S-4  Serotonin Flag",          cnt["s4_serotonin"],      gen),
        ("  S-4.5 ESOL logS < -5.0",       cnt["s45_esol"],          gen),
        ("  S-5  Conformer Fail",          cnt["s5_conformer"],      gen),
        (f"  S-6  EGNN pKd < {PKD_THRESHOLD:.1f}",          cnt["s6_egnn"],           gen),
        (f"  S-7  Vina ΔG > {VINA_THRESHOLD:.1f} kcal/mol", cnt["s7_vina"],          gen),
        ("  S-8  Synthesis > 3 steps",     cnt["s8_synthesis"],      gen),
    ]
    print(f"  {'Stage':<38s}  {'Count':>6s}  {'Attrition':>10s}")
    _rule("-")
    for label, count, denom in stages:
        if denom:
            pct = f"({count/denom*100:5.1f}%)"
        else:
            pct = ""
        print(f"  {label:<38s}  {count:>6d}  {pct:>10s}")

    _rule("-")
    committed = cnt["committed"]
    quarantined = cnt.get("quarantined", 0)
    print(f"  {'>>> Committed to Ledger':<38s}  {committed:>6d}  ({committed/max(gen,1)*100:5.2f}%)")
    print(f"  {'>>> Quarantined (AL Anomaly)':<38s}  {quarantined:>6d}  ({quarantined/max(gen,1)*100:5.2f}%)")
    _rule("=")

    if survivors:
        print(f"\n  {_BOLD}Top Leads by pKd:{_RESET}")
        top = sorted(survivors, key=lambda x: x["predicted_pkd"], reverse=True)[:10]
        print(f"  {'Molecule ID':<30s} {'pKd':>6} {'ΔG':>8} {'QED':>6} {'AL':>18}  Seed")
        _rule("-")
        for r in top:
            dg_str  = f"{r['vina_score']:.2f}" if r["vina_score"] is not None else "  N/A"
            print(
                f"  {r['mol_id']:<30s} "
                f"{r['predicted_pkd']:>6.3f} "
                f"{dg_str:>8} "
                f"{r['qed']:>6.3f} "
                f"{r['al_status']:>18s}  "
                f"{r['seed_name'][:28]}"
            )
    else:
        print(f"\n  {_YELLOW}No leads survived the full cascade in this run.{_RESET}")

    _rule("=")
    print(f"\n  {_GREEN}{_BOLD}Screen complete. {committed} leads committed to {DB_PATH}{_RESET}\n")


# =============================================================================
# MAIN
# =============================================================================

def main() -> int:
    import argparse
    parser = argparse.ArgumentParser(description="EthnoGen Nexus v2.1 — Production Screen")
    parser.add_argument("--library", choices=["ayur", "coconut"], default="ayur", help="Seed library to use")
    parser.add_argument("--target", default="6LU7.pdb", help="Target PDB filename")
    parser.add_argument("--n-seeds", type=int, default=30, help="Number of seeds to sample")
    parser.add_argument("--n-per-seed", type=int, default=20, help="Number of derivatives per seed")
    parser.add_argument("--pkd-threshold", type=float, default=6.0, help="pKd threshold for EGNN")
    parser.add_argument("--vina-threshold", type=float, default=-7.5, help="Delta G threshold for Vina")
    parser.add_argument("--filter-genus", nargs="+", default=None, help="Filter seeds by botanical precursor genus names")
    parser.add_argument("--db-path", default=None, help="Override path to SQLite database")
    parser.add_argument("--checkpoint-dir", default=None, help="Override path to checkpoints directory")
    parser.add_argument("--allow-mock-vina", action="store_true", default=False, help="Allow mock Vina mode if binary is missing")
    args = parser.parse_args()

    t_start = time.time()
    
    global TARGET_PDB_ID, TARGET_PDB_PATH, TARGET_NAME, SEED_INVENTORY
    global N_SEEDS, N_PER_SEED, N_TOTAL, PKD_THRESHOLD, VINA_THRESHOLD
    global DB_PATH, ALLOW_MOCK_VINA
    
    if args.db_path:
        DB_PATH = os.path.abspath(args.db_path)
        os.environ["DB_PATH"] = DB_PATH
    ALLOW_MOCK_VINA = args.allow_mock_vina
    
    N_SEEDS = args.n_seeds
    N_PER_SEED = args.n_per_seed
    N_TOTAL = N_SEEDS * N_PER_SEED
    PKD_THRESHOLD = args.pkd_threshold
    VINA_THRESHOLD = args.vina_threshold

    TARGET_PDB_PATH = resolve_target_pdb(args.target)
    TARGET_PDB_ID = os.path.basename(args.target).split(".")[0]
    TARGET_NAME = TARGET_PDB_ID

    if args.library == "ayur":
        SEED_INVENTORY = str(AYUR_SEEDS_PATH)
    else:
        SEED_INVENTORY = str(COCONUT_SEEDS_PATH)

    _header(f"EthnoGen Nexus v2.1  —  Production Screen (Library: {args.library.upper()})")
    print(f"  Workspace : {WORKSPACE}")
    print(f"  Target    : {TARGET_PDB_PATH}")
    print(f"  Inventory : {SEED_INVENTORY}")
    print(f"  Database  : {DB_PATH}")
    print(f"  N seeds   : {N_SEEDS}   N per seed: {N_PER_SEED}   Total: {N_TOTAL}")
    print(f"  pKd Gate  : {PKD_THRESHOLD}   Vina Gate: {VINA_THRESHOLD}")
    _rule()

    # Guard rails
    if not os.path.exists(TARGET_PDB_PATH):
        print(f"{_RED}[FATAL] Target PDB not found at {TARGET_PDB_PATH}{_RESET}", file=sys.stderr)
        return 1
    if not os.path.exists(SEED_INVENTORY):
        print(f"{_RED}[FATAL] Seed inventory not found at {SEED_INVENTORY}{_RESET}", file=sys.stderr)
        return 1

    # Step 1 — Load seeds
    _section("Step 1  —  Load & Sample Ayurvedic Seeds")
    all_seeds    = load_seeds(SEED_INVENTORY)
    if args.filter_genus:
        all_seeds = [
            s for s in all_seeds
            if any(g.lower() in s.get("botanical_precursor", "").lower() for g in args.filter_genus)
        ]
        print(f"  Filtered to {len(all_seeds)} seeds matching genus/genera: {args.filter_genus}")
    sampled_seeds = sample_diverse_seeds(all_seeds, n=N_SEEDS)
    print(f"\n  Selected {len(sampled_seeds)} diverse seeds:")
    for i, s in enumerate(sampled_seeds, 1):
        genus = s["botanical_precursor"].split()[0]
        print(f"  {i:02d}. {s['seed_name']:<36s}  [{genus}]")

    # Step 2 — Initialise pipeline
    components = init_pipeline()

    # Checkpoint Configuration
    checkpoint_dir = os.path.abspath(args.checkpoint_dir) if args.checkpoint_dir else os.path.join(WORKSPACE, "checkpoints")
    os.makedirs(checkpoint_dir, exist_ok=True)
    checkpoint_path = os.path.join(checkpoint_dir, f"{TARGET_PDB_ID}_checkpoint.json")

    completed_seeds = set()
    if os.path.exists(checkpoint_path):
        try:
            with open(checkpoint_path, "r", encoding="utf-8") as f:
                completed_seeds = set(json.load(f))
                print(f"\n  [RECOVERY] Loaded checkpoint. {len(completed_seeds)} seeds already completed.")
        except Exception as e:
            print(f"\n  [WARN] Failed to load checkpoint: {e}. Starting fresh.")

    # Initialize aggregations
    all_survivors = []
    total_attrition = {
        "generated":      0,
        "smiles_invalid": 0,
        "s1_pains":       0,
        "s2_qed":         0,
        "s3_herg":        0,
        "s3_cyp":         0,
        "s4_serotonin":   0,
        "s45_esol":       0,
        "s5_conformer":   0,
        "s6_egnn":        0,
        "s7_vina":        0,
        "s8_synthesis":   0,
        "committed":      0,
        "quarantined":    0,
    }

    # Step 3 - Loop seed-by-seed with checkpointing
    for idx, seed in enumerate(sampled_seeds, 1):
        s_name = seed["seed_name"]
        if s_name in completed_seeds:
            print(f"  [{idx:03d}/{len(sampled_seeds)}] Seed '{s_name}' already completed. Skipping.")
            continue

        _rule("-")
        print(f"  [{idx:03d}/{len(sampled_seeds)}] Processing Seed: {s_name}")
        _rule("-")

        # Step 3.1 — Generate de novo candidates for this single seed
        candidates = generate_candidates([seed], components["phytoformer"], N_PER_SEED)
        
        if not candidates:
            completed_seeds.add(s_name)
            with open(checkpoint_path, "w", encoding="utf-8") as f:
                json.dump(list(completed_seeds), f, indent=2)
            continue

        # Step 3.2 — Screen candidates
        survivors, attrition = screen_candidates(candidates, components)

        # Step 3.3 — Aggregate attrition counters
        for k, v in attrition.items():
            total_attrition[k] += v

        # Step 3.4 — Persist survivors immediately
        if survivors:
            persist_leads(survivors, components)
            all_survivors.extend(survivors)

        # Step 3.5 — Save checkpoint
        completed_seeds.add(s_name)
        try:
            with open(checkpoint_path, "w", encoding="utf-8") as f:
                json.dump(list(completed_seeds), f, indent=2)
        except Exception as e:
            print(f"  [WARN] Failed to save checkpoint for seed {s_name}: {e}")

    # Step 4 — Shutdown DB worker cleanly
    from ethnogen_nexus.database.connection import shutdown_write_worker
    shutdown_write_worker()

    # Step 5 — Print telemetry for the entire run
    print_telemetry(all_survivors, total_attrition, t_start, sampled_seeds)

    return 0


if __name__ == "__main__":
    sys.exit(main())

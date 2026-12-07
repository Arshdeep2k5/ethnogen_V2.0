# src/ethnogen_nexus/api/server.py
import os
import sqlite3
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from ethnogen_nexus.core.config import (
    DB_PATH as CONFIG_DB_PATH,
    AYUR_SEEDS_PATH,
    MODELS_CACHE_DIR,
)
from ethnogen_nexus.core.device_config import resolve_config
from ethnogen_nexus.core.errors import handle_error, log_error
from ethnogen_nexus.database.connection import get_connection, start_write_worker, execute_write
from ethnogen_nexus.pipeline.funnel import CascadingFunnel

# Initialize FastAPI App
app = FastAPI(
    title="EthnoGen Nexus v2 API",
    description="Computational Engine for De Novo Phytochemical Lead Discovery",
    version="2.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration & DB Setup
config = resolve_config()
DB_PATH = os.path.abspath(os.environ.get("DB_PATH", str(CONFIG_DB_PATH)))
start_write_worker(DB_PATH)

_PHYTOFORMER_CACHE = None
_STATIC_DIR = Path(__file__).resolve().parent / "static"
_STATIC_VARIANTS_DIR = _STATIC_DIR / "variants"

# Request Models
class FunnelRunRequest(BaseModel):
    smiles_list: List[str]
    botanical_precursor: str
    seed_name: str
    seed_smiles: str
    target_pdb_id: str
    target_protein_name: str
    metalloprotein_flag: bool = False
    is_cns_target: bool = False

class ResearchRunRequest(FunnelRunRequest):
    study_name: str = "Untitled research run"
    hypothesis: str = ""
    candidate_source: str = "seed_library"
    mode: str = "simple"

class ResearchReviewRequest(BaseModel):
    molecule_id: str
    action: str
    rationale: str = ""

class QuarantineActionRequest(BaseModel):
    molecule_id: str
    action: str  # 'RELEASE' or 'DISCARD'
    run_id: Optional[str] = None
    rationale: str = ""

# # Background worker task to execute funnel run
def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def _update_run(run_id: str, **updates):
    if not updates:
        return
    assignments = ", ".join(f"{key}=?" for key in updates)
    params = tuple(updates.values()) + (_now(), run_id)
    execute_write(
        f"UPDATE research_runs SET {assignments}, updated_at=? WHERE run_id=?",
        params,
    )

def _run_progress(run_id: str, **payload):
    _update_run(run_id, **payload)

def run_funnel_background_task(req: ResearchRunRequest, run_id: str = None):
    try:
        from ethnogen_nexus.run_discovery import run_pipeline
        if run_id:
            _run_progress(run_id, status="RUNNING", current_stage="Preparing target")
        run_pipeline(
            symptom=req.botanical_precursor,
            target_pdb=req.target_pdb_id,
            seed_smiles=req.seed_smiles,
            db_path=DB_PATH,
            is_cns_target=req.is_cns_target,
            batch_size=500,
            run_id=run_id,
            progress_callback=(lambda payload: _run_progress(run_id, **payload)) if run_id else None,
        )
        if not run_id:
            return
        conn = get_connection(DB_PATH)
        row = conn.execute(
            "SELECT COUNT(*) AS total, SUM(CASE WHEN al_status IN ('VERIFIED','RELEASED') THEN 1 ELSE 0 END) AS accepted, SUM(CASE WHEN al_status='ANOMALY_QUARANTINE' THEN 1 ELSE 0 END) AS quarantine FROM discovery_ledger WHERE run_id=?",
            (run_id,),
        ).fetchone()
        conn.close()
        _run_progress(
            run_id,
            status="COMPLETED",
            current_stage="Results ready",
            processed_candidates=int(row["total"] or 0),
            accepted_count=int(row["accepted"] or 0),
            quarantine_count=int(row["quarantine"] or 0),
        )
    except Exception as e:
        if run_id:
            _run_progress(run_id, status="FAILED", current_stage="Run failed", error_message=str(e))
        log_error("ERR-3D-002", "api", f"Pipeline funnel run failed: {e}")

# API Endpoints
@app.get("/")
@app.get("/dashboard")
def read_root():
    """Serves the main single-page web dashboard."""
    static_index = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "index.html"))
    if os.path.exists(static_index):
        return FileResponse(static_index)
    raise HTTPException(status_code=404, detail="Dashboard index.html not found.")

@app.get("/Codex")
@app.get("/codex")
def read_codex():
    """Serves the Codex guided/expert dashboard experience."""
    static_codex = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "variants", "index_Codex.html"))
    if os.path.exists(static_codex):
        return FileResponse(static_codex)
    raise HTTPException(status_code=404, detail="Codex dashboard index_Codex.html not found.")

@app.get("/minimal")
def read_minimal():
    """Serves the Nord-Obsidian Minimalist Dashboard."""
    static_minimal = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "variants", "index_minimal.html"))
    if os.path.exists(static_minimal):
        return FileResponse(static_minimal)
    raise HTTPException(status_code=404, detail="Minimalist dashboard index_minimal.html not found.")

@app.get("/CGPT")
@app.get("/cgpt")
def read_cgpt():
    """Serves the CGPT Dashboard."""
    static_cgpt = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "variants", "index_CGPT.html"))
    if os.path.exists(static_cgpt):
        return FileResponse(static_cgpt)
    raise HTTPException(status_code=404, detail="CGPT dashboard index_CGPT.html not found.")

@app.get("/Claude")
@app.get("/claude")
def read_claude():
    """Serves the Claude Dashboard."""
    static_claude = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "variants", "index_Claude.html"))
    if os.path.exists(static_claude):
        return FileResponse(static_claude)
    raise HTTPException(status_code=404, detail="Claude dashboard index_Claude.html not found.")

@app.get("/dev")
def read_dev():
    """Serves the Development Dashboard."""
    static_dev = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "variants", "index_dev.html"))
    if os.path.exists(static_dev):
        return FileResponse(static_dev)
    raise HTTPException(status_code=404, detail="Development dashboard index_dev.html not found.")

@app.get("/phytochemical")
def read_phytochemical():
    """Serves the Phytochemical Database Visualizer."""
    static_phyto = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "variants", "index_phytochemical.html"))
    if os.path.exists(static_phyto):
        return FileResponse(static_phyto)
    raise HTTPException(status_code=404, detail="Phytochemical dashboard index_phytochemical.html not found.")

@app.get("/api/phytochemicals")
def get_phytochemicals():
    """Returns the full phytochemical inventory."""
    json_path = str(AYUR_SEEDS_PATH)
    if os.path.exists(json_path):
        return FileResponse(json_path)
    raise HTTPException(status_code=404, detail="ayur_phytochemical_inventory.json not found.")

@app.post("/api/run-funnel")
def trigger_funnel_run(req: FunnelRunRequest, background_tasks: BackgroundTasks):
    """Triggers PhytoFormer S-0 de novo generation & S-1 to S-8 virtual screening in a background thread."""
    background_tasks.add_task(run_funnel_background_task, req)
    return {"status": "SUCCESS", "message": "Queued 500 de novo compounds generated via PhytoFormer for virtual screening."}

@app.get("/api/targets")
def get_targets():
    """Returns the curated local target portfolio available to the researcher."""
    target_ids = ["6LU7", "5KIR", "1HSG", "4EY7", "5I6X", "5IRZ", "6E3Y", "6X3S"]
    descriptions = {
        "6LU7": "SARS-CoV-2 main protease",
        "4EY7": "Acetylcholinesterase",
        "5I6X": "SARS-CoV-2 main protease reference pocket",
    }
    return {"results": [{"pdb_id": pdb_id, "name": descriptions.get(pdb_id, f"Local target {pdb_id}"), "available": True} for pdb_id in target_ids]}

@app.post("/api/runs")
def create_research_run(req: ResearchRunRequest, background_tasks: BackgroundTasks):
    """Creates a durable research run and starts the existing pipeline with progress tracking."""
    run_id = f"RUN-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
    smiles = [line.strip() for line in (req.smiles_list or []) if line.strip()]
    conn = get_connection(DB_PATH)
    try:
        conn.execute(
            """
            INSERT INTO research_runs (
                run_id, study_name, hypothesis, botanical_precursor, seed_name, seed_smiles,
                target_pdb_id, target_protein_name, candidate_source, smiles_list_json,
                metalloprotein_flag, is_cns_target, mode, status, current_stage, total_candidates
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'QUEUED', 'Queued for screening', ?)
            """,
            (
                run_id, req.study_name, req.hypothesis, req.botanical_precursor, req.seed_name,
                req.seed_smiles, req.target_pdb_id, req.target_protein_name, req.candidate_source,
                json.dumps(smiles), int(req.metalloprotein_flag), int(req.is_cns_target), req.mode, len(smiles) or 500,
            ),
        )
        conn.commit()
    finally:
        conn.close()
    background_tasks.add_task(run_funnel_background_task, req, run_id)
    return {"status": "SUCCESS", "run_id": run_id}

@app.get("/api/runs")
def list_research_runs(limit: int = 20):
    conn = get_connection(DB_PATH)
    try:
        rows = [dict(row) for row in conn.execute("SELECT * FROM research_runs ORDER BY updated_at DESC LIMIT ?", (limit,)).fetchall()]
        return {"count": len(rows), "results": rows}
    finally:
        conn.close()

@app.get("/api/runs/{run_id}")
def get_research_run(run_id: str):
    conn = get_connection(DB_PATH)
    try:
        row = conn.execute("SELECT * FROM research_runs WHERE run_id=?", (run_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Research run not found.")
        return dict(row)
    finally:
        conn.close()

@app.get("/api/runs/{run_id}/results")
def get_run_results(run_id: str, limit: int = 100, offset: int = 0):
    conn = get_connection(DB_PATH)
    try:
        rows = [dict(row) for row in conn.execute("SELECT * FROM discovery_ledger WHERE run_id=? ORDER BY created_at DESC LIMIT ? OFFSET ?", (run_id, limit, offset)).fetchall()]
        return {"count": len(rows), "results": rows}
    finally:
        conn.close()

@app.get("/api/ledger")
def get_ledger(limit: int = 50, offset: int = 0):
    """Retrieves list of molecules from the central discovery ledger."""
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM discovery_ledger ORDER BY created_at DESC LIMIT ? OFFSET ?", (limit, offset))
        rows = [dict(r) for r in cursor.fetchall()]
        return {"count": len(rows), "results": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/quarantine")
def get_quarantine():
    """Retrieves all molecules flagged inside the active learning anomaly quarantine queue."""
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM discovery_ledger WHERE al_status='ANOMALY_QUARANTINE'")
        rows = [dict(r) for r in cursor.fetchall()]
        return {"count": len(rows), "results": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.post("/api/quarantine/action")
def resolve_quarantine(req: QuarantineActionRequest):
    """Releases or Discards an entry flagged in quarantine queue."""
    target_status = "VERIFIED" if req.action == "RELEASE" else "DISCARD"
    
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM discovery_ledger WHERE molecule_id=?", (req.molecule_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=404, detail="Molecule not found in ledger.")
            
        execute_write(
            "UPDATE discovery_ledger SET al_status=?, updated_at=datetime('now') WHERE molecule_id=?",
            (target_status, req.molecule_id)
        )
        execute_write(
            "INSERT INTO research_reviews (run_id, molecule_id, action, rationale) VALUES (?, ?, ?, ?)",
            (req.run_id, req.molecule_id, req.action, req.rationale),
        )
        return {"status": "SUCCESS", "message": f"Successfully updated molecule {req.molecule_id} status to {target_status}."}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@app.get("/api/synergy")
def get_synergy():
    """Retrieves all calculated synergistic entourages."""
    conn = get_connection(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT s.*, d.botanical_precursor, d.target_protein_name 
            FROM synergy_pairs s
            JOIN discovery_ledger d ON s.active_lead_id = d.molecule_id
            ORDER BY s.synergy_score DESC
            """
        )
        rows = [dict(r) for r in cursor.fetchall()]
        return {"count": len(rows), "results": rows}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

# ── NEW AYURVEDIC SEEDS & GROUNDED DE NOVO GENERATOR ENDPOINTS ────────────────

def get_rdkit_properties(smiles: str) -> Dict[str, Any]:
    from rdkit import Chem
    from rdkit.Chem import Descriptors, QED, rdMolDescriptors
    
    mol = Chem.MolFromSmiles(smiles)
    if not mol:
        raise ValueError("Invalid SMILES string")
    
    # Delaney ESOL calculation
    mw = Descriptors.MolWt(mol)
    logp = Descriptors.MolLogP(mol)
    hbd = rdMolDescriptors.CalcNumHBD(mol)
    hba = rdMolDescriptors.CalcNumHBA(mol)
    rot_bonds = rdMolDescriptors.CalcNumRotatableBonds(mol)
    tpsa = Descriptors.TPSA(mol)
    
    heavy_atoms = mol.GetNumHeavyAtoms()
    aromatic_atoms = sum(1 for a in mol.GetAtoms() if a.GetIsAromatic())
    aromatic_proportion = (aromatic_atoms / heavy_atoms) if heavy_atoms > 0 else 0.0
    
    logs_sol = 0.16 - 0.63 * logp - 0.0062 * mw + 0.066 * rot_bonds - 0.89 * aromatic_proportion
    qed_val = QED.qed(mol)
    fsp3 = rdMolDescriptors.CalcFractionCSP3(mol)
    formula = rdMolDescriptors.CalcMolFormula(mol)
    
    return {
        "formula": formula,
        "mw": round(mw, 2),
        "logp": round(logp, 2),
        "qed": round(qed_val, 4),
        "fsp3": round(fsp3, 3),
        "hbd": hbd,
        "hba": hba,
        "tpsa": round(tpsa, 2),
        "logs_solubility": round(logs_sol, 2)
    }

@app.get("/api/ayur-seeds")
def get_ayur_seeds():
    """Retrieves all 432 verified Ayurvedic phytochemical seed structures."""
    inventory_path = str(AYUR_SEEDS_PATH)
    try:
        with open(inventory_path, "r", encoding="utf-8") as f:
            seeds = json.load(f)
        return {"count": len(seeds), "results": seeds}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load inventory: {str(e)}")

@app.get("/api/seed-properties")
def get_seed_properties(smiles: str):
    """Calculates RDKit physicochemical properties for the given SMILES string."""
    try:
        props = get_rdkit_properties(smiles)
        return props
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid SMILES structure: {str(e)}")

@app.get("/api/generate-derivatives")
def generate_derivatives(smiles: str, count: int = 5):
    """Generates de novo derivatives from a starting seed SMILES using PhytoFormer."""
    global _PHYTOFORMER_CACHE
    try:
        if _PHYTOFORMER_CACHE is None:
            from ethnogen_nexus.models.phytoformer import PhytoFormer
            phytoformer = PhytoFormer()

            # Load weights if available
            weights_path = str(MODELS_CACHE_DIR / "phytoformer.pt")
            if os.path.exists(weights_path):
                phytoformer.load_weights(weights_path)
            _PHYTOFORMER_CACHE = phytoformer

        phytoformer = _PHYTOFORMER_CACHE
        derivatives = phytoformer.generate_batch(
            seed_smiles=smiles,
            batch_size=count,
            temperature=1.2,
            top_p=0.9,
            diversity_penalty=-2.0,
            dev_fallback=True
        )
        
        results = []
        for d_smiles in derivatives:
            try:
                props = get_rdkit_properties(d_smiles)
                results.append({
                    "smiles": d_smiles,
                    "properties": props
                })
            except Exception:
                continue
                
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/render-molecule")
def render_molecule(smiles: str):
    """Generates a highly-polished, dark-mode optimized 2D chemical structure SVG."""
    from rdkit import Chem
    from rdkit.Chem.Draw import rdMolDraw2D
    
    try:
        mol = Chem.MolFromSmiles(smiles)
        if not mol:
            raise HTTPException(status_code=400, detail="Invalid SMILES string")
        
        # Generate 2D coordinates
        Chem.rdDepictor.Compute2DCoords(mol)
        
        # Create SVG drawer (350px x 300px is ideal)
        drawer = rdMolDraw2D.MolDraw2DSVG(350, 300)
        
        # Setup dark mode drawing options
        opts = drawer.drawOptions()
        opts.backgroundColour = (0, 0, 0, 0)  # Transparent background
        opts.clearBackground = False
        opts.legendFontSize = 12
        opts.minFontSize = 10
        
        # The primary workbench is a white paper surface; keep structures
        # monochrome and legible instead of using the legacy dark palette.
        try:
            opts.useBWAtomPalette()
        except AttributeError:
            opts.updateAtomPalette({
                6: (0.08, 0.08, 0.08),
                1: (0.08, 0.08, 0.08),
            })
        opts.symbolColour = (0.08, 0.08, 0.08)
        opts.legendColour = (0.08, 0.08, 0.08)
        
        # Draw!
        drawer.DrawMolecule(mol)
        drawer.FinishDrawing()
        
        svg = drawer.GetDrawingText()
        from fastapi.responses import Response
        return Response(content=svg, media_type="image/svg+xml")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to render molecule: {str(e)}")

@app.get("/static/{asset_path:path}")
def serve_static_asset(asset_path: str):
    """Serves static assets from static/ with fallback to static/variants/."""
    for base_dir in (_STATIC_DIR, _STATIC_VARIANTS_DIR):
        candidate = (base_dir / asset_path).resolve()
        try:
            candidate.relative_to(base_dir)
        except ValueError:
            raise HTTPException(status_code=403, detail="Forbidden path")
        if candidate.is_file():
            return FileResponse(str(candidate))
    raise HTTPException(status_code=404, detail="Static asset not found.")

# Mount remaining static assets (CSS, JS)
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "static"))
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


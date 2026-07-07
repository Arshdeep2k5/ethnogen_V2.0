# src/ethnogen_nexus/api/server.py
import os
import sqlite3
import json
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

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
DB_PATH = os.path.abspath(os.path.join(os.getcwd(), "drugbank.db"))
start_write_worker(DB_PATH)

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

class QuarantineActionRequest(BaseModel):
    molecule_id: str
    action: str  # 'RELEASE' or 'DISCARD'

# # Background worker task to execute funnel run
def run_funnel_background_task(req: FunnelRunRequest):
    try:
        from ethnogen_nexus.run_discovery import run_pipeline
        run_pipeline(
            symptom=req.botanical_precursor,
            target_pdb=req.target_pdb_id,
            seed_smiles=req.seed_smiles,
            db_path=DB_PATH,
            is_cns_target=req.is_cns_target,
            batch_size=500
        )
    except Exception as e:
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

@app.get("/minimal")
def read_minimal():
    """Serves the Nord-Obsidian Minimalist Dashboard."""
    static_minimal = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "index_minimal.html"))
    if os.path.exists(static_minimal):
        return FileResponse(static_minimal)
    raise HTTPException(status_code=404, detail="Minimalist dashboard index_minimal.html not found.")

@app.get("/CGPT")
@app.get("/cgpt")
def read_cgpt():
    """Serves the CGPT Dashboard."""
    static_cgpt = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "index_CGPT.html"))
    if os.path.exists(static_cgpt):
        return FileResponse(static_cgpt)
    raise HTTPException(status_code=404, detail="CGPT dashboard index_CGPT.html not found.")

@app.get("/Claude")
@app.get("/claude")
def read_claude():
    """Serves the Claude Dashboard."""
    static_claude = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "index_Claude.html"))
    if os.path.exists(static_claude):
        return FileResponse(static_claude)
    raise HTTPException(status_code=404, detail="Claude dashboard index_Claude.html not found.")

@app.get("/dev")
def read_dev():
    """Serves the Development Dashboard."""
    static_dev = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "index_dev.html"))
    if os.path.exists(static_dev):
        return FileResponse(static_dev)
    raise HTTPException(status_code=404, detail="Development dashboard index_dev.html not found.")

@app.get("/phytochemical")
def read_phytochemical():
    """Serves the Phytochemical Database Visualizer."""
    static_phyto = os.path.abspath(os.path.join(os.path.dirname(__file__), "static", "index_phytochemical.html"))
    if os.path.exists(static_phyto):
        return FileResponse(static_phyto)
    raise HTTPException(status_code=404, detail="Phytochemical dashboard index_phytochemical.html not found.")

@app.get("/api/phytochemicals")
def get_phytochemicals():
    """Returns the full phytochemical inventory."""
    json_path = os.path.abspath(os.path.join(os.getcwd(), "ayur_phytochemical_inventory.json"))
    if os.path.exists(json_path):
        return FileResponse(json_path)
    raise HTTPException(status_code=404, detail="ayur_phytochemical_inventory.json not found.")

@app.post("/api/run-funnel")
def trigger_funnel_run(req: FunnelRunRequest, background_tasks: BackgroundTasks):
    """Triggers PhytoFormer S-0 de novo generation & S-1 to S-8 virtual screening in a background thread."""
    background_tasks.add_task(run_funnel_background_task, req)
    return {"status": "SUCCESS", "message": "Queued 500 de novo compounds generated via PhytoFormer for virtual screening."}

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
        return {"status": "SUCCESS", "message": f"Successfully updated molecule {req.molecule_id} status to {target_status}."}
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
    inventory_path = os.path.abspath(os.path.join(os.getcwd(), "ayur_phytochemical_inventory.json"))
    if not os.path.exists(inventory_path):
        inventory_path = "D:\\Ethnogen_V2\\ayur_phytochemical_inventory.json"
        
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
    try:
        from ethnogen_nexus.models.phytoformer import PhytoFormer
        phytoformer = PhytoFormer()
        
        # Load weights if available
        weights_path = os.path.abspath(os.path.join(os.getcwd(), "models_cache", "phytoformer.pt"))
        if os.path.exists(weights_path):
            phytoformer.load_weights(weights_path)
            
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
        
        # Light gray carbon atoms and bonds for dark theme visibility
        opts.updateAtomPalette({
            6: (0.9, 0.9, 0.9),  # Carbon
            1: (0.9, 0.9, 0.9),  # Hydrogen
        })
        opts.symbolColour = (0.9, 0.9, 0.9)
        opts.legendColour = (0.9, 0.9, 0.9)
        
        # Draw!
        drawer.DrawMolecule(mol)
        drawer.FinishDrawing()
        
        svg = drawer.GetDrawingText()
        from fastapi.responses import Response
        return Response(content=svg, media_type="image/svg+xml")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to render molecule: {str(e)}")

# Mount remaining static assets (CSS, JS)
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "static"))
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


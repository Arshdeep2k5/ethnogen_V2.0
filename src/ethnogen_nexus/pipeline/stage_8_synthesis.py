# src/ethnogen_nexus/pipeline/stage_8_synthesis.py
import json
from typing import Dict, Any, Optional
from rdkit import Chem
from rdkit.Contrib.SA_Score import sascorer
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.errors import handle_error
from ethnogen_nexus.routing.synthesis import ForwardVirtualSynthesis

def check_synthesis_route(
    mol_obj: MoleculeObject,
    seed_smiles: str
) -> dict:
    """
    Stage S-8: Retrosynthesis Routing.
    Evaluates whether the candidate molecule has a feasible synthetic route.
    """
    mol_id = mol_obj.molecule_id or "UNKNOWN"
    
    fvs_engine = ForwardVirtualSynthesis()
    route_success, steps, recipe = fvs_engine.find_route(mol_obj.smiles, seed_smiles)
    
    if not hasattr(mol_obj, "admet_safety_profiles") or mol_obj.admet_safety_profiles is None:
        mol_obj.admet_safety_profiles = {}
        
    if route_success:
        status = "SUCCESS_FVS"
        mol_obj.admet_safety_profiles["synthesis_path_status"] = status
        mol_obj.admet_safety_profiles["synthesis_steps"] = steps
        mol_obj.admet_safety_profiles["synthesis_recipe_json"] = json.dumps(recipe)
        mol_obj.admet_safety_profiles["sa_score"] = None
        print(f" -> [PASS] S-8: Found virtual synthesis route in {steps} steps.")
        return {"status": status, "steps": steps, "recipe": recipe, "sa_score": None}
    else:
        # Fallback to SAscore
        mol = Chem.MolFromSmiles(mol_obj.smiles)
        if mol is None:
            sa_score = 10.0
        else:
            try:
                sa_score = float(sascorer.calculateScore(mol))
            except Exception:
                sa_score = 10.0
                
        mol_obj.admet_safety_profiles["sa_score"] = sa_score
        
        if sa_score <= 4.0:
            status = "SUCCESS_HEURISTIC"
            mol_obj.admet_safety_profiles["synthesis_path_status"] = status
            mol_obj.admet_safety_profiles["synthesis_steps"] = 0
            mol_obj.admet_safety_profiles["synthesis_recipe_json"] = json.dumps([])
            print(f" -> [PASS] S-8: Accessible via heuristic fallback (SA score: {sa_score:.4f}).")
            return {"status": status, "steps": 0, "recipe": [], "sa_score": sa_score}
        else:
            status = "NOT_FOUND"
            mol_obj.admet_safety_profiles["synthesis_path_status"] = status
            print(f" -> [REJECT] S-8: No path found and SA score too high ({sa_score:.4f} > 4.0).")
            err = handle_error(
                code="ERR-SYN-001",
                module="stage_8_synthesis",
                message=f"No synthetically accessible path found within 3 steps and SA score ({sa_score:.4f}) > 4.0.",
                molecule_id=mol_id
            )
            raise err

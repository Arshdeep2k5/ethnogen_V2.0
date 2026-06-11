# src/ethnogen_nexus/pipeline/stage_8_synthesis.py
import json
from typing import Dict, Any, Optional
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
        
    status = "SUCCESS_FVS" if route_success else "NOT_FOUND"
    mol_obj.admet_safety_profiles["synthesis_path_status"] = status
    
    if route_success:
        mol_obj.admet_safety_profiles["synthesis_steps"] = steps
        mol_obj.admet_safety_profiles["synthesis_recipe_json"] = json.dumps(recipe)
        print(f" -> [PASS] S-8: Found virtual synthesis route in {steps} steps.")
        return {"status": status, "steps": steps, "recipe": recipe}
    else:
        print(" -> [REJECT] S-8: No synthetically accessible path found.")
        err = handle_error(
            code="ERR-SYN-001",
            module="stage_8_synthesis",
            message="No synthetically accessible path found within 3 steps.",
            molecule_id=mol_id
        )
        raise err

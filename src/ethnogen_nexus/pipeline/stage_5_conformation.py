# src/ethnogen_nexus/pipeline/stage_5_conformation.py
import numpy as np
from typing import Tuple, Optional
from rdkit import Chem
from rdkit.Chem import AllChem, rdDistGeom
from rdkit.Geometry import Point3D

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.errors import handle_error, log_error, SoftFailError

def generate_pocket_conformation(
    mol_obj: MoleculeObject, 
    pocket_anchor: Tuple[float, float, float]
) -> MoleculeObject:
    """
    Stage S-5: 3D Conformation Generation (ETKDG)
    Conditions conformer sampling on a distance constraint matrix derived from the binding pocket
    bounding box (pocket_anchor ± 12Å), followed by a brief MMFF94 energy minimization.
    
    If embedding fails after 3 attempts, flags CONFORMER_FAILURE in safety_flags, logs the
    error via handle_error, sets conformer_3d to None, and raises SoftFailError.
    """
    mol_id = mol_obj.molecule_id or "UNKNOWN"
    smiles = mol_obj.smiles
    
    # 1. Initialize molecule from SMILES
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        mol_obj.safety_flags["CONFORMER_FAILURE"] = 1
        mol_obj.conformer_3d = None
        err = handle_error(
            code="ERR-3D-001",
            module="conformation",
            message=f"Failed to parse SMILES string '{smiles}'",
            molecule_id=mol_id,
            details={"smiles": smiles}
        )
        raise err

    # Add hydrogens for realistic MMFF optimization and realistic conformer shape
    mol = Chem.AddHs(mol)
    success_etkdg = False
    
    # 2. Conformer embedding retry loop (up to 3 times)
    for attempt in range(3):
        try:
            # Create copy for distance geometry embedding with dummy atom
            rw_mol = Chem.RWMol(mol)
            N = rw_mol.GetNumAtoms()
            
            # Add dummy atom (Carbon, atomic num 6) and bond it to atom 0 using a DATIVE bond
            # DATIVE bonds do not violate the valence rules of atom 0
            rw_mol.AddAtom(Chem.Atom(6))
            rw_mol.AddBond(0, N, Chem.BondType.DATIVE)
            rw_mol.UpdatePropertyCache(strict=False)
            
            # Get bounds matrix and modify bounds to the dummy atom
            bm = rdDistGeom.GetMoleculeBoundsMatrix(rw_mol)
            # Enforce that all atoms in the molecule are within 12.0 Å of the dummy atom N
            bm[:N, N] = 12.0
            bm[N, :N] = 0.0
            
            # Set up embedding parameters
            params = AllChem.ETKDGv3()
            params.randomSeed = 0xf00d + attempt
            params.SetBoundsMat(bm)
            
            # Embed molecule
            conf_id = AllChem.EmbedMolecule(rw_mol, params)
            if conf_id >= 0:
                conf = rw_mol.GetConformer(conf_id)
                
                # Extract dummy coordinates and calculate translation vector
                d_pos = conf.GetAtomPosition(N)
                dummy_coords = np.array([d_pos.x, d_pos.y, d_pos.z])
                anchor = np.array(pocket_anchor)
                T = anchor - dummy_coords
                
                # Create conformation for original molecule (without dummy atom) and translate it
                new_conf = Chem.Conformer(mol.GetNumAtoms())
                for i in range(mol.GetNumAtoms()):
                    pos = conf.GetAtomPosition(i)
                    new_conf.SetAtomPosition(i, Point3D(pos.x + T[0], pos.y + T[1], pos.z + T[2]))
                    
                mol.AddConformer(new_conf, assignId=True)
                
                # Run mandatory MMFF94 optimization
                opt_res = AllChem.MMFFOptimizeMolecule(mol, maxIters=500)
                # Note: opt_res can be 0 (success), 1 (not converged, still valid), or -1 (unsupported atom types).
                
                success_etkdg = True
                break
        except Exception as e:
            # Log individual attempt failure, but continue loop
            log_error(
                code="ERR-3D-001",
                module="conformation",
                message=f"Attempt {attempt + 1}/3 failed for SMILES '{smiles}': {e}",
                molecule_id=mol_id,
                details={"attempt": attempt + 1, "error": str(e)}
            )
            
    if success_etkdg:
        mol_obj.conformer_3d = mol
        # Make sure CONFORMER_FAILURE is cleared or set to 0 if it was there
        if "CONFORMER_FAILURE" in mol_obj.safety_flags:
            mol_obj.safety_flags["CONFORMER_FAILURE"] = 0
        return mol_obj
    else:
        mol_obj.safety_flags["CONFORMER_FAILURE"] = 1
        mol_obj.conformer_3d = None
        err = handle_error(
            code="ERR-3D-001",
            module="conformation",
            message="ETKDG embedding failed after 3 attempts",
            molecule_id=mol_id,
            details={"smiles": smiles}
        )
        raise err

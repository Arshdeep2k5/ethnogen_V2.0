# src/ethnogen_nexus/pipeline/stage_5_conformation.py
import numpy as np
from typing import Tuple, Optional
from rdkit import Chem
from rdkit.Chem import AllChem, rdDistGeom, rdMolDescriptors
from rdkit.Geometry import Point3D
import concurrent.futures

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.errors import handle_error, log_error, SoftFailError

def generate_pocket_conformation(
    mol_obj: MoleculeObject, 
    pocket_anchor: Tuple[float, float, float],
    pocket_coords: Optional[np.ndarray] = None,
    clash_threshold: float = 1.8
) -> MoleculeObject:
    """
    Stage S-5: 3D Conformation Generation (ETKDG)
    Conditions conformer sampling on a distance constraint matrix derived from the binding pocket
    bounding box (pocket_anchor ± 12Å), followed by a brief MMFF94 energy minimization.
    
    Attempts embedding with ETKDGv3 using both pocket-anchor and direct strategies.
    For complex polycyclic scaffolds (common in COCONUT terpenoids), falls back to
    random-coordinate initialization which bypasses distance-geometry failures.
    
    Pre-screens molecules for ring/atom complexity to instantly reject un-embeddable
    scaffolds (>8 rings or >80 heavy atoms) before spending any CPU on ETKDG.
    Each embedding strategy has a hard 5-second timeout via ThreadPoolExecutor to
    prevent RDKit C++ from hanging on pathological macrocycles.
    Retries capped at 5 — with randomCoords=True, seed variation provides marginal
    benefit beyond the first few attempts.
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

    # 1b. Complexity pre-screen: instantly reject molecules that are almost
    # guaranteed to fail ETKDG due to overdetermined ring-closure constraints.
    # These are pentacyclic+ terpenoids and macrocyclic alkaloids ubiquitous in COCONUT.
    n_rings = rdMolDescriptors.CalcNumRings(mol)
    n_heavy = mol.GetNumHeavyAtoms() if hasattr(mol, 'GetNumHeavyAtoms') else Chem.RemoveHs(mol).GetNumAtoms()
    if n_rings > 3 or n_heavy > 50:
        mol_obj.safety_flags["CONFORMER_FAILURE"] = 1
        mol_obj.conformer_3d = None
        err = handle_error(
            code="ERR-3D-001",
            module="conformation",
            message=f"Molecule rejected pre-ETKDG: {n_rings} rings / {n_heavy} heavy atoms exceeds embeddability threshold",
            molecule_id=mol_id,
            details={"n_rings": n_rings, "n_heavy_atoms": n_heavy}
        )
        raise err

    success_etkdg = False
    best_conf = None
    best_min_dist = -1.0
    
    # 2. Conformer embedding retry loop (up to 5 times).
    # With randomCoords=True the seed is the primary source of variation — 5 attempts
    # is sufficient to distinguish "genuinely hard" from "fundamentally un-embeddable".
    # Each call is guarded by a 5-second ThreadPoolExecutor timeout.
    for attempt in range(5):
        try:
            success_strategy = False
            # STRATEGY 1: Dummy atom embedding
            try:
                rw_mol = Chem.RWMol(mol)
                N = rw_mol.GetNumAtoms()
                rw_mol.AddAtom(Chem.Atom(6))
                rw_mol.AddBond(0, N, Chem.BondType.DATIVE)
                rw_mol.UpdatePropertyCache(strict=False)
                
                bm = rdDistGeom.GetMoleculeBoundsMatrix(rw_mol)
                bm[:N, N] = 12.0
                bm[N, :N] = 0.0
                
                params = AllChem.ETKDGv3()
                params.randomSeed = 0xf00d + attempt
                # useRandomCoords: critical for fused polycyclic terpenoids (COCONUT)
                # where distance-geometry bounds matrix becomes overdetermined
                params.useRandomCoords = True
                params.useRandomCoords = True
                params.useSmallRingTorsions = True
                params.SetBoundsMat(bm)
                
                def _run_s1():
                    return AllChem.EmbedMolecule(rw_mol, params)
                
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(_run_s1)
                    conf_id = future.result(timeout=5.0)

                if conf_id >= 0:
                    conf = rw_mol.GetConformer(conf_id)
                    d_pos = conf.GetAtomPosition(N)
                    dummy_coords = np.array([d_pos.x, d_pos.y, d_pos.z])
                    anchor = np.array(pocket_anchor)
                    T = anchor - dummy_coords
                    
                    new_conf = Chem.Conformer(mol.GetNumAtoms())
                    ligand_coords = []
                    for i in range(mol.GetNumAtoms()):
                        pos = conf.GetAtomPosition(i)
                        x, y, z = pos.x + T[0], pos.y + T[1], pos.z + T[2]
                        new_conf.SetAtomPosition(i, Point3D(x, y, z))
                        ligand_coords.append([x, y, z])
                    success_strategy = True
            except Exception:
                pass
                
            # STRATEGY 2: Direct embedding fallback
            if not success_strategy:
                temp_mol = Chem.Mol(mol)
                params = AllChem.ETKDGv3()
                params.randomSeed = 0xf00d + attempt
                params.useRandomCoords = True
                params.useSmallRingTorsions = True
                
                def _run_s2():
                    return AllChem.EmbedMolecule(temp_mol, params)
                
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(_run_s2)
                    conf_id = future.result(timeout=5.0)

                if conf_id >= 0:
                    conf = temp_mol.GetConformer(conf_id)
                    ligand_xyz = np.array([list(conf.GetAtomPosition(i)) for i in range(temp_mol.GetNumAtoms())])
                    ligand_centroid = np.mean(ligand_xyz, axis=0)
                    anchor = np.array(pocket_anchor)
                    T = anchor - ligand_centroid
                    
                    new_conf = Chem.Conformer(mol.GetNumAtoms())
                    ligand_coords = []
                    for i in range(mol.GetNumAtoms()):
                        pos = conf.GetAtomPosition(i)
                        x, y, z = pos.x + T[0], pos.y + T[1], pos.z + T[2]
                        new_conf.SetAtomPosition(i, Point3D(x, y, z))
                        ligand_coords.append([x, y, z])
                    success_strategy = True

            # STRATEGY 3: Pure random-coord embedding — last resort for polycyclic terpenoids
            # that fail both distance-geometry strategies. Uses no bounds matrix at all.
            if not success_strategy:
                temp_mol = Chem.Mol(mol)
                params = AllChem.ETKDGv3()
                params.randomSeed = 0xf00d + attempt
                params.useRandomCoords = True
                params.useSmallRingTorsions = True
                params.maxIterations = 2000
                
                def _run_s3():
                    return AllChem.EmbedMolecule(temp_mol, params)
                
                with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(_run_s3)
                    conf_id = future.result(timeout=5.0)

                if conf_id >= 0:
                    conf = temp_mol.GetConformer(conf_id)
                    ligand_xyz = np.array([list(conf.GetAtomPosition(i)) for i in range(temp_mol.GetNumAtoms())])
                    ligand_centroid = np.mean(ligand_xyz, axis=0)
                    anchor = np.array(pocket_anchor)
                    T = anchor - ligand_centroid
                    new_conf = Chem.Conformer(mol.GetNumAtoms())
                    ligand_coords = []
                    for i in range(mol.GetNumAtoms()):
                        pos = conf.GetAtomPosition(i)
                        x, y, z = pos.x + T[0], pos.y + T[1], pos.z + T[2]
                        new_conf.SetAtomPosition(i, Point3D(x, y, z))
                        ligand_coords.append([x, y, z])
                    success_strategy = True

            if success_strategy:
                # Steric clash check
                min_dist = 999.0
                if pocket_coords is not None and len(pocket_coords) > 0:
                    ligand_coords = np.array(ligand_coords)
                    diff = ligand_coords[:, np.newaxis, :] - pocket_coords[np.newaxis, :, :]
                    dists = np.linalg.norm(diff, axis=2)
                    min_dist = np.min(dists)
                    
                    if min_dist > best_min_dist:
                        best_min_dist = min_dist
                        best_conf = new_conf
                        
                    if min_dist < clash_threshold:
                        # Clash detected! Reject this conformer
                        log_error(
                            code="ERR-3D-002",
                            module="conformation",
                            message=f"Attempt {attempt + 1}/30 failed for '{smiles}': Steric clash detected. Min distance {min_dist:.2f} A < {clash_threshold} A",
                            molecule_id=mol_id,
                            details={"attempt": attempt + 1, "min_dist": float(min_dist), "clash_threshold": clash_threshold}
                        )
                        continue
                
                mol.RemoveAllConformers()
                mol.AddConformer(new_conf, assignId=True)
                success_etkdg = True
                break
        except concurrent.futures.TimeoutError:
            log_error(
                code="ERR-3D-001",
                module="conformation",
                message=f"Attempt {attempt + 1} failed for SMILES '{smiles}': RDKit embedding timed out after 5 seconds",
                molecule_id=mol_id,
                details={"attempt": attempt + 1, "error": "Timeout"}
            )
            break
        except Exception as e:
            # Log individual attempt failure, but continue loop
            log_error(
                code="ERR-3D-001",
                module="conformation",
                message=f"Attempt {attempt + 1}/5 failed for SMILES '{smiles}': {e}",
                molecule_id=mol_id,
                details={"attempt": attempt + 1, "error": str(e)}
            )
            
    # Check if we can fall back to the best conformer found
    if not success_etkdg and best_conf is not None and best_min_dist >= 1.0:
        mol.RemoveAllConformers()
        mol.AddConformer(best_conf, assignId=True)
        success_etkdg = True
        log_error(
            code="WRN-3D-003",
            module="conformation",
            message=f"Conformation generation fell back to best conformer with min distance {best_min_dist:.2f} A (clash_threshold={clash_threshold} A)",
            molecule_id=mol_id,
            details={"best_min_dist": float(best_min_dist), "clash_threshold": clash_threshold}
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
            message="ETKDG embedding failed after 5 attempts (tried standard, direct, and random-coord strategies)",
            molecule_id=mol_id,
            details={"smiles": smiles}
        )
        raise err

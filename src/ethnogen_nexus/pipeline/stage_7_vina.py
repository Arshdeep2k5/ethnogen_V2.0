# src/ethnogen_nexus/pipeline/stage_7_vina.py
import os
import sys
import shutil
import subprocess
import tempfile
from typing import Tuple, Optional, Dict, Any
from rdkit import Chem

from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.device_config import resolve_config
from ethnogen_nexus.core.errors import handle_error, log_error, SoftFailError, HardStopError
from ethnogen_nexus.database.connection import get_connection

def write_ligand_pdbqt(mol: Chem.Mol, path: str):
    """Translates RDKit conformer_3d coordinates and atoms into a basic PDBQT ligand file."""
    pdb_block = Chem.MolToPDBBlock(mol)
    pdbqt_lines = []
    pdbqt_lines.append("ROOT")
    
    for line in pdb_block.splitlines():
        if line.startswith("ATOM") or line.startswith("HETATM"):
            # Extract element from PDB format (cols 77-78) or fallback to atom name parsing
            element = line[76:78].strip()
            if not element:
                name = line[12:16].strip()
                element = "".join([c for c in name if c.isalpha()])[:2]
            
            # AutoDock 4 atom types: Cl, Br are title case; C, N, O, S, P, F, I, H are uppercase.
            if element.upper() in ["CL", "BR"]:
                ad_type = element.capitalize()
            else:
                ad_type = element.upper()
            
            # PDBQT format:
            # - cols 1-54: standard coordinate information from PDB
            # - cols 71-76: charge (+0.000)
            # - cols 79-80: AD4 atom type (element symbol)
            base_part = line[:54]
            padded_part = base_part.ljust(70)
            charge_str = " +0.000"
            type_str = f" {ad_type.ljust(2)}"
            pdbqt_lines.append(padded_part + charge_str + " " + type_str)
            
    pdbqt_lines.append("ENDROOT")
    pdbqt_lines.append("TORSDOF 0")
    
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(pdbqt_lines) + "\n")

def prepare_receptor_pdbqt(clean_pdb_path: str, pdbqt_path: str):
    """Formats the cleaned target PDB into a PDBQT receptor format."""
    with open(clean_pdb_path, "r", encoding="utf-8") as f:
        pdb_lines = f.readlines()
        
    pdbqt_lines = []
    for line in pdb_lines:
        if line.startswith("ATOM") or line.startswith("HETATM"):
            element = line[76:78].strip()
            if not element:
                name = line[12:16].strip()
                element = "".join([c for c in name if c.isalpha()])[:2]
            element = element.capitalize()
            base_part = line[:54]
            padded_part = base_part.ljust(70)
            charge_str = " +0.000"
            type_str = f" {element.ljust(2)}"
            pdbqt_lines.append(padded_part + charge_str + " " + type_str)
        elif line.startswith("TER") or line.startswith("ENDMDL") or line.startswith("END"):
            pdbqt_lines.append(line.strip())
            
    with open(pdbqt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(pdbqt_lines) + "\n")

def parse_vina_output(stdout: str, output_pdbqt_path: Optional[str] = None) -> float:
    """Parses binding affinity (delta_G in kcal/mol) from Vina output table or PDBQT file."""
    # Option 1: Parse from the output PDBQT file if present
    if output_pdbqt_path and os.path.exists(output_pdbqt_path):
        try:
            with open(output_pdbqt_path, "r", encoding="utf-8") as f:
                for line in f:
                    if "REMARK VINA RESULT:" in line:
                        parts = line.split()
                        # parts is: ['REMARK', 'VINA', 'RESULT:', '-8.5', '0.000', '0.000']
                        return float(parts[3])
        except Exception:
            pass
            
    # Option 2: Parse from stdout table
    lines = stdout.splitlines()
    for line in lines:
        parts = line.split()
        if len(parts) >= 4 and parts[0].isdigit() and parts[0] == "1":
            try:
                return float(parts[1])
            except ValueError:
                pass
                
    raise ValueError("Failed to extract binding affinity from AutoDock Vina output.")

def run_vina_docking(
    mol_obj: MoleculeObject,
    pocket_anchor: Tuple[float, float, float],
    target_pdb_id: str,
    db_path: Optional[str] = None,
    mock_mode: bool = False,
    mock_vina_score: Optional[float] = None,
    threshold: float = -8.0
) -> float:
    """
    Stage S-7: AutoDock Vina Verification.
    
    1. Check is_metalloprotein from SQLite target cache.
    2. Route to AutoDock4-Zn if metalloprotein is detected (CHG-12).
    3. Generate PDBQT files for both ligand and receptor.
    4. Run vina subprocess and parse best affinity score (delta_G).
    5. Reject if delta_G > threshold kcal/mol, otherwise save score and continue.
    """
    mol_id = mol_obj.molecule_id or "UNKNOWN"
    target_pdb_id = target_pdb_id.strip().upper()
    
    # 1. Fetch metadata from SQLite
    is_metalloprotein = False
    from ethnogen_nexus.core.config import DB_PATH, VINA_BIN, AD4_ZN_BIN, CLEANED_TARGETS_DIR
    if db_path is None:
        db_path = str(DB_PATH)
    db_path = os.path.abspath(db_path)
    if os.path.exists(db_path):
        try:
            conn = get_connection(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT is_metalloprotein FROM protein_embedding_cache WHERE pdb_id = ?", (target_pdb_id,))
            row = cursor.fetchone()
            conn.close()
            if row:
                is_metalloprotein = bool(row[0])
        except Exception as e:
            print(f"[STAGE S-7 WARNING] Failed to query is_metalloprotein: {e}")

    # 2. Config & Binary Resolution
    if is_metalloprotein:
        ad4_candidate = str(AD4_ZN_BIN)
        vina_candidate = str(VINA_BIN)
        ad4_resolved = shutil.which(ad4_candidate) or (os.path.abspath(ad4_candidate) if os.path.exists(ad4_candidate) else None)
        std_resolved = shutil.which(vina_candidate) or (os.path.abspath(vina_candidate) if os.path.exists(vina_candidate) else None)

        ad4_distinct = False
        if ad4_resolved and os.path.exists(ad4_resolved):
            if std_resolved and os.path.exists(std_resolved):
                try:
                    import hashlib
                    with open(ad4_resolved, "rb") as f1, open(std_resolved, "rb") as f2:
                        h1 = hashlib.sha256(f1.read()).hexdigest()
                        h2 = hashlib.sha256(f2.read()).hexdigest()
                    ad4_distinct = (h1 != h2)
                except Exception:
                    ad4_distinct = False
            else:
                ad4_distinct = True

        if ad4_resolved and ad4_distinct:
            vina_binary = ad4_resolved
            vina_binary_used = "autodock4_zn"
            print(f"[STAGE S-7] Metalloprotein detected for target {target_pdb_id}. Routing to AutoDock4-Zn.")
        else:
            if ad4_resolved and not ad4_distinct:
                warn_msg = (
                    f"AutoDock4-Zn binary '{ad4_candidate}' is byte-identical to standard Vina '{vina_candidate}'. "
                    f"Falling back to standard Vina."
                )
            else:
                warn_msg = (
                    f"AutoDock4-Zn binary '{ad4_candidate}' is not installed or not in PATH. "
                    f"Falling back to standard Vina."
                )
            log_error(
                code="ERR-VNA-003",
                module="stage_7_vina",
                message=warn_msg,
                molecule_id=mol_id
            )
            print(f" -> [METALLOPROTEIN ROUTING WARNING] {warn_msg}")
            vina_binary = vina_candidate
            vina_binary_used = "vina_std_fallback"
    else:
        vina_binary = str(VINA_BIN)
        vina_binary_used = "vina"
        
    # Check if binary is missing (when mock_mode is False)
    if not mock_mode:
        binary_resolved = shutil.which(vina_binary) or (os.path.exists(vina_binary) and os.path.abspath(vina_binary))
            
        if not binary_resolved:
            # Check if setup_vina can download it now
            print(f"[STAGE S-7] Vina binary '{vina_binary}' not found. Attempting autonomous download...")
            from ethnogen_nexus.core.setup_vina import setup_vina
            if setup_vina() and os.path.exists(str(VINA_BIN)):
                vina_binary = str(VINA_BIN)
                binary_resolved = True
            else:
                # HARD STOP for standard target binary missing
                err = handle_error(
                    code="ERR-VNA-002",
                    module="stage_7_vina",
                    message=f"Vina binary '{vina_binary}' was not found at configured path.",
                    molecule_id=mol_id,
                    hard_stop=True
                )
                raise err

    # 3. Execution (Mock or Subprocess)
    vina_score = None
    if mock_mode:
        # Use mocked score if provided, else default to -8.5 (passes)
        vina_score = mock_vina_score if mock_vina_score is not None else -8.5
        print(f"[STAGE S-7 MOCK] Bypassing subprocess execution. Returning mocked delta_G = {vina_score:.2f} kcal/mol.")
    else:
        # Resolve cleaned receptor PDB
        clean_pdb_path = os.path.abspath(CLEANED_TARGETS_DIR / f"{target_pdb_id.lower()}_clean.pdb")
        if not os.path.exists(clean_pdb_path):
            # Try root file
            clean_pdb_path = os.path.abspath(f"{target_pdb_id}.pdb")
            if not os.path.exists(clean_pdb_path):
                err = handle_error(
                    code="ERR-PDB-003",
                    module="stage_7_vina",
                    message=f"Cleaned target PDB missing at: {clean_pdb_path}",
                    molecule_id=mol_id,
                    hard_stop=True
                )
                raise err
                
        # Perform docking within a secure temp directory to protect workspace file health
        with tempfile.TemporaryDirectory() as tmpdir:
            receptor_pdbqt = os.path.join(tmpdir, "receptor.pdbqt")
            ligand_pdbqt = os.path.join(tmpdir, "ligand.pdbqt")
            output_pdbqt = os.path.join(tmpdir, "output.pdbqt")
            
            try:
                # Prepare receptor and ligand files
                prepare_receptor_pdbqt(clean_pdb_path, receptor_pdbqt)
                write_ligand_pdbqt(mol_obj.conformer_3d, ligand_pdbqt)
            except Exception as e:
                err = handle_error(
                    code="ERR-3D-001",
                    module="stage_7_vina",
                    message=f"Failed to prepare input PDBQT files: {e}",
                    molecule_id=mol_id
                )
                raise err
                
            # Construct Vina subprocess call
            cmd = [
                vina_binary,
                "--receptor", receptor_pdbqt,
                "--ligand", ligand_pdbqt,
                "--center_x", f"{pocket_anchor[0]:.4f}",
                "--center_y", f"{pocket_anchor[1]:.4f}",
                "--center_z", f"{pocket_anchor[2]:.4f}",
                "--size_x", "20",
                "--size_y", "20",
                "--size_z", "20",
                "--exhaustiveness", "8",
                "--out", output_pdbqt
            ]
            
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, check=True)
                vina_score = parse_vina_output(result.stdout, output_pdbqt)
            except subprocess.CalledProcessError as e:
                err = handle_error(
                    code="ERR-VNA-001",
                    module="stage_7_vina",
                    message=f"Vina subprocess failed with code {e.returncode}: {e.stderr}",
                    molecule_id=mol_id,
                    details={"stdout": e.stdout}
                )
                raise err
            except Exception as e:
                err = handle_error(
                    code="ERR-VNA-001",
                    module="stage_7_vina",
                    message=f"Failed during Vina docking run: {e}",
                    molecule_id=mol_id
                )
                raise err

    # 4. Save and Validate Gate
    if not hasattr(mol_obj, "admet_safety_profiles") or mol_obj.admet_safety_profiles is None:
        mol_obj.admet_safety_profiles = {}
        
    mol_obj.admet_safety_profiles["vina_docking_score"] = vina_score
    mol_obj.admet_safety_profiles["vina_binary_used"] = vina_binary_used
    
    # Calculate prediction divergence if predicted_pkd is present
    if "predicted_pkd" in mol_obj.admet_safety_profiles:
        pred_pkd = mol_obj.admet_safety_profiles["predicted_pkd"]
        THERMODYNAMIC_PKD_FACTOR = 1.3633  # -RT ln(10) at 298.15K in kcal/mol
        vina_pkd = -vina_score / THERMODYNAMIC_PKD_FACTOR
        divergence = abs(pred_pkd - vina_pkd)
        mol_obj.admet_safety_profiles["prediction_divergence"] = divergence
        # Determine active learning status quarantine flag (divergence > 2.0)
        al_status = "ANOMALY_QUARANTINE" if divergence > 2.0 else "VERIFIED"
        mol_obj.admet_safety_profiles["al_status"] = al_status
        print(f"[STAGE S-7] EGNN pKd: {pred_pkd:.2f}, Vina pKd: {vina_pkd:.2f}, delta = {divergence:.2f} ({al_status})")
        
    # Rejection Threshold check
    if vina_score > threshold:
        print(f" -> [REJECT] S-7: Vina delta_G {vina_score:.2f} kcal/mol fails threshold {threshold}.")
        raise SoftFailError(
            code="FAIL-S7-001",
            message=f"Vina docking score {vina_score:.2f} kcal/mol is worse than the required {threshold} threshold."
        )

    print(f" -> [PASS] S-7: Vina delta_G {vina_score:.2f} kcal/mol meets threshold {threshold}.")
    return vina_score

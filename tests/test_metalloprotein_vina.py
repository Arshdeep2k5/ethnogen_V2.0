import os
import sys
import logging

# Add src to pythonpath so ethnogen_nexus can be imported
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from ethnogen_nexus.core.config import DB_PATH, resolve_target_pdb
from ethnogen_nexus.core.errors import SoftFailError
from ethnogen_nexus.core.molecule_object import MoleculeObject
from ethnogen_nexus.core.target_ingestor import TargetIngestor
from ethnogen_nexus.database.connection import start_write_worker, shutdown_write_worker
from ethnogen_nexus.pipeline.stage_5_conformation import generate_pocket_conformation
from ethnogen_nexus.pipeline.stage_7_vina import run_vina_docking

logging.basicConfig(level=logging.INFO)


def test_metalloprotein_vina():
    print("Testing Metalloprotein (5KIR) AutoDock4-Zn Physical Vina Simulation...")

    db_path = os.path.abspath(os.environ.get("DB_PATH", str(DB_PATH)))
    pdb_path = resolve_target_pdb("5KIR.pdb")

    start_write_worker(db_path)
    try:
        # 1. Ingest 5KIR
        ingestor = TargetIngestor(db_path=db_path)
        target_info = ingestor.ingest_target(pdb_id="5KIR", pdb_path=pdb_path)

        print(f"Is Metalloprotein? {target_info['is_metalloprotein']}")
        print(f"Pocket Anchor: {target_info['pocket_anchor']}")

        # 2. Build Curcumin Graph
        # Curcumin canonical SMILES
        curcumin_smi = "COC1=C(C=CC(=C1)/C=C/C(=O)CC(=O)/C=C/C2=CC(=C(C=C2)O)OC)O"
        mol = MoleculeObject(smiles=curcumin_smi)
        generate_pocket_conformation(mol, target_info["pocket_anchor"])
        assert mol.conformer_3d is not None, "Failed to generate 3D conformer for Curcumin."

        print("Curcumin 3D Conformer generated.")

        # 3. Run un-mocked Vina on 5KIR
        try:
            vina_score = run_vina_docking(
                mol_obj=mol,
                target_pdb_id="5KIR",
                pocket_anchor=target_info["pocket_anchor"],
                db_path=db_path,
                threshold=-7.0,
                mock_mode=False,
            )
            assert isinstance(vina_score, float)
            print(f"\n==============================")
            print(f"SUCCESS! Authentic Physical Vina Score (AD4-Zn): {vina_score:.2f} kcal/mol")
            print(f"==============================")
        except SoftFailError:
            assert "vina_docking_score" in mol.admet_safety_profiles, "SoftFailError without recorded Vina score"
            recorded_score = mol.admet_safety_profiles["vina_docking_score"]
            assert isinstance(recorded_score, float) and recorded_score < 0, f"Invalid Vina score: {recorded_score}"
            print(f"Vina soft-failed threshold with recorded score: {recorded_score:.2f} kcal/mol")
    finally:
        shutdown_write_worker()


if __name__ == "__main__":
    test_metalloprotein_vina()

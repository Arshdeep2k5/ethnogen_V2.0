import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from ethnogen_nexus.core.target_ingestor import TargetIngestor
from ethnogen_nexus.database.connection import start_write_worker

WORKSPACE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(WORKSPACE, "drugbank.db")

from ethnogen_nexus.core.config import resolve_target_pdb

targets = [
    ("6LU7", resolve_target_pdb("6LU7.pdb")),
    ("5KIR", resolve_target_pdb("5KIR.pdb")),
    ("1HSG", resolve_target_pdb("1hsg.pdb")),
    ("4EY7", resolve_target_pdb("4EY7.pdb")),
    ("5I6X", resolve_target_pdb("5i6x.pdb")),
    ("5IRZ", resolve_target_pdb("5IRZ.pdb")),
    ("6E3Y", resolve_target_pdb("6E3Y.pdb")),
    ("6X3S", resolve_target_pdb("6X3S.pdb")),
]

def main():
    print("============================================================")
    print("  EthnoGen Nexus v2.1 — Batch Target Ingestion")
    print("============================================================")
    
    start_write_worker(DB_PATH)
    ingestor = TargetIngestor(db_path=DB_PATH, cache_dir=os.path.join(WORKSPACE, "protein_embedding_cache"), cleaned_dir=os.path.join(WORKSPACE, "cleaned_targets"))
    
    for pdb_id, pdb_path in targets:
        try:
            print(f"\n>>> Ingesting {pdb_id} from {pdb_path}...")
            info = ingestor.ingest_target(pdb_id=pdb_id, pdb_path=pdb_path)
            print(f"    Success: Anchor {info['pocket_anchor']} | Metalloprotein: {info['is_metalloprotein']}")
        except Exception as e:
            print(f"    Failed to ingest {pdb_id}: {e}")

if __name__ == "__main__":
    main()

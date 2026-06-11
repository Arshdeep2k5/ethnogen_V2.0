import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from ethnogen_nexus.core.target_ingestor import TargetIngestor
from ethnogen_nexus.database.connection import start_write_worker

WORKSPACE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(WORKSPACE, "drugbank.db")

targets = [
    ("6LU7", os.path.join(WORKSPACE, "6LU7.pdb")),
    ("5KIR", os.path.join(WORKSPACE, "5KIR.pdb")),
    ("1HSG", os.path.join(WORKSPACE, "1hsg.pdb")),
    ("4EY7", os.path.join(WORKSPACE, "4EY7.pdb")),
    ("5I6X", os.path.join(WORKSPACE, "5i6x.pdb")),
    ("5IRZ", os.path.join(WORKSPACE, "5IRZ.pdb")),
    ("6E3Y", os.path.join(WORKSPACE, "6E3Y.pdb")),
    ("6X3S", os.path.join(WORKSPACE, "6X3S.pdb")),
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

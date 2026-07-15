import os
import sys
import sqlite3

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.core.config import DB_PATH

def test_db_schema():
    print(f"Testing DB Schema for {DB_PATH}...")
    assert os.path.exists(DB_PATH), "Database file does not exist!"
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if discovery_ledger exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='discovery_ledger';")
    assert cursor.fetchone() is not None, "Table 'discovery_ledger' is missing."
    
    # Check if synergy_pairs exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='synergy_pairs';")
    assert cursor.fetchone() is not None, "Table 'synergy_pairs' is missing."
    
    print("  [OK] Tables 'discovery_ledger' and 'synergy_pairs' exist.")
    conn.close()
    print("test_db_schema passed.\n")

if __name__ == "__main__":
    test_db_schema()

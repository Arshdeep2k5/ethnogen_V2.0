import sqlite3
import os

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

def check_db(name):
    path = os.path.join(WORKSPACE_ROOT, name)
    if os.path.exists(path):
        conn = sqlite3.connect(path)
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        print(f"Tables in {name}: {tables}")
        for t in tables:
            t_name = t[0]
            cols = conn.execute(f"PRAGMA table_info({t_name})").fetchall()
            print(f"  Columns in {t_name}: {[c[1] for c in cols]}")
        conn.close()
    else:
        print(f"{name} does not exist at {path}")

check_db("drugbank.db")
check_db("discovery_ledger.db")

import os
import sys

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.core.config import resolve_target_pdb

def test_resolve_target_pdb():
    targets = ["6LU7.pdb", "5KIR.pdb", "1HSG.pdb", "4EY7.pdb", "5I6X.pdb", "5IRZ.pdb", "6E3Y.pdb", "6X3S.pdb"]
    print("Testing resolve_target_pdb()...")
    for t in targets:
        path = resolve_target_pdb(t)
        assert os.path.exists(path), f"Target {t} not resolved properly or missing at {path}"
        print(f"  [OK] {t} -> {path}")
    print("test_resolve_target_pdb passed.\n")

if __name__ == "__main__":
    test_resolve_target_pdb()

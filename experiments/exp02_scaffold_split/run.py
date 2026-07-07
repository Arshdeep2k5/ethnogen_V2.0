import os
import sys

WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.splits.scaffold import scaffold_split
from experiments.runner import run_experiment

def main():
    exp_dir = os.path.dirname(os.path.abspath(__file__))
    run_experiment(
        exp_dir=exp_dir,
        split_fn=lambda df: scaffold_split(df, seed=42),
        config_desc="Experiment 02 - Bemis-Murcko Scaffold Split"
    )

if __name__ == "__main__":
    main()

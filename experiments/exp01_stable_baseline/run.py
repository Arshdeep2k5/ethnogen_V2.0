import os
import sys

# Insert paths to allow importing core modules
WORKSPACE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, WORKSPACE_ROOT)
sys.path.insert(0, os.path.join(WORKSPACE_ROOT, "src"))

from ethnogen_nexus.splits.random import random_split
from experiments.runner import run_experiment

def main():
    exp_dir = os.path.dirname(os.path.abspath(__file__))
    run_experiment(
        exp_dir=exp_dir,
        split_fn=lambda df: random_split(df, seed=42),
        config_desc="Experiment 01 - Random Split Baselines"
    )

if __name__ == "__main__":
    main()

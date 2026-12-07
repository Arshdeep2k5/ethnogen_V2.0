import argparse
import torch
import os
from pathlib import Path
from ethnogen_nexus.models.stable_egnn import StableEGNN
from ethnogen_nexus.core.config import MODELS_CACHE_DIR

PROTECTED_CHECKPOINT_NAME = "stable_egnn_v2.pt"
DEFAULT_CANDIDATE_NAME = "stable_egnn_v2_candidate.pt"


def resolve_output_path(out_path=None, overwrite_checkpoint: bool = False) -> Path:
    """Default to the candidate file; refuse to clobber the production checkpoint unless explicitly allowed."""
    out_path = Path(out_path) if out_path else Path(MODELS_CACHE_DIR) / DEFAULT_CANDIDATE_NAME
    if out_path.name == PROTECTED_CHECKPOINT_NAME and out_path.exists() and not overwrite_checkpoint:
        raise FileExistsError(
            f"Refusing to overwrite existing {out_path}. Pass --overwrite-checkpoint to allow this."
        )
    return out_path


def init_new_egnn(out_path=None, overwrite_checkpoint: bool = False):
    out_path = resolve_output_path(out_path, overwrite_checkpoint)
    print("Initializing structurally correct StableEGNN (9-dim protein features)...")
    model = StableEGNN(node_dim=9, hidden_dim=64, protein_dim=320, num_layers=3, fusion_mode="distance_masked")
    
    os.makedirs(out_path.parent, exist_ok=True)
    
    torch.save(model.state_dict(), out_path)
    print(f"Saved initialized weights to {out_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Initialize a fresh StableEGNN checkpoint.")
    parser.add_argument("--output", default=None, help="Output path (default: models_cache/stable_egnn_v2_candidate.pt)")
    parser.add_argument("--overwrite-checkpoint", action="store_true",
                        help="Allow overwriting an existing models_cache/stable_egnn_v2.pt")
    args = parser.parse_args()
    init_new_egnn(args.output, args.overwrite_checkpoint)

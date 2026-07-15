# src/ethnogen_nexus/core/config.py
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Define BASE_DIR dynamically as 4 levels above this file
# src/ethnogen_nexus/core/config.py -> parents[3] is the repository root
BASE_DIR = Path(__file__).resolve().parents[3]

# Load environment variables from the repository root .env file
dotenv_path = BASE_DIR / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path)
else:
    load_dotenv()

# Dynamic Paths resolution
# DB_PATH can be overriden via the DB_PATH environment variable
db_env_val = os.environ.get("DB_PATH")
if db_env_val:
    DB_PATH = Path(db_env_val).resolve()
else:
    DB_PATH = BASE_DIR / "drugbank.db"

# Vina directory and binaries
VINA_DIR = BASE_DIR / "bin"

is_windows = sys.platform.startswith("win")
if is_windows:
    VINA_BIN = VINA_DIR / "vina.exe"
    AD4_ZN_BIN = VINA_DIR / "autodock4_zn.exe"
else:
    VINA_BIN = VINA_DIR / "vina"
    AD4_ZN_BIN = VINA_DIR / "autodock4_zn"

# Models and Embeddings caches
MODELS_CACHE_DIR = BASE_DIR / "models_cache"
CLEANED_TARGETS_DIR = BASE_DIR / "cleaned_targets"
EMBEDDINGS_CACHE_DIR = BASE_DIR / "embeddings_cache"

# Target directories
TARGETS_SCREENING_DIR = BASE_DIR / "targets" / "screening"
TARGETS_ALPHAFOLD_DIR = BASE_DIR / "targets" / "alphafold"

def resolve_target_pdb(pdb_name: str) -> str:
    """
    Resolves target PDB path by searching workspace root, screening targets,
    and AlphaFold structure directories.
    """
    p = Path(pdb_name)
    if p.is_absolute() and p.exists():
        return str(p)
        
    # Check screening targets
    p_screen = TARGETS_SCREENING_DIR / pdb_name
    if p_screen.exists():
        return str(p_screen)
        
    # Check AlphaFold targets
    p_af = TARGETS_ALPHAFOLD_DIR / pdb_name
    if p_af.exists():
        return str(p_af)
        
    # Fallback to root level
    return str(BASE_DIR / pdb_name)

# Seed Libraries paths
AYUR_SEEDS_PATH = BASE_DIR / "ayur_phytochemical_inventory.json"
COCONUT_SEEDS_PATH = BASE_DIR / "src" / "ethnogen_nexus" / "data" / "coconut_phytochemical_inventory.json"

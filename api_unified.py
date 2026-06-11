import os
import sys

# Dynamically add the 'src' directory to Python's search path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

import uvicorn
from ethnogen_nexus.api.server import app

if __name__ == "__main__":
    print("[NEXUS] Starting EthnoGen Nexus v2.1.0 server...")
    uvicorn.run("ethnogen_nexus.api.server:app", host="0.0.0.0", port=8000, reload=False)

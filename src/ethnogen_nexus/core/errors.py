# src/ethnogen_nexus/core/errors.py
import os
import sys
import json
import datetime
from typing import Optional


# Global log file location
ERROR_LOG_PATH = "error_log.jsonl"

class EthnoGenError(Exception):
    """Base exception class for all EthnoGen Nexus errors."""
    def __init__(self, code: str, message: str, details: Optional[dict] = None):
        super().__init__(f"[{code}] {message}")
        self.code = code
        self.message = message
        self.details = details or {}

class HardStopError(EthnoGenError):
    """Errors that require immediately stopping execution (e.g. malformed PDB, missing binary)."""
    pass

class SoftFailError(EthnoGenError):
    """Recoverable errors that shouldn't crash the overall batch pipeline."""
    pass

def log_error(code: str, module: str, message: str, molecule_id: Optional[str] = None, details: Optional[dict] = None):
    """
    Appends an error entry in JSONL format to error_log.jsonl.
    Prints to standard error and routes behavior depending on severity.
    """
    timestamp = datetime.datetime.utcnow().isoformat() + "Z"
    log_entry = {
        "timestamp": timestamp,
        "error_code": code,
        "module": module,
        "molecule_id": molecule_id,
        "message": message,
        "details": details or {}
    }
    
    # Write to error_log.jsonl in append mode
    try:
        with open(ERROR_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(log_entry) + "\n")
    except Exception as e:
        print(f"[METADATA LOGGER FAIL] Could not write to {ERROR_LOG_PATH}: {e}", file=sys.stderr)
        
    print(f"[{code}] Error in module '{module}': {message}", file=sys.stderr)

def handle_error(code: str, module: str, message: str, molecule_id: Optional[str] = None, details: Optional[dict] = None, hard_stop: bool = False):
    """
    Central router for errors. If hard_stop is True, raises a HardStopError.
    Otherwise logs a SoftFailError without halting the pipeline.
    """
    log_error(code, module, message, molecule_id, details)
    if hard_stop:
        raise HardStopError(code, message, details)
    else:
        # Returns a token exception reference that upstream loops can handle
        return SoftFailError(code, message, details)

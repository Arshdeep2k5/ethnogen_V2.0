# src/ethnogen_nexus/database/connection.py
import sqlite3
import queue
import threading
from typing import Tuple, Any, Optional
from ethnogen_nexus.core.config import DB_PATH

_write_queue: queue.Queue = queue.Queue()
_worker_thread: Optional[threading.Thread] = None
_db_path_for_worker: Optional[str] = None

def get_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    Creates a new SQLite connection with performance-optimized PRAGMAs.
    MANDATORY for thread safety and preventing write locks.
    """
    if db_path is None:
        db_path = str(DB_PATH)
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")       # Prevent write-lock contention
    conn.execute("PRAGMA synchronous=NORMAL;")     # Balance safety vs. I/O speed
    conn.execute("PRAGMA cache_size=-64000;")      # 64MB page cache in RAM
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.row_factory = sqlite3.Row
    
    # Initialize schema tables if they do not exist
    # Read and run schema.sql from the same folder
    try:
        import os
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        if os.path.exists(schema_path):
            with open(schema_path, "r", encoding="utf-8") as f:
                conn.executescript(f.read())
            # Older workspaces predate run tracking. Add the nullable link in
            # place so the large discovery ledger and its WAL remain intact.
            columns = {row[1] for row in conn.execute("PRAGMA table_info(discovery_ledger)")}
            if "run_id" not in columns:
                conn.execute("ALTER TABLE discovery_ledger ADD COLUMN run_id TEXT")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_dl_run ON discovery_ledger(run_id)")
                conn.commit()
    except Exception as e:
        print(f"[DB CONNECTION WARNING] Could not run schema setup: {e}")
        
    return conn

def start_write_worker(db_path: Optional[str] = None):
    """Starts the single background worker thread for serialized DB writes."""
    global _worker_thread, _db_path_for_worker
    if _worker_thread is not None and _worker_thread.is_alive():
        return
    if db_path is None:
        db_path = str(DB_PATH)
    _db_path_for_worker = db_path
    _worker_thread = threading.Thread(target=_db_write_worker, args=(db_path,), daemon=True)
    _worker_thread.start()

def execute_write(sql: str, params: Tuple[Any, ...] = ()) -> threading.Event:
    """
    Pushes a write query into the queue for serialized execution.
    Returns a threading.Event that will be set when the write is completed.
    """
    result_event = threading.Event()
    _write_queue.put((sql, params, result_event))
    return result_event

def shutdown_write_worker():
    """Stops the background write worker thread cleanly."""
    global _worker_thread
    if _worker_thread is None:
        return
    _write_queue.put((None, (), None))
    _worker_thread.join()
    _worker_thread = None

def _db_write_worker(db_path: Optional[str] = None):
    """Background worker that serializes all SQLite write queries."""
    conn = get_connection(db_path)
    while True:
        item = _write_queue.get()
        if item is None:
            break
        sql, params, result_event = item
        if sql is None:
            _write_queue.task_done()
            break
        try:
            conn.execute(sql, params)
            conn.commit()
        except Exception as e:
            # Re-queue logic or error logging (SoftFail)
            from ethnogen_nexus.core.errors import handle_error
            handle_error("ERR-DB-001", "database", f"Write failed: {e}", details={"sql": sql, "params": str(params)})
        finally:
            if result_event:
                result_event.set()
            _write_queue.task_done()

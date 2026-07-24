"""Raw sqlite3 connection + schema for MiniTrack.

Plain sqlite3 from the standard library — no ORM, no server, no Docker.
"""
import sqlite3
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent.parent / "minitrack.db"

_SCHEMA = """
    CREATE TABLE IF NOT EXISTS tasks (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT    NOT NULL,
        description TEXT,
        priority    TEXT    NOT NULL DEFAULT 'medium',
        completed   INTEGER NOT NULL DEFAULT 0
    )
"""


def connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # Ensure the schema exists. Cheap (IF NOT EXISTS) and makes the app work
    # whether started via uvicorn or driven directly by a test client.
    conn.execute(_SCHEMA)
    return conn


def init_db(db_path: Path) -> None:
    with connect(db_path) as conn:
        conn.execute(_SCHEMA)

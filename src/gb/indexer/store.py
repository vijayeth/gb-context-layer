"""SQLite storage for commits + the FTS5 index used by BM25 retrieval.

Schema lives in PLAN.md § 8. Keep this module's `init_schema()` in lockstep with
that section.

To be implemented in session 2.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

from gb.config import DB_PATH, ensure_gb_home
from gb.models import Commit, Repo


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    ensure_gb_home()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn: sqlite3.Connection) -> None:
    """Create tables, indexes, and the FTS5 virtual table.

    Idempotent — safe to call on every gb startup.
    """
    raise NotImplementedError("Implemented in session 2 — see PLAN.md § 8")


def upsert_repo(conn: sqlite3.Connection, repo_path: Path) -> Repo:
    raise NotImplementedError("Implemented in session 2")


def upsert_commit(conn: sqlite3.Connection, commit: Commit) -> int:
    """Insert or update a commit + its files. Returns the commit's row id."""
    raise NotImplementedError("Implemented in session 2")


def latest_indexed_sha(conn: sqlite3.Connection, repo_id: int) -> str | None:
    """The newest commit SHA we've indexed for this repo, or None if empty."""
    raise NotImplementedError("Implemented in session 2")

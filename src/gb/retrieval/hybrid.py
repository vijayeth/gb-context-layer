"""Hybrid retrieval — rank fusion of BM25 + vector scores.

v1: this module just delegates to bm25.search(). Vector retrieval lands in v2.

The function signature is fixed at v1 so the MCP server and CLI don't need to
change when v2 ships.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime

from gb.models import CommitHit
from gb.retrieval import bm25


def search(
    conn: sqlite3.Connection,
    query: str,
    *,
    since: datetime | None = None,
    repo: str | None = None,
    author: str | None = None,
    limit: int = 20,
) -> list[CommitHit]:
    """Hybrid retrieval. v1 = BM25 only; v2 will add vector + RRF fusion."""
    return bm25.search(
        conn,
        query,
        since=since,
        repo=repo,
        author=author,
        limit=limit,
    )

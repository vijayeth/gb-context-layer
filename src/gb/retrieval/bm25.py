"""BM25 retrieval over the SQLite FTS5 index.

SQLite FTS5 uses BM25 by default for ranking, which means we get a battle-tested
implementation for free. We just need to query it and join back to the commits
table.

To be implemented in session 3.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime

from gb.models import CommitHit


def search(
    conn: sqlite3.Connection,
    query: str,
    *,
    since: datetime | None = None,
    repo: str | None = None,
    author: str | None = None,
    limit: int = 20,
) -> list[CommitHit]:
    """Run a BM25 search over indexed commits.

    Args:
        conn: open SQLite connection (use store.connect()).
        query: free-text query. Passed through to FTS5 with safe escaping.
        since: only return commits committed after this datetime.
        repo: filter to a specific repo name.
        author: filter to a specific author name or email.
        limit: max hits to return.

    Returns:
        Ranked list of CommitHit, highest BM25 score first.
    """
    raise NotImplementedError("Implemented in session 3 — see PLAN.md § 11")

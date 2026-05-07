"""Walk `git log` for a repo and emit Commit records.

Strategy: shell out to `git` (no GitPython dep). Use a custom --pretty format with
NUL separators so we can parse multi-line bodies safely, and --numstat for diff stats.

To be implemented in session 2. The shape is fixed here so downstream modules can
import the function signature.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from gb.models import Commit


def walk_commits(repo_path: Path, since_sha: str | None = None) -> Iterator[Commit]:
    """Yield Commit records for the given repo.

    Args:
        repo_path: absolute path to a git repository.
        since_sha: if provided, only yield commits newer than this SHA (incremental
            indexing). If None, walk the entire reachable history.
    """
    raise NotImplementedError("Implemented in session 2 — see PLAN.md § 11")

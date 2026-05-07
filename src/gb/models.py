"""Pydantic models shared across modules.

These are the data contracts. If a model changes, update PLAN.md § 8 (data model)
and PLAN.md § 9 (MCP tool surface) to match.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, Field


class Repo(BaseModel):
    """A git repository registered with gb."""

    id: int | None = None
    path: Path
    name: str
    added_at: datetime | None = None


class FileChange(BaseModel):
    """A single file changed in a commit."""

    path: str
    change_type: str = Field(description="A=added, M=modified, D=deleted, R=renamed")
    insertions: int | None = None
    deletions: int | None = None


class Commit(BaseModel):
    """A commit record as stored in SQLite."""

    id: int | None = None
    repo_id: int
    sha: str
    author_name: str
    author_email: str
    committed_at: datetime
    subject: str
    body: str | None = None
    files_changed: int
    insertions: int
    deletions: int
    files: list[FileChange] = Field(default_factory=list)


class CommitHit(BaseModel):
    """A retrieval result returned from search_work.

    This is what the MCP tool returns to Claude. The shape is intentionally rich
    so the calling LLM can synthesize a good answer without follow-up calls.
    """

    sha: str
    repo: str
    committed_at: datetime
    author_name: str
    subject: str
    body: str | None = None
    files: list[FileChange] = Field(default_factory=list)
    files_changed: int
    insertions: int
    deletions: int
    score: float = Field(description="BM25 score; higher is more relevant")

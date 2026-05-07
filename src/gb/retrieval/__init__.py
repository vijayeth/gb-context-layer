"""Retrieval — turns a query into ranked CommitHit records.

v1: BM25 only via SQLite FTS5.
v2: hybrid (BM25 + vector) via sqlite-vec + a local embedder.

See PLAN.md § 7 (architecture) and § 11 (phased plan).
"""

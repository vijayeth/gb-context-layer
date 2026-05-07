"""Smoke tests — verify the package imports and the CLI app is wired up.

Substantive test coverage starts in session 2 alongside the indexer.
"""

from __future__ import annotations

import gb
from gb.cli import app


def test_version_string() -> None:
    assert isinstance(gb.__version__, str)
    assert gb.__version__.count(".") >= 1


def test_cli_app_exists() -> None:
    assert app is not None
    assert app.info.name == "gb"

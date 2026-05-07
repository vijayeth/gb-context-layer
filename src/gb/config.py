"""Config + paths.

Owns ~/.gb/ — the on-disk home for everything gb stores.
"""

from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import tomli_w

GB_HOME = Path(os.environ.get("GB_HOME", Path.home() / ".gb"))
DB_PATH = GB_HOME / "db.sqlite"
CONFIG_PATH = GB_HOME / "config.toml"


@dataclass
class Config:
    """User-level configuration persisted at ~/.gb/config.toml."""

    repos: list[Path] = field(default_factory=list)
    """Absolute paths of registered repos."""

    @classmethod
    def load(cls) -> Config:
        if not CONFIG_PATH.exists():
            return cls()
        with CONFIG_PATH.open("rb") as f:
            data = tomllib.load(f)
        return cls(repos=[Path(p) for p in data.get("repos", [])])

    def save(self) -> None:
        ensure_gb_home()
        data = {"repos": [str(p) for p in self.repos]}
        with CONFIG_PATH.open("wb") as f:
            tomli_w.dump(data, f)


def ensure_gb_home() -> None:
    GB_HOME.mkdir(parents=True, exist_ok=True)

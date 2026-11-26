"""Runtime configuration. Everything is local; nothing here talks to the network."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

APP_DIR_NAME = "ds-archive"
DEV_ORIGINS = ("http://localhost:5173", "http://127.0.0.1:5173")
ALLOWED_HOSTS = ("localhost", "127.0.0.1")


def resolve_data_dir(env: dict[str, str] | None = None) -> Path:
    """DS_ARCHIVE_DATA_DIR, else $XDG_DATA_HOME/ds-archive, else ~/.local/share/ds-archive."""
    env = dict(os.environ) if env is None else env
    if override := env.get("DS_ARCHIVE_DATA_DIR"):
        return Path(override).expanduser()
    if xdg := env.get("XDG_DATA_HOME"):
        return Path(xdg).expanduser() / APP_DIR_NAME
    return Path.home() / ".local" / "share" / APP_DIR_NAME


@dataclass(frozen=True)
class Settings:
    data_dir: Path = field(default_factory=resolve_data_dir)
    allowed_origins: tuple[str, ...] = DEV_ORIGINS
    allowed_hosts: tuple[str, ...] = ALLOWED_HOSTS

    @property
    def db_path(self) -> Path:
        return self.data_dir / "library.db"

    @property
    def database_url(self) -> str:
        return f"sqlite:///{self.db_path}"

    @property
    def artwork_dir(self) -> Path:
        return self.data_dir / "artwork"

    @property
    def cache_dir(self) -> Path:
        return self.data_dir / "cache"

    def ensure_dirs(self) -> None:
        for d in (self.data_dir, self.artwork_dir, self.cache_dir):
            d.mkdir(parents=True, exist_ok=True)


def get_settings() -> Settings:
    return Settings()

from pathlib import Path

from app.config import Settings, resolve_data_dir


def test_override_wins() -> None:
    env = {"DS_ARCHIVE_DATA_DIR": "/tmp/x", "XDG_DATA_HOME": "/tmp/xdg"}
    assert resolve_data_dir(env) == Path("/tmp/x")


def test_xdg_fallback() -> None:
    assert resolve_data_dir({"XDG_DATA_HOME": "/tmp/xdg"}) == Path("/tmp/xdg/ds-archive")


def test_home_fallback() -> None:
    assert resolve_data_dir({}) == Path.home() / ".local" / "share" / "ds-archive"


def test_ensure_dirs_creates_layout(tmp_path: Path) -> None:
    s = Settings(data_dir=tmp_path / "d")
    s.ensure_dirs()
    assert s.artwork_dir.is_dir() and s.cache_dir.is_dir()
    assert s.db_path == tmp_path / "d" / "library.db"

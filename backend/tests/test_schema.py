from __future__ import annotations

import pytest
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.db.models import (
    Device,
    Game,
    GameFile,
    GameRelease,
    Platform,
    UserGameData,
    utcnow,
)


def _nds_id(s: Session) -> int:
    nds = s.exec(select(Platform).where(Platform.slug == "nds")).one()
    assert nds.id is not None
    return nds.id


def _game(s: Session, title: str = "Pokemon Black Version 2") -> Game:
    g = Game(platform_id=_nds_id(s), title=title, sort_title=title.lower())
    s.add(g)
    s.commit()
    s.refresh(g)
    return g


def test_connection_pragmas(engine: Engine) -> None:
    with engine.connect() as c:
        assert c.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
        assert c.exec_driver_sql("PRAGMA journal_mode").scalar() == "wal"


def test_foreign_keys_are_enforced(session: Session) -> None:
    session.add(GameRelease(game_id=9999, title="Orphan"))
    with pytest.raises(IntegrityError):
        session.commit()


def test_game_code_is_unique_but_may_be_null(session: Session) -> None:
    g = _game(session)
    assert g.id is not None
    session.add_all([GameRelease(game_id=g.id, title="a"), GameRelease(game_id=g.id, title="b")])
    session.commit()  # several NULL codes are fine
    session.add(GameRelease(game_id=g.id, title="c", game_code="IREO"))
    session.commit()
    session.add(GameRelease(game_id=g.id, title="d", game_code="IREO"))
    with pytest.raises(IntegrityError):
        session.commit()


def test_region_and_rating_constraints(session: Session) -> None:
    g = _game(session)
    assert g.id is not None
    session.add(GameRelease(game_id=g.id, title="x", region="MARS"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()
    session.add(UserGameData(game_id=g.id, rating=11))
    with pytest.raises(IntegrityError):
        session.commit()


def test_aware_utc_timestamps_round_trip(session: Session) -> None:
    g = _game(session)
    session.refresh(g)
    assert g.created_at.tzinfo is not None
    assert abs((utcnow() - g.created_at).total_seconds()) < 60


def test_deleting_a_game_cascades_but_keeps_files(session: Session) -> None:
    """Spec: deleting a Game removes its user data and leaves its files unmatched."""
    g = _game(session)
    assert g.id is not None
    rel = GameRelease(game_id=g.id, title="x", game_code="IREO")
    session.add(rel)
    session.add(UserGameData(game_id=g.id, is_favorite=True))
    dev = Device(kind="folder", identity="/tmp/roms")
    session.add(dev)
    session.commit()
    assert dev.id is not None
    f = GameFile(
        device_id=dev.id,
        release_id=rel.id,
        relative_path="a.nds",
        size_bytes=1,
        mtime_ns=1,
        kind="game",
    )
    session.add(f)
    session.commit()

    session.delete(g)
    session.commit()
    session.expire_all()

    assert session.exec(select(UserGameData)).all() == []
    assert session.exec(select(GameRelease)).all() == []
    kept = session.exec(select(GameFile)).one()
    assert kept.release_id is None  # file survives, now unmatched


def test_file_path_is_unique_per_device(session: Session) -> None:
    dev = Device(kind="folder", identity="/tmp/a")
    session.add(dev)
    session.commit()
    assert dev.id is not None

    def make() -> GameFile:
        return GameFile(
            device_id=dev.id or 0, relative_path="a.nds", size_bytes=1, mtime_ns=1, kind="game"
        )

    session.add(make())
    session.commit()
    session.add(make())
    with pytest.raises(IntegrityError):
        session.commit()

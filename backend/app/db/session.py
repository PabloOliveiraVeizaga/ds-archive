"""Engine and session handling. SQLite in WAL mode with foreign keys enforced."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from fastapi import Request
from sqlalchemy import event
from sqlalchemy.engine import Engine
from sqlmodel import Session, create_engine


def _configure_connection(dbapi_connection: Any, _record: Any) -> None:
    cur = dbapi_connection.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA synchronous=NORMAL")
    cur.close()


def make_engine(database_url: str) -> Engine:
    # check_same_thread=False: blocking work runs in worker threads (asyncio.to_thread).
    engine = create_engine(database_url, connect_args={"check_same_thread": False})
    event.listen(engine, "connect", _configure_connection)
    return engine


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine) as session:
        yield session

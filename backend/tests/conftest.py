from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.engine import Engine
from sqlmodel import Session

from app.config import Settings
from app.db import migrate
from app.db.session import make_engine
from app.main import create_app

ORIGIN = "http://localhost:5173"


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(data_dir=tmp_path / "data")


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    # base_url host must be allowed (TestClient defaults to "testserver", which is rejected).
    with TestClient(create_app(settings), base_url="http://localhost") as c:
        yield c


@pytest.fixture
def engine(settings: Settings) -> Iterator[Engine]:
    settings.ensure_dirs()
    migrate.upgrade(settings.database_url)
    eng = make_engine(settings.database_url)
    yield eng
    eng.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with Session(engine) as s:
        yield s

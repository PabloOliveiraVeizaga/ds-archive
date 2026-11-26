from __future__ import annotations

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect, text
from sqlmodel import SQLModel

from app.config import Settings
from app.db import migrate
from app.db import models as _models  # noqa: F401

EXPECTED_TABLES = {
    "platform",
    "game",
    "game_release",
    "alternative_title",
    "language",
    "release_language",
    "company",
    "game_company",
    "genre",
    "game_genre",
    "artwork",
    "user_game_data",
    "tag",
    "game_tag",
    "collection",
    "collection_item",
    "device",
    "game_file",
    "scan_history",
    "metadata_source",
    "provider_record",
    "match_candidate",
    "app_setting",
}


def _tables(url: str) -> set[str]:
    eng = create_engine(url)
    try:
        return set(inspect(eng).get_table_names()) - {"alembic_version"}
    finally:
        eng.dispose()


def test_upgrade_creates_every_table_from_the_spec(settings: Settings) -> None:
    settings.ensure_dirs()
    migrate.upgrade(settings.database_url)
    assert _tables(settings.database_url) == EXPECTED_TABLES


def test_platform_nds_is_seeded(settings: Settings) -> None:
    settings.ensure_dirs()
    migrate.upgrade(settings.database_url)
    eng = create_engine(settings.database_url)
    with eng.connect() as c:
        rows = c.execute(text("SELECT slug, name FROM platform")).all()
    eng.dispose()
    assert [tuple(r) for r in rows] == [("nds", "Nintendo DS")]


def test_downgrade_to_base_and_upgrade_again(settings: Settings) -> None:
    settings.ensure_dirs()
    migrate.upgrade(settings.database_url)
    migrate.downgrade(settings.database_url, "base")
    assert _tables(settings.database_url) == set()
    migrate.upgrade(settings.database_url)
    assert _tables(settings.database_url) == EXPECTED_TABLES


def test_upgrade_is_idempotent(settings: Settings) -> None:
    settings.ensure_dirs()
    migrate.upgrade(settings.database_url)
    migrate.upgrade(settings.database_url)  # no-op at head, must not fail or duplicate the seed
    eng = create_engine(settings.database_url)
    with eng.connect() as c:
        assert c.execute(text("SELECT count(*) FROM platform")).scalar_one() == 1
    eng.dispose()


def test_migration_matches_models(settings: Settings) -> None:
    """Guards against editing models without adding a migration."""
    settings.ensure_dirs()
    migrate.upgrade(settings.database_url)
    eng = create_engine(settings.database_url)
    with eng.connect() as conn:
        mc = MigrationContext.configure(conn, opts={"compare_type": True})
        diff = compare_metadata(mc, SQLModel.metadata)
    eng.dispose()
    assert diff == []

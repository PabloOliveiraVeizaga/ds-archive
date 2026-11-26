"""SQLModel tables (spec section 8).

Conventions
- Timestamps are timezone-aware UTC (SQLModel's UTCDateTime rejects naive values; see ``utcnow``).
- Enumerated string columns are plain TEXT guarded by CHECK constraints built from the enums,
  so new values need a migration.
- Game (identity), GameRelease (regional edition with a game code) and GameFile (physical file)
  are separate on purpose: one game, many editions, many files.
- No ORM relationships: services join explicitly (single-user app, no repository layer).
"""

import re
from datetime import UTC, date, datetime
from enum import StrEnum
from typing import Any

from sqlalchemy import JSON, CheckConstraint, Column, Index, UniqueConstraint
from sqlalchemy.orm import declared_attr
from sqlmodel import Field, SQLModel

# Stable constraint names make Alembic batch operations (SQLite ALTER) predictable.
SQLModel.metadata.naming_convention = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def utcnow() -> datetime:
    return datetime.now(UTC)


# --- enums ----------------------------------------------------------------------------------


class Region(StrEnum):
    USA = "USA"
    EUR = "EUR"
    JPN = "JPN"
    KOR = "KOR"
    CHN = "CHN"
    AUS = "AUS"
    OTHER = "OTHER"
    UNKNOWN = "UNKNOWN"


class UserStatus(StrEnum):
    OWNED = "owned"
    WISHLIST = "wishlist"


class CompanyRole(StrEnum):
    DEVELOPER = "developer"
    PUBLISHER = "publisher"


class ArtworkKind(StrEnum):
    COVER = "cover"
    BANNER_ICON = "banner_icon"
    SCREENSHOT = "screenshot"
    OTHER = "other"


class DeviceKind(StrEnum):
    DSPICO = "dspico"
    FOLDER = "folder"


class FileKind(StrEnum):
    GAME = "game"
    HOMEBREW = "homebrew"
    INVALID = "invalid"


class HashState(StrEnum):
    NONE = "none"
    PARTIAL = "partial"
    DONE = "done"


class MatchState(StrEnum):
    UNMATCHED = "unmatched"
    AUTO = "auto"
    REVIEW = "review"
    MANUAL = "manual"


class ScanStatus(StrEnum):
    RUNNING = "running"
    COMPLETED = "completed"
    INTERRUPTED = "interrupted"
    CANCELLED = "cancelled"
    FAILED = "failed"


class ScanStage(StrEnum):
    HEADERS = "headers"
    HASHING = "hashing"


class CandidateStatus(StrEnum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"


def _in(column: str, enum: type[StrEnum]) -> CheckConstraint:
    values = ", ".join(f"'{m.value}'" for m in enum)
    return CheckConstraint(f"{column} IN ({values})", name=f"{column}_valid")


def _snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


class Base(SQLModel):
    @declared_attr  # type: ignore[arg-type]
    def __tablename__(cls) -> str:  # noqa: N805
        return _snake(cls.__name__)


def _json(default: Any = list) -> Any:
    return Field(default_factory=default, sa_column=Column(JSON, nullable=False))


# --- catalog --------------------------------------------------------------------------------


class Platform(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(unique=True)
    name: str


class MetadataSource(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(unique=True)
    name: str
    kind: str  # builtin | database | remote | local_file (free text; not user-facing)
    enabled: bool = True
    priority: int = 100
    config: dict[str, Any] = _json(dict)


class Game(Base, table=True):
    __table_args__ = (Index("ix_game_sort_title", "sort_title"),)

    id: int | None = Field(default=None, primary_key=True)
    platform_id: int = Field(foreign_key="platform.id", ondelete="RESTRICT")
    title: str
    sort_title: str
    description: str | None = None
    first_release_year: int | None = None
    locked_fields: list[str] = _json(list)
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)


class GameRelease(Base, table=True):
    __table_args__ = (_in("region", Region),)

    id: int | None = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", index=True)
    game_code: str | None = Field(default=None, unique=True)
    region: str = Field(default=Region.UNKNOWN.value)
    title: str
    release_date: date | None = None


class AlternativeTitle(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", index=True)
    title: str
    language: str | None = None
    source_id: int | None = Field(
        default=None, foreign_key="metadata_source.id", ondelete="SET NULL"
    )


class Language(Base, table=True):
    code: str = Field(primary_key=True)


class ReleaseLanguage(Base, table=True):
    release_id: int = Field(foreign_key="game_release.id", ondelete="CASCADE", primary_key=True)
    language_code: str = Field(foreign_key="language.code", ondelete="CASCADE", primary_key=True)


class Company(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)


class GameCompany(Base, table=True):
    __table_args__ = (_in("role", CompanyRole),)

    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", primary_key=True)
    company_id: int = Field(foreign_key="company.id", ondelete="CASCADE", primary_key=True)
    role: str = Field(primary_key=True)


class Genre(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)


class GameGenre(Base, table=True):
    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", primary_key=True)
    genre_id: int = Field(foreign_key="genre.id", ondelete="CASCADE", primary_key=True)


class Artwork(Base, table=True):
    __table_args__ = (_in("kind", ArtworkKind),)

    id: int | None = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", index=True)
    release_id: int | None = Field(default=None, foreign_key="game_release.id", ondelete="SET NULL")
    kind: str = Field(default=ArtworkKind.COVER.value)
    source_id: int | None = Field(
        default=None, foreign_key="metadata_source.id", ondelete="SET NULL"
    )  # NULL for user uploads
    origin_url: str | None = None
    local_path: str
    sha256: str
    width: int | None = None
    height: int | None = None
    is_primary: bool = False
    created_at: datetime = Field(default_factory=utcnow)


# --- user data ------------------------------------------------------------------------------


class UserGameData(Base, table=True):
    __table_args__ = (
        _in("status", UserStatus),
        CheckConstraint("rating IS NULL OR (rating >= 0 AND rating <= 10)", name="rating_range"),
    )

    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", primary_key=True)
    status: str = Field(default=UserStatus.OWNED.value)
    is_favorite: bool = False
    rating: int | None = None  # 0-10, half stars
    notes: str | None = None
    added_at: datetime = Field(default_factory=utcnow)


class Tag(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    color: str | None = None


class GameTag(Base, table=True):
    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", primary_key=True)
    tag_id: int = Field(foreign_key="tag.id", ondelete="CASCADE", primary_key=True, index=True)


class Collection(Base, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str | None = None
    created_at: datetime = Field(default_factory=utcnow)


class CollectionItem(Base, table=True):
    __table_args__ = (
        Index("ix_collection_item_collection_id_position", "collection_id", "position"),
    )

    collection_id: int = Field(foreign_key="collection.id", ondelete="CASCADE", primary_key=True)
    game_id: int = Field(foreign_key="game.id", ondelete="CASCADE", primary_key=True)
    position: int = 0


# --- devices, files, scans ------------------------------------------------------------------


class Device(Base, table=True):
    __table_args__ = (_in("kind", DeviceKind),)

    id: int | None = Field(default=None, primary_key=True)
    kind: str
    identity: str = Field(unique=True)  # FAT volume UUID, or the folder path for folder sources
    label: str | None = None
    usb_vendor_id: str | None = None
    usb_product_id: str | None = None
    last_mount_path: str | None = None
    first_seen_at: datetime = Field(default_factory=utcnow)
    last_seen_at: datetime = Field(default_factory=utcnow)


class GameFile(Base, table=True):
    __table_args__ = (
        UniqueConstraint("device_id", "relative_path"),
        _in("kind", FileKind),
        _in("hash_state", HashState),
        _in("match_state", MatchState),
        Index("ix_game_file_sha1", "sha1"),
        Index("ix_game_file_crc32", "crc32"),
        Index("ix_game_file_match_state", "match_state"),
    )

    id: int | None = Field(default=None, primary_key=True)
    device_id: int = Field(foreign_key="device.id", ondelete="CASCADE", index=True)
    release_id: int | None = Field(
        default=None, foreign_key="game_release.id", ondelete="SET NULL", index=True
    )
    relative_path: str
    size_bytes: int
    mtime_ns: int
    kind: str
    game_code: str | None = None
    maker_code: str | None = None
    unit_code: int | None = None
    internal_title: str | None = None
    banner_titles: dict[str, Any] = _json(dict)
    crc32: str | None = None
    md5: str | None = None
    sha1: str | None = None
    sha256: str | None = None
    hash_state: str = Field(default=HashState.NONE.value)
    match_state: str = Field(default=MatchState.UNMATCHED.value)
    is_present: bool = True
    first_seen_at: datetime = Field(default_factory=utcnow)
    last_seen_at: datetime = Field(default_factory=utcnow)


class ScanHistory(Base, table=True):
    __table_args__ = (_in("status", ScanStatus), _in("stage", ScanStage))

    id: int | None = Field(default=None, primary_key=True)
    device_id: int = Field(foreign_key="device.id", ondelete="CASCADE", index=True)
    started_at: datetime = Field(default_factory=utcnow)
    finished_at: datetime | None = None
    status: str = Field(default=ScanStatus.RUNNING.value)
    stage: str = Field(default=ScanStage.HEADERS.value)
    files_seen: int = 0
    added: int = 0
    changed: int = 0
    missing: int = 0
    error_code: str | None = None
    error_detail: str | None = None


# --- metadata cache and matching ------------------------------------------------------------


class ProviderRecord(Base, table=True):
    __table_args__ = (UniqueConstraint("source_id", "external_id"),)

    id: int | None = Field(default=None, primary_key=True)
    source_id: int = Field(foreign_key="metadata_source.id", ondelete="CASCADE")
    external_id: str
    payload: dict[str, Any] = _json(dict)
    fetched_at: datetime = Field(default_factory=utcnow)
    expires_at: datetime


class MatchCandidate(Base, table=True):
    __table_args__ = (_in("status", CandidateStatus),)

    id: int | None = Field(default=None, primary_key=True)
    file_id: int = Field(foreign_key="game_file.id", ondelete="CASCADE", index=True)
    source_id: int = Field(foreign_key="metadata_source.id", ondelete="CASCADE")
    external_id: str
    score: float
    evidence: dict[str, Any] = _json(dict)
    status: str = Field(default=CandidateStatus.PENDING.value)


class AppSetting(Base, table=True):
    key: str = Field(primary_key=True)
    value: Any = Field(sa_column=Column(JSON, nullable=False))

"""initial schema

Revision ID: 0001
Revises: 
Create Date: 2026-11-26 12:09:22.021969
"""
from typing import Sequence, Union

import sqlalchemy as sa
import sqlmodel
from alembic import op


revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('app_setting',
    sa.Column('key', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('value', sa.JSON(), nullable=False),
    sa.PrimaryKeyConstraint('key', name=op.f('pk_app_setting'))
    )
    op.create_table('collection',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('description', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('created_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_collection'))
    )
    op.create_table('company',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_company')),
    sa.UniqueConstraint('name', name=op.f('uq_company_name'))
    )
    op.create_table('device',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('kind', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('identity', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('label', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('usb_vendor_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('usb_product_id', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('last_mount_path', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('first_seen_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.Column('last_seen_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.CheckConstraint("kind IN ('dspico', 'folder')", name=op.f('ck_device_kind_valid')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_device')),
    sa.UniqueConstraint('identity', name=op.f('uq_device_identity'))
    )
    op.create_table('genre',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_genre')),
    sa.UniqueConstraint('name', name=op.f('uq_genre_name'))
    )
    op.create_table('language',
    sa.Column('code', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.PrimaryKeyConstraint('code', name=op.f('pk_language'))
    )
    op.create_table('metadata_source',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('slug', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('kind', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('enabled', sa.Boolean(), nullable=False),
    sa.Column('priority', sa.Integer(), nullable=False),
    sa.Column('config', sa.JSON(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_metadata_source')),
    sa.UniqueConstraint('slug', name=op.f('uq_metadata_source_slug'))
    )
    op.create_table('platform',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('slug', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_platform')),
    sa.UniqueConstraint('slug', name=op.f('uq_platform_slug'))
    )
    op.create_table('tag',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('name', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('color', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_tag')),
    sa.UniqueConstraint('name', name=op.f('uq_tag_name'))
    )
    op.create_table('game',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('platform_id', sa.Integer(), nullable=False),
    sa.Column('title', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('sort_title', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('description', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('first_release_year', sa.Integer(), nullable=True),
    sa.Column('locked_fields', sa.JSON(), nullable=False),
    sa.Column('created_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.Column('updated_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['platform_id'], ['platform.id'], name=op.f('fk_game_platform_id_platform'), ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_game'))
    )
    with op.batch_alter_table('game', schema=None) as batch_op:
        batch_op.create_index('ix_game_sort_title', ['sort_title'], unique=False)

    op.create_table('provider_record',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('source_id', sa.Integer(), nullable=False),
    sa.Column('external_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('payload', sa.JSON(), nullable=False),
    sa.Column('fetched_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.Column('expires_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.ForeignKeyConstraint(['source_id'], ['metadata_source.id'], name=op.f('fk_provider_record_source_id_metadata_source'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_provider_record')),
    sa.UniqueConstraint('source_id', 'external_id', name=op.f('uq_provider_record_source_id_external_id'))
    )
    op.create_table('scan_history',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('device_id', sa.Integer(), nullable=False),
    sa.Column('started_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.Column('finished_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=True),
    sa.Column('status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('stage', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('files_seen', sa.Integer(), nullable=False),
    sa.Column('added', sa.Integer(), nullable=False),
    sa.Column('changed', sa.Integer(), nullable=False),
    sa.Column('missing', sa.Integer(), nullable=False),
    sa.Column('error_code', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('error_detail', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.CheckConstraint("stage IN ('headers', 'hashing')", name=op.f('ck_scan_history_stage_valid')),
    sa.CheckConstraint("status IN ('running', 'completed', 'interrupted', 'cancelled', 'failed')", name=op.f('ck_scan_history_status_valid')),
    sa.ForeignKeyConstraint(['device_id'], ['device.id'], name=op.f('fk_scan_history_device_id_device'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_scan_history'))
    )
    with op.batch_alter_table('scan_history', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_scan_history_device_id'), ['device_id'], unique=False)

    op.create_table('alternative_title',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('title', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('language', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('source_id', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_alternative_title_game_id_game'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['source_id'], ['metadata_source.id'], name=op.f('fk_alternative_title_source_id_metadata_source'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_alternative_title'))
    )
    with op.batch_alter_table('alternative_title', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_alternative_title_game_id'), ['game_id'], unique=False)

    op.create_table('collection_item',
    sa.Column('collection_id', sa.Integer(), nullable=False),
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('position', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['collection_id'], ['collection.id'], name=op.f('fk_collection_item_collection_id_collection'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_collection_item_game_id_game'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('collection_id', 'game_id', name=op.f('pk_collection_item'))
    )
    with op.batch_alter_table('collection_item', schema=None) as batch_op:
        batch_op.create_index('ix_collection_item_collection_id_position', ['collection_id', 'position'], unique=False)

    op.create_table('game_company',
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('company_id', sa.Integer(), nullable=False),
    sa.Column('role', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.CheckConstraint("role IN ('developer', 'publisher')", name=op.f('ck_game_company_role_valid')),
    sa.ForeignKeyConstraint(['company_id'], ['company.id'], name=op.f('fk_game_company_company_id_company'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_game_company_game_id_game'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('game_id', 'company_id', 'role', name=op.f('pk_game_company'))
    )
    op.create_table('game_genre',
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('genre_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_game_genre_game_id_game'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['genre_id'], ['genre.id'], name=op.f('fk_game_genre_genre_id_genre'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('game_id', 'genre_id', name=op.f('pk_game_genre'))
    )
    op.create_table('game_release',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('game_code', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('region', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('title', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('release_date', sa.Date(), nullable=True),
    sa.CheckConstraint("region IN ('USA', 'EUR', 'JPN', 'KOR', 'CHN', 'AUS', 'OTHER', 'UNKNOWN')", name=op.f('ck_game_release_region_valid')),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_game_release_game_id_game'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_game_release')),
    sa.UniqueConstraint('game_code', name=op.f('uq_game_release_game_code'))
    )
    with op.batch_alter_table('game_release', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_game_release_game_id'), ['game_id'], unique=False)

    op.create_table('game_tag',
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('tag_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_game_tag_game_id_game'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['tag_id'], ['tag.id'], name=op.f('fk_game_tag_tag_id_tag'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('game_id', 'tag_id', name=op.f('pk_game_tag'))
    )
    with op.batch_alter_table('game_tag', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_game_tag_tag_id'), ['tag_id'], unique=False)

    op.create_table('user_game_data',
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('is_favorite', sa.Boolean(), nullable=False),
    sa.Column('rating', sa.Integer(), nullable=True),
    sa.Column('notes', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('added_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.CheckConstraint("status IN ('owned', 'wishlist')", name=op.f('ck_user_game_data_status_valid')),
    sa.CheckConstraint('rating IS NULL OR (rating >= 0 AND rating <= 10)', name=op.f('ck_user_game_data_rating_range')),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_user_game_data_game_id_game'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('game_id', name=op.f('pk_user_game_data'))
    )
    op.create_table('artwork',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('game_id', sa.Integer(), nullable=False),
    sa.Column('release_id', sa.Integer(), nullable=True),
    sa.Column('kind', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('source_id', sa.Integer(), nullable=True),
    sa.Column('origin_url', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('local_path', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('sha256', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('width', sa.Integer(), nullable=True),
    sa.Column('height', sa.Integer(), nullable=True),
    sa.Column('is_primary', sa.Boolean(), nullable=False),
    sa.Column('created_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.CheckConstraint("kind IN ('cover', 'banner_icon', 'screenshot', 'other')", name=op.f('ck_artwork_kind_valid')),
    sa.ForeignKeyConstraint(['game_id'], ['game.id'], name=op.f('fk_artwork_game_id_game'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['release_id'], ['game_release.id'], name=op.f('fk_artwork_release_id_game_release'), ondelete='SET NULL'),
    sa.ForeignKeyConstraint(['source_id'], ['metadata_source.id'], name=op.f('fk_artwork_source_id_metadata_source'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_artwork'))
    )
    with op.batch_alter_table('artwork', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_artwork_game_id'), ['game_id'], unique=False)

    op.create_table('game_file',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('device_id', sa.Integer(), nullable=False),
    sa.Column('release_id', sa.Integer(), nullable=True),
    sa.Column('relative_path', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('size_bytes', sa.Integer(), nullable=False),
    sa.Column('mtime_ns', sa.Integer(), nullable=False),
    sa.Column('kind', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('game_code', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('maker_code', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('unit_code', sa.Integer(), nullable=True),
    sa.Column('internal_title', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('banner_titles', sa.JSON(), nullable=False),
    sa.Column('crc32', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('md5', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('sha1', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('sha256', sqlmodel.sql.sqltypes.AutoString(), nullable=True),
    sa.Column('hash_state', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('match_state', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('is_present', sa.Boolean(), nullable=False),
    sa.Column('first_seen_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.Column('last_seen_at', sqlmodel.sql.sqltypes.UTCDateTime(), nullable=False),
    sa.CheckConstraint("hash_state IN ('none', 'partial', 'done')", name=op.f('ck_game_file_hash_state_valid')),
    sa.CheckConstraint("kind IN ('game', 'homebrew', 'invalid')", name=op.f('ck_game_file_kind_valid')),
    sa.CheckConstraint("match_state IN ('unmatched', 'auto', 'review', 'manual')", name=op.f('ck_game_file_match_state_valid')),
    sa.ForeignKeyConstraint(['device_id'], ['device.id'], name=op.f('fk_game_file_device_id_device'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['release_id'], ['game_release.id'], name=op.f('fk_game_file_release_id_game_release'), ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_game_file')),
    sa.UniqueConstraint('device_id', 'relative_path', name=op.f('uq_game_file_device_id_relative_path'))
    )
    with op.batch_alter_table('game_file', schema=None) as batch_op:
        batch_op.create_index('ix_game_file_crc32', ['crc32'], unique=False)
        batch_op.create_index(batch_op.f('ix_game_file_device_id'), ['device_id'], unique=False)
        batch_op.create_index('ix_game_file_match_state', ['match_state'], unique=False)
        batch_op.create_index(batch_op.f('ix_game_file_release_id'), ['release_id'], unique=False)
        batch_op.create_index('ix_game_file_sha1', ['sha1'], unique=False)

    op.create_table('release_language',
    sa.Column('release_id', sa.Integer(), nullable=False),
    sa.Column('language_code', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.ForeignKeyConstraint(['language_code'], ['language.code'], name=op.f('fk_release_language_language_code_language'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['release_id'], ['game_release.id'], name=op.f('fk_release_language_release_id_game_release'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('release_id', 'language_code', name=op.f('pk_release_language'))
    )
    op.create_table('match_candidate',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('file_id', sa.Integer(), nullable=False),
    sa.Column('source_id', sa.Integer(), nullable=False),
    sa.Column('external_id', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.Column('score', sa.Float(), nullable=False),
    sa.Column('evidence', sa.JSON(), nullable=False),
    sa.Column('status', sqlmodel.sql.sqltypes.AutoString(), nullable=False),
    sa.CheckConstraint("status IN ('pending', 'accepted', 'rejected')", name=op.f('ck_match_candidate_status_valid')),
    sa.ForeignKeyConstraint(['file_id'], ['game_file.id'], name=op.f('fk_match_candidate_file_id_game_file'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['source_id'], ['metadata_source.id'], name=op.f('fk_match_candidate_source_id_metadata_source'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_match_candidate'))
    )
    with op.batch_alter_table('match_candidate', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_match_candidate_file_id'), ['file_id'], unique=False)

    # Seed: the only platform in scope. Inserted here so a fresh database is usable immediately.
    platform = sa.table("platform", sa.column("slug", sa.String), sa.column("name", sa.String))
    op.bulk_insert(platform, [{"slug": "nds", "name": "Nintendo DS"}])


def downgrade() -> None:
    with op.batch_alter_table('match_candidate', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_match_candidate_file_id'))

    op.drop_table('match_candidate')
    op.drop_table('release_language')
    with op.batch_alter_table('game_file', schema=None) as batch_op:
        batch_op.drop_index('ix_game_file_sha1')
        batch_op.drop_index(batch_op.f('ix_game_file_release_id'))
        batch_op.drop_index('ix_game_file_match_state')
        batch_op.drop_index(batch_op.f('ix_game_file_device_id'))
        batch_op.drop_index('ix_game_file_crc32')

    op.drop_table('game_file')
    with op.batch_alter_table('artwork', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_artwork_game_id'))

    op.drop_table('artwork')
    op.drop_table('user_game_data')
    with op.batch_alter_table('game_tag', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_game_tag_tag_id'))

    op.drop_table('game_tag')
    with op.batch_alter_table('game_release', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_game_release_game_id'))

    op.drop_table('game_release')
    op.drop_table('game_genre')
    op.drop_table('game_company')
    with op.batch_alter_table('collection_item', schema=None) as batch_op:
        batch_op.drop_index('ix_collection_item_collection_id_position')

    op.drop_table('collection_item')
    with op.batch_alter_table('alternative_title', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_alternative_title_game_id'))

    op.drop_table('alternative_title')
    with op.batch_alter_table('scan_history', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_scan_history_device_id'))

    op.drop_table('scan_history')
    op.drop_table('provider_record')
    with op.batch_alter_table('game', schema=None) as batch_op:
        batch_op.drop_index('ix_game_sort_title')

    op.drop_table('game')
    op.drop_table('tag')
    op.drop_table('platform')
    op.drop_table('metadata_source')
    op.drop_table('language')
    op.drop_table('genre')
    op.drop_table('device')
    op.drop_table('company')
    op.drop_table('collection')
    op.drop_table('app_setting')

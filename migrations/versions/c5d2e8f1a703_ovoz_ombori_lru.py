"""Ovoz ombori (3-bosqich, server ovozi): audio_assets.used_at — eng uzoq tinglanmagan ovoz birinchi o'chiriladi (LRU)

Revision ID: c5d2e8f1a703
Revises: b3e8c1d7a402
Create Date: 2026-12-02 10:00:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'c5d2e8f1a703'
down_revision = 'b3e8c1d7a402'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("audio_assets", sa.Column("used_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False))
    op.create_index("ix_audio_assets_used_at", "audio_assets", ["used_at"])


def downgrade():
    op.drop_index("ix_audio_assets_used_at", table_name="audio_assets")
    op.drop_column("audio_assets", "used_at")

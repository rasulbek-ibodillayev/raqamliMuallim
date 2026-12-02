"""Kunlik testni rad etish: users.daily_skip_on — shu sanada kunlik test rejada ko'rsatilmaydi (Tuzatish 02.12)

Revision ID: d8a3f6c2b915
Revises: c5d2e8f1a703
Create Date: 2026-12-02 20:00:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'd8a3f6c2b915'
down_revision = 'c5d2e8f1a703'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("daily_skip_on", sa.Date(), nullable=True))


def downgrade():
    op.drop_column("users", "daily_skip_on")

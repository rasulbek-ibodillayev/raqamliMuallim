"""Masala turining xili (06.12 kech): hisob — to'liq oqim, bilim — qisqa oqim (kirish → eslatma → 2 ta to'g'ri javob)

Revision ID: c3f7a2d9e815
Revises: b8e3f1a6c702
Create Date: 2026-12-06 18:00:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'c3f7a2d9e815'
down_revision = 'b8e3f1a6c702'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("problem_types", sa.Column("kind", sa.String(8), server_default="hisob", nullable=False))


def downgrade():
    op.drop_column("problem_types", "kind")

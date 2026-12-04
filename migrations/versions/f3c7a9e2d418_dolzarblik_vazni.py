"""Dolzarblik vazni (13g): bo'lim kvotasi va dars dolzarbligi

sections.quota — 35 savollik testda bo'limga tushadigan savollar soni (spetsifikatsiya, rasmiy taqsimot).
subtopics.relevance — darsning bo'lim ichidagi dolzarbligi, 0–100 (AI xizmati: bog'langan attestatsiya savollari,
yangi sessiya og'irroq). Ikkalasi ham `flask katalog-yuklash` bilan katalogdan to'ldiriladi; SmallInteger — 2 bayt.

Revision ID: f3c7a9e2d418
Revises: e9b2c4f7a613
Create Date: 2026-12-04 22:30:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'f3c7a9e2d418'
down_revision = 'e9b2c4f7a613'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("sections", sa.Column("quota", sa.SmallInteger(), nullable=False, server_default="0"))
    op.add_column("subtopics", sa.Column("relevance", sa.SmallInteger(), nullable=False, server_default="0"))


def downgrade():
    op.drop_column("subtopics", "relevance")
    op.drop_column("sections", "quota")

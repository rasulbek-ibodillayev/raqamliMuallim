"""Spetsifikatsiya kodlari: sections/topics/subtopics.code — AI xizmati katalogi (ai_service/spetsifikatsiya) bilan bog'lanish

Bo'lim «1», mavzu «1.2», kichik mavzu (barg) «1.2.1» yoki kichik mavzusiz mavzuda mavzuning o'z kodi («1.1»).
Qo'lda yaratilgan mavzularda code bo'sh. `flask katalog-yuklash` katalogdan to'ldiradi (13e).

Revision ID: e9b2c4f7a613
Revises: d8a3f6c2b915
Create Date: 2026-12-03 18:30:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'e9b2c4f7a613'
down_revision = 'd8a3f6c2b915'
branch_labels = None
depends_on = None

TABLES = ("sections", "topics", "subtopics")


def upgrade():
    for t in TABLES:
        op.add_column(t, sa.Column("code", sa.String(16), nullable=True))
        op.create_unique_constraint(f"uq_{t}_code", t, ["code"])


def downgrade():
    for t in TABLES:
        op.drop_constraint(f"uq_{t}_code", t, type_="unique")
        op.drop_column(t, "code")

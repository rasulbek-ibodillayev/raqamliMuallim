"""Yangi attestatsiya savollari (09.12): yuklangan fayllar, foydalanuvchi natijalari, savol manbai «att»,
bazada boshqariladigan masala turlari (origin, locked, is_draft)

Revision ID: d2f8a4c61b97
Revises: c3f7a2d9e815
Create Date: 2026-12-09 12:00:00

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = 'd2f8a4c61b97'
down_revision = 'c3f7a2d9e815'
branch_labels = None
depends_on = None

OLD = ("expert", "ai", "import", "template")
NEW = (*OLD, "att")


def _in(col, vals):
    return f"{col} IN ({', '.join(repr(v) for v in vals)})"


def upgrade():
    op.drop_constraint(op.f('ck_questions_source'), 'questions', type_='check')
    op.create_check_constraint(op.f('ck_questions_source'), 'questions', _in("source", NEW))
    op.add_column("problem_types", sa.Column("origin", sa.String(6), server_default="fayl", nullable=False))
    op.add_column("problem_types", sa.Column("locked", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("problem_types", sa.Column("is_draft", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.create_table(
        "att_uploads",
        sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True),
        sa.Column("file_name", sa.String(200), nullable=False),
        sa.Column("stored_name", sa.String(200)),
        sa.Column("session", sa.String(7), nullable=False),
        sa.Column("kind", sa.String(12), nullable=False),
        sa.Column("status", sa.String(12), server_default="navbat", nullable=False),
        sa.Column("report", postgresql.JSONB(), server_default="{}", nullable=False),
        sa.Column("error", sa.String(300)),
        sa.Column("created_by", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("done_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("status IN ('navbat', 'ishlanmoqda', 'tayyor', 'xato')", name=op.f("ck_att_uploads_status")),
    )
    op.create_table(
        "att_results",
        sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True),
        sa.Column("exam_date", sa.Date(), nullable=False),
        sa.Column("score", sa.SmallInteger(), nullable=False),
        sa.Column("passed", sa.Boolean()),
        sa.Column("site_pct", sa.SmallInteger()),
        sa.Column("questions", sa.Text()),
        sa.Column("status", sa.String(8), server_default="yangi", nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("score BETWEEN 0 AND 100", name=op.f("ck_att_results_score")),
        sa.CheckConstraint("status IN ('yangi', 'korildi')", name=op.f("ck_att_results_status")),
    )


def downgrade():
    op.drop_table("att_results")
    op.drop_table("att_uploads")
    op.drop_column("problem_types", "is_draft")
    op.drop_column("problem_types", "locked")
    op.drop_column("problem_types", "origin")
    op.execute("UPDATE questions SET source = 'import' WHERE source = 'att'")
    op.drop_constraint(op.f('ck_questions_source'), 'questions', type_='check')
    op.create_check_constraint(op.f('ck_questions_source'), 'questions', _in("source", OLD))

"""Dars oqimi (dars rejasi 06.12): masala turlari, o'quvchining darsdagi joyi, savolning turi

problem_types — darsdagi masala turi (nazariya, yechish usullari, zaxira generator); lesson_states — o'quvchi va dars
bo'yicha bitta qator (tur, bosqich, joriy savol); questions.ptype_id — savol qaysi turga tegishli.

Revision ID: b8e3f1a6c702
Revises: a7d2c9e4f150
Create Date: 2026-12-06 09:00:00

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = 'b8e3f1a6c702'
down_revision = 'a7d2c9e4f150'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "problem_types",
        sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True),
        sa.Column("subtopic_id", sa.BigInteger(), sa.ForeignKey("subtopics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("theory", postgresql.JSONB(), server_default="[]", nullable=False),
        sa.Column("methods", postgresql.JSONB(), server_default="[]", nullable=False),
        sa.Column("generator", sa.String(40), nullable=True),
    )
    op.create_index("ix_problem_types_subtopic_id", "problem_types", ["subtopic_id"])
    op.add_column("questions", sa.Column("ptype_id", sa.Integer(), sa.ForeignKey("problem_types.id", ondelete="SET NULL"),
                                         nullable=True))
    op.create_index("ix_questions_ptype_id", "questions", ["ptype_id"])
    op.create_table(
        "lesson_states",
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("subtopic_id", sa.BigInteger(), sa.ForeignKey("subtopics.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("type_pos", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("stage", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("done", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("data", postgresql.JSONB(), server_default="{}", nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )


def downgrade():
    op.drop_table("lesson_states")
    op.drop_index("ix_questions_ptype_id", table_name="questions")
    op.drop_column("questions", "ptype_id")
    op.drop_index("ix_problem_types_subtopic_id", table_name="problem_types")
    op.drop_table("problem_types")

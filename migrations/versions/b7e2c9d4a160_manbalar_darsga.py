"""Qo'shimcha manbalar mavzudan darsga (20.12): topic_resources (bo'sh) → lesson_resources

Revision ID: b7e2c9d4a160
Revises: a4d9e7c2b815
Create Date: 2026-12-20 16:00:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'b7e2c9d4a160'
down_revision = 'a4d9e7c2b815'
branch_labels = None
depends_on = None


def _table(name, owner, target):
    op.create_table(
        name,
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column(owner, sa.BigInteger(), sa.ForeignKey(f"{target}.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("url", sa.String(500), nullable=False),
        sa.Column("note", sa.String(300)),
        sa.Column("position", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("author_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(f"ix_{name}_{owner}", name, [owner])


def upgrade():
    op.drop_index("ix_topic_resources_topic_id", "topic_resources")
    op.drop_table("topic_resources")
    _table("lesson_resources", "subtopic_id", "subtopics")


def downgrade():
    op.drop_index("ix_lesson_resources_subtopic_id", "lesson_resources")
    op.drop_table("lesson_resources")
    _table("topic_resources", "topic_id", "topics")

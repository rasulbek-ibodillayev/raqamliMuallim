"""Dars videosi (YouTube) va mavzu qo'shimcha manbalari (20.12): dars oqimi test → video → yangi test

Revision ID: a4d9e7c2b815
Revises: d2f8a4c61b97
Create Date: 2026-12-20 14:00:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'a4d9e7c2b815'
down_revision = 'd2f8a4c61b97'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("subtopics", sa.Column("video_url", sa.String(300)))
    op.create_table(
        "topic_resources",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("topic_id", sa.BigInteger(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("url", sa.String(500), nullable=False),
        sa.Column("note", sa.String(300)),
        sa.Column("position", sa.SmallInteger(), server_default="0", nullable=False),
        sa.Column("author_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_topic_resources_topic_id", "topic_resources", ["topic_id"])


def downgrade():
    op.drop_index("ix_topic_resources_topic_id", "topic_resources")
    op.drop_table("topic_resources")
    op.drop_column("subtopics", "video_url")

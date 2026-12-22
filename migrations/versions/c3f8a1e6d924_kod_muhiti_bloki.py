"""Dars bloklarida kod muhiti (sandbox) — turlar nazariyasi dars matniga aylantirilganda (20.12)

Revision ID: c3f8a1e6d924
Revises: b7e2c9d4a160
Create Date: 2026-12-20 18:00:00

"""
from alembic import op

revision = 'c3f8a1e6d924'
down_revision = 'b7e2c9d4a160'
branch_labels = None
depends_on = None

OLD = ("text", "code", "image", "table", "mermaid", "formula", "video", "callout", "example", "quiz", "links")
NEW = (*OLD, "sandbox")


def _in(col, vals):
    return f"{col} IN (" + ", ".join(f"'{v}'" for v in vals) + ")"


def upgrade():
    op.drop_constraint(op.f('ck_content_blocks_kind'), 'content_blocks', type_='check')
    op.create_check_constraint(op.f('ck_content_blocks_kind'), 'content_blocks', _in("kind", NEW))


def downgrade():
    op.execute("DELETE FROM content_blocks WHERE kind = 'sandbox'")
    op.drop_constraint(op.f('ck_content_blocks_kind'), 'content_blocks', type_='check')
    op.create_check_constraint(op.f('ck_content_blocks_kind'), 'content_blocks', _in("kind", OLD))

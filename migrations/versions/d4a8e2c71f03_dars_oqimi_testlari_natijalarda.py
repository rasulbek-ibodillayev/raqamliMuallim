"""dars oqimi testlari natijalarda (kind = oqim)

Revision ID: d4a8e2c71f03
Revises: c3f8a1e6d924
Create Date: 2026-12-20 20:00:00

"""
from alembic import op

revision = 'd4a8e2c71f03'
down_revision = 'c3f8a1e6d924'
branch_labels = None
depends_on = None

OLD = ("diagnostic", "lesson", "topic", "daily", "interim", "weekly", "monthly", "optional", "final", "errors", "exam")
NEW = OLD + ("oqim",)


def _in(col, vals):
    return f"{col} IN ({', '.join(repr(v) for v in vals)})"


def upgrade():
    op.drop_constraint(op.f('ck_test_attempts_kind'), 'test_attempts', type_='check')
    op.create_check_constraint(op.f('ck_test_attempts_kind'), 'test_attempts', _in("kind", NEW))


def downgrade():
    op.drop_constraint(op.f('ck_test_attempts_kind'), 'test_attempts', type_='check')
    op.execute("DELETE FROM test_attempts WHERE kind = 'oqim'")
    op.create_check_constraint(op.f('ck_test_attempts_kind'), 'test_attempts', _in("kind", OLD))

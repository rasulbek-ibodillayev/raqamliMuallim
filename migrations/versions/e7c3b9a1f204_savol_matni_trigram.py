"""AI tutor: savollar bankidan tayyor javob — savol matni bo'yicha trigram qidiruv (pg_trgm)

Revision ID: e7c3b9a1f204
Revises: d4a8e2c71f03
Create Date: 2026-12-20 21:00:00

"""
from alembic import op

revision = 'e7c3b9a1f204'
down_revision = 'd4a8e2c71f03'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
    op.execute("CREATE INDEX ix_questions_text_trgm ON questions USING gin (text gin_trgm_ops) WHERE status = 'approved'")


def downgrade():
    op.execute("DROP INDEX IF EXISTS ix_questions_text_trgm")

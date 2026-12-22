"""Attestatsiya sanasi barcha o'qituvchilar uchun bitta: users.exam_date → settings['exam_date']

Eng ko'p uchraydigan kelajakdagi sana umumiy sozlamaga ko'chiriladi (sozlama hali bo'lmasa), so'ng ustun o'chiriladi.

Revision ID: f1a6d3c8b502
Revises: e7c3b9a1f204
Create Date: 2026-12-21 19:40:00

"""
import sqlalchemy as sa
from alembic import op

revision = 'f1a6d3c8b502'
down_revision = 'e7c3b9a1f204'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        INSERT INTO settings (key, value)
        SELECT 'exam_date', to_jsonb(to_char(exam_date, 'YYYY-MM-DD'))
        FROM users WHERE exam_date >= CURRENT_DATE
        GROUP BY exam_date ORDER BY count(*) DESC, exam_date LIMIT 1
        ON CONFLICT (key) DO NOTHING""")
    op.drop_column("users", "exam_date")


def downgrade():
    op.add_column("users", sa.Column("exam_date", sa.Date(), nullable=True))
    op.execute("""
        UPDATE users SET exam_date = (SELECT (value #>> '{}')::date FROM settings WHERE key = 'exam_date')
        WHERE role = 'user'""")

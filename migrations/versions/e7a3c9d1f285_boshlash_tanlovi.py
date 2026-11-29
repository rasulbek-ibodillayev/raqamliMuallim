"""boshlash tanlovi: users.start_mode (diagnostika yoki umumiy reja)

Revision ID: e7a3c9d1f285
Revises: d6f1a2b8e470
Create Date: 2026-11-26 18:00:00

"""
from alembic import op
import sqlalchemy as sa

revision = 'e7a3c9d1f285'
down_revision = 'd6f1a2b8e470'
branch_labels = None
depends_on = None


def upgrade():
    # NULL — hali tanlamagan, diag — diagnostika qabul qilingan (yakunlanmagan), tested — yakunlangan, plain — rad etgan
    op.add_column('users', sa.Column('start_mode', sa.String(6)))
    op.create_check_constraint(op.f('ck_users_start_mode'), 'users', "start_mode IN ('diag', 'tested', 'plain')")
    op.execute("""UPDATE users u SET start_mode = 'tested' WHERE role = 'user' AND EXISTS (
                  SELECT 1 FROM test_attempts a WHERE a.user_id = u.id AND a.kind = 'diagnostic' AND a.status = 'submitted')""")
    op.execute("""UPDATE users u SET start_mode = 'diag' WHERE role = 'user' AND start_mode IS NULL AND EXISTS (
                  SELECT 1 FROM test_attempts a WHERE a.user_id = u.id AND a.kind = 'diagnostic' AND a.status = 'in_progress')""")
    op.execute("""UPDATE users u SET start_mode = 'plain' WHERE role = 'user' AND start_mode IS NULL AND EXISTS (
                  SELECT 1 FROM test_attempts a WHERE a.user_id = u.id)""")


def downgrade():
    op.drop_constraint(op.f('ck_users_start_mode'), 'users', type_='check')
    op.drop_column('users', 'start_mode')

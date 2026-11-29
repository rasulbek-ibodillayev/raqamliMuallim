"""faol bo'lmagan akkauntlar: users.warned_at (6 oydan 14 kun oldin ogohlantirish yuborilgan vaqt)

Revision ID: a1d4f7c2e905
Revises: e7a3c9d1f285
Create Date: 2026-11-29 17:05:00

"""
from alembic import op
import sqlalchemy as sa

revision = 'a1d4f7c2e905'
down_revision = 'e7a3c9d1f285'
branch_labels = None
depends_on = None


def upgrade():
    # NULL — ogohlantirilmagan. Qisman indeks: tungi vazifa faqat ogohlantirilganlarni o'chirishga tekshiradi
    op.add_column('users', sa.Column('warned_at', sa.DateTime(timezone=True)))
    op.create_index('ix_users_warned_at', 'users', ['warned_at'], postgresql_where=sa.text('warned_at IS NOT NULL'))


def downgrade():
    op.drop_index('ix_users_warned_at', table_name='users')
    op.drop_column('users', 'warned_at')

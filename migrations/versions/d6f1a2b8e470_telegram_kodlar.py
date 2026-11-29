"""telegram bot: code_requests

Revision ID: d6f1a2b8e470
Revises: c5e90b7d3f18
Create Date: 2026-11-26 14:00:00

"""
from alembic import op
import sqlalchemy as sa

revision = 'd6f1a2b8e470'
down_revision = 'c5e90b7d3f18'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('code_requests',
                    sa.Column('id', sa.BigInteger(), sa.Identity(always=False), nullable=False),
                    sa.Column('key', sa.BigInteger(), nullable=False),
                    sa.Column('link', sa.String(16), nullable=False),
                    sa.Column('purpose', sa.SmallInteger(), nullable=False),
                    sa.Column('code_hash', sa.String(32)),
                    sa.Column('expires_at', sa.DateTime(timezone=True)),
                    sa.Column('tg_id', sa.BigInteger()),
                    sa.Column('phone', sa.String(20)),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
                    sa.PrimaryKeyConstraint('id', name=op.f('pk_code_requests')),
                    sa.UniqueConstraint('link', name=op.f('uq_code_requests_link')))
    op.create_index(op.f('ix_code_requests_key'), 'code_requests', ['key'])
    op.create_index(op.f('ix_code_requests_tg_id'), 'code_requests', ['tg_id'])


def downgrade():
    op.drop_table('code_requests')

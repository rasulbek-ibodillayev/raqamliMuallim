"""Ixcham sertifikat (15): certificate_layouts va certificates qayta — ~124 bayt (talablar-va-yechimlar.md, 7-bo'lim)

Raqam id va yildan (INF-2026-000123), sana 4 bayt, QR kaliti 8 bayt, mavzular foizi — har mavzuga 1 bayt, mavzu nomlari
bitta umumiy layout qatorida; PDF fayl yo'q. Eski jadvalda yozuv bo'lsa migratsiya to'xtaydi (ma'lumot yo'qolmasin).

Revision ID: a7d2c9e4f150
Revises: f3c7a9e2d418
Create Date: 2026-12-05 18:00:00

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = 'a7d2c9e4f150'
down_revision = 'f3c7a9e2d418'
branch_labels = None
depends_on = None


def upgrade():
    n = op.get_bind().execute(sa.text("SELECT count(*) FROM certificates")).scalar()
    if n:
        raise RuntimeError(f"certificates jadvalida {n} ta yozuv bor — avval ko'chirish kerak")
    op.drop_table("certificates")
    op.create_table(
        "certificate_layouts",
        sa.Column("id", sa.SmallInteger(), sa.Identity(), primary_key=True),
        sa.Column("topics", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "certificates",
        sa.Column("id", sa.Integer(), sa.Identity(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("attempt_id", sa.BigInteger(), sa.ForeignKey("test_attempts.id", ondelete="SET NULL"), nullable=True),
        sa.Column("layout_id", sa.SmallInteger(), sa.ForeignKey("certificate_layouts.id"), nullable=False),
        sa.Column("issued_on", sa.Date(), nullable=False),
        sa.Column("token", sa.BigInteger(), nullable=False),
        sa.Column("score", sa.SmallInteger(), nullable=False),
        sa.Column("full_name", sa.String(170), nullable=False),
        sa.Column("topic_scores", sa.LargeBinary(), nullable=False),
        sa.UniqueConstraint("attempt_id", name="uq_certificates_attempt_id"),
    )
    op.create_index("ix_certificates_user_id", "certificates", ["user_id"])


def downgrade():
    op.drop_index("ix_certificates_user_id", table_name="certificates")
    op.drop_table("certificates")
    op.drop_table("certificate_layouts")
    op.create_table(
        "certificates",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("user_id", sa.BigInteger(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("attempt_id", sa.BigInteger(), sa.ForeignKey("test_attempts.id", ondelete="SET NULL"), nullable=True),
        sa.Column("number", sa.String(20), nullable=False, unique=True),
        sa.Column("verify_token", sa.String(43), nullable=False, unique=True),
        sa.Column("full_name", sa.String(170), nullable=False),
        sa.Column("score_pct", sa.Float(), nullable=False),
        sa.Column("topic_scores", postgresql.JSONB(), server_default="[]", nullable=False),
        sa.Column("pdf_path", sa.String(300), nullable=True),
        sa.Column("issued_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoke_reason", sa.String(300), nullable=True),
    )
    op.create_index("ix_certificates_user_id", "certificates", ["user_id"])

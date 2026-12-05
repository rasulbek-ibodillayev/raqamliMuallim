"""E'tirozlar, muhokamalar, konspekt, sertifikatlar."""
from datetime import date, datetime

from sqlalchemy import (BigInteger, Boolean, Date, DateTime, Float, ForeignKey, Identity, Index, Integer, LargeBinary,
                        SmallInteger, String, Text)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from ._base import JSONB, PK, QID, Timestamps, created_at, one_of, pk

OBJ_STATUS = ("review", "accepted", "rejected")
OBJ_REASONS = ("wrong_key", "also_correct", "unclear", "media", "other")


class Objection(Timestamps, db.Model):
    __tablename__ = "objections"
    __table_args__ = (
        one_of("status", OBJ_STATUS),
        one_of("reason", OBJ_REASONS),
        Index("ix_objections_status_created", "status", "created_at"),   # ekspert navbati
    )

    id: Mapped[int] = pk()
    user_id: Mapped[int] = mapped_column(PK, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    question_id: Mapped[int] = mapped_column(QID, ForeignKey("questions.id", ondelete="CASCADE"), index=True)
    question_version: Mapped[int] = mapped_column(Integer)
    attempt_id: Mapped[int | None] = mapped_column(PK, ForeignKey("test_attempts.id", ondelete="SET NULL"))
    reason: Mapped[str] = mapped_column(String(12), default="other", server_default="other")
    text: Mapped[str] = mapped_column(Text)                              # izoh (bo'sh bo'lishi mumkin)
    urgent: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    status: Mapped[str] = mapped_column(String(8), default="review", server_default="review")
    expert_id: Mapped[int | None] = mapped_column(PK, ForeignKey("users.id", ondelete="SET NULL"))
    verdict: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    score_before: Mapped[float | None] = mapped_column(Float)        # qayta hisoblash: 78% → 82%
    score_after: Mapped[float | None] = mapped_column(Float)


class Notification(db.Model):
    """Ixcham: matn saqlanmaydi — kind (services/notify.py) va havola id'sidan tuziladi. 30 kundan keyin o'chadi.
    Kalit (user_id, id): ro'yxat uchun alohida indeks kerak emas."""
    __tablename__ = "notifications"

    user_id: Mapped[int] = mapped_column(PK, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    id: Mapped[int] = mapped_column(BigInteger, Identity(), primary_key=True)
    ref_id: Mapped[int | None] = mapped_column(BigInteger)                 # e'tiroz yoki urinish id'si
    created_at: Mapped[datetime] = created_at()
    kind: Mapped[int] = mapped_column(SmallInteger)
    old_pct: Mapped[int | None] = mapped_column(SmallInteger)
    new_pct: Mapped[int | None] = mapped_column(SmallInteger)


class Discussion(db.Model):
    """Savol bo'yicha muhokama xabarlari (e'tirozga bog'langan bo'lishi mumkin)."""
    __tablename__ = "discussions"
    __table_args__ = (Index("ix_discussions_question_created", "question_id", "created_at"),)

    id: Mapped[int] = pk()
    question_id: Mapped[int] = mapped_column(QID, ForeignKey("questions.id", ondelete="CASCADE"))
    objection_id: Mapped[int | None] = mapped_column(PK, ForeignKey("objections.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(PK, ForeignKey("users.id", ondelete="CASCADE"))
    parent_id: Mapped[int | None] = mapped_column(PK, ForeignKey("discussions.id", ondelete="CASCADE"))
    body: Mapped[str] = mapped_column(Text)
    is_expert: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")  # moderatsiya
    created_at: Mapped[datetime] = created_at()

    author = relationship("User")


class Note(Timestamps, db.Model):
    """Shaxsiy konspekt: dars matnidan belgilangan parcha va/yoki o'z izohi."""
    __tablename__ = "notes"
    __table_args__ = (Index("ix_notes_user_topic", "user_id", "topic_id"),)

    id: Mapped[int] = pk()
    user_id: Mapped[int] = mapped_column(PK, ForeignKey("users.id", ondelete="CASCADE"))
    topic_id: Mapped[int] = mapped_column(PK, ForeignKey("topics.id", ondelete="CASCADE"))
    block_id: Mapped[int | None] = mapped_column(PK, ForeignKey("content_blocks.id", ondelete="SET NULL"))
    quote: Mapped[str | None] = mapped_column(Text)
    text: Mapped[str | None] = mapped_column(Text)
    code: Mapped[str | None] = mapped_column(Text)


class CertificateLayout(db.Model):
    """Sertifikatdagi mavzular ro'yxati (nomlari tartib bilan) — bir marta saqlanadi; sertifikatda faqat foizlar."""
    __tablename__ = "certificate_layouts"

    id: Mapped[int] = mapped_column(SmallInteger, Identity(), primary_key=True)
    topics: Mapped[list] = mapped_column(JSONB)                           # [mavzu nomi, …]
    created_at: Mapped[datetime] = created_at()


class Certificate(db.Model):
    """Ixcham (talablar 7-bo'lim, ~124 bayt): raqam id va yildan (INF-2026-000123), fayl yo'q — sahifa qatordan chiziladi,
    brauzer PDF qiladi. O'zi yetarli: akkaunt o'chsa ism, sana va natija qoladi (user_id NULL), tekshiruv ishlayveradi.
    token — QR havolasidagi 8 baytli tasodifiy son: usiz tekshiruv sahifasi ismni bosh harflar bilan ko'rsatadi."""
    __tablename__ = "certificates"

    id: Mapped[int] = mapped_column(Integer, Identity(), primary_key=True)
    user_id: Mapped[int | None] = mapped_column(PK, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    attempt_id: Mapped[int | None] = mapped_column(PK, ForeignKey("test_attempts.id", ondelete="SET NULL"), unique=True)
    layout_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("certificate_layouts.id"))
    issued_on: Mapped[date] = mapped_column(Date)
    token: Mapped[int] = mapped_column(BigInteger)
    score: Mapped[int] = mapped_column(SmallInteger)                      # yakuniy diagnostika foizi
    full_name: Mapped[str] = mapped_column(String(170))                   # berilgan paytdagi ism (keyin o'zgarmaydi)
    topic_scores: Mapped[bytes] = mapped_column(LargeBinary)              # layout tartibida, har mavzuga 1 bayt (0–100)

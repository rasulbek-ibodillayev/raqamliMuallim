"""Savollar banki (TZ 6.1) va ularning versiyalari."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, Integer, SmallInteger, String, Text, UniqueConstraint, text as sql_text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..extensions import db
from ._base import JSONB, PK, QID, Timestamps, created_at, one_of, pk, qid_pk

Q_TYPES = ("single", "multiple", "open", "matching")
Q_DIFFICULTY = ("easy", "medium", "hard")           # 1, 2, 3-bosqich (chegaralar 90/80/70 — settings'da)
Q_STATUS = ("draft", "review", "approved", "paused", "archived")
Q_SOURCE = ("expert", "ai", "import", "template", "att")   # template — shablon generator; att — yuklangan attestatsiya savoli (09.12)


class Question(Timestamps, db.Model):
    """Joriy holat. Har bir tahrir `question_versions`ga nusxa sifatida yoziladi."""
    __tablename__ = "questions"
    __table_args__ = (
        one_of("type", Q_TYPES),
        one_of("difficulty", Q_DIFFICULTY),
        one_of("status", Q_STATUS),
        one_of("source", Q_SOURCE),
        # Test yig'ishning asosiy so'rovi: kichik mavzu + qiyinlik + tasdiqlangan
        Index("ix_questions_pick", "subtopic_id", "difficulty", "status"),
        # Bir xil parametrli shablon savoli bitta; qisman indeks — oddiy savollar unda joy egallamaydi
        Index("uq_questions_sig", "sig", unique=True, postgresql_where=sql_text("sig IS NOT NULL")),
        # AI tutor (20.12): o'quvchi savoli bankdagi savolga o'xshasa — tayyor javob (pg_trgm, services/ai_tutor.bank_answer)
        Index("ix_questions_text_trgm", "text", postgresql_using="gin", postgresql_ops={"text": "gin_trgm_ops"},
              postgresql_where=sql_text("status = 'approved'")),
    )

    id: Mapped[int] = qid_pk()
    subtopic_id: Mapped[int] = mapped_column(PK, ForeignKey("subtopics.id", ondelete="RESTRICT"))
    type: Mapped[str] = mapped_column(String(10))
    difficulty: Mapped[str] = mapped_column(String(6))
    text: Mapped[str] = mapped_column(Text)
    # Variantlar, kod, rasm, jadval, moslashtirish juftliklari: {"options": [...], "code": "...", "image": "...", ...}
    data: Mapped[dict] = mapped_column(JSONB, default=dict, server_default="{}")
    # To'g'ri javob (indekslar 0 dan): single/multiple {"keys": [1]} | open {"value": "45", "accept": [...]} |
    # matching {"pairs": [r0, r1, ...]} — left[k] ↔ right[pairs[k]]. Tekshiruv: services/content_import.check_question

    answer: Mapped[dict] = mapped_column(JSONB)
    explanation: Mapped[str | None] = mapped_column(Text)
    source: Mapped[str] = mapped_column(String(8), default="expert", server_default="expert")
    status: Mapped[str] = mapped_column(String(8), default="draft", server_default="draft")
    version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    time_limit_s: Mapped[int | None] = mapped_column(SmallInteger)
    sig: Mapped[str | None] = mapped_column(String(120))                 # shablon savoli: "shablon:parametrlar"
    # Masala turi (dars oqimi, 06.12): kirish, yarim yechilgan, to'liq masala va testlar shu turdan
    ptype_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("problem_types.id", ondelete="SET NULL"), index=True)
    author_id: Mapped[int | None] = mapped_column(PK, ForeignKey("users.id", ondelete="SET NULL"))
    reviewer_id: Mapped[int | None] = mapped_column(PK, ForeignKey("users.id", ondelete="SET NULL"))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    subtopic = relationship("Subtopic")
    # O'chirishni baza bajaradi (ON DELETE CASCADE); ORM versiyalarning question_id'sini NULL qilishga urinmaydi
    versions: Mapped[list["QuestionVersion"]] = relationship(back_populates="question",
                                                             order_by="QuestionVersion.version",
                                                             cascade="all, delete-orphan", passive_deletes=True)


class QuestionVersion(db.Model):
    __tablename__ = "question_versions"
    __table_args__ = (UniqueConstraint("question_id", "version"),)

    id: Mapped[int] = pk()
    question_id: Mapped[int] = mapped_column(QID, ForeignKey("questions.id", ondelete="CASCADE"))
    version: Mapped[int] = mapped_column(Integer)
    # Eski versiyalarning nusxasi; joriy versiyada NULL — questions qatorining o'zi (services/versions.py)
    snapshot: Mapped[dict | None] = mapped_column(JSONB(none_as_null=True))
    changed_by: Mapped[int | None] = mapped_column(PK, ForeignKey("users.id", ondelete="SET NULL"))
    change_note: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = created_at()

    question: Mapped[Question] = relationship(back_populates="versions")


class QuestionStat(db.Model):
    """Javoblar statistikasi (qiyinlikni kalibrlash, «qiyin mavzular»). Alohida tor jadval: har javobda questions qatori
    (≈ 400 bayt) qayta yozilmaydi."""
    __tablename__ = "question_stats"

    question_id: Mapped[int] = mapped_column(QID, ForeignKey("questions.id", ondelete="CASCADE"), primary_key=True)
    answered: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    correct: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

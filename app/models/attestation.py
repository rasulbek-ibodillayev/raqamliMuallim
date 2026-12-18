"""Yangi attestatsiya savollari (09.12): admin yuklagan fayllar va o'qituvchilar yozgan haqiqiy natijalar
(services/att_intake.py). Fayl va undagi savollar AI xizmatida (raqamli_ai); bu yerda faqat holat va hisobot."""
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, SmallInteger, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from ._base import JSONB, PK, one_of

UPLOAD_STATUS = ("navbat", "ishlanmoqda", "tayyor", "xato")
UPLOAD_KINDS = ("attestatsiya", "repetitsiya", "demo")
RESULT_STATUS = ("yangi", "korildi")


class AttUpload(db.Model):
    __tablename__ = "att_uploads"
    __table_args__ = (one_of("status", UPLOAD_STATUS),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    file_name: Mapped[str] = mapped_column(String(200))
    stored_name: Mapped[str | None] = mapped_column(String(200))        # AI xizmatidagi nomi (manbalar/attestatsiya_savollari)
    session: Mapped[str] = mapped_column(String(7))                     # YYYY-MM
    kind: Mapped[str] = mapped_column(String(12))
    status: Mapped[str] = mapped_column(String(12), default="navbat", server_default="navbat")
    report: Mapped[dict] = mapped_column(JSONB, default=dict, server_default="{}")
    error: Mapped[str | None] = mapped_column(String(300))
    created_by: Mapped[int | None] = mapped_column(PK, ForeignKey("users.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    done_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AttResult(db.Model):
    """O'qituvchi attestatsiyadan keyin yozgan natija: sayt bashorati (site_pct) bilan solishtirish va esida qolgan savollar."""
    __tablename__ = "att_results"
    __table_args__ = (one_of("status", RESULT_STATUS),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(PK, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    exam_date: Mapped[date] = mapped_column(Date)
    score: Mapped[int] = mapped_column(SmallInteger)                    # foiz, 0–100
    passed: Mapped[bool | None] = mapped_column(Boolean)
    site_pct: Mapped[int | None] = mapped_column(SmallInteger)          # yozgan paytdagi saytdagi eng yaxshi yakuniy natija
    questions: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(8), default="yangi", server_default="yangi")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

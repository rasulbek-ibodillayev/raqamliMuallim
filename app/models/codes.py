"""Tasdiqlash kodi so'rovlari (services/codes.py)."""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from ._base import created_at, pk


class CodeRequest(db.Model):
    """Bitta «kod yuborish» so'rovi. Kodning o'zi saqlanmaydi — HMAC; kod faqat Telegram xabarida (yoki emailda) bo'ladi.
    Telefon yoki email ham saqlanmaydi: key — HMAC. Tasdiqlangach yoki bir kundan keyin qator o'chadi."""
    __tablename__ = "code_requests"

    id: Mapped[int] = pk()
    key: Mapped[int] = mapped_column(BigInteger, index=True)              # kimga: HMAC(raqam yoki email)
    link: Mapped[str] = mapped_column(String(16), unique=True)            # bot havolasi: t.me/<bot>?start=<link>
    purpose: Mapped[int] = mapped_column(SmallInteger)
    code_hash: Mapped[str | None] = mapped_column(String(32))
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    tg_id: Mapped[int | None] = mapped_column(BigInteger, index=True)     # botni shu so'rov bilan ochgan chat
    phone: Mapped[str | None] = mapped_column(String(20))                 # Telegram'dagi boshqa raqam bilan davom etilgan bo'lsa
    created_at: Mapped[datetime] = created_at()

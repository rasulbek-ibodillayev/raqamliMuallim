"""Ovoz keshi. AI jadvallari (ai_cache, ai_usage, rag_*) alohida AI xizmatida: ai_service/, raqamli_ai bazasi."""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from ._base import PK, created_at, pk


class AudioAsset(db.Model):
    """Matn xeshi bo'yicha keshlangan ovoz (services/tts.py): bir matn uchun bir marta yaratiladi, fayl instance/audio/ da.
    used_at — oxirgi tinglangan vaqt (kuniga bir marta yangilanadi): ombor to'lsa eng eskisi o'chiriladi."""
    __tablename__ = "audio_assets"

    id: Mapped[int] = pk()
    text_hash: Mapped[str] = mapped_column(String(64), unique=True)
    block_id: Mapped[int | None] = mapped_column(PK, ForeignKey("content_blocks.id", ondelete="SET NULL"), index=True)
    voice: Mapped[str] = mapped_column(String(40))
    path: Mapped[str] = mapped_column(String(300))
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    size_bytes: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = created_at()
    used_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)

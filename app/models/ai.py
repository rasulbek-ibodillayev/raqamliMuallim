"""Ovoz keshi. AI jadvallari (ai_cache, ai_usage, rag_*) alohida AI xizmatida: ai_service/, raqamli_ai bazasi."""
from datetime import datetime

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from ..extensions import db
from ._base import PK, created_at, pk


class AudioAsset(db.Model):
    """Matn xeshi bo'yicha keshlangan ovoz: bir blok uchun bir marta yaratiladi."""
    __tablename__ = "audio_assets"

    id: Mapped[int] = pk()
    text_hash: Mapped[str] = mapped_column(String(64), unique=True)
    block_id: Mapped[int | None] = mapped_column(PK, ForeignKey("content_blocks.id", ondelete="SET NULL"), index=True)
    voice: Mapped[str] = mapped_column(String(40))
    path: Mapped[str] = mapped_column(String(300))
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    size_bytes: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = created_at()

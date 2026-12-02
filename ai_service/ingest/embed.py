"""Embedding: bitta qat'iy model (config.EMBED_*). Zaxiraga almashtirilmaydi — boshqa model indeksni buzadi.

Limit hisoblagichlari zanjirdagi kabi bazada (`embedding` nomi bilan), paketlar soni bo'yicha. Embedding'siz bo'lak
qidiruvda pg_trgm bilan topiladi.
"""
import logging
import time

from .. import client, router
from ..config import EMBED_DIM, EMBED_MODEL, EMBED_PROVIDER, Config, Target

log = logging.getLogger("ai_service.ingest")
BATCH = 20
# (rpm, rpd) — paketlar soni. Gemini bepul tarifi paketdagi har matnni alohida so'rov deb sanaydi: 100/daqiqa, 1000/kun.
# Cloudflare — kunlik «neuron» byudjeti (rasm o'qish bilan umumiy); 429 kelsa router kabi kutiladi
_LIMITS = {"gemini": (100 // BATCH, 1000 // BATCH), "cloudflare": (60, None)}
TARGET = Target(id="embedding", provider=EMBED_PROVIDER, model=EMBED_MODEL, family=EMBED_PROVIDER,
                rpm=_LIMITS[EMBED_PROVIDER][0], rpd=_LIMITS[EMBED_PROVIDER][1])
MAX_CHARS = 6000                       # bitta matn (model chegarasidan ancha past)


def vector_literal(v: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in v) + "]"


def embed_texts(conn, cfg: Config, texts: list[str], sleep=time.sleep) -> list[list[float]] | None:
    """Bir paket. Kalit yo'q yoki provayder o'chirilgan bo'lsa None (qidiruv matn bo'yicha qoladi)."""
    provider = cfg.providers[TARGET.provider]
    if not provider.api_key:
        return None
    for _ in range(60):
        now = router._now()
        if not router._acquire(conn, TARGET, now):
            sleep(max(1, 60 - now.second))
            continue
        try:
            return client.embed(provider.base_url, provider.api_key, EMBED_MODEL, [t[:MAX_CHARS] for t in texts],
                                dimensions=EMBED_DIM, timeout=cfg.request_timeout,
                                send_dimensions=EMBED_PROVIDER == "gemini")
        except client.ProviderError as e:
            log.warning("embedding: %s %s %s", e.kind, e.status or "", str(e)[:120])
            if e.kind in ("rate", "transient"):
                sleep(e.retry_after or 30)
                continue
            return None
    return None


def embed_pending(conn, cfg: Config, table: str, text_sql: str, key: str = "id", sleep=time.sleep) -> int:
    """Embedding'i yo'q qatorlarni paketlab to'ldiradi; qaytaradi — nechta to'ldirildi."""
    done = 0
    while True:
        rows = conn.execute(f"SELECT {key} AS k, {text_sql} AS t FROM {table} WHERE embedding IS NULL "
                            f"ORDER BY {key} LIMIT {BATCH}").fetchall()
        if not rows:
            return done
        vectors = embed_texts(conn, cfg, [r["t"] or " " for r in rows], sleep=sleep)
        if vectors is None:
            return done
        with conn.transaction():
            for r, v in zip(rows, vectors):
                conn.execute(f"UPDATE {table} SET embedding = %s::halfvec WHERE {key} = %s", (vector_literal(v), r["k"]))
        done += len(rows)

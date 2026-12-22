"""Gibrid qidiruv: pgvector (ma'no) + pg_trgm (so'z), natijalar RRF bilan birlashtiriladi.

Embedding ishlamasa (kalit yo'q, limit tugagan) — faqat pg_trgm. Manba ustuvorligi (manbalar.json) teng ballda oldinga suradi.
"""
import json
from pathlib import Path

from .config import Config
from .ingest import embed, uz

K = 60                 # RRF doimiysi
CANDIDATES = 40
TRGM_THRESHOLD = 0.3


def _priorities() -> dict[str, int]:
    raw = json.loads((Path(__file__).resolve().parent / "manbalar.json").read_text(encoding="utf-8"))
    return {k: int(v.get("ustuvorlik", 0)) for k, v in raw.items() if not k.startswith("_")}


_VEC: dict[str, list] = {}
VEC_KEEP = 64


def _embed(conn, cfg: Config, text: str) -> list | None:
    """So'rov embedding'i; oxirgi VEC_KEEP tasi xotirada (AI tutor bitta savolni ikki marta qidiradi: tayyor javob, kontekst)."""
    if text in _VEC:
        return _VEC[text]
    vector = embed.embed_texts(conn, cfg, [text])
    if vector:
        if len(_VEC) >= VEC_KEEP:
            _VEC.pop(next(iter(_VEC)))
        _VEC[text] = vector
    return vector


def search(conn, cfg: Config, query: str, *, limit: int = 8, topic: str | None = None, use_embedding: bool = True,
           folders: list[str] | None = None) -> dict:
    """folders — faqat shu papkalar (masalan bilim manbalari: savol bazasidagi javob kaliti RAG'ga sizmasin)."""
    norm = uz.fold(query)
    vector = _embed(conn, cfg, uz.clean(query)[0]) if use_embedding else None
    topic_sql = "AND (c.topic_code = %(topic)s OR c.topic_code LIKE %(topic)s || '.%%')" if topic else ""
    if folders:
        topic_sql += " AND src.folder = ANY(%(folders)s)"
    params = {"norm": norm, "topic": topic, "folders": folders, "n": CANDIDATES,
              "vec": embed.vector_literal(vector[0]) if vector else None}
    with conn.transaction():
        conn.execute("SELECT set_config('pg_trgm.word_similarity_threshold', %s, true)", (str(TRGM_THRESHOLD),))
        text_hits = conn.execute(
            f"SELECT c.id, word_similarity(%(norm)s, c.text_norm) AS s FROM rag_chunks c JOIN rag_sources src "
            f"ON src.id = c.source_id AND src.is_active WHERE %(norm)s <%% c.text_norm {topic_sql} "
            f"ORDER BY s DESC LIMIT %(n)s", params).fetchall()
    vec_hits = []
    if vector:
        vec_hits = conn.execute(
            f"SELECT c.id, 1 - (c.embedding <=> %(vec)s::halfvec) AS s FROM rag_chunks c JOIN rag_sources src "
            f"ON src.id = c.source_id AND src.is_active WHERE c.embedding IS NOT NULL {topic_sql} "
            f"ORDER BY c.embedding <=> %(vec)s::halfvec LIMIT %(n)s", params).fetchall()
    scores: dict[int, float] = {}
    cos = {h["id"]: float(h["s"]) for h in vec_hits}          # ma'no yaqinligi — AI tutor tayyor javob chegarasi uchun
    for hits in (vec_hits, text_hits):
        for rank, h in enumerate(hits, 1):
            scores[h["id"]] = scores.get(h["id"], 0.0) + 1.0 / (K + rank)
    if not scores:
        return {"results": [], "mode": "hybrid" if vector else "text"}
    rows = conn.execute(
        "SELECT c.id, c.text, c.page_from, c.page_to, c.topic_code, src.title, src.folder FROM rag_chunks c "
        "JOIN rag_sources src ON src.id = c.source_id WHERE c.id = ANY(%s)", (list(scores),)).fetchall()
    prio = _priorities()
    for r in rows:
        r["score"] = round(scores[r["id"]] + 0.0005 * prio.get(r["folder"], 0), 5)
        r["cos"] = cos.get(r["id"])
    rows.sort(key=lambda r: r["score"], reverse=True)
    return {"results": rows[:limit], "mode": "hybrid" if vector else "text"}

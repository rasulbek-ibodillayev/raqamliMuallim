"""Spetsifikatsiya katalogi: bo'limlar va kichik mavzular. Savollar va darslik bo'laklari shu kodlarga bog'lanadi.

Katalog git'dagi faylda (ai_service/spetsifikatsiya/<versiya>.json) — versiyalanadi, farqi ko'rinadi, qo'lda tuzatiladi.
Qoralamani model spetsifikatsiya matnidan tuzadi (`python -m ai_service spetsifikatsiya <pdf> <versiya>`).
"""
import json
import re
from pathlib import Path

from . import embed, uz
from .llm import Caller
from .readers import read

CATALOG_DIR = Path(__file__).resolve().parent.parent / "spetsifikatsiya"


def draft(conn, cfg, pdf: Path, version: str) -> Path:
    text = "\n".join(p.text for p in read(pdf))
    data = Caller(conn, cfg).json("spetsifikatsiya", uz.clean(text)[0], profile="quality",
                                  required=("bolimlar",), max_tokens=8192)
    data.pop("_target", None)
    data["manba"], data["versiya"] = pdf.name, version
    CATALOG_DIR.mkdir(exist_ok=True)
    out = CATALOG_DIR / f"{version}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def current_version() -> str:
    # Faqat versiya fayllari («2025.json»): yonidagi darslar-2025.json va boshqa kataloglar versiya emas
    files = sorted((p for p in CATALOG_DIR.glob("*.json") if re.fullmatch(r"\d{4}(\.\d+)?", p.stem)),
                   key=lambda p: [int(x) for x in p.stem.split(".")])
    if not files:
        raise FileNotFoundError("spetsifikatsiya katalogi yo'q: python -m ai_service spetsifikatsiya <pdf> <versiya>")
    return files[-1].stem


def catalog(version: str | None = None) -> dict:
    return json.loads((CATALOG_DIR / f"{version or current_version()}.json").read_text(encoding="utf-8"))


def leaves(data: dict) -> list[dict]:
    """Bog'lanadigan eng mayda mavzular: kichik mavzusi bor mavzu o'rniga uning kichik mavzulari."""
    out = []
    for sec in data["bolimlar"]:
        for sub in sec.get("mavzular") or []:
            out += sub.get("kichik") or [sub]
    return out


def load(conn, cfg, version: str | None = None) -> int:
    """Katalogni bazaga yozadi (o'zgargan mavzuning embedding'i yangilanadi). Qaytaradi — embedding'i yangilangan
    mavzular soni (0 dan katta bo'lsa — bog'lashni qaytadan hisoblash kerak)."""
    version = version or current_version()
    data = catalog(version)
    rows = []
    for sec in data["bolimlar"]:
        rows.append((str(sec["kod"]), None, sec["nom"], sec.get("tavsif") or "", sec.get("savollar"), sec.get("daraja")))
        for sub in sec.get("mavzular") or []:
            rows.append((str(sub["kod"]), str(sec["kod"]), sub["nom"], sub.get("tavsif") or "", None, None))
            for leaf in sub.get("kichik") or []:
                rows.append((str(leaf["kod"]), str(sub["kod"]), leaf["nom"], leaf.get("tavsif") or "", None, None))
    with conn.transaction():
        conn.execute("DELETE FROM spec_topics WHERE version = %s AND NOT (code = ANY(%s))", (version, [r[0] for r in rows]))
        for code, parent, title, desc, count, level in rows:
            conn.execute(
                "INSERT INTO spec_topics (version, code, parent, title, description, questions, level) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (version, code) DO UPDATE SET parent = EXCLUDED.parent, "
                "title = EXCLUDED.title, description = EXCLUDED.description, questions = EXCLUDED.questions, "
                "level = EXCLUDED.level, embedding = CASE WHEN spec_topics.title = EXCLUDED.title AND "
                "spec_topics.description = EXCLUDED.description THEN spec_topics.embedding END",
                (version, code, parent, title, desc, count, level))
    pending = conn.execute("SELECT s.code, s.title, s.description, p.title AS section FROM spec_topics s "
                           "LEFT JOIN spec_topics p ON p.version = s.version AND p.code = s.parent "
                           "WHERE s.version = %s AND s.embedding IS NULL", (version,)).fetchall()
    done = 0
    for i in range(0, len(pending), embed.BATCH):
        batch = pending[i:i + embed.BATCH]
        texts = [f"{r['section'] + ': ' if r['section'] else ''}{r['title']}. {r['description']}" for r in batch]
        vectors = embed.embed_texts(conn, cfg, texts)
        if vectors is None:
            break
        with conn.transaction():
            for r, v in zip(batch, vectors):
                conn.execute("UPDATE spec_topics SET embedding = %s::halfvec WHERE version = %s AND code = %s",
                             (embed.vector_literal(v), version, r["code"]))
        done += len(batch)
    return done

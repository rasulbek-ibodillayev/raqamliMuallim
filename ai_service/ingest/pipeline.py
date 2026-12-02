"""Indekslash: `python -m ai_service indeks [papka ...] [--fayl NOM] [--max-rpm N] [--qayta]`.

Har fayl sha256 bo'yicha bir marta ishlanadi: o'zgarmagani o'tkaziladi, o'zgargani qayta yoziladi, o'chirilgani indeksdan
olinadi; bir xil mazmunli ikkinchi fayl (nusxa) o'tkaziladi. Model natijalari keshda — uzilsa, qayta ishga tushirilganda
ishlangan sahifalar uchun token sarflanmaydi. Oxirida qisqa hisobot (matnning o'zi chiqarilmaydi).
"""
import argparse
import hashlib
import json
import logging
import time
from collections import Counter
from pathlib import Path

from .. import db, router
from ..config import EMBED_MODEL, Config
from . import chunker, embed, questions, sessions, spec, uz
from .llm import Caller, image_part, render_page
from .readers import UnsupportedFile, docx_blocks, read

log = logging.getLogger("ai_service.ingest")
HERE = Path(__file__).resolve().parent.parent
ROOT = HERE / "manbalar"
IMAGES = ROOT / "_rasmlar"                      # savol rasmlari (sahifa yoki DOCX'dagi rasm), git'ga kirmaydi
MIN_IMAGE = 8 * 1024                             # bundan kichik rasm — belgi/ikonka, o'qilmaydi
DOCX_TEXT_BLOCK = 3500
INDEX_VER = f"{chunker.VERSION}+{EMBED_MODEL.rsplit('/', 1)[-1]}"


def folders() -> dict[str, dict]:
    raw = json.loads((HERE / "manbalar.json").read_text(encoding="utf-8"))
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def _save_image(data: bytes, ext: str = ".jpg") -> str:
    digest = hashlib.sha256(data).hexdigest()
    IMAGES.mkdir(exist_ok=True)
    path = IMAGES / f"{digest}{ext}"
    if not path.exists():
        path.write_bytes(data)
    return digest


# --- manba yozuvi ---------------------------------------------------------------------------------------------------

def _source(conn, path: Path, folder: str, checksum: str, meta: dict, force: bool = False
            ) -> tuple[dict | None, str]:
    """(manba qatori, holat): skip — o'zgarmagan; copy — boshqa fayl bilan bir xil; new — ishlanadi.

    meta: {"session", "kind", "weight"} — sessiyalar.json va manbalar.json keyin o'zgarsa ham har safar yangilanadi.
    """
    uri = f"{folder}/{path.name}"
    session, kind, weight = meta["session"], meta["kind"], meta["weight"]
    row = conn.execute("SELECT id, checksum, status FROM rag_sources WHERE uri = %s", (uri,)).fetchone()
    if row and row["checksum"] == checksum and row["status"] == "done" and not force:
        conn.execute("UPDATE rag_sources SET session = %s, session_kind = %s, weight = %s WHERE id = %s",
                     (session, kind, weight, row["id"]))
        return row, "skip"
    other = conn.execute("SELECT uri FROM rag_sources WHERE checksum = %s AND uri <> %s", (checksum, uri)).fetchone()
    if other:
        return None, "copy:" + other["uri"]
    if row and row["checksum"] != checksum:
        conn.execute("DELETE FROM rag_sources WHERE id = %s", (row["id"],))     # bo'laklar va savol joylari ham
        row = None
    if row is None:
        row = conn.execute(
            "INSERT INTO rag_sources (title, kind, uri, checksum, folder, session, session_kind, weight, status) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'new') RETURNING id, checksum, status",
            (path.stem[:300], folder, uri, checksum, folder, session, kind, weight)).fetchone()
    else:
        conn.execute("UPDATE rag_sources SET session = %s, session_kind = %s, weight = %s, status = 'new', error = NULL, "
                     "updated_at = now() WHERE id = %s", (session, kind, weight, row["id"]))
    return row, "new"


def _done(conn, source_id: int, pages: int, failed: int = 0) -> None:
    """failed > 0 — «partial»: o'qilgan sahifalar indeksda, qolganlari keyingi ishga tushirishda qayta uriniladi."""
    conn.execute("UPDATE rag_sources SET status = %s, pages = %s, error = %s, updated_at = now() WHERE id = %s",
                 ("partial" if failed else "done", pages, f"{failed} sahifa o'qilmadi" if failed else None, source_id))


def _try(caller: Caller, name: str, content, **kw) -> dict | None:
    """Model chaqiruvi; hech bir bo'g'in bajara olmasa None — sahifa «failed» deb yoziladi."""
    try:
        return caller.json(name, content, **kw)
    except router.Unavailable as e:
        log.warning("sahifa o'tkazib yuborildi (%s): %s", name, str(e) or "hamma model rad etdi")
        return None


def _save_pages(conn, source_id: int, pages: list[dict]) -> None:
    with conn.transaction():
        conn.execute("DELETE FROM rag_pages WHERE source_id = %s", (source_id,))
        for p in pages:
            conn.execute("INSERT INTO rag_pages (source_id, number, method, text, target, needs_review) "
                         "VALUES (%s, %s, %s, %s, %s, %s)",
                         (source_id, p["number"], p["method"], p["text"], p.get("target"), p.get("review", False)))


# --- bilim manbalari (darslik, spetsifikatsiya) -----------------------------------------------------------------------

def _knowledge_pages(caller: Caller, path: Path) -> list[dict]:
    pages = []
    for page in read(path):
        if page.needs_ocr and path.suffix.lower() == ".pdf":
            data = _try(caller, "ocr_matn", [image_part(render_page(path, page.number))], profile="vision",
                        required=("matn",))
            if data is None:
                pages.append({"number": page.number, "method": "failed", "text": "", "review": True})
                continue
            pages.append({"number": page.number, "method": "vision", "text": str(data["matn"]),
                          "target": data["_target"], "review": data.get("sifat") == "yomon"})
        else:
            pages.append({"number": page.number, "method": "text" if path.suffix.lower() == ".pdf" else "docx",
                          "text": page.text})
    texts, _ = uz.strip_noise([p["text"] for p in pages])
    for p, t in zip(pages, texts):
        p["text"] = uz.clean(t)[0]
    return pages


def index_knowledge(conn, cfg: Config, caller: Caller, path: Path, source_id: int) -> dict:
    pages = _knowledge_pages(caller, path)
    _save_pages(conn, source_id, pages)
    chunks = chunker.chunk([(p["number"], p["text"]) for p in pages if p["text"].strip()])
    with conn.transaction():
        conn.execute("DELETE FROM rag_chunks WHERE source_id = %s", (source_id,))
        for c in chunks:
            conn.execute("INSERT INTO rag_chunks (source_id, position, text, text_norm, page_from, page_to, index_ver, "
                         "token_count) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                         (source_id, c.position, c.text, uz.fold(c.text), c.page_from, c.page_to, INDEX_VER,
                          min(32767, len(c.text) // 4)))
    failed = sum(p["method"] == "failed" for p in pages)
    _done(conn, source_id, len(pages), failed)
    return {"pages": len(pages), "vision": sum(p["method"] == "vision" for p in pages), "chunks": len(chunks),
            **({"failed": failed} if failed else {})}


# --- savollar --------------------------------------------------------------------------------------------------------

def _question_pages(caller: Caller, path: Path) -> tuple[list[tuple[int, dict]], list[dict], dict[int, str]]:
    """(sahifa raqami, ajratilgan JSON), sahifa yozuvlari, sahifa → rasm xeshi."""
    extracted, page_rows, images = [], [], {}
    if path.suffix.lower() == ".pdf":
        for page in read(path):
            jpeg = render_page(path, page.number, color=True)
            data = _try(caller, "savol_ajratish", [image_part(jpeg)], profile="vision", required=("savollar",))
            if data is None:
                page_rows.append({"number": page.number, "method": "failed", "text": "", "review": True})
                continue
            extracted.append((page.number, data))
            images[page.number] = _save_image(jpeg)
            page_rows.append({"number": page.number, "method": "vision", "target": data["_target"],
                              "text": json.dumps(data.get("savollar"), ensure_ascii=False)[:100_000],
                              "review": data.get("sifat") == "yomon"})
        return extracted, page_rows, images
    # DOCX: matn bloklari (belgilangan javoblar **...** bilan) va rasmlar alohida
    number, buf = 0, []

    def flush():
        nonlocal number, buf
        if not "".join(buf).strip():
            buf = []
            return
        number += 1
        text = "\n".join(buf)
        data = _try(caller, "savol_ajratish", text, profile="fast", required=("savollar",))
        if data is None:
            page_rows.append({"number": number, "method": "failed", "text": text, "review": True})
            buf = []
            return
        extracted.append((number, data))
        page_rows.append({"number": number, "method": "docx", "target": data["_target"], "text": text})
        buf = []

    for kind, value in docx_blocks(path):
        if kind == "text":
            buf.append(value)
            if sum(map(len, buf)) >= DOCX_TEXT_BLOCK:
                flush()
            continue
        name, data_bytes = value
        if len(data_bytes) < MIN_IMAGE or not name.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp")):
            continue
        flush()
        number += 1
        mime = "image/png" if name.lower().endswith(".png") else "image/jpeg"
        data = _try(caller, "savol_ajratish", [image_part(data_bytes, mime)], profile="vision", required=("savollar",))
        if data is None:
            page_rows.append({"number": number, "method": "failed", "text": "", "review": True})
            continue
        digest = _save_image(data_bytes, "." + name.rsplit(".", 1)[-1].lower())
        if not data.get("savollar") and extracted and extracted[-1][1].get("savollar"):
            extracted[-1][1]["savollar"][-1]["rasm"] = True                # savolsiz rasm — oldingi savolning rasmi
            images[extracted[-1][0]] = digest
        else:
            extracted.append((number, data))
            images[number] = digest
        page_rows.append({"number": number, "method": "vision", "target": data["_target"],
                          "text": json.dumps(data.get("savollar"), ensure_ascii=False)[:100_000]})
    flush()
    return extracted, page_rows, images


def _drop_orphans(conn) -> int:
    """Hech bir faylda qolmagan savollar (fayl o'zgargan, o'chirilgan yoki qayta ishlanmoqda)."""
    return conn.execute("DELETE FROM src_questions q WHERE NOT EXISTS ("
                        "SELECT 1 FROM src_question_occurrences o WHERE o.question_id = q.id)").rowcount


def index_questions(conn, cfg: Config, caller: Caller, path: Path, source_id: int) -> dict:
    extracted, page_rows, images = _question_pages(caller, path)
    _save_pages(conn, source_id, page_rows)
    items = questions.process(extracted)
    with conn.transaction():
        conn.execute("DELETE FROM src_question_occurrences WHERE source_id = %s", (source_id,))
        _drop_orphans(conn)
        ids, in_file = [], []
        for n, it in enumerate(items, 1):
            digest = questions.text_hash(it)
            meta_image = images.get(it.page) if it.has_image else None
            row = conn.execute(
                "INSERT INTO src_questions (text_hash, qtype, text, options, answer, has_image, flags, fixes) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (text_hash) DO UPDATE SET "
                # Eski javob boshqa faylda tasdiqlansa qoladi; tasdiqlanmasa (fayl qayta ishlangan, qoida o'zgargan) —
                # yangisi, u ham bo'lmasa boshqa fayldagi javob
                "answer = CASE WHEN EXISTS (SELECT 1 FROM src_question_occurrences o WHERE o.question_id = src_questions.id "
                "AND o.answer = src_questions.answer) THEN src_questions.answer ELSE COALESCE(EXCLUDED.answer, "
                "(SELECT o.answer FROM src_question_occurrences o WHERE o.question_id = src_questions.id "
                "AND o.answer IS NOT NULL ORDER BY o.source_id LIMIT 1)) END, "
                "has_image = src_questions.has_image OR EXCLUDED.has_image, "
                "flags = ARRAY(SELECT DISTINCT unnest(src_questions.flags || EXCLUDED.flags)) RETURNING id, answer",
                (digest, it.qtype, it.text, json.dumps(it.options, ensure_ascii=False),
                 json.dumps(it.answer) if it.answer else None, it.has_image, sorted(it.flags),
                 json.dumps(it.fixes + ([{"tur": "rasm", "oldin": "", "keyin": meta_image}] if meta_image else []),
                            ensure_ascii=False))).fetchone()
            ids.append(row["id"])
            if "key_conflict" in it.flags:
                in_file.append(row["id"])
            conn.execute("INSERT INTO src_question_occurrences (question_id, source_id, page, number, raw, answer) "
                         "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING",
                         (row["id"], source_id, it.page, it.number or n, it.raw[:20_000],
                          json.dumps(it.answer) if it.answer else None))
        # key_conflict qaytadan hisoblanadi (qo'shilib borsa, tuzatilgan fayldan keyin ham qolardi): fayl ichidagi
        # ziddiyat yoki fayllar orasida turli javob (harf katta-kichikligi farq emas)
        conn.execute(
            "UPDATE src_questions q SET flags = CASE WHEN q.id = ANY(%(own)s) OR (SELECT count(DISTINCT lower(o.answer::text)) "
            "FROM src_question_occurrences o WHERE o.question_id = q.id AND o.answer IS NOT NULL) > 1 "
            "THEN ARRAY(SELECT DISTINCT unnest(array_remove(q.flags, 'key_conflict') || '{key_conflict}')) "
            "ELSE array_remove(q.flags, 'key_conflict') END WHERE q.id = ANY(%(ids)s)", {"own": in_file, "ids": ids})
    # Takror savol fayllar orasida «no_key» bo'lib qolmasin: boshqa faylda kalit topilgan bo'lsa belgi olinadi
    conn.execute("UPDATE src_questions SET flags = array_remove(flags, 'no_key') WHERE answer IS NOT NULL AND 'no_key' = ANY(flags)")
    failed = sum(p["method"] == "failed" for p in page_rows)
    _done(conn, source_id, len(page_rows), failed)
    flags = Counter(f for it in items for f in it.flags)
    return {"pages": len(page_rows), "questions": len(items), "keys": sum(it.answer is not None for it in items),
            "flags": dict(flags), **({"failed": failed} if failed else {})}


# --- mavzuga bog'lash ------------------------------------------------------------------------------------------------

def link_topics(conn, version: str) -> dict:
    """Embedding bo'yicha eng yaqin kichik mavzu (LLM'siz). Ball 13c qamrov tahlilida tekshiriladi."""
    n = {}
    for table in ("rag_chunks", "src_questions"):
        n[table] = conn.execute(
            f"UPDATE {table} t SET topic_code = s.code, topic_score = s.score FROM ("
            f"  SELECT t2.id, best.code, best.score FROM {table} t2 CROSS JOIN LATERAL ("
            f"    SELECT code, 1 - (st.embedding <=> t2.embedding) AS score FROM spec_topics st "
            f"    WHERE st.version = %s AND st.parent IS NOT NULL AND st.embedding IS NOT NULL "
            f"    ORDER BY st.embedding <=> t2.embedding LIMIT 1) best "
            f"  WHERE t2.embedding IS NOT NULL AND t2.topic_code IS NULL) s WHERE t.id = s.id", (version,)).rowcount
    return n


# --- asosiy ----------------------------------------------------------------------------------------------------------

def run(conn, cfg: Config, only: list[str] | None = None, file: str | None = None, max_rpm: int = 15,
        force: bool = False) -> dict:
    caller = Caller(conn, cfg, max_rpm=max_rpm)
    config = folders()
    report = {"files": Counter(), "details": [], "errors": []}
    seen_uris = set()
    for folder, opts in config.items():
        if only and folder not in only:
            continue
        base = ROOT / folder
        if not base.is_dir():
            continue
        dates = sessions.load(base) if opts.get("sessiya") else {}
        for path in sorted(p for p in base.iterdir() if p.is_file() and p.name != "sessiyalar.json"):
            seen_uris.add(f"{folder}/{path.name}")
            if file and file not in path.name:
                continue
            checksum = sha256(path)
            info = dates.get(path.name) or {}
            kind = info.get("tur") if opts.get("sessiya") else None
            meta = {"session": info.get("sessiya"), "kind": kind,
                    "weight": float(opts.get("koeffitsiyent", 1.0)) * float((opts.get("tur_koeffitsiyent") or {}).get(kind, 1.0))}
            row, state = _source(conn, path, folder, checksum, meta, force)
            if state != "new":
                report["files"]["skip" if state == "skip" else "copy"] += 1
                continue
            started = time.monotonic()
            try:
                if opts["rol"] == "bilim":
                    info = index_knowledge(conn, cfg, caller, path, row["id"])
                else:
                    info = index_questions(conn, cfg, caller, path, row["id"])
            except (UnsupportedFile, router.Unavailable, json.JSONDecodeError) as e:
                msg = str(e) or type(e).__name__
                conn.execute("UPDATE rag_sources SET status = 'error', error = %s, updated_at = now() WHERE id = %s",
                             (msg[:500], row["id"]))
                report["errors"].append(f"{folder}/{path.name}: {msg[:120]}")
                report["files"]["error"] += 1
                continue
            report["files"]["partial" if info.get("failed") else "done"] += 1
            report["details"].append({"fayl": f"{folder}/{path.name}", "s": round(time.monotonic() - started), **info})
            log.info("%s/%s: %s", folder, path.name, info)
    if not only and not file:                                         # papkadan o'chirilgan fayllar indeksdan olinadi
        gone = conn.execute("DELETE FROM rag_sources WHERE NOT (uri = ANY(%s)) RETURNING uri", (list(seen_uris),)).fetchall()
        report["removed"] = [r["uri"] for r in gone]
    _drop_orphans(conn)
    report["embedded"] = {
        "rag_chunks": embed.embed_pending(conn, cfg, "rag_chunks", "text"),
        "src_questions": embed.embed_pending(conn, cfg, "src_questions",
                                             "text || ' ' || (SELECT string_agg(o, ' ') FROM jsonb_array_elements_text(options) o)"),
    }
    try:
        version = spec.current_version()
        spec.load(conn, cfg, version)                                  # embedding'i yo'q mavzular (model almashganda)
        report["linked"] = link_topics(conn, version)
    except FileNotFoundError:
        report["linked"] = "spetsifikatsiya katalogi yo'q"
    report["llm"] = {"calls": caller.calls, "cached": caller.cached}
    report["files"] = dict(report["files"])
    return report


def main(cfg: Config, argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m ai_service indeks")
    ap.add_argument("folders", nargs="*")
    ap.add_argument("--fayl")
    ap.add_argument("--max-rpm", type=int, default=15)
    ap.add_argument("--qayta", action="store_true", help="o'zgarmagan fayllarni ham qayta ishlash (model natijalari keshdan)")
    args = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with db.connect(cfg.database_url) as conn:
        db.migrate(conn)
        report = run(conn, cfg, args.folders or None, args.fayl, args.max_rpm, args.qayta)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 1 if report["errors"] else 0

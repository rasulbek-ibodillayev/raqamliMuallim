"""Yangi attestatsiya savollari saytdan (09.12, «takomillashtirish» 1–3-bosqichlar).

Admin saytda fayl yuklaydi → sayt `POST /v1/manbalar` bilan shu yerga beradi (manbalar/attestatsiya_savollari/, sana va
tur sessiyalar.json ga) → saytning fon vazifasi `POST /v1/manbalar/ishlash` ni chaqiradi: savollar ajratiladi (indeks,
ingest/pipeline.py), spetsifikatsiya bargi va darsga bog'lanadi (lesson_link.link), yechuvchi mustaqil yechadi (solver).
Sayt keyin `GET /v1/attestatsiya?dan=<id>` bilan savollarni ekspert navbatiga oladi va `GET /v1/dolzarblik` bilan
darslar dolzarbligini yangilaydi. `POST /v1/tur-qoralama` — bog'langan savollardan yangi masala turining qoralamasi.
Hammasi takror chaqirilsa xavfsiz: fayl sha256 bo'yicha bir marta ishlanadi, model javoblari keshda.
"""
import json
import logging
import re
from pathlib import Path

from . import lesson_link, lessons, router, solver
from .config import Config
from .ingest import pipeline
from .ingest.llm import prompt

log = logging.getLogger("ai_service.intake")

FOLDER = "attestatsiya_savollari"
KINDS = ("attestatsiya", "repetitsiya", "demo")
EXTS = (".pdf", ".docx", ".jpg", ".jpeg", ".png")
MAX_BYTES = 30 * 1024 * 1024
PAGE = 200
_SESSION = re.compile(r"^20\d{2}(-(0[1-9]|1[0-2]))?$")


class BadUpload(ValueError):
    pass


def folder() -> Path:
    return pipeline.ROOT / FOLDER


def safe_name(name: str) -> str:
    """Fayl nomi: faqat harf, raqam, nuqta, chiziqcha (yo'l belgilari va bo'shliqlar olib tashlanadi)."""
    stem, dot, ext = Path(str(name or "")).name.rpartition(".")
    ext = ("." + ext.lower()) if dot else ""
    stem = re.sub(r"[^\w.-]+", "_", stem, flags=re.UNICODE).strip("._")[:80]
    if ext not in EXTS or not stem:
        raise BadUpload("fayl")
    return stem + ext


def save_upload(name: str, data: bytes, session: str, kind: str) -> str:
    """Faylni manbalar papkasiga yozadi, sanasi va turini sessiyalar.json ga. → fayl nomi."""
    fname = safe_name(name)
    if not data or len(data) > MAX_BYTES:
        raise BadUpload("hajm")
    if not _SESSION.match(session or ""):
        raise BadUpload("sessiya")
    if kind not in KINDS:
        raise BadUpload("tur")
    base = folder()
    base.mkdir(parents=True, exist_ok=True)
    path = base / fname
    if path.exists() and path.read_bytes() != data:              # boshqa mazmun — nom band, yangisiga raqam qo'shiladi
        stem, ext = fname.rsplit(".", 1)
        n = 2
        while (base / f"{stem}-{n}.{ext}").exists():
            n += 1
        fname = f"{stem}-{n}.{ext}"
        path = base / fname
    path.write_bytes(data)
    meta_path = base / "sessiyalar.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    meta[fname] = {"sessiya": session, "tur": kind}
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return fname


def source_questions(conn, fname: str) -> list[int]:
    return [r["question_id"] for r in conn.execute(
        "SELECT DISTINCT o.question_id FROM src_question_occurrences o JOIN rag_sources s ON s.id = o.source_id "
        "WHERE s.uri = %s", (f"{FOLDER}/{fname}",))]


def process(conn, cfg: Config, fname: str, max_rpm: int = 10, solve: bool = True) -> dict:
    """Bitta fayl: ajratish → bog'lash → yechish. Qayta chaqirilsa ishlangan qismlar o'tkaziladi."""
    if not (folder() / fname).is_file():
        raise LookupError(fname)
    rep = pipeline.run(conn, cfg, only=[FOLDER], file=fname, max_rpm=max_rpm)
    out = {"fayllar": rep.get("files"), "xatolar": rep.get("errors") or []}
    ids = source_questions(conn, fname)
    out["savollar"] = len(ids)
    try:
        lesson_link.sync(conn)
        out["boglandi"] = lesson_link.link(conn).get("boglandi")
    except Exception as e:                                       # embedding provayderi ishlamasa ham savollar saqlanadi
        log.warning("bog'lash: %s", e)
        out["boglash_xato"] = str(e)[:200]
    if solve and ids:
        out["yechish"] = solve_ids(conn, cfg, ids, max_rpm)
    return out


def solve_ids(conn, cfg: Config, ids: list[int], max_rpm: int = 10) -> dict:
    solver.mark_unsolvable(conn)
    qs = conn.execute(solver._Q + "WHERE q.id = ANY(%s) AND q.verdict IS NULL ORDER BY q.id", (ids,)).fetchall()
    pacer, streak, done = solver.Pacer(max_rpm), [], {}
    for i in range(0, len(qs), solver.BATCH):
        try:
            for k, v in solver._group(conn, cfg, pacer, qs[i:i + solver.BATCH], streak).items():
                done[k] = done.get(k, 0) + v
        except solver.Stop as e:
            done["toxtadi"] = str(e)
            break
    return done


# --- saytga ---------------------------------------------------------------------------------------------------------

def _image(fixes) -> str | None:
    for f in fixes or []:
        if isinstance(f, dict) and f.get("tur") == "rasm" and f.get("keyin"):
            return f["keyin"]
    return None


def _ai_answer(sols: dict) -> dict | None:
    for role in ("A", "C", "B"):
        a = (sols.get(role) or {}).get("answer")
        if a:
            return a
    return None


def att_questions(conn, after: int = 0, limit: int = PAGE) -> list[dict]:
    """Attestatsiya (va repetitsiya/demo) fayllaridan savollar id tartibida: matn, variantlar, kalit, AI javobi, hukm,
    dars, eng so'nggi sessiya. Sayt ekspert navbatiga oladi."""
    rows = conn.execute(
        "SELECT q.id, q.qtype, q.text, q.options, q.answer, q.has_image, q.fixes, q.topic_code, q.lesson_code, "
        "q.lesson_score, q.verdict, q.flags, max(s.session) AS session, "
        "(array_agg(s.session_kind ORDER BY s.weight DESC))[1] AS kind FROM src_questions q "
        "JOIN src_question_occurrences o ON o.question_id = q.id JOIN rag_sources s ON s.id = o.source_id "
        "WHERE q.id > %s AND s.uri LIKE %s GROUP BY q.id ORDER BY q.id LIMIT %s",
        (after, FOLDER + "/%", max(1, min(limit, PAGE)))).fetchall()
    sols = solver.solutions(conn, [r["id"] for r in rows]) if rows else {}
    out = []
    for r in rows:
        out.append({"id": r["id"], "qtype": r["qtype"], "text": r["text"], "options": r["options"] or [],
                    "key": r["answer"], "ai": _ai_answer(sols.get(r["id"], {})), "verdict": r["verdict"],
                    "flags": r["flags"] or [], "image": _image(r["fixes"]), "topic_code": r["topic_code"],
                    "lesson_code": r["lesson_code"], "lesson_score": r["lesson_score"], "session": r["session"],
                    "kind": r["kind"]})
    return out


def relevance(conn, version: str = lessons.VERSION) -> dict[str, float]:
    """Darslar dolzarbligi (0–1, bo'lim ichida eng dolzarbi 1) — katalog faylini yozmasdan (lesson_link.set_relevance)."""
    data = json.loads(Path(str(lessons.CATALOG).format(v=version)).read_text(encoding="utf-8"))
    rows = conn.execute("SELECT q.id, q.lesson_code, s.session, s.weight FROM src_questions q JOIN src_question_occurrences o "
                        "ON o.question_id = q.id JOIN rag_sources s ON s.id = o.source_id "
                        "WHERE q.lesson_code IS NOT NULL AND s.session IS NOT NULL").fetchall()
    lesson_link.set_relevance(data, [(r["id"], r["lesson_code"], r["session"], r["weight"]) for r in rows])
    return {l["kod"]: float(l.get("dolzarblik") or 0) for t in data["mavzular"] for l in t["darslar"]}


# --- 3-bosqich: yangi masala turi qoralamasi ----------------------------------------------------------------------------

def _clean_type(raw: dict) -> dict | None:
    if not isinstance(raw, dict):
        return None
    name = " ".join(str(raw.get("nom") or "").split())[:120]
    kind = raw.get("tur") if raw.get("tur") in ("hisob", "bilim") else "hisob"
    theory = " ".join(str(raw.get("nazariya") or "").split())[:900]
    methods = []
    for m in raw.get("usullar") or []:
        if isinstance(m, dict) and str(m.get("nom") or "").strip():
            steps = [" ".join(str(s).split())[:300] for s in m.get("qadamlar") or [] if str(s).strip()][:6]
            if steps:
                methods.append({"nom": " ".join(str(m["nom"]).split())[:80], "qadamlar": steps})
    if not name or not theory or not methods:
        return None
    return {"nom": name, "tur": kind, "nazariya": theory, "usullar": methods[:3]}


def type_draft(conn, cfg: Config, body: dict) -> dict:
    """{dars, dars_nomi, mavjud_turlar, savollar: [matn]} → {nom, tur, nazariya, usullar}. ValueError — model yaroqsiz javob."""
    from .materials import _txt
    system, pv = prompt("tur_qoralama")
    qs = [_txt(x, 900) for x in (body.get("savollar") or [])[:8] if _txt(x, 900)]
    if not qs:
        raise ValueError("savollar")
    parts = [f"Dars: {_txt(body.get('dars'), 20)} {_txt(body.get('dars_nomi'), 200)}",
             "Darsdagi mavjud turlar (takrorlama): " + ("; ".join(_txt(x, 120) for x in (body.get("mavjud_turlar") or [])[:20]) or "yo'q"),
             "Haqiqiy attestatsiya savollari (yangi tur shulardan):\n" + "\n---\n".join(qs)]
    req = router.Request(profile="quality", kind="tur_qoralama", json_mode=True, cache=True, prompt_version=pv,
                         required_keys=("nom", "nazariya", "usullar"), max_tokens=2500, temperature=0.3,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}])
    out = router.complete(conn, cfg, req)
    got = _clean_type(json.loads(out["text"]))
    if got is None:
        raise ValueError("model")
    return got

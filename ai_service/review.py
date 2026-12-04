"""13e: eski savollar yechimlari ekspertizasi va yechish usullari bazasi.

Navbat — `solver` hukm bergan savollar (`review_status = kutmoqda`), `review_priority` bo'yicha: kalit shubhali va
modellar kelishmagani birinchi, kelishganlari oxirida. Ekspert (asosiy saytdan):
- tasdiqlaydi (kalit to'g'ri) yoki kalitni tuzatadi — `answer` yangilanadi, eskisi `fixes` ga;
- rad etadi (savol buzilgan, spetsifikatsiyaga mos emas) — izoh bilan;
- tasdiqlashda yechimni «usul» qiladi: dars bo'yicha `ai_usullar` — AI tutor javobida eng ustuvor manba (`for_query`),
  o'qituvchiga darsda «Yechish usullari» (`/v1/usullar`).
"""
import json
import re
from pathlib import Path

from .lesson_link import stems
from .tutor import blocks as parse_blocks

PAGE = 20
STATUSES = ("kutmoqda", "tasdiqlandi", "rad")
IMAGES = Path(__file__).resolve().parent / "manbalar" / "_rasmlar"
_DIGEST = re.compile(r"^[0-9a-f]{64}$")
METHOD_MIN_STEMS = 3            # javob savoliga usul shuncha umumiy so'z o'zagi bo'lsa qo'shiladi
METHODS_IN_ANSWER = 2


class BadDecision(ValueError):
    pass


def blocks_text(bs: list[dict]) -> str:
    """Yechim bloklari → ekspert tahrirlaydigan cheklangan Markdown (tutor.blocks teskarisi)."""
    out = []
    for b in bs or []:
        t = b.get("t")
        if t == "p":
            out.append(b.get("text", ""))
        elif t == "h":
            out.append("### " + b.get("text", ""))
        elif t == "list":
            out.append("\n".join((f"{i}. " if b.get("ordered") else "- ") + str(x) for i, x in enumerate(b.get("items") or [], 1)))
        elif t == "code":
            out.append(f"```{b.get('lang', '')}\n{b.get('code', '')}\n```")
        elif t == "table":
            head, rows = b.get("head") or [], b.get("rows") or []
            if head:
                out.append("\n".join(["| " + " | ".join(map(str, head)) + " |", "|" + "---|" * len(head)]
                                     + ["| " + " | ".join(map(str, r)) + " |" for r in rows]))
    return "\n\n".join(x for x in out if x)


def _image(fixes) -> str | None:
    for f in fixes or []:
        if isinstance(f, dict) and f.get("tur") == "rasm" and _DIGEST.match(str(f.get("keyin") or "")):
            return f["keyin"]
    return None


def queue(conn, status: str = "kutmoqda", after: tuple[int, int] | None = None, limit: int = PAGE,
          lesson: str | None = None) -> dict:
    """Navbat sahifasi: (review_priority, id) bo'yicha `after` dan keyingilari. → {savollar, keyingi, sonlar}."""
    if status not in STATUSES:
        raise BadDecision("holat")
    where, args = ["q.verdict IS NOT NULL", "q.review_status = %s"], [status]
    if lesson:
        where.append("q.lesson_code = %s")
        args.append(lesson)
    if after:
        where.append("(coalesce(q.review_priority, 99), q.id) > (%s, %s)")
        args += list(after)
    rows = conn.execute(
        f"SELECT q.id, q.qtype, q.text, q.options, q.answer, q.verdict, q.reasons, q.flags, q.fixes, q.review_priority, "
        f"q.lesson_code, q.topic_code, q.expert_note, q.reviewed_by, q.reviewed_at FROM src_questions q WHERE {' AND '.join(where)} "
        f"ORDER BY coalesce(q.review_priority, 99), q.id LIMIT %s", (*args, max(1, min(limit, PAGE)))).fetchall()
    sols: dict[int, list] = {}
    if rows:
        for s in conn.execute("SELECT question_id, role, target, answer, blocks, sources, method_source, confidence "
                              "FROM src_solutions WHERE question_id = ANY(%s) ORDER BY role", ([r["id"] for r in rows],)):
            sols.setdefault(s["question_id"], []).append(s)
    items = []
    for r in rows:
        r["rasm"] = _image(r.pop("fixes"))
        r["yechimlar"] = sols.get(r["id"], [])
        r["reviewed_at"] = r["reviewed_at"].isoformat() if r["reviewed_at"] else None
        items.append(r)
    counts = {x["review_status"]: x["n"] for x in conn.execute(
        "SELECT review_status, count(*) AS n FROM src_questions WHERE verdict IS NOT NULL GROUP BY review_status")}
    last = items[-1] if len(items) == max(1, min(limit, PAGE)) else None
    return {"savollar": items, "keyingi": [last["review_priority"] or 99, last["id"]] if last else None, "sonlar": counts}


def _key(q: dict, raw) -> dict:
    """Ekspert kaliti: variantli savolda harflar/indekslar ro'yxati, ochiqda matn."""
    if q["options"] and len(q["options"]) >= 2:
        keys = raw.get("keys") if isinstance(raw, dict) else None
        if not (isinstance(keys, list) and keys and all(isinstance(k, int) and 0 <= k < len(q["options"]) for k in keys)):
            raise BadDecision("kalit")
        return {"keys": sorted(set(keys))}
    value = raw.get("value") if isinstance(raw, dict) else None
    if not isinstance(value, str) or not value.strip() or len(value) > 300:
        raise BadDecision("kalit")
    return {"value": value.strip()}


def decide(conn, qid: int, body: dict) -> dict:
    """{holat: tasdiqlandi | rad, ekspert: id, kalit?: {...}, izoh?, usul?: {nom, matn}} → {holat, usul_id}."""
    status, expert = body.get("holat"), body.get("ekspert")
    if status not in ("tasdiqlandi", "rad") or not isinstance(expert, int):
        raise BadDecision("holat")
    note = body.get("izoh")
    note = note.strip()[:1000] if isinstance(note, str) and note.strip() else None
    method = body.get("usul") if status == "tasdiqlandi" else None
    if method is not None and (not isinstance(method, dict) or not str(method.get("nom") or "").strip()
                               or not str(method.get("matn") or "").strip()):
        raise BadDecision("usul")
    with conn.transaction():                       # ikki ekspert bir savolni bir vaqtda ko'rsa — navbat bilan
        q = conn.execute("SELECT id, options, answer, fixes, lesson_code FROM src_questions WHERE id = %s "
                         "AND verdict IS NOT NULL FOR UPDATE", (qid,)).fetchone()
        if q is None:
            raise LookupError(qid)
        if method is not None and not q["lesson_code"]:
            raise BadDecision("dars")               # darsga bog'lanmagan savoldan usul olinmaydi
        if status == "tasdiqlandi" and body.get("kalit") is not None:
            key = _key(q, body["kalit"])
            if key != q["answer"]:
                fixes = list(q["fixes"] or []) + [{"tur": "kalit", "oldin": q["answer"], "keyin": key, "ekspert": expert}]
                conn.execute("UPDATE src_questions SET answer = %s, fixes = %s WHERE id = %s",
                             (json.dumps(key), json.dumps(fixes, ensure_ascii=False), qid))
        conn.execute("UPDATE src_questions SET review_status = %s, reviewed_by = %s, reviewed_at = now(), expert_note = %s "
                     "WHERE id = %s", (status, expert, note, qid))
        method_id = None
        if method is not None:
            bs = parse_blocks(str(method["matn"])[:6000])
            method_id = conn.execute(
                "INSERT INTO ai_usullar (lesson_code, question_id, title, blocks, reviewed_by) VALUES (%s, %s, %s, %s, %s) RETURNING id",
                (q["lesson_code"], qid, str(method["nom"]).strip()[:200], json.dumps(bs, ensure_ascii=False), expert)).fetchone()["id"]
    return {"holat": status, "usul_id": method_id}


def methods(conn, lessons: list[str]) -> dict[str, list[dict]]:
    """{dars kodi: [{id, nom, bloklar}]} — o'qituvchiga «Yechish usullari»."""
    out: dict[str, list[dict]] = {}
    if lessons:
        for r in conn.execute("SELECT id, lesson_code, title, blocks FROM ai_usullar WHERE lesson_code = ANY(%s) ORDER BY id",
                              (lessons[:50],)):
            out.setdefault(r["lesson_code"], []).append({"id": r["id"], "nom": r["title"], "bloklar": r["blocks"]})
    return out


def delete_method(conn, mid: int) -> bool:
    return conn.execute("DELETE FROM ai_usullar WHERE id = %s", (mid,)).rowcount > 0


def for_query(conn, query: str, k: int = METHODS_IN_ANSWER) -> list[dict]:
    """AI tutor savoliga mos ekspert usullari (so'z o'zaklari bo'yicha) — RAG da darslikdan oldin qo'yiladi."""
    want = stems(query)
    if len(want) < 2:
        return []
    scored = []
    for r in conn.execute("SELECT id, lesson_code, title, blocks FROM ai_usullar"):
        text = r["title"] + " " + blocks_text(r["blocks"])
        common = len(want & stems(text))
        if common >= METHOD_MIN_STEMS:
            scored.append((common, r["id"], r, text))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [{"nom": r["title"], "dars": r["lesson_code"], "text": text[:1500]} for _c, _i, r, text in scored[:k]]


def image_path(digest: str) -> Path | None:
    if not _DIGEST.match(digest or ""):
        return None
    for ext in (".jpg", ".jpeg", ".png"):
        p = IMAGES / f"{digest}{ext}"
        if p.is_file():
            return p
    return None

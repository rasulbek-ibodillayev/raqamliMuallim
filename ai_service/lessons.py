"""13e: dars qoralamalari — darslar katalogi (spetsifikatsiya/darslar-<versiya>.json) bo'yicha, `dars_v2` tuzilmasida
(«dars reja.docx», 2026-12-05: mukammallashtirilgan dars tuzilmasi).

Har dars uchun modelga: dars nomi, mazmuni, darajasi, oldingi va keyingi dars, darslik parchalari (RAG, faqat bilim
manbalari), barg konspekti (bor bo'lsa), shu darsga bog'langan attestatsiya va namunaviy savollar (masala turlari shulardan)
va ekspert tasdiqlagan yechish usullari. Model tuzilgan JSON qaytaradi; u tekshiriladi va sayt dars bloklariga
(`content_blocks.kind/data`) aylantiriladi:
maqsadlar → takrorlash va bashorat savoli → tushuntirish bo'laklari (har biri ko'rgazma va tekshiruv savoli bilan) →
bashorat javobi → yechilgan namunalar (qadam nomlari, kuzatish jadvali, «nega?») → xatoli namuna → yarim yechilgan masalalar
(A, B — bo'sh joy, C — qadam nomlari) va Parsons → mustaqil amaliyot (3 daraja, maslahatlar, xato sabablari) → tipik
xatolar → xulosa. Interaktiv qismlar — `quiz` bloki turlari (choice, fill, order, self, task): javobi qurilmada
tekshiriladi va saqlanmaydi. Saytda faqat ekspert tasdig'idan keyin ko'rsatiladi.

    python -m ai_service dars [dars_kodi ...] [--mavzu 1.2.1a] [--soni N] [--qayta] [--max-rpm 6]

Tungi ish: daqiqasiga max_rpm tadan oshmaydi; kunlik limit tugasa to'xtaydi, keyingi ishga tushirishda davom etadi.
"""
import json
import logging
import re
import time
from pathlib import Path

from . import router, tutor
from .config import Config
from .ingest.llm import prompt

log = logging.getLogger("ai_service.lessons")

CATALOG = Path(__file__).resolve().parent / "spetsifikatsiya" / "darslar-{v}.json"
VERSION = "2025"
RAG_K = 4
KONSPEKT_CHARS = 1800
LESSON_QUESTIONS = 10
TEXT_MAX = 1500
MAX_WAIT = 900
_MERMAID = re.compile(r"^(flowchart|graph)\s+(TD|TB|LR|BT|RL)\b")
_BLANK = re.compile(r"\[\[([^\[\]\n]{1,200})\]\]")


class BadLesson(ValueError):
    """Model javobi shablonga mos emas (shu dars qayta yoziladi)."""


def catalog(version: str = VERSION) -> list[dict]:
    """Darslar tartib bilan: [{kod, nom, daraja, mazmun, usullar, manba, mavzu, mavzu_nom, barg, oldingi, keyingi}]."""
    data = json.loads(Path(str(CATALOG).format(v=version)).read_text(encoding="utf-8"))
    out = []
    for t in sorted(data["mavzular"], key=lambda t: t["bosqich"]):
        ls = t["darslar"]
        for i, l in enumerate(ls):
            out.append(l | {"mavzu": t["kod"], "mavzu_nom": t["nom"], "barg": l.get("barg") or t["barglar"][0],
                            "royxat": [f"{x['kod'].rsplit('.', 1)[1]}. {x['nom']}" for x in ls],
                            "oldingi": ls[i - 1]["nom"] if i else None,
                            "keyingi": ls[i + 1]["nom"] if i + 1 < len(ls) else None})
    return out


# --- kontekst ---------------------------------------------------------------------------------------------------------

def _konspekt(conn, leaf: str) -> str:
    row = conn.execute("SELECT blocks FROM ai_konspekt WHERE topic_code = %s", (leaf,)).fetchone()
    if not row:
        return ""
    parts = []
    for b in row["blocks"]:
        if b.get("t") in ("p", "h"):
            parts.append(b["text"])
        elif b.get("t") == "list":
            parts += ["- " + x for x in b["items"]]
    return "\n".join(parts)[:KONSPEKT_CHARS]


def _samples(conn, lesson: dict, n: int = 2) -> list[str]:
    """Shu bargdagi attestatsiya savollaridan dars mavzusiga eng o'xshashi (matn o'xshashligi bo'yicha)."""
    rows = conn.execute(
        "SELECT q.text, q.options FROM src_questions q WHERE q.topic_code = %(leaf)s AND q.verdict IS DISTINCT FROM 'tashqi' "
        "AND EXISTS (SELECT 1 FROM src_question_occurrences o JOIN rag_sources s ON s.id = o.source_id "
        "WHERE o.question_id = q.id AND s.session_kind = 'attestatsiya') "
        "ORDER BY similarity(q.text, %(query)s) DESC, q.id LIMIT %(n)s",
        {"leaf": lesson["barg"], "query": f"{lesson['nom']} {lesson['mazmun']}", "n": n}).fetchall()
    out = []
    for r in rows:
        opts = r["options"] or []
        out.append(r["text"][:600] + ("\n" + "\n".join(f"{'ABCDEFGH'[i]}) {o}" for i, o in enumerate(opts[:8])) if opts else ""))
    return out


def _answer_text(qtype: str, options: list, answer) -> str:
    if not isinstance(answer, dict):
        return ""
    keys = [k for k in answer.get("keys") or [] if isinstance(k, int) and 0 <= k < len(options)]
    if keys:
        return ", ".join("ABCDEFGH"[k] for k in keys)
    return str(answer.get("value") or "")[:200]


def _lesson_questions(conn, lesson: dict, n: int = LESSON_QUESTIONS) -> list[str]:
    """Shu darsga bog'langan savollar (attestatsiyadagisi oldin, kalitlisi oldin, turli savollar — xesh tartibida).
    Darsga bog'langan savol bo'lmasa — bargdagi o'xshash attestatsiya savollari (_samples)."""
    rows = conn.execute(
        "SELECT q.qtype, q.text, q.options, q.answer, bool_or(s.session_kind = 'attestatsiya') AS att "
        "FROM src_questions q LEFT JOIN src_question_occurrences o ON o.question_id = q.id "
        "LEFT JOIN rag_sources s ON s.id = o.source_id "
        "WHERE q.lesson_code = %s AND q.verdict IS DISTINCT FROM 'tashqi' GROUP BY q.id "
        "ORDER BY bool_or(s.session_kind = 'attestatsiya') DESC NULLS LAST, (q.answer IS NOT NULL) DESC, md5(q.id::text) "
        "LIMIT %s", (lesson["kod"], n)).fetchall()
    if not rows:
        return _samples(conn, lesson)
    out = []
    for r in rows:
        opts = r["options"] or []
        key = _answer_text(r["qtype"], opts, r["answer"])
        out.append(("[attestatsiya] " if r["att"] else "") + r["text"][:600]
                   + ("\n" + "\n".join(f"{'ABCDEFGH'[i]}) {o}" for i, o in enumerate(opts[:8])) if opts else "")
                   + (f"\nJavob: {key}" if key else ""))
    return out


def _methods(conn, code: str, n: int = 3) -> list[str]:
    from .review import blocks_text
    rows = conn.execute("SELECT title, blocks FROM ai_usullar WHERE lesson_code = %s ORDER BY id LIMIT %s",
                        (code, n)).fetchall()
    return [f"{r['title']}\n{blocks_text(r['blocks'])[:1200]}" for r in rows]


def build_request(conn, cfg: Config, lesson: dict) -> tuple[router.Request, list[dict]]:
    system, pv = prompt("dars")
    chunks = tutor._context(conn, cfg, f"{lesson['nom']}. {lesson['mazmun']}", topic=lesson["barg"], k=RAG_K)
    if len(chunks) < 2:
        chunks = (chunks + tutor._context(conn, cfg, f"{lesson['nom']}. {lesson['mazmun']}", k=RAG_K))[:RAG_K]
    parts = [f"Bosh mavzu: {lesson['mavzu']} {lesson['mavzu_nom']}",
             f"Dars: {lesson['kod']} {lesson['nom']}", f"Mazmuni: {lesson['mazmun']}", f"Daraja: {lesson['daraja']}",
             f"Tavsiya etilgan ko'rgazma: {', '.join(lesson['usullar']) or 'matn'}",
             "Bosh mavzu darslari (har biri alohida yoziladi — boshqa darslar mavzusini shu darsga olib kirma):\n"
             + "\n".join(lesson["royxat"]),
             f"Oldingi dars: {lesson['oldingi'] or '— (bosh mavzuning birinchi darsi: takrorlash = null)'}",
             f"Keyingi dars: {lesson['keyingi'] or '— (oxirgi dars)'}"]
    kons = _konspekt(conn, lesson["barg"])
    if kons:
        parts.append("Mavzu konspekti:\n" + kons)
    if chunks:
        parts.append("Darslik parchalari:\n" + "\n---\n".join(f"[{c['nom']}, {c['bet']}-bet]\n{c['text']}" for c in chunks))
    questions = _lesson_questions(conn, lesson)
    if questions:
        parts.append("Shu darsga oid savollar (masala turlarini shulardan aniqla):\n" + "\n---\n".join(questions))
    methods = _methods(conn, lesson["kod"])
    if methods:
        parts.append("Ekspert tasdiqlagan yechish usullari:\n" + "\n---\n".join(methods))
    req = router.Request(profile="quality", kind="dars", json_mode=True, cache=False, prompt_version=pv,
                         required_keys=("maqsadlar", "bolaklar", "namunalar", "amaliyot", "xulosa"),
                         max_tokens=12000, temperature=0.3,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}])
    return req, chunks


# --- javobni tekshirish va bloklarga aylantirish ------------------------------------------------------------------------

_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_BASE = re.compile(r"\b([0-9A-Fa-f]+)_\{?(\d{1,2})\}?(?!\w)")
_TIMES = re.compile(r"(?<=[\d)])\s*\*\s*(?=[\d(])")


def prose(text: str) -> str:
    """Matn (kod emas): 1101_2 → 1101₂, 13_{10} → 13₁₀; raqamlar orasidagi * → ·."""
    text = _BASE.sub(lambda m: m.group(1) + m.group(2).translate(_SUB) if 2 <= int(m.group(2)) <= 36 else m.group(0), text)
    return _TIMES.sub(" · ", text)


def _str(v, limit: int = TEXT_MAX) -> str:
    return prose(" ".join(str(v).split()))[:limit] if isinstance(v, (str, int, float)) and str(v).strip() else ""


def _text(v, limit: int = TEXT_MAX) -> str:
    """Qatorlari saqlanadigan matn (qadamlar, kod): har qator ichidagi bo'shliqlar ixchamlanadi."""
    if not isinstance(v, str):
        return ""
    lines = [" ".join(x.split()) for x in v.strip().split("\n")]
    return prose("\n".join(lines).strip())[:limit]


def _code(v, limit: int = 3000) -> str:
    return v.strip("\n")[:limit] if isinstance(v, str) and v.strip() else ""


def _lines(v, limit: int = 500) -> list[str]:
    return [s for s in (_str(x, limit) for x in (v if isinstance(v, list) else [])) if s]


def _choice(v, why: bool = True) -> dict | None:
    """Variantli savol: 3–6 xil variant, to'g'ri javob indeksi; izohlar soni variantlarga teng bo'lmasa tashlanadi."""
    if not isinstance(v, dict):
        return None
    q, opts, right = _str(v.get("savol"), 800), _lines(v.get("variantlar"), 300), v.get("togri")
    if not q or not 3 <= len(opts) <= 6 or len({o.casefold() for o in opts}) != len(opts) \
            or not isinstance(right, int) or isinstance(right, bool) or not 0 <= right < len(opts):
        return None
    out = {"savol": q, "variantlar": opts, "togri": right}
    notes = [_str(x, 400) for x in v.get("izohlar") or []] if why and isinstance(v.get("izohlar"), list) else []
    if len(notes) == len(opts) and any(notes):
        out["izohlar"] = notes
    return out


def _table(v) -> dict | None:
    if not isinstance(v, dict):
        return None
    head = _lines(v.get("ustunlar"), 200)[:8]
    rows = [[_str(c, 300) for c in r][:len(head)] for r in v.get("qatorlar") or [] if isinstance(r, list)][:30]
    rows = [(r + [""] * len(head))[:len(head)] for r in rows if any(r)]
    return {"ustunlar": head, "qatorlar": rows} if head and rows else None


def _visual(v) -> dict | None:
    if not isinstance(v, dict):
        return None
    kind, title = v.get("tur"), _str(v.get("sarlavha"), 200)
    if kind == "jadval":
        t = _table(v)
        return {"tur": "jadval", "sarlavha": title, **t} if t else None
    if kind == "sxema":
        code = str(v.get("mermaid") or "").strip()
        return {"tur": "sxema", "sarlavha": title, "mermaid": code[:3000]} if _MERMAID.match(code) else None
    if kind == "kod":
        code = _code(v.get("kod"))
        return {"tur": "kod", "sarlavha": title, "til": _str(v.get("til"), 20).lower() or "python", "kod": code} if code else None
    return None


def _fill(v: dict) -> dict | None:
    """Bo'sh joyli matn: [[javob|muqobil]]; tanlov (bo'lsa) — har bo'sh joyga variantlar, to'g'risi ichida bo'lishi shart."""
    code = bool(v.get("kod"))
    text = _code(v.get("matn")) if code else _text(v.get("matn"), 3000)
    blanks = _BLANK.findall(text)
    if not blanks or len(blanks) > 12:
        return None
    out = {"bosqich": _str(v.get("bosqich"), 1).upper() or "A", "shart": _str(v.get("shart"), 800), "matn": text,
           "til": (_str(v.get("til"), 20).lower() or "python") if code else ""}
    choices = v.get("tanlov")
    if isinstance(choices, list) and len(choices) == len(blanks):
        clean = [_lines(c, 200)[:5] for c in choices]
        if all(2 <= len(c) and b.split("|")[0].strip() in c for c, b in zip(clean, blanks)):
            out["tanlov"] = clean
    return out


def validate(data: dict) -> dict:
    """Model JSON → tozalangan tuzilma. Majburiy qismlar yetishmasa BadLesson."""
    out = {"maqsadlar": _lines(data.get("maqsadlar"), 300)[:3],
           "takrorlash": _choice(data.get("takrorlash")),
           "bashorat": _choice(data.get("bashorat"), why=False),
           "masala_turlari": _lines(data.get("masala_turlari"), 200)[:6],
           "bashorat_javobi": _str(data.get("bashorat_javobi"), 600)}
    out["bolaklar"] = [{"sarlavha": _str(x.get("sarlavha"), 200), "matn": _str(x.get("matn")),
                        "diqqat": _str(x.get("diqqat"), 400), "korgazma": _visual(x.get("korgazma")),
                        "tekshiruv": _choice(x.get("tekshiruv"))}
                       for x in data.get("bolaklar") or [] if isinstance(x, dict) and _str(x.get("matn"))][:5]
    examples = []
    for x in data.get("namunalar") or []:
        if not isinstance(x, dict) or not _str(x.get("shart")):
            continue
        steps = [{"nom": _str(s.get("nom"), 200), "matn": _str(s.get("matn"), 800)}
                 for s in x.get("qadamlar") or [] if isinstance(s, dict) and (_str(s.get("nom")) or _str(s.get("matn")))][:10]
        why = x.get("nega") if isinstance(x.get("nega"), dict) else {}
        examples.append({"sarlavha": _str(x.get("sarlavha"), 200), "shart": _str(x.get("shart"), 1000), "qadamlar": steps,
                         "kod": _code(x.get("kod")), "til": _str(x.get("til"), 20).lower() or "python",
                         "kuzatish": _table(x.get("kuzatish")), "javob": _str(x.get("javob"), 300),
                         "nega": {"savol": _str(why.get("savol"), 400), "javob": _str(why.get("javob"), 800)}
                         if _str(why.get("savol")) and _str(why.get("javob")) else None})
    out["namunalar"] = examples[:4]
    bad = data.get("xatoli_namuna") if isinstance(data.get("xatoli_namuna"), dict) else {}
    out["xatoli_namuna"] = {"shart": _str(bad.get("shart"), 800), "yechim": _code(bad.get("yechim")),
                            "til": _str(bad.get("til"), 20).lower(), "izoh": _str(bad.get("izoh"), 800)} \
        if _code(bad.get("yechim")) and _str(bad.get("izoh")) else None
    half = []
    for x in data.get("yarim") or []:
        if not isinstance(x, dict):
            continue
        if _str(x.get("bosqich"), 1).upper() == "C":
            if (_text(x.get("matn")) or _str(x.get("shart"))) and _code(x.get("javob")):
                half.append({"bosqich": "C", "shart": _str(x.get("shart"), 800), "matn": _text(x.get("matn"), 2000),
                             "javob": _code(x.get("javob"))})
        elif (f := _fill(x)):
            half.append(f)
    out["yarim"] = half[:4]
    order = data.get("tartib") if isinstance(data.get("tartib"), dict) else {}
    rows = [r.rstrip() for r in order.get("qatorlar") or [] if isinstance(r, str) and r.strip()][:10]
    out["tartib"] = {"shart": _str(order.get("shart"), 600), "qatorlar": [r[:300] for r in rows],
                     "til": _str(order.get("til"), 20).lower()} if 3 <= len(rows) and len(set(rows)) == len(rows) else None
    tasks = []
    for x in data.get("amaliyot") or []:
        if not isinstance(x, dict) or not _str(x.get("shart")) or not _str(x.get("javob")):
            continue
        level = x.get("daraja") if x.get("daraja") in (1, 2, 3) else len(tasks) + 1
        tasks.append({"daraja": min(level, 3), "shart": _str(x.get("shart"), 1000), "javob": _str(x.get("javob"), 200),
                      "qabul": _lines(x.get("qabul"), 200)[:6], "maslahatlar": _lines(x.get("maslahatlar"), 600)[:3],
                      "xatolar": [{"javob": _str(e.get("javob"), 200), "sabab": _str(e.get("sabab"), 400)}
                                  for e in x.get("xatolar") or []
                                  if isinstance(e, dict) and _str(e.get("javob")) and _str(e.get("sabab"))][:4],
                      "yechim": _text(x.get("yechim"), 1500)})
    out["amaliyot"] = tasks[:4]
    out["xatolar"] = _lines(data.get("xatolar"))[:5]
    out["xulosa"] = _lines(data.get("xulosa"))[:5]
    missing = [k for k in ("maqsadlar", "bolaklar", "namunalar", "amaliyot", "xulosa") if not out[k]]
    if missing:
        raise BadLesson("yetishmaydi: " + ", ".join(missing))
    return out


def _quiz_choice(c: dict, title: str, **extra) -> dict:
    data = {"type": "choice", "title": title, "question": c["savol"], "options": c["variantlar"], "answer": c["togri"]}
    if c.get("izohlar"):
        data["why"] = c["izohlar"]
    return {"kind": "quiz", "data": data | extra}


def _visual_block(v: dict) -> dict:
    if v["tur"] == "jadval":
        return {"kind": "table", "data": {"title": v["sarlavha"], "head": v["ustunlar"], "rows": v["qatorlar"]}}
    if v["tur"] == "sxema":
        return {"kind": "mermaid", "data": {"title": v["sarlavha"], "code": v["mermaid"]}}
    return {"kind": "code", "data": {"title": v["sarlavha"], "code": v["kod"], "lang": v["til"]}}


LEVELS = {1: "🟢 Asosiy masala", 2: "🟡 O'rta masala", 3: "🔴 Ko'chirish masalasi"}
HALF = {"A": "Yarim yechilgan masala (A): oxirgi qadamni yozing", "B": "Yarim yechilgan masala (B): yarmini yozing",
        "C": "Yarim yechilgan masala (C): yechimni o'zingiz yozing"}


def to_blocks(c: dict) -> list[dict]:
    """Tuzilma → sayt bloklari (content_blocks: kind + data). Interaktiv qismlar — quiz bloki turlari."""
    blocks = [{"kind": "callout", "data": {"title": "Dars maqsadi",
                                           "body": "Dars oxirida siz:\n\n" + "\n\n".join("• " + x for x in c["maqsadlar"])
                                           + (f"\n\nDarsdagi masala turlari: {'; '.join(c['masala_turlari'])}."
                                              if c["masala_turlari"] else "")}}]
    if c["takrorlash"]:
        blocks.append(_quiz_choice(c["takrorlash"], "Takrorlash savoli", idk=True))
    if c["bashorat"]:
        blocks.append(_quiz_choice(c["bashorat"], "Bashorat qiling", idk=True, later=True))
    for x in c["bolaklar"]:
        blocks.append({"kind": "text", "data": {"title": x["sarlavha"], "body": x["matn"]}})
        if x["diqqat"]:
            blocks.append({"kind": "callout", "data": {"title": "Diqqat!", "body": x["diqqat"]}})
        if x["korgazma"]:
            blocks.append(_visual_block(x["korgazma"]))
        if x["tekshiruv"]:
            blocks.append(_quiz_choice(x["tekshiruv"], "Tekshiruv savoli"))
    if c["bashorat"] and c["bashorat_javobi"]:
        blocks.append({"kind": "callout", "data": {"title": "Bashorat savoliga javob", "body": c["bashorat_javobi"]}})
    for i, m in enumerate(c["namunalar"], 1):
        title = f"Namuna {i}" + (f": {m['sarlavha']}" if m["sarlavha"] else "")
        steps = [f"{s['nom']}" + (f" — {s['matn']}" if s["matn"] and s["nom"] else s["matn"]) for s in m["qadamlar"]]
        body = "\n\n".join([m["shart"], *steps] + ([f"Javob: {m['javob']}"] if m["javob"] else []))
        blocks.append({"kind": "text", "data": {"title": title, "body": body}})
        if m["kod"]:
            blocks.append({"kind": "code", "data": {"title": f"Namuna {i}: kod", "code": m["kod"], "lang": m["til"]}})
        if m["kuzatish"]:
            blocks.append({"kind": "table", "data": {"title": f"Namuna {i}: kuzatish jadvali",
                                                     "head": m["kuzatish"]["ustunlar"], "rows": m["kuzatish"]["qatorlar"]}})
        if m["nega"]:
            blocks.append({"kind": "quiz", "data": {"type": "self", "title": "O'zingizga tushuntiring",
                                                    "question": m["nega"]["savol"], "answer": m["nega"]["javob"]}})
    bad = c["xatoli_namuna"]
    if bad:
        blocks.append({"kind": "quiz", "data": {"type": "self", "title": "Xatoni toping", "question": bad["shart"]
                                                or "Bu yechimda xato bor. Uni toping va tuzating.", "code": bad["yechim"],
                                                "lang": bad["til"], "answer": bad["izoh"]}})
    for h in c["yarim"]:
        if h["bosqich"] == "C":
            blocks.append({"kind": "quiz", "data": {"type": "self", "title": HALF["C"],
                                                    "question": "\n\n".join(x for x in (h["shart"], h["matn"]) if x),
                                                    "answer": h["javob"]}})
        else:
            data = {"type": "fill", "title": HALF.get(h["bosqich"], HALF["A"]), "question": h["shart"], "text": h["matn"]}
            if h["til"]:
                data["lang"] = h["til"]
            if h.get("tanlov"):
                data["choices"] = h["tanlov"]
            blocks.append({"kind": "quiz", "data": data})
    if c["tartib"]:
        blocks.append({"kind": "quiz", "data": {"type": "order", "title": "Qatorlarni to'g'ri tartibga soling",
                                                "question": c["tartib"]["shart"], "lines": c["tartib"]["qatorlar"],
                                                **({"lang": c["tartib"]["til"]} if c["tartib"]["til"] else {})}})
    for t in sorted(c["amaliyot"], key=lambda t: t["daraja"]):
        data = {"type": "task", "title": LEVELS[t["daraja"]], "level": t["daraja"], "question": t["shart"],
                "answer": t["javob"], "accept": t["qabul"], "hints": t["maslahatlar"],
                "errors": [{"answer": e["javob"], "why": e["sabab"]} for e in t["xatolar"]], "solution": t["yechim"]}
        blocks.append({"kind": "quiz", "data": {k: v for k, v in data.items() if v or k == "level"}})
    if c["xatolar"]:
        blocks.append({"kind": "callout", "data": {"title": "Tipik xatolar",
                                                   "body": "\n\n".join("• " + x for x in c["xatolar"])}})
    blocks.append({"kind": "text", "data": {"title": "Xulosa", "body": "\n\n".join("• " + x for x in c["xulosa"])}})
    return blocks


# --- yozish ------------------------------------------------------------------------------------------------------------

def write(conn, cfg: Config, lesson: dict) -> dict:
    """Bitta dars: so'rov, tekshirish, saqlash. Router xatolari va BadLesson chaqiruvchiga."""
    req, chunks = build_request(conn, cfg, lesson)
    out = router.complete(conn, cfg, req)
    content = validate(json.loads(out["text"]))
    row = {"lesson_code": lesson["kod"], "topic_code": lesson["mavzu"], "leaf_code": lesson["barg"],
           "title": lesson["nom"], "level": lesson["daraja"], "target": out["target"], "prompt_version": req.prompt_version}
    conn.execute(
        "INSERT INTO ai_darslar (lesson_code, topic_code, leaf_code, title, level, content, blocks, sources, target, "
        "prompt_version) VALUES (%(lesson_code)s, %(topic_code)s, %(leaf_code)s, %(title)s, %(level)s, %(c)s, %(b)s, "
        "%(s)s, %(target)s, %(prompt_version)s) ON CONFLICT (lesson_code) DO UPDATE SET topic_code = EXCLUDED.topic_code, "
        "leaf_code = EXCLUDED.leaf_code, title = EXCLUDED.title, level = EXCLUDED.level, content = EXCLUDED.content, "
        "blocks = EXCLUDED.blocks, sources = EXCLUDED.sources, target = EXCLUDED.target, "
        "prompt_version = EXCLUDED.prompt_version, created_at = now()",
        row | {"c": json.dumps(content, ensure_ascii=False), "b": json.dumps(to_blocks(content), ensure_ascii=False),
               "s": json.dumps(tutor._sources(chunks), ensure_ascii=False)})
    return row


def write_all(conn, cfg: Config, codes: list[str] | None = None, topic: str | None = None, n: int | None = None,
              again: bool = False, max_rpm: int = 6, sleep=time.sleep, clock=time.monotonic) -> dict:
    pv = prompt("dars")[1]
    done = {r["lesson_code"] for r in conn.execute("SELECT lesson_code FROM ai_darslar WHERE prompt_version = %s", (pv,))}
    todo = [l for l in catalog() if (not codes or l["kod"] in codes) and (not topic or l["mavzu"] == topic)
            and (again or l["kod"] not in done)]
    todo = todo[:n] if n else todo
    report = {"jami": len(todo), "yozildi": 0, "xato": [], "qoldi": []}
    last, interval = -1e9, 60.0 / max_rpm if max_rpm else 0
    for i, lesson in enumerate(todo):
        wait = last + interval - clock()
        if wait > 0:
            sleep(wait)
        last = clock()
        waited = 0.0
        while True:
            try:
                write(conn, cfg, lesson)
                report["yozildi"] += 1
                break
            except router.Busy as e:
                waited += e.retry_after
                if waited > MAX_WAIT:
                    report["qoldi"] = [l["kod"] for l in todo[i:]]
                    return report
                sleep(e.retry_after)
            except router.Unavailable:
                report["qoldi"] = [l["kod"] for l in todo[i:]]
                return report
            except (BadLesson, ValueError) as e:       # shablonga mos emas — keyingi ishga tushirishda qayta
                report["xato"].append(lesson["kod"])
                log.warning("dars %s: %s", lesson["kod"], e)
                break
        log.info("dars %s (%s/%s)", lesson["kod"], i + 1, len(todo))
    return report


def main(cfg: Config, argv: list[str]) -> int:
    from . import db

    def opt(name, default):
        return type(default)(argv[argv.index(name) + 1]) if name in argv else default
    values = {argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ("--mavzu", "--soni", "--max-rpm")}
    codes = [a for a in argv if not a.startswith("--") and a not in values]
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with db.connect(cfg.database_url) as conn:
        db.migrate(conn)
        rep = write_all(conn, cfg, codes or None, opt("--mavzu", "") or None, opt("--soni", 0) or None,
                        "--qayta" in argv, opt("--max-rpm", 6))
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0

"""13e: dars qoralamalari — darslar katalogi (spetsifikatsiya/darslar-<versiya>.json) bo'yicha, 8.1 shablonida.

Har dars uchun modelga: dars nomi, mazmuni, darajasi, oldingi va keyingi dars, darslik parchalari (RAG, faqat bilim
manbalari), barg konspekti (bor bo'lsa) va attestatsiyada tushgan 2 ta o'xshash savol (namuna). Model tuzilgan JSON
qaytaradi; u tekshiriladi va sayt dars bloklariga (`content_blocks.kind/data`) aylantiriladi:
maqsad (callout) → tushuntirish (text) → ko'rgazma (table / mermaid / code) → misollar (callout) → tipik xatolar
(callout) → xulosa (text) → nazorat savollari (quiz). Saytda faqat ekspert tasdig'idan keyin ko'rsatiladi.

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
TEXT_MAX = 1500
MAX_WAIT = 900
_MERMAID = re.compile(r"^(flowchart|graph)\s+(TD|TB|LR|BT|RL)\b")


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
             f"Oldingi dars: {lesson['oldingi'] or '— (bosh mavzuning birinchi darsi)'}",
             f"Keyingi dars: {lesson['keyingi'] or '— (oxirgi dars)'}"]
    kons = _konspekt(conn, lesson["barg"])
    if kons:
        parts.append("Mavzu konspekti:\n" + kons)
    if chunks:
        parts.append("Darslik parchalari:\n" + "\n---\n".join(f"[{c['nom']}, {c['bet']}-bet]\n{c['text']}" for c in chunks))
    samples = _samples(conn, lesson)
    if samples:
        parts.append("Attestatsiyada tushgan savollar (namuna):\n" + "\n---\n".join(samples))
    req = router.Request(profile="quality", kind="dars", json_mode=True, cache=False, prompt_version=pv,
                         required_keys=("maqsad", "tushuntirish", "misollar", "mashq", "xulosa"),
                         max_tokens=5000, temperature=0.3,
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


def _lines(v, limit: int = 500) -> list[str]:
    return [s for s in (_str(x, limit) for x in (v if isinstance(v, list) else [])) if s]


def validate(data: dict) -> dict:
    """Model JSON → tozalangan tuzilma. Majburiy qismlar yetishmasa BadLesson."""
    out = {"maqsad": _str(data.get("maqsad"), 600), "kirish_savoli": _str(data.get("kirish_savoli"), 400)}
    out["tushuntirish"] = [{"sarlavha": _str(x.get("sarlavha"), 200), "matn": _str(x.get("matn"))}
                           for x in data.get("tushuntirish") or [] if isinstance(x, dict) and _str(x.get("matn"))][:6]
    out["misollar"] = [{"shart": _str(x.get("shart"), 800), "yechim": _lines(x.get("yechim"))[:10],
                        "javob": _str(x.get("javob"), 300)}
                       for x in data.get("misollar") or [] if isinstance(x, dict) and _str(x.get("shart"))][:3]
    quiz = []
    for x in data.get("mashq") or []:
        if not isinstance(x, dict):
            continue
        opts = _lines(x.get("variantlar"), 300)
        right = x.get("togri")
        if _str(x.get("savol")) and 3 <= len(opts) <= 6 and len(set(opts)) == len(opts) \
                and isinstance(right, int) and not isinstance(right, bool) and 0 <= right < len(opts):
            quiz.append({"savol": _str(x.get("savol"), 600), "variantlar": opts, "togri": right,
                         "izoh": _str(x.get("izoh"), 600)})
    out["mashq"] = quiz[:4]
    out["xatolar"] = _lines(data.get("xatolar"))[:5]
    out["xulosa"] = _lines(data.get("xulosa"))[:5]
    out["korgazma"] = _visual(data.get("korgazma"))
    missing = [k for k in ("maqsad", "tushuntirish", "misollar", "mashq", "xulosa") if not out[k]]
    if missing:
        raise BadLesson("yetishmaydi: " + ", ".join(missing))
    return out


def _visual(v) -> dict | None:
    if not isinstance(v, dict):
        return None
    kind, title = v.get("tur"), _str(v.get("sarlavha"), 200)
    if kind == "jadval":
        head = _lines(v.get("ustunlar"), 200)[:8]
        rows = [[_str(c, 300) for c in r][:len(head)] for r in v.get("qatorlar") or [] if isinstance(r, list)][:30]
        rows = [(r + [""] * len(head))[:len(head)] for r in rows if any(r)]
        return {"tur": "jadval", "sarlavha": title, "ustunlar": head, "qatorlar": rows} if head and rows else None
    if kind == "sxema":
        code = str(v.get("mermaid") or "").strip()
        return {"tur": "sxema", "sarlavha": title, "mermaid": code[:3000]} if _MERMAID.match(code) else None
    if kind == "kod":
        code = str(v.get("kod") or "").strip("\n")
        return {"tur": "kod", "sarlavha": title, "til": _str(v.get("til"), 20).lower() or "python",
                "kod": code[:3000]} if code.strip() else None
    return None


def to_blocks(c: dict) -> list[dict]:
    """Tuzilma → sayt bloklari (content_blocks: kind + data)."""
    goal = c["maqsad"] + (f"\n\nEslab ko'ring: {c['kirish_savoli']}" if c["kirish_savoli"] else "")
    blocks = [{"kind": "callout", "data": {"title": "Dars maqsadi", "body": goal}}]
    blocks += [{"kind": "text", "data": {"title": x["sarlavha"], "body": x["matn"]}} for x in c["tushuntirish"]]
    v = c["korgazma"]
    if v and v["tur"] == "jadval":
        blocks.append({"kind": "table", "data": {"title": v["sarlavha"], "head": v["ustunlar"], "rows": v["qatorlar"]}})
    elif v and v["tur"] == "sxema":
        blocks.append({"kind": "mermaid", "data": {"title": v["sarlavha"], "code": v["mermaid"]}})
    elif v and v["tur"] == "kod":
        blocks.append({"kind": "code", "data": {"title": v["sarlavha"], "code": v["kod"], "lang": v["til"]}})
    for i, m in enumerate(c["misollar"], 1):
        steps = "\n".join(f"{j}. {s}" for j, s in enumerate(m["yechim"], 1))
        body = m["shart"] + (f"\n\nYechim:\n{steps}" if steps else "") + (f"\n\nJavob: {m['javob']}" if m["javob"] else "")
        blocks.append({"kind": "callout", "data": {"title": f"Misol {i}", "body": body}})
    if c["xatolar"]:
        blocks.append({"kind": "callout", "data": {"title": "Tipik xatolar",
                                                   "body": "\n".join("• " + x for x in c["xatolar"])}})
    blocks.append({"kind": "text", "data": {"title": "Xulosa", "body": "\n".join("• " + x for x in c["xulosa"])}})
    blocks += [{"kind": "quiz", "data": {"question": q["savol"], "options": q["variantlar"], "answer": q["togri"]}}
               for q in c["mashq"]]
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

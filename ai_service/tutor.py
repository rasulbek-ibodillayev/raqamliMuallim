"""13d: AI tutor javobi, blok tushuntirishi (oqim, imzoli token) va oldindan tayyorlanadigan konspektlar.

Oqim tartibi (talablar-va-yechimlar.md, 2a):
1. Sayt `POST /v1/javob` yoki `/v1/tushuntirish` (X-Api-Key, "oqim": true) — so'rov `ai_streams`ga yoziladi, 5 daqiqalik
   imzoli token qaytadi. So'rov matni URL'ga tushmaydi.
2. Brauzer `GET /v1/oqim/<token>` (EventSource; nginx `/ai/` orqali to'g'ridan-to'g'ri xizmatga, sayt oqimi band bo'lmaydi):
   `delta` {t} — matn bo'laklari; `reset` — bo'g'in uzildi, yozilgani o'chiriladi; `bloklar` {bloklar, manbalar, kesh} —
   yakuniy ko'rinish; `xato` {kod, retry_after?, parchalar?} — AI ishlamasa darslik parchalari (modelsiz javob).
Model HTML emas, cheklangan Markdown yozadi; server uni dars bloklari kabi JSON bloklarga aylantiradi (sayt o'zi chizadi).
"""
import hashlib
import hmac
import json
import logging
import re
import time
import uuid
from datetime import timedelta

from . import router, search
from .config import Config
from .ingest import spec
from .ingest.llm import prompt

log = logging.getLogger("ai_service.tutor")

TOKEN_TTL = timedelta(minutes=5)
MAX_QUESTION = 2000
MAX_HISTORY = 6                    # oldingi xabarlar (savol-javob juftlari emas, alohida xabarlar)
MAX_HISTORY_TEXT = 1500
MAX_BLOCK = 4000
RAG_K = 4
CHUNK_CHARS = 1000
EXPLAIN_TYPES = {"jadval", "rasm", "chizma", "formula", "kod"}
WAYS = {
    1: "Hayotiy o'xshatish va kichik oddiy misol bilan tushuntir.",
    2: "Avvalgi tushuntirish yetmadi. Endi butunlay boshqa yo'l tanla: qadam-baqadam, har bir qismini alohida, "
       "nima uchun shunday ekanini ko'rsatib tushuntir.",
    3: "Ikki tushuntirish ham yetmadi. Eng sodda tilda, 3–4 ta qisqa savol-javob ko'rinishida tushuntir, "
       "oxirida bir jumlada asosiy fikrni yoz.",
}


class BadParams(ValueError):
    pass


# --- Markdown → bloklar -----------------------------------------------------------------------------------------------

_TABLE_SEP = re.compile(r"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?$")
_LIST = re.compile(r"^(?:[-*•]|(\d+)[.)])\s+(.*)$")


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


_SUP = str.maketrans("0123456789+-n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ⁿ")
_SUBS = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_TEX = {r"\cdot": "·", r"\times": "×", r"\div": ":", r"\leq": "≤", r"\le": "≤", r"\geq": "≥", r"\ge": "≥", r"\neq": "≠",
        r"\ne": "≠", r"\rightarrow": "→", r"\to": "→", r"\Rightarrow": "⇒", r"\leftrightarrow": "↔", r"\land": "∧", r"\wedge": "∧",
        r"\lor": "∨", r"\vee": "∨", r"\neg": "¬", r"\lnot": "¬", r"\oplus": "⊕", r"\equiv": "≡", r"\approx": "≈", r"\infty": "∞",
        r"\pm": "±", r"\%": "%", r"\,": " ", r"\;": " ", r"\quad": " ", r"\ ": " "}
_MATH = re.compile(r"\$\$(.+?)\$\$|\$(.+?)\$", re.S)


def _tex(m: str) -> str:
    """Bitta formula (LaTeX) → oddiy matn: sayt formulalarni chizmaydi, «$1 \\cdot 2^4$» ko'rinib qolmasin."""
    m = re.sub(r"\\(?:text|mathrm|mathbf|operatorname)\{([^{}]*)\}", r"\1", m)
    m = re.sub(r"\\frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", m)
    m = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", m)
    for k in sorted(_TEX, key=len, reverse=True):
        m = m.replace(k, _TEX[k])
    m = re.sub(r"\^\{([0-9+\-n]+)\}|\^([0-9n])", lambda g: (g.group(1) or g.group(2)).translate(_SUP), m)
    m = re.sub(r"_\{(\d+)\}|_(\d)", lambda g: (g.group(1) or g.group(2)).translate(_SUBS), m)
    m = m.replace("{", "").replace("}", "").replace("\\", "")
    m = re.sub(r"¬\s+", "¬", m)
    return re.sub(r"[ \t]{2,}", " ", m).strip()


def delatex(text: str) -> str:
    """Kod bloklaridan tashqaridagi $…$ formulalar oddiy matnga."""
    parts = text.split("```")
    for k in range(0, len(parts), 2):
        parts[k] = _MATH.sub(lambda g: _tex(g.group(1) or g.group(2)), parts[k])
    return "```".join(parts)


def blocks(text: str) -> list[dict]:
    """Cheklangan Markdown → [{t: p|h|list|code|table, ...}]. Ichki **qalin** va `kod` matnda qoladi (sayt chizadi).
    LaTeX formulalar ($…$) oddiy matnga aylantiriladi — sayt ularni chizmaydi."""
    out: list[dict] = []
    lines = delatex(text).replace("\r\n", "\n").split("\n")
    para: list[str] = []

    def flush():
        if para:
            out.append({"t": "p", "text": " ".join(para)})
            para.clear()

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if s.startswith("```"):
            flush()
            lang, code = s[3:].strip()[:20], []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i].rstrip())
                i += 1
            out.append({"t": "code", "lang": lang, "code": "\n".join(code).strip("\n")})
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and _TABLE_SEP.match(lines[i + 1].strip()):
            flush()
            head, rows = _cells(s), []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append((_cells(lines[i]) + [""] * len(head))[:len(head)])
                i += 1
            out.append({"t": "table", "head": head, "rows": rows})
            continue
        if s.startswith("#"):
            flush()
            out.append({"t": "h", "text": s.lstrip("#").strip()})
            i += 1
            continue
        m = _LIST.match(s)
        if m:
            flush()
            ordered, items, start = bool(m.group(1)), [], int(m.group(1) or 1)
            while i < len(lines):
                m = _LIST.match(lines[i].strip())
                if m and bool(m.group(1)) == ordered:
                    items.append(m.group(2).strip())
                elif lines[i].startswith(("  ", "\t")) and lines[i].strip() and items:
                    items[-1] += " " + lines[i].strip()          # ro'yxat bandining davomi
                else:
                    break
                i += 1
            out.append({"t": "list", "ordered": ordered, "items": items} | ({"start": start} if ordered and start != 1 else {}))
            continue
        if not s:
            flush()
        else:
            para.append(s)
        i += 1
    flush()
    return out


# --- so'rovlar --------------------------------------------------------------------------------------------------------

def _text(value, limit: int, name: str, required: bool = True) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()) or len(value) > limit:
        raise BadParams(name)
    return value.strip()


def clean_params(kind: str, body: dict) -> dict:
    """Sayt yuborgan parametrlarni tekshiradi (BadParams — 400)."""
    if kind == "javob":
        history = body.get("tarix") or []
        if not isinstance(history, list) or len(history) > MAX_HISTORY:
            raise BadParams("tarix")
        hist = []
        for h in history:
            if not isinstance(h, dict) or h.get("role") not in ("user", "ai"):
                raise BadParams("tarix")
            hist.append({"role": h["role"], "text": _text(h.get("text"), MAX_HISTORY_TEXT, "tarix")})
        return {"savol": _text(body.get("savol"), MAX_QUESTION, "savol"), "tarix": hist,
                "mavzu": _text(body.get("mavzu"), 200, "mavzu", required=False),
                "llm": body.get("llm") is True}               # «AI bilan batafsil»: tayyor javob qidirilmaydi
    if kind == "tushuntirish":
        if body.get("tur") not in EXPLAIN_TYPES:
            raise BadParams("tur")
        try:
            n = int(body.get("n", 1))
        except (TypeError, ValueError):
            raise BadParams("n") from None
        return {"tur": body["tur"], "n": max(1, min(len(WAYS), n)),
                "mavzu": _text(body.get("mavzu"), 300, "mavzu"),
                "kichik_mavzu": _text(body.get("kichik_mavzu"), 300, "kichik_mavzu", required=False),
                "blok": _text(body.get("blok"), MAX_BLOCK, "blok"),
                "kontekst": _text(body.get("kontekst"), 1500, "kontekst", required=False),
                "topic_id": int(body["topic_id"]) if isinstance(body.get("topic_id"), int) else None}
    raise BadParams("kind")


def _context(conn, cfg: Config, query: str, topic: str | None = None, k: int = RAG_K) -> list[dict]:
    """Bilim manbalaridan (darslik, spetsifikatsiya) parchalar: savol bazasidagi javob kaliti modelga sizmaydi."""
    from .baseline import knowledge_folders
    try:
        hits = search.search(conn, cfg, query[:1000], limit=k, topic=topic, folders=knowledge_folders())["results"]
    except Exception:                                   # qidiruv ishlamasa ham javob beriladi (manbasiz)
        log.exception("RAG qidiruvi")
        return []
    return [{"nom": h["title"], "bet": h["page_from"], "text": h["text"][:CHUNK_CHARS]} for h in hits]


def _sources(chunks: list[dict]) -> list[dict]:
    seen: dict[str, list] = {}
    for c in chunks:
        pages = seen.setdefault(c["nom"], [])
        if c["bet"] and c["bet"] not in pages:
            pages.append(c["bet"])
    return [{"nom": " ".join(k.replace("_", " ").split()), "betlar": sorted(v)} for k, v in seen.items()]


# --- RAG-first: modelsiz tayyor javob (20.12) --------------------------------------------------------------------------
# Darslik/spetsifikatsiya parchasi javob sifatida beriladi, agar ma'nosi yaqin (kosinus) VA savolning asosiy so'zlari
# parchada bo'lsa. Chegara 20.12 da o'lchangan: mavzudagi savollar 0.61–0.73, mavzudan tashqari 0.44–0.52; faqat
# kosinusga tayanilsa «Excel SUMM» savoliga SQL parchasi chiqardi — so'z qamrovi shuni to'sadi.
READY_COS = 0.68
READY_COVER = 0.8
READY_CHARS = 700
_ASK_WORDS = {"nima", "nimani", "nimaga", "nimada", "qanday", "qanaqa", "necha", "nechta", "qaysi", "qayer", "qachon",
              "qiladi", "qilinad", "bajara", "boladi", "yozila", "deyila", "atalad", "haqida", "tushun", "aytib",
              "berasi", "bering", "farqi", "nimaning", "uchun", "kerak", "mumkin", "degani", "bilan"}


_COUNT = re.compile(r"\b(necha|nechta|nechanchi|hisobla\w*|toping|aniqlang)\b|\d", re.I)


def _want(question: str) -> set[str]:
    from .lesson_link import stems
    return {s for s in stems(question) if s not in _ASK_WORDS}


def _window(text: str, want: set[str]) -> str:
    """Parchadan savol so'zlari eng ko'p uchragan gap va uning atrofi (READY_CHARS gacha)."""
    from .lesson_link import stems
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if s.strip()]
    if not sents:
        return text[:READY_CHARS]
    best = max(range(len(sents)), key=lambda i: (len(want & stems(sents[i])), -i))
    lo = hi = best
    out = sents[best]
    while True:
        grown = False
        if hi + 1 < len(sents) and len(out) + len(sents[hi + 1]) + 1 <= READY_CHARS:
            hi += 1
            out = out + " " + sents[hi]
            grown = True
        if lo > 0 and len(out) + len(sents[lo - 1]) + 1 <= READY_CHARS:
            lo -= 1
            out = sents[lo] + " " + out
            grown = True
        if not grown:
            break
    return out[:READY_CHARS]


def ready(conn, cfg: Config, params: dict) -> dict | None:
    """Modelsiz javob yoki None (LLM kerak). Suhbat davomi (tarix bor) va «AI bilan batafsil» (llm) — doim LLM."""
    if params.get("tarix") or params.get("llm"):
        return None
    if _COUNT.search(params["savol"]):              # sonli javob kerak — darslik parchasi javob bo'lmaydi
        return None
    want = _want(params["savol"])
    if not want:
        return None
    from .baseline import knowledge_folders
    from .lesson_link import stems
    try:
        hits = search.search(conn, cfg, params["savol"][:1000], limit=RAG_K, folders=knowledge_folders())["results"]
    except Exception:
        log.exception("RAG-first qidiruvi")
        return None
    for h in hits:
        if (h.get("cos") or 0) < READY_COS:
            continue
        if len(want & stems(h["text"])) < READY_COVER * len(want):
            continue
        chunk = {"nom": h["title"], "bet": h["page_from"], "text": h["text"]}
        return {"bloklar": [{"t": "p", "text": _window(h["text"], want)}], "manbalar": _sources([chunk]),
                "kesh": False, "tayyor": "darslik"}
    return None


def build(conn, cfg: Config, kind: str, params: dict, user_hash: str | None) -> tuple[router.Request, list[dict]]:
    """(router so'rovi, RAG parchalari)."""
    if kind == "javob":
        system, version = prompt("javob")
        chunks = _context(conn, cfg, f"{params['mavzu']} {params['savol']}".strip())
        msgs = [{"role": "system", "content": system}]
        for h in params["tarix"]:
            msgs.append({"role": "user" if h["role"] == "user" else "assistant", "content": h["text"]})
        user = params["savol"]
        if params["mavzu"]:
            user = f"Joriy mavzu: {params['mavzu']}\n\n{user}"
        if chunks:
            user = ("Manba parchalari:\n" + "\n---\n".join(f"[{c['nom']}, {c['bet']}-bet]\n{c['text']}" for c in chunks)
                    + "\n\nSavol:\n" + user)
        # Ekspert tasdiqlagan yechish usullari — eng ustuvor manba (13e, review.py); darslikdan oldin turadi
        from .review import for_query
        try:
            ways = for_query(conn, f"{params['mavzu']} {params['savol']}")
        except Exception:                               # usullar bo'lmasa ham javob beriladi
            log.exception("usullar")
            ways = []
        if ways:
            user = ("Ekspert tasdiqlagan yechish usullari (avvalo shularga tayan):\n"
                    + "\n---\n".join(f"[{w['nom']}]\n{w['text']}" for w in ways) + "\n\n" + user)
            chunks = [{"nom": f"Yechish usuli: {w['nom']}", "bet": None, "text": w["text"]} for w in ways] + chunks
        msgs.append({"role": "user", "content": user})
        # Erkin suhbat keshlanmaydi (talablar, 2-bo'lim): javob shaxsiy tarixga bog'liq
        return router.Request(profile="tutor", kind="javob", messages=msgs, user_hash=user_hash, cache=False,
                              prompt_version=version, max_tokens=1500, temperature=0.3), chunks
    system, version = prompt("tushuntirish")
    user = (f"Dars: {params['mavzu']}." + (f" Kichik mavzu: {params['kichik_mavzu']}." if params["kichik_mavzu"] else "")
            + (f"\nBu blokdan oldin darsda aytilgan: {params['kontekst']}" if params["kontekst"] else "")
            + f"\n\nO'quvchi tushunmagan {params['tur']}:\n{params['blok']}\n\n{WAYS[params['n']]}")
    # Xabarlarda foydalanuvchiga oid narsa yo'q: bir blokning n-tushuntirishi hamma uchun bir marta yaratiladi
    return router.Request(profile="quality", kind="tushuntirish", user_hash=user_hash, cache=True, cache_ttl_days=90,
                          topic_id=params["topic_id"], prompt_version=version, max_tokens=700, temperature=0.4,
                          messages=[{"role": "system", "content": system.replace("{tur}", params["tur"])},
                                    {"role": "user", "content": user}]), []


def answer(conn, cfg: Config, kind: str, params: dict, user_hash: str | None) -> dict:
    """Oqimsiz javob: {text, bloklar, manbalar, kesh, tayyor?}. Router xatolari chaqiruvchiga."""
    found = ready(conn, cfg, params) if kind == "javob" else None
    if found is not None:
        return {"text": found["bloklar"][0]["text"], **found}
    req, chunks = build(conn, cfg, kind, params, user_hash)
    out = router.complete(conn, cfg, req)
    return {"text": out["text"], "bloklar": blocks(out["text"]), "manbalar": _sources(chunks), "kesh": out["cached"]}


# --- imzoli token va oqim ---------------------------------------------------------------------------------------------

def _sign(cfg: Config, sid: str) -> str:
    key = hashlib.sha256(("oqim\0" + cfg.api_key).encode()).digest()
    return hmac.new(key, sid.encode(), hashlib.sha256).hexdigest()[:32]


def issue(conn, cfg: Config, kind: str, params: dict, user_hash: str | None) -> str:
    sid = str(uuid.uuid4())
    conn.execute("INSERT INTO ai_streams (id, kind, params, user_hash, expires_at) VALUES (%s, %s, %s, %s, now() + %s)",
                 (sid, kind, json.dumps(params, ensure_ascii=False), user_hash, TOKEN_TTL))
    return f"{sid}.{_sign(cfg, sid)}"


def redeem(conn, cfg: Config, token: str) -> dict | None:
    """Token to'g'ri, muddati o'tmagan va hali ishlatilmagan bo'lsa — so'rov (bir marta)."""
    sid, _, sig = token.partition(".")
    try:
        uuid.UUID(sid)
    except ValueError:
        return None
    if not hmac.compare_digest(sig, _sign(cfg, sid)):
        return None
    return conn.execute("UPDATE ai_streams SET used_at = now() WHERE id = %s AND used_at IS NULL AND expires_at > now() "
                        "RETURNING kind, params, user_hash", (sid,)).fetchone()


def _event(name: str, data: dict) -> str:
    return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def sse(conn, cfg: Config, row: dict):
    """SSE qatorlari. Xato bo'lsa ham oqim to'g'ri yopiladi (brauzer qayta ulanmasin — `xato`dan keyin tugaydi)."""
    chunks: list[dict] = []
    # Sarlavhalar darhol ketsin (nginx va brauzer ulanishni tirik deb biladi): model javobi 10–40 s kechikishi mumkin
    yield ": ulandi\n\n"
    try:
        found = ready(conn, cfg, row["params"]) if row["kind"] == "javob" else None
        if found is not None:                           # RAG-first: model chaqirilmaydi, kunlik limit kamaymaydi
            yield _event("bloklar", found)
            return
        req, chunks = build(conn, cfg, row["kind"], row["params"], row["user_hash"])
        for kind, value in router.stream(conn, cfg, req):
            if kind == "delta":
                yield _event("delta", {"t": value})
            elif kind == "reset":
                yield _event("reset", {})
            else:
                yield _event("bloklar", {"bloklar": blocks(value["text"]), "manbalar": _sources(chunks),
                                         "kesh": value["cached"]})
    except router.UserLimit:
        yield _event("xato", {"kod": "user_limit", "limit": cfg.user_daily_limit})
    except router.Busy as e:
        yield _event("xato", {"kod": "busy", "retry_after": e.retry_after, "parchalar": _excerpts(chunks)})
    except router.Unavailable:
        yield _event("xato", {"kod": "unavailable", "parchalar": _excerpts(chunks)})
    except Exception:
        log.exception("oqim")
        yield _event("xato", {"kod": "error"})


def _excerpts(chunks: list[dict]) -> list[dict]:
    """Modelsiz javob: topilgan darslik parchalari (qisqartirilgan)."""
    return [{"nom": c["nom"], "bet": c["bet"], "text": c["text"][:600]} for c in chunks[:3]]


# --- konspektlar ------------------------------------------------------------------------------------------------------

def konspekt_topics(version: str | None = None) -> list[dict]:
    """Konspekt yoziladigan barg mavzular: tashqi bo'limlar (pedagogika, eski tillar) kirmaydi."""
    data = spec.catalog(version)
    out = []
    for sec in data["bolimlar"]:
        if sec.get("tashqi"):
            continue
        for sub in sec.get("mavzular") or []:
            out += sub.get("kichik") or [sub]
    return out


def _linked(conn, code: str, k: int) -> list[dict]:
    from .baseline import knowledge_folders
    rows = conn.execute(
        "SELECT c.text, c.page_from, src.title FROM rag_chunks c JOIN rag_sources src ON src.id = c.source_id "
        "AND src.is_active WHERE c.topic_code = %s AND src.folder = ANY(%s) ORDER BY length(c.text) DESC LIMIT %s",
        (code, knowledge_folders(), k)).fetchall()
    return [{"nom": r["title"], "bet": r["page_from"], "text": r["text"][:CHUNK_CHARS]} for r in rows]


def konspekt(conn, cfg: Config, leaf: dict, version: str) -> dict:
    """Bitta barg mavzu konspekti (keshda abadiy: qayta ishga tushirish token sarflamaydi). Router xatolari chaqiruvchiga."""
    system, pv = prompt("konspekt")
    query = f"{leaf['nom']}. {leaf.get('tavsif', '')}"
    chunks = _context(conn, cfg, query, topic=leaf["kod"], k=6)
    if len(chunks) < 2:                                  # qidiruv kam topdi — mavzuga bog'langan parchalar o'zi
        chunks = (chunks + _linked(conn, leaf["kod"], 6))[:6]
    if len(chunks) < 2:                                  # mavzuga bog'langani ham kam — umumiy qidiruv
        chunks = (chunks + _context(conn, cfg, query, k=6))[:6]
    user = (f"Mavzu: {leaf['kod']} {leaf['nom']}\nTavsif: {leaf.get('tavsif', '')}\n\n"
            + ("Manba parchalari:\n" + "\n---\n".join(f"[{c['nom']}, {c['bet']}-bet]\n{c['text']}" for c in chunks)
               if chunks else "Manba parchalari topilmadi."))
    req = router.Request(profile="quality", kind="konspekt", prompt_version=pv, cache_ttl_days=None, max_tokens=2500,
                         temperature=0.2, messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    out = router.complete(conn, cfg, req)
    row = {"topic_code": leaf["kod"], "catalog_version": version, "title": leaf["nom"], "blocks": blocks(out["text"]),
           "sources": _sources(chunks), "target": out["target"], "prompt_version": pv}
    conn.execute(
        "INSERT INTO ai_konspekt (topic_code, catalog_version, title, blocks, sources, target, prompt_version) "
        "VALUES (%(topic_code)s, %(catalog_version)s, %(title)s, %(b)s, %(s)s, %(target)s, %(prompt_version)s) "
        "ON CONFLICT (topic_code) DO UPDATE SET catalog_version = EXCLUDED.catalog_version, title = EXCLUDED.title, "
        "blocks = EXCLUDED.blocks, sources = EXCLUDED.sources, target = EXCLUDED.target, "
        "prompt_version = EXCLUDED.prompt_version, created_at = now()",
        row | {"b": json.dumps(row["blocks"], ensure_ascii=False), "s": json.dumps(row["sources"], ensure_ascii=False)})
    return row | {"cached": out["cached"]}


def konspekt_all(conn, cfg: Config, codes: list[str] | None = None, again: bool = False, max_rpm: int = 6,
                 sleep=time.sleep, clock=time.monotonic) -> dict:
    """Tungi tayyorlash: daqiqasiga max_rpm tadan oshmaydi (saytning jonli limiti qolsin); band bo'lsa kutiladi,
    kutish uzoq bo'lsa (kunlik limit) to'xtaydi — keyingi ishga tushirish qolgan joydan davom etadi."""
    version = spec.current_version()
    done = {r["topic_code"] for r in conn.execute("SELECT topic_code FROM ai_konspekt WHERE prompt_version = %s",
                                                  (prompt("konspekt")[1],))}
    todo = [t for t in konspekt_topics(version) if (not codes or t["kod"] in codes) and (again or t["kod"] not in done)]
    report = {"jami": len(todo), "yozildi": 0, "keshdan": 0, "qoldi": []}
    last, interval = -1e9, 60.0 / max_rpm
    for i, leaf in enumerate(todo):
        wait = last + interval - clock()
        if wait > 0:
            sleep(wait)
        try:
            out = konspekt(conn, cfg, leaf, version)
        except router.Busy as e:
            if e.retry_after > 900:
                report["qoldi"] = [t["kod"] for t in todo[i:]]
                break
            sleep(e.retry_after)
            try:
                out = konspekt(conn, cfg, leaf, version)
            except (router.Busy, router.Unavailable):
                report["qoldi"] = [t["kod"] for t in todo[i:]]
                break
        except router.Unavailable:
            report["qoldi"] = [t["kod"] for t in todo[i:]]
            break
        report["keshdan" if out["cached"] else "yozildi"] += 1
        if not out["cached"]:
            last = clock()
        log.info("konspekt %s (%s/%s)", leaf["kod"], i + 1, len(todo))
    return report


def get_konspekt(conn, code: str) -> dict | None:
    return conn.execute("SELECT topic_code, catalog_version, title, blocks, sources, target, prompt_version, created_at "
                        "FROM ai_konspekt WHERE topic_code = %s", (code,)).fetchone()

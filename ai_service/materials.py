"""13e: darslar bo'yicha AI test savollari va bosh mavzu konspektlari.

Savollar (`python -m ai_service savollar`):
- Har dars uchun dars qoralamasi (ai_darslar) va attestatsiya namunalari asosida sayt formatidagi savollar
  (single / multiple / open / matching). Soni darajaga qarab: ① 4, ② 6, ③ 6, ④ 4.
- Tekshiruv: boshqa oiladagi model kalitni ko'rmasdan hamma savolni bitta so'rovda yechadi. Javob mos kelsa —
  «tayyor», kelmasa — «muammoli» (ekspert birinchi ko'radi), tekshiruv bo'lmasa — «tekshirilmadi».
- Takror savol (bir xil matn va ma'lumot) yozilmaydi (sig).

Konspekt (`python -m ai_service mavzu-konspekt`): bosh mavzu darslarining maqsad va xulosalari, darslik parchalari
va attestatsiya namunalari asosida: mavzu xaritasi (mermaid mindmap), bo'limlar, jadvallar, chizmalar, yechish
usullari, tipik xatolar, takrorlash savollari → sayt bloklari. Mermaid chizmalari keyin SVG ga aylantiriladi.

Ikkalasi tunda, daqiqasiga max_rpm tadan; limit tugasa to'xtaydi, keyingi ishga tushirishda davom etadi.
"""
import hashlib
import json
import logging
import re
import time

from . import lessons, router, solver, tutor
from .config import Config
from .ingest.llm import prompt

log = logging.getLogger("ai_service.materials")

PER_LEVEL = {1: 4, 2: 6, 3: 6, 4: 4}
LESSON_CHARS = 2500
LETTERS = "ABCDEFGH"
OPEN_INT = re.compile(r"[-+−–]?(\d+|\d{1,3}( \d{3})+)\s*[₀-₉]*")
OPEN_REAL = re.compile(r"[-+−–]?(\d+[.,/]\d+|[.,]\d+)\s*[₀-₉]*")


def open_fits(value: str) -> bool:
    """Ochiq javob: butun son yoki ≤ 3 belgili matn; kasr son — yopiq savol (sayt: services/typed_answer.problem, 22.12)."""
    v = value.strip()
    return bool(OPEN_INT.fullmatch(v)) or (len(v) <= 3 and not OPEN_REAL.fullmatch(v))


TYPES = ("single", "multiple", "open", "matching")
DIFFICULTY = ("easy", "medium", "hard")
MAX_WAIT = 900
_MERMAID = re.compile(r"^(mindmap|flowchart\s+(TD|TB|LR|BT|RL)|graph\s+(TD|TB|LR|BT|RL)|pie)\b")


def _txt(v, limit: int = 1500, times: bool = True) -> str:
    if not isinstance(v, (str, int, float)) or not str(v).strip():
        return ""
    s = " ".join(str(v).split())
    return (lessons.prose(s) if times else lessons._BASE.sub(
        lambda m: m.group(1) + m.group(2).translate(lessons._SUB) if 2 <= int(m.group(2)) <= 36 else m.group(0), s))[:limit]


def _pace(state: dict, sleep, clock) -> None:
    wait = state["last"] + state["interval"] - clock()
    if wait > 0:
        sleep(wait)
    state["last"] = clock()


def _call(conn, cfg: Config, req: router.Request, state: dict, sleep, clock) -> dict:
    """Busy — jami MAX_WAIT gacha kutiladi, keyin solver.Stop. Unavailable — chaqiruvchiga."""
    _pace(state, sleep, clock)
    waited = 0.0
    while True:
        try:
            return router.complete(conn, cfg, req)
        except router.Busy as e:
            waited += e.retry_after
            if waited > MAX_WAIT:
                raise solver.Stop(f"limit: {int(waited)} s") from e
            sleep(e.retry_after)


# --- savollar: tekshirish -------------------------------------------------------------------------------------------------

def check_question(q) -> dict | None:
    """Model savoli → sayt formatidagi tozalangan savol yoki None (yaroqsiz). Qoidalar content_import.check_question bilan bir xil."""
    if not isinstance(q, dict) or q.get("type") not in TYPES:
        return None
    t, data, ans = q["type"], q.get("data") if isinstance(q.get("data"), dict) else {}, q.get("answer")
    text = _txt(q.get("text"), 1500)
    if not text or not isinstance(ans, dict):
        return None
    out_data: dict = {}
    code = data.get("code")
    if isinstance(code, str) and code.strip():
        out_data["code"] = code.strip("\n")[:3000]
        if isinstance(data.get("lang"), str) and data["lang"].strip():
            out_data["lang"] = data["lang"].strip()[:20]
    out_ans: dict = {}
    if t in ("single", "multiple"):
        opts = [_txt(o, 300, times=False) for o in data.get("options") or []]
        keys = ans.get("keys")
        if len(opts) < 3 or len(opts) > 6 or not all(opts) or len(set(opts)) != len(opts) or not isinstance(keys, list):
            return None
        if not keys or any(not isinstance(k, int) or isinstance(k, bool) or not 0 <= k < len(opts) for k in keys) \
                or len(set(keys)) != len(keys) or (t == "single" and len(keys) != 1) or (t == "multiple" and len(keys) < 2):
            return None
        out_data["options"], out_ans["keys"] = opts, sorted(keys)
    elif t == "open":
        value = _txt(ans.get("value"), 200, times=False)
        if not value or not open_fits(value):
            return None
        accept = [_txt(a, 200, times=False) for a in ans.get("accept") or [] if _txt(a, 200, times=False)]
        out_ans = {"value": value} | ({"accept": sorted(set(accept) | {value})} if accept else {})
    else:
        left = [_txt(o, 300, times=False) for o in data.get("left") or []]
        right = [_txt(o, 300, times=False) for o in data.get("right") or []]
        pairs = ans.get("pairs")
        if not 2 <= len(left) <= 6 or len(right) != len(left) or not all(left + right) \
                or not isinstance(pairs, list) or sorted(p for p in pairs if isinstance(p, int)) != list(range(len(left))):
            return None
        out_data["left"], out_data["right"], out_ans["pairs"] = left, right, pairs
    return {"type": t, "difficulty": q.get("difficulty") if q.get("difficulty") in DIFFICULTY else "medium",
            "text": text, "data": out_data, "answer": out_ans, "explanation": _txt(q.get("explanation"), 1000)}


def signature(q: dict) -> str:
    raw = json.dumps([re.sub(r"\W+", " ", q["text"].lower()).strip(), q["data"]], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def render(q: dict) -> str:
    """Tekshiruvchi uchun savol matni (kalitsiz)."""
    parts = [q["text"]]
    if q["data"].get("code"):
        parts.append("Kod:\n" + q["data"]["code"])
    if q["type"] in ("single", "multiple"):
        parts.append(("Bir nechta to'g'ri javob bo'lishi mumkin.\n" if q["type"] == "multiple" else "")
                     + "\n".join(f"{LETTERS[i]}) {o}" for i, o in enumerate(q["data"]["options"])))
    elif q["type"] == "matching":
        parts.append("Chap:\n" + "\n".join(f"{i}) {x}" for i, x in enumerate(q["data"]["left"], 1))
                     + "\nO'ng:\n" + "\n".join(f"{chr(97 + i)}) {x}" for i, x in enumerate(q["data"]["right"])))
    else:
        parts.append("(Ochiq savol — qisqa javob)")
    return "\n".join(parts)


def _norm(s: str) -> str:
    return re.sub(r"[\s'‘’`]+", "", str(s).lower()).rstrip(".")


def agrees(q: dict, raw) -> bool | None:
    """Tekshiruvchi javobi kalit bilan mosmi (None — javob o'qilmadi)."""
    if raw is None:
        return None
    if q["type"] in ("single", "multiple"):
        got = solver.parse_answer({"options": q["data"]["options"]}, raw)
        return None if got is None else got["keys"] == q["answer"]["keys"]
    if q["type"] == "matching":
        items = raw if isinstance(raw, list) else re.split(r"[,;\s]+", str(raw))
        got = []
        for x in items:
            m = re.search(r"([a-h])\)?\s*$", str(x).strip().lower())
            if not m:
                return None
            got.append(ord(m.group(1)) - 97)
        return got == q["answer"]["pairs"]
    value = _norm(" ".join(map(str, raw)) if isinstance(raw, list) else raw)
    return value in {_norm(a) for a in [q["answer"]["value"], *q["answer"].get("accept", [])]}


# --- savollar: yozish -----------------------------------------------------------------------------------------------------

def _lesson_text(conn, code: str) -> str:
    row = conn.execute("SELECT content FROM ai_darslar WHERE lesson_code = %s", (code,)).fetchone()
    if not row:
        return ""
    c = row["content"]                                  # dars_v1 (maqsad, tushuntirish, misollar) yoki dars_v2
    parts = [c.get("maqsad", ""), *(f"Maqsad: {x}" for x in c.get("maqsadlar", []))]
    parts += [f"{x['sarlavha']}: {x['matn']}" for x in c.get("tushuntirish", []) + c.get("bolaklar", [])]
    parts += [f"Misol: {m['shart']} Javob: {m['javob']}" for m in c.get("misollar", []) + c.get("namunalar", [])]
    return "\n".join(p for p in parts if p)[:LESSON_CHARS]


def write_questions(conn, cfg: Config, lesson: dict, state: dict, sleep=time.sleep, clock=time.monotonic) -> dict:
    system, pv = prompt("savol_tuzish")
    n = PER_LEVEL.get(lesson["daraja"], 4)
    parts = [f"Bosh mavzu: {lesson['mavzu']} {lesson['mavzu_nom']}", f"Dars: {lesson['kod']} {lesson['nom']}",
             f"Mazmuni: {lesson['mazmun']}", f"Daraja: {lesson['daraja']}", f"Savollar soni: {n}"]
    body = _lesson_text(conn, lesson["kod"])
    if body:
        parts.append("Dars matnidan:\n" + body)
    samples = lessons._samples(conn, lesson, 3)
    if samples:
        parts.append("Attestatsiyada tushgan savollar (uslub namunasi, ko'chirma):\n" + "\n---\n".join(samples))
    req = router.Request(profile="quality", kind="savol", json_mode=True, cache=False, prompt_version=pv,
                         required_keys=("savollar",), max_tokens=6000, temperature=0.4,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}])
    out = _call(conn, cfg, req, state, sleep, clock)
    raw = json.loads(out["text"]).get("savollar") or []
    qs = [q for q in (check_question(x) for x in raw) if q]
    fresh = []
    for q in qs:
        sig = signature(q)
        row = conn.execute("INSERT INTO ai_savollar (lesson_code, topic_code, sig, question, target, prompt_version) "
                           "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (sig) DO NOTHING RETURNING id",
                           (lesson["kod"], lesson["mavzu"], sig, json.dumps(q, ensure_ascii=False), out["target"], pv)
                           ).fetchone()
        if row:
            fresh.append((row["id"], q))
    report = {"tuzildi": len(fresh), "yaroqsiz": len(raw) - len(qs), "tayyor": 0, "muammoli": 0}
    if fresh:
        report |= verify(conn, cfg, fresh, cfg.targets[out["target"]].family, state, sleep, clock)
    return report


TYPE_MAX = 6          # bitta so'rovda bitta tur uchun savollar


def _fits_type(q: dict) -> bool:
    """Dars oqimi qoidasi (06.12, 22.12): butun son yoki ≤ 3 belgili javob — ochiq, qolgani — bitta javobli, 4 variant."""
    if q["type"] == "open":
        return open_fits(q["answer"]["value"])
    return q["type"] == "single" and len(q["data"].get("options") or []) == 4


def write_type_questions(conn, cfg: Config, body: dict, state: dict | None = None, sleep=time.sleep,
                         clock=time.monotonic) -> list[dict]:
    """Dars oqimidagi bitta masala turi uchun yangi savollar (09.12): sayt shu turda o'quvchiga yangi savol qolmaganda
    so'raydi. Ikkinchi oila modeli kalitsiz yechib tekshiradi; natija — questions_after qatorlari shaklida."""
    code, topic = str(body.get("lesson_code") or "")[:20], str(body.get("topic_code") or "")[:16]
    n = max(1, min(TYPE_MAX, int(body.get("soni") or 3)))
    system, pv = prompt("tur_savol")
    parts = [f"Dars: {code} {_txt(body.get('dars'), 200)}", f"Masala turi: {_txt(body.get('tur'), 200)}",
             f"Turi: {'hisoblash masalasi' if body.get('kind') == 'hisob' else 'bilim (eslab qolish)'}",
             f"Savollar soni: {n}"]
    level = {"easy": "oson", "medium": "o‘rta", "hard": "qiyin"}.get(body.get("daraja"))
    if level:                                      # 21.12: tipda shu qiyinlik darajasidagi savol yetishmaydi
        parts.append(f"Qiyinlik darajasi: hamma savollar {level} (difficulty: {body['daraja']})")
    if body.get("nazariya"):
        parts.append("Shu tur nazariyasi:\n" + _txt(body["nazariya"], 2500))
    samples = [_txt(x, 900) for x in (body.get("namunalar") or [])[:6] if _txt(x, 900)]
    if samples:
        parts.append("Shu turdagi savollar (uslub namunasi):\n" + "\n---\n".join(samples))
    have = [_txt(x, 200) for x in (body.get("bor") or [])[:60] if _txt(x, 200)]
    if have:
        parts.append("Allaqachon bor — takrorlama:\n" + "\n".join(f"- {x}" for x in have))
    req = router.Request(profile="quality", kind="tur_savol", json_mode=True, cache=False, prompt_version=pv,
                         required_keys=("savollar",), max_tokens=5000, temperature=0.7,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}])
    st = state if state is not None else {"last": 0.0, "interval": 0.0}
    out = _call(conn, cfg, req, st, sleep, clock)
    raw = json.loads(out["text"]).get("savollar") or []
    fresh = []
    for q in (check_question(x) for x in raw[:TYPE_MAX]):
        if not q or not _fits_type(q):
            continue
        row = conn.execute("INSERT INTO ai_savollar (lesson_code, topic_code, sig, question, target, prompt_version) "
                           "VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT (sig) DO NOTHING RETURNING id",
                           (code, topic, signature(q), json.dumps(q, ensure_ascii=False), out["target"], pv)).fetchone()
        if row:
            fresh.append((row["id"], q))
    if fresh:
        verify(conn, cfg, fresh, cfg.targets[out["target"]].family, st, sleep, clock)
    ids = [i for i, _q in fresh]
    return conn.execute("SELECT id, lesson_code, topic_code, sig, question, verdict, check_answer, target, check_target "
                        "FROM ai_savollar WHERE id = ANY(%s) ORDER BY id", (ids,)).fetchall() if ids else []


def verify(conn, cfg: Config, items: list[tuple[int, dict]], family: str, state: dict, sleep=time.sleep,
           clock=time.monotonic) -> dict:
    profile = solver.chain_without(cfg, "tekshiruv", {family})
    if profile is None:
        return {}
    system, pv = prompt("savol_tekshirish")
    user = "\n\n".join(f"{i}. {render(q)}" for i, (_id, q) in enumerate(items, 1))
    req = router.Request(profile=profile, kind="savol_chek", json_mode=True, cache=False, prompt_version=pv,
                         required_keys=("javoblar",), max_tokens=min(8000, 1000 + 700 * len(items)), temperature=0,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    try:
        out = _call(conn, cfg, req, state, sleep, clock)
    except router.Unavailable:
        return {}
    got = {}
    for x in json.loads(out["text"]).get("javoblar") or []:
        n = x.get("n") if isinstance(x, dict) else None
        if isinstance(n, str) and n.strip().isdigit():          # ba'zi modellar raqamni satr qilib beradi
            n = int(n)
        if isinstance(n, int) and not isinstance(n, bool):
            got[n] = x.get("javob")
    counts = {"tayyor": 0, "muammoli": 0, "tekshirilmadi": 0}
    for i, (qid, q) in enumerate(items, 1):
        ok = agrees(q, got.get(i))
        verdict = "tekshirilmadi" if ok is None else "tayyor" if ok else "muammoli"     # o'qilmagan — qayta tekshiriladi
        counts[verdict] += 1
        conn.execute("UPDATE ai_savollar SET check_answer = %s, check_target = %s, verdict = %s WHERE id = %s",
                     (json.dumps(got.get(i), ensure_ascii=False), out["target"], verdict, qid))
    return counts


def recheck(conn, cfg: Config, state: dict, sleep=time.sleep, clock=time.monotonic) -> dict:
    """Avval tekshirilmagan savollar (tekshiruvchi band bo'lgan yoki javobi o'qilmagan) — dars bo'yicha qayta."""
    rows = conn.execute("SELECT id, lesson_code, question, target FROM ai_savollar WHERE verdict = 'tekshirilmadi' "
                        "ORDER BY lesson_code, id").fetchall()
    total: dict[str, int] = {}
    for code in dict.fromkeys(r["lesson_code"] for r in rows):
        group = [r for r in rows if r["lesson_code"] == code]
        r = verify(conn, cfg, [(x["id"], x["question"]) for x in group], cfg.targets[group[0]["target"]].family,
                   state, sleep, clock)
        for k, v in r.items():
            total[k] = total.get(k, 0) + v
    return total


def questions_all(conn, cfg: Config, codes: list[str] | None = None, topic: str | None = None, n: int | None = None,
                  max_rpm: int = 6, sleep=time.sleep, clock=time.monotonic) -> dict:
    have = {r["lesson_code"] for r in conn.execute("SELECT DISTINCT lesson_code FROM ai_savollar")}
    drafts = {r["lesson_code"] for r in conn.execute("SELECT lesson_code FROM ai_darslar")}
    # Savol dars matniga tayanadi: qoralamasi yo'q dars kutadi (aniq kod berilsa — baribir)
    todo = [l for l in lessons.catalog() if (not codes or l["kod"] in codes) and (not topic or l["mavzu"] == topic)
            and l["kod"] not in have and (codes or l["kod"] in drafts)]
    todo = todo[:n] if n else todo
    state = {"last": -1e9, "interval": 60.0 / max_rpm if max_rpm else 0}
    report = {"jami": len(todo), "darslar": 0, "tuzildi": 0, "yaroqsiz": 0, "tayyor": 0, "muammoli": 0,
              "tekshirilmadi": 0, "qoldi": []}
    try:
        report["qayta_tekshirildi"] = recheck(conn, cfg, state, sleep, clock)
    except (solver.Stop, router.Unavailable):
        report["qoldi"] = [l["kod"] for l in todo]
        return report
    for i, lesson in enumerate(todo):
        try:
            r = write_questions(conn, cfg, lesson, state, sleep, clock)
        except (solver.Stop, router.Unavailable):
            report["qoldi"] = [l["kod"] for l in todo[i:]]
            break
        except ValueError as e:
            log.warning("savollar %s: %s", lesson["kod"], e)
            continue
        report["darslar"] += 1
        for k in ("tuzildi", "yaroqsiz", "tayyor", "muammoli", "tekshirilmadi"):
            report[k] += r.get(k, 0)
        log.info("savollar %s: %s (%s/%s)", lesson["kod"], r, i + 1, len(todo))
    return report


# --- bosh mavzu konspekti ------------------------------------------------------------------------------------------------

def topics() -> list[dict]:
    """Bosh mavzular o'qish tartibida: [{kod, nom, barglar, darslar: [katalog darslari]}]."""
    out: dict[str, dict] = {}
    for l in lessons.catalog():
        t = out.setdefault(l["mavzu"], {"kod": l["mavzu"], "nom": l["mavzu_nom"], "barglar": [], "darslar": []})
        t["darslar"].append(l)
        if l["barg"] not in t["barglar"]:
            t["barglar"].append(l["barg"])
    return list(out.values())


def _mermaid(code) -> str:
    code = str(code or "").strip()
    return code[:3000] if _MERMAID.match(code) else ""


def validate_konspekt(data: dict) -> dict:
    out = {"umumiy": _txt(data.get("umumiy"), 800), "xarita": _mermaid(data.get("xarita"))}
    out["bolimlar"] = [{"sarlavha": _txt(b.get("sarlavha"), 200), "fikrlar": [x for x in (_txt(f, 400) for f in b.get("fikrlar") or []) if x][:6],
                        "formula": _txt(b.get("formula"), 300)}
                       for b in data.get("bolimlar") or [] if isinstance(b, dict) and _txt(b.get("sarlavha"))][:12]
    out["bolimlar"] = [b for b in out["bolimlar"] if b["fikrlar"]]
    out["jadvallar"] = [v for v in (lessons._visual({"tur": "jadval", **t}) for t in data.get("jadvallar") or []
                                    if isinstance(t, dict)) if v][:3]
    out["chizmalar"] = [{"sarlavha": _txt(c.get("sarlavha"), 200), "izoh": _txt(c.get("izoh"), 400), "mermaid": _mermaid(c.get("mermaid"))}
                        for c in data.get("chizmalar") or [] if isinstance(c, dict)]
    out["chizmalar"] = [c for c in out["chizmalar"] if c["mermaid"]][:4]
    out["usullar"] = [{"masala": _txt(u.get("masala"), 300), "qadamlar": [x for x in (_txt(s, 400) for s in u.get("qadamlar") or []) if x][:8]}
                      for u in data.get("usullar") or [] if isinstance(u, dict) and _txt(u.get("masala"))][:6]
    out["xatolar"] = [x for x in (_txt(e, 400) for e in data.get("xatolar") or []) if x][:6]
    out["takrorlash"] = [{"savol": _txt(t.get("savol"), 300), "javob": _txt(t.get("javob"), 400)}
                         for t in data.get("takrorlash") or [] if isinstance(t, dict) and _txt(t.get("savol")) and _txt(t.get("javob"))][:8]
    missing = [k for k in ("umumiy", "bolimlar", "xatolar") if not out[k]]
    if missing:
        raise lessons.BadLesson("yetishmaydi: " + ", ".join(missing))
    return out


def konspekt_blocks(c: dict) -> list[dict]:
    blocks = [{"kind": "callout", "data": {"title": "Mavzu haqida", "body": c["umumiy"]}}]
    if c["xarita"]:
        blocks.append({"kind": "mermaid", "data": {"title": "Mavzu xaritasi", "code": c["xarita"], "alt": "Mavzu xaritasi"}})
    for b in c["bolimlar"]:
        body = "\n".join("• " + f for f in b["fikrlar"]) + (f"\n\nQoida: {b['formula']}" if b["formula"] else "")
        blocks.append({"kind": "text", "data": {"title": b["sarlavha"], "body": body}})
    for t in c["jadvallar"]:
        blocks.append({"kind": "table", "data": {"title": t["sarlavha"], "head": t["ustunlar"], "rows": t["qatorlar"]}})
    for ch in c["chizmalar"]:
        blocks.append({"kind": "mermaid", "data": {"title": ch["sarlavha"], "code": ch["mermaid"], "alt": ch["izoh"] or ch["sarlavha"]}})
    for u in c["usullar"]:
        steps = "\n".join(f"{i}. {s}" for i, s in enumerate(u["qadamlar"], 1))
        blocks.append({"kind": "callout", "data": {"title": f"Yechish usuli: {u['masala']}", "body": steps}})
    blocks.append({"kind": "callout", "data": {"title": "Tipik xatolar", "body": "\n".join("• " + x for x in c["xatolar"])}})
    if c["takrorlash"]:
        qa = "\n\n".join(f"{i}. {x['savol']}\nJavob: {x['javob']}" for i, x in enumerate(c["takrorlash"], 1))
        blocks.append({"kind": "text", "data": {"title": "O'z-o'zini tekshirish", "body": qa}})
    return blocks


def write_konspekt(conn, cfg: Config, topic: dict, state: dict, sleep=time.sleep, clock=time.monotonic) -> dict:
    system, pv = prompt("mavzu_konspekt")
    lines = []
    for l in topic["darslar"]:
        row = conn.execute("SELECT content FROM ai_darslar WHERE lesson_code = %s", (l["kod"],)).fetchone()
        c = row["content"] if row else {}
        summary = "; ".join(c.get("xulosa", [])) or l["mazmun"]
        lines.append(f"- {l['kod']} {l['nom']} (daraja {l['daraja']}): {c.get('maqsad', '')} Xulosa: {summary}")
    query = topic["nom"] + ". " + " ".join(l["nom"] for l in topic["darslar"])
    chunks = []
    for leaf in topic["barglar"]:
        chunks += tutor._context(conn, cfg, query, topic=leaf, k=max(2, 6 // len(topic["barglar"])))
    samples = lessons._samples(conn, topic["darslar"][-1] | {"nom": topic["nom"], "mazmun": query}, 3)
    parts = [f"Bosh mavzu: {topic['kod']} {topic['nom']}", "Darslar:\n" + "\n".join(lines)]
    if chunks:
        parts.append("Darslik parchalari:\n" + "\n---\n".join(f"[{c['nom']}, {c['bet']}-bet]\n{c['text']}" for c in chunks[:6]))
    if samples:
        parts.append("Attestatsiya savollari (namuna):\n" + "\n---\n".join(samples))
    req = router.Request(profile="quality", kind="mav_konspekt", json_mode=True, cache=False, prompt_version=pv,
                         required_keys=("umumiy", "bolimlar"), max_tokens=7000, temperature=0.3,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}])
    out = _call(conn, cfg, req, state, sleep, clock)
    content = validate_konspekt(json.loads(out["text"]))
    conn.execute(
        "INSERT INTO ai_mavzu_konspekt (topic_code, title, content, blocks, sources, target, prompt_version) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s) ON CONFLICT (topic_code) DO UPDATE SET title = EXCLUDED.title, "
        "content = EXCLUDED.content, blocks = EXCLUDED.blocks, sources = EXCLUDED.sources, target = EXCLUDED.target, "
        "prompt_version = EXCLUDED.prompt_version, created_at = now()",
        (topic["kod"], topic["nom"], json.dumps(content, ensure_ascii=False),
         json.dumps(konspekt_blocks(content), ensure_ascii=False), json.dumps(tutor._sources(chunks), ensure_ascii=False),
         out["target"], pv))
    return {"bloklar": len(konspekt_blocks(content)), "chizmalar": len(content["chizmalar"]) + bool(content["xarita"])}


def konspekt_all(conn, cfg: Config, codes: list[str] | None = None, again: bool = False, max_rpm: int = 6,
                 sleep=time.sleep, clock=time.monotonic) -> dict:
    pv = prompt("mavzu_konspekt")[1]
    done = {r["topic_code"] for r in conn.execute("SELECT topic_code FROM ai_mavzu_konspekt WHERE prompt_version = %s", (pv,))}
    drafts = {r["lesson_code"] for r in conn.execute("SELECT lesson_code FROM ai_darslar")}
    candidates = [t for t in topics() if (not codes or t["kod"] in codes) and (again or t["kod"] not in done)]
    # Konspekt mavzuning hamma darsi yozilgach (aniq kod berilsa — baribir)
    todo = [t for t in candidates if codes or all(l["kod"] in drafts for l in t["darslar"])]
    state = {"last": -1e9, "interval": 60.0 / max_rpm if max_rpm else 0}
    report = {"jami": len(todo), "yozildi": 0, "xato": [], "qoldi": [],
              "darslarni_kutmoqda": len(candidates) - len(todo)}
    for i, t in enumerate(todo):
        try:
            write_konspekt(conn, cfg, t, state, sleep, clock)
            report["yozildi"] += 1
        except (solver.Stop, router.Unavailable):
            report["qoldi"] = [x["kod"] for x in todo[i:]]
            break
        except ValueError as e:
            report["xato"].append(t["kod"])
            log.warning("konspekt %s: %s", t["kod"], e)
        log.info("mavzu konspekti %s (%s/%s)", t["kod"], i + 1, len(todo))
    return report


# ---------- Sayt uchun o'qish (ekspert paneli, 13e) ----------

QUESTIONS_PAGE = 200


def drafts(conn, topic_code: str) -> dict:
    """Bosh mavzu qoralamalari: darslar (kod tartibida), mavzu konspekti va AI savollari soni hukm bo'yicha."""
    rows = conn.execute("SELECT lesson_code, title, level, blocks, sources, target, prompt_version, created_at "
                        "FROM ai_darslar WHERE topic_code = %s ORDER BY lesson_code", (topic_code,)).fetchall()
    k = conn.execute("SELECT title, blocks, sources, target, prompt_version, created_at FROM ai_mavzu_konspekt "
                     "WHERE topic_code = %s", (topic_code,)).fetchone()
    counts = conn.execute("SELECT verdict, count(*) AS n FROM ai_savollar WHERE topic_code = %s GROUP BY verdict",
                          (topic_code,)).fetchall()
    for r in [*rows, *([k] if k else [])]:
        r["created_at"] = r["created_at"].isoformat()
    return {"topic_code": topic_code, "darslar": rows, "konspekt": k, "savollar": {r["verdict"]: r["n"] for r in counts}}


def questions_after(conn, after: int = 0, limit: int = QUESTIONS_PAGE) -> list[dict]:
    """AI savollari id tartibida (sayt navbatga yuklaydi). Hukm keyin o'zgarishi mumkin (tekshirilmadi → tayyor)."""
    return conn.execute("SELECT id, lesson_code, topic_code, sig, question, verdict, check_answer, target, check_target "
                        "FROM ai_savollar WHERE id > %s ORDER BY id LIMIT %s",
                        (after, max(1, min(limit, QUESTIONS_PAGE)))).fetchall()


def verdicts(conn, ids: list[int]) -> dict[int, dict]:
    """Berilgan savollarning hozirgi hukmi (sayt «tekshirilmadi»larini yangilaydi)."""
    if not ids:
        return {}
    return {r["id"]: r for r in conn.execute("SELECT id, verdict, check_answer, check_target FROM ai_savollar "
                                             "WHERE id = ANY(%s)", (ids,)).fetchall()}


def main(cfg: Config, argv: list[str], what: str) -> int:
    from . import db

    def opt(name, default):
        return type(default)(argv[argv.index(name) + 1]) if name in argv else default
    values = {argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ("--mavzu", "--soni", "--max-rpm")}
    codes = [a for a in argv if not a.startswith("--") and a not in values]
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with db.connect(cfg.database_url) as conn:
        db.migrate(conn)
        if what == "savollar":
            rep = questions_all(conn, cfg, codes or None, opt("--mavzu", "") or None, opt("--soni", 0) or None,
                                opt("--max-rpm", 6))
        else:
            rep = konspekt_all(conn, cfg, codes or None, "--qayta" in argv, opt("--max-rpm", 6))
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0

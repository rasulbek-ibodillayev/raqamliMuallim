"""13e: eski savollarni mustaqil yechish va hukm (ekspertiza navbati uchun).

Tartib (talablar-va-yechimlar.md, 2a — «Eski savollarni manbaga tayanib yechish»):
- B — tekshiruvchi: bir so'rovda bir nechta savol, faqat javob harfi; kalitni ham, A yechimini ham ko'rmaydi.
  Token tejaladi (Groq kunlik token limiti), mustaqillik saqlanadi.
- A — yechuvchi, B dan boshqa oiladagi model: darslik parchalari bilan qadam-baqadam yechim, manba va usul manbasi.
- C — kalitsiz savolda uchinchi model (A va B oilasidan boshqa): kalitli savolda kalitning o'zi uchinchi mustaqil
  yechim, kalitsizda «kamida 3 ta mustaqil yechim» C bilan to'ladi.
- J — ochiq savolda javoblarni ma'nosi bo'yicha solishtiruvchi (asos — kalit, kalit yo'q bo'lsa A javobi).
Hukm (`verdict`) saqlangan yechimlardan hisoblanadi (model chaqirilmaydi) — indekslashda kalit o'zgarsa qayta hisoblanadi.
Pedagogika, eski tillar va ruscha savollar yechilmaydi («tashqi»), rasmi kerak savollar to'g'ridan-to'g'ri ekspertga.

    python -m ai_service yechish [--soni N] [--mavzu 1.2] [--paket 8] [--max-rpm 10] [--hukm]

Uzilsa yoki limit tugasa — keyingi ishga tushirishda qolgan joydan davom etadi.
"""
import hashlib
import json
import logging
import re
import time
from collections import Counter

from . import router, tutor
from .config import Config
from .ingest.llm import prompt

log = logging.getLogger("ai_service.solver")

LETTERS = "ABCDEFGH"
BATCH = 8
RAG_K = 4
MAX_WAIT = 900                     # bitta so'rov uchun jami kutish shundan oshsa — kunlik limit, to'xtaymiz
FAIL_STREAK = 3                    # ketma-ket shuncha savol yechilmasa — provayderlar ishlamayapti, to'xtaymiz
METHODS = {"manba", "hisob", "umumiy_bilim"}
CONFIDENCE = {"yuqori", "orta", "past"}
# Savol matni yoki kalitidagi nuqson belgilari — hukmga sabab bo'lib qo'shiladi
PROBLEM_FLAGS = ("key_conflict", "ocr_suspect", "options_count", "duplicate_options", "key_out_of_range")


class Stop(Exception):
    """Limit tugadi yoki provayderlar ishlamayapti — ish keyingi ishga tushirishga qoladi."""


# --- savol ko'rinishi va javoblarni o'qish ----------------------------------------------------------------------------

def is_choice(q: dict) -> bool:
    return len(q["options"] or []) >= 2


def question_text(q: dict) -> str:
    if not is_choice(q):
        return q["text"] + "\n(Ochiq savol — variant yo'q)"
    return q["text"] + "\n" + "\n".join(f"{LETTERS[i]}) {o}" for i, o in enumerate(q["options"][:len(LETTERS)]))


_LETTER = re.compile(r"^\(?([A-H])(?:\)|\.|\s|$)")


def parse_answer(q: dict, raw) -> dict | None:
    """Model javobi → {"keys": [..]} | {"value": ".."} | None."""
    if raw is None:
        return None
    if not is_choice(q):
        text = (" ".join(str(x) for x in raw) if isinstance(raw, list) else str(raw)).strip()
        return {"value": text[:500]} if text else None
    n = min(len(q["options"]), len(LETTERS))
    items = raw if isinstance(raw, list) else re.split(r"[,;]|\s+va\s+", str(raw))
    keys = set()
    for item in items:
        m = _LETTER.match(str(item).strip().upper())
        if m and LETTERS.index(m.group(1)) < n:
            keys.add(LETTERS.index(m.group(1)))
    return {"keys": sorted(keys)} if keys else None


def source_key(q: dict):
    """Manbadagi kalit: variantli savolda indekslar ro'yxati, ochiqda matn, yo'q bo'lsa None."""
    ans = q.get("answer") or {}
    if is_choice(q):
        return sorted(ans["keys"]) if ans.get("keys") else None
    value = str(ans.get("value") or "").strip()
    return value or None


# --- hukm (model chaqirilmaydi) -----------------------------------------------------------------------------------------

def verdict(q: dict, sols: dict[str, dict]) -> tuple[str, list[str], int]:
    """(hukm, sabablar, ekspert navbatidagi ustuvorlik — kichigi oldin)."""
    key = source_key(q)
    reasons = [f for f in PROBLEM_FLAGS if f in (q.get("flags") or [])]
    ans = {r: (sols.get(r) or {}).get("answer") for r in "ABCJ"}
    if (sols.get("A") or {}).get("confidence") == "past":
        reasons.append("past_ishonch")
    flawed = bool(reasons)             # savol nuqsoni yoki past ishonch: kelishgan bo'lsa ham ekspertga oldinroq

    if is_choice(q):
        a, b, c = ((ans[r] or {}).get("keys") for r in "ABC")
        if not a or not b:
            return "yechilmadi", reasons + ["model"], 2
        if key is not None:
            if a == b == key:
                v, p = "kelishgan", 9
            elif a == b:
                v, p = "kalit_shubhali", 1
            elif key in (a, b):
                v, p = "farq", 3
                reasons.append("A_kalitga_zid" if a != key else "B_kalitga_zid")
            else:
                v, p = "farq", 2
        elif c is None:
            v, p = ("kalitsiz_kelishgan", 5) if a == b else ("kalitsiz_farq", 3)
            reasons.append("uchinchi_yechim_yoq")
        else:
            v, p = ("kalitsiz_kelishgan", 6) if a == b == c else ("kalitsiz_farq", 3)
    else:
        j = ans["J"] or {}
        mos = j.get("mos") or {}
        if not ans["A"] or not ans["B"] or not mos:
            return "yechilmadi", reasons + ["model"], 2
        if key is not None:
            if all(mos.values()):
                v, p = "kelishgan", 9
            elif not any(mos.values()):
                v, p = "kalit_shubhali", 1
            else:
                v, p = "farq", 3
            if j.get("asos_xato"):
                reasons.append("asos_xato")
                v, p = ("farq", 2) if v == "kelishgan" else (v, min(p, 2))
        elif all(mos.values()):
            v, p = ("kalitsiz_kelishgan", 6) if "C" in mos else ("kalitsiz_kelishgan", 5)
            if "C" not in mos:
                reasons.append("uchinchi_yechim_yoq")
        else:
            v, p = "kalitsiz_farq", 3
    if flawed and v in ("kelishgan", "kalitsiz_kelishgan"):
        p = min(p, 7 if v == "kelishgan" else 4)
    return v, reasons, p


# --- model chaqiruvlari -------------------------------------------------------------------------------------------------

def chain_without(cfg: Config, profile: str, families: set[str]) -> str | None:
    """Profil zanjiridan berilgan oilalarni chiqarib, vaqtinchalik profil nomi (bo'g'in qolmasa None)."""
    ids = [i for i in cfg.profiles[profile]
           if cfg.targets[i].family not in families and cfg.usable(cfg.targets[i]) is None]
    if not ids:
        return None
    # ai_usage.profile — VARCHAR(20): oilalar nomi o'rniga qisqa xesh
    name = profile + ("-" + hashlib.md5(",".join(sorted(families)).encode()).hexdigest()[:6] if families else "")
    cfg.profiles[name] = ids
    return name


class Pacer:
    """Fondagi ish daqiqasiga max_rpm dan oshmaydi (saytning jonli so'rovlariga joy qolsin); Busy — jami MAX_WAIT gacha kutiladi."""

    def __init__(self, max_rpm: int, sleep=time.sleep, clock=time.monotonic):
        self.interval = 60.0 / max_rpm if max_rpm else 0
        self.sleep, self.clock, self.last = sleep, clock, -1e9

    def call(self, conn, cfg: Config, req: router.Request) -> dict:
        wait = self.last + self.interval - self.clock()
        if wait > 0:
            self.sleep(wait)
        self.last = self.clock()
        waited = 0.0
        while True:
            try:
                return router.complete(conn, cfg, req)
            except router.Busy as e:
                waited += e.retry_after
                if waited > MAX_WAIT:
                    raise Stop(f"limit: {int(waited)} s kutildi") from e
                self.sleep(e.retry_after)


def _row(cfg: Config, role: str, out: dict, pv: str, answer: dict | None, **extra) -> dict:
    return {"role": role, "target": out["target"], "family": cfg.targets[out["target"]].family, "answer": answer,
            "prompt_version": pv} | extra


def solve_full(conn, cfg: Config, pacer: Pacer, q: dict, profile: str, role: str = "A") -> dict:
    """A: manba parchalari bilan to'liq yechim (bloklar, manbalar, usul manbasi)."""
    system, pv = prompt("yechim")
    chunks = tutor._context(conn, cfg, question_text(q), k=RAG_K)
    user = ("Manba parchalari:\n" + "\n---\n".join(f"[{i}] {c['nom']}, {c['bet']}-bet\n{c['text']}"
                                                   for i, c in enumerate(chunks, 1)) + "\n\n" if chunks else "") \
        + "Savol:\n" + question_text(q)
    req = router.Request(profile=profile, kind="yechim", json_mode=True, required_keys=("javob", "yechim"),
                         cache=False, prompt_version=pv, max_tokens=3000, temperature=0,  # Groq qwen: so'rov + 3000 < 6000 TPM
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    out = pacer.call(conn, cfg, req)
    data = json.loads(out["text"])
    refs = data.get("manbalar") if isinstance(data.get("manbalar"), list) else []
    used = [chunks[n - 1] for n in refs if isinstance(n, int) and 0 < n <= len(chunks)]
    method = data.get("usul_manbasi") if data.get("usul_manbasi") in METHODS else None
    if method == "manba" and not used:
        method = "umumiy_bilim"
    return _row(cfg, role, out, pv, parse_answer(q, data.get("javob")), blocks=tutor.blocks(str(data.get("yechim") or "")),
                sources=tutor._sources(used), method_source=method,
                confidence=data.get("ishonch") if data.get("ishonch") in CONFIDENCE else None)


def solve_batch(conn, cfg: Config, pacer: Pacer, qs: list[dict], profile: str, role: str) -> dict[int, dict]:
    """B / C: bir so'rovda bir nechta savol, faqat javob. {savol id: yechim qatori}."""
    system, pv = prompt("tekshiruv")
    user = "\n\n".join(f"{i}. {question_text(q)}" for i, q in enumerate(qs, 1))
    req = router.Request(profile=profile, kind="tekshiruv", json_mode=True, required_keys=("javoblar",), cache=False,
                         prompt_version=pv, max_tokens=min(8000, 1000 + 800 * len(qs)), temperature=0,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    out = pacer.call(conn, cfg, req)
    got = {}
    for item in json.loads(out["text"]).get("javoblar") or []:
        if isinstance(item, dict) and isinstance(item.get("n"), int) and 0 < item["n"] <= len(qs):
            got[item["n"]] = item.get("javob")
    return {q["id"]: _row(cfg, role, out, pv, parse_answer(q, got.get(i))) for i, q in enumerate(qs, 1)}


def compare_open(conn, cfg: Config, pacer: Pacer, items: list[tuple[dict, str, dict[str, str]]],
                 profile: str) -> dict[int, dict]:
    """J: ochiq savol javoblarini asos bilan solishtirish. items — (savol, asos, {harf: javob})."""
    system, pv = prompt("solishtirish")
    parts = []
    for i, (q, ref, cands) in enumerate(items, 1):
        parts.append(f"{i}. Savol: {q['text']}\nAsos: {ref}\n" + "\n".join(f"{k}: {v}" for k, v in cands.items()))
    req = router.Request(profile=profile, kind="solishtirish", json_mode=True, required_keys=("natijalar",), cache=False,
                         prompt_version=pv, max_tokens=min(6000, 600 + 300 * len(items)), temperature=0,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": "\n\n".join(parts)}])
    out = pacer.call(conn, cfg, req)
    got = {}
    for item in json.loads(out["text"]).get("natijalar") or []:
        if isinstance(item, dict) and isinstance(item.get("n"), int) and isinstance(item.get("mos"), dict):
            got[item["n"]] = item
    res = {}
    for i, (q, _ref, cands) in enumerate(items, 1):
        item = got.get(i)
        if item:
            mos = {k: bool(item["mos"].get(k)) for k in cands}
            res[q["id"]] = _row(cfg, "J", out, pv, {"mos": mos, "asos_xato": bool(item.get("asos_xato"))})
    return res


# --- saqlash ------------------------------------------------------------------------------------------------------------

def save(conn, qid: int, row: dict) -> None:
    conn.execute(
        "INSERT INTO src_solutions (question_id, role, target, family, answer, blocks, sources, method_source, confidence, "
        "prompt_version) VALUES (%(q)s, %(role)s, %(target)s, %(family)s, %(answer)s, %(blocks)s, %(sources)s, "
        "%(method_source)s, %(confidence)s, %(prompt_version)s) ON CONFLICT (question_id, role) DO UPDATE SET "
        "target = EXCLUDED.target, family = EXCLUDED.family, answer = EXCLUDED.answer, blocks = EXCLUDED.blocks, "
        "sources = EXCLUDED.sources, method_source = EXCLUDED.method_source, confidence = EXCLUDED.confidence, "
        "prompt_version = EXCLUDED.prompt_version, created_at = now()",
        {"q": qid, "role": row["role"], "target": row["target"], "family": row["family"],
         "answer": json.dumps(row["answer"], ensure_ascii=False) if row["answer"] is not None else None,
         "blocks": json.dumps(row.get("blocks") or [], ensure_ascii=False),
         "sources": json.dumps(row.get("sources") or [], ensure_ascii=False),
         "method_source": row.get("method_source"), "confidence": row.get("confidence"),
         "prompt_version": row["prompt_version"]})


def solutions(conn, qids: list[int]) -> dict[int, dict[str, dict]]:
    out: dict[int, dict[str, dict]] = {}
    for r in conn.execute("SELECT question_id, role, target, family, answer, confidence FROM src_solutions "
                          "WHERE question_id = ANY(%s)", (qids,)):
        out.setdefault(r["question_id"], {})[r["role"]] = r
    return out


def apply_verdict(conn, q: dict, sols: dict[str, dict]) -> str:
    v, reasons, p = verdict(q, sols)
    conn.execute("UPDATE src_questions SET verdict = %s, reasons = %s, review_priority = %s, "
                 "solved_at = COALESCE(solved_at, now()) WHERE id = %s", (v, reasons, p, q["id"]))
    return v


def mark_unsolvable(conn) -> dict:
    """Model yechmaydigan savollar: tashqi (pedagogika, eski tillar, ruscha) va rasmi kerak bo'lganlar."""
    ext = conn.execute(
        "UPDATE src_questions SET verdict = 'tashqi', review_status = 'tashqi', solved_at = now(), "
        "reasons = CASE WHEN 'russian' = ANY(flags) THEN '{russian}'::text[] ELSE ARRAY['bolim_' || left(topic_code, 1)] END "
        "WHERE verdict IS NULL AND (left(topic_code, 1) IN ('P', 'E') OR 'russian' = ANY(flags))").rowcount
    img = conn.execute(
        "UPDATE src_questions SET verdict = 'rasm', reasons = '{rasm}', review_priority = 2, solved_at = now() "
        "WHERE verdict IS NULL AND (has_image OR 'needs_image' = ANY(flags))").rowcount
    return {"tashqi": ext, "rasm": img}


_Q = "SELECT q.id, q.qtype, q.text, q.options, q.answer, q.topic_code, q.flags FROM src_questions q "


def pending(conn, n: int, topic: str | None = None) -> list[dict]:
    """Navbat: avval chala yechilganlar, keyin 2024+ attestatsiya savollari, keyin kalitlilar; ichida tasodifiy, lekin barqaror tartib."""
    topic_sql = "AND (q.topic_code = %(t)s OR q.topic_code LIKE %(t)s || '.%%') " if topic else ""
    return conn.execute(
        _Q + "WHERE q.verdict IS NULL " + topic_sql +
        "ORDER BY EXISTS (SELECT 1 FROM src_solutions s WHERE s.question_id = q.id) DESC, "
        "EXISTS (SELECT 1 FROM src_question_occurrences o JOIN rag_sources s ON s.id = o.source_id "
        "WHERE o.question_id = q.id AND s.session_kind = 'attestatsiya' AND s.session >= '2024') DESC, "
        "(q.answer IS NOT NULL) DESC, md5(q.text_hash) LIMIT %(n)s", {"n": n, "t": topic}).fetchall()


# --- asosiy sikl --------------------------------------------------------------------------------------------------------

def _group(conn, cfg: Config, pacer: Pacer, qs: list[dict], streak: list[int]) -> Counter:
    """Bitta paket: B → A → C → J → hukm. Har yechim darhol saqlanadi: ish uzilsa (Stop), keyingi ishga tushirishda
    bor yechimlar qayta so'ralmaydi. Hukm savolning hamma kerakli yechimi urinib ko'rilgandan keyin qo'yiladi."""
    done: Counter = Counter()
    sols = solutions(conn, [q["id"] for q in qs])
    for q in qs:
        sols.setdefault(q["id"], {})

    def keep(qid: int, row: dict):
        save(conn, qid, row)
        sols[qid][row["role"]] = row

    def failed(e: Exception):
        streak.append(1)
        log.warning("yechilmadi: %s", e)
        if len(streak) >= FAIL_STREAK:
            raise Stop("provayderlar javob bermayapti") from e

    need_b = [q for q in qs if "B" not in sols[q["id"]]]
    if need_b:
        try:
            for qid, row in solve_batch(conn, cfg, pacer, need_b, "tekshiruv", "B").items():
                keep(qid, row)
        except router.Unavailable as e:
            failed(e)
            return done

    for q in qs:
        s = sols[q["id"]]
        if "A" in s:
            continue
        profile = chain_without(cfg, "yechim", {s["B"]["family"]})
        if profile is None:
            raise Stop(f"A uchun boshqa oila yo'q (B: {s['B']['family']})")
        try:
            keep(q["id"], solve_full(conn, cfg, pacer, q, profile))
            streak.clear()
        except router.Unavailable as e:
            failed(e)
        except (ValueError, KeyError, TypeError) as e:      # buzuq JSON tuzilishi — keyingi ishga tushirishda qayta
            log.warning("A javobi o'qilmadi (%s): %s", q["id"], e)

    need_c = [q for q in qs if source_key(q) is None and "A" in sols[q["id"]] and "C" not in sols[q["id"]]]
    if need_c:
        fams = {sols[q["id"]][r]["family"] for q in need_c for r in "AB"}
        c_profile = chain_without(cfg, "tekshiruv", fams)
        if c_profile:
            try:
                for qid, row in solve_batch(conn, cfg, pacer, need_c, c_profile, "C").items():
                    keep(qid, row)
            except router.Unavailable as e:
                log.warning("C: %s", e)

    items = []
    for q in qs:
        s = sols[q["id"]]
        if is_choice(q) or "J" in s or "A" not in s or not s["A"]["answer"]:
            continue
        key = source_key(q)
        cands = {r: s[r]["answer"]["value"] for r in ("A", "B", "C")
                 if r in s and s[r]["answer"] and (key is not None or r != "A")}
        if cands:
            items.append((q, key if key is not None else s["A"]["answer"]["value"], cands))
    if items:
        try:
            for qid, row in compare_open(conn, cfg, pacer, items, "tekshiruv").items():
                keep(qid, row)
        except router.Unavailable as e:
            log.warning("J: %s", e)

    for q in qs:
        if "A" in sols[q["id"]]:           # A yo'q — savol keyingi ishga tushirishda qayta yechiladi
            done[apply_verdict(conn, q, sols[q["id"]])] += 1
    return done


def run(conn, cfg: Config, n: int = 50, topic: str | None = None, batch: int = BATCH, max_rpm: int = 10,
        sleep=time.sleep, clock=time.monotonic) -> dict:
    report = {"belgilandi": mark_unsolvable(conn), "yechildi": Counter(), "toxtadi": None}
    pacer, streak = Pacer(max_rpm, sleep, clock), []
    qs = pending(conn, n, topic)
    for i in range(0, len(qs), batch):
        try:
            report["yechildi"] += _group(conn, cfg, pacer, qs[i:i + batch], streak)
        except Stop as e:
            report["toxtadi"] = str(e)
            break
        log.info("yechish %s/%s", min(i + batch, len(qs)), len(qs))
    report["yechildi"] = dict(report["yechildi"])
    report["qoldi"] = conn.execute("SELECT count(*) AS n FROM src_questions WHERE verdict IS NULL").fetchone()["n"]
    return report


def rejudge(conn) -> Counter:
    """Hamma yechilgan savollar hukmini saqlangan yechimlardan qayta hisoblash (kalit o'zgargandan keyin)."""
    qs = conn.execute(_Q + "WHERE EXISTS (SELECT 1 FROM src_solutions s WHERE s.question_id = q.id)").fetchall()
    allsols = solutions(conn, [q["id"] for q in qs])
    return Counter(apply_verdict(conn, q, allsols.get(q["id"], {})) for q in qs)


def summary(conn) -> dict:
    rows = conn.execute("SELECT coalesce(verdict, 'navbatda') AS v, count(*) AS n FROM src_questions GROUP BY 1 "
                        "ORDER BY 2 DESC").fetchall()
    return {r["v"]: r["n"] for r in rows}


def main(cfg: Config, argv: list[str]) -> int:
    from . import db

    def opt(name, default):
        return type(default)(argv[argv.index(name) + 1]) if name in argv else default
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg.request_timeout = max(cfg.request_timeout, 150.0)     # Gemma fikrlashi bilan to'liq yechim 40–90 s
    with db.connect(cfg.database_url) as conn:
        db.migrate(conn)
        if "--hukm" in argv:
            rep = {"qayta_hisoblandi": dict(rejudge(conn))}
        else:
            rep = run(conn, cfg, opt("--soni", 50), opt("--mavzu", "") or None, opt("--paket", BATCH),
                      opt("--max-rpm", 10))
        rep["jami"] = summary(conn)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0

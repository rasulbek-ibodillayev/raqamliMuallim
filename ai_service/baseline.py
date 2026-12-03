"""RAG baseline (13c, 5-band): kalitli eski savollarga model manbasiz va manba parchalari bilan javob beradi.

Maqsad — 13d/13e dan oldin o'lchov nuqtasi: RAG qanchalik yordam beradi, qaysi mavzularda model o'zi ham biladi.
Qoidalar:
- Faqat bitta model (profil «baseline» — bitta bo'g'in), ikkala rejim bir xil modelda solishtiriladi.
- RAG faqat bilim manbalaridan (manbalar.json rol=«bilim»): savol bazasi parchalarida javob kaliti bor — sizib chiqadi.
- Namuna deterministik (text_hash bo'yicha), javoblar router keshida — qayta ishga tushirish bepul.

    python -m ai_service baseline [--soni 80] [--model gemma] [--k 4] [--faqat-kesh]

--faqat-kesh: provayderga murojaat qilinmaydi, faqat keshdagi javoblar (limit tugaganda yarim natijadan hisobot).
Solishtirish faqat ikkala rejimda javob bor savollar bo'yicha (juftlik) — aks holda foizlar aralashib ketadi.
"""
import json
import logging
import time
from collections import Counter, defaultdict
from pathlib import Path

from . import client, router, search
from .config import Config
from .ingest.llm import prompt

log = logging.getLogger(__name__)
LETTERS = "ABCD"
REPORT = Path(__file__).resolve().parent.parent / "docs" / "rag-baseline.md"
CHUNK_CHARS = 1200
# Ma'lum nuqsonli savollar o'lchovga kirmaydi (kalit shubhali yoki rasm kerak)
_SKIP_FLAGS = ["no_key", "key_conflict", "needs_image", "ocr_suspect", "russian", "duplicate_options",
               "key_out_of_range", "options_count"]


def knowledge_folders() -> list[str]:
    raw = json.loads((Path(__file__).resolve().parent / "manbalar.json").read_text(encoding="utf-8"))
    return [k for k, v in raw.items() if not k.startswith("_") and v.get("rol") == "bilim"]


def sample(conn, n: int) -> list[dict]:
    """Bitta to'g'ri javobli, 4 variantli, belgisiz fan savollari; yarmi attestatsiyadan (bor bo'lsa)."""
    base = ("SELECT q.id, q.text, q.options, q.answer, q.topic_code FROM src_questions q "
            "WHERE q.qtype = 'single' AND jsonb_array_length(q.options) = 4 AND jsonb_array_length(q.answer->'keys') = 1 "
            "AND NOT (q.flags && %(skip)s) AND q.topic_code IS NOT NULL AND q.topic_code NOT LIKE 'P%%' "
            "AND q.topic_code NOT LIKE 'E%%' AND {att} EXISTS (SELECT 1 FROM src_question_occurrences o "
            "JOIN rag_sources s ON s.id = o.source_id WHERE o.question_id = q.id AND s.folder = 'attestatsiya_savollari') "
            "ORDER BY md5(q.text_hash) LIMIT %(n)s")
    att = conn.execute(base.format(att=""), {"skip": _SKIP_FLAGS, "n": n // 2}).fetchall()
    rest = conn.execute(base.format(att="NOT"), {"skip": _SKIP_FLAGS, "n": n - len(att)}).fetchall()
    for r in att:
        r["att"] = True
    for r in rest:
        r["att"] = False
    return att + rest


def question_text(q: dict) -> str:
    return q["text"] + "\n" + "\n".join(f"{LETTERS[i]}) {o}" for i, o in enumerate(q["options"]))


def context(conn, cfg: Config, q: dict, k: int, folders: list[str]) -> list[dict]:
    hits = search.search(conn, cfg, question_text(q), limit=k, folders=folders)["results"]
    return [{"title": h["title"], "page": h["page_from"], "text": h["text"][:CHUNK_CHARS]} for h in hits]


def ask(conn, cfg: Config, q: dict, chunks: list[dict] | None, wait: bool = True) -> tuple[str | None, str]:
    system, version = prompt("baseline_javob")
    user = question_text(q)
    if chunks:
        user = "Manba parchalari:\n" + "\n---\n".join(f"[{c['title']}, {c['page']}-bet]\n{c['text']}" for c in chunks) \
               + "\n\nSavol:\n" + user
    req = router.Request(profile="baseline", kind="baseline", json_mode=True, required_keys=("javob",),
                         prompt_version=version, cache_ttl_days=None, max_tokens=1024, temperature=0,
                         messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    for _ in range(20):
        try:
            out = router.complete(conn, cfg, req)
            break
        except router.Busy as e:                              # daqiqalik limit — kutib qayta
            if not wait:
                return None, ""
            time.sleep(e.retry_after)
        except router.Unavailable as e:
            log.warning("javob yo'q: %s", e)
            return None, ""
    else:
        return None, ""
    letter = str(json.loads(out["text"]).get("javob", "")).strip().upper()[:1]
    return (letter if letter in LETTERS else None), out["target"]


def _no_call(*_a, **_k):
    raise router.Unavailable()


def run(conn, cfg: Config, n: int = 80, model: str = "gemma", k: int = 4, cache_only: bool = False) -> dict:
    cfg.profiles["baseline"] = [model]
    folders = knowledge_folders()
    rows = []
    chat = client.chat
    if cache_only:
        client.chat, cfg.queue_wait = _no_call, 0
    try:
        rows = _run_rows(conn, cfg, n, k, folders, not cache_only)
    finally:
        client.chat = chat
    return summarize(rows, model, k)


def _run_rows(conn, cfg: Config, n: int, k: int, folders: list[str], wait: bool) -> list[dict]:
    rows = []
    for i, q in enumerate(sample(conn, n), 1):
        key = LETTERS[q["answer"]["keys"][0]]
        plain, _ = ask(conn, cfg, q, None, wait)
        chunks = context(conn, cfg, q, k, folders)
        rag, target = ask(conn, cfg, q, chunks, wait)
        rows.append({"id": q["id"], "topic": q["topic_code"], "att": q["att"], "key": key, "plain": plain, "rag": rag,
                     "target": target, "sources": sorted({c["title"] for c in chunks})})
        if i % 10 == 0:
            log.info("%s/%s", i, n)
    return rows


def summarize(rows: list[dict], model: str, k: int) -> dict:
    def acc(items, mode):
        done = [r for r in items if r[mode] is not None]
        return {"n": len(done), "togri": sum(r[mode] == r["key"] for r in done),
                "foiz": round(100 * sum(r[mode] == r["key"] for r in done) / (len(done) or 1), 1)}

    both = [r for r in rows if r["plain"] and r["rag"]]
    by_section = defaultdict(list)
    for r in both:
        by_section[r["topic"].split(".")[0]].append(r)
    asked, rows = len(rows), both
    return {
        "model": model, "k": k, "soni": len(both), "tanlangan": asked,
        "manbasiz": acc(rows, "plain"), "rag": acc(rows, "rag"),
        "attestatsiya": {"manbasiz": acc([r for r in rows if r["att"]], "plain"),
                         "rag": acc([r for r in rows if r["att"]], "rag")},
        "rag_yordam": sum(r["plain"] != r["key"] and r["rag"] == r["key"] for r in both),
        "rag_zarar": sum(r["plain"] == r["key"] and r["rag"] != r["key"] for r in both),
        "bolimlar": {s: {"n": len(v), "manbasiz": acc(v, "plain")["foiz"], "rag": acc(v, "rag")["foiz"]}
                     for s, v in sorted(by_section.items(), key=lambda x: int(x[0]))},
        "manbalar": Counter(t for r in rows for t in r["sources"]).most_common(5),
        "qatorlar": rows,
    }


def markdown(rep: dict) -> str:
    lines = [
        "# RAG baseline (13c, 5-band)", "",
        f"Avtomatik: `python -m ai_service baseline`. Model: `{rep['model']}` (ikkala rejim bir xil), RAG — bilim "
        f"manbalaridan (darslik, spetsifikatsiya) {rep['k']} ta parcha, gibrid qidiruv. Namuna — {rep['soni']} ta kalitli, "
        "bitta javobli, nuqson belgisiz fan savoli (yarmi attestatsiyadan); hisobga ikkala rejimda javob olingani kiradi "
        f"({rep['soni']}/{rep['tanlangan']}). Kalit — manbadagi kalit (ba'zan o'zi xato bo'lishi mumkin).",
        "", "| | Manbasiz | RAG bilan |", "|---|---|---|",
        f"| Hammasi | {rep['manbasiz']['foiz']}% ({rep['manbasiz']['togri']}/{rep['manbasiz']['n']}) | "
        f"{rep['rag']['foiz']}% ({rep['rag']['togri']}/{rep['rag']['n']}) |",
        f"| Attestatsiya savollari | {rep['attestatsiya']['manbasiz']['foiz']}% | {rep['attestatsiya']['rag']['foiz']}% |",
        "", f"RAG to'g'rilagan: {rep['rag_yordam']}, buzgan: {rep['rag_zarar']}.", "",
        "| Bo'lim | Savol | Manbasiz | RAG |", "|---|---|---|---|"]
    lines += [f"| {s} | {v['n']} | {v['manbasiz']}% | {v['rag']}% |" for s, v in rep["bolimlar"].items()]
    lines += ["", "Eng ko'p qaytgan manbalar: " + "; ".join(f"{t} ({n})" for t, n in rep["manbalar"]), ""]
    return "\n".join(lines)


def main(cfg: Config, argv: list[str]) -> int:
    from . import db

    def opt(name, default):
        return type(default)(argv[argv.index(name) + 1]) if name in argv else default
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with db.connect(cfg.database_url) as conn:
        rep = run(conn, cfg, opt("--soni", 80), opt("--model", "gemma"), opt("--k", 4), "--faqat-kesh" in argv)
    REPORT.write_text(markdown(rep), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k != "qatorlar"}, ensure_ascii=False, indent=1))
    return 0

"""13e: eski savollarni darsga bog'lash va darslar qamrovi hisoboti.

Savol avval spetsifikatsiya bargiga bog'langan (ingest/topics.py, aniqlik ~85–92%). Endi barg ichida mazmuni eng yaqin
darsga: ball = kosinus(savol, dars) − darsning barg savollari bo'yicha o'rtacha kosinusi (hub tuzatishi: umumiy
«tushuncha» darsi hamma narsani tortmasin) + dars nomidagi so'z o'zaklari bonusi. Dars embedding matni — bosh mavzu,
dars nomi va mazmuni (bge-m3, `catalog_lessons`).

    python -m ai_service dars-boglash [--llm-qayta]   # katalog → embedding → bog'lash → attestatsiya savollari
                                                      # til modeli bilan → docs/darslar-qamrovi.md

Hisobot: har darsga attestatsiya savollari (hammasi va 2024+), katalogdagi A belgisi bilan solishtirish va eng zaif
bog'langan attestatsiya savollari (katalogda mos dars yo'q bo'lishi mumkin — bo'shliq nomzodlari).
"""
import hashlib
import json
import logging
import re
from collections import defaultdict
from pathlib import Path

from . import lessons
from .config import Config
from .ingest import embed

log = logging.getLogger("ai_service.lesson_link")

REPORT = Path(__file__).resolve().parent.parent / "docs" / "darslar-qamrovi.md"
NAME_BONUS = 0.02
NAME_CAP = 3
RECENT = "2024"
WEAK = 60                        # hisobotdagi eng zaif bog'lanishlar soni
_Q_TEXT = "q.text || ' ' || coalesce((SELECT string_agg(o, ' ') FROM jsonb_array_elements_text(q.options) o), '')"
_APOS = str.maketrans({"‘": "'", "’": "'", "ʻ": "'", "ʼ": "'", "`": "'"})


def stems(text: str) -> set[str]:
    return {w.replace("'", "")[:6] for w in re.findall(r"[a-z0-9']{4,}", text.translate(_APOS).lower())}


def sync(conn) -> int:
    """Katalog darslarini jadvalga yozadi; matni o'zgargan darsning embedding'i o'chiriladi. Qaytaradi — o'zgarganlar."""
    changed = 0
    cat = lessons.catalog()
    for i, l in enumerate(cat):
        body = f"{l['mavzu_nom']}. {l['nom']}. {l['mazmun']}"
        h = hashlib.sha256(body.encode()).hexdigest()
        row = conn.execute(
            "INSERT INTO catalog_lessons (code, topic_code, leaf_code, position, level, title, body, text_hash) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (code) DO UPDATE SET topic_code = EXCLUDED.topic_code, "
            "leaf_code = EXCLUDED.leaf_code, position = EXCLUDED.position, level = EXCLUDED.level, title = EXCLUDED.title, "
            "body = EXCLUDED.body, text_hash = EXCLUDED.text_hash, embedding = CASE WHEN catalog_lessons.text_hash = "
            "EXCLUDED.text_hash THEN catalog_lessons.embedding END RETURNING (xmax = 0) AS fresh, embedding IS NULL AS empty",
            (l["kod"], l["mavzu"], l["barg"], i, l["daraja"], l["nom"], body, h)).fetchone()
        changed += bool(row["empty"])
    conn.execute("DELETE FROM catalog_lessons WHERE NOT (code = ANY(%s))", ([l["kod"] for l in cat],))
    return changed


def choose(cosines: dict[str, float], means: dict[str, float], text_stems: set[str],
           names: dict[str, set[str]]) -> tuple[str, float]:
    best, score = None, -9.0
    for code, cos in cosines.items():
        s = cos - means.get(code, 0.0) + NAME_BONUS * min(len(text_stems & names.get(code, set())), NAME_CAP)
        if s > score:
            best, score = code, s
    return best, score


def link(conn) -> dict:
    """Bargi bor va embedding'i bor savollarni darsga bog'laydi (til modeli bog'laganlari — o'zgarmaydi)."""
    names = {r["code"]: stems(r["title"]) for r in conn.execute("SELECT code, title FROM catalog_lessons")}
    rows = conn.execute(
        f"SELECT q.id, {_Q_TEXT} AS body, array_agg(l.code ORDER BY l.position) AS codes, "
        f"array_agg(1 - (l.embedding <=> q.embedding) ORDER BY l.position) AS cos FROM src_questions q "
        f"JOIN catalog_lessons l ON l.leaf_code = q.topic_code AND l.embedding IS NOT NULL "
        f"WHERE q.embedding IS NOT NULL AND q.lesson_by IS DISTINCT FROM 'llm' GROUP BY q.id").fetchall()
    sums: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        for code, cos in zip(r["codes"], r["cos"]):
            sums[code].append(cos)
    means = {k: sum(v) / len(v) for k, v in sums.items()}
    updates = []
    for r in rows:
        cos = dict(zip(r["codes"], r["cos"]))
        code, score = choose(cos, means, stems(r["body"]), names)
        updates.append((code, round(score, 4), round(cos[code], 4), r["id"]))
    with conn.cursor() as cur, conn.transaction():
        cur.execute("UPDATE src_questions SET lesson_code = NULL, lesson_score = NULL, lesson_cos = NULL "
                    "WHERE lesson_code IS NOT NULL AND lesson_by IS DISTINCT FROM 'llm'")
        cur.executemany("UPDATE src_questions SET lesson_code = %s, lesson_score = %s, lesson_cos = %s, lesson_by = 'emb' "
                        "WHERE id = %s", updates)
    return {"boglandi": len(updates)}


# --- attestatsiya savollari: til modeli bilan --------------------------------------------------------------------------

LLM_BATCH = 20
_ATT = ("EXISTS (SELECT 1 FROM src_question_occurrences o JOIN rag_sources s ON s.id = o.source_id "
        "WHERE o.question_id = q.id AND s.session_kind = 'attestatsiya')")


def classify(conn, cfg: Config, again: bool = False, max_rpm: int = 8, sleep=None, clock=None) -> dict:
    """Attestatsiya savollarini barg bo'yicha paketlab modelga beradi: dars raqami yoki 0 (mos dars yo'q + mavzu).
    Uzilsa — keyingi ishga tushirishda qolganidan (lesson_by <> 'llm') davom etadi."""
    import time

    from . import router, solver
    from .ingest.llm import prompt
    sleep, clock = sleep or time.sleep, clock or time.monotonic
    system, pv = prompt("dars_tanlash")
    # llama bu vazifada bo'sh ro'yxat qaytaradi (2026-12-03) — zanjirdan chiqarilgan
    cfg.profiles["dars_tanlash"] = [t for t in ("groq-gpt-oss", "groq-qwen", "gemma", "gemini-flash-lite")
                                    if t in cfg.targets and cfg.usable(cfg.targets[t]) is None]
    by_leaf: dict[str, list[dict]] = defaultdict(list)
    for r in conn.execute("SELECT code, leaf_code, title, body FROM catalog_lessons ORDER BY position").fetchall():
        by_leaf[r["leaf_code"]].append(r)
    rows = conn.execute(
        f"SELECT q.id, q.topic_code, q.text, q.options FROM src_questions q WHERE q.topic_code = ANY(%s) AND {_ATT} "
        + ("" if again else "AND q.lesson_by IS DISTINCT FROM 'llm' ") + "ORDER BY q.topic_code, q.id",
        (list(by_leaf),)).fetchall()
    state = {"last": -1e9, "interval": 60.0 / max_rpm if max_rpm else 0}
    from .materials import _call
    rep = {"savollar": len(rows), "boglandi": 0, "mos_emas": 0, "qoldi": 0}
    groups = defaultdict(list)
    for r in rows:
        groups[r["topic_code"]].append(r)
    for leaf, qs in groups.items():
        ls = by_leaf[leaf]
        head = "Darslar:\n" + "\n".join(f"{i}) {l['title']} — {l['body'].split('. ', 2)[-1]}" for i, l in enumerate(ls, 1))
        for k in range(0, len(qs), LLM_BATCH):
            part = qs[k:k + LLM_BATCH]
            body = "\n\n".join(f"{i}. {solver.question_text(q)}"[:900] for i, q in enumerate(part, 1))
            req = router.Request(profile="dars_tanlash", kind="dars_tanlash", json_mode=True, cache=False, prompt_version=pv, required_keys=("natijalar",),
                                 max_tokens=3000, temperature=0,
                                 messages=[{"role": "system", "content": system},
                                           {"role": "user", "content": head + "\n\nSavollar:\n" + body}])
            try:
                out = _call(conn, cfg, req, state, sleep, clock)
            except (solver.Stop, router.Unavailable):
                rep["qoldi"] = sum(len(v) for v in groups.values()) - rep["boglandi"] - rep["mos_emas"]
                return rep
            got = {}
            for x in json.loads(out["text"]).get("natijalar") or []:
                n = x.get("n") if isinstance(x, dict) else None
                n = int(n) if isinstance(n, str) and n.isdigit() else n
                if isinstance(n, int):
                    got[n] = x
            for i, q in enumerate(part, 1):
                x = got.get(i) or {}
                d = x.get("dars")
                d = int(d) if isinstance(d, str) and d.isdigit() else d
                if isinstance(d, int) and 1 <= d <= len(ls):
                    conn.execute("UPDATE src_questions SET lesson_code = %s, lesson_by = 'llm', lesson_note = NULL "
                                 "WHERE id = %s", (ls[d - 1]["code"], q["id"]))
                    rep["boglandi"] += 1
                elif d == 0:
                    conn.execute("UPDATE src_questions SET lesson_code = NULL, lesson_by = 'llm', lesson_note = %s "
                                 "WHERE id = %s", (str(x.get("mavzu") or "")[:300] or "—", q["id"]))
                    rep["mos_emas"] += 1
            log.info("dars tanlash %s: %s/%s", leaf, min(k + LLM_BATCH, len(qs)), len(qs))
    return rep


# --- hisobot ---------------------------------------------------------------------------------------------------------

def stats(conn) -> dict[str, dict]:
    rows = conn.execute(
        "SELECT q.lesson_code AS code, count(*) AS n, count(q.answer) AS keyed, "
        "count(*) FILTER (WHERE a.att) AS att, count(*) FILTER (WHERE a.recent) AS recent FROM src_questions q "
        "LEFT JOIN LATERAL (SELECT bool_or(s.session_kind = 'attestatsiya') AS att, "
        "bool_or(s.session_kind = 'attestatsiya' AND s.session >= %s) AS recent FROM src_question_occurrences o "
        "JOIN rag_sources s ON s.id = o.source_id WHERE o.question_id = q.id) a ON true "
        "WHERE q.lesson_code IS NOT NULL GROUP BY q.lesson_code", (RECENT,)).fetchall()
    return {r["code"]: r for r in rows}


def weakest(conn, n: int = WEAK) -> list[dict]:
    """Attestatsiya savollaridan eng zaif bog'langanlari (xom kosinus bo'yicha)."""
    return conn.execute(
        "SELECT q.id, q.lesson_code, q.lesson_cos, left(regexp_replace(q.text, '\\s+', ' ', 'g'), 160) AS text "
        "FROM src_questions q WHERE q.lesson_code IS NOT NULL AND EXISTS (SELECT 1 FROM src_question_occurrences o "
        "JOIN rag_sources s ON s.id = o.source_id WHERE o.question_id = q.id AND s.session_kind = 'attestatsiya') "
        "AND q.lesson_by = 'emb' ORDER BY q.lesson_cos LIMIT %s", (n,)).fetchall()


def markdown(conn) -> str:
    st = stats(conn)
    cat = lessons.catalog()
    total_att = sum(r["att"] for r in st.values())
    recent = sum(r["recent"] for r in st.values())
    marked_empty = [l for l in cat if "A" in l["manba"] and not (st.get(l["kod"]) or {}).get("att")]
    unmarked = [l for l in cat if "A" not in l["manba"] and (st.get(l["kod"]) or {}).get("att")]
    lines = ["# Darslar qamrovi: eski savollar darslar bo'yicha (13e)", "",
             "Avtomatik: `python -m ai_service dars-boglash`. Savol o'z bargi ichida mazmuni eng yaqin darsga "
             "bog'langan (embedding + hub tuzatishi + dars nomi). «Att.» — attestatsiyada uchragan, "
             f"«{RECENT}+» — {RECENT} va keyingi sessiyalar. Bargga bog'lash aniqligi ~85–92%, darsga — o'lchanmagan.", "",
             f"Jami bog'langan attestatsiya savollari: **{total_att}** ({RECENT}+: {recent}). "
             f"Darslar: {len(cat)}, attestatsiya savoli tushmagani: "
             f"{sum(1 for l in cat if not (st.get(l['kod']) or {}).get('att'))}.", "",
             f"A belgisi bor, lekin savol tushmagan: {len(marked_empty)}; A belgisi yo'q, lekin savol bor: {len(unmarked)}.", ""]
    topic = None
    for l in cat:
        if l["mavzu"] != topic:
            topic = l["mavzu"]
            lines += ["", f"## {topic} {l['mavzu_nom']}", "",
                      f"| Dars | Daraja | Belgi | Att. | {RECENT}+ | Jami | Kalitli |", "|---|---|---|---|---|---|---|"]
        r = st.get(l["kod"]) or {"att": 0, "recent": 0, "n": 0, "keyed": 0}
        flag = " ⚠" if ("A" in l["manba"]) != bool(r["att"]) else ""
        lines.append(f"| {l['kod']} {l['nom']}{flag} | {l['daraja']} | {l['manba'] or '—'} | {r['att']} | "
                     f"{r['recent']} | {r['n']} | {r['keyed']} |")
    gaps = conn.execute("SELECT q.id, q.topic_code, q.lesson_note, left(regexp_replace(q.text, '\\s+', ' ', 'g'), 140) AS text "
                        "FROM src_questions q WHERE q.lesson_by = 'llm' AND q.lesson_code IS NULL "
                        "ORDER BY q.topic_code, q.lesson_note").fetchall()
    lines += ["", f"## Katalogda mos dars topilmagan attestatsiya savollari ({len(gaps)})", "",
              "Til modeli bargdagi hech bir darsga moslay olmagan: katalog bo'shlig'i yoki savol bargi noto'g'ri.", "",
              "| Barg | Savol | Model: nima haqida | Matn |", "|---|---|---|---|"]
    lines += [f"| {g['topic_code']} | {g['id']} | {(g['lesson_note'] or '').replace('|', '/')} | "
              f"{g['text'].replace('|', '/')} |" for g in gaps]
    lines += ["", "## Eng zaif bog'langan attestatsiya savollari", "",
              "Kosinus past — savol katalogdagi hech bir darsga yaxshi mos kelmagan bo'lishi mumkin.", "",
              "| Savol | Dars | Kosinus | Matn |", "|---|---|---|---|"]
    lines += [f"| {w['id']} | {w['lesson_code']} | {w['lesson_cos']:.3f} | {w['text'].replace('|', '/')} |"
              for w in weakest(conn)]
    return "\n".join(lines) + "\n"


def main(cfg: Config, argv: list[str]) -> int:
    from . import db
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with db.connect(cfg.database_url) as conn:
        db.migrate(conn)
        rep = {"ozgardi": sync(conn)}
        rep["embedding"] = embed.embed_pending(conn, cfg, "catalog_lessons", "body", key="code")
        missing = conn.execute("SELECT count(*) AS n FROM catalog_lessons WHERE embedding IS NULL").fetchone()["n"]
        if missing:
            rep["xato"] = f"{missing} ta dars embedding'siz (limit?) — keyinroq qayta ishga tushiring"
        rep |= link(conn)
        rep["til_modeli"] = classify(conn, cfg, again="--llm-qayta" in argv)
        REPORT.write_text(markdown(conn), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0

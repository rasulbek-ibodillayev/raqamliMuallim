"""Mavzuga bog'lash (13c): savol va darslik bo'lagi eng mayda (barg) mavzuga bog'lanadi, LLM'siz.

Ball = embedding yaqinligi (kosinus) − mavzuning jadval bo'yicha o'rtacha yaqinligi + kalit so'zlar bonusi. Faqat
kosinus bilan umumiy mavzular («hub»: avval «MOOC», keyin «Ijrochilar») matni qisqa yoki rasmga tayangan hamma narsani
tortardi — o'rtachani ayirish buni yo'qotadi. Katalogdagi «kalit» (`keyword_text` matniga regex) aniq belgilarni
(sanoq sistemasi yozuvi, IP, teglar, kod) hisobga oladi. «P» toifasi (pedagogika) — spetsifikatsiyadan tashqari, fan mavzulariga aralashmasin.
Aniqlik qo'lda belgilangan namunada o'lchanadi: `python -m ai_service mavzu`.
"""
import json
import re
from collections import Counter
from pathlib import Path

from . import spec, uz

KEYWORD_BONUS = 0.07            # har topilgan kalit uchun (namunada tanlangan: 0.03–0.15 oralig'ida 0.07 dan keyin o'smaydi)
KEYWORD_CAP = 3                 # bir mavzuga ko'pi bilan shuncha kalit
SAMPLE = Path(__file__).resolve().parent.parent / "baholash" / "mavzu_namuna.json"
_BATCH = 500
_TEXT = {"src_questions": "t.text || ' ' || coalesce((SELECT string_agg(o, ' ') FROM jsonb_array_elements_text(t.options) o), '')",
         "rag_chunks": "t.text"}
_SPACE = re.compile(r"\s+")


def keyword_text(text: str) -> str:
    """Kalit so'zlar uchun: tozalangan, kichik harf, apostrof bir xil. uz.fold dan farqi — qavs va tinish belgilari
    qoladi (`print(`, `121(7)`, `<td>` kalitlari ularga tayanadi)."""
    t = uz.clean(text)[0].lower().replace("‘", "'").replace("’", "'")
    return _SPACE.sub(" ", t)


def keyword_index(data: dict) -> dict[str, list[re.Pattern]]:
    return {str(leaf["kod"]): [re.compile(p) for p in leaf.get("kalit") or []] for leaf in spec.leaves(data)}


def choose(cosines: dict[str, float], text: str, keywords: dict[str, list[re.Pattern]],
           means: dict[str, float] | None = None) -> tuple[str, float]:
    """Eng yuqori ball: kosinus − o'rtacha + KEYWORD_BONUS × topilgan kalitlar (KEYWORD_CAP gacha)."""
    best, score = None, -9.0
    for code, cos in cosines.items():
        hits = sum(1 for p in keywords.get(code, ()) if p.search(text))
        s = cos - (means or {}).get(code, 0.0) + KEYWORD_BONUS * min(hits, KEYWORD_CAP)
        if s > score:
            best, score = code, s
    return best, score


def link(conn, version: str, everything: bool = False) -> dict:
    """Bog'lanmagan (everything=True — hamma) yozuvlarni bog'laydi. Qaytaradi — jadval bo'yicha soni."""
    keywords = keyword_index(spec.catalog(version))
    codes = list(keywords)
    out = {}
    for table, text_sql in _TEXT.items():
        means = {r["code"]: r["m"] for r in conn.execute(
            f"SELECT st.code, avg(1 - (st.embedding <=> t.embedding)) AS m FROM {table} t JOIN spec_topics st "
            f"ON st.version = %s AND st.code = ANY(%s) AND st.embedding IS NOT NULL WHERE t.embedding IS NOT NULL "
            f"GROUP BY st.code", (version, codes)).fetchall()}
        where = "t.embedding IS NOT NULL" + ("" if everything else " AND t.topic_code IS NULL")
        ids = [r["id"] for r in conn.execute(f"SELECT t.id FROM {table} t WHERE {where} ORDER BY t.id").fetchall()]
        n = 0
        for i in range(0, len(ids), _BATCH):
            part = ids[i:i + _BATCH]
            rows = conn.execute(
                f"SELECT t.id, {text_sql} AS body, array_agg(st.code) AS codes, "
                f"array_agg(1 - (st.embedding <=> t.embedding)) AS cos FROM {table} t "
                f"JOIN spec_topics st ON st.version = %s AND st.code = ANY(%s) AND st.embedding IS NOT NULL "
                f"WHERE t.id = ANY(%s) GROUP BY t.id", (version, codes, part)).fetchall()
            updates = []
            for r in rows:
                code, score = choose(dict(zip(r["codes"], r["cos"])), keyword_text(r["body"]), keywords, means)
                updates.append((code, round(score, 4), r["id"]))
            with conn.cursor() as cur, conn.transaction():
                cur.executemany(f"UPDATE {table} SET topic_code = %s, topic_score = %s WHERE id = %s", updates)
            n += len(updates)
        out[table] = n
    return out


def _parts(code: str | None, depth: int) -> str:
    return ".".join((code or "").split(".")[:depth])


def evaluate(conn) -> dict:
    """Qo'lda qo'yilgan mavzu bilan solishtirish: barg, mavzu (1.2) va bo'lim (1) darajasida. «namuna» — attestatsiya
    (kalitlar shuni ko'rib yozilgan), «nazorat» — sozlashda ishlatilmagan boshqa manbalar."""
    data = json.loads(SAMPLE.read_text(encoding="utf-8"))
    out = {}
    for group in ("namuna", "nazorat"):
        sample = data.get(group) or {}
        got = {r["text_hash"]: r["topic_code"] for r in conn.execute(
            "SELECT text_hash, topic_code FROM src_questions WHERE text_hash = ANY(%s)", (list(sample),)).fetchall()}
        pairs = [(gold, got[h]) for h, gold in sample.items() if h in got]
        n = len(pairs) or 1
        out[group] = {"soni": len(sample), "topildi": len(pairs),
                      "barg": round(sum(g == p for g, p in pairs) / n, 3),
                      "mavzu": round(sum(_parts(g, 2) == _parts(p, 2) for g, p in pairs) / n, 3),
                      "bolim": round(sum(_parts(g, 1) == _parts(p, 1) for g, p in pairs) / n, 3),
                      "xatolar": Counter(f"{g} → {p}" for g, p in pairs if g != p).most_common(10)}
    return out


RECENT = "2024"                 # attestatsiya ulushi shu yildan boshlab (format va mavzular 2024 dan barqaror)


def coverage(conn, version: str) -> list[dict]:
    """Har barg mavzu: eski savollar (kalitli), darslik bo'laklari, attestatsiyada uchragani (hammasi va RECENT dan)."""
    data = spec.catalog(version)
    q = {r["topic_code"]: r for r in conn.execute(
        "SELECT topic_code, count(*) AS n, count(answer) AS keyed FROM src_questions GROUP BY topic_code").fetchall()}
    c = {r["topic_code"]: r["n"] for r in conn.execute(
        "SELECT topic_code, count(*) AS n FROM rag_chunks GROUP BY topic_code").fetchall()}
    att = {r["topic_code"]: r for r in conn.execute(
        "SELECT q.topic_code, count(DISTINCT q.id) AS n, count(DISTINCT q.id) FILTER (WHERE s.session >= %s) AS recent "
        "FROM src_questions q JOIN src_question_occurrences o ON o.question_id = q.id JOIN rag_sources s ON s.id = o.source_id "
        "WHERE s.folder = 'attestatsiya_savollari' GROUP BY q.topic_code", (RECENT,)).fetchall()}
    out = []
    for sec in data["bolimlar"]:
        for sub in sec.get("mavzular") or []:
            for leaf in sub.get("kichik") or [sub]:
                k = leaf["kod"]
                out.append({"kod": k, "nom": leaf["nom"], "bolim": sec["kod"], "tashqi": bool(sec.get("tashqi")),
                            "savol": (q.get(k) or {}).get("n", 0), "kalitli": (q.get(k) or {}).get("keyed", 0),
                            "bolak": c.get(k, 0), "attestatsiya": (att.get(k) or {}).get("n", 0),
                            "yangi": (att.get(k) or {}).get("recent", 0)})
    return out


def coverage_markdown(rows: list[dict], data: dict) -> str:
    """docs/qamrov-hisoboti.md: bo'lim spetsifikatsiyadagi savollar soni bilan, barg mavzular attestatsiya ulushi bilan."""
    recent = sum(r["yangi"] for r in rows if not r["tashqi"]) or 1
    sections = {s["kod"]: s for s in data["bolimlar"]}
    lines = ["| Kod | Mavzu | Eski savol | Kalitli | Bo'lak | Attestatsiya (hammasi) | "
             f"Attestatsiya {RECENT}+ | Ulushi (fan) |", "|---|---|---|---|---|---|---|---|"]
    last = None
    for r in rows:
        if r["bolim"] != last:
            sec, last = sections[r["bolim"]], r["bolim"]
            spec_n = f" — testda {sec['savollar']} savol" if sec.get("savollar") else (" — tashqi" if sec.get("tashqi") else "")
            lines.append(f"| **{sec['kod']}** | **{sec['nom']}{spec_n}** | | | | | | |")
        share = "—" if r["tashqi"] else f"{100 * r['yangi'] / recent:.0f}%"
        flag = " ⚠" if not r["tashqi"] and r["kalitli"] < 15 else ""
        lines.append(f"| {r['kod']} | {r['nom']}{flag} | {r['savol']} | {r['kalitli']} | {r['bolak']} | "
                     f"{r['attestatsiya']} | {r['yangi']} | {share} |")
    return "\n".join(lines) + "\n"

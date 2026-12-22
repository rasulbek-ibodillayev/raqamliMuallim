"""Sayt mavzulari spetsifikatsiya va darslar katalogidan (ai_service/spetsifikatsiya/) — 13e.

Ierarxiya: katalog bo'limi → `sections`, bosh mavzu → `topics`, dars → `subtopics`
(`darslar-<versiya>.json`; bosh mavzular spetsifikatsiya barglaridan tuzilgan, docs/oquv-ish-reja.md 8-bo'lim).
Har yozuvda `code` — AI xizmati bilan umumiy kalit: bo'lim «1», bosh mavzu «1.2.1a», dars «1.2.1a.03».
Tashqi bo'limlar (pedagogika, eskirgan tillar) saytga kirmaydi.

`sync` — qayta ishga tushirish xavfsiz: kod bo'yicha yangilaydi, yangisini qo'shadi, hech narsani o'chirmaydi.
Bo'limlar spetsifikatsiya tartibida (reja shu tartibda tuziladi), ④ darajali (chuqurlashtirish) darslar mavzu testiga
kirmaydi (`weight = 0`). Shablon generatorlari `GENERATOR_LESSON` bo'yicha darsga bog'lanadi.

`replace_old` — katalogda yo'q kichik mavzu, mavzu va bo'limlarni o'chiradi. Ulardagi savollar o'z bargi ichida
mazmuni eng yaqin darsga ko'chadi (`best_lesson`), urinishlar havolasi ham. Ko'chirib bo'lmasa — hech narsa o'chmaydi.
"""
import functools
import json
import re
from pathlib import Path

from sqlalchemy import delete, func, select, update

from ..extensions import db
from ..models import Course, Question, Section, Subtopic, TestAttempt, Topic, TopicPrerequisite

CATALOG_DIR = Path(__file__).resolve().parents[2] / "ai_service" / "spetsifikatsiya"
VERSION = "2025"
OPTIONAL_LEVEL = 4                 # chuqurlashtirish: attestatsiya foiziga va mavzu testiga kirmaydi

# Qo'lda yaratilgan (namunaviy) kichik mavzular → spetsifikatsiya bargi (eski bazalar va testlar uchun)
MANUAL_TO_LEAF = {
    "if operatori": "5.3.1", "if / else": "5.3.1", "elif zanjiri": "5.3.1", "Ichma-ich shartlar": "5.3.1",
    "for sikli": "5.3.1", "while sikli": "5.3.1", "Rekursiya": "5.3.1",
    "Qidiruv algoritmlari": "4.2.1",
    "Ikkilik va o‘nlik": "1.2.1", "O‘n oltilik": "1.2.1", "Axborot birliklari": "1.2.2",
    "Kiritish qurilmalari": "2.1", "Amaliy protokollar": "9.2.1",
    "Mantiqiy ifodalar": "3.1.1", "De Morgan qonunlari": "3.1.1",
    "Shartli yig‘indi": "6.2.1", "Excel oynasi": "6.2.1", "Kalitlar": "7.1",
    "HTML teglari": "10.1", "CSS xossalari": "10.2", "JavaScript asoslari": "5.3.2",
    "Scratch bloklari": "5.2", "LOGO buyruqlari": "4.2.3",
    "Word oynasi": "6.1", "PowerPoint oynasi": "6.3", "Paint oynasi": "8.2",
}

# Shablon generatori (services/question_templates.TEMPLATES) → dars kodi
GENERATOR_LESSON = {
    "bin_dec": "1.2.1a.03", "bin_dec_open": "1.2.1a.03", "dec_bin": "1.2.1a.03", "bin_match": "1.2.1a.03",
    "bin_add": "1.2.1a.04",
    "hex_dec": "1.2.1a.07", "hex_dec_open": "1.2.1a.07", "dec_hex": "1.2.1a.07", "hex_bin": "1.2.1a.07",
    "hex_match": "1.2.1a.07",
    "bits_alphabet": "1.2.2.01", "text_volume": "1.2.2.02", "unit_convert": "1.1.05", "unit_match": "1.1.05",
    "logic_value": "3.1.1.04", "logic_true": "3.1.1.04", "de_morgan": "3.1.1.06", "logic_count": "3.1.2.05",
    "py_if": "5.3.1a.03", "py_if_open": "5.3.1a.03", "py_true": "5.3.1a.04", "py_ifelse": "5.3.1a.04",
    "py_ifelse_match": "5.3.1a.04", "py_elif": "5.3.1a.05", "py_elif_match": "5.3.1a.05",
    "py_for": "5.3.1b.01", "py_for_count": "5.3.1b.01", "py_range": "5.3.1b.01", "py_while": "5.3.1b.02",
    "py_rec": "5.3.1d.03", "py_rec_match": "5.3.1d.03",
    "bsearch_steps": "4.2.1.06", "bsearch_mid": "4.2.1.06", "search_true": "4.2.1.06",
    "xl_ref": "6.2.1.04", "xl_abs": "6.2.1.05", "xl_if": "6.2.1.07", "xl_sumif": "6.2.1.08", "xl_countif": "6.2.1.08",
    "xl_match": "6.2.1.10",
    "js_concat": "5.3.2.03", "js_match": "5.3.2.03", "js_if": "5.3.2.04", "js_loop": "5.3.2.05",
    "html_tag": "10.1.02", "html_match": "10.1.02", "css_prop": "10.2.05", "css_match": "10.2.05",
    "logo_match": "4.2.3.03", "logo_figure": "4.2.3.04", "logo_pick": "4.2.3.05", "logo_perimeter": "4.2.3.06",
    "scratch_match": "5.2.01", "scratch_steps": "5.2.02", "scratch_if": "5.2.03", "scratch_sum": "5.2.04",
    "word_icon": "6.1.01", "word_pick": "6.1.01", "word_match": "6.1.01",
    "excel_icon": "6.2.1.01", "excel_pick": "6.2.1.01", "excel_match": "6.2.1.01",
    "ppt_icon": "6.3.01", "ppt_pick": "6.3.01", "ppt_match": "6.3.01",
    "paint_icon": "8.2.05", "paint_pick": "8.2.05", "paint_match": "8.2.05",
    # 13f, generator 2-navbat — rasmli turlar
    "flow_value": "4.2.2.05", "flow_count": "4.2.2.04", "robot_end": "4.2.3.02", "robot_cells": "4.2.3.02",
    "graph_short": "4.1.2.03", "graph_paths": "4.1.2.04", "chart_cell": "6.2.2.03", "chart_share": "6.2.2.03",
}


class CatalogError(ValueError):
    pass


def load_catalog(version: str = VERSION) -> dict:
    return json.loads((CATALOG_DIR / f"{version}.json").read_text(encoding="utf-8"))


@functools.lru_cache(maxsize=4)
def match_quota(version: str = VERSION) -> tuple[dict[str, int], int]:
    """({bo'lim kodi: Y2 moslashtirish topshiriqlari soni}, jami topshiriqlar) — attestatsiya testi tarkibi (13g)."""
    cat = load_catalog(version)
    return ({x["kod"]: int(x.get("moslashtirish") or 0) for x in cat["bolimlar"] if x.get("moslashtirish")},
            int(cat.get("jami_savollar") or 35))


def load_lessons(version: str = VERSION) -> dict:
    return json.loads((CATALOG_DIR / f"darslar-{version}.json").read_text(encoding="utf-8"))


def sections(catalog: dict) -> list[dict]:
    """Fan bo'limlari: [{kod, nom}] (tashqi bo'limlarsiz)."""
    return [{"kod": s["kod"], "nom": s["nom"], "savollar": s.get("savollar") or 0}
            for s in catalog["bolimlar"] if not s.get("tashqi")]


def lesson_leaf(topic: dict, lesson: dict) -> str:
    return lesson.get("barg") or topic["barglar"][0]


# --- savolni darsga moslash ---------------------------------------------------------------------------------------------

_APOS = str.maketrans({"‘": "'", "’": "'", "ʻ": "'", "ʼ": "'", "`": "'"})
# Sanoq sistemasi indeksi (2F₁₆) — so'z bilan: savolda indeks, dars nomida «o'n oltilik»
_BASES = (("₁₆", " o'n oltilik "), ("₁₀", " o'nlik "), ("₈", " sakkizlik "), ("₂", " ikkilik "))
_NOISE = {"quyida", "qaysi", "nechag", "aniqla", "yozing", "toping", "berilg", "sonini", "soni"}


def _stems(text: str) -> set[str]:
    for sub, word in _BASES:
        text = text.replace(sub, word)
    words = re.findall(r"[a-z0-9']{3,}", text.translate(_APOS).lower())
    return {w.replace("'", "")[:6] for w in words} - _NOISE


def best_lesson(question: Question, lessons: list[dict]) -> dict:
    """Savol matni va ma'lumotlari bilan umumiy so'z o'zaklari eng ko'p dars: dars nomidagi moslik ikki baravar
    og'irroq; teng bo'lsa — oldingi (soddaroq) dars."""
    q = _stems(question.text + " " + json.dumps(question.data or {}, ensure_ascii=False))

    def score(l):
        name = _stems(l["nom"])
        return 2 * len(q & name) + len(q & (_stems(l["mazmun"]) - name)), -lessons.index(l)
    return max(lessons, key=score)


# --- yuklash ------------------------------------------------------------------------------------------------------------

def sync(course: Course, catalog: dict, lessons: dict) -> dict:
    """Bo'lim, bosh mavzu va darslarni kod bo'yicha yaratadi yoki nomi, tartibi va vaznini yangilaydi; generatorlarni
    darslarga, mavzu bog'liqliklarini `topic_prerequisites`ga yozadi. Commit qilmaydi."""
    made = {"sections": 0, "topics": 0, "subtopics": 0}

    # Ekspert o'zgartirgan mavzu va dars nomlari (09.12, expert.rename) — katalogdan bosib ketilmaydi
    from ..models import AuditLog
    renamed = set(db.session.execute(select(AuditLog.entity, AuditLog.entity_id).where(AuditLog.action == "title_edit")).all())
    # Ekspert tuzilmasi (19.12, services/structure): o'chirilgani qayta yaratilmaydi, tartibi va joyi bosib ketilmaydi
    from . import structure
    gone, ordered, moved = structure.marks(structure.DELETE), structure.marks(structure.ORDER), structure.marks(structure.PARENT)
    parent_of = {"sections": ("courses", lambda f: structure.ALL_SECTIONS), "topics": ("sections", lambda f: f["_parent"]),
                 "subtopics": ("topics", lambda f: f["_parent"])}

    def upsert(model, code, **fields):
        table = model.__tablename__
        ptable, pcode = parent_of[table]
        parent = pcode(fields)
        fields.pop("_parent", None)
        obj = db.session.scalar(select(model).where(model.code == code))
        if obj is not None and (table, code) in renamed:
            fields.pop("title", None)
        if obj is not None and (ptable, parent) in ordered:
            fields.pop("position", None)
        if obj is not None and (table, code) in moved:
            fields.pop("section_id", None), fields.pop("topic_id", None), fields.pop("position", None)
        if obj is None:
            obj = model(code=code, **fields)
            db.session.add(obj)
            made[model.__tablename__] += 1
        else:
            for k, v in fields.items():
                if k != "is_published":            # nashr holatini ekspert boshqaradi
                    setattr(obj, k, v)
        db.session.flush()
        return obj

    topics = lessons["mavzular"]
    names = {s["kod"]: s["nom"] for s in sections(catalog)}
    quota = {s["kod"]: s["savollar"] for s in sections(catalog)}
    # Bo'limlar spetsifikatsiya tartibida (I → XII; foydalanuvchi talabi 09.12 — avval o'qish bosqichi tartibida edi).
    # Mavzu oldinidan keladigan mavzu («oldin») hech qachon keyingi bo'limda emas, shuning uchun tartib ziddiyatsiz.
    order = sorted({t["bolim"] for t in topics}, key=lambda c: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", str(c)) if x])
    order = [c for c in order if ("sections", c) not in gone]
    sec = {code: upsert(Section, code, course_id=course.id, title=names[code], position=i,
                         quota=quota[code]) for i, code in enumerate(order)}
    topics = [t for t in topics if t["bolim"] in sec and ("topics", t["kod"]) not in gone]

    gens: dict[str, list[str]] = {}
    for g, code in GENERATOR_LESSON.items():
        gens.setdefault(code, []).append(g)
    by_code: dict[str, Topic] = {}
    pos: dict[str, int] = {}
    for t in topics:
        pos[t["bolim"]] = pos.get(t["bolim"], -1) + 1
        topic = upsert(Topic, t["kod"], section_id=sec[t["bolim"]].id, title=t["nom"], position=pos[t["bolim"]],
                       is_published=True, _parent=t["bolim"])
        by_code[t["kod"]] = topic
        for i, l in enumerate(t["darslar"]):
            if ("subtopics", l["kod"]) in gone:
                continue
            sub = upsert(Subtopic, l["kod"], topic_id=topic.id, title=l["nom"], position=i, _parent=t["kod"],
                         weight=0 if l["daraja"] >= OPTIONAL_LEVEL else 1,
                         relevance=round(100 * float(l.get("dolzarblik") or 0)))
            want = [g for g in gens.get(l["kod"], []) if g not in sub.generators]
            if want:
                sub.generators = sub.generators + want
        konspekt = db.session.scalar(select(Subtopic).where(Subtopic.code == t["kod"] + ".K"))
        if konspekt is not None and konspekt.topic_id == topic.id:   # mavzu konspekti — doim darslardan keyin
            konspekt.position = 1 + (db.session.scalar(select(func.max(Subtopic.position)).where(
                Subtopic.topic_id == topic.id, Subtopic.id != konspekt.id)) or 0)
    for t in topics:
        for p in t["oldin"]:
            if p not in by_code:                   # ekspert o'chirgan mavzu
                continue
            key = (by_code[t["kod"]].id, by_code[p].id)
            if db.session.get(TopicPrerequisite, key) is None:
                db.session.add(TopicPrerequisite(topic_id=key[0], prerequisite_id=key[1]))
    db.session.flush()
    return made


EXPERT_RE = r"(^|\.)E\d+$"          # ekspert panelda yaratgan bo'lim/mavzu/dars (18.12): katalog qayta yuklansa qoladi


def expert_code(code: str | None) -> bool:
    return bool(code and re.search(EXPERT_RE, code))


def replace_old(lessons: dict) -> dict:
    """Katalogda yo'q kichik mavzu, mavzu va bo'limlarni o'chiradi; savollar va urinishlar darsga ko'chadi. Dars
    bloklari, mavzu progressi va eslatmalar eski mavzu bilan o'chadi (darslar mazmuni katalogdan qayta yoziladi).
    Commit qilmaydi."""
    from . import structure
    gone = structure.deleted_codes("subtopics")              # ekspert o'chirgan dars (19.12) — savol unga ko'chmaydi
    by_leaf: dict[str, list[dict]] = {}
    for t in lessons["mavzular"]:
        for l in t["darslar"]:
            if l["kod"] not in gone:
                by_leaf.setdefault(lesson_leaf(t, l), []).append(l)
    lesson_codes = {l["kod"] for ls in by_leaf.values() for l in ls}
    topic_codes = {t["kod"] for t in lessons["mavzular"]}
    section_codes = {t["bolim"] for t in lessons["mavzular"]}
    subs = {s.code: s for s in db.session.scalars(select(Subtopic).where(Subtopic.code.in_(lesson_codes)))}

    # Mavzu konspekti («<mavzu>.K», ekspert AI qoralamasidan qo'shgan) — mavzusi katalogda bo'lsa qoladi
    # Ekspert qo'shgan dars («<mavzu>.E<n>», 09.12, attestatsiyadagi yangi savollar uchun) — mavzusi bo'lsa qoladi
    old = [s for s in db.session.scalars(select(Subtopic)) if s.code not in lesson_codes
           and not (s.code and s.code.endswith(".K") and s.code[:-2] in topic_codes)
           and not expert_code(s.code)]
    leaf_of = {s.id: (s.code if s.code in by_leaf else MANUAL_TO_LEAF.get(s.title)) for s in old}
    konspekt = {s.id for s in old if s.code and s.code.endswith(".K")}     # savolsiz: mavzusi bilan o'chadi
    old = [s for s in old if s.id not in konspekt or leaf_of[s.id] in by_leaf]
    missing = [s.code or s.title for s in old if leaf_of[s.id] not in by_leaf]
    if missing:
        raise CatalogError("katalogda mos barg topilmadi: " + ", ".join(missing))

    moved = {"questions": 0, "generators": 0}
    for s in old:
        candidates = by_leaf[leaf_of[s.id]]
        for q in db.session.scalars(select(Question).where(Question.subtopic_id == s.id)):
            q.subtopic_id = subs[best_lesson(q, candidates)["kod"]].id
            moved["questions"] += 1
        # GENERATOR_LESSON da yo'q generator yo'qolmasin — bargning birinchi qo'llash darsiga
        extra = [g for g in s.generators if g not in GENERATOR_LESSON]
        if extra:
            target = subs[next((l for l in candidates if l["daraja"] == 2), candidates[0])["kod"]]
            target.generators = target.generators + [g for g in extra if g not in target.generators]
            moved["generators"] += len(extra)
        first = subs[candidates[0]["kod"]]
        db.session.execute(update(TestAttempt).where(TestAttempt.subtopic_id == s.id)
                           .values(subtopic_id=first.id, topic_id=first.topic_id))
    db.session.flush()
    gone = {"subtopics": db.session.execute(delete(Subtopic).where(Subtopic.id.in_([s.id for s in old]))).rowcount
            if old else 0}
    old_topics = [t.id for t in db.session.scalars(select(Topic)) if t.code not in topic_codes and not expert_code(t.code)]
    if old_topics:
        db.session.execute(update(TestAttempt).where(TestAttempt.topic_id.in_(old_topics)).values(topic_id=None))
    gone["topics"] = db.session.execute(delete(Topic).where(Topic.id.in_(old_topics))).rowcount if old_topics else 0
    gone["sections"] = db.session.execute(
        delete(Section).where(Section.code.is_(None) | (Section.code.not_in(section_codes) & Section.code.op("!~")(EXPERT_RE)))).rowcount
    return moved | {"deleted": gone}

"""Ekspert panelida kurs tuzilmasi (19.12): bo'lim, mavzu va darsni o'chirish, tartibini o'zgartirish va ko'chirish.

Katalog (`flask katalog-yuklash`) qayta yuklansa ham ekspert qarori saqlanadi — nomlar kabi (`title_edit`), audit
jurnalidagi yozuv orqali (alohida jadval kerak emas):
  - `struct_delete` (entity = jadval, entity_id = kod) — katalog bu kodni qayta yaratmaydi, `oqim-yuklash` o'tkazib yuboradi;
  - `order_edit` (entity = ota jadval, entity_id = ota kodi, bo'limlar uchun «courses», «all») — bolalar tartibi ekspertniki;
  - `parent_edit` (entity = jadval, entity_id = kod) — katalog mavzuni/darsni eski joyiga qaytarmaydi.

O'chirish qoidalari: bo'lim — faqat mavzusiz, mavzu — faqat darssiz. Savolli dars o'chirilsa, savollari (arxivdagilari
ham), masala turlari va test urinishlari tanlangan darsga ko'chadi — o'qituvchilar natijasi yo'qolmaydi; dars holatlari
va bloklari dars bilan o'chadi. Hech biri commit qilmaydi.
"""
from __future__ import annotations

from sqlalchemy import func, select, update
from sqlalchemy.dialects.postgresql import array

from ..extensions import db
from ..models import AuditLog, ProblemType, Question, Section, Subtopic, TestAttempt, Topic, UserTopicProgress
from . import progress

DELETE, ORDER, PARENT = "struct_delete", "order_edit", "parent_edit"
ALL_SECTIONS = "all"
KONSPEKT = ".K"


class StructureError(ValueError):
    """Kod: has_topics | has_lessons | need_target | self_target | konspekt (matni — views/expert.STRUCT_ERRORS)."""


def _log(actor_id: int, action: str, entity: str, entity_id: str, data: dict | None = None) -> None:
    db.session.add(AuditLog(actor_id=actor_id, action=action, entity=entity, entity_id=entity_id, data=data or {}))


def marks(action: str) -> set[tuple[str, str]]:
    return set(db.session.execute(select(AuditLog.entity, AuditLog.entity_id).where(AuditLog.action == action)).all())


def deleted_codes(table: str) -> set[str]:
    return {code for entity, code in marks(DELETE) if entity == table}


def lesson_ids() -> tuple[dict[str, int], set[str]]:
    """Fayldan yuklovchilar uchun: dars kodi → id; ekspert o'chirgan dars kodi savollari ko'chgan darsga olib boradi.
    → (xarita, ko'chadigan joyi yo'q o'chirilgan kodlar — shu darsning savollari o'tkazib yuboriladi)."""
    ids = dict(db.session.execute(select(Subtopic.code, Subtopic.id).where(Subtopic.code.is_not(None))).all())
    target = {e_id: (data or {}).get("target") for e_id, data in db.session.execute(
        select(AuditLog.entity_id, AuditLog.data).where(AuditLog.action == DELETE, AuditLog.entity == "subtopics")).all()}
    skip = set()
    for code in target:
        cur, hops = code, 0
        while cur not in ids and target.get(cur) and hops < 20:
            cur, hops = target[cur], hops + 1
        if cur in ids and code not in ids:
            ids[code] = ids[cur]
        elif code not in ids:
            skip.add(code)
    return ids, skip


def _key(obj) -> str:
    return obj.code or str(obj.id)


# --- o'chirish -----------------------------------------------------------------------------------------------------------

def delete_section(sec: Section, actor_id: int) -> None:
    if db.session.scalar(select(func.count()).select_from(Topic).where(Topic.section_id == sec.id)):
        raise StructureError("has_topics")
    _log(actor_id, DELETE, "sections", _key(sec), {"title": sec.title})
    db.session.delete(sec)
    db.session.flush()


def delete_topic(topic: Topic, actor_id: int) -> None:
    if db.session.scalar(select(func.count()).select_from(Subtopic).where(Subtopic.topic_id == topic.id)):
        raise StructureError("has_lessons")
    db.session.execute(update(TestAttempt).where(TestAttempt.topic_id == topic.id).values(topic_id=None))
    _log(actor_id, DELETE, "topics", _key(topic), {"title": topic.title})
    db.session.delete(topic)
    db.session.flush()


def lesson_load(sub: Subtopic) -> int:
    """Darsdagi savollar soni (arxivdagilari ham) — o'chirishda ko'chiriladigan dars kerakmi."""
    return db.session.scalar(select(func.count()).select_from(Question).where(Question.subtopic_id == sub.id)) or 0


def delete_lesson(sub: Subtopic, actor_id: int, target: Subtopic | None = None) -> dict:
    """→ {"questions", "types"} — ko'chirilganlar soni."""
    moved = {"questions": 0, "types": 0}
    if target is not None and target.id == sub.id:
        raise StructureError("self_target")
    if lesson_load(sub):
        if target is None:
            raise StructureError("need_target")
        pos = (db.session.scalar(select(func.max(ProblemType.position)).where(ProblemType.subtopic_id == target.id)) or -1) + 1
        for pt in db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == sub.id)
                                     .order_by(ProblemType.position, ProblemType.id)):
            # Ko'chgan tur endi panelniki: maqsad darsning oqim fayli uni o'z turi deb bosib ketmasin
            pt.subtopic_id, pt.position, pt.origin = target.id, pos, "baza"
            pos += 1
            moved["types"] += 1
        moved["questions"] = db.session.execute(update(Question).where(Question.subtopic_id == sub.id)
                                                .values(subtopic_id=target.id)).rowcount
        db.session.execute(update(TestAttempt).where(TestAttempt.subtopic_id == sub.id)
                           .values(subtopic_id=target.id, topic_id=target.topic_id))
    else:
        db.session.execute(update(TestAttempt).where(TestAttempt.subtopic_id == sub.id).values(subtopic_id=None))
    _forget_lesson(sub.id, sub.topic_id)
    _log(actor_id, DELETE, "subtopics", _key(sub), {"title": sub.title, "target": target.code if target else None} | moved)
    db.session.delete(sub)
    db.session.flush()
    return moved


def _forget_lesson(sid: int, topic_id: int, keep_done_in: int | None = None) -> None:
    """Mavzu progressidagi shu dars belgilari («dars:», «qayta:», «mtq:») olinadi; `keep_done_in` — «o'tilgan» belgisi
    yangi mavzuga ko'chadi (dars ko'chirilganda o'qituvchi uni qaytadan o'tmasin)."""
    own = {f"{progress.LESSON_FLAG}{sid}", f"{progress.REDO_FLAG}{sid}", f"{progress.RETEST_FLAG}{sid}"}
    rows = db.session.scalars(select(UserTopicProgress).where(UserTopicProgress.topic_id == topic_id,
                                                              UserTopicProgress.flags.has_any(array(sorted(own))))).all()
    for p in rows:
        done = f"{progress.LESSON_FLAG}{sid}" in (p.flags or [])
        p.flags = [f for f in p.flags if f not in own]
        if keep_done_in is not None and done:
            q = progress._row(p.user_id, keep_done_in)
            q.flags = sorted({*(q.flags or []), f"{progress.LESSON_FLAG}{sid}"})


# --- tartib --------------------------------------------------------------------------------------------------------------

def _siblings(obj) -> tuple[list, str, str]:
    """→ (tartibdagi qo'shnilar, ota jadvali, ota kodi). Mavzu konspekti («.K») doim oxirida — tartibga kirmaydi."""
    if isinstance(obj, Section):
        rows = db.session.scalars(select(Section).order_by(Section.position, Section.id)).all()
        return rows, "courses", ALL_SECTIONS
    if isinstance(obj, Topic):
        parent = db.session.get(Section, obj.section_id)
        rows = db.session.scalars(select(Topic).where(Topic.section_id == obj.section_id).order_by(Topic.position, Topic.id)).all()
        return rows, "sections", _key(parent)
    parent = db.session.get(Topic, obj.topic_id)
    rows = db.session.scalars(select(Subtopic).where(Subtopic.topic_id == obj.topic_id)
                              .order_by(Subtopic.position, Subtopic.id)).all()
    return rows, "topics", _key(parent)


def _renumber(rows: list) -> None:
    plain = [r for r in rows if not (isinstance(r, Subtopic) and (r.code or "").endswith(KONSPEKT))]
    for i, r in enumerate(plain + [r for r in rows if r not in plain]):
        r.position = i


def move(obj, step: int, actor_id: int) -> bool:
    """Bir pog'ona yuqoriga (−1) yoki pastga (+1). Chetda bo'lsa — False."""
    rows, table, code = _siblings(obj)
    plain = [r for r in rows if not (isinstance(r, Subtopic) and (r.code or "").endswith(KONSPEKT))]
    if obj not in plain:
        return False
    i = plain.index(obj)
    j = i + (1 if step > 0 else -1)
    if not 0 <= j < len(plain):
        return False
    plain[i], plain[j] = plain[j], plain[i]
    _renumber(plain + [r for r in rows if r not in plain])
    _mark_order(actor_id, table, code)
    db.session.flush()
    return True


def _mark_order(actor_id: int, table: str, code: str) -> None:
    """Ota ichidagi tartib ekspertniki — katalog bolalar tartibini bosib ketmaydi (ko'chirilgan ham joyida qoladi)."""
    if (table, code) not in marks(ORDER):
        _log(actor_id, ORDER, table, code)


# --- ko'chirish ----------------------------------------------------------------------------------------------------------

def reparent_topic(topic: Topic, sec: Section, actor_id: int) -> None:
    if topic.section_id == sec.id:
        return
    topic.section_id = sec.id
    topic.position = (db.session.scalar(select(func.max(Topic.position)).where(Topic.section_id == sec.id, Topic.id != topic.id)) or 0) + 1
    _log(actor_id, PARENT, "topics", _key(topic), {"section": _key(sec)})
    _mark_order(actor_id, "sections", _key(sec))
    db.session.flush()


def reparent_lesson(sub: Subtopic, topic: Topic, actor_id: int) -> None:
    if sub.topic_id == topic.id:
        return
    if (sub.code or "").endswith(KONSPEKT):
        raise StructureError("konspekt")
    old = sub.topic_id
    _forget_lesson(sub.id, old, keep_done_in=topic.id)
    sub.topic_id = topic.id
    rows = db.session.scalars(select(Subtopic).where(Subtopic.topic_id == topic.id, Subtopic.id != sub.id)
                              .order_by(Subtopic.position, Subtopic.id)).all()
    _renumber(rows + [sub])
    db.session.execute(update(TestAttempt).where(TestAttempt.subtopic_id == sub.id).values(topic_id=topic.id))
    _log(actor_id, PARENT, "subtopics", _key(sub), {"topic": _key(topic)})
    _mark_order(actor_id, "topics", _key(topic))
    db.session.flush()

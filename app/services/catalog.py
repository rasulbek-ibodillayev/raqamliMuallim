"""Kontent katalogi: bo'limlar, mavzular, kichik mavzular va dars bloklari — foydalanuvchi progressi bilan.

Ko'rinishlar shablonlarga oddiy dict'lar beradi (ORM obyektlari emas): shablon bazaga qo'shimcha so'rov yubormaydi.
"""
from sqlalchemy import func, or_, select, true

from ..extensions import db
from ..models import (AttemptItem, ContentBlock, ErrorItem, ProblemType, Question, Section, Subtopic, TestAttempt, Topic,
                      UserTopicProgress)
from .archive import rows as rows_of
from .archive import scan
from .timefmt import when
from . import seen

SOLID_MIN = 90
PASS_PCT = 70   # kichik mavzu «tayyor» chegarasi (mavzu ochilish chegarasi bilan bir xil, TZ 7)


def topic_titles() -> list[dict]:
    """Barcha nashr qilingan mavzular, bo'lim tartibida: [{"id", "name", "section"}]. Qidiruv va eslatmalar uchun."""
    rows = db.session.execute(
        select(Topic.id, Topic.title, Section.title)
        .join(Section, Topic.section_id == Section.id)
        .where(Topic.is_published.is_(True))
        .order_by(Section.position, Section.id, Topic.position, Topic.id)
    ).all()
    return [{"id": tid, "name": name, "section": sec} for tid, name, sec in rows]


def lessons_by_topic(topic_id: int | None = None) -> dict[int, list[dict]]:
    """{mavzu: [{"id", "name", "has_blocks", "testable"}]} — mavzuning darslari tartib bilan.

    Katalog mavzusida (darslari kodli) har kichik mavzu — dars: bloki yoki savoli bo'lsa ko'rsatiladi. Ekspert darslarni
    birma-bir to'ldirganda savoli bor, hali bloksiz darslar ham qoladi — aks holda mavzu rejadan tushib qolardi
    (2026-12-04). Qo'lda yaratilgan mavzuda: dars — bloklari bor kichik mavzu (qolganlari savol hovuzi), bloklar umuman
    bo'lmasa — savollari borlar. Mavzu konspekti («.K») — dars emas.
    testable — tasdiqlangan yoki AI zahirasida savoli bor (dars testini topshirish mumkin)."""
    blocks = select(ContentBlock.id).where(ContentBlock.subtopic_id == Subtopic.id, ContentBlock.is_active.is_(True),
                                           ContentBlock.kind.not_in(("example", "quiz"))).exists()
    asks = select(Question.id).where(Question.subtopic_id == Subtopic.id,
                                     or_(Question.status == "approved", seen.ai_reserve())).exists()
    q = (select(Subtopic.topic_id, Subtopic.id, Subtopic.title, Subtopic.code, blocks, asks)
         .where(func.coalesce(Subtopic.code, "").not_like("%.K")).order_by(Subtopic.position, Subtopic.id))
    if topic_id is not None:
        q = q.where(Subtopic.topic_id == topic_id)
    subs: dict[int, list[dict]] = {}
    coded: set[int] = set()
    for tid, sid, name, code, b, a in db.session.execute(q):
        subs.setdefault(tid, []).append({"id": sid, "name": name, "has_blocks": b, "testable": a})
        if code:
            coded.add(tid)
    return {tid: ([x for x in xs if x["has_blocks"] or x["testable"]] if tid in coded else
                  ([x for x in xs if x["has_blocks"]] or [x for x in xs if x["testable"]])) for tid, xs in subs.items()}


def diagnostic_estimate() -> tuple[int, int]:
    """(savoli bor mavzular soni, diagnostika daqiqasi): har mavzuga ko'pi bilan 3 savol (oson → o'rta → qiyin),
    savolga ~1 daqiqa; odatda hamma mavzu 3-bosqichga yetmaydi — taxmin 2 daqiqa × mavzu."""
    published = set(db.session.scalars(select(Topic.id).where(Topic.is_published.is_(True))))
    n = sum(1 for tid, xs in lessons_by_topic().items() if tid in published and any(x["testable"] for x in xs))
    return n, 2 * n


def error_items(user_id: int, limit: int = 50) -> tuple[list[dict], int]:
    """Tuzatilmagan xatolar, yangisi birinchi: ([{"q", "section", "rep", "rid", "sid", "topic_id", "has_lesson"}], jami soni).
    sid/topic_id — savol tegishli dars (kichik mavzu): «Xatolar analitikasi»dan shu darsga o'tiladi."""
    total = db.session.scalar(select(func.count()).select_from(ErrorItem).where(ErrorItem.user_id == user_id))
    # «Qayta xato»: savol takrorlanmaydi, shuning uchun shu kichik mavzuda nechta testda xato qilingani sanaladi
    times = (select(ErrorItem.subtopic_id, func.count(ErrorItem.last_attempt_id.distinct()).label("n"))
             .where(ErrorItem.user_id == user_id).group_by(ErrorItem.subtopic_id).subquery())
    rows = db.session.execute(
        select(Question.text, Subtopic.title, Topic.title, func.greatest(times.c.n, 1), ErrorItem.last_wrong_at,
               ErrorItem.last_attempt_id, Subtopic.id, Topic.id,
               select(ContentBlock.id).where(ContentBlock.subtopic_id == Subtopic.id, ContentBlock.is_active.is_(True)).exists())
        .join(times, times.c.subtopic_id == ErrorItem.subtopic_id)
        .join(Question, Question.id == ErrorItem.question_id).join(Subtopic, Subtopic.id == ErrorItem.subtopic_id)
        .join(Topic, Topic.id == Subtopic.topic_id)
        .where(ErrorItem.user_id == user_id)
        .order_by(ErrorItem.last_wrong_at.desc(), ErrorItem.question_id.desc()).limit(limit)).all()
    return [{"q": text, "section": f"{top} · {sub}", "rep": n > 1, "when": when(at_), "wrong": n, "rid": rid,
             "sid": sid, "topic_id": tid, "has_lesson": blocks}
            for text, sub, top, n, at_, rid, sid, tid, blocks in rows], total


def lesson_scores(user_id: int, topic_id: int) -> dict[int, int]:
    """{kichik mavzu: dars testining eng yaxshi foizi}. Keyingi dars shunga qarab ochiladi; qayta o'zlashtirib
    ≥ 90% qilinsa, dars tavsiya ro'yxatidan chiqadi."""
    rows = db.session.execute(
        select(TestAttempt.subtopic_id, func.max(TestAttempt.score_pct))
        .where(TestAttempt.user_id == user_id, TestAttempt.topic_id == topic_id, TestAttempt.kind == "lesson",
               TestAttempt.status == "submitted", TestAttempt.subtopic_id.is_not(None))
        .group_by(TestAttempt.subtopic_id)).all()
    return {sid: int(pct) for sid, pct in rows}


def lesson_result_ids(user_id: int, topic_id: int) -> dict[int, int]:
    """{kichik mavzu: eng yaxshi dars testi urinishining id'si} — dars sahifasidagi natija havolasi uchun."""
    rows = db.session.execute(
        select(TestAttempt.subtopic_id, TestAttempt.id)
        .where(TestAttempt.user_id == user_id, TestAttempt.topic_id == topic_id, TestAttempt.kind == "lesson",
               TestAttempt.status == "submitted", TestAttempt.subtopic_id.is_not(None))
        .distinct(TestAttempt.subtopic_id)
        .order_by(TestAttempt.subtopic_id, TestAttempt.score_pct.desc(), TestAttempt.id.desc())).all()
    return dict(tuple(r) for r in rows)


def recommended_lessons(user_id: int) -> list[dict]:
    """Tavsiya bilan (70–89%) o'tilgan darslar — bosh sahifa va «Xatolar analitikasi»da:
    - dars testining eng yaxshi natijasi 70–89%;
    - bosqichli testda mavzusi 70–89% bilan o'tgan, o'zi 90% ga yetmagan darslar (ixtiyoriy testdan tashqari —
      u o'quv rejaga ta'sir qilmaydi).
    Keyin dars testi ≥ 90% topshirilsa, dars ro'yxatdan chiqadi. Yangisi birinchi."""
    rows = db.session.execute(
        select(TestAttempt.id, TestAttempt.kind, TestAttempt.subtopic_id, TestAttempt.score_pct, TestAttempt.finished_at,
               TestAttempt.settings_snapshot["recommended"])
        .where(TestAttempt.user_id == user_id, TestAttempt.status == "submitted", TestAttempt.kind != "optional")
        .order_by(TestAttempt.finished_at, TestAttempt.id)).all()
    found: dict[int, dict] = {}
    best: dict[int, float] = {}
    for aid, kind, sid, pct, at_, rec in rows:
        if kind == "lesson" and sid:
            if pct >= SOLID_MIN:
                found.pop(sid, None)
            elif pct >= PASS_PCT and pct >= best.get(sid, 0):
                found[sid] = {"pct": int(pct), "rid": aid, "at": at_}
            best[sid] = max(best.get(sid, 0), pct)
        for s, p in (rec or {}).items():
            found[int(s)] = {"pct": p, "rid": aid, "at": at_}
    if not found:
        return []
    info = db.session.execute(
        select(Subtopic.id, Subtopic.title, Topic.id, Topic.title, select(ContentBlock.id).where(
            ContentBlock.subtopic_id == Subtopic.id, ContentBlock.is_active.is_(True)).exists())
        .join(Topic, Topic.id == Subtopic.topic_id).where(Subtopic.id.in_(found), Topic.is_published.is_(True))).all()
    out = [{**found[sid], "sid": sid, "lesson": name, "topic_id": tid, "topic": topic, "has_lesson": blocks,
            "when": when(found[sid]["at"])} for sid, name, tid, topic, blocks in info]
    return sorted(out, key=lambda r: r["at"], reverse=True)


def subtopic_scores(user_id: int, topic_id: int) -> dict[int, int]:
    """Foydalanuvchining shu mavzu kichik mavzularidagi o'rtacha bali (0–100): yakunlangan testlar bo'yicha,
    ixtiyoriy testlarsiz (ular o'zlashtirish foiziga ta'sir qilmaydi)."""
    mine = (TestAttempt.user_id == user_id, TestAttempt.status == "submitted", TestAttempt.kind != "optional")
    acc = {sid: [int(total), n] for sid, total, n in db.session.execute(
        select(Question.subtopic_id, func.sum(AttemptItem.score), func.count())
        .join(AttemptItem, AttemptItem.question_id == Question.id)
        .join(TestAttempt, TestAttempt.id == AttemptItem.attempt_id)
        .join(Subtopic, Subtopic.id == Question.subtopic_id)
        .where(*mine, Subtopic.topic_id == topic_id, AttemptItem.score.is_not(None))
        .group_by(Question.subtopic_id))}
    old = db.session.scalars(select(TestAttempt.items_archive).where(*mine, TestAttempt.items_archive.is_not(None),
                                                                     func.coalesce(TestAttempt.topic_id, topic_id) == topic_id)).all()
    if old:
        sub_of = dict(db.session.execute(select(Question.id, Question.subtopic_id).join(Subtopic)
                                         .where(Subtopic.topic_id == topic_id)).all())
        for qid, _ver, _sec, score, _v in (x for blob in old for x in scan(blob)):
            if score is not None and qid in sub_of:
                s = acc.setdefault(sub_of[qid], [0, 0])
                s[0] += score
                s[1] += 1
    return {sid: round(total / n) for sid, (total, n) in acc.items()}


def optional_topics(user_id: int) -> list[dict]:
    """Ixtiyoriy test uchun mavzular: tasdiqlangan savollari bor, nashr qilingan va o'zlashtirilgan (test_builder.OPTIONAL)."""
    rows = db.session.execute(
        select(Topic.id, Topic.title, func.count(Question.id), func.coalesce(UserTopicProgress.status, "none"))
        .join(Section, Section.id == Topic.section_id)
        .join(Subtopic, Subtopic.topic_id == Topic.id).join(Question, Question.subtopic_id == Subtopic.id)
        .outerjoin(UserTopicProgress, (UserTopicProgress.topic_id == Topic.id) & (UserTopicProgress.user_id == user_id))
        .where(Topic.is_published.is_(True), Question.status == "approved", Subtopic.weight > 0,
               UserTopicProgress.status.in_(("done", "solid")))
        .group_by(Topic.id, Section.id, UserTopicProgress.status)
        .order_by(Section.position, Section.id, Topic.position, Topic.id)).all()
    return [{"id": tid, "name": name, "n": n, "status": st, "on": True} for tid, name, n, st in rows]


def attempt_by_section(a: TestAttempt) -> list[dict]:
    """Urinish natijasi bo'limlar bo'yicha: [{"name", "pct", "topics", "known"}] (known — ≥ 90% chiqqan mavzular)."""
    from .attempts import dropped
    gone = dropped(a)
    items = [i for i in rows_of(a) if i.position not in gone]
    where = {qid: (sid, name, tid) for qid, sid, name, tid in db.session.execute(
        select(Question.id, Section.id, Section.title, Topic.id).join(Subtopic, Subtopic.id == Question.subtopic_id)
        .join(Topic, Topic.id == Subtopic.topic_id).join(Section, Section.id == Topic.section_id)
        .where(Question.id.in_([i.question_id for i in items]))
        .order_by(Section.position, Section.id, Topic.position))}
    score = {i.question_id: i.score or 0 for i in items}
    topics: dict[tuple, list[int]] = {}
    for qid, at_ in where.items():                                  # bo'lim va mavzu tartibida
        topics.setdefault(at_, []).append(score[qid])
    out: dict[int, dict] = {}
    for (sid, name, _tid), scores in topics.items():
        s = out.setdefault(sid, {"name": name, "sum": 0, "n": 0, "topics": 0, "known": 0})
        s["sum"] += sum(scores)
        s["n"] += len(scores)
        s["topics"] += 1
        s["known"] += sum(scores) / len(scores) >= SOLID_MIN
    return [{"name": s["name"], "pct": round(s["sum"] / s["n"]), "topics": s["topics"], "known": s["known"]}
            for s in out.values()]


def diagnostic_topics(a: TestAttempt) -> list[dict]:
    """Diagnostika hisoboti mavzular bo'yicha (bo'lim va mavzu tartibida): [{"section", "name", "level", "planned",
    "solid", "skipped"}]; skipped — rejadan chiqarilgan darslar soni (to'g'ri javob berilgan, mavzu o'tmagan)."""
    from .attempts import diagnostic_levels
    levels = diagnostic_levels(a)
    if not levels:
        return []
    rows = db.session.execute(select(Topic.id, Topic.title, Section.title).join(Section, Section.id == Topic.section_id)
                              .where(Topic.id.in_(list(levels))).order_by(Section.position, Section.id, Topic.position, Topic.id))
    return [{"section": sec, "name": name, "level": levels[tid]["level"], "planned": levels[tid]["planned"],
             "solid": levels[tid]["solid"], "skipped": 0 if levels[tid]["solid"] else len(levels[tid]["ok_lessons"])}
            for tid, name, sec in rows]


def topic_view(topic_id: int, user_id: int) -> dict | None:
    """Mavzu sahifasi uchun: nomi, bo'limi, holati, eng yaxshi natija, kichik mavzular (foizi bilan) va eng zaif qism."""
    row = db.session.execute(
        select(Topic, Section.title).join(Section, Topic.section_id == Section.id)
        .where(Topic.id == topic_id, Topic.is_published.is_(True))
    ).first()
    if row is None:
        return None
    topic, section = row
    progress = db.session.get(UserTopicProgress, (user_id, topic_id))
    scores = subtopic_scores(user_id, topic_id)
    subs = db.session.execute(select(Subtopic.id, Subtopic.title).where(       # mavzu konspekti — natijasiz, sanalmaydi
        Subtopic.topic_id == topic_id, Subtopic.code.is_distinct_from(f"{topic.code}.K") if topic.code else true())
        .order_by(Subtopic.position, Subtopic.id)).all()
    subtopics = [{"id": sid, "name": title, "pct": scores.get(sid)} for sid, title in subs]
    scored = [s for s in subtopics if s["pct"] is not None]
    weak = min((s for s in scored if s["pct"] < PASS_PCT), key=lambda s: s["pct"], default=None)
    return {
        "id": topic.id, "name": topic.title, "section": section,
        "status": progress.status if progress else "none",
        "best_pct": round(progress.best_pct) if progress and progress.best_pct is not None else None,
        "lesson_pct": progress.lesson_pct if progress else 0,
        "subtopics": subtopics, "scored": len(scored),
        "ready": sum(1 for s in scored if s["pct"] >= PASS_PCT), "weak": weak,
        "has_blocks": db.session.scalar(select(func.count()).select_from(ContentBlock).join(Subtopic)
                                        .where(Subtopic.topic_id == topic_id, ContentBlock.is_active.is_(True))) > 0,
    }


def lesson_view(topic_id: int) -> dict | None:
    """Dars: mavzu va kichik mavzular, har birida faol bloklar tartib bo'yicha. Bloklarsiz kichik mavzu ko'rsatilmaydi.
    konspekt — mavzu konspekti («<mavzu>.K»): raqamsiz, dars testisiz, darslar soniga kirmaydi."""
    row = db.session.execute(
        select(Topic.id, Topic.title, Section.title).join(Section, Topic.section_id == Section.id)
        .where(Topic.id == topic_id, Topic.is_published.is_(True))
    ).first()
    if row is None:
        return None
    blocks = db.session.execute(
        select(Subtopic.id, Subtopic.title, Subtopic.code, ContentBlock.id, ContentBlock.kind, ContentBlock.data, ContentBlock.audio_text)
        .join(ContentBlock, ContentBlock.subtopic_id == Subtopic.id)
        .where(Subtopic.topic_id == topic_id, ContentBlock.is_active.is_(True), ContentBlock.kind != "example")
        .order_by(Subtopic.position, Subtopic.id, ContentBlock.position, ContentBlock.id)
    ).all()
    # Masala turlari bor darslar (dars oqimi, lesson_flow) — bloksiz bo'lsa ham ko'rsatiladi: nazariya turlarda
    flows = db.session.execute(
        select(Subtopic.id, Subtopic.title, Subtopic.code, Subtopic.position)
        .where(Subtopic.topic_id == topic_id, select(ProblemType.id).where(ProblemType.subtopic_id == Subtopic.id).exists())).all()
    order = {sid: pos for sid, _t, _c, pos in flows}
    parts: dict[int, dict] = {}
    for sid, stitle, code, bid, kind, data, audio in blocks:
        part = parts.setdefault(sid, {"id": sid, "anchor": f"k{sid}", "name": stitle, "blocks": [], "code": code,
                                      "konspekt": bool(code and code.endswith(".K")), "flow": sid in order})
        part["blocks"].append({"id": bid, "kind": kind, "data": data or {}, "audio_text": audio})
    for sid, stitle, code, _pos in flows:
        parts.setdefault(sid, {"id": sid, "anchor": f"k{sid}", "name": stitle, "blocks": [], "code": code, "konspekt": False,
                               "flow": True})
    if flows:
        pos = dict(db.session.execute(select(Subtopic.id, Subtopic.position).where(Subtopic.id.in_(list(parts)))).all())
        ordered = sorted(parts.values(), key=lambda x: (pos.get(x["id"], 0), x["id"]))
    else:
        ordered = list(parts.values())
    return {"id": row[0], "name": row[1], "section": row[2], "parts": ordered}


def relearn_token(user_id: int, topic_id: int) -> str | None:
    """Mavzu «qayta o'zlashtirish»da bo'lsa — shu holatga sabab bo'lgan oxirgi mavzu testi yoki oraliq sinov id'si,
    aks holda None. Darsda rejim har qaytishda bir marta so'raladi (teacher.js): yangi qaytish — yangi belgi (02.12)."""
    p = db.session.get(UserTopicProgress, (user_id, topic_id))
    if p is None or p.status != "relearn":
        return None
    by_items = select(AttemptItem.attempt_id).join(Question, Question.id == AttemptItem.question_id) \
        .join(Subtopic, Subtopic.id == Question.subtopic_id).where(Subtopic.topic_id == topic_id)
    aid = db.session.scalar(
        select(TestAttempt.id).where(
            TestAttempt.user_id == user_id, TestAttempt.status == "submitted",
            ((TestAttempt.kind == "topic") & (TestAttempt.topic_id == topic_id))
            | ((TestAttempt.kind == "interim") & TestAttempt.id.in_(by_items)))
        .order_by(TestAttempt.finished_at.desc()).limit(1))
    return f"r{aid or 0}"


"""Yakunlangan testdan keyin: xatolar ro'yxati (error_items) va mavzu holati (user_topic_progress).

- Xato (ball < 100) — error_items qatori ochiladi. Savol qaytib berilmagani uchun xato shu kichik mavzudagi boshqa savolga
  to'liq to'g'ri javob bilan tuzatiladi: keyingi testlardagi har bir to'g'ri javob bitta (eng eski) xatoni yopadi.
- Ixtiyoriy test o'zlashtirish foiziga ta'sir qilmaydi (xatolar baribir yoziladi).
- Dars testi: mavzu «O'rganilmoqda»ga o'tadi, lesson_pct — ≥ 70% topshirilgan darslar ulushi.
- Mavzu testi: best_pct — eng yaxshi natija; ≥ 90 — o'zlashtirilgan, < 90 — faqat xato qilingan darslar qayta o'zlashtiriladi va
  keyingi mavzu testi faqat shulardan (22.12; ilgari chegara 70 edi).
  Bir marta o'zlashtirilgan mavzu mavzu testini qayta yomon topshirgani uchun pasaymaydi.
- Oraliq sinov: < 70% chiqqan mavzular qayta o'zlashtirishga qaytadi.
- Diagnostika (har mavzudan bosqichda 1 savol): uchala bosqich to'g'ri — mustahkam, "diagnostic" belgisi bilan (rejadan
  chiqariladi). Mavzu o'tmasa, to'g'ri javob berilgan savollar darslari "dars:<id>" belgisi bilan rejadan chiqadi (dars
  o'tilgan hisoblanadi), testlarda esa savollari qoladi; mavzu «O'rganilmoqda» bo'ladi.
"""
from collections import Counter
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from ..extensions import db
from ..models import ErrorItem, QuestionStat, TestAttempt, UserTopicProgress
from . import scoring


def record(a: TestAttempt, snaps: dict) -> None:
    """snaps — {tartib: (nusxa, kichik mavzu, mavzu)}. Commit qilmaydi."""
    _errors(a, snaps)
    _stats(a)
    if a.kind == "diagnostic":                           # reja endi diagnostika natijasidan tuziladi (bo'limlar ochiladi)
        from ..models import User
        user = db.session.get(User, a.user_id)
        if user is not None and user.start_mode in (None, "diag"):
            user.start_mode = "tested"
    if a.kind == "lesson" and a.topic_id:
        _lesson(a)
    elif a.kind == "topic" and a.topic_id:
        p = _row(a.user_id, a.topic_id)
        _topic_result(p, int(a.score_pct))
        if a.score_pct < scoring.pass_min("topic"):   # faqat xato qilingan darslar qayta (dars rejasi 06.12, 22.12)
            _redo_lessons(a, p, snaps)
        else:                                       # mavzu o'zlashtirildi — qayta test belgilari olinadi
            p.flags = [f for f in (p.flags or []) if not str(f).startswith(RETEST_FLAG)]
    elif a.kind == "diagnostic":
        _diagnostic(a)
    elif a.kind == "interim":
        scores: dict[int, list[int]] = {}
        gone = set(a.settings_snapshot.get("dropped", []))
        for i in a.items:
            if i.position not in gone:
                scores.setdefault(snaps[i.position][2], []).append(i.score or 0)
        for tid, sc in scores.items():
            if scoring.percent(sc) < scoring.PASS_MIN:
                _row(a.user_id, tid).status = "relearn"


def upgrade(a: TestAttempt, items: list, snaps: dict, old_pct: float) -> None:
    """Qayta hisoblashdan keyin (recalc.py): mavzu holati faqat yaxshilanadi. Commit qilmaydi."""
    if a.kind == "lesson" and a.topic_id:
        _lesson(a)
    elif a.kind == "topic" and a.topic_id:
        p, pct = _row(a.user_id, a.topic_id), int(a.score_pct)
        p.best_pct = max(p.best_pct or 0, pct)
        if pct >= scoring.pass_min("topic"):
            p.status, p.fail_streak = "solid", 0
            if _latest_topic(a):                         # endi o'tdi — qayta o'zlashtirish belgilari ham olinadi
                p.flags = [f for f in (p.flags or []) if not str(f).startswith((RETEST_FLAG, REDO_FLAG))]
    elif a.kind == "diagnostic":
        _diagnostic(a)
    elif a.kind == "interim":
        gone = set(a.settings_snapshot.get("dropped", []))
        scores: dict[int, list[int]] = {}
        for i in items:
            if i.position not in gone:
                scores.setdefault(snaps[i.position][2], []).append(i.score or 0)
        later = a.kind == "interim" and db.session.scalar(
            select(TestAttempt.id).where(TestAttempt.user_id == a.user_id, TestAttempt.kind == "interim",
                                         TestAttempt.status == "submitted", TestAttempt.finished_at > a.finished_at).limit(1))
        for tid, sc in scores.items():
            pct, p = scoring.percent(sc), db.session.get(UserTopicProgress, (a.user_id, tid))
            if not later and pct >= scoring.PASS_MIN and p is not None \
                    and p.status == "relearn" and (p.best_pct or 0) >= scoring.PASS_MIN:
                p.status = "solid" if p.best_pct >= scoring.SOLID_MIN else "done"


LESSON_FLAG = "dars:"
REDO_FLAG = "qayta:"
RETEST_FLAG = "mtq:"           # 18.12: mavzu testida xato qilingan darslar — keyingi mavzu testi faqat shulardan


def retest(p: UserTopicProgress | None) -> set[int]:
    return {int(f[len(RETEST_FLAG):]) for f in (p.flags if p is not None else None) or []
            if isinstance(f, str) and f.startswith(RETEST_FLAG) and f[len(RETEST_FLAG):].isdigit()}


def redo(p: UserTopicProgress | None) -> set[int]:
    """Mavzu testida xato qilingan, qayta o'zlashtiriladigan darslar (yangi dars testi ≥ 70% bilan yopiladi)."""
    return {int(f[len(REDO_FLAG):]) for f in (p.flags if p is not None else None) or []
            if isinstance(f, str) and f.startswith(REDO_FLAG) and f[len(REDO_FLAG):].isdigit()}


def _redo_lessons(a: TestAttempt, p: UserTopicProgress, snaps: dict) -> None:
    from . import lesson_flow
    gone = set(a.settings_snapshot.get("dropped", []))
    wrong = {snaps[i.position][1] for i in a.items if i.position not in gone and (i.score or 0) < 100}
    for sid in wrong:
        lesson_flow.reset(a.user_id, sid)
    keep = [f for f in (p.flags or []) if not str(f).startswith(RETEST_FLAG)]
    p.flags = sorted({*keep, *(f"{REDO_FLAG}{sid}" for sid in wrong), *(f"{RETEST_FLAG}{sid}" for sid in wrong)})
    _lesson_pct(a.user_id, a.topic_id, p)


def _diagnostic(a: TestAttempt) -> None:
    """Diagnostika xulosasi mavzular bo'yicha (attempts.diagnostic_levels). Faqat yaxshilaydi (qayta hisoblashda ham)."""
    from .attempts import diagnostic_levels
    for tid, t in diagnostic_levels(a).items():
        if t["solid"]:
            _diagnosed(a.user_id, tid, 100)
        elif t["ok_lessons"]:
            p = _row(a.user_id, tid)
            p.flags = sorted({*(p.flags or []), *(f"{LESSON_FLAG}{sid}" for sid in t["ok_lessons"])})
            if p.status == "none":
                p.status = "learn"
            _lesson_pct(a.user_id, tid, p)


def skipped(p: UserTopicProgress | None) -> set[int]:
    """Diagnostikada to'g'ri javob berilgan, rejadan chiqarilgan darslar (o'tilgan hisoblanadi)."""
    return {int(f[len(LESSON_FLAG):]) for f in (p.flags if p is not None else None) or []
            if isinstance(f, str) and f.startswith(LESSON_FLAG) and f[len(LESSON_FLAG):].isdigit()}


def _diagnosed(user_id: int, topic_id: int, pct: int) -> None:
    p = _row(user_id, topic_id)
    p.status, p.best_pct = "solid", max(p.best_pct or 0, pct)
    p.flags = sorted({*(p.flags or []), "diagnostic"})


def _row(user_id: int, topic_id: int) -> UserTopicProgress:
    p = db.session.get(UserTopicProgress, (user_id, topic_id))
    if p is None:
        p = UserTopicProgress(user_id=user_id, topic_id=topic_id, status="none", flags=[], lesson_pct=0, fail_streak=0)
        db.session.add(p)
    return p


def _topic_result(p: UserTopicProgress, pct: int) -> None:
    p.best_pct = max(p.best_pct or 0, pct)
    if pct >= scoring.pass_min("topic"):
        p.fail_streak, p.status = 0, "solid"
    else:
        p.fail_streak = (p.fail_streak or 0) + 1
        if p.status not in ("done", "solid"):
            p.status = "relearn"


def _latest_topic(a: TestAttempt) -> bool:
    """Shu mavzu bo'yicha keyinroq topshirilgan mavzu testi yo'q."""
    return db.session.scalar(select(TestAttempt.id).where(
        TestAttempt.user_id == a.user_id, TestAttempt.kind == "topic", TestAttempt.topic_id == a.topic_id,
        TestAttempt.status == "submitted", TestAttempt.finished_at > a.finished_at).limit(1)) is None


def _lesson(a: TestAttempt) -> None:
    db.session.flush()                                   # shu urinish natijasi ham hisobga olinsin
    p = _row(a.user_id, a.topic_id)
    if p.status == "none":
        p.status = "learn"
    if a.subtopic_id and a.score_pct is not None:
        if a.score_pct >= scoring.PASS_MIN:              # qayta o'zlashtirilgan dars yopildi
            p.flags = [f for f in (p.flags or []) if f != f"{REDO_FLAG}{a.subtopic_id}"]
        else:                                            # dars oqimi boshidan (savollar takrorlanmaydi)
            from . import lesson_flow
            lesson_flow.reset(a.user_id, a.subtopic_id)
    _lesson_pct(a.user_id, a.topic_id, p)


def _lesson_pct(user_id: int, topic_id: int, p: UserTopicProgress) -> None:
    """lesson_pct — ≥ 70% topshirilgan yoki diagnostikada o'tilgan (skipped) darslar ulushi."""
    from .catalog import lesson_scores, lessons_by_topic
    scores, done, again = lesson_scores(user_id, topic_id), skipped(p), redo(p)
    lessons = lessons_by_topic(topic_id).get(topic_id, [])
    ok = sum(1 for x in lessons if x["id"] not in again and (
        not x["testable"] or x["id"] in done or scores.get(x["id"], 0) >= scoring.PASS_MIN))
    p.lesson_pct = round(100 * ok / len(lessons)) if lessons else 0


def _stats(a: TestAttempt) -> None:
    """Savol statistikasi; id tartibida — bir vaqtda yakunlangan testlar bir-birini qulflab qo'ymasin."""
    rows = sorted((i.question_id, int(i.score == 100)) for i in a.items if i.score is not None)
    if rows:
        stmt = insert(QuestionStat).values([{"question_id": q, "answered": 1, "correct": ok} for q, ok in rows])
        db.session.execute(stmt.on_conflict_do_update(index_elements=[QuestionStat.question_id], set_={
            "answered": QuestionStat.answered + 1, "correct": QuestionStat.correct + stmt.excluded.correct}))


def _errors(a: TestAttempt, snaps: dict) -> None:
    now = datetime.now(timezone.utc)
    wrong = [i for i in a.items if i.score is not None and i.score < 100]
    right = Counter(snaps[i.position][1] for i in a.items if i.score == 100)
    if wrong:
        stmt = insert(ErrorItem).values([{"user_id": a.user_id, "subtopic_id": snaps[i.position][1],
                                          "question_id": i.question_id, "last_attempt_id": a.id, "last_wrong_at": now}
                                         for i in wrong])
        db.session.execute(stmt.on_conflict_do_update(
            index_elements=[ErrorItem.user_id, ErrorItem.question_id],
            set_={"last_attempt_id": a.id, "last_wrong_at": now}))
    for sid, n in right.items():
        oldest = (select(ErrorItem.question_id).where(ErrorItem.user_id == a.user_id, ErrorItem.subtopic_id == sid,
                                                      ErrorItem.last_attempt_id.is_distinct_from(a.id))
                  .order_by(ErrorItem.last_wrong_at, ErrorItem.question_id).limit(n))
        db.session.execute(db.delete(ErrorItem).where(ErrorItem.user_id == a.user_id, ErrorItem.question_id.in_(oldest))
                           .execution_options(synchronize_session=False))

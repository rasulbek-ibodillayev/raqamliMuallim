"""O'qituvchining e'tirozlari: savolning aniq versiyasi va urinishga bog'lanadi (objections jadvali).

Savol havolasi (formadagi `question`) — "<urinish uuid>:<tartib>" yoki dars oqimi testida "dars:<kichik mavzu>:<savol>"
(urinish yo'q, attempt_id NULL): foydalanuvchi faqat o'ziga berilgan savolga e'tiroz bildira oladi. Bitta urinishdagi bitta savolga bitta e'tiroz. Ko'rib chiqilmagani tahrirlanadi va o'chiriladi.
"""
import uuid as uuidlib

from flask_babel import gettext as _
from sqlalchemy import func, select

from ..extensions import db
from ..models import Objection, Question, QuestionVersion, TestAttempt
from . import attempts as at
from .archive import rows as rows_of
from .timefmt import when


class ObjectionError(ValueError):
    pass


def ref(a: TestAttempt, pos: int) -> str:
    return f"{a.client_uuid}:{pos}"


def _parse(user_id: int, value: str):
    head, _sep, tail = (value or "").rpartition(":")
    try:
        a = at.get(uuidlib.UUID(head))
        pos = int(tail)
    except ValueError:
        a = None
    if a is None or a.user_id != user_id:
        return None, None
    return a, next((i for i in rows_of(a) if i.position == pos), None)


LESSON = "dars"


def lesson_ref(subtopic_id: int, question_id: int) -> str:
    """Dars oqimi testidagi savol havolasi (21.12): "dars:<kichik mavzu>:<savol>" — urinish yo'q (LessonState)."""
    return f"{LESSON}:{subtopic_id}:{question_id}"


def lesson_sent(user_id: int, question_ids) -> set[int]:
    """Dars oqimida shu savollardan qaysilariga e'tiroz yuborilgan (urinishsiz e'tirozlar)."""
    ids = list(question_ids)
    if not ids:
        return set()
    return set(db.session.scalars(select(Objection.question_id).where(
        Objection.user_id == user_id, Objection.attempt_id.is_(None), Objection.question_id.in_(ids))))


def _create_lesson(user_id: int, value: str, reason: str, note: str, urgent: bool) -> Objection:
    """Faqat o'quvchiga shu darsning joriy testida berilgan savolga; bitta savolga bitta e'tiroz."""
    from ..models import LessonState
    parts = value.split(":")
    sid, qid = (parts[1], parts[2]) if len(parts) == 3 else ("", "")
    ok = sid.isascii() and sid.isdigit() and qid.isascii() and qid.isdigit() and len(sid) < 10 and len(qid) < 12
    st = db.session.get(LessonState, (user_id, int(sid))) if ok else None
    data = (st.data or {}) if st is not None else {}
    given = set(data.get("qs") or []) | {a.get("q") for a in data.get("ans") or [] if isinstance(a, dict)}
    q = db.session.get(Question, int(qid)) if st is not None and int(qid) in given else None
    if q is None:
        raise ObjectionError(_("Savol topilmadi"))
    if lesson_sent(user_id, [q.id]):
        raise ObjectionError(_("Bu savolga e’tiroz allaqachon yuborilgan"))
    o = Objection(user_id=user_id, question_id=q.id, question_version=q.version, attempt_id=None, reason=reason, text=note, urgent=urgent)
    db.session.add(o)
    db.session.commit()
    return o


def create(user_id: int, question_ref: str, reason: str, note: str, urgent: bool) -> Objection:
    if (question_ref or "").startswith(LESSON + ":"):
        return _create_lesson(user_id, question_ref, reason, note, urgent)
    a, item = _parse(user_id, question_ref)
    if item is None:
        raise ObjectionError(_("Savol topilmadi"))
    if item.position in sent_positions(a):
        raise ObjectionError(_("Bu savolga e’tiroz allaqachon yuborilgan"))
    o = Objection(user_id=user_id, question_id=item.question_id, question_version=item.question_version,
                  attempt_id=a.id, reason=reason, text=note, urgent=urgent)
    db.session.add(o)
    db.session.commit()
    return o


def sent_positions(a: TestAttempt) -> set[int]:
    """Shu urinishda e'tiroz yuborilgan savollar tartibi."""
    qids = set(db.session.scalars(select(Objection.question_id).where(Objection.attempt_id == a.id)))
    return {i.position for i in rows_of(a) if i.question_id in qids} if qids else set()


def mine(user_id: int) -> list[dict]:
    rows = db.session.execute(
        select(Objection, func.coalesce(QuestionVersion.snapshot["text"].as_string(), Question.text))
        .join(Question, Question.id == Objection.question_id)
        .outerjoin(QuestionVersion, (QuestionVersion.question_id == Objection.question_id)
                   & (QuestionVersion.version == Objection.question_version))
        .where(Objection.user_id == user_id).order_by(Objection.created_at.desc(), Objection.id.desc())).all()
    out = []
    for o, text in rows:
        recalc = None
        if o.score_before is not None and o.score_after is not None:
            recalc = (f"{round(o.score_before)}%", f"{round(o.score_after)}%")
        out.append({"id": o.id, "when": when(o.created_at), "q": text or "", "state": o.status, "reason": o.reason,
                    "note": o.text, "verdict": o.verdict, "recalc": recalc})
    return out


def own(user_id: int, oid: int) -> Objection | None:
    o = db.session.get(Objection, oid)
    return o if o is not None and o.user_id == user_id else None

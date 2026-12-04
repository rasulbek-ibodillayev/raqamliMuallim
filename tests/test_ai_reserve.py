"""13f: AI zahirasi — tasdiqlangan savol va shablon tugaganda ikkinchi model «tayyor» degan AI savoli shu foydalanuvchiga
beriladi va ekspertizada qoladi; bitta zahira savoli faqat bitta kishiga (qaror 2026-11-24)."""
import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import Course, Question, QuestionVersion, Section, Subtopic, Topic, User
from app.services import attempts, catalog, jobs, question_bank, seen
from app.services import test_builder as tb


def _lesson(verdicts: list[str]) -> int:
    c = db.session.scalar(select(Course))
    if c is None:
        c = Course(slug="k", title="K")
        db.session.add(c)
        db.session.flush()
    sec = Section(course_id=c.id, title="S")
    db.session.add(sec)
    db.session.flush()
    t = Topic(section_id=sec.id, title="T", is_published=True)
    db.session.add(t)
    db.session.flush()
    sub = Subtopic(topic_id=t.id, title="Dars", position=0)
    db.session.add(sub)
    db.session.flush()
    for i, v in enumerate(verdicts):
        q = Question(subtopic_id=sub.id, type="single", difficulty="easy", text=f"Savol {i}?",
                     data={"options": ["a", "b"], "ai_check": {"id": i, "verdict": v}}, answer={"keys": [0]},
                     source="ai", status="review", sig=f"ai:{i}")
        db.session.add(q)
        db.session.flush()
        db.session.add(QuestionVersion(question_id=q.id, version=1))
    db.session.commit()
    return sub.id


@pytest.mark.usefixtures("fresh_content")
def test_zahira_bir_kishiga_beriladi_va_ekspertizada_qoladi(app, as_role):
    as_role("user"), as_role("expert")
    with app.app_context():
        u1, u2 = db.session.scalars(select(User.id).order_by(User.id)).all()[:2]
        sid = _lesson(["tayyor", "tayyor", "tayyor", "muammoli", "tekshirilmadi"])
        tid = db.session.get(Subtopic, sid).topic_id
        assert [x["testable"] for x in catalog.lessons_by_topic(tid)[tid]] == [True]
        spec = tb.build(u1, "lesson", subtopic_id=sid)
        got = db.session.scalars(select(Question).where(Question.id.in_([p.question_id for p in spec.parts[0]]))).all()
        assert len(got) == 3 and {q.data["ai_check"]["verdict"] for q in got} == {"tayyor"}   # muammoli berilmaydi
        attempts.create(u1, spec)
        # Uchala zahira savoli berildi: ekspertizada qoladi, boshqa foydalanuvchiga tushmaydi
        assert {q.status for q in got} == {"review"}
        assert db.session.scalar(select(Question.id).where(seen.ai_reserve())) is None
        assert catalog.lessons_by_topic(tid)[tid] == []
        with pytest.raises(tb.Unavailable):
            tb.build(u2, "lesson", subtopic_id=sid)
        # Ekspert rad etdi: berilgan savol arxivlanadi (natijadan chiqariladi — recalc.drop), o'chirilmaydi
        assert question_bank.reject(got[0].id, u2)
        assert db.session.get(Question, got[0].id).status == "archived"


@pytest.mark.usefixtures("fresh_content")
def test_tasdiqlangan_savol_zahiradan_oldin(app, as_role):
    as_role("user")
    with app.app_context():
        u1 = db.session.scalar(select(User.id).order_by(User.id))
        sid = _lesson(["tayyor"] * 3)
        bank = Question(subtopic_id=sid, type="single", difficulty="easy", text="Tasdiqlangan?", data={"options": ["a", "b"]},
                        answer={"keys": [0]}, status="approved")
        db.session.add(bank)
        db.session.flush()
        db.session.add(QuestionVersion(question_id=bank.id, version=1))
        db.session.commit()
        picked = attempts.pick_questions(u1, {sid: 2})
        assert picked[0].question_id == bank.id and len(picked) == 2
        assert db.session.get(Question, picked[1].question_id).status == "review"


def test_kunlik_yuklash_vazifasi_royxatda():
    reg = jobs.load_tasks()
    assert reg["ai_savollar"].lane == jobs.SLOW and reg["ai_savollar"].every

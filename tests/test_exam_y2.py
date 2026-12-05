"""13g: attestatsiya testi spetsifikatsiya tarkibida — Y2 (moslashtirish) savollari o'z bo'limidan, oynada 4 ta
kombinatsiya, baholash to'liq to'g'ri yoki 0."""
from sqlalchemy import func, select

from app.cli import demo_user
from app.extensions import db
from app.models import Question, Section, Subtopic, Topic
from app.services import attempts as at
from app.services import scoring
from app.services import test_builder as tb
from tests.conftest import master


def test_attestatsiyada_moslashtirish_toliq_yoki_nol():
    ans = {"pairs": [0, 2, 1]}
    assert scoring.grade("matching", ans, [0, 1, 2]) == 33                    # o'quv testida — qisman
    assert scoring.grade_in("exam", "matching", ans, [0, 1, 2]) == 0
    assert scoring.grade_in("exam", "matching", ans, [0, 2, 1]) == 100
    assert scoring.grade_in("exam", "single", {"keys": [1]}, 1) == 100


def _matching_section():
    """Moslashtirish savoli bor birinchi bo'lim → kodi «6» (Y2 bo'limi)."""
    sec = db.session.scalar(select(Section).join(Topic).join(Subtopic).join(Question, Question.subtopic_id == Subtopic.id)
                            .where(Question.type == "matching", Question.status == "approved").order_by(Section.position))
    old = sec.code
    sec.code = "6"
    db.session.flush()
    return sec, old


def test_attestatsiya_testi_y2_va_kombinatsiyalar(app):
    with app.app_context():
        master()
        sec, old = _matching_section()
        try:
            uid = demo_user("user").id
            spec = tb.build(uid, "exam")
            types = [db.session.get(Question, p.question_id).type for p in spec.parts[0]]
            assert types.count("matching") == 1 and set(types) <= {"single", "matching"}   # bo'limga 1 ta (n = 35)
            a = at.create(uid, spec)
            q = next(x for x in at.play_view(a) if "match" in x)
            pos = q["pos"]
            snap = at._snapshots(a)[pos][0]
            perms, order = at.exam_combos(a, pos, snap)
            assert len(q["options"]) == len(perms) >= 2 and len({tuple(p) for p in perms}) == len(perms)
            assert snap["answer"]["pairs"] in perms and at.exam_combos(a, pos, snap) == (perms, order)    # deterministik
            right = perms.index(snap["answer"]["pairs"])
            # Variant matni: «1–b, 2–a, …» — harf o'ng ustunning ko'rinishdagi o'rni
            first = q["options"][right].split(", ")[0]
            r0 = snap["answer"]["pairs"][0]
            assert first == f"1–{'abcdefghij'[order.index(r0)]}" and q["match"]["right"][order.index(r0)] == snap["data"]["right"][r0]
            # Kombinatsiya raqami yuboriladi — moslik javobi saqlanadi; tiklashda yana raqam
            at.save_answers(a, [{"pos": pos, "v": right, "at": 1}])
            item = next(i for i in a.items if i.position == pos)
            assert item.answer["v"] == snap["answer"]["pairs"] and at.saved_answers(a)[pos]["v"] == right
            at.finish(a)
            assert next(i for i in a.items if i.position == pos).score == 100
        finally:
            sec.code = old
            db.session.commit()


def test_y2_savoli_bolmasa_hammasi_bitta_javobli(app):
    with app.app_context():
        master()
        assert db.session.scalar(select(func.count()).select_from(Section).where(Section.code.in_(["2", "6", "9", "11", "12"]))) == 0
        spec = tb.build(demo_user("user").id, "exam")
        assert {db.session.get(Question, p.question_id).type for p in spec.parts[0]} == {"single"}

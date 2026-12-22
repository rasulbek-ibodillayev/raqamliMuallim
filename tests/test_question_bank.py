"""Savollar banki xizmati: savol yetishmasligi ogohlantirishi (22.12)."""
import pytest
from sqlalchemy import select

from app.extensions import db


@pytest.mark.usefixtures("fresh_content")
def test_shortage_counts_types_and_levels(app):
    """22.12: savol yetishmasligi har tipning har darajasi bo'yicha: bo'sh daraja (missing) va zaxirasiz daraja (single)."""
    from app.models import ProblemType, Question, Subtopic
    from app.services import question_bank as qb
    from tests.test_test_flow import _load, _sub
    with app.app_context():
        _load({"M": {"D": [{"type": "open", "difficulty": lv, "text": f"{lv} {i}", "data": {}, "answer": {"value": "1"}}
                           for lv, n in (("easy", 2), ("medium", 1), ("hard", 1)) for i in range(n)]}})
        sid = _sub("D")
        (d,) = qb.shortage()                                             # tipsiz dars — darsning o'zi bitta guruh
        assert (d["id"], d["missing"], d["single"], d["waiting"]) == (sid, 0, 2, 0)
        pt = ProblemType(subtopic_id=sid, title="A", theory=[], methods=[])
        db.session.add(pt)
        db.session.flush()
        qs = db.session.scalars(select(Question).where(Question.subtopic_id == sid)).all()
        for q in qs:
            q.ptype_id = pt.id
            if q.difficulty == "hard":
                q.status = "review"
        db.session.flush()
        (d,) = qb.shortage()
        assert (d["id"], d["missing"], d["single"], d["waiting"]) == (sid, 1, 1, 1)
        assert d["name"] == db.session.get(Subtopic, sid).title
        pt.generator = "unit_convert"                                    # shablonli tipda savol o'zi tuziladi
        db.session.flush()
        assert qb.shortage() == []
        db.session.rollback()

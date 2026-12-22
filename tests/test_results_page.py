"""«Natijalarim» sahifasi (22.12): ko'rsatkichlar, tur bo'yicha saralash, jadval — to'liq to'g'ri javoblar va qisman ball."""
import re
from html import unescape
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.cli import demo_user
from app.extensions import db
from app.models import AttemptItem, Question, TestAttempt
from app.services import archive
from app.services import attempts as at


@pytest.mark.usefixtures("fresh_content")
def test_natijalar_jadvali(app, as_role):
    from tests.test_lesson_flow import _setup
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, _s2), _doc = _setup()
        qs = db.session.scalars(select(Question).where(Question.subtopic_id == sid).limit(4)).all()
        end = datetime(2026, 11, 30, 8, 19, tzinfo=timezone.utc)                     # Toshkentda 13:19

        def add(kind, scores, days, **kw):
            a = TestAttempt(user_id=uid, kind=kind, status="submitted", total=len(scores), client_uuid=uuid.uuid4(), settings_snapshot={},
                            score_pct=sum(scores) / len(scores), correct=sum(scores) / 100, decision="fail",
                            started_at=end - timedelta(days=days, minutes=5), finished_at=end - timedelta(days=days), **kw)
            a.items = [AttemptItem(position=i, question_id=q.id, question_version=q.version, answer={"v": 0}, score=s)
                       for i, (q, s) in enumerate(zip(qs, scores))]
            db.session.add(a)
            return a
        one = add("oqim", [100, 100, 50, 0], 0, topic_id=tid, subtopic_id=sid)
        two = add("lesson", [100, 100, 100, 100], 1, topic_id=tid, subtopic_id=sid)
        three = add("daily", [0, 100, 0, 0], 20)
        db.session.flush()
        three.items_archive = archive.pack(three.items)                              # eski urinish — arxivda
        three.items = []
        db.session.commit()
        assert at.full_marks([one, two, three]) == {one.id: 2, two.id: 4, three.id: 1}
        assert at.totals(uid) == {"n": 3, "avg": 62, "best": 100} and at.full_marks([]) == {}
        assert at.totals_by(uid) == {"lesson": {"n": 2, "avg": 81, "best": 100}, "daily": {"n": 1, "avg": 25, "best": 25}}
        rid = one.id
    html = c.get("/app/natijalar").get_data(as_text=True)
    assert "2/4" in html and "2.5 / 4" in html and "4 / 4" in html and "1/4" in html and "30.11.2026 13:19" in html
    assert "62%" in html and "Topshirilgan test" in html and "Eng yaxshi natija" in html
    import json
    stats = json.loads(unescape(re.search(r"s: (\{.*?\}\}), stuck", html)[1]))        # tur tanlansa — shu turning ko'rsatkichlari
    assert stats[""]["n"] == 3 and stats["daily"] == {"n": 1, "avg": 25, "best": 25} and stats["lesson"]["avg"] == 81
    assert f'/app/natijalar/{rid}"' in html and "<div>Dars T.01</div>" in html                # tur nomda takrorlanmaydi
    assert html.count("f = 'lesson'") == 1 and "f = 'oqim'" not in html                    # ikkala dars testi — bitta bo'limda

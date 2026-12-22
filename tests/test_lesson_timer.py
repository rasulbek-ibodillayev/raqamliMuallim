"""Dars testi vaqti (20.12): vaqt — savollar vaqtining yig'indisi; «Testni to'xtatish» va «Testdan chiqish» vaqtni to'xtatadi,
test «Testlar»da kutadi va u yerdan davom ettiriladi; vaqt tugasa javobsiz savollar xato hisoblanib test yakunlanadi."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import LessonState, Question
from app.services import attempts as at
from app.services import lesson_flow as lf
from tests.conftest import read_all
from tests.test_lesson_flow import _answer, _setup


def _start(uid, sid):
    read_all(uid, sid)
    lf.act(uid, sid, MultiDict({"action": "test"}))
    return db.session.get(LessonState, (uid, sid))


def _past(st, seconds=1):
    st.data = {**st.data, "deadline": (datetime.now(timezone.utc) - timedelta(seconds=seconds)).isoformat()}
    db.session.commit()


@pytest.mark.usefixtures("fresh_content")
def test_vaqt_savollar_vaqti_yigindisi(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _sid2), _doc = _setup()
        first = db.session.scalars(select(Question).where(Question.subtopic_id == sid).order_by(Question.id)).first()
        first.time_limit_s = 90                                          # ekspert bergan vaqt; qolganlari — 60 s
        db.session.commit()
        st = _start(uid, sid)
        qs = st.data["qs"]
        assert st.data["secs"] == sum(90 if q == first.id else lf.DEFAULT_SECONDS for q in qs)
        v = lf.screen(uid, sid)
        assert v["stage"] == "test" and st.data["secs"] - 2 <= v["left"] <= st.data["secs"]


@pytest.mark.usefixtures("fresh_content")
def test_toxtatish_va_davom_ettirish(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _sid2), _doc = _setup()
        _start(uid, sid)
        _answer(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "pauza"}))
        st = db.session.get(LessonState, (uid, sid))
        assert lf.paused(st.data) and st.data["deadline"] is None
        v = lf.screen(uid, sid)
        assert v["stage"] == "paused" and v["i"] == 1 and v["left"] > 0
        lf.act(uid, sid, MultiDict({"action": "javob", "v": "x"}))       # to'xtatilgan testga javob — e'tiborsiz
        assert len(db.session.get(LessonState, (uid, sid)).data["ans"]) == 1
        assert lf.screen(uid, sid)["stage"] == "paused"                 # to'xtatilgan testning vaqti o'tmaydi
        lf.act(uid, sid, MultiDict({"action": "davom"}))
        v = lf.screen(uid, sid)
        assert v["stage"] == "test" and v["i"] == 1 and v["left"] > 0


@pytest.mark.usefixtures("fresh_content")
def test_chiqish_testlar_bolimi_va_davom(app, as_role):
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, _sid2), _doc = _setup()
        _start(uid, sid)
    r = c.post(f"/app/oqim/{sid}", data={"action": "chiqish"})
    assert r.status_code == 302 and r.headers["Location"].endswith(f"/app/dars/{tid}#k{sid}")
    html = c.get("/app/testlar").get_data(as_text=True)
    assert "Dars T.01" in html and "0 / 6 savol" in html and "to‘xtatilgan" in html
    assert f'action="/app/oqim/{sid}"' in html and 'value="davom"' in html
    assert c.post(f"/app/oqim/{sid}", data={"action": "davom"}).status_code == 302
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "data-timer" in html and "Testni to‘xtatish" in html and "Testdan chiqish" in html
    assert "to‘xtatilgan" not in c.get("/app/testlar").get_data(as_text=True)   # endi davom etmoqda (vaqt yuribdi)


@pytest.mark.usefixtures("fresh_content")
def test_vaqt_tugasa_javobsizlar_xato_va_natija(app, as_role):
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _sid2), _doc = _setup()
        st = _start(uid, sid)
        _answer(uid, sid)
        _answer(uid, sid)
        _past(st)
        html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
        assert "Test vaqti tugadi" in html and "Vaqt tugadi" in html and "Xato qilgan qismlarni qayta o‘rganish" in html
        v = lf.screen(uid, sid)
        assert v["stage"] == "result" and v["timeout"] and not v["passed"] and v["pct"] == 33   # 21.12: 2 tip × 3 daraja = 6
        assert [r["vaqt"] for r in v["results"]] == [False, False] + [True] * 4
        att = at.finished(uid, kind="oqim")
        assert len(att) == 1 and int(att[0].score_pct) == 33 and att[0].total == 6
        assert lf.unfinished(uid) == []
        # keyingi urinish — vaqt tugagani uchun javobsiz qolganlar ham xato hisoblanadi
        lf.act(uid, sid, MultiDict({"action": "material"}))
        assert len(db.session.get(LessonState, (uid, sid)).data["wrong"]) == 4
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Oldingi testda xato qilgan qismlaringiz" in html                                   # material, keyin faqat xato savollar


@pytest.mark.usefixtures("fresh_content")
def test_kech_kelgan_javob_va_testlarda_yakunlanadi(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, sid2), _doc = _setup()
        st = _start(uid, sid)
        _past(st, lf.GRACE + 2)
        q = db.session.get(Question, st.data["qs"][0])
        lf.act(uid, sid, MultiDict({"action": "javob", "v": str(q.answer.get("value", q.answer.get("keys", [0])[0]))}))
        st = db.session.get(LessonState, (uid, sid))
        assert st.data["timeout"] and not any(a["ok"] for a in st.data["ans"])   # kech javob hisobga olinmadi
        st2 = _start(uid, sid2)
        _past(st2)
        assert lf.unfinished(uid) == []                                   # «Testlar» ochilganda ham yakunlanadi
        assert db.session.get(LessonState, (uid, sid2)).data["timeout"]


@pytest.mark.usefixtures("fresh_content")
def test_eski_vaqtsiz_test_va_ochiq_javobda_kursor(app, as_role):
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _sid2), _doc = _setup()
        st = _start(uid, sid)
        st.data = {k: v for k, v in st.data.items() if k not in ("deadline", "secs")}   # 20.12 dan oldin boshlangan test
        db.session.commit()
        assert lf.screen(uid, sid)["left"] is None
        lf.act(uid, sid, MultiDict({"action": "pauza"}))
        assert not lf.paused(db.session.get(LessonState, (uid, sid)).data)
        # ochiq savol oldinga — javob maydonida kursor (autofocus)
        st = db.session.get(LessonState, (uid, sid))
        opn = next(q for q in st.data["qs"] if db.session.get(Question, q).type == "open")
        st.data = {**st.data, "qs": [opn] + [q for q in st.data["qs"] if q != opn]}
        db.session.commit()
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert 'id="fl-v" name="v" autocomplete="off" autofocus' in html
    assert "data-timer" not in html and "Testni to‘xtatish" not in html

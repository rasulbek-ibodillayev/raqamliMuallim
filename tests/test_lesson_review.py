"""22.12: «Qayta o'qish» — o'zlashtirilgan darsning materiallari va testi yana ochiladi, natijasi hech qayerda saqlanmaydi."""
import re

import pytest
from sqlalchemy import select, text

from app.cli import demo_user
from app.extensions import db
from app.models import Question, Subtopic
from app.services import lesson_flow as lf
from app.services import lesson_review as lr
from tests.test_lesson_flow import _setup, _test

pytestmark = pytest.mark.usefixtures("fresh_content")
# Foydalanuvchi kirgan-chiqqani (sessiya, oxirgi faollik) natija emas
SKIP = {"alembic_version", "users", "user_sessions", "sessions", "user_activity"}


def _dump():
    """Bazadagi hamma jadvalning to'liq nusxasi (qator matnlari)."""
    names = db.session.scalars(text("select tablename from pg_tables where schemaname = 'public'")).all()
    return {n: sorted(db.session.scalars(text(f'select t::text from "{n}" t')).all()) for n in names if n not in SKIP}


def _token(html):
    return re.search(r'name="token" value="([^"]+)"', html)[1]


def _form(html, good=True):
    """Sahifadagi joriy savolga javob formasi."""
    q = db.session.get(Question, int(re.search(r'name="q" value="(\d+)"', html)[1]))
    v = q.answer["keys"][0] if q.type == "single" else q.answer["value"]
    return {"action": "javob", "token": _token(html), "q": q.id, **({"v": v} if good else {"dk": "1"})}


def test_qayta_oqish_hech_narsa_saqlamaydi(app, as_role):
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, _s2), _doc = _setup()
        _test(uid, sid)                                                     # dars o'zlashtirildi
        db.session.get(Subtopic, sid).video_url = "https://youtu.be/dQw4w9WgXcQ"
        db.session.commit()
        n = len(lr.questions(sid))
    url = f"/app/oqim/{sid}/qayta"
    plan = c.get("/app/reja").get_data(as_text=True)
    assert url in plan and "Oldingi dars testidan keyin ochiladi" not in plan.split(url)[0][-900:]
    topic = c.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert url in topic and "Takrorlash" not in topic and "oldingi natijasi o‘chadi" not in topic
    with app.app_context():
        before = _dump()
    html = c.get(url).get_data(as_text=True)
    assert "T.01a nazariyasi" in html and "T.01b nazariyasi" in html and "youtube-nocookie.com" in html
    assert "O‘qib chiqdim" not in html and "lesson-read.js" not in html and "natija hech qayerda saqlanmaydi" in html
    for good in (False, True):                                              # ikki marta: xato bilan va to'liq to'g'ri
        html = c.post(url, data={"action": "test"}).get_data(as_text=True)
        assert f"1 / {n} savol" in html and "data-timer" not in html
        for i in range(n):
            with app.app_context():
                form = _form(html, good or i > 0)
            html = c.post(url, data=form).get_data(as_text=True)
        ok = n if good else n - 1
        assert f"{ok} / {n} to‘g‘ri" in html and "Bu mashq natijasi" in html and "Yana test ishlash" in html
        assert "Materiallarga qaytish" in html and 'data-objection' not in html
    with app.app_context():
        after = _dump()
        assert {t: v for t, v in after.items() if v != before[t]} == {}     # birorta jadval o'zgarmadi
        assert lf.state(uid, sid).done


def test_qayta_oqish_himoyasi(app, as_role):
    """O'tilmagan darsda ochilmaydi; token o'zgartirilsa, boshqa darsniki bo'lsa yoki savol almashtirilsa — javob ochilmaydi."""
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), _doc = _setup()
    url = f"/app/oqim/{sid}/qayta"
    r = c.get(url)
    assert r.status_code == 302 and r.location.endswith(f"/app/dars/{tid}#k{sid}")
    assert c.get("/app/oqim/99999999/qayta").status_code == 404
    with app.app_context():
        _test(uid, sid)
        _test(uid, sid2)
    html = c.post(url, data={"action": "test"}).get_data(as_text=True)
    with app.app_context():
        form = _form(html)
    assert c.post(url, data={**form, "token": form["token"][:-3] + "abc"}).status_code == 302
    assert c.post(f"/app/oqim/{sid2}/qayta", data=form).status_code == 302
    html = c.post(url, data={**form, "q": 1}).get_data(as_text=True)        # boshqa savol raqami — e'tiborsiz
    assert re.search(r"1 / \d+ savol", html)
    with app.app_context():
        assert lr.load(form["token"], uid + 1, sid) is None and lr.load(None, uid, sid) is None


def test_darsga_otish_materialni_ochadi(app, as_role):
    """22.12: xato savoldagi «Darsga o'tish» darsning materialini ochadi — testini ham, test natijasini ham emas; holat o'zgarmaydi."""
    from app.models import LessonState
    from app.views.user import lesson_links
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), _doc = _setup()
    with app.test_request_context():
        url = lesson_links([{"sid": sid}])[sid]
    assert url.endswith(f"/app/oqim/{sid}/material")
    flow = f"/app/oqim/{sid}"
    assert c.get(url).location == flow                                      # hali o'qilmagan dars — oqimning material bosqichi
    assert c.get(f"/app/oqim/{sid2}/material", follow_redirects=True).request.path == f"/app/dars/{tid}"      # yopiq dars
    assert c.get("/app/oqim/99999999/material").status_code == 404

    def peek():
        with app.app_context():
            before = _dump()
        html = c.get(url).get_data(as_text=True)
        assert "T.01a nazariyasi" in html and "T.01b nazariyasi" in html and "Dars testiga qaytish" in html
        assert 'name="action" value="javob"' not in html and "O‘qib chiqdim" not in html and "data-timer" not in html
        with app.app_context():
            assert _dump() == before
    with app.app_context():
        from tests.conftest import read_all
        read_all(uid, sid)
        lf.act(uid, sid, {"action": "test"})
        assert db.session.get(LessonState, (uid, sid)).stage == lf.TEST
    peek()                                                                  # test boshlangan
    with app.app_context():
        _test(uid, sid, right=False)
    peek()                                                                  # test yiqilgan
    with app.app_context():
        lf.act(uid, sid, {"action": "material"})
        _test(uid, sid)
    assert c.get(url).location == flow + "/qayta"                           # o'tilgan dars — «Qayta o'qish»
    html = c.get(url, follow_redirects=True).get_data(as_text=True)
    assert "T.01a nazariyasi" in html and "T.01b nazariyasi" in html


def test_xato_javob_yechimi_ai_tutorda(app, as_role):
    """22.12: dars testi natijasidagi xato javobda «Yechimini ko'rish» — yechish qadamlari va AI uchun savol; bazaga yozilmaydi."""
    from app.services import solutions
    from tests.conftest import JSON
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        _test(uid, sid)
        qs = lr.questions(sid)
        for q in db.session.scalars(select(Question).where(Question.subtopic_id == sid)):    # savollar tasodifiy tanlanadi
            q.data = {**q.data, "steps": ["Birinchi qadam", "Ikkinchi qadam"]}
        db.session.commit()
    url = f"/app/oqim/{sid}/qayta"
    html = c.post(url, data={"action": "test"}).get_data(as_text=True)
    assert "savol=dars." not in html                                        # test davomida yechim yo'q
    for i in range(len(qs)):
        with app.app_context():
            form = _form(html, good=i > 0)
        html = c.post(url, data=form).get_data(as_text=True)
    refs = re.findall(r'/app/tutor\?savol=(dars\.[^"]+)"', html)
    assert len(refs) == 1 and "Yechimini ko‘rish" in html                    # faqat xato javobda
    r = c.get(f"/app/tutor/yechim/{refs[0]}", headers=JSON).json
    assert r["ok"] and "Yechish usuli" in r["html"] and "Ikkinchi qadam" in r["html"] and "To‘g‘ri javob" in r["html"]
    assert r["auto"] is False and "To‘g‘ri javob: " in r["deep"] and len(r["deep"]) <= 2000
    assert c.get(f"/app/tutor/yechim/{refs[0]}x", headers=JSON).status_code == 404
    with app.app_context():
        q = db.session.get(Question, qs[0])
        q.data = {k: v for k, v in q.data.items() if k != "steps"}
        db.session.commit()
        alien = solutions.lesson_ref(uid + 999, {"q": qs[0]}, 1)
        mine = solutions.lesson_ref(uid, {"q": qs[0], "mine": None, "v": None}, 1)
    assert c.get(f"/app/tutor/yechim/{alien}", headers=JSON).status_code == 404
    assert c.get(f"/app/tutor/yechim/{mine}", headers=JSON).json["auto"] is True      # qadamlar yo'q — AI o'zi tushuntiradi

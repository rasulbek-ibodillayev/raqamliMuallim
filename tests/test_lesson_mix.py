"""Dars testida savol xillari (21.12): moslashtirish savoli (to'liq to'g'ri bo'lsagina to'g'ri), test tuzilganda xillar
aralashtiriladi (yopiq, ochiq, moslashtirish, ko'p javobli navbat bilan)."""
import random
from collections import Counter

import pytest
from sqlalchemy import select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import LessonState, Question
from app.services import flow_content as fc
from app.services import lesson_flow as lf
from tests.conftest import read_all
from tests.test_lesson_flow import _setup


def _match(text, n=3):
    pairs = [(f"{text}-chap{i}", f"{text}-ong{i}") for i in range(n)]
    right = [r for _l, r in pairs][::-1]
    return {"type": "matching", "difficulty": "easy", "text": text, "qadamlar": ["a", "b"],
            "data": {"left": [l for l, _r in pairs], "right": right}, "answer": {"pairs": [right.index(r) for _l, r in pairs]}}


def _multi(text):
    return {"type": "multiple", "difficulty": "easy", "text": text, "qadamlar": ["a", "b"],
            "data": {"options": ["bir", "ikki", "uch", "to‘rt"]}, "answer": {"keys": [0, 2]}}


def _with_kinds():
    tid, (sid, sid2), doc = _setup()
    for t in doc["darslar"][0]["turlar"]:
        t["savollar"] += [_match(f"{t['nom']}-M{i}") for i in range(2)] + [_multi(f"{t['nom']}-K{i}") for i in range(2)]
    fc.load(doc)
    return tid, sid, sid2


def test_mix_navbat_bilan():
    got = lf._mix({"single": list(range(10)), "open": list(range(10, 20)), "matching": [20, 21], "multiple": [30]}, 10,
                  random.Random(1))
    kinds = Counter("single" if q < 10 else "open" if q < 20 else "matching" if q < 30 else "multiple" for q in got)
    assert len(got) == len(set(got)) == 10 and kinds["matching"] == 2 and kinds["multiple"] == 1
    assert kinds["single"] in (3, 4) and kinds["open"] in (3, 4)
    assert lf._mix({"single": [1, 2]}, 10) in ([1, 2], [2, 1]) and lf._mix({}, 3) == []


@pytest.mark.usefixtures("fresh_content")
def test_matnli_dars_testida_hamma_xil(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, sid, _sid2 = _with_kinds()
        lf.screen(uid, sid)
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
        qs = db.session.get(LessonState, (uid, sid)).data["qs"]
        kinds = Counter(db.session.get(Question, q).type for q in qs)
        assert len(qs) == 6 and len(kinds) >= 3                      # 21.12: 2 tip × 3 daraja, xillar aralash
        assert max(kinds.values()) <= 4


@pytest.mark.usefixtures("fresh_content")
def test_moslashtirish_savoli_oqimda(app, as_role):
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, sid, _sid2 = _with_kinds()
        lf.screen(uid, sid)
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
        st = db.session.get(LessonState, (uid, sid))
        ms = [type("Q", (), {"id": q.id, "data": dict(q.data), "answer": dict(q.answer)}) for q in db.session.scalars(
            select(Question).where(Question.subtopic_id == sid, Question.type == "matching").order_by(Question.id))]
        st.data = {**st.data, "qs": [ms[0].id, ms[1].id]}
        db.session.commit()
        v = lf.screen(uid, sid)
        q = v["question"]
        assert q["type"] == "matching" and q["left"] == ms[0].data["left"]
        assert sorted(r["k"] for r in q["right"]) == [0, 1, 2] and {r["text"] for r in q["right"]} == set(ms[0].data["right"])
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert 'name="m0"' in html and 'name="m2"' in html and "fl-match" in html and "autofocus" in html
    with app.app_context():
        right = ms[0].answer["pairs"]
        c.post(f"/app/oqim/{sid}", data={"action": "javob", **{f"m{i}": str(r) for i, r in enumerate(right)}})
        wrong = ms[1].answer["pairs"]
        form = {f"m{i}": str(r) for i, r in enumerate(wrong)}
        form["m0"], form["m1"] = form["m1"], form["m0"]                  # 2 juftlik almashgan — 1/3 to'g'ri: xato
        c.post(f"/app/oqim/{sid}", data={"action": "javob", **form})
        ans = db.session.get(LessonState, (uid, sid)).data["ans"]
        assert [a["ok"] for a in ans] == [True, False] and ans[1]["v"] == [wrong[1], wrong[0], wrong[2]]
        assert f"{ms[1].data['left'][0]} — " in ans[1]["mine"]
        v = lf.screen(uid, sid)
        bad = v["results"][1]
        assert [p["ok"] for p in bad["pairs"]] == [False, False, True]
        assert bad["pairs"][0]["right"] == ms[1].data["right"][wrong[0]] and bad["pairs"][0]["mine"] == ms[1].data["right"][wrong[1]]
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Sizning javobingiz" in html and ms[1].data["left"][0] in html
    # 22.12: xato bandda o'quvchi javobi (qizil) va to'g'ri javob (yashil) alohida qatorda
    assert html.count('class="ans-pair"') == 2
    pair = html.split('class="ans-pair"')[1].split("</li>")[0]
    bad_row, good_row = pair.split('class="ans ans-right"')
    assert 'class="ans ans-wrong"' in bad_row and "Sizning javobingiz" in bad_row and "To‘g‘ri javob" in good_row


@pytest.mark.usefixtures("fresh_content")
def test_moslashtirishda_bosh_javob(app, as_role):
    as_role("user")
    with app.app_context():
        assert lf._value("matching", MultiDict({"m0": "", "m1": ""}), 2) is None
        assert lf._value("matching", MultiDict({"m0": "1", "m1": "x"}), 2) == [1, None]


def test_moslashtirish_tanlangan_javob_royxatdan_olinadi():
    """22.12: dars testida ham, test pleyerida ham bitta rmMatch — tanlangan javob boshqa ro'yxatlardan olinadi, oxirgi juftlik
    o'zi qo'yiladi. Funksiya ikkala sahifa yuklaydigan learner.js da."""
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "app"
    for page in ("user/lesson_flow.html", "test/question.html"):
        html = (root / "templates" / page).read_text(encoding="utf-8")
        assert 'x-data="rmMatch()"' in html and '@change="sync($event)"' in html and '{% extends "layouts/focus.html" %}' in html
    assert "js/learner.js" in (root / "templates/layouts/focus.html").read_text(encoding="utf-8")
    assert "window.rmMatch = function" in (root / "static/js/learner.js").read_text(encoding="utf-8")

"""Diagnostika (2026-12-05): har mavzudan bosqichda bitta savol — oson → o'rta → qiyin. Xato yoki «Bilmayman» — mavzu
shu bosqichda to'xtaydi; uchala bosqich to'g'ri — rejadan chiqadi; mavzu o'tmasa, to'g'ri javob berilgan darslar
rejadan chiqadi (testlarda qoladi)."""
from sqlalchemy import select

from app.cli import demo_user
from app.extensions import db
from app.models import UserTopicProgress
from app.services import attempts as at
from app.services import plan as pl
from app.services import progress
from app.services import test_builder as tb


def _right(snap):
    t, a = snap["type"], snap["answer"]
    return {"single": lambda: a["keys"][0], "multiple": lambda: a["keys"], "matching": lambda: a["pairs"],
            "open": lambda: a["value"]}[t]()


def _stage(a, wrong_topics, dk_topics=()):
    snaps = at._snapshots(a)
    ans = []
    for p in at.active_positions(a):
        snap, _sid, tid = snaps[p]
        if tid in dk_topics:
            ans.append({"pos": p, "v": None, "dk": 1, "at": 1})
        elif tid in wrong_topics:
            ans.append({"pos": p, "v": "__xato__" if snap["type"] == "open" else ([] if snap["type"] != "single" else -1), "at": 1})
        else:
            ans.append({"pos": p, "v": _right(snap), "at": 1})
    at.save_answers(a, ans)
    at.finish(a, stage=a.stage)
    return {snaps[p][2]: snaps[p][1] for p in at.active_positions(a)}


def test_bosqichlar_mavzular_va_reja(app):
    with app.app_context():
        uid = demo_user("user").id
        spec = tb.build(uid, "diagnostic")
        a = at.create(uid, spec)
        snaps = at._snapshots(a)
        first = [snaps[p][2] for p in at.active_positions(a)]
        assert len(first) == len(set(first)) >= 3                           # har mavzudan bitta
        later = {snaps[p][2] for p in range(len(snaps)) if p not in at.active_positions(a)}
        assert later <= set(first)                                         # keyingi bosqichlar — o'sha mavzular
        t_easy, t_dk, t_mid = first[0], first[1], first[2]
        lesson_of = _stage(a, {t_easy}, {t_dk})                            # 1-bosqich: biri xato, biri «Bilmayman»
        assert a.stage == 2
        second = {snaps[p][2] for p in at.active_positions(a)}
        assert t_easy not in second and t_dk not in second and t_mid in second
        _stage(a, {t_mid})                                                 # 2-bosqich: t_mid xato
        if a.status == "in_progress":
            third = {snaps[p][2] for p in at.active_positions(a)}
            assert t_mid not in third
            _stage(a, set())                                               # 3-bosqich: hammasi to'g'ri
        assert a.status == "submitted"

        levels = at.diagnostic_levels(a)
        assert levels[t_easy]["level"] == levels[t_dk]["level"] == 0 and levels[t_mid]["level"] == 1
        solid = [tid for tid, t in levels.items() if t["solid"]]
        rows = {p.topic_id: p for p in db.session.scalars(select(UserTopicProgress).where(UserTopicProgress.user_id == uid))}
        for tid in solid:
            assert rows[tid].status == "solid" and "diagnostic" in rows[tid].flags
        # O'tmagan mavzu: 1-bosqichdagi to'g'ri javob darsi rejadan chiqdi
        assert progress.skipped(rows[t_mid]) == {lesson_of[t_mid]} and rows[t_mid].status == "learn"
        assert t_easy not in rows or not progress.skipped(rows[t_easy])
        # Reja: mustahkam mavzular chiqarilgan, darsi «diagnostikada o'tildi»
        p = pl.build(db.session.get(type(demo_user("user")), uid))
        assert {x["id"] for x in p.excluded} == set(solid)
        mid = next(t for t in p.topics if t["id"] == t_mid)
        assert any(lesson["diag"] and lesson["ok"] for lesson in mid["lessons"])
        assert tb.current_lesson(uid) != lesson_of[t_mid] or tb.current_topic(uid) != t_mid


def test_hisobot_sahifasi(app, client):
    with app.app_context():
        uid = demo_user("user").id
        a = at.create(uid, tb.build(uid, "diagnostic"))
        while a.status == "in_progress":
            _stage(a, set())
    html = client.get("/app/diagnostika/natija").get_data(as_text=True)
    assert "Mavzular bo‘yicha xulosa" in html and "Mustahkam — rejadan chiqarildi" in html
    assert "Savollar va javoblaringiz" in html


def test_taklif_sahifasi_ogohlantiradi(client):
    html = client.get("/app/diagnostika").get_data(as_text=True)
    assert "har mavzudan bittadan savol" in html and "o‘quv rejadan chiqariladi" in html


def test_diagnostikada_qisman_ball_yoq():
    from app.services import scoring
    assert scoring.grade_in("diagnostic", "matching", {"pairs": [0, 1, 2, 3]}, [0, 1, 2, 0]) == 0      # 75% — xato
    assert scoring.grade_in("diagnostic", "multiple", {"keys": [0, 2]}, [0]) == 0
    assert scoring.grade_in("diagnostic", "multiple", {"keys": [0, 2]}, [0, 2]) == 100
    assert scoring.grade_in("weekly", "matching", {"pairs": [0, 1, 2, 3]}, [0, 1, 2, 0]) == 75       # boshqa testlarda qisman

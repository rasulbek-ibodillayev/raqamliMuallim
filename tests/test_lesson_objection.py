"""Dars oqimi testi natijasida e'tiroz (21.12): "dars:<kichik mavzu>:<savol>" havolasi, faqat o'ziga berilgan savolga,
bitta savolga bitta; ekspert navbatiga tushadi va qaror qabul qilinadi (urinish yo'q — attempt_id NULL)."""
import pytest
from sqlalchemy import select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import LessonState, Objection, Question
from app.services import lesson_flow as lf
from app.services import objection_review as rv
from app.services import objections as ob
from tests.conftest import JSON, read_all
from tests.test_lesson_mix import _with_kinds


def _finish(uid, sid):
    """Testni boshlab, barcha savollarga «Bilmayman» — natija sahifasi, hammasi xato."""
    lf.screen(uid, sid)
    read_all(uid, sid)
    lf.act(uid, sid, MultiDict({"action": "test"}))
    n = len(db.session.get(LessonState, (uid, sid)).data["qs"])
    for _ in range(n):
        lf.act(uid, sid, MultiDict({"action": "javob", "bilmayman": "1"}))
    return lf.screen(uid, sid)


@pytest.mark.usefixtures("fresh_content")
def test_dars_testi_paytida_etiroz(app, as_role):
    """22.12: e'tiroz tugmasi savolning o'zida ham; to'g'ri javob oshkor bo'lmaydi, test davom etadi, natijada ham belgilangan."""
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, sid, _s2 = _with_kinds()
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
        v = lf.screen(uid, sid)
        ref, qid, n = v["ref"], v["question"]["id"], v["n"]
        assert ref == f"dars:{sid}:{qid}" and v["objected"] is False
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "E’tiroz bildirish" in html and ref in html and "Savol matnida xato bor" in html and "Mening javobim ham to‘g‘ri" not in html
    assert c.post("/app/etiroz", data={"question": ref, "reason": "unclear", "note": "matn chala"}, headers=JSON).json["ok"]
    assert c.post("/app/etiroz", data={"question": ref, "reason": "unclear"}, headers=JSON).status_code == 422       # bittadan ortiq emas
    with app.app_context():
        v = lf.screen(uid, sid)
        assert v["stage"] == "test" and v["i"] == 0 and v["question"]["id"] == qid and v["objected"] is True
        for _ in range(n):
            lf.act(uid, sid, MultiDict({"action": "javob", "dk": "1"}))
        assert [r["objected"] for r in lf.screen(uid, sid)["results"]] == [True] + [False] * (n - 1)


@pytest.mark.usefixtures("fresh_content")
def test_dars_testi_natijasida_etiroz(app, as_role):
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, sid, sid2 = _with_kinds()
        v = _finish(uid, sid)
        assert v["stage"] == "result" and v["results"] and not any(r["ok"] for r in v["results"])
        first = v["results"][0]
        qid = int(first["ref"].rsplit(":", 1)[1])
        assert first["ref"] == f"dars:{sid}:{qid}" and first["objected"] is False
        other = db.session.scalar(select(Question.id).where(Question.subtopic_id == sid2))
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "E’tiroz bildirish" in html and f'dars:{sid}:{qid}' in html and 'action="/app/etiroz"' in html
    r = c.post("/app/etiroz", data={"question": first["ref"], "reason": "wrong_key", "note": "javob 8 emas"}, headers=JSON)
    assert r.status_code == 200 and r.json["ok"]
    with app.app_context():
        o = db.session.scalar(select(Objection))
        assert (o.user_id, o.question_id, o.attempt_id, o.status, o.reason) == (uid, qid, None, "review", "wrong_key")
        assert lf.screen(uid, sid)["results"][0]["objected"] is True
    assert "E’tiroz yuborildi" in c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    # Ikkinchi marta, boshqa darsdagi (berilmagan) savol, buzuq havolalar — rad
    for bad in (first["ref"], f"dars:{sid}:{other}", f"dars:{sid2}:{qid}", "dars:x:1", "dars:1", f"dars:{sid}:{qid}:9"):
        assert c.post("/app/etiroz", data={"question": bad, "reason": "other"}, headers=JSON).status_code == 422, bad
    assert as_role("expert").get("/ekspert/").status_code == 200
    with app.app_context():
        assert db.session.scalar(select(Objection).where(Objection.question_id == qid)).attempt_id is None
        eid = demo_user("expert").id
        assert rv.decide(qid, eid, "reject", "Javob to‘g‘ri: 8 xonali") == 0
        o = db.session.scalar(select(Objection))
        assert o.status == "rejected" and ob.mine(uid)[0]["verdict"] == "Javob to‘g‘ri: 8 xonali"
        h = rv.history()
        assert [(x["qid"], x["accepted"], x["verdict"], x["lesson"]) for x in h] == [(qid, False, "Javob to‘g‘ri: 8 xonali", True)]
        assert rv.history_count() == 1 and rv.history(areas=set()) == []
    # 21.12: ekspert sahifasida javob berilganlar saqlanadi — «Ko‘rib chiqilgan» bo'limi
    e = as_role("expert")
    page = e.get("/ekspert/etirozlar").get_data(as_text=True)
    assert "Ko‘rib chiqiladigan e’tiroz yo‘q" in page and "Ko‘rib chiqilgan" in page
    page = e.get("/ekspert/etirozlar?bolim=yopilgan").get_data(as_text=True)
    assert "Javob to‘g‘ri: 8 xonali" in page and "Rad etildi" in page and "javob 8 emas" in page

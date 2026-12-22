"""Dars testi tiplar bo'yicha (21.12): har tipdan Oson, O'rta, Qiyin; daraja yetishmasa qo'shni darajadan va AI so'rovi;
yangi tip nazariyasiz yuklanadi; ekspert tanlagan tip qayta yuklashda saqlanadi."""
import pytest
from sqlalchemy import select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import Job, LessonState, Question
from app.services import flow_content as fc
from app.services import lesson_flow as lf
from tests.conftest import read_all
from tests.test_lesson_flow import _q, _setup


def test_tip_harflari():
    assert [lf.tip_letter(i) for i in (0, 1, 25, 26)] == ["A", "B", "Z", "T27"]


@pytest.mark.usefixtures("fresh_content")
def test_yetishmagan_daraja_qoshnidan_va_ai(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        a, b = lf.types_of(sid)
        for q in db.session.scalars(select(Question).where(Question.ptype_id == a.id, Question.difficulty == "hard")):
            q.difficulty = "medium"                                    # A tipda qiyin savol qolmadi
        db.session.commit()
        lf.screen(uid, sid)
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
        qs = [db.session.get(Question, q) for q in db.session.get(LessonState, (uid, sid)).data["qs"]]
        assert len(qs) == len({q.id for q in qs}) == 6
        assert [q.ptype_id for q in qs] == [a.id] * 3 + [b.id] * 3
        assert [q.difficulty for q in qs[:3]] == ["easy", "medium", "medium"]      # qiyin o'rniga — boshqa o'rta savol
        keys = set(db.session.scalars(select(Job.key).where(Job.kind == "ai_tur_savol")))
        assert f"ai_tur:{a.id}:hard" in keys and f"ai_tur:{b.id}:hard" not in keys


@pytest.mark.usefixtures("fresh_content")
def test_yangi_tip_nazariyasiz_va_ekspert_tipi_saqlanadi(app, as_role):
    as_role("user")
    with app.app_context():
        _tid, (sid, _s2), doc = _setup()
        doc["darslar"][0]["turlar"].append({"nom": "Yangi tip", "savollar": [_q(f"Y-{i}", f"y{i}", level=lv)
                                                                            for i, lv in enumerate(lf.LEVELS)]})
        assert fc.validate(doc) == []                                 # nazariya va usullar ixtiyoriy, 3 ta savol yetarli
        fc.load(doc)
        a, b, c = lf.types_of(sid)
        assert c.title == "Yangi tip" and c.theory == [] and c.methods == []
        q = db.session.scalar(select(Question).where(Question.text == "Y-0"))
        q.ptype_id, q.data = a.id, {**q.data, fc.EDITED: True}         # ekspert boshqa tipga o'tkazdi
        db.session.commit()
        fc.load(doc)
        assert db.session.scalar(select(Question.ptype_id).where(Question.text == "Y-0")) == a.id
        short = {"darslar": [{"kod": "T.01", "turlar": [{"nom": "Kam", "savollar": [_q("K-0", "k"), _q("K-1", "k")]}]}]}
        assert any("kamida 3 ta savol" in e for e in fc.validate(short))


@pytest.mark.usefixtures("fresh_content")
def test_attestatsiya_savolining_tipi_va_darajasi(app, as_role):
    """21.12: attestatsiya savoli kartasida ham tip va daraja; tipi data.att.tur da (0 dan), savol tip qatoriga qo'shilmaydi."""
    with app.app_context():
        _tid, (sid, _s2), doc = _setup()
        doc["darslar"][0]["attestatsiya"] = {"manba": "Attestatsiya, 2026", "tur": 0, **_q("Att-0", "42")}
        fc.load(doc)
        a, b = lf.types_of(sid)
        att = lf.attestation(sid)
        assert lf._type_of(att).id == a.id                            # 0 — A tip
        aid, bid = att.id, b.id
    e = as_role("expert")
    html = e.get(f"/ekspert/dars/{sid}/savollar").get_data(as_text=True)
    card = html[html.index(f'id="q{aid}"'):]
    card = card[:card.index("</article>")]
    assert 'name="ptype"' in card and 'name="level"' in card and f'value="{a.id}" selected' in card
    e.post(f"/ekspert/dars/savol/{aid}", data={"action": "tip", "ptype": str(bid), "level": "hard"})
    with app.app_context():
        att = db.session.get(Question, aid)
        assert att.data["att"]["tur"] == 1 and att.difficulty == "hard" and att.ptype_id is None and att.data[fc.EDITED]
        assert lf._type_of(att).id == bid
        fc.load(doc)                                                  # qayta yuklash ekspert tanlovini bosib ketmaydi
        assert db.session.get(Question, aid).data["att"]["tur"] == 1

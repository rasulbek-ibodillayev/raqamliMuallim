"""Yangi attestatsiya savollari (09.12): yuklash → AI → ekspert navbati → bank; masala turlari muharriri; tahlil."""
import io
from datetime import date

import pytest
from sqlalchemy import func, select
from werkzeug.datastructures import FileStorage

from app.cli import demo_user
from app.extensions import db
from app.models import AttResult, AttUpload, AuditLog, ProblemType, Question, Subtopic
from app.services import att_intake as ai
from app.services import flow_content as fc
from app.services import lesson_flow as lf
from tests.test_lesson_flow import _setup, _type


class FakeAI:
    """att_intake._post o'rnida: so'rovlarni yozib boradi, oldindan berilgan javoblarni qaytaradi."""

    def __init__(self, items=None, relevance=None):
        self.calls, self.items, self.relevance = [], items or [], relevance or {}

    def __call__(self, path, body, timeout=15):
        self.calls.append((path, body))
        if path == "/v1/manbalar":
            return {"fayl": "yangi_2026-10.pdf"}
        if path == "/v1/manbalar/ishlash":
            return {"savollar": len(self.items), "xatolar": []}
        if path.startswith("/v1/attestatsiya?dan="):
            after = int(path.rsplit("=", 1)[1])
            return {"savollar": [x for x in self.items if x["id"] > after]}
        if path == "/v1/dolzarblik":
            return {"darslar": self.relevance}
        raise AssertionError(path)


def _item(i, code, text, opts=("1", "2", "3", "4"), key="B", ai_ans=None, **kw):
    return {"id": i, "qtype": "single", "text": text, "options": list(opts), "key": key, "ai": ai_ans, "verdict": None,
            "flags": [], "image": None, "topic_code": code.rsplit(".", 1)[0], "lesson_code": code, "lesson_score": 0.9,
            "session": "2026-10", "kind": "attestatsiya", **kw}


@pytest.mark.usefixtures("fresh_content")
def test_yuklash_ishlash_navbat_va_bank(app, as_role, monkeypatch):
    with app.app_context():
        tid, (sid, sid2), _doc = _setup()
        pt_a = lf.types_of(sid)[0]
        sample = db.session.scalar(select(Question).where(Question.ptype_id == pt_a.id))
        fake = FakeAI(items=[
            _item(1, "T.01", sample.text + " ", opts=sample.data.get("options") or ()),   # takror
            _item(2, "T.01", "Butunlay yangi savol: 7 · 8 nechaga teng?", opts=("54", "56", "58", "64"), key="B",
                  ai_ans={"keys": [1]}),
            _item(3, "T.02", "Kalitsiz savol: 2 + 2?", key=None, ai_ans={"keys": [3]}),
            _item(4, "YOQ.01", "Darsi topilmagan savol", key=None, ai_ans=None),          # kalitsiz va joysiz
            _item(5, "T.01", "Kalit va AI farqli savol: 3 · 3?", opts=("6", "9", "12", "33"), key="A", ai_ans={"keys": [1]}),
        ], relevance={"T.01": 1.0, "T.02": 0.25})
        monkeypatch.setattr(ai, "_post", fake)
    admin = as_role("admin")
    r = admin.post("/admin/attestatsiya", data={"fayl": FileStorage(io.BytesIO(b"%PDF-1.4 test"), "Attestatsiya 2026.pdf"),
                                                "sessiya": "2026-10", "tur": "attestatsiya"}, content_type="multipart/form-data")
    assert r.status_code == 302
    with app.app_context():
        up = db.session.scalar(select(AttUpload))
        assert (up.stored_name, up.status, up.session) == ("yangi_2026-10.pdf", "navbat", "2026-10")
        assert fake.calls[0][1]["tur"] == "attestatsiya" and fake.calls[0][1]["base64"]
        rep = ai.process(up.id)                                   # fon vazifasi
        assert rep["import"]["qoshildi"] == 3 and rep["import"]["takror"] == 1 and rep["import"]["joysiz"] == 1
        up = db.session.get(AttUpload, up.id)
        assert up.status == "tayyor"
        assert db.session.get(Subtopic, sid).relevance == 100 and db.session.get(Subtopic, sid2).relevance == 25
        qs = db.session.scalars(ai.queue_query()).all()
        assert [q.sig for q in qs][0] == "att:5"                   # kalit va AI farqli — birinchi
        assert {q.sig for q in qs} == {"att:2", "att:3", "att:5"}
        q3 = next(q for q in qs if q.sig == "att:3")
        assert q3.answer == {"keys": [3]} and q3.data[ai.SRC]["key_src"] == "ai"
        assert ai.import_new()["qoshildi"] == 0                    # kursor: qayta olinmaydi
        q2 = next(q for q in qs if q.sig == "att:2")
        qid2, qid5 = q2.id, next(q.id for q in qs if q.sig == "att:5")
    expert = as_role("expert")
    html = expert.get("/ekspert/attestatsiya").get_data(as_text=True)
    assert "Kalit va AI javobi farqli" in html and "Butunlay yangi savol" in html
    r = expert.post(f"/ekspert/attestatsiya/{qid2}", data={"action": "approve", "text": "7 · 8 = ?", "opt": ["54", "56", "58", "64"],
                                                          "right": "1", "subtopic": str(sid), "ptype": "none",
                                                          "steps": "7 · 8 ni hisoblang\n56"}, headers={"Accept": "application/json"})
    assert r.status_code == 200 and r.get_json()["ok"]
    r = expert.post(f"/ekspert/attestatsiya/{qid5}", data={"action": "reject"}, headers={"Accept": "application/json"})
    assert r.get_json()["ok"]
    with app.app_context():
        q = db.session.get(Question, qid2)
        assert (q.status, q.text, q.ptype_id, q.answer) == ("approved", "7 · 8 = ?", None, {"keys": [1]})
        assert q.data["steps"] == ["7 · 8 ni hisoblang", "56"] and q.data[ai.SRC]["session"] == "2026-10"
        assert db.session.get(Question, qid5) is None
        s = ai.stats()
        assert s["approved"] == 1 and s["review"] == 1 and s["gaps"][0][1] == "T.01"


def test_javob_shakllari():
    assert ai._norm_answer("B", 4) == {"keys": [1]}
    assert ai._norm_answer(["A", "c"], 4) == {"keys": [0, 2]}
    assert ai._norm_answer({"keys": [2]}, 4) == {"keys": [2]}
    assert ai._norm_answer("45", 0) == {"value": "45"} and ai._norm_answer({"value": " x "}, 0) == {"value": "x"}
    assert ai._norm_answer("F", 4) is None and ai._norm_answer(None, 4) is None


@pytest.mark.usefixtures("fresh_content")
def test_tur_tasnifi(app):
    with app.app_context():
        _tid, (sid, _), _doc = _setup()
        pt = lf.types_of(sid)[1]
        q = db.session.scalar(select(Question).where(Question.ptype_id == pt.id))
        got, score = ai.classify(sid, ai._grams(q.text, q.data))
        assert got == pt.id and score > 0.9
        assert ai.classify(sid, ai._grams("Mutlaqo boshqa mavzudagi uzun savol matni", {}))[0] is None


@pytest.mark.usefixtures("fresh_content")
def test_tur_muharriri_qulf_va_qoralama(app, as_role):
    with app.app_context():
        _tid, (sid, _), doc = _setup()
        pt = lf.types_of(sid)[0]
        ptid = pt.id
    expert = as_role("expert")
    assert expert.get("/ekspert/turlar").status_code == 200
    r = expert.post(f"/ekspert/tur/{ptid}", data={"title": "Ekspert nomi", "kind": "hisob", "t0_title": "Sarlavha",
                                                  "t0_body": "Ekspert matni", "methods": "1-usul\nqadam a\nqadam b\n\n2-usul\nqadam c"},
                    headers={"Accept": "application/json"})
    assert r.get_json()["ok"], r.get_json()
    with app.app_context():
        pt = db.session.get(ProblemType, ptid)
        assert pt.locked and pt.title == "Ekspert nomi" and len(pt.methods) == 2 and pt.theory[0]["data"]["body"] == "Ekspert matni"
        fc.load(doc)                                                  # qayta yuklash ekspert matnini bosib ketmaydi
        pt = db.session.get(ProblemType, ptid)
        assert pt.title == "Ekspert nomi" and pt.theory[0]["data"]["body"] == "Ekspert matni"
    # yangi tur — qoralama: o'quvchiga ko'rinmaydi, savolsiz ochib bo'lmaydi
    r = expert.post("/ekspert/turlar/yangi", data={"subtopic": str(sid), "title": "Yangi tur", "kind": "bilim"})
    new_id = int(r.headers["Location"].rsplit("/", 1)[1])
    with app.app_context():
        assert new_id not in [t.id for t in lf.types_of(sid)]
        fc.load(doc)
        assert db.session.get(ProblemType, new_id) is not None       # bazada yaratilgan tur qayta yuklashda o'chmaydi
    r = expert.post(f"/ekspert/tur/{new_id}", data={"title": "Yangi tur", "kind": "bilim", "t0_title": "T", "t0_body": "Matn",
                                                   "methods": "Usul\nqadam"}, headers={"Accept": "application/json"})
    assert r.status_code == 422 and "draft" in r.get_json()["errors"]


@pytest.mark.usefixtures("fresh_content")
def test_muharrir_qadamlarni_saqlaydi_va_oqim_bosib_ketmaydi(app, as_role):
    with app.app_context():
        _tid, (sid, _), doc = _setup()
        q = db.session.scalar(select(Question).where(Question.sig.like("oqim:T.01:%")).order_by(Question.id))
        qid, sub = q.id, db.session.get(Subtopic, sid)
        from app.models import Topic
        t = db.session.get(Topic, sub.topic_id)
        form = {"id": str(qid), "topic": str(t.section_id), "lesson": str(t.id), "subtopic": str(sid), "level": "O‘rta",
                "kind": "ochiq" if q.type == "open" else "yopiq", "format": "matn", "time": "60", "text": "Tahrirlangan matn",
                "why": "izoh", "answer": "j0", "opt": q.data.get("options") or [], "right": "0", "steps": "birinchi\nikkinchi\nuchinchi"}
    expert = as_role("expert")
    r = expert.post("/ekspert/savol", data=form, headers={"Accept": "application/json"})
    assert r.get_json()["ok"], r.get_json()
    with app.app_context():
        q = db.session.get(Question, qid)
        assert q.data["steps"] == ["birinchi", "ikkinchi", "uchinchi"] and q.data[fc.EDITED] is True
        fc.load(doc)
        q = db.session.get(Question, qid)
        assert q.text == "Tahrirlangan matn" and q.status == "approved" and q.ptype_id is not None


@pytest.mark.usefixtures("fresh_content")
def test_ekspert_yangi_dars_va_ai_tur_qoralamasi(app, as_role, monkeypatch):
    from app.services import ai_tutor
    with app.app_context():
        tid, (sid, _), _doc = _setup()
        for i in range(2):
            db.session.add(Question(subtopic_id=sid, type="open", difficulty="medium", text=f"Yangi tur savoli {i}", data={},
                                    answer={"value": str(i)}, source="att", status="approved", sig=f"att:{100 + i}"))
        db.session.commit()
        from app.models import Topic
        topic = db.session.get(Topic, tid)
        topic.code = "T"
        db.session.commit()
    monkeypatch.setattr(ai_tutor, "_post", lambda path, body, timeout=15: {
        "nom": "Yangi tur", "tur": "hisob", "nazariya": "Qisqa nazariya", "usullar": [{"nom": "U", "qadamlar": ["a", "b"]}]})
    expert = as_role("expert")
    r = expert.post(f"/ekspert/turlar/ai/{sid}")
    assert r.status_code == 302
    with app.app_context():
        pt = db.session.scalar(select(ProblemType).where(ProblemType.title == "Yangi tur"))
        assert pt.is_draft and pt.origin == "baza" and pt.position >= 100
        assert db.session.scalar(select(func.count()).where(Question.ptype_id == pt.id)) == 2
    r = expert.post("/ekspert/darslar/yangi", data={"topic": str(tid), "title": "Yangi dars"})
    assert r.status_code == 302
    with app.app_context():
        assert db.session.scalar(select(Subtopic.code).where(Subtopic.title == "Yangi dars")) == "T.E1"


def test_oqituvchi_natijasi_va_tahlil(app, client, as_role):
    r = client.post("/app/attestatsiya-natija", data={"sana": "2026-11-20", "ball": "78", "otdi": "ha", "savollar": "Savol 1"},
                    headers={"Accept": "application/json"})
    assert r.get_json()["ok"]
    assert client.post("/app/attestatsiya-natija", data={"sana": "2099-01-01", "ball": "120"},
                       headers={"Accept": "application/json"}).status_code == 422
    with app.app_context():
        row = db.session.scalar(select(AttResult))
        assert (row.score, row.passed, row.exam_date, row.questions) == (78, True, date(2026, 11, 20), "Savol 1")
    admin = as_role("admin")
    html = admin.get("/admin/attestatsiya/tahlil").get_data(as_text=True)
    assert "O‘qituvchilar natijasi" in html and "78%" in html
    assert admin.get("/admin/attestatsiya").status_code == 200
    assert ai._pearson([50, 60, 70, 80], [55, 66, 72, 85]) > 0.9


@pytest.mark.usefixtures("fresh_content")
def test_tur_muharriri_barcha_bloklar_va_nomlar(app, as_role, monkeypatch):
    from app import views
    with app.app_context():
        tid, (sid, _), doc = _setup()
        pt = lf.types_of(sid)[0]
        pt.theory = pt.theory + [{"kind": "table", "data": {"title": "J", "head": ["a", "b"], "rows": [["1", "2"]]}},
                                 {"kind": "sandbox", "data": {"lang": "js", "code": "console.log(1)\n", "title": "K"}},
                                 {"kind": "quiz", "data": {"type": "choice", "question": "?", "options": ["x", "y"], "answer": 0}}]
        db.session.commit()
        ptid = pt.id
    import app.views.expert as ev
    monkeypatch.setattr(ev, "_render_svg", lambda code: "<svg>ok</svg>")
    expert = as_role("expert")
    html = expert.get(f"/ekspert/tur/{ptid}").get_data(as_text=True)
    assert "a | b" in html and "console.log(1)" in html
    r = expert.post(f"/ekspert/tur/{ptid}", data={
        "title": "T", "kind": "hisob", "t0_title": "S", "t0_body": "Matn", "t0_pos": "1",
        "t1_title": "J2", "t1_rows": "c | d\n3 | 4\n5", "t1_head": "1", "t1_pos": "4",
        "t2_title": "K", "t2_lang": "python", "t2_code": "print(2)", "t2_pos": "2",
        "t3_question": "Savol?", "t3_options": "p\nq\nr", "t3_answer": "2", "t3_pos": "3",
        "new_kind": "mermaid", "new_title": "Sx", "new_code": "flowchart LR\n A --> B",
        "methods": "U\nq1\nq2"}, headers={"Accept": "application/json"})
    assert r.get_json()["ok"], r.get_json()
    with app.app_context():
        th = db.session.get(ProblemType, ptid).theory
        assert [b["kind"] for b in th] == ["text", "sandbox", "quiz", "table", "mermaid"]
        assert th[3]["data"]["head"] == ["c", "d"] and th[3]["data"]["rows"] == [["3", "4"], ["5", ""]]
        assert th[1]["data"]["code"] == "print(2)\n" and th[2]["data"]["answer"] == 2 and th[4]["data"]["svg"] == "<svg>ok</svg>"
        assert fc.validate({"darslar": [{"kod": "T.01", "turlar": [{**_type("v"), "nazariya": th}]}]}) == []
        from app.models import Topic
        topic_id = db.session.get(Subtopic, sid).topic_id
    r = expert.post("/ekspert/nom", data={"kind": "lesson", "id": str(sid), "title": "Ekspert dars nomi"})
    assert r.status_code == 302
    r = expert.post("/ekspert/nom", data={"kind": "topic", "id": str(topic_id), "title": "Ekspert mavzu nomi"})
    with app.app_context():
        assert db.session.get(Subtopic, sid).title == "Ekspert dars nomi"
        assert db.session.get(Topic, topic_id).title == "Ekspert mavzu nomi"
        assert db.session.scalar(select(func.count()).where(AuditLog.action == "title_edit")) == 2

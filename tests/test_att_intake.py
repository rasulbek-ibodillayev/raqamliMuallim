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
    # 19.12: attestatsiya savollari «Ekspert nazorati»da (alohida sahifa olib tashlandi)
    html = "".join(expert.get(f"/ekspert/navbat?sahifa={n}").get_data(as_text=True) for n in range(1, 4))
    assert "Fayldagi kalit AI javobi bilan farq qiladi" in html and "Attestatsiya savoli" in html
    r = expert.post(f"/ekspert/navbat/{qid2}", data={"action": "approve", "text": "7 · 8 = ?", "opt": ["54", "56", "58", "64"],
                                                    "right": "1"}, headers={"Accept": "application/json"})
    assert r.status_code == 200 and r.get_json()["ok"], r.get_data(as_text=True)
    r = expert.post(f"/ekspert/navbat/{qid5}", data={"action": "reject"}, headers={"Accept": "application/json"})
    assert r.status_code == 200
    with app.app_context():
        q = db.session.get(Question, qid2)
        assert (q.status, q.text, q.answer) == ("approved", "7 · 8 = ?", {"keys": [1]})
        assert q.data[ai.SRC]["session"] == "2026-10"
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
        ptid, old_methods = pt.id, pt.methods
    expert = as_role("expert")
    assert expert.get("/ekspert/mavzular").status_code == 200
    assert "Yechish usullari" not in expert.get(f"/ekspert/tur/{ptid}").get_data(as_text=True)
    assert expert.get("/ekspert/turlar").status_code == 301                 # eski manzil
    r = expert.post(f"/ekspert/tur/{ptid}", data={"title": "Ekspert nomi", "kind": "hisob", "t0_title": "Sarlavha",
                                                  "t0_body": "Ekspert matni", "methods": "1-usul\nqadam a\nqadam b\n\n2-usul\nqadam c"},
                    headers={"Accept": "application/json"})
    assert r.get_json()["ok"], r.get_json()
    with app.app_context():
        pt = db.session.get(ProblemType, ptid)
        assert pt.locked and pt.title == "Ekspert nomi" and pt.theory[0]["data"]["body"] == "Ekspert matni"
        assert pt.methods == old_methods                              # 20.12: usullar tahrirlanmaydi (formada yo'q)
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
    # 20.12: «Attestatsiya natijam» sahifasi olib tashlandi; ilgari yozilgan natijalar admin tahlilida qoladi
    assert client.get("/app/attestatsiya-natija").status_code == 301
    with app.app_context():
        from app.models import User
        uid = db.session.scalar(select(User.id).where(User.phone == "+998901234567"))
        ai.save_result(uid, date(2026, 11, 20), 78, True, "Savol 1")
        db.session.commit()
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


@pytest.mark.usefixtures("fresh_content")
def test_ekspert_tuzilma_va_dars_sahifasi(app, as_role):
    """18.12: bo'lim, mavzu, dars yaratish va tahrirlash; dars sahifasi — namuna, javob, usul qo'shish, savollarni
    tasdiqlash, o'chirish va turga ko'chirish."""
    from app.models import Section, Topic
    from app.services import spec_catalog
    with app.app_context():
        _tid, (sid, _), _doc = _setup()
        pt = lf.types_of(sid)[0]
        rq = Question(subtopic_id=sid, type="open", difficulty="medium", text="Yangi AI savoli", data={}, answer={"value": "5"},
                      source="ai", status="review", sig="ai:999")
        loose = Question(subtopic_id=sid, type="open", difficulty="medium", text="Turisiz savol", data={}, answer={"value": "7"},
                         source="att", status="review", sig="att:999")
        db.session.add_all([rq, loose])
        db.session.commit()
        ptid, rqid, lid = pt.id, rq.id, loose.id
    e = as_role("expert")
    r = e.post("/ekspert/bolimlar/yangi", data={"title": "Yangi bo‘lim"})
    assert r.status_code == 302
    with app.app_context():
        sec = db.session.scalar(select(Section).where(Section.title == "Yangi bo‘lim"))
        assert spec_catalog.expert_code(sec.code)
        sec_id = sec.id
    e.post("/ekspert/mavzular/yangi", data={"section": str(sec_id), "title": "Yangi mavzu"})
    e.post("/ekspert/nom", data={"kind": "section", "id": str(sec_id), "title": "Bo‘lim 2"})
    with app.app_context():
        t = db.session.scalar(select(Topic).where(Topic.title == "Yangi mavzu"))
        assert t.section_id == sec_id and t.is_published and spec_catalog.expert_code(t.code)
        assert db.session.get(Section, sec_id).title == "Bo‘lim 2"
    html = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)                # 20.12: usullar va «Tur qo'shish» yo'q
    assert "Masala turlari" not in html and "Yechish usullari" not in html and "Tur qo‘shish" not in html
    assert "Darsning barcha savollari" in html and f"/ekspert/dars/{sid}/savollar" in html
    html = e.get(f"/ekspert/dars/{sid}/savollar").get_data(as_text=True)
    assert "Yangi AI savoli" in html and "Turisiz savol" in html and "tasdiqlanmagan" in html
    assert e.get(f"/ekspert/savol?dars={sid}").status_code == 200
    assert e.post(f"/ekspert/tur/{ptid}/usul", data={"title": "Yangi usul", "steps": "a\nb"}).status_code == 404
    e.post(f"/ekspert/dars/savol/{rqid}", data={"action": "approve"})        # 21.12: tipsiz savol tasdiqlanmaydi
    with app.app_context():
        assert db.session.get(Question, rqid).status == "review"
    e.post(f"/ekspert/dars/savol/{rqid}", data={"action": "tip", "ptype": str(ptid), "level": "hard"})
    e.post(f"/ekspert/dars/savol/{rqid}", data={"action": "approve"})
    e.post(f"/ekspert/dars/savol/{lid}", data={"action": "tip", "ptype": "new", "level": "easy"})
    with app.app_context():
        q = db.session.get(Question, rqid)
        assert q.status == "approved" and (q.ptype_id, q.difficulty) == (ptid, "hard")
        new = db.session.get(ProblemType, db.session.get(Question, lid).ptype_id)
        assert new.subtopic_id == sid and new.title == "C tip" and new.origin == "baza" and new.id != ptid
    html = e.get(f"/ekspert/dars/{sid}/savollar").get_data(as_text=True)
    assert "A tip:" in html and "C tip:" in html and "Turga ko‘chirish" not in html and "Qiyin: " in html
    e.post(f"/ekspert/dars/savol/{lid}", data={"action": "delete"})
    with app.app_context():
        assert db.session.get(Question, lid) is None                         # tasdiqlanmagan attestatsiya savoli — o'chdi


def test_ekspert_tuzilmani_ochiradi_tartiblaydi_va_kochiradi(app, as_role):
    """19.12: savolli dars o'chirilsa savollari, turlari va urinishlari tanlangan darsga ko'chadi; darsli mavzu va mavzuli
    bo'lim o'chmaydi; ↑/↓ tartib; dars boshqa mavzuga «o'tilgan» belgisi bilan ko'chadi."""
    from app.models import Section, TestAttempt, Topic, UserTopicProgress
    with app.app_context():
        tid, (s1, s2), _doc = _setup()
        uid = demo_user("user").id
        db.session.add(TestAttempt(user_id=uid, kind="lesson", topic_id=tid, subtopic_id=s1, status="submitted"))
        db.session.add(UserTopicProgress(user_id=uid, topic_id=tid, status="learn", flags=[f"dars:{s2}", f"mtq:{s2}"],
                                         lesson_pct=0, fail_streak=0))
        sec_id = db.session.get(Topic, tid).section_id
        other = Topic(section_id=sec_id, title="Boshqa mavzu", code="T2", is_published=True, position=5)
        db.session.add(other)
        db.session.commit()
        other_id, n_q = other.id, db.session.scalar(select(func.count()).select_from(Question).where(Question.subtopic_id == s1))
    e = as_role("expert")
    r = e.post("/ekspert/tuzilma/ochirish", data={"kind": "lesson", "id": str(s1)}, headers={"Accept": "application/json"})
    assert r.status_code == 422                                               # savolli dars — ko'chadigan dars kerak
    r = e.post("/ekspert/tuzilma/ochirish", data={"kind": "topic", "id": str(tid)}, headers={"Accept": "application/json"})
    assert r.status_code == 422                                               # darsli mavzu o'chmaydi
    r = e.post("/ekspert/tuzilma/ochirish", data={"kind": "section", "id": str(sec_id)}, headers={"Accept": "application/json"})
    assert r.status_code == 422
    r = e.post("/ekspert/tuzilma/ochirish", data={"kind": "lesson", "id": str(s1), "target": str(s2)})
    assert r.status_code == 302
    with app.app_context():
        assert db.session.get(Subtopic, s1) is None
        assert db.session.scalar(select(func.count()).select_from(Question).where(Question.subtopic_id == s2)) == 2 * n_q
        assert len(lf.types_of(s2)) == 4 and {pt.origin for pt in lf.types_of(s2)[2:]} == {"baza"}
        assert db.session.scalar(select(TestAttempt.subtopic_id).where(TestAttempt.user_id == uid)) == s2
        assert db.session.scalar(select(AuditLog).where(AuditLog.action == "struct_delete", AuditLog.entity_id == "T.01"))
        db.session.add(Subtopic(topic_id=tid, title="Uchinchi", code="T.03", position=7))
        db.session.commit()
        s3 = db.session.scalar(select(Subtopic.id).where(Subtopic.code == "T.03"))
    e.post("/ekspert/tuzilma/tartib", data={"kind": "lesson", "id": str(s3), "step": "-1"})
    with app.app_context():
        assert list(db.session.scalars(select(Subtopic.code).where(Subtopic.topic_id == tid).order_by(Subtopic.position))) == ["T.03", "T.02"]
    r = e.post("/ekspert/tuzilma/kochirish", data={"kind": "lesson", "id": str(s2), "parent": str(other_id), "qaytish": "dars"})
    assert r.status_code == 302 and r.headers["Location"].endswith(f"/ekspert/dars/{s2}")      # 20.12: dars sahifasidan
    with app.app_context():
        assert db.session.get(Subtopic, s2).topic_id == other_id
        assert db.session.get(UserTopicProgress, (uid, tid)).flags == []
        assert db.session.get(UserTopicProgress, (uid, other_id)).flags == [f"dars:{s2}"]
        assert db.session.scalar(select(TestAttempt.topic_id).where(TestAttempt.user_id == uid)) == other_id
    e.post("/ekspert/tuzilma/ochirish", data={"kind": "lesson", "id": str(s3)})
    r = e.post("/ekspert/tuzilma/ochirish", data={"kind": "topic", "id": str(tid)})
    assert r.status_code == 302
    with app.app_context():
        assert db.session.get(Topic, tid) is None and db.session.get(Section, sec_id) is not None
    # 20.12: ko'chirish va o'chirish dars sahifasida; Mavzular ro'yxatida faqat ↑↓ va «Darsni ochish»
    html = e.get(f"/ekspert/mavzular?bolim={sec_id}&mavzu={other_id}").get_data(as_text=True)
    assert "Darsni o‘chirish" not in html and "Darsni ochish" in html and "Yuqoriga" in html
    html = e.get(f"/ekspert/dars/{s2}").get_data(as_text=True)
    assert "Darsni tahrirlash" in html and "Darsni o‘chirish" in html and "Mavzuga ko‘chirish" in html and "Savollar ko‘chadigan dars" in html


def test_namunaviy_savollar_fayli():
    """18.12: app/content/namuna_2026.json — har savol to'g'ri shaklda, javob variantlar ichida, rasmlari bor."""
    import json
    from pathlib import Path

    from app.services.content_import import check_question
    root = Path(__file__).resolve().parent.parent
    items = json.loads((root / "app" / "content" / "namuna_2026.json").read_text(encoding="utf-8"))
    assert len(items) == 109 and len({x["id"] for x in items}) == 109
    for it in items:
        q = {"type": "single", "difficulty": it["difficulty"], "text": it["text"], "data": it["data"], "answer": it["answer"]}
        assert not check_question(q), it["id"]
        assert 0 <= it["answer"]["keys"][0] < len(it["data"]["options"]) and len(it["qadamlar"]) >= 1
        if "image" in it["data"]:
            assert (root / "app" / "static" / it["data"]["image"]["src"]).exists(), it["id"]

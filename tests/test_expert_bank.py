"""Ekspert paneli bazada: savollar banki, muharrir (versiyalar), arxivlash, AI navbati, audit, rasm yuklash."""
import io

import pytest
from sqlalchemy import func, select

from app.extensions import db
from app.models import AttemptItem, AuditLog, Question, QuestionVersion, Section, Subtopic, Topic, User
from app.services import attempts, versions
from tests.conftest import JSON

PNG = b"\x89PNG\r\n\x1a\n" + b"\0" * 64


def _ids(app, sub="Rekursiya"):
    with app.app_context():
        s = db.session.scalar(select(Subtopic).where(Subtopic.title == sub))
        t = db.session.get(Topic, s.topic_id)
        return {"topic": str(t.section_id), "lesson": str(t.id), "subtopic": str(s.id)}


def _form(app, **kw):
    f = {**_ids(app), "level": "O‘rta", "kind": "yopiq", "format": "matn", "time": "60", "text": "Yangi savol?",
         "opt": ["A javob", "B javob", "", "C javob"], "right": ["3"], "why": "Izoh"}
    f.update(kw)
    return f


def _q(app, text):
    with app.app_context():
        q = db.session.scalar(select(Question).where(Question.text == text))
        db.session.expunge_all()
        return q


@pytest.fixture()
def expert(as_role):
    return as_role("expert")


def test_bank_page_cards_and_expert_control(app, expert):
    """19.12: «Savollar banki»da jadval, filtrlar, eksport/import tugmalari yo'q — «Ekspert nazorati» va «Savol yaratish»;
    «Ekspert nazorati» (avval «Tekshiruv navbati») — har qanday manbadagi tasdiqlanmagan savollar."""
    html = expert.get("/ekspert/").get_data(as_text=True)
    assert "Ekspert nazorati" in html and "Savol yaratish" in html and "Tekshiruv navbati" not in html
    assert "DNS serverning" not in html and "Excel import" not in html and "eksport.xlsx" not in html
    assert "darsda savollar yetarli emas" in html          # namunada ayrim darajalarda savol yo'q
    html = "".join(expert.get(f"/ekspert/navbat?sahifa={n}").get_data(as_text=True) for n in range(1, 6))
    assert "3A₁₆ sonini" in html and "DNS serverning" not in html        # faqat tasdiqlanmaganlar


def test_create_question_saves_version_and_audit(app, expert):
    r = expert.post("/ekspert/savol", data=_form(app), headers=JSON)
    assert r.json["ok"], r.json
    q = _q(app, "Yangi savol?")
    assert (q.type, q.difficulty, q.status, q.source) == ("single", "medium", "approved", "expert")
    assert q.data["options"] == ["A javob", "B javob", "C javob"] and q.answer == {"keys": [2]}   # bo'sh variant tashlandi
    assert q.time_limit_s == 60 and q.explanation == "Izoh"
    with app.app_context():
        assert db.session.scalar(select(func.count()).select_from(QuestionVersion).where(QuestionVersion.question_id == q.id)) == 1
        log = db.session.scalar(select(AuditLog).where(AuditLog.entity_id == str(q.id)))
        assert log.action == "create" and log.actor_id == db.session.scalar(select(User.id).where(User.role == "expert"))


@pytest.mark.parametrize("kw, field", [
    ({"subtopic": ""}, "subtopic"),
    ({"opt": ["faqat bitta", ""]}, "opt"),
    ({"right": []}, "opt"),
    ({"kind": "kop", "right": ["0"]}, "opt"),
    ({"kind": "ochiq"}, "answer"),
    ({"kind": "ochiq", "answer": "2,5"}, "answer"),              # kasr son va uzun matn — yopiq savol (22.12)
    ({"kind": "ochiq", "answer": "monitor"}, "answer"),
    ({"kind": "moslash", "left": ["a", ""], "right_txt": ["b", "c"]}, "pairs"),
    ({"time": "5"}, "time"),
    ({"level": "Juda qiyin"}, "level"),
])
def test_editor_validation(app, expert, kw, field):
    r = expert.post("/ekspert/savol", data=_form(app, **kw), headers=JSON)
    assert r.status_code == 422 and field in r.json["errors"]


def test_matching_and_open_questions(app, expert):
    r = expert.post("/ekspert/savol", headers=JSON, data=_form(
        app, kind="moslash", text="Moslang:", left=["HTTP", "FTP", ""], right_txt=["Veb", "Fayl", ""]))
    assert r.json["ok"]
    q = _q(app, "Moslang:")
    assert q.data["left"] == ["HTTP", "FTP"] and q.answer == {"pairs": [0, 1]}
    expert.post("/ekspert/savol", headers=JSON, data=_form(app, kind="ochiq", text="2+2?", answer="4", answer_alt="to‘rt, 4.0"))
    assert _q(app, "2+2?").answer == {"value": "4", "accept": ["to‘rt", "4.0"]}


def test_table_and_diagram_formats(app, expert):
    expert.post("/ekspert/savol", headers=JSON, data=_form(
        app, format="jadval", text="Jadval?", rows="2", cols="2", cell_1_1="x", cell_1_2="y", cell_2_1="", cell_2_2=""))
    assert _q(app, "Jadval?").data["table"] == {"rows": [["x", "y"]]}
    expert.post("/ekspert/savol", headers=JSON, data=_form(app, format="chizma", text="Sxema?", diagram="flowchart TD; A-->B"))
    assert _q(app, "Sxema?").data["diagram"] == "flowchart TD; A-->B"


def test_image_upload_checks_content(app, expert, tmp_path, monkeypatch):
    monkeypatch.setattr(app, "static_folder", str(tmp_path))
    bad = expert.post("/ekspert/savol", headers=JSON, content_type="multipart/form-data", data={
        **_form(app, format="rasm", text="Rasm?"), "image": (io.BytesIO(b"<svg onload=alert(1)>"), "x.png")})
    assert bad.status_code == 422 and "PNG" in bad.json["errors"]["text"]
    ok = expert.post("/ekspert/savol", headers=JSON, content_type="multipart/form-data", data={
        **_form(app, format="rasm", text="Rasm?", image_alt="Sxema"), "image": (io.BytesIO(PNG), "../../evil.svg")})
    assert ok.json["ok"]
    src = _q(app, "Rasm?").data["image"]["src"]
    assert src.startswith("uploads/q/") and src.endswith(".png") and ".." not in src
    assert (tmp_path / src).read_bytes() == PNG


def test_edit_bumps_version_and_keeps_history(app, expert):
    expert.post("/ekspert/savol", data=_form(app), headers=JSON)
    q = _q(app, "Yangi savol?")
    html = expert.get(f"/ekspert/savol?id={q.id}").get_data(as_text=True)
    assert "Savolni tahrirlash" in html and f'name="id" value="{q.id}"' in html
    r = expert.post("/ekspert/savol", headers=JSON, data=_form(app, id=str(q.id), text="Tahrirlangan savol?"))
    assert r.json["ok"]
    with app.app_context():
        q2 = db.session.get(Question, q.id)
        assert q2.version == 2 and q2.text == "Tahrirlangan savol?"
        snaps = db.session.scalars(select(QuestionVersion.snapshot).where(QuestionVersion.question_id == q.id)
                                   .order_by(QuestionVersion.version)).all()
        assert snaps[0]["text"] == "Yangi savol?" and snaps[1] is None       # joriy versiya matni takrorlanmaydi
        assert [s["text"] for _v, s in sorted(versions.all_of(q.id).items())] == ["Yangi savol?", "Tahrirlangan savol?"]
        log = db.session.scalar(select(AuditLog.data).where(AuditLog.action == "update", AuditLog.entity_id == str(q.id)))
        assert log == {"version": 2, "status": "approved", "changed": ["text"]}
    # O'zgarishsiz saqlash versiyani oshirmaydi
    expert.post("/ekspert/savol", headers=JSON, data=_form(app, id=str(q.id), text="Tahrirlangan savol?"))
    with app.app_context():
        assert db.session.get(Question, q.id).version == 2
    assert expert.get("/ekspert/savol?id=999999").status_code == 404


def test_delete_archives_and_hides_from_tests(app, expert, client):
    q = _q(app, "DNS serverning asosiy vazifasi qaysi?")
    assert expert.post(f"/ekspert/savollar/{q.id}/ochirish", headers=JSON).json["ok"]
    assert "DNS serverning" not in expert.get(f"/ekspert/dars/{q.subtopic_id}/savollar").get_data(as_text=True)
    with app.app_context():
        assert db.session.get(Question, q.id).status == "archived"
        uid = db.session.scalar(select(User.id).where(User.role == "user"))
        picked = attempts.pick_questions(uid, {q.subtopic_id: 10})
        assert q.id not in [p.question_id for p in picked]
        # Holatni qaytarish (umumiy namunaviy kontent boshqa testlar uchun)
        db.session.get(Question, q.id).status = "approved"
        db.session.commit()


def test_queue_approve_with_edits(app, expert):
    q = _q(app, "FF₁₆ soni o‘nlik sanoq sistemasida nechaga teng?")
    r = expert.post(f"/ekspert/navbat/{q.id}", headers=JSON, data={
        "action": "approve", "text": "FF₁₆ soni o‘nlikda nechaga teng?", "opt": ["255", "256", "", "240"], "right": ["0"]})
    assert r.json["ok"], r.json
    with app.app_context():
        q2 = db.session.get(Question, q.id)
        assert q2.status == "approved" and q2.version == 2 and q2.data["options"] == ["255", "256", "240"]
        q2.status, q2.text, q2.version, q2.data = "review", q.text, 1, q.data      # namunani tiklash
        db.session.execute(QuestionVersion.__table__.delete().where(QuestionVersion.question_id == q.id,
                                                                     QuestionVersion.version == 2))
        db.session.commit()
    # Tasdiqlangan yoki AI'dan bo'lmagan savol navbat orqali o'zgarmaydi
    other = _q(app, "DNS serverning asosiy vazifasi qaysi?")
    assert expert.post(f"/ekspert/navbat/{other.id}", data={"action": "reject"}, headers=JSON).status_code == 422


@pytest.mark.usefixtures("fresh_content")
def test_queue_reject_deletes_unused_and_archives_used(app, expert):
    from app.services.content_import import load
    with app.app_context():
        load({"course": {"slug": "x", "title": "X"}, "sections": [{"title": "S", "topics": [{"title": "T", "subtopics": [
            {"title": "U", "weight": 2, "questions": [
                {"source": "ai", "type": "single", "difficulty": "easy", "text": f"AI {i}", "data": {"options": ["a", "b"]},
                 "answer": {"keys": [0]}} for i in (1, 2)]}]}]}]})
        a1, a2 = (db.session.scalar(select(Question.id).where(Question.text == t)) for t in ("AI 1", "AI 2"))
    assert expert.post(f"/ekspert/navbat/{a1}", data={"action": "reject"}, headers=JSON).json["ok"]
    with app.app_context():
        assert db.session.get(Question, a1) is None
        # Berilgan savol (attempt_items'da bor) o'chirilmaydi, arxivlanadi
        q = db.session.get(Question, a2)
        q.status = "approved"
        db.session.commit()
        uid = db.session.scalar(select(User.id).where(User.role == "expert"))
        attempts.start_attempt(uid, "topic", {q.subtopic_id: 1})
        q = db.session.get(Question, a2)
        q.status = "review"
        db.session.commit()
    assert expert.post(f"/ekspert/navbat/{a2}", data={"action": "reject"}, headers=JSON).json["ok"]
    with app.app_context():
        assert db.session.get(Question, a2).status == "archived"
        assert db.session.scalar(select(func.count()).select_from(AttemptItem)) == 1


def test_user_cannot_use_expert_bank(client):
    assert client.get("/ekspert/").status_code == 403
    assert client.post("/ekspert/savol", data={}).status_code == 403


# ---------------- Excel orqali import ----------------

def _xlsx(rows):
    from app.services import xlsx
    return io.BytesIO(xlsx.write(rows))


def _where(app, sub="Rekursiya"):
    with app.app_context():
        s = db.session.scalar(select(Subtopic).where(Subtopic.title == sub))
        t = db.session.get(Topic, s.topic_id)
        return [db.session.get(Section, t.section_id).title, t.title, s.title]


def test_excel_sample_downloads_and_imports_back(app, expert):
    r = expert.get("/ekspert/savol/namuna.xlsx")
    assert r.status_code == 200 and r.data[:2] == b"PK"
    from app.services import xlsx
    rows = xlsx.read_rows(r.data)
    assert rows[0][0] == "Mavzu" and len(rows) == 5
    r = expert.post("/ekspert/savol/excel", data={"file": (io.BytesIO(r.data), "namuna.xlsx")}, headers=JSON,
                    content_type="multipart/form-data")
    assert r.json["ok"] and "4 ta savol" in r.json["message"]
    q = _q(app, "Qaysilari taqqoslash amallari?")
    assert q.type == "multiple" and q.answer == {"keys": [0, 1, 3]} and q.time_limit_s == 90
    q = _q(app, "Amallarni ma’nosi bilan moslang.")
    assert q.type == "matching" and q.data["left"] == ["==", "!=", ">"] and q.data["right"][1] == "teng emas"
    q = _q(app, "101101₂ sonini o‘nlik sanoq sistemasida yozing.")
    assert q.type == "open" and q.answer == {"value": "45", "accept": ["qirq besh"]}


def test_excel_import_all_or_nothing(app, expert):
    from app.services.question_bank import EXCEL_HEAD
    w = _where(app)
    rows = [EXCEL_HEAD,
            w + ["Oson", "yopiq", "Excel savol 1?", "bir", "ikki", "", "", "", "", "B", "60", ""],
            w + ["Oson", "yopiq", "Excel savol 2?", "bir", "ikki", "", "", "", "", "D", "60", ""],     # D bo'sh variant
            ["Yo‘q mavzu", "x", "y", "Oson", "ochiq", "Excel savol 3?", "", "", "", "", "", "", "5", "", ""]]
    r = expert.post("/ekspert/savol/excel", data={"file": (_xlsx(rows), "s.xlsx")}, headers=JSON,
                    content_type="multipart/form-data")
    assert r.status_code == 422
    msg = r.json["errors"]["file"]
    assert "3-qator" in msg and "4-qator" in msg and "2-qator" not in msg
    assert _q(app, "Excel savol 1?") is None                       # xato bor — hech narsa yozilmadi
    r = expert.post("/ekspert/savol/excel", data={"file": (io.BytesIO(b"emas"), "s.xlsx")}, headers=JSON,
                    content_type="multipart/form-data")
    assert r.status_code == 422 and ".xlsx" in r.json["errors"]["file"]


def test_ekspert_nazorati_har_qanday_manba_va_tur(app, expert):
    """19.12: «Ekspert nazorati»da namunaviy/import savollar ham — ochiq savol javobi, ko'p javobli variantlari ko'rinadi;
    rad etilgani bazadan o'chadi, tasdiqlangani bankka o'tadi."""
    sid = int(_ids(app)["subtopic"])
    with app.app_context():
        op = Question(subtopic_id=sid, type="open", difficulty="easy", text="Ochiq namunaviy savol?", data={},
                      answer={"value": "42"}, source="import", status="review")
        mu = Question(subtopic_id=sid, type="multiple", difficulty="easy", text="Ko‘p javobli namunaviy savol?",
                      data={"options": ["bir", "ikki", "uch"]}, answer={"keys": [0, 2]}, source="import", status="review")
        db.session.add_all([op, mu])
        db.session.commit()
        op_id, mu_id = op.id, mu.id
    html = "".join(expert.get(f"/ekspert/navbat?sahifa={n}").get_data(as_text=True) for n in range(1, 8))
    assert "Ochiq namunaviy savol?" in html and "42" in html and "Ko‘p javobli namunaviy savol?" in html
    assert "Ekspert nazorati" in html
    r = expert.post(f"/ekspert/navbat/{op_id}", data={"action": "reject"}, headers=JSON)
    assert r.status_code == 200, r.get_data(as_text=True)
    r = expert.post(f"/ekspert/navbat/{mu_id}", headers=JSON,
                    data={"action": "approve", "text": "Ko‘p javobli namunaviy savol?", "opt": ["bir", "ikki", "uch"], "right": ["0", "1"]})
    assert r.json["ok"], r.json
    with app.app_context():
        assert db.session.get(Question, op_id) is None                         # rad etildi — o'chdi
        q = db.session.get(Question, mu_id)
        assert q.status == "approved" and q.answer["keys"] == [0, 1]
        db.session.delete(q)
        db.session.commit()

"""13e: AI qoralamalari ekspert panelida — dars qoralamasi, mavzu konspekti, AI savollari navbatda (services/ai_drafts.py)."""
import pytest
from sqlalchemy import func, select

from app.extensions import db
from app.models import AuditLog, ContentBlock, Course, Question, Section, Subtopic, Topic
from app.services import ai_drafts
from app.services import question_bank as qb
from app.services.ai_tutor import Unavailable

SVG = '<svg xmlns="http://www.w3.org/2000/svg"><text>A</text></svg>'
MERMAID = "flowchart TD\n  A --> B"
SINGLE = {"type": "single", "difficulty": "easy", "text": "19 ni ikkilikka o'tkazing", "data": {"options": ["10011", "11001", "10111"]},
          "answer": {"keys": [0]}, "explanation": "19 = 16 + 2 + 1"}


def _catalog():
    """Katalog kodli bo'lim → mavzu (1.2.1a) → 2 dars. → mavzu id."""
    c = Course(slug="informatika", title="Informatika")
    db.session.add(c)
    db.session.flush()
    s = Section(course_id=c.id, title="Axborot", code="1")
    db.session.add(s)
    db.session.flush()
    t = Topic(section_id=s.id, title="Sanoq sistemalari", code="1.2.1a", is_published=False)
    db.session.add(t)
    db.session.flush()
    db.session.add_all([Subtopic(topic_id=t.id, title="Ikkilik", code="1.2.1a.03", position=0),
                        Subtopic(topic_id=t.id, title="Sakkizlik", code="1.2.1a.05", position=1)])
    db.session.commit()
    return t.id


class FakeAI:
    """AI xizmati o'rnida: yo'l bo'yicha javob; chaqiruvlar `calls` da."""

    def __init__(self):
        self.calls, self.questions, self.verdicts, self.down = [], [], {}, False

    def __call__(self, path, body, timeout=None):
        self.calls.append((path, body))
        if self.down:
            raise Unavailable("off")
        if path.startswith("/v1/qoralama/"):
            return {"darslar": [
                {"lesson_code": "1.2.1a.03", "title": "Ikkilik", "level": 1, "target": "gemini", "created_at": "2026-12-03T20:00:00",
                 "sources": [{"nom": "Informatika 7", "betlar": [4, 5]}],
                 "blocks": [{"kind": "callout", "data": {"title": "Maqsad", "body": "Ikkilikni o'rganish"}},
                            {"kind": "mermaid", "data": {"title": "Sxema", "code": MERMAID, "svg": SVG}},
                            {"kind": "mermaid", "data": {"code": "graph XX", "svg_xato": "Parse error"}},
                            {"kind": "example", "data": {"x": 1}}]},
                {"lesson_code": "9.9.9", "title": "Boshqa", "blocks": []}],
                "konspekt": {"title": "Sanoq sistemalari: konspekt", "blocks": [{"kind": "text", "data": {"title": "Xarita", "body": "Matn"}}],
                             "sources": [], "created_at": "2026-12-03T21:00:00"},
                "savollar": {"muammoli": 2, "tayyor": 4}}
        if path.startswith("/v1/savollar?dan="):
            after = int(path.split("=")[1])
            return {"savollar": [q for q in self.questions if q["id"] > after][:2]}
        if path.startswith("/v1/savollar?id="):
            ids = path.split("=")[1].split(",")
            return {"hukm": {i: self.verdicts[int(i)] for i in ids if int(i) in self.verdicts}}
        if path == "/v1/chizma":
            return {"svg": SVG.replace("A", "B")} if "xato" not in body["code"] else {}
        raise AssertionError(path)


@pytest.fixture()
def ai(monkeypatch):
    fake = FakeAI()
    monkeypatch.setattr(ai_drafts, "_post", fake)
    return fake


@pytest.mark.usefixtures("fresh_content")
def test_drafts_mapped_to_lessons(app, as_role, ai):
    with app.app_context():
        tid = _catalog()
        sub = db.session.scalar(select(Subtopic.id).where(Subtopic.code == "1.2.1a.03"))
    c = as_role("expert")
    j = c.get(f"/ekspert/mavzular/dars/{tid}/ai").json
    assert j["ok"] and list(j["lessons"]) == [str(sub)] and j["missing"] == 1          # 9.9.9 — bu mavzuda yo'q
    d = j["lessons"][str(sub)]
    assert [b["kind"] for b in d["blocks"]] == ["callout", "mermaid", "mermaid"]       # example tashlandi
    assert d["blocks"][0]["data"] == {"title": "Maqsad", "body": "Ikkilikni o'rganish", "say": []}
    m = d["blocks"][1]["data"]
    assert m["svg"] == SVG and m["svg_src"] == ai_drafts.svg_src(MERMAID)
    assert len(d["warnings"]) == 2 and "Parse error" in d["warnings"][0]
    assert d["sources"] == [{"nom": "Informatika 7", "betlar": [4, 5]}] and d["created"] == "2026-12-03 20:00"
    assert j["konspekt"]["code"] == "1.2.1a.K" and j["konspekt"]["sub_id"] is None
    assert j["questions"] == {"muammoli": 2, "tekshirilmadi": 0, "tayyor": 4}
    assert ai.calls[0][0] == "/v1/qoralama/1.2.1a"
    ai.down = True
    assert c.get(f"/ekspert/mavzular/dars/{tid}/ai").status_code == 503
    with app.app_context():
        t = db.session.get(Topic, tid)
        t.code = None
        db.session.commit()
    assert c.get(f"/ekspert/mavzular/dars/{tid}/ai").status_code == 404


@pytest.mark.usefixtures("fresh_content")
def test_draft_saved_with_svg_and_konspekt_lesson(app, as_role, ai):
    with app.app_context():
        tid = _catalog()
    c = as_role("expert")
    j = c.get(f"/ekspert/mavzular/dars/{tid}/ai").json
    d = c.get(f"/ekspert/mavzular/dars/{tid}").json["lesson"]
    assert d["code"] == "1.2.1a" and d["subs"][0]["code"] == "1.2.1a.03"
    draft = j["lessons"][str(d["subs"][0]["id"])]["blocks"]
    edited = [dict(b, data=dict(b["data"])) for b in draft[:2]] + [dict(draft[1], data=dict(draft[1]["data"], code="flowchart LR\n  X --> Y"))]
    d["subs"][0]["blocks"] = edited
    d["subs"].append({"id": None, "code": "1.2.1a.K", "name": "Konspekt", "weight": 3, "generators": [],
                      "blocks": j["konspekt"]["blocks"]})
    r = c.post(f"/ekspert/mavzular/dars/{tid}", json=d)
    assert r.status_code == 200, r.json
    with app.app_context():
        ms = db.session.scalars(select(ContentBlock).where(ContentBlock.kind == "mermaid").order_by(ContentBlock.position)).all()
        assert ms[0].data["svg"] == SVG and "svg_src" not in ms[0].data                  # matn o'zgarmagan — tayyor SVG
        assert ms[1].data["svg"] == SVG.replace("A", "B")                               # o'zgargan — qayta chizildi
        k = db.session.scalar(select(Subtopic).where(Subtopic.code == "1.2.1a.K"))
        assert k.weight == 0 and k.title == "Konspekt"
    assert [p for p, _b in ai.calls].count("/v1/chizma") == 1
    # Muharrir SVG ni ko'radi; konspekt endi qo'shilgan; ikkinchisini qo'shib bo'lmaydi
    d = r.json["lesson"]
    assert d["subs"][0]["blocks"][1]["svg"] == SVG
    assert c.get(f"/ekspert/mavzular/dars/{tid}/ai").json["konspekt"]["sub_id"] == d["subs"][2]["id"]
    d["subs"].append({"id": None, "code": "1.2.1a.K", "name": "Yana", "weight": 0, "generators": [], "blocks": []})
    assert c.post(f"/ekspert/mavzular/dars/{tid}", json=d).status_code == 422
    # Boshqa kod bilan konspekt yaratilmaydi: oddiy dars bo'ladi
    d["subs"][-1]["code"] = "9.9.K"
    r = c.post(f"/ekspert/mavzular/dars/{tid}", json=d)
    assert r.status_code == 200
    with app.app_context():
        assert db.session.scalar(select(Subtopic.code).where(Subtopic.title == "Yana")) is None
        db.session.get(Topic, tid).is_published = True
        db.session.commit()
    # O'qituvchi sahifalarida konspekt — raqamsiz, dars testisiz, darslar soniga va «tayyor» hisobiga kirmaydi
    u = as_role("user")
    html = u.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert ">Dars 1<" in html and ">Konspekt<" in html and "Kichik mavzu" not in html
    assert "1 ta dars" in html and html.count("lesson-test ") == 1
    html = u.get(f"/app/bilim/{tid}").get_data(as_text=True)
    assert ">Darslar<" in html and "Konspekt" not in html


@pytest.mark.usefixtures("fresh_content")
def test_mermaid_without_ai_shows_code(app, as_role, ai):
    with app.app_context():
        tid = _catalog()
    ai.down = True
    c = as_role("expert")
    d = c.get(f"/ekspert/mavzular/dars/{tid}").json["lesson"]
    d["subs"][0]["blocks"] = [{"kind": "mermaid", "data": {"code": MERMAID, "svg": SVG, "svg_src": "boshqa"}}]
    assert c.post(f"/ekspert/mavzular/dars/{tid}", json=d).status_code == 200
    with app.app_context():
        assert "svg" not in db.session.scalar(select(ContentBlock.data))                # xesh mos emas, chizish yo'q


def _rows(n, start=1, verdict="muammoli"):
    return [{"id": i, "lesson_code": "1.2.1a.03", "topic_code": "1.2.1a", "sig": "x", "question": dict(SINGLE, text=f"Savol {i}"),
             "verdict": verdict, "check_answer": ["B"], "target": "gemini", "check_target": "groq-gpt-oss"} for i in range(start, start + n)]


@pytest.mark.usefixtures("fresh_content")
def test_ai_questions_go_to_queue(app, as_role, ai):
    with app.app_context():
        _catalog()
    ai.questions = _rows(2) + _rows(1, 3, "tayyor") + _rows(1, 4, "tekshirilmadi") + [
        dict(_rows(1, 5)[0], lesson_code="9.9.9"), dict(_rows(1, 6)[0], question={"type": "single", "text": "buzuq"})]
    c = as_role("expert")
    r = c.post("/ekspert/navbat/ai-yuklash", headers={"Accept": "application/json"})
    assert r.json["ok"] and "4" in r.json["message"]
    with app.app_context():
        qs = {q.text: q for q in db.session.scalars(select(Question).where(Question.source == "ai"))}
        assert set(qs) == {"Savol 1", "Savol 2", "Savol 3", "Savol 4"} and all(q.status == "review" for q in qs.values())
        assert qs["Savol 1"].sig == "ai:1" and qs["Savol 1"].data["ai_check"] == {
            "id": 1, "verdict": "muammoli", "answer": ["B"], "model": "groq-gpt-oss"}
        assert db.session.scalar(select(AuditLog.data).where(AuditLog.action == "ai_import"))["last"] == 6
        # Navbat: muammoli birinchi, keyin tekshirilmagan, keyin tayyor
        items, *_ = qb.list_questions(qb.Filters(), 1, source="ai", status="review")
        assert [i["ai_check"]["verdict"] for i in items] == ["muammoli", "muammoli", "tekshirilmadi", "tayyor"]
        assert items[0]["ai_check"]["answer"] == "B"
        q1, q4 = qs["Savol 1"].id, qs["Savol 4"].id
    html = c.get("/ekspert/navbat").get_data(as_text=True)
    assert "Tekshiruvchi model kelishmadi" in html and "Yangi AI savollarini olish" in html
    # Rad etilgani qayta yuklanmaydi; «tekshirilmadi» hukmi yangilanadi
    assert c.post(f"/ekspert/navbat/{q1}", data={"action": "reject"}, headers={"Accept": "application/json"}).json["ok"]
    ai.verdicts = {4: {"verdict": "tayyor", "check_answer": ["A"], "check_target": "groq"}}
    r = c.post("/ekspert/navbat/ai-yuklash", headers={"Accept": "application/json"})
    assert "0" in r.json["message"]
    with app.app_context():
        assert db.session.get(Question, q1) is None
        assert db.session.get(Question, q4).data["ai_check"]["verdict"] == "tayyor"
        assert db.session.scalar(select(func.count()).select_from(Question).where(Question.source == "ai")) == 3
    # Tasdiqlashda tekshiruv ma'lumoti olib tashlanadi
    r = c.post(f"/ekspert/navbat/{q4}", data={"action": "approve", "text": "Savol 4", "opt": ["10011", "11001", "10111"], "right": ["0"]},
               headers={"Accept": "application/json"})
    assert r.json["ok"], r.json
    with app.app_context():
        q = db.session.get(Question, q4)
        assert q.status == "approved" and "ai_check" not in q.data and q.data["options"][0] == "10011"


@pytest.mark.usefixtures("fresh_content")
def test_queue_import_when_ai_down(app, as_role, ai):
    ai.down = True
    r = as_role("expert").post("/ekspert/navbat/ai-yuklash", headers={"Accept": "application/json"})
    assert r.json["ok"] and "ishlamayapti" in r.json["message"]


@pytest.mark.usefixtures("fresh_content")
def test_qisman_toldirilgan_mavzu_rejadan_tushmaydi(app):
    """Ekspert bitta darsga blok qo'ydi (savolsiz), boshqa darsda faqat savol bor — ikkalasi ham dars, mavzu rejada;
    konspekt dars emas (2026-12-04: nusxa bazada «Sanoq sistemalari» rejadan tushib qolgan edi)."""
    from app.services import catalog, plan
    with app.app_context():
        c = db.session.scalar(select(Course))
        if c is None:
            c = Course(slug="k", title="K")
            db.session.add(c)
            db.session.flush()
        sec = Section(course_id=c.id, title="S", code="1")
        db.session.add(sec)
        db.session.flush()
        t = Topic(section_id=sec.id, title="Sanoq", code="1.2.1a", is_published=True)
        db.session.add(t)
        db.session.flush()
        a, b, k = (Subtopic(topic_id=t.id, title=n, code=f"1.2.1a.{x}", position=i)
                   for i, (n, x) in enumerate((("Bloki bor", "01"), ("Savoli bor", "02"), ("Mavzu konspekti", "K"))))
        db.session.add_all([a, b, k])
        db.session.flush()
        db.session.add_all([ContentBlock(subtopic_id=a.id, kind="text", data={"body": "Matn"}, content_hash="a" * 64),
                            ContentBlock(subtopic_id=k.id, kind="text", data={"body": "Xarita"}, content_hash="b" * 64),
                            Question(subtopic_id=b.id, type="single", difficulty="easy", text="1+1?",
                                     data={"options": ["1", "2"]}, answer={"keys": [1]}, status="approved")])
        db.session.flush()
        got = catalog.lessons_by_topic(t.id)[t.id]
        assert [(x["name"], x["has_blocks"], x["testable"]) for x in got] == [("Bloki bor", True, False),
                                                                              ("Savoli bor", False, True)]
        assert [x["name"] for x in plan.all_topics()] == ["Sanoq"]
        db.session.rollback()


def test_oxshash_savol_aniqlanadi():
    g = ai_drafts._grams
    base = g("2F₁₆ sonini o‘nlik sanoq sistemasida yozing.", {"options": ["47", "45", "31", "63"]})
    same = g("2F₁₆  sonini o’nlik sanoq sistemasida yozing", {"options": ["47", "45", "31", "63"]})   # apostrof, bo'shliq
    other = g("3A₁₆ sonini o‘nlik sanoq sistemasida yozing.", {"options": ["58", "56", "42", "60"]})  # shablon varianti
    assert ai_drafts.similar(base, same) >= ai_drafts.SIMILAR > ai_drafts.similar(base, other)

"""13e: eski savollar yechimlari ekspertizasi va darsdagi «Yechish usullari» (services/solution_review.py)."""
import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import ContentBlock, Subtopic, Topic
from app.services import solution_review as sr

QUEUE = {"savollar": [{
    "id": 5, "qtype": "single", "text": "1011₂ = ?", "options": ["9", "11", "13", "15"], "answer": {"keys": [0]},
    "verdict": "kalit_shubhali", "reasons": ["kalit A, modellar B"], "flags": [], "review_priority": 1,
    "lesson_code": "X.01", "topic_code": "X", "expert_note": None, "reviewed_by": None, "reviewed_at": None,
    "rasm": "a" * 64,
    "yechimlar": [{"role": "A", "target": "gemini", "answer": {"keys": [1]}, "method_source": "hisob", "confidence": "yuqori",
                   "sources": [], "blocks": [{"t": "p", "text": "8 + 2 + 1 = 11"}, {"t": "list", "items": ["x"], "ordered": True}]},
                  {"role": "B", "target": "qwen", "answer": {"keys": [1]}, "blocks": [], "sources": [], "method_source": None,
                   "confidence": None}]}],
    "keyingi": None, "sonlar": {"kutmoqda": 1, "tasdiqlandi": 4}}


class FakeAI:
    def __init__(self):
        self.calls = []

    def __call__(self, path, body, timeout=None):
        self.calls.append((path, body))
        if path.startswith("/v1/yechimlar?"):
            return QUEUE
        if path.startswith("/v1/yechimlar/"):
            return {"holat": body["holat"], "usul_id": 3 if body.get("usul") else None}
        if path.startswith("/v1/usullar?"):
            return {"usullar": {"X.01": [{"id": 3, "nom": "Razryad vaznlari", "bloklar": [{"t": "p", "text": "8 + 2 + 1"}]}]}}
        if path.endswith("/ochirish"):
            return {"ochirildi": True}
        raise AssertionError(path)


@pytest.fixture()
def ai(monkeypatch):
    fake = FakeAI()
    monkeypatch.setattr(sr, "_post", fake)
    sr._methods_cache.clear()
    return fake


def test_navbat_sahifasi(app, as_role, ai):
    with app.app_context():
        sub = db.session.scalar(select(Subtopic).order_by(Subtopic.id))
        sub.code, code = "X.01", sub.code
        db.session.commit()
    try:
        c = as_role("expert")
        html = c.get("/ekspert/yechimlar").get_data(as_text=True)
        assert "Kalit shubhali" in html and "8 + 2 + 1 = 11" in html and "/ekspert/yechimlar/rasm/" + "a" * 64 in html
        assert 'class="is-key"' in html and "Manbadagi kalit:" in html and "kalitdan farq" in html
        assert "Yechimni shu darsning yechish usuli qilish" in html and "1. x" in html       # A yechimi matn ko'rinishida
        assert 'href="/ekspert/yechimlar"' in html                                           # yon menyuda
        r = c.post("/ekspert/yechimlar/5", data={"holat": "tasdiqlandi", "kalit": ["1"], "usul": "1", "usul_nom": "Usul",
                                                 "usul_matn": "Matn", "izoh": " B "}, follow_redirects=False)
        assert r.status_code == 302
        path, body = ai.calls[-1]
        assert path == "/v1/yechimlar/5" and body["kalit"] == {"keys": [1]} and body["usul"] == {"nom": "Usul", "matn": "Matn"}
        assert body["izoh"] == "B" and isinstance(body["ekspert"], int)
        assert c.post("/ekspert/yechimlar/5", data={"holat": "tasdiqlandi", "usul": "1", "usul_nom": ""}).status_code == 422
        assert c.post("/ekspert/yechimlar/5", data={"holat": "rad"}).status_code == 302 and "kalit" not in ai.calls[-1][1]
        assert c.get("/ekspert/yechimlar/rasm/xyz").status_code == 404
    finally:
        with app.app_context():
            s = db.session.scalar(select(Subtopic).where(Subtopic.code == "X.01"))
            s.code = code
            db.session.commit()


def test_ai_ishlamasa(app, as_role, monkeypatch):
    def down(*_a, **_k):
        raise sr.Unavailable("off")
    monkeypatch.setattr(sr, "_post", down)
    sr._methods_cache.clear()
    html = as_role("expert").get("/ekspert/yechimlar").get_data(as_text=True)
    assert "AI xizmati ishlamayapti" in html
    assert sr.methods(["A.01"]) == {}


def test_darsda_yechish_usullari(app, as_role, ai):
    with app.app_context():
        sub = db.session.scalar(select(Subtopic).join(Topic).where(Topic.is_published.is_(True))
                                .where(select(ContentBlock.id).where(ContentBlock.subtopic_id == Subtopic.id).exists()).order_by(Subtopic.id))
        sub.code, code, tid = "X.01", sub.code, sub.topic_id
        db.session.commit()
    try:
        html = as_role("user").get(f"/app/dars/{tid}").get_data(as_text=True)
        assert "Yechish usullari" in html and "Razryad vaznlari" in html and "/ekspert/usullar/3/ochirish" not in html
        n = len([c for c in ai.calls if c[0].startswith("/v1/usullar")])
        as_role("user").get(f"/app/dars/{tid}")
        assert len([c for c in ai.calls if c[0].startswith("/v1/usullar")]) == n             # kesh
    finally:
        with app.app_context():
            s = db.session.scalar(select(Subtopic).where(Subtopic.code == "X.01"))
            s.code = code
            db.session.commit()


def test_ai_matni_xavfsiz_qalin_va_kod(app):
    f = app.jinja_env.filters["md_inline"]
    assert str(f("**romb** va `x<1` <script>")) == "<b>romb</b> va <code>x&lt;1</code> &lt;script&gt;"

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


def test_ai_matni_xavfsiz_qalin_va_kod(app):
    f = app.jinja_env.filters["md_inline"]
    assert str(f("**romb** va `x<1` <script>")) == "<b>romb</b> va <code>x&lt;1</code> &lt;script&gt;"

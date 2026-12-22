"""AI tutor RAG-first (20.12): suhbat boshidagi savol avval savollar bankidan qidiriladi (pg_trgm); topilmasa — AI xizmati
(u ham avval darslikdan, keyin LLM). Suhbat davomi va «AI bilan batafsil» (llm) — to'g'ridan-to'g'ri AI xizmatiga."""
from types import SimpleNamespace

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import Question
from app.services import ai_tutor


@pytest.fixture()
def ai(app, monkeypatch):
    """AI xizmati o'rnida: yuborilgan so'rovlar ro'yxati, javob — oqim tokeni."""
    calls = []

    def post(path, body, timeout=ai_tutor.TIMEOUT):
        calls.append((path, body))
        return {"token": "t.k"}
    app.config.update(AI_SERVICE_URL="http://127.0.0.1:5100", AI_SERVICE_KEY="k" * 40)
    monkeypatch.setattr(ai_tutor, "_post", post)
    return calls


def _bank_single(app):
    with app.app_context():
        q = db.session.scalars(select(Question).where(Question.status == "approved", Question.type == "single")
                               .order_by(Question.id)).first()
        return q.text, q.data["options"][q.answer["keys"][0]]


def test_bankdagi_savolga_modelsiz_javob(app, client, ai):
    text, right = _bank_single(app)
    d = client.post("/app/tutor/savol", json={"q": text}).get_json()
    assert d["ok"] and d["answer"]["tayyor"] == "bank"
    assert any(right in b.get("text", "") for b in d["answer"]["bloklar"])
    assert d["answer"]["manbalar"][0]["nom"].startswith("savollar banki")
    assert ai == []                                          # AI xizmatiga so'rov ketmadi


def test_bankda_yoq_savol_ai_xizmatiga(client, ai):
    d = client.post("/app/tutor/savol", json={"q": "Ertaga Toshkentda ob-havo qanday bo'ladi?"}).get_json()
    assert d["ok"] and d["stream"].endswith("t.k")
    assert ai[0][0] == "/v1/javob" and ai[0][1]["llm"] is False


def test_batafsil_va_suhbat_davomi_bankni_chetlab_otadi(app, client, ai):
    text, _right = _bank_single(app)
    d = client.post("/app/tutor/savol", json={"q": text, "llm": True}).get_json()
    assert "stream" in d and ai[-1][1]["llm"] is True
    d = client.post("/app/tutor/savol", json={"q": text, "tarix": [{"role": "user", "text": "salom"}, {"role": "ai", "text": "Salom!"}]}).get_json()
    assert "stream" in d and ai[-1][1]["llm"] is False and len(ai) == 2


def test_qisqa_savol_bankdan_qidirilmaydi(app):
    with app.app_context():
        assert ai_tutor.bank_answer("ASCII?") is None


def test_togri_javob_matni_har_turda():
    single = SimpleNamespace(type="single", data={"options": ["a", "b", "c"]}, answer={"keys": [1]})
    multi = SimpleNamespace(type="multiple", data={"options": ["a", "b", "c"]}, answer={"keys": [0, 2]})
    opn = SimpleNamespace(type="open", data={}, answer={"value": "1024"})
    match = SimpleNamespace(type="matching", data={"left": ["bit", "bayt"], "right": ["8 bit", "0 yoki 1"]},
                            answer={"pairs": [1, 0]})
    assert ai_tutor._right(single) == "b"
    assert ai_tutor._right(multi) == "a; c"
    assert ai_tutor._right(opn) == "1024"
    assert ai_tutor._right(match) == "bit — 0 yoki 1; bayt — 8 bit"

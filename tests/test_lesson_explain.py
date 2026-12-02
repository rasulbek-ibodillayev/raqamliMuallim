"""«O'qituvchi rejimi»: vizual blokdan keyin «Tushunmadim» — AI blokni boshqa usulda tushuntiradi (services/ai_tutor.py)."""
import io
import json

from sqlalchemy import select

from app.extensions import db
from app.models import ContentBlock, Subtopic, Topic
from app.services import ai_tutor

TOPIC = "Python: shart operatorlari"


def _block(app, kind):
    with app.app_context():
        return db.session.scalar(select(ContentBlock.id).join(Subtopic).join(Topic)
                                 .where(Topic.title == TOPIC, ContentBlock.kind == kind).limit(1))


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _fake_ai(sent, text="Jadvalni shunday tasavvur qiling…\n\nIkkinchi xatboshi."):
    def urlopen(req, timeout):
        sent.append({"url": req.full_url, "key": req.headers.get("X-api-key"), "body": json.loads(req.data)})
        return _Resp(json.dumps({"text": text, "target": "t", "cached": False}).encode())
    return urlopen


def test_lesson_page_wires_explain(app, client):
    with app.app_context():
        tid = db.session.scalar(select(Topic.id).where(Topic.title == TOPIC))
    html = client.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert 'data-explain-url="/app/dars/tushuntir"' in html and "data-tm-look" in html
    assert f'data-tm-id="{_block(app, "table")}"' in html and "Tushunmadim" in html


def test_explain_calls_ai_with_block_content_only(app, client, monkeypatch):
    bid, sent = _block(app, "table"), []
    app.config.update(AI_SERVICE_URL="http://127.0.0.1:5100/", AI_SERVICE_KEY="k")
    monkeypatch.setattr(ai_tutor.urllib.request, "urlopen", _fake_ai(sent))
    r = client.post("/app/dars/tushuntir", json={"block": bid, "n": 1})
    assert r.status_code == 200 and r.json["ok"] and r.json["text"].startswith("Jadvalni") and not r.json["last"]
    req = sent[0]
    assert req["url"] == "http://127.0.0.1:5100/v1/chat" and req["key"] == "k"
    body = req["body"]
    assert body["kind"] == "tushuntirish" and body["cache"] is True and len(body["user"]) == 32
    prompt = body["messages"][1]["content"]
    assert "Amal" in prompt and "teng emas" in prompt and TOPIC in prompt          # jadval mazmuni bazadan
    assert "Dilnoza" not in json.dumps(body, ensure_ascii=False)                     # shaxsiy ma'lumot yo'q
    # Ikkinchi urinish — boshqa usul; xabarlar foydalanuvchiga bog'liq emas (AI keshi hamma uchun bitta)
    client.post("/app/dars/tushuntir", json={"block": bid, "n": 2})
    client.post("/app/dars/tushuntir", json={"block": bid, "n": 1})
    assert sent[1]["body"]["messages"] != body["messages"] and sent[2]["body"]["messages"] == body["messages"]
    assert client.post("/app/dars/tushuntir", json={"block": bid, "n": 9}).json["last"] is True


def test_explain_without_ai_offers_tutor(app, client):
    app.config.update(AI_SERVICE_URL=None, AI_SERVICE_KEY=None)
    r = client.post("/app/dars/tushuntir", json={"block": _block(app, "mermaid"), "n": 1})
    assert r.status_code == 503 and not r.json["ok"] and "ulanmagan" in r.json["error"]
    assert r.json["tutor"].startswith("/app/tutor?")


def test_explain_rejects_non_visual_and_bad_input(app, client):
    assert client.post("/app/dars/tushuntir", json={"block": _block(app, "text")}).status_code == 404
    assert client.post("/app/dars/tushuntir", json={"block": 99999999}).status_code == 404
    assert client.post("/app/dars/tushuntir", json={"block": "x"}).status_code == 400
    assert client.post("/app/dars/tushuntir", data="x").status_code in (400, 415)


def test_explain_ai_busy(app, client, monkeypatch):
    import urllib.error

    def busy(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 429, "limit", {}, None)
    app.config.update(AI_SERVICE_URL="http://127.0.0.1:5100", AI_SERVICE_KEY="k")
    monkeypatch.setattr(ai_tutor.urllib.request, "urlopen", busy)
    r = client.post("/app/dars/tushuntir", json={"block": _block(app, "table")})
    assert r.status_code == 503 and "band" in r.json["error"]


def test_describe_blocks():
    b = ContentBlock(kind="mermaid", data={"title": "Sxema", "alt": "Kirish va chiqish",
                                           "svg": "<svg><text x='1'>Kirish</text><text>Natija</text></svg>"})
    out = ai_tutor.describe(b)
    assert "Sarlavha: Sxema" in out and "Kirish · Natija" in out
    assert "x = 1" in ai_tutor.describe(ContentBlock(kind="code", data={"code": "x = 1", "say": ["Bir yoziladi"]}))

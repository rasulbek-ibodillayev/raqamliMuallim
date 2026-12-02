"""«O'qituvchi rejimi», 3-bosqich: server ovozi (services/tts.py) — Azure soxta, fayllar vaqtinchalik papkada."""
import io

import pytest
from sqlalchemy import func, select

from app.extensions import db
from app.models import AudioAsset, ContentBlock, Setting, Subtopic, Topic
from app.services import tts

TOPIC = "Python: shart operatorlari"


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


@pytest.fixture()
def azure(app, monkeypatch, tmp_path):
    """Soxta Azure: har chaqiruv ro'yxatga yoziladi, javob — 200 baytlik «ovoz»."""
    sent = []

    def urlopen(req, timeout):
        sent.append({"url": req.full_url, "headers": dict(req.header_items()), "ssml": req.data.decode()})
        return _Resp(b"OggS" + bytes(196))
    app.config.update(AZURE_SPEECH_KEY="kalit", AZURE_SPEECH_REGION="westeurope", TTS_VOICE=None)
    monkeypatch.setattr(app, "instance_path", str(tmp_path))
    monkeypatch.setattr(tts.urllib.request, "urlopen", urlopen)
    _switch(app, 1)                                     # admin «Darsda server ovozi»ni yoqqan
    yield sent
    _switch(app, None)


def _switch(app, value):
    with app.app_context():
        row = db.session.get(Setting, "tts_on")
        if value is None:
            if row is not None:
                db.session.delete(row)
        elif row is None:
            db.session.add(Setting(key="tts_on", value=value))
        else:
            row.value = value
        db.session.commit()


def _ids(app):
    with app.app_context():
        tid = db.session.scalar(select(Topic.id).where(Topic.title == TOPIC))
        bid = db.session.scalar(select(ContentBlock.id).join(Subtopic).where(Subtopic.topic_id == tid, ContentBlock.kind == "table"))
        return tid, bid


def test_voice_is_made_once_and_served_from_cache(app, client, azure):
    tid, bid = _ids(app)
    html = client.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert 'data-tts-url="/app/ovoz"' in html and f'data-topic-id="{tid}"' in html
    r = client.post("/app/ovoz", json={"topic": tid, "block": bid, "text": "Amal — teng emas", "fmt": "webm"})
    assert r.status_code == 200 and r.json["ok"], r.json
    url = r.json["url"]
    assert url.startswith("/app/ovoz/") and url.endswith(".webm")
    req = azure[0]
    assert req["url"] == "https://westeurope.tts.speech.microsoft.com/cognitiveservices/v1"
    assert req["headers"]["X-microsoft-outputformat"] == "webm-16khz-16bit-mono-opus"
    assert "uz-UZ-MadinaNeural" in req["ssml"] and "Amal — teng emas" in req["ssml"]
    # Xuddi shu matn (bo'shliqlari boshqacha) — Azure'ga qayta bormaydi
    again = client.post("/app/ovoz", json={"topic": tid, "text": "  Amal —  teng emas ", "fmt": "webm"})
    assert again.json["url"] == url and len(azure) == 1
    f = client.get(url)
    assert f.status_code == 200 and f.mimetype == "audio/webm" and f.data.startswith(b"OggS")
    assert "immutable" in f.headers["Cache-Control"]
    with app.app_context():
        a = db.session.scalar(select(AudioAsset))
        assert a.block_id == bid and a.size_bytes == 200 and a.voice == "uz-UZ-MadinaNeural"
    mp3 = client.post("/app/ovoz", json={"topic": tid, "text": "Amal — teng emas", "fmt": "mp3"})
    assert mp3.json["url"].endswith(".mp3") and azure[1]["headers"]["X-microsoft-outputformat"] == "audio-16khz-32kbitrate-mono-mp3"


def test_only_lesson_text_is_spoken(app, client, azure):
    tid, _bid = _ids(app)
    ok = client.post("/app/ovoz", json={"topic": tid, "text": "Shu qism tugadi. Tushunarli bo‘ldimi?"})   # pleyer iborasi
    assert ok.status_code == 200
    bad = client.post("/app/ovoz", json={"topic": tid, "text": "Bugun ob-havo juda yaxshi, sayrga chiqamiz"})
    assert bad.status_code == 403 and bad.json["error"] == "text" and len(azure) == 1
    assert client.post("/app/ovoz", json={"topic": tid, "text": "x" * 2000}).status_code == 403
    assert client.post("/app/ovoz", json={"topic": "a", "text": "Amal"}).status_code == 400
    assert client.post("/app/ovoz", json={"topic": 999999, "text": "Amal"}).status_code == 403
    assert client.get("/app/ovoz/" + "0" * 64 + ".webm").status_code == 404
    assert client.get("/app/ovoz/../../x.webm").status_code == 404


def test_voice_off_without_key(app, client):
    app.config.update(AZURE_SPEECH_KEY=None, AZURE_SPEECH_REGION=None)
    tid, _bid = _ids(app)
    assert "data-tts-url" not in client.get(f"/app/dars/{tid}").get_data(as_text=True)
    r = client.post("/app/ovoz", json={"topic": tid, "text": "Amal"})
    assert r.status_code == 503 and r.json["error"] == "off"


def test_voice_off_until_admin_enables(app, client, azure):
    """Talab 2026-12-02: kalit bo'lsa ham, admin yoqmaguncha ovoz yaratilmaydi (darslar hali tayyor emas)."""
    _switch(app, None)
    tid, _bid = _ids(app)
    assert "data-tts-url" not in client.get(f"/app/dars/{tid}").get_data(as_text=True)
    r = client.post("/app/ovoz", json={"topic": tid, "text": "Amal"})
    assert r.status_code == 503 and r.json["error"] == "off" and azure == []
    with app.app_context():
        assert tts.configured() and not tts.enabled()
    _switch(app, 1)
    assert "data-tts-url" in client.get(f"/app/dars/{tid}").get_data(as_text=True)


def test_azure_errors(app, client, azure, monkeypatch):
    import urllib.error

    def fail(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 401, "kalit", {}, None)
    monkeypatch.setattr(tts.urllib.request, "urlopen", fail)
    tid, _bid = _ids(app)
    r = client.post("/app/ovoz", json={"topic": tid, "text": "Amal"})
    assert r.status_code == 503 and r.json["error"] == "auth"


def test_storage_limit_drops_least_recently_used(app, client, azure, monkeypatch):
    monkeypatch.setattr(tts, "MB", 10)                     # chegara: 20 «MB» = 200 bayt → ikkinchi ovoz birinchisini siqadi
    tid, _bid = _ids(app)
    with app.app_context():
        from app.services import settings
        settings.save({"tts_storage_mb": 20}, None)
        db.session.commit()
    first = client.post("/app/ovoz", json={"topic": tid, "text": "Amal"}).json["url"]
    second = client.post("/app/ovoz", json={"topic": tid, "text": "teng emas"}).json["url"]
    assert client.get(second).status_code == 200
    assert client.get(first).status_code == 404               # eng eski o'chdi (fayli ham)
    with app.app_context():
        assert db.session.scalar(select(func.count()).select_from(AudioAsset)) == 1


def test_changed_block_drops_its_voice(app, client, azure, as_role):
    tid, bid = _ids(app)
    url = client.post("/app/ovoz", json={"topic": tid, "block": bid, "text": "Amal — teng emas"}).json["url"]
    other = client.post("/app/ovoz", json={"topic": tid, "text": "Shu qism tugadi."}).json["url"]
    c = as_role("expert")
    d = c.get(f"/ekspert/mavzular/dars/{tid}").json["lesson"]
    for s in d["subs"]:
        for b in s["blocks"]:
            if b["id"] == bid:
                b["data"]["body"] += "\nYangi | qator"
    assert c.post(f"/ekspert/mavzular/dars/{tid}", json=d).status_code == 200
    assert client.get(url).status_code == 404 and client.get(other).status_code == 200


def test_admin_settings_show_voice_storage(app, as_role, azure):
    html = as_role("admin").get("/admin/sozlamalar").get_data(as_text=True)
    assert "Ovoz ombori" in html and "Server ovozi:" in html and "ulangan" in html

import io
import json
import urllib.error
import urllib.request

import pytest

from ai_service import client, config, db, privacy
from ai_service.tests.conftest import ENV, _connect


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _http_error(code, body=b"err", headers=None):
    return urllib.error.HTTPError("u", code, "x", headers or {}, io.BytesIO(body))


@pytest.fixture()
def sent(monkeypatch):
    box = {}

    def install(result):
        def urlopen(req, timeout):
            box["url"], box["body"], box["auth"] = req.full_url, json.loads(req.data or b"null"), req.get_header("Authorization")
            if isinstance(result, Exception):
                raise result
            return _Resp(json.dumps(result).encode())
        monkeypatch.setattr(urllib.request, "urlopen", urlopen)
        return box
    return install


def test_javob_va_tokenlar(sent):
    box = sent({"choices": [{"message": {"content": "Salom"}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 3}})
    out = client.chat("https://x/v1/", "KEY", "m", [{"role": "user", "content": "hi"}], json_mode=True)
    assert (out.text, out.input_tokens, out.output_tokens) == ("Salom", 12, 3)
    assert box["url"] == "https://x/v1/chat/completions" and box["auth"] == "Bearer KEY"
    assert box["body"]["response_format"] == {"type": "json_object"}


@pytest.mark.parametrize("error, kind, retry", [
    (_http_error(429, headers={"Retry-After": "7"}), "rate", 7.0),
    (_http_error(429, b'{"error": "Request too large for model"}'), "bad", None),
    (_http_error(401), "auth", None), (_http_error(403), "auth", None),
    (_http_error(503), "transient", None), (_http_error(400), "bad", None),
    (urllib.error.URLError("dns"), "transient", None), (TimeoutError(), "transient", None),
])
def test_xato_turlari(sent, error, kind, retry):
    sent(error)
    with pytest.raises(client.ProviderError) as e:
        client.chat("https://x", "K", "m", [])
    assert e.value.kind == kind and e.value.retry_after == retry


@pytest.mark.parametrize("body", [{"choices": []}, {"choices": [{"message": {"content": "  "}}]}, {"x": 1}])
def test_buzuq_javob(sent, body):
    sent(body)
    with pytest.raises(client.ProviderError) as e:
        client.chat("https://x", "K", "m", [])
    assert e.value.kind == "invalid"


def test_modellar_royxati(sent):
    sent({"data": [{"id": "models/gemini-3.5-flash-lite"}, {"id": "gemma-4-31b-it"}]})
    assert client.list_models("https://x", "K") == {"gemini-3.5-flash-lite", "gemma-4-31b-it"}


def test_sozlama_tekshiruvlari(tmp_path):
    with pytest.raises(RuntimeError):
        config.load({**ENV, "AI_API_KEY": "qisqa"})
    raw = json.loads((config.HERE / "providers.json").read_text(encoding="utf-8"))
    raw["models"].append({"id": "or-pullik", "provider": "openrouter", "model": "openai/gpt-5", "family": "gpt"})
    path = tmp_path / "p.json"
    path.write_text(json.dumps(raw), encoding="utf-8")
    with pytest.raises(ValueError, match=":free"):
        config.load(dict(ENV), path)
    cfg = config.load({**ENV, "CLOUDFLARE_ACCOUNT_ID": "acc1"})
    assert "/accounts/acc1/" in cfg.providers["cloudflare"].base_url


def test_migratsiya_takrorlanmaydi():
    with _connect() as conn:
        assert db.migrate(conn) == []


@pytest.mark.parametrize("text, expected", [
    ("tel +998 90 123 45 67", "tel [telefon]"), ("998901234567", "[telefon]"), ("(90) 123-45-67", "[telefon]"),
    ("a.b@mail.uz", "[email]"), ("AA1234567", "[hujjat]"), ("30101901234567", "[hujjat]"),
    ("10110110101101", "10110110101101"), ("101101101", "101101101"), ("10 110 11 01", "10 110 11 01"),
    ("IP 192.168.1.1", "IP 192.168.1.1"),
])
def test_shaxsiy_malumot_tozalanadi(text, expected):
    assert privacy.scrub(text) == expected


def test_qoshimcha_parametr_va_rad_etish_sababi(sent):
    box = sent({"choices": [{"message": {"content": None}, "finish_reason": "content_filter: RECITATION"}]})
    with pytest.raises(client.ProviderError) as e:
        client.chat("https://x", "K", "m", [], extra={"reasoning": {"enabled": False}})
    assert box["body"]["reasoning"] == {"enabled": False}
    assert e.value.kind == "invalid" and "RECITATION" in str(e.value)


def _sse(*pieces):
    lines = [b"data: " + json.dumps({"choices": [{"delta": {"content": p}}]}).encode() + b"\n" for p in pieces]
    return _Resp(b"".join(lines) + b"data: [DONE]\n")


def test_oqim_va_fikrlash_qismi(monkeypatch):
    sent = {}

    def urlopen(req, timeout):
        sent["body"] = json.loads(req.data)
        return _sse("<tho", "ught>reja: avval", " hisobla</thou", "ght>\n1 bayt", " = ", 8, " bit")   # 8 — JSON son
    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    parts = list(client.chat_stream("https://x", "K", "m", [{"role": "user", "content": "hi"}]))
    assert "".join(parts) == "1 bayt = 8 bit" and sent["body"]["stream"] is True
    monkeypatch.setattr(urllib.request, "urlopen", lambda req, timeout: _sse("<think>faqat fikr"))
    with pytest.raises(client.ProviderError) as e:                  # ko'rinadigan matn yo'q
        list(client.chat_stream("https://x", "K", "m", []))
    assert e.value.kind == "invalid"


def test_oqimsiz_javobda_fikrlash_olib_tashlanadi(sent):
    sent({"choices": [{"message": {"content": "<thought>x</thought>\nJavob"}}]})
    assert client.chat("https://x", "K", "m", []).text == "Javob"
    assert client.strip_thoughts("Salom <tho", partial=True) == "Salom "

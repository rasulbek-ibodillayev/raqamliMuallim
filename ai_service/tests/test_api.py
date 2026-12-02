from datetime import datetime, timezone

from ai_service import client, config
from ai_service.tests.conftest import API_KEY, _connect

H = {"X-Api-Key": API_KEY}
MSG = [{"role": "system", "content": "Informatika o'qituvchisiga yordamchi"}, {"role": "user", "content": "Bayt nima?"}]


def test_kalitsiz_kirish_yoq(api):
    assert api.get("/v1/holat").status_code == 401
    assert api.get("/v1/holat", headers={"X-Api-Key": "notogri"}).status_code == 401
    assert api.post("/v1/chat", json={"messages": MSG}).status_code == 401


def test_holat(api, conn):
    data = api.get("/v1/holat", headers=H).get_json()
    assert data["embedding_model"] == config.EMBED_MODEL
    states = {t["id"]: t["state"] for t in data["targets"]}
    assert states["gemini-flash-lite"] == "ok" and states["mistral-small"] == "no_key"
    assert data["profiles"]["vision"]["ready"] == ["gemini-flash-lite", "gemma", "groq-qwen"]
    assert data["today"]["calls"] == 0


def test_chat(api, conn, fake):
    fake.on("gemini-3.5-flash-lite", "Bayt — 8 bit")
    r = api.post("/v1/chat", headers=H, json={"profile": "quality", "messages": MSG, "kind": "tutor", "user": "abc"})
    assert r.status_code == 200
    data = r.get_json()
    assert data["text"] == "Bayt — 8 bit" and data["target"] == "gemini-flash-lite" and data["usage"]["input_tokens"] == 10
    row = conn.execute("SELECT user_hash, kind, profile FROM ai_usage").fetchone()
    assert row == {"user_hash": "abc", "kind": "tutor", "profile": "quality"}


def test_notogri_sorov(api, conn):
    for body in ({"messages": []}, {"messages": [{"role": "hacker", "content": "x"}]},
                 {"profile": "yoq", "messages": MSG}, {"messages": [{"role": "user", "content": "x" * 40_000}]},
                 {"profile": "fast", "messages": [{"role": "user", "content": [{"type": "text", "text": "x"}]}]},
                 {"messages": MSG, "max_tokens": "ko'p"}):
        assert api.post("/v1/chat", headers=H, json=body).status_code == 400, body
    assert api.post("/v1/chat", headers=H, data="x").status_code == 400


def test_vision_rasm_qismi(api, conn, fake):
    fake.on("gemini-3.5-flash-lite", "Rasmda jadval")
    msg = [{"role": "user", "content": [{"type": "text", "text": "Rasmda nima?"},
                                        {"type": "image_url", "image_url": {"url": "data:image/png;base64,AAAA"}}]}]
    assert api.post("/v1/chat", headers=H, json={"profile": "vision", "messages": msg}).status_code == 200


def test_band_va_limit_javoblari(api, conn, fake):
    now = datetime.now(timezone.utc)
    with _connect() as c:
        for t in ("gemini-flash-lite", "gemma"):
            c.execute("INSERT INTO provider_counters VALUES (%s, 'd', %s, 100000)",
                      (t, now.replace(hour=0, minute=0, second=0, microsecond=0)))
    r = api.post("/v1/chat", headers=H, json={"profile": "vision", "messages": MSG})
    assert r.status_code == 503 and r.get_json()["error"] == "busy" and int(r.headers["Retry-After"]) >= 1

    fake.on("openai/gpt-oss-120b", *["ok"] * 25)
    for i in range(20):
        assert api.post("/v1/chat", headers=H, json={"profile": "verify", "messages": MSG, "user": "u", "cache": False}
                        ).status_code == 200
    r = api.post("/v1/chat", headers=H, json={"profile": "verify", "messages": MSG, "user": "u", "cache": False})
    assert r.status_code == 429 and r.get_json() == {"error": "user_limit", "limit": 20}


def test_hech_kim_javob_bermasa(api, conn, fake):
    fake.on("gemini-3.5-flash-lite", client.ProviderError("bad", "x", 400))
    fake.on("gemma-4-31b-it", client.ProviderError("bad", "x", 400))
    fake.on("qwen/qwen3.8-27b", client.ProviderError("bad", "x", 400))
    r = api.post("/v1/chat", headers=H, json={"profile": "vision", "messages": MSG})
    assert r.status_code == 502 and r.get_json()["error"] == "unavailable"

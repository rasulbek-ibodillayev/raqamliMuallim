import dataclasses
from datetime import datetime, timezone

import pytest

from ai_service import client, config, router
from ai_service.tests.conftest import ENV

FLASH, GEMMA, GPT_OSS, QWEN = "gemini-3.5-flash-lite", "gemma-4-31b-it", "openai/gpt-oss-120b", "qwen/qwen3.8-27b"


def ask(conn, cfg, text="Ikkilik sanoq tizimi nima?", **kw):
    kw.setdefault("profile", "quality")
    return router.complete(conn, cfg, router.Request(messages=[{"role": "user", "content": text}], **kw),
                           sleep=lambda s: None)


def usage(conn):
    return conn.execute("SELECT target, ok, error, cache_hit FROM ai_usage ORDER BY id").fetchall()


def test_birinchi_bogin_javob_beradi_va_keshlanadi(conn, cfg, fake):
    fake.on(FLASH, "Javob")
    first = ask(conn, cfg)
    assert first["text"] == "Javob" and first["target"] == "gemini-flash-lite" and not first["cached"]
    second = ask(conn, cfg)
    assert second["cached"] and second["text"] == "Javob"
    assert fake.calls == [FLASH]                                   # ikkinchi marta model chaqirilmadi
    assert [u["cache_hit"] for u in usage(conn)] == [False, True]
    assert conn.execute("SELECT hits FROM ai_cache").fetchone()["hits"] == 1


def test_limit_tugasa_keyingi_bogin_va_chetlatish_saqlanadi(conn, cfg, fake):
    fake.on(FLASH, client.ProviderError("rate", "quota", 429, retry_after=120))
    fake.on(GPT_OSS, "Groq javobi", "Yana groq")
    assert ask(conn, cfg)["target"] == "groq-gpt-oss"
    st = conn.execute("SELECT cooldown_until, fails FROM provider_state WHERE name = 'gemini-flash-lite'").fetchone()
    assert st["fails"] == 1 and (st["cooldown_until"] - datetime.now(timezone.utc)).total_seconds() > 100
    # Keyingi so'rov chetlatilgan bo'g'inga umuman yuborilmaydi
    assert ask(conn, cfg, "Boshqa savol")["target"] == "groq-gpt-oss"
    assert fake.calls == [FLASH, GPT_OSS, GPT_OSS]
    assert [u["error"] for u in usage(conn)] == ["rate", None, None]


def test_chetlatish_ikki_baravar_oshadi(conn, cfg, fake):
    for _ in range(3):
        router._cooldown(conn, "gemma", None, "transient 503")
    st = conn.execute("SELECT fails, cooldown_until - updated_at AS d FROM provider_state WHERE name = 'gemma'").fetchone()
    assert st["fails"] == 3 and 230 < st["d"].total_seconds() < 250       # 60 → 120 → 240


def test_kalit_notogri_bolsa_provayder_ochiriladi(conn, cfg, fake):
    fake.on(FLASH, client.ProviderError("auth", "API key not valid", 401))
    fake.on(GPT_OSS, "Groq")
    assert ask(conn, cfg)["target"] == "groq-gpt-oss"
    assert GEMMA not in fake.calls                                 # shu provayderning boshqa modeli ham sinalmadi
    states = {t["id"]: t["state"] for t in router.status(conn, cfg)}
    assert states["gemini-flash-lite"] == states["gemma"] == "disabled"
    # Kalit almashtirilsa o'zi yoqiladi
    new = config.load({**ENV, "GEMINI_API_KEY": "yangi-kalit"})
    assert {t["id"]: t["state"] for t in router.status(conn, new)}["gemma"] == "ok"


def test_buzuq_json_keyingi_boginga(conn, cfg, fake):
    fake.on(FLASH, "bu json emas")
    fake.on(GPT_OSS, '{"javob": "A", "izoh": "..."}')
    out = ask(conn, cfg, json_mode=True, required_keys=("javob", "izoh"))
    assert out["target"] == "groq-gpt-oss"
    assert [u["error"] for u in usage(conn)] == ["invalid", None]


def test_foydalanuvchi_kunlik_limiti(conn, cfg, fake):
    cfg.user_daily_limit = 2
    fake.on(FLASH, "1", "2", "3")
    ask(conn, cfg, "a", user_hash="u1")
    ask(conn, cfg, "a", user_hash="u1")                            # kesh — hisobga kirmaydi
    ask(conn, cfg, "b", user_hash="u1")
    with pytest.raises(router.UserLimit):
        ask(conn, cfg, "c", user_hash="u1")
    assert ask(conn, cfg, "a", user_hash="u1")["cached"]           # keshdagi javob limitdan keyin ham beriladi
    assert ask(conn, cfg, "c", user_hash="u2")["text"] == "3"      # boshqa foydalanuvchiga ta'sir qilmaydi


def test_daqiqalik_limit_toldi_keyingi_bogin(conn, cfg, fake):
    now = datetime.now(timezone.utc)
    conn.execute("INSERT INTO provider_counters VALUES ('gemini-flash-lite', 'm', %s, 10)",
                 (now.replace(second=0, microsecond=0),))
    fake.on(GPT_OSS, "Groq")
    assert ask(conn, cfg)["target"] == "groq-gpt-oss"
    assert FLASH not in fake.calls


def test_hamma_band_bolsa_busy(conn, cfg, fake):
    now = datetime.now(timezone.utc)
    for t in ("gemini-flash-lite", "gemma", "groq-qwen"):
        conn.execute("INSERT INTO provider_counters VALUES (%s, 'd', %s, 100000)",
                     (t, now.replace(hour=0, minute=0, second=0, microsecond=0)))
    with pytest.raises(router.Busy) as e:
        ask(conn, cfg, profile="vision")
    assert e.value.retry_after >= 1 and fake.calls == []


def test_navbatda_kutib_boshagan_boginga_otadi(conn, cfg, fake):
    """Bo'g'in qisqa muddatga chetlatilgan: so'rov kutadi va qayta urinadi."""
    cfg.queue_wait = 30
    fake.on(FLASH, client.ProviderError("rate", "quota", 429, retry_after=0))
    fake.on(GEMMA, client.ProviderError("rate", "quota", 429, retry_after=0), "Gemma")
    out = router.complete(conn, cfg, router.Request(profile="vision", messages=[{"role": "user", "content": "x"}]),
                          sleep=lambda s: None)
    assert out["target"] in ("gemini-flash-lite", "gemma")


def test_joy_olish_limitdan_oshmaydi(conn, cfg):
    target = dataclasses.replace(cfg.targets["gemma"], rpm=3, rpd=None)
    now = datetime.now(timezone.utc)
    assert [router._acquire(conn, target, now) for _ in range(5)] == [True, True, True, False, False]


def test_kunlik_joy_toldi_daqiqalik_ham_olinmaydi(conn, cfg):
    target = dataclasses.replace(cfg.targets["gemma"], rpm=5, rpd=1)
    now = datetime.now(timezone.utc)
    assert router._acquire(conn, target, now) and not router._acquire(conn, target, now)
    assert conn.execute("SELECT n FROM provider_counters WHERE win = 'm'").fetchone()["n"] == 1


def test_kalitsiz_va_pullik_bogin_otkaziladi(conn, fake):
    cfg = config.load({**ENV, "GEMINI_API_KEY": ""})
    for t in ("groq-gpt-oss", "groq-qwen"):
        cfg.targets[t] = dataclasses.replace(cfg.targets[t], paid=True)
    with pytest.raises(router.Unavailable):
        ask(conn, cfg)
    assert fake.calls == []
    cfg.allow_paid = True
    fake.on(GPT_OSS, "Pullik")
    assert ask(conn, cfg)["target"] == "groq-gpt-oss"


def test_shaxsiy_malumot_modelga_ketmaydi(conn, cfg, fake):
    fake.on(FLASH, "ok")
    ask(conn, cfg, "Mening raqamim +998 90 123 45 67, email ali@mail.uz. 10110110 ni o'nlikka o'tkazing")
    sent = fake.last_messages[0]["content"]
    assert "123 45 67" not in sent and "ali@mail.uz" not in sent and "10110110" in sent

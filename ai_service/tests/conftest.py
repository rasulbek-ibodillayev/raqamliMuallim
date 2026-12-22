"""AI xizmati testlari: yagona test bazasi raqamli_test, alohida `ai_test` sxemasida (asosiy sayt jadvallariga tegmaydi).

Provayderlarga haqiqiy so'rov ketmaydi: `client.chat` soxta javob bilan almashtiriladi.
"""
import os

import pytest

from ai_service import client, config, db

TEST_DB = os.environ.get("AI_TEST_DATABASE_URL", "postgresql://raqamli:raqamli@localhost:5432/raqamli_test")
SCHEMA = "ai_test"
API_KEY = "k" * 40
ENV = {"AI_API_KEY": API_KEY, "AI_DATABASE_URL": TEST_DB, "AI_QUEUE_WAIT": "0",
       "GEMINI_API_KEY": "g-key", "GROQ_API_KEY": "q-key"}
_real_connect = db.connect          # api fiksturasi db.connect ni almashtiradi
TABLES = ("ai_cache, ai_usage, provider_state, provider_counters, rag_chunks, rag_sources, rag_pages, spec_topics, "
          "src_questions, src_question_occurrences, ai_streams, ai_konspekt, src_solutions, ai_darslar, ai_savollar, ai_mavzu_konspekt, catalog_lessons")


def _connect():
    return _real_connect(TEST_DB, options=f"-c search_path={SCHEMA},public")


@pytest.fixture(scope="session", autouse=True)
def _schema():
    assert TEST_DB.rsplit("/", 1)[-1].endswith("_test"), "testlar faqat *_test bazasida ishlaydi"
    with _connect() as conn:
        conn.execute(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")
        conn.execute(f"CREATE SCHEMA {SCHEMA}")
        db.migrate(conn)
    yield


@pytest.fixture(autouse=True)
def _no_vector_cache():
    """search._embed keshi testlar orasida o'tmasin (har test o'z soxta embedding'ini beradi)."""
    from ai_service import search
    search._VEC.clear()
    yield
    search._VEC.clear()


@pytest.fixture()
def conn():
    with _connect() as c:
        c.execute(f"TRUNCATE {TABLES} RESTART IDENTITY CASCADE")
        yield c


@pytest.fixture()
def cfg():
    return config.load(dict(ENV))


class FakeProviders:
    """Bo'g'in modeli bo'yicha navbatdagi javob: matn yoki ProviderError. Chaqiruvlar `calls` ro'yxatida."""

    def __init__(self):
        self.script: dict[str, list] = {}
        self.calls: list[str] = []
        self.last_messages: list[dict] | None = None

    def on(self, model: str, *answers):
        self.script.setdefault(model, []).extend(answers)

    def __call__(self, base_url, api_key, model, messages, **kw):
        self.calls.append(model)
        self.last_messages = messages
        queue = self.script.get(model)
        answer = queue.pop(0) if queue else client.ProviderError("transient", "skript yo'q", 503)
        if isinstance(answer, Exception):
            raise answer
        return client.Completion(answer, 10, 5, "stop")

    def stream(self, base_url, api_key, model, messages, **kw):
        """Oqim: javob so'zma-so'z; ("uzilish", matn) — matnni berib, keyin oqim uziladi."""
        self.calls.append(model)
        self.last_messages = messages
        queue = self.script.get(model)
        answer = queue.pop(0) if queue else client.ProviderError("transient", "skript yo'q", 503)
        if isinstance(answer, Exception):
            raise answer
        broken = isinstance(answer, tuple)
        text = answer[1] if broken else answer
        for word in text.split(" "):
            yield word + " "
        if broken:
            raise client.ProviderError("transient", "oqim uzildi")


@pytest.fixture()
def fake(monkeypatch):
    f = FakeProviders()
    monkeypatch.setattr(client, "chat", f)
    monkeypatch.setattr(client, "chat_stream", f.stream)
    return f


@pytest.fixture()
def api(cfg, monkeypatch):
    from ai_service import api as api_module
    monkeypatch.setattr(db, "connect", lambda url, **kw: _connect())
    app = api_module.create_app(cfg)
    app.testing = True
    return app.test_client()

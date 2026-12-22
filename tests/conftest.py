"""Pytest sozlamalari: ilova, test bazasi, mijoz va rol bilan kirish yordamchisi.

Testlar alohida PostgreSQL bazasida ishlaydi (TEST_DATABASE_URL, standart: docker-compose'dagi raqamli_test).
- Sessiya boshida jadvallar yaratiladi va namunaviy kontent (app/seed/namuna_kontent.json) bir marta yuklanadi.
- Har testdan keyin kontentdan boshqa hamma jadval (foydalanuvchilar, urinishlar, ...) tozalanadi.
- Kontentni o'zi yaratadigan yoki o'zgartiradigan test `fresh_content` fiksturasini oladi: boshida kontent bo'sh,
  oxirida namunaviy kontent qayta tiklanadi.
"""
import copy
import json
import os

import pytest
from sqlalchemy import text

from app import create_app
from app.extensions import db

JSON = {"Accept": "application/json"}
TEST_DB = os.environ.get("TEST_DATABASE_URL", "postgresql+psycopg://raqamli:raqamli@localhost:5432/raqamli_test")
CONFIG = {"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "test", "DEV_TOOLS": True,
          "SQLALCHEMY_DATABASE_URI": TEST_DB, "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1"}
CONTENT_TABLES = {"courses", "sections", "topics", "subtopics", "topic_prerequisites", "content_blocks",
                  "questions", "question_versions"}


def _delete(tables):
    with db.engine.begin() as conn:
        for t in reversed(db.metadata.sorted_tables):   # bolalar jadvali avval; kichik jadvallarda DELETE TRUNCATE'dan tez
            if t.name in tables:
                conn.execute(t.delete())


def _all_tables():
    return {t.name for t in db.metadata.sorted_tables}


def _load_seed():
    from app.cli import SEED_CONTENT
    from app.services.content_import import load
    load(copy.deepcopy(json.loads(SEED_CONTENT.read_text(encoding="utf-8"))), status="approved")


@pytest.fixture(scope="session", autouse=True)
def _schema():
    app = create_app(CONFIG)
    with app.app_context():
        assert db.engine.url.database.endswith("_test"), "testlar faqat *_test bazasida ishlaydi"
        with db.engine.begin() as conn:
            # Butun sxema: modeldan olib tashlangan eski jadvallar ham qolmasin
            conn.execute(text("DROP SCHEMA public CASCADE"))
            conn.execute(text("CREATE SCHEMA public"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
        db.create_all()
        _load_seed()
        yield
        db.engine.dispose()


@pytest.fixture()
def app():
    app = create_app(CONFIG)
    yield app
    with app.app_context():
        db.session.remove()
        _delete(_all_tables() - CONTENT_TABLES)
        with db.engine.begin() as conn:             # shablon generator testda tuzgan savollar keyingi testga o'tmasin
            conn.execute(text("DELETE FROM questions WHERE source = 'template'"))
        db.engine.dispose()


@pytest.fixture()
def fresh_content(app):
    """Kontent jadvallari bo'sh holda boshlanadi; test tugagach namunaviy kontent qayta yuklanadi."""
    with app.app_context():
        _delete(_all_tables())
    yield
    with app.app_context():
        db.session.remove()
        _delete(_all_tables())
        _load_seed()


def master(titles=None, status="done"):
    """Namunaviy o'qituvchida mavzular o'zlashtirilgan (ixtiyoriy testlar va attestatsiya shundan tuziladi). App konteksti ichida."""
    from sqlalchemy import select

    from app.cli import demo_user
    from app.models import Topic, UserTopicProgress
    uid = demo_user("user").id
    for t in db.session.scalars(select(Topic)):
        if (titles is None or t.title in titles) and db.session.get(UserTopicProgress, (uid, t.id)) is None:
            db.session.add(UserTopicProgress(user_id=uid, topic_id=t.id, status=status, best_pct=80, flags=[], lesson_pct=100))
    db.session.commit()


@pytest.fixture()
def as_role(app):
    """as_role("admin") → shu roldagi namunaviy akkaunt bilan kirgan mijoz (parol: parol1234)."""
    def make(role):
        c = app.test_client()
        assert c.get(f"/_rol/{role}").status_code == 302
        return c
    return make


@pytest.fixture()
def client(as_role):
    """Namunaviy o'qituvchi (Dilnoza Karimova, +998901234567) bilan kirgan mijoz."""
    return as_role("user")


@pytest.fixture()
def guest(app):
    """Tizimga kirmagan mijoz."""
    return app.test_client()


def read_all(uid, sid):
    """22.12: dars testi hamma material «O'qib chiqdim» qilingach ochiladi — hammasini o'qilgan deb belgilaydi."""
    from app.extensions import db
    from app.models import Subtopic
    from app.services import lesson_flow as lf
    sub = db.session.get(Subtopic, sid)
    for part in lf.part_ids(sub):
        lf.mark_read(uid, sub, part)

"""O'qituvchi ekranlari bazadan: mavzu sahifasi, dars bloklari, qidiruv, eslatmalar, hudud."""
import json

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import Subtopic, Topic, User
from app.services.content_import import load
from tests.conftest import JSON


def _topic_id(app, title="Python: shart operatorlari"):
    with app.app_context():
        return db.session.scalar(select(Topic.id).where(Topic.title == title))


def _me(app):
    with app.app_context():
        return db.session.scalar(select(User.id).where(User.phone == "+998901234567"))


def test_old_topic_page_redirects_to_lessons(app, client):
    """20.12: «Mavzu natijasi» sahifasi olib tashlandi — eski manzil mavzuning darslar ro'yxatiga olib boradi."""
    tid = _topic_id(app)
    r = client.get(f"/app/bilim/{tid}")
    assert r.status_code == 301 and r.headers["Location"].endswith(f"/app/dars/{tid}")


def _block_lessons(app, topic_id):
    """Mavzuning bloki bor darslari (matnli dars materiali)."""
    from app.models import ContentBlock
    with app.app_context():
        return list(db.session.scalars(select(Subtopic.id).where(Subtopic.topic_id == topic_id, select(ContentBlock.id).where(
            ContentBlock.subtopic_id == Subtopic.id).exists()).order_by(Subtopic.position, Subtopic.id)))


def test_lesson_renders_blocks(app, client):
    """20.12: mavzu sahifasi — darslar ro'yxati; matnli dars bloklari dars oqimining material bosqichida, «O'qib tugatdim»
    bilan; o'qituvchi rejimi yo'q."""
    tid = _topic_id(app)
    html = client.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert "matnli dars" in html and "/app/oqim/" in html and "data-teacher" not in html
    html = "".join(client.get(f"/app/oqim/{sid}").get_data(as_text=True) for sid in _block_lessons(app, tid))
    assert "Shart operatori mantiqiy ifodaning" in html       # text
    assert "flowchart TD" in html                             # mermaid (SVG yo'q — matni)
    assert "<th>Amal</th>" in html and "<td>teng emas</td>" in html   # table
    assert "data-tm-block" not in html and "js/teacher.js" not in html
    assert "/static/js/teacher.js" not in client.get("/sw.js").get_data(as_text=True)
    assert client.get("/app/dars/999999").status_code == 404


@pytest.mark.usefixtures("fresh_content")
def test_lesson_blocks_are_escaped_and_unsafe_sources_dropped(app, client):
    with app.app_context():
        load({"course": {"slug": "x", "title": "X"}, "sections": [{"title": "S", "topics": [{"title": "T", "subtopics": [
            {"title": "U", "blocks": [
                {"kind": "text", "data": {"body": "<script>alert(1)</script>"}},
                {"kind": "image", "data": {"src": "https://evil.example/x.png", "alt": "tashqi"}},
                {"kind": "image", "data": {"src": "img/savol-mantiqiy-sxema.svg", "alt": "ichki"}},
                {"kind": "video", "data": {"url": "javascript:alert(1)"}},
                {"kind": "mermaid", "data": {"svg": "<svg xmlns='http://www.w3.org/2000/svg'></svg>", "alt": "sxema"}},
            ]}]}]}]})
    html = "".join(client.get(f"/app/oqim/{sid}").get_data(as_text=True) for sid in _block_lessons(app, _topic_id(app, "T")))
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;alert(1)&lt;/script&gt;" in html
    assert "evil.example" not in html and "javascript:alert" not in html
    assert '/static/img/savol-mantiqiy-sxema.svg' in html
    assert 'src="data:image/svg+xml;base64,' in html


def test_search_index_and_notes_use_database_topics(app, client):
    tid = _topic_id(app, "Relyatsion model")
    html = client.get("/app/").get_data(as_text=True)
    index = json.loads(html.split("window.RM_SEARCH = ", 1)[1].split(";</script>", 1)[0])
    hit = next(i for i in index if i["t"] == "Relyatsion model")
    assert hit["u"] == f"/app/dars/{tid}" and hit["s"] == "Ma’lumotlar bazasi"
    assert "Relyatsion model" in client.get("/app/eslatmalar").get_data(as_text=True)


def test_unpublished_topic_is_hidden(app, client):
    tid = _topic_id(app, "Relyatsion model")
    with app.app_context():
        db.session.get(Topic, tid).is_published = False
        db.session.commit()
    try:
        assert client.get(f"/app/dars/{tid}").status_code == 404
        assert "Relyatsion model" not in client.get("/app/").get_data(as_text=True)
    finally:
        with app.app_context():
            db.session.get(Topic, tid).is_published = True
            db.session.commit()


def test_region_is_saved(app, client):
    r = client.post("/app/profil/hudud", data={"region": "Samarqand viloyati"}, headers=JSON)
    assert r.json["ok"]
    with app.app_context():
        assert db.session.get(User, _me(app)).region == "Samarqand viloyati"

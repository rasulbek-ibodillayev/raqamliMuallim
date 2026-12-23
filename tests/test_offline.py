"""Internet uzilganda: javoblar navbati, «Internet yo'q» sahifasi va Service Worker (oflayn paketlar 22.12 da olib tashlangan)."""
import re
from pathlib import Path

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import TestAttempt
from tests.conftest import JSON

STATIC = Path(__file__).resolve().parent.parent / "app" / "static"


def lesson_test(app, client):
    """Boshlangan dars testi: (uuid, savollar soni, mavzu, dars)."""
    client.get("/test/savol?turi=dars")
    with app.app_context():
        a = db.session.scalar(select(TestAttempt).where(TestAttempt.kind == "lesson"))
        return a.client_uuid, a.total, a.topic_id, a.subtopic_id


def test_late_answers_are_graded_and_resend_is_safe(app, client):
    u, total, _t, _s = lesson_test(app, client)
    body = {"kind": "lesson", "answers": [{"pos": p, "v": None if p else 0, "t": 1000, "at": 5} for p in range(total)]}
    end = {"kind": "lesson", "stage": None}
    assert client.post(f"/api/urinish/{u}/javoblar", json=body).json["ok"]
    r = client.post(f"/api/urinish/{u}/yakunlash", json=end).json
    assert r["ok"] and r["result_url"] == f"/test/urinish/{u}/natija"
    assert client.post(f"/api/urinish/{u}/yakunlash", json=end).json["ok"]          # navbat ikkinchi marta yuborsa ham
    assert client.get(r["result_url"]).status_code == 200
    with app.app_context():
        a = db.session.scalar(select(TestAttempt).where(TestAttempt.client_uuid == u))
        assert a.status == "submitted" and a.score_pct is not None and len(a.items) == total


def test_player_of_lesson_returns_to_lesson(app, client):
    u, _n, topic, sid = lesson_test(app, client)
    html = client.get(f"/test/urinish/{u}").text
    assert f"/app/dars/{topic}#k{sid}" in html and "Darsga qaytish" in html


def test_offline_shell_is_public_and_has_no_personal_data(client, guest):
    assert guest.get("/oflayn").status_code == 200
    html = client.get("/oflayn").text
    assert "Internet yo‘q" in html and "Dilnoza" not in html and "Karimova" not in html


@pytest.mark.parametrize("page", ["/app/", "/app/reja", "/oflayn"])
def test_offline_packs_are_gone(client, page):
    html = client.get(page, follow_redirects=True).text
    assert "Oflayn darslar" not in html and "/app/oflayn" not in html and "offline.js" not in html and "Yuklab olingan" not in html
    assert client.get("/app/oflayn").status_code == 404
    assert client.post("/api/oflayn/1", headers=JSON).status_code == 404


def test_token_endpoint_gives_working_token():
    from app import create_app
    from tests.conftest import CONFIG
    c = create_app({**CONFIG, "WTF_CSRF_ENABLED": True}).test_client()
    c.get("/_rol/user")
    r = c.get("/api/token")
    assert r.headers["Cache-Control"] == "no-store"
    u = "/api/urinish/00000000-0000-4000-8000-000000000000/javoblar"
    body = {"kind": "exam", "answers": [{"pos": 0, "v": 1}]}
    assert c.post(u, json=body).status_code == 400
    assert c.post(u, json=body, headers={"X-CSRFToken": r.json["token"]}).status_code == 404


def test_service_worker_files_exist():
    sw = (STATIC / "sw.js").read_text(encoding="utf-8")
    core = re.findall(r'"/static/([^"]+)"', sw)
    assert core and all((STATIC / f).is_file() for f in core)
    assert 'OFFLINE = "/oflayn"' in sw and "PACK" not in sw


def test_service_worker_does_not_handle_logout():
    """Clear-Site-Data worker'ni o'chiradi: /chiqish so'rovini worker uzatsa, sahifa qotib, tugma bir bosishda ishlamasdi (23.12)."""
    sw = (STATIC / "sw.js").read_text(encoding="utf-8")
    skip = sw.index('if (url.pathname === "/chiqish") return;')
    assert skip < sw.index("e.respondWith(")


def test_js_texts_are_translated_on_page(client):
    html = client.get("/app/").text
    assert '"logoutPending"' in html and '"pauseOffline"' in html and "{n} ta javob hali" in html

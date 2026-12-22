"""10b: 6 oy kirilmagan akkaunt — 14 kun oldin ogohlantirish (Telegram yoki email), keyin o'chirish. Telegram va SMTP soxta."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app import create_app
from app.extensions import db
from app.models import AuditLog, User
from app.services import inactive, jobs, mail
from app.services import telegram as tg
from tests.conftest import CONFIG

ENV = {**CONFIG, "SMTP_HOST": "smtp.sinov.uz", "SMTP_FROM": "noreply@rm.uz", "TELEGRAM_BOT_TOKEN": "123:test",
       "PUBLIC_URL": "https://rm.uz"}
NOW = datetime.now(timezone.utc)


@pytest.fixture()
def app():
    a = create_app(ENV)
    yield a
    with a.app_context():
        from tests.conftest import CONTENT_TABLES, _all_tables, _delete
        db.session.remove()
        _delete(_all_tables() - CONTENT_TABLES)
        db.engine.dispose()


@pytest.fixture()
def sent(monkeypatch):
    out = []
    monkeypatch.setattr(mail, "send", lambda m: out.append(("email", m["To"], m.get_content())))

    def api(method, **p):
        if p.get("chat_id") == 666:
            raise jobs.Fatal("Telegram 403: blocked")
        out.append(("telegram", p["chat_id"], p["text"]))
        return True
    monkeypatch.setattr(tg, "api", api)
    return out


N = iter(range(10_000))


def make(days: int, role="user", email=True, tg_id=None, active=True, warned: int | None = None) -> int:
    i = next(N)
    u = User(first_name="Ali", last_name="Valiyev", role=role, phone=f"+99890{i:07d}", email=f"u{i}@maktab.uz" if email else None,
             telegram_id=tg_id, is_active=active, last_seen_at=NOW - timedelta(days=days),
             warned_at=None if warned is None else NOW - timedelta(days=warned))
    db.session.add(u)
    db.session.commit()
    return u.id


def night(app):
    with app.app_context():
        r = inactive.nightly({})
        jobs.run_due()
        return r


def alive(app, uid):
    with app.app_context():
        return db.session.get(User, uid) is not None


def warned(app, uid):
    with app.app_context():
        return db.session.get(User, uid).warned_at


def test_warns_by_email_once(app, sent):
    with app.app_context():
        old, fresh = make(170), make(100)
    night(app)
    assert [s[0] for s in sent] == ["email"]
    text = sent[0][2]
    assert "Ali" in text and "https://rm.uz/kirish" in text and "Sertifikatlaringiz saqlanib qoladi" in text
    assert warned(app, old) is not None and warned(app, fresh) is None
    night(app)
    assert len(sent) == 1                                          # ikkinchi marta ogohlantirilmaydi


def test_telegram_first_and_fallback_to_email(app, sent):
    with app.app_context():
        by_tg, blocked = make(170, tg_id=555), make(170, tg_id=666)
    night(app)
    assert ("telegram", 555) in [s[:2] for s in sent]
    assert [s[0] for s in sent].count("email") == 1                # bot bloklangan: emailga
    with app.app_context():
        assert db.session.get(User, blocked).telegram_id is None
    assert warned(app, by_tg) and warned(app, blocked)


def test_deleted_after_notice(app, sent):
    with app.app_context():
        due = make(200, warned=15)
        early = make(200, warned=10)                               # 14 kun hali o'tmagan
        came_back = make(3, warned=20)                             # ogohlantirishdan keyin kirgan
        young = make(178, warned=15)                               # 6 oy hali to'lmagan
    r = night(app)
    assert not alive(app, due) and alive(app, early) and alive(app, came_back) and alive(app, young)
    with app.app_context():
        log = db.session.scalar(select(AuditLog).where(AuditLog.entity_id == str(due)))
        assert log.action == "delete_inactive" and log.actor_id is None
    assert r["n"] == 1


def test_no_channel_no_warning_no_deletion(app, sent):
    with app.app_context():
        uid = make(400, email=False)
    night(app)
    night(app)
    assert not sent and alive(app, uid) and warned(app, uid) is None


def test_staff_and_blocked_are_untouched(app, sent):
    with app.app_context():
        ids = [make(400, role="expert"), make(400, role="admin"), make(400, active=False),
               make(400, role="expert", warned=30), make(400, active=False, warned=30)]
    night(app)
    assert not sent and all(alive(app, i) for i in ids)


def test_failed_send_does_not_mark_warned(app, monkeypatch):
    def down(_m):
        raise mail.MailError("SMTP: TimeoutError")
    monkeypatch.setattr(mail, "send", down)
    with app.app_context():
        uid = make(170)
    night(app)
    assert warned(app, uid) is None
    with app.app_context():                                        # o'chirilmaydi ham
        u = db.session.get(User, uid)
        u.last_seen_at = NOW - timedelta(days=300)
        db.session.commit()
    night(app)
    assert alive(app, uid)


def test_user_who_returns_is_warned_again_later(app, sent):
    with app.app_context():
        uid = make(170, warned=200)                                # avvalgi ogohlantirishdan keyin kirgan, yana 170 kun kirmadi
    night(app)
    assert len(sent) == 1 and warned(app, uid) > NOW - timedelta(minutes=5) and alive(app, uid)


def test_task_is_scheduled(app):
    with app.app_context():
        t = jobs.TASKS["inactive"]
        assert t.every is not None and t.lane == jobs.SLOW


def test_eslatma_faqat_kirishdan_keyin(app, guest):
    """20.12: «6 oy kirilmasa o'chiriladi» eslatmasi bosh sahifada faqat ro'yxatdan o'tish yoki kirishdan keyin bir marta."""
    from app.cli import demo_user
    from tests.conftest import JSON
    with app.app_context():
        demo_user("user")
    note = "davomida kirilmasa, u avtomatik o‘chiriladi"
    assert guest.post("/kirish", data={"login": "+998901234567", "pw": "parol1234"}, headers=JSON).json["ok"]
    html = guest.get("/app/").get_data(as_text=True)
    assert note in html or "Diagnostika" in html                   # yangi o'qituvchiga avval diagnostika taklifi
    if note in html:
        assert note not in guest.get("/app/").get_data(as_text=True)   # sahifa qayta ochilsa — chiqmaydi

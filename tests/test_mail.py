"""12: email — tasdiqlash kodi, ekspert taklifnomasi, bildirishnomalar, SMTP xatolari. SMTP soxta (FakeMail)."""
import re
import smtplib

import pytest
from sqlalchemy import select

from app import create_app
from app.cli import demo_user
from app.extensions import db
from app.models import CodeRequest, ExpertInvite, Job, User
from app.services import codes, jobs, mail, notify
from tests.conftest import CONFIG, JSON

MAIL = {**CONFIG, "SMTP_HOST": "smtp.sinov.uz", "SMTP_PORT": "465", "SMTP_USER": "resend", "SMTP_PASS": "kalit",
        "SMTP_FROM": "noreply@rm.uz", "PUBLIC_URL": "https://rm.uz"}


class FakeMail:
    def __init__(self):
        self.sent = []

    def __call__(self, msg):
        self.sent.append(msg)

    def to(self, addr):
        return [m for m in self.sent if m["To"] == addr]

    def code(self, addr):
        return re.search(r"\b(\d{6})\b", self.to(addr)[-1]["Subject"]).group(1)


@pytest.fixture()
def app():
    a = create_app(MAIL)
    yield a
    with a.app_context():
        from tests.conftest import CONTENT_TABLES, _all_tables, _delete
        db.session.remove()
        _delete(_all_tables() - CONTENT_TABLES)
        db.engine.dispose()


@pytest.fixture()
def fake(monkeypatch):
    f = FakeMail()
    monkeypatch.setattr(mail, "send", f)
    return f


def run(app):
    with app.app_context():
        jobs.run_due()


# ---------------- Tasdiqlash kodi ----------------

def test_registration_code_by_email(app, fake):
    c = app.test_client()
    assert c.post("/royxat/email/kod", data={"email": "Malika@Maktab.uz"}, headers=JSON).json["ok"]
    with app.app_context():
        assert "123456" not in str(db.session.scalars(select(Job.data)).all())
    # Kod hali yuborilmagan va namunaviy 123456 qabul qilinmaydi
    r = c.post("/royxat/email", data={"email": "malika@maktab.uz", "otp": list("123456")}, headers=JSON)
    assert not r.json["ok"]
    run(app)
    m = fake.to("malika@maktab.uz")[-1]
    code = fake.code("malika@maktab.uz")
    assert code in m.get_content() and "15 daqiqa" in m.get_content() and m["From"] == "raqamliMuallim <noreply@rm.uz>"
    with app.app_context():
        assert db.session.scalar(select(CodeRequest.code_hash)) not in (None, code)     # bazada faqat xesh
        assert not db.session.scalars(select(Job)).all()                                  # manzil navbatda qolmadi
    assert c.post("/royxat/email", data={"email": "malika@maktab.uz", "otp": list(code)}, headers=JSON).json["ok"]


def test_dev_demo_code_still_works_without_smtp():
    a = create_app(CONFIG)
    try:
        c = a.test_client()
        assert c.post("/royxat/email/kod", data={"email": "a@b.uz"}, headers=JSON).json["ok"]
        assert c.post("/royxat/email", data={"email": "a@b.uz", "otp": list("123456")}, headers=JSON).json["ok"]
    finally:
        with a.app_context():
            from tests.conftest import CONTENT_TABLES, _all_tables, _delete
            _delete(_all_tables() - CONTENT_TABLES)
            db.engine.dispose()


def test_server_sends_email_code(app, fake):
    a = create_app({**MAIL, "DEV_TOOLS": False})
    r = a.test_client().post("/royxat/email/kod", data={"email": "a@b.uz"}, headers=JSON)
    assert r.json["ok"]
    run(a)
    assert fake.to("a@b.uz")


def test_reset_by_email(app, fake):
    with app.app_context():
        u = demo_user("user")
        email = u.email
    c = app.test_client()
    assert c.post("/parol-tiklash/kod", data={"who": email}, headers=JSON).json["ok"]
    run(app)
    assert c.post("/parol-tiklash/kod-tekshirish", data={"otp": list(fake.code(email))}, headers=JSON).json["ok"]
    assert c.post("/parol-tiklash", data={"p1": "yangi12345", "p2": "yangi12345"}, headers=JSON).json["ok"]
    with app.app_context():
        assert User.by_login(email).check_password("yangi12345")


def test_reset_for_unknown_email_sends_nothing(app, fake):
    c = app.test_client()
    r = c.post("/parol-tiklash/kod", data={"who": "yoq@maktab.uz"}, headers=JSON)
    assert r.json["ok"] and "yuborildi" in r.json["message"]           # javob bir xil: email borligi oshkor emas
    run(app)
    assert not fake.sent


def test_contact_change_to_email(app, fake):
    c = app.test_client()
    c.get("/_rol/user")
    r = c.post("/app/profil/aloqa/kod", data={"method": "email", "contact": "Yangi@Maktab.uz", "pw": "parol1234"}, headers=JSON)
    assert r.json["ok"]
    run(app)
    assert c.post("/app/profil/aloqa/tasdiq", data={"otp": list(fake.code("yangi@maktab.uz"))}, headers=JSON).json["ok"]
    with app.app_context():
        assert User.by_login("yangi@maktab.uz").first_name == "Dilnoza"


def test_stale_request_is_not_sent(app, fake):
    from datetime import datetime, timedelta, timezone
    c = app.test_client()
    c.post("/royxat/email/kod", data={"email": "a@b.uz"}, headers=JSON)
    with app.app_context():
        req = db.session.scalar(select(CodeRequest))
        req.created_at = datetime.now(timezone.utc) - timedelta(seconds=codes.TTL + 1)
        db.session.commit()
    run(app)
    assert not fake.sent


# ---------------- Taklifnoma va bildirishnoma ----------------

def test_expert_invite_by_email(app, as_role, fake):
    admin = as_role("admin")
    r = admin.post("/admin/ekspertlar", data={"name": "Nodira Saidova", "contact": "Nodira@Maktab.uz", "perms": ["questions"]},
                   headers=JSON)
    assert "nodira@maktab.uz manziliga yuborildi" in r.json["message"]
    run(app)
    text = fake.to("nodira@maktab.uz")[-1].get_content()
    with app.app_context():
        inv = db.session.scalar(select(ExpertInvite))
        old = __import__("app").invites.token(inv)
        assert "Nodira Saidova" in text and f"https://rm.uz/taklif/{old}" in text
        iid = inv.id
    admin.post("/admin/ekspertlar/taklif", data={"action": "resend", "id": str(iid)})
    run(app)
    new = fake.to("nodira@maktab.uz")[-1].get_content()
    assert len(fake.sent) == 2 and old not in new and "https://rm.uz/taklif/" in new


def test_phone_invite_is_not_mailed(app, as_role, fake):
    r = as_role("admin").post("/admin/ekspertlar", data={"name": "Nodira Saidova", "contact": "93 555 11 22", "perms": ["questions"]},
                              headers=JSON)
    assert "nusxalab" in r.json["message"]
    run(app)
    assert not fake.sent


def test_notifications_go_to_email_without_telegram(app, fake):
    with app.app_context():
        u = demo_user("user")
        email, uid = u.email, u.id
        notify.add(uid, notify.PASSWORD)
        db.session.commit()
    run(app)
    m = fake.to(email)[-1]
    assert m["Subject"] == "Parolingiz yangilandi" and "https://rm.uz/app/profil" in m.get_content()
    with app.app_context():
        db.session.get(User, uid).telegram_id = 5550001      # Telegram ulangan: xat emas, Telegram
        notify.add(uid, notify.PASSWORD)
        db.session.commit()
    run(app)
    assert len(fake.sent) == 1


def test_bell_shows_email_channel(app):
    c = app.test_client()
    c.get("/_rol/user")
    assert "Email orqali ham yuboriladi" in c.get("/app/").text


# ---------------- SMTP ----------------

class FakeSMTP:
    error = None
    log = []

    def __init__(self, host, port, timeout=None, context=None):
        FakeSMTP.log.append(("connect", host, port))

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def starttls(self, context=None):
        FakeSMTP.log.append(("starttls",))

    def login(self, user, pw):
        FakeSMTP.log.append(("login", user))
        if FakeSMTP.error == "auth":
            raise smtplib.SMTPAuthenticationError(535, b"bad key")

    def send_message(self, msg):
        if isinstance(FakeSMTP.error, Exception):
            raise FakeSMTP.error
        FakeSMTP.log.append(("send", msg["To"]))


@pytest.fixture()
def smtp(monkeypatch):
    FakeSMTP.error, FakeSMTP.log = None, []
    monkeypatch.setattr(smtplib, "SMTP_SSL", FakeSMTP)
    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)
    return FakeSMTP


def test_smtp_ssl_and_starttls(app, smtp):
    with app.app_context():
        mail.send(mail.build("a@b.uz", "Mavzu", "Matn"))
        assert smtp.log == [("connect", "smtp.sinov.uz", 465), ("login", "resend"), ("send", "a@b.uz")]
        app.config["SMTP_PORT"] = "587"
        smtp.log = []
        mail.send(mail.build("a@b.uz", "Mavzu", "Matn"))
        assert smtp.log[:2] == [("connect", "smtp.sinov.uz", 587), ("starttls",)]


def test_smtp_errors(app, smtp):
    with app.app_context():
        msg = mail.build("a@b.uz", "Mavzu", "Matn")
        smtp.error = "auth"
        with pytest.raises(jobs.Fatal):
            mail.send(msg)
        smtp.error = smtplib.SMTPRecipientsRefused({"a@b.uz": (550, b"no such user")})
        with pytest.raises(jobs.Fatal):
            mail.send(msg)
        smtp.error = smtplib.SMTPRecipientsRefused({"a@b.uz": (451, b"try later")})
        with pytest.raises(mail.MailError):
            mail.send(msg)
        smtp.error = smtplib.SMTPDataError(421, b"busy")
        with pytest.raises(mail.MailError):
            mail.send(msg)
        smtp.error = TimeoutError()
        with pytest.raises(mail.MailError) as e:
            mail.send(msg)
        assert "kalit" not in str(e.value)


def test_failed_mail_is_retried(app, smtp):
    c = app.test_client()
    c.post("/royxat/email/kod", data={"email": "a@b.uz"}, headers=JSON)
    smtp.error = smtplib.SMTPDataError(421, b"busy")
    run(app)
    with app.app_context():
        job = db.session.scalar(select(Job).where(Job.kind == "mail_code"))
        assert job is not None and job.attempts == 1 and job.run_at is not None


def test_cli_mail_test(app, smtp):
    with app.app_context():                                       # testlarning umumiy konteksti emas, shu app
        r = app.test_cli_runner().invoke(args=["email-sinov", "a@b.uz"])
        assert "Yuborildi" in r.output and ("send", "a@b.uz") in smtp.log
        smtp.error = "auth"
        r = app.test_cli_runner().invoke(args=["email-sinov", "a@b.uz"])
    assert r.exit_code != 0 and "Yuborilmadi" in r.output and "kalit" not in r.output

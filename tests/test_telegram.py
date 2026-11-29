"""11: Telegram bot — raqamni tasdiqlash, kod, ekspert taklifnomasi, bildirishnomalar, webhook. Telegram soxta (FakeTg)."""
import pytest
from sqlalchemy import func, select

from app import create_app
from app.cli import demo_user
from app.extensions import db
from app.models import CodeRequest, ExpertInvite, Job, User
from app.services import codes, jobs, notify
from app.services import telegram as tg
from tests.conftest import CONFIG, JSON

TG = {**CONFIG, "TELEGRAM_BOT_TOKEN": "123:test", "TELEGRAM_BOT_NAME": "sinovBot", "PUBLIC_URL": "https://rm.uz"}
ME, OTHER = 5550001, 5550002


class FakeTg:
    def __init__(self):
        self.sent = []

    def __call__(self, method, **p):
        self.sent.append((method, p))
        return {"username": "sinovBot"} if method == "getMe" else True

    def texts(self, chat=None):
        return [p["text"] for m, p in self.sent if m == "sendMessage" and (chat is None or p["chat_id"] == chat)]

    def code(self, chat=ME):
        import re
        return re.search(r"<b>(\d{6})</b>", self.texts(chat)[-1]).group(1)


@pytest.fixture()
def app():
    a = create_app(TG)
    yield a
    with a.app_context():
        from tests.conftest import CONTENT_TABLES, _all_tables, _delete
        db.session.remove()
        _delete(_all_tables() - CONTENT_TABLES)
        db.engine.dispose()


@pytest.fixture()
def fake(monkeypatch):
    f = FakeTg()
    monkeypatch.setattr(tg, "api", f)
    return f


@pytest.fixture()
def guest(app):
    return app.test_client()


@pytest.fixture()
def bot(app, fake):
    """bot(update) — webhook'ga yuboradi va navbatdagi xabarlarni jo'natadi."""
    c = app.test_client()
    with app.app_context():
        secret = tg.webhook_secret()

    def send(update, secret_=None):
        r = c.post("/telegram/webhook", json=update, headers={"X-Telegram-Bot-Api-Secret-Token": secret_ or secret})
        with app.app_context():
            jobs.run_due()
        return r
    return send


def start(arg="", uid=ME, lang="uz"):
    return {"update_id": 1, "message": {"chat": {"id": uid, "type": "private"}, "from": {"id": uid, "language_code": lang},
                                        "text": f"/start {arg}".strip()}}


def contact(phone, uid=ME, owner=None):
    return {"update_id": 2, "message": {"chat": {"id": uid, "type": "private"}, "from": {"id": uid},
                                        "contact": {"phone_number": phone, "user_id": owner or uid}}}


def link_of(app, req_id):
    with app.app_context():
        return db.session.get(CodeRequest, req_id).link


def last_req(app):
    with app.app_context():
        return db.session.scalar(select(CodeRequest.id).order_by(CodeRequest.id.desc()))


# ---------------- Ro'yxatdan o'tish ----------------

def test_registration_by_bot_code(app, guest, bot, fake):
    assert guest.post("/royxat", data={"phone": "90 765 43 21"}, headers=JSON).json["ok"]
    page = guest.get("/royxat/telegram").text
    link = link_of(app, last_req(app))
    assert f"https://t.me/sinovBot?start={link}" in page and "Namunada" not in page and "rmCodeTimer(900)" in page
    # Kod hali yuborilmagan: 123456 ham ishlamaydi
    r = guest.post("/royxat/telegram", data={"otp": list("123456")}, headers=JSON)
    assert "botni oching" in r.json["errors"]["otp"]
    bot(start(link))
    assert "Raqamni ulashish" in str(fake.sent[-1])
    bot(contact("998907654321"))
    code = fake.code()
    with app.app_context():
        assert db.session.scalar(select(CodeRequest.code_hash)) != code      # bazada faqat xesh
        assert code not in str(db.session.scalars(select(Job.data)).all())
    assert guest.post("/royxat/telegram", data={"otp": list(code)}, headers=JSON).json["ok"]
    r = guest.post("/royxat/malumotlar", headers=JSON, data={
        "fn": "Malika", "ln": "Tursunova", "pw": "parol1234", "pw2": "parol1234", "secret": "olma daraxti", "consent": "1"})
    assert r.json["ok"]
    with app.app_context():
        u = User.by_login("+998907654321")
        assert u.telegram_id == ME and db.session.scalar(select(func.count()).select_from(CodeRequest)) == 0
        assert u.check_password("parol1234") and u.check_secret("olma daraxti")


def test_code_works_once_and_expires(app, guest, bot, fake):
    guest.post("/royxat", data={"phone": "90 765 43 21"}, headers=JSON)
    bot(start(link_of(app, last_req(app))))
    bot(contact("+998907654321"))
    code = fake.code()
    assert guest.post("/royxat/telegram", data={"otp": list(code)}, headers=JSON).json["ok"]
    assert guest.post("/royxat/telegram", data={"otp": list(code)}, headers=JSON).status_code == 422
    guest.post("/royxat", data={"phone": "90 765 43 21"}, headers=JSON)
    bot(start(link_of(app, last_req(app))))
    bot(contact("+998907654321"))
    with app.app_context():
        db.session.execute(db.update(CodeRequest).values(expires_at=func.now()))
        db.session.commit()
    assert guest.post("/royxat/telegram", data={"otp": list(fake.code())}, headers=JSON).status_code == 422


def test_foreign_contact_is_refused(app, guest, bot, fake):
    guest.post("/royxat", data={"phone": "90 765 43 21"}, headers=JSON)
    bot(start(link_of(app, last_req(app))))
    bot(contact("+998907654321", owner=OTHER))                     # forward qilingan begona kontakt
    assert "o‘z raqamingizni" in fake.texts()[-1] and not any("<b>" in t for t in fake.texts())


def test_continue_with_telegram_number(app, guest, bot, fake):
    guest.post("/royxat", data={"phone": "90 765 43 21"}, headers=JSON)
    link = link_of(app, last_req(app))
    bot(start(link))
    bot(contact("+998931112233"))
    msg = [p for m, p in fake.sent if m == "sendMessage"][-1]
    assert "+998 93 111 22 33" in msg["text"] and msg["reply_markup"]["inline_keyboard"][0][0]["callback_data"] == f"alt:{link}"
    bot({"update_id": 3, "callback_query": {"id": "q", "from": {"id": ME}, "data": f"alt:{link}"}})
    assert guest.post("/royxat/telegram", data={"otp": list(fake.code())}, headers=JSON).json["ok"]
    guest.post("/royxat/malumotlar", headers=JSON, data={
        "fn": "Malika", "ln": "Tursunova", "pw": "parol1234", "pw2": "parol1234", "secret": "olma daraxti", "consent": "1"})
    with app.app_context():
        assert User.by_login("+998931112233") is not None and User.by_login("+998907654321") is None
    # Boshqa odam bu tugmani bosa olmaydi
    bot({"update_id": 4, "callback_query": {"id": "q", "from": {"id": OTHER}, "data": f"alt:{link}"}})
    assert "muddati o‘tgan" in fake.texts(OTHER)[-1]


def test_reset_code_comes_at_once_when_telegram_linked(app, guest, bot, fake):
    with app.app_context():
        demo_user("user").telegram_id = ME
        db.session.commit()
    guest.post("/parol-tiklash/kod", data={"who": "+998901234567"}, headers=JSON)
    with app.app_context():
        jobs.run_due()
    code = fake.code()
    assert guest.post("/parol-tiklash/kod-tekshirish", data={"otp": list(code)}, headers=JSON).json["ok"]
    assert guest.post("/parol-tiklash", data={"p1": "yangiparol1", "p2": "yangiparol1"}, headers=JSON).json["ok"]


def test_reset_by_other_number_is_refused(app, guest, bot, fake):
    demo = None
    with app.app_context():
        demo = demo_user("user").id
    r = guest.post("/parol-tiklash/kod", data={"who": "+998901234567"}, headers=JSON)
    assert r.json["data"]["bot"].startswith("https://t.me/sinovBot?start=")
    bot(start(r.json["data"]["bot"].rsplit("=", 1)[1]))
    bot(contact("+998931112233"))
    assert "mos emas" in fake.texts()[-1] and demo


def test_contact_change_links_new_telegram(app, fake, bot):
    c = app.test_client()
    c.get("/_rol/user")
    r = c.post("/app/profil/aloqa/kod", data={"method": "phone", "contact": "93 111 22 33", "pw": "parol1234"}, headers=JSON)
    link = r.json["data"]["bot"].rsplit("=", 1)[1]
    bot(start(link))
    bot(contact("+998931112233"))
    assert c.post("/app/profil/aloqa/tasdiq", data={"otp": list(fake.code())}, headers=JSON).json["ok"]
    with app.app_context():
        u = User.by_login("+998931112233")
        assert u.telegram_id == ME and u.first_name == "Dilnoza"


def test_email_still_not_sent_on_server(app):
    a = create_app({**TG, "DEV_TOOLS": False})
    r = a.test_client().post("/royxat/email/kod", data={"email": "a@b.uz"}, headers=JSON)
    assert "hali ulanmagan" in r.json["errors"]["email"]
    # Telefon esa server rejimida ham ishlaydi
    assert a.test_client().post("/royxat", data={"phone": "90 765 43 21"}, headers=JSON).json["ok"]


# ---------------- Bot: boshqa holatlar ----------------

def test_linking_existing_account_and_stop(app, bot, fake):
    with app.app_context():
        demo_user("user")
    bot(start())
    bot(contact("+998901234567"))
    assert "ulandi" in fake.texts()[-1]
    with app.app_context():
        assert User.by_login("+998901234567").telegram_id == ME
    bot({"update_id": 9, "message": {"chat": {"id": ME, "type": "private"}, "from": {"id": ME}, "text": "/stop"}})
    with app.app_context():
        assert User.by_login("+998901234567").telegram_id is None
    assert "o‘chirildi" in fake.texts()[-1]


def test_unknown_number_and_old_link(app, bot, fake):
    bot(start("yaroqsiz"))
    assert "muddati o‘tgan" in fake.texts()[-1]
    bot(contact("+998931112233"))
    assert "Avval saytda" in fake.texts()[-1]
    bot(start(lang="ru"))
    assert fake.texts()[-1]                                        # tarjima yo'q bo'lsa o'zbekcha


def test_expert_invite_link_comes_from_bot(app, as_role, bot, fake):
    admin = as_role("admin")
    admin.post("/admin/ekspertlar", data={"name": "Nodira Saidova", "contact": "93 555 11 22", "perms": ["questions"]})
    bot(start())
    bot(contact("+998935551122"))
    text = fake.texts()[-1]
    assert "ekspert sifatida taklif" in text and "https://rm.uz/taklif/" in text
    with app.app_context():
        inv = db.session.scalar(select(ExpertInvite))
        assert f"/taklif/{__import__('app').invites.token(inv)}" in text


def test_webhook_rejects_foreign_requests(app, bot, fake):
    assert bot(start(), secret_="soxta").status_code == 403
    c = app.test_client()
    assert c.post("/telegram/webhook", json=start()).status_code == 403
    assert not fake.sent
    plain = create_app(CONFIG).test_client()                       # token yo'q — webhook ham yo'q
    assert plain.post("/telegram/webhook", json=start()).status_code == 404


def test_bad_updates_are_harmless(app, bot, fake):
    for u in ({}, {"message": {}}, {"message": {"chat": {"type": "group", "id": 1}, "from": {"id": 1}, "text": "/start"}},
              {"message": {"chat": {"type": "private", "id": 1}, "from": {"id": 1, "is_bot": True}, "text": "/start"}},
              [1, 2], "x"):
        assert bot(u).status_code == 200
    assert not fake.texts(1)


def test_bot_flood_is_limited(app, bot, fake):
    for _n in range(35):
        bot(start())
    assert len(fake.texts()) == 30


# ---------------- Bildirishnomalar va yuborish xatolari ----------------

def test_notifications_go_to_telegram(app, fake):
    with app.app_context():
        uid = demo_user("user").id
        notify.add(uid, notify.PASSWORD)
        db.session.commit()
        jobs.run_due()
        assert not fake.texts()                                    # Telegram ulanmagan
        u = db.session.get(User, uid)
        u.telegram_id = ME
        notify.add(u.id, notify.PASSWORD)
        db.session.commit()
        jobs.run_due()
    text = fake.texts(ME)[-1]
    assert "Parolingiz yangilandi" in text and "https://rm.uz/app/profil" in text


def test_blocked_bot_unlinks_user(app, monkeypatch):
    def blocked(method, **p):
        raise jobs.Fatal("Telegram 403: bot was blocked by the user")
    monkeypatch.setattr(tg, "api", blocked)
    with app.app_context():
        u = demo_user("user")
        u = db.session.get(User, u.id)
        u.telegram_id = ME
        notify.add(u.id, notify.PASSWORD)
        db.session.commit()
        jobs.run_due()
        assert User.by_login("+998901234567").telegram_id is None


def test_telegram_limit_is_retried_later(app, monkeypatch):
    calls = []

    def busy(method, **p):
        calls.append(method)
        raise jobs.Retry(42, "Telegram: 429")
    monkeypatch.setattr(tg, "api", busy)
    with app.app_context():
        tg.say(ME, "start")
        db.session.commit()
        jobs.run_due()
        j = db.session.scalar(select(Job))
        assert j.attempts == 0 and "429" in j.error and calls == ["sendMessage"]


def test_api_errors(app, monkeypatch):
    import io
    import urllib.error
    import urllib.request

    def fail(code, body=b"{}"):
        def opener(req, timeout):
            raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(body))
        monkeypatch.setattr(urllib.request, "urlopen", opener)
    with app.app_context():
        fail(429, b'{"ok":false,"parameters":{"retry_after":17}}')
        with pytest.raises(jobs.Retry) as e:
            tg.api("sendMessage")
        assert e.value.seconds == 17
        fail(403)
        with pytest.raises(jobs.Fatal):
            tg.api("sendMessage")
        fail(400, b'{"description":"chat not found"}')
        with pytest.raises(tg.TelegramError, match="chat not found"):
            tg.api("sendMessage")
        fail(502)
        with pytest.raises(jobs.Retry):
            tg.api("sendMessage")


def test_token_never_leaks_in_errors(app, monkeypatch):
    import urllib.error
    import urllib.request

    def down(req, timeout):
        raise urllib.error.URLError("123:test refused")
    monkeypatch.setattr(urllib.request, "urlopen", down)
    with app.app_context():
        with pytest.raises(jobs.Retry) as e:
            tg.api("getMe")
        assert "123:test" not in str(e.value)


def test_cli_connect(app, fake):
    with app.app_context():                                       # testlarning umumiy konteksti emas, shu app
        r = app.test_cli_runner().invoke(args=["telegram-ulash", "https://rm.uz"])
        bad = app.test_cli_runner().invoke(args=["telegram-ulash", "http://rm.uz"])
    assert r.exit_code == 0 and "@sinovBot" in r.output and bad.exit_code != 0
    p = dict(fake.sent)["setWebhook"]
    assert p["url"] == "https://rm.uz/telegram/webhook" and len(p["secret_token"]) == 48


def test_profile_shows_telegram_state(app, fake):
    c = app.test_client()
    c.get("/_rol/user")
    assert "Telegram ulanmagan" in c.get("/app/profil").text and "Telegram orqali ham yuboriladi" not in c.get("/app/").text
    with app.app_context():
        User.by_login("+998901234567").telegram_id = ME
        db.session.commit()
    assert "Telegram ulangan" in c.get("/app/profil").text and "Telegram orqali ham yuboriladi" in c.get("/app/").text


def test_old_requests_are_purged(app):
    from app.services import tasks
    with app.app_context():
        db.session.add(CodeRequest(key=1, link="a", purpose=1, created_at=func.now() - db.text("interval '2 days'")))
        db.session.add(CodeRequest(key=2, link="b", purpose=1))
        db.session.commit()
        tasks.cleanup({})
        db.session.commit()
        assert db.session.scalar(select(func.count()).select_from(CodeRequest)) == 1

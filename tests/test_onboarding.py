"""Yangi o'qituvchi: diagnostika yoki umumiy reja, bo'sh bo'limlar, ixtiyoriy testlar faqat o'zlashtirilgan mavzudan."""
import pytest
from sqlalchemy import func, select

from app.extensions import db
from app.models import TestAttempt, User
from app.services import attempts as at
from app.services import test_builder as tb
from tests.conftest import JSON, master

PHONE = "+998907654321"


@pytest.fixture()
def newbie(app, guest):
    """Ro'yxatdan endigina o'tgan o'qituvchi (diagnostika bo'yicha hali qaror qilmagan)."""
    guest.post("/royxat", data={"phone": PHONE}, headers=JSON)
    guest.post("/royxat/telegram", data={"otp": list("123456")}, headers=JSON)
    r = guest.post("/royxat/malumotlar", headers=JSON, data={"fn": "Malika", "ln": "Tursunova", "pw": "parol1234",
                                                             "pw2": "parol1234", "secret": "olma daraxti", "consent": "1"})
    assert r.json["ok"]
    return guest


def mode(app):
    with app.app_context():
        return User.by_login(PHONE).start_mode


@pytest.mark.parametrize("url", ["/app/reja", "/app/testlar", "/app/tutor", "/app/eslatmalar", "/app/sertifikatlar",
                                 "/test/savol?turi=dars", "/test/sinov", "/app/natijalar", "/app/muhokamalar", "/app/oflayn"])
def test_new_user_must_decide_first(newbie, url):
    r = newbie.get(url)
    if url == "/app/oflayn":                                       # oflayn sahifa doim ochiq
        assert r.status_code == 200
        return
    assert r.status_code == 302 and r.location.endswith("/app/"), url
    assert newbie.get(url, headers=JSON).status_code == 403


def test_choice_page_is_open(newbie):
    html = newbie.get("/app/diagnostika").text
    assert 'value="diag"' in html and 'value="plain"' in html and "Rad etish" in html
    assert newbie.get("/chiqish").status_code == 302                        # chiqish ham ochiq


def test_accept_starts_diagnostic_and_plan_waits_for_it(app, newbie):
    r = newbie.post("/app/boshlash", data={"choice": "diag"})
    assert r.location.endswith("/test/savol?turi=diagnostika") and mode(app) == "diag"
    assert newbie.get(r.location).location.startswith("/test/urinish/")
    assert newbie.get("/app/reja").location.endswith("/app/")      # diagnostika yakunlanmaguncha yopiq
    home = newbie.get("/app/").text
    assert "Diagnostikani davom ettirish" in home and "/test/urinish/" in home and "Rad etish" in home
    # Diagnostika yakunlangach — natijadan tuzilgan reja
    with app.app_context():
        a = db.session.scalar(select(TestAttempt).where(TestAttempt.kind == "diagnostic"))
        while a.status == "in_progress":
            at.finish(a, a.stage)
    assert "Reja diagnostika natijasidan tuziladi" not in newbie.get("/app/reja").text
    assert "1 / 3" in newbie.get("/app/").text


def test_decline_gives_general_plan(app, newbie):
    r = newbie.post("/app/boshlash", data={"choice": "plain"}, headers=JSON)
    assert r.json["ok"] and r.json["redirect"] == "/app/" and mode(app) == "plain"
    assert "2 qadamda" in newbie.get("/app/").text
    plan = newbie.get("/app/reja").text
    assert "Reja diagnostika natijasidan tuziladi" not in plan and "O‘zlashtirish holati" in plan
    assert "Diagnostikani boshlash" in newbie.get("/app/diagnostika").text        # keyin ham topshirish mumkin


def test_give_up_diagnostic_midway(app, newbie):
    newbie.post("/app/boshlash", data={"choice": "diag"})
    newbie.get("/test/savol?turi=diagnostika")
    newbie.post("/app/boshlash", data={"choice": "plain"})
    with app.app_context():
        a = db.session.scalar(select(TestAttempt).where(TestAttempt.kind == "diagnostic"))
        assert a.status == "abandoned" and mode(app) == "plain"


def test_bad_choice(newbie):
    assert newbie.post("/app/boshlash", data={"choice": "x"}, headers=JSON).status_code == 422


def test_existing_and_staff_are_not_stopped(client, as_role):
    assert client.get("/app/").status_code == 200
    assert as_role("expert").get("/ekspert/").status_code == 200


# ---------------- Bo'sh bo'limlar ----------------

def test_new_user_sections_are_empty(app, newbie):
    newbie.post("/app/boshlash", data={"choice": "plain"})
    assert 'data-role="ai"' not in newbie.get("/app/tutor").text
    assert "window.RM_NOTES = []" in newbie.get("/app/eslatmalar").text
    assert "Hali muhokama yo‘q" in newbie.get("/app/muhokamalar").text
    assert newbie.get("/app/muhokama").location.endswith("/app/muhokamalar")
    html = newbie.get("/app/sertifikatlar").text
    assert "Hali sertifikat yo‘q" in html and "INF-2026-000123" not in html


def test_samples_still_on_screens_page(client):
    assert 'data-role="ai"' in client.get("/app/tutor?namuna=1").text
    assert "window.RM_NOTES = []" not in client.get("/app/eslatmalar?namuna=1").text
    assert "Hali muhokama yo‘q" not in client.get("/app/muhokamalar?namuna=1").text
    assert "INF-2026-000123" in client.get("/app/sertifikatlar?namuna=1").text


# ---------------- Ixtiyoriy testlar ----------------

@pytest.mark.parametrize("url", ["/test/sinov", "/test/savol?turi=ixtiyoriy", "/test/savol?turi=xatolar", "/test/savol?turi=haftalik&kun=yakshanba"])
def test_optional_tests_closed_until_a_topic_is_mastered(app, client, url):
    html = client.get(url, follow_redirects=True).text
    assert "zlashtirilgach ochiladi" in html and 'data-q="0"' not in html
    with app.app_context():
        assert db.session.scalar(select(func.count()).select_from(TestAttempt)) == 0


def test_tests_page_locks_optional(app, client):
    html = client.get("/app/testlar").text
    assert "Kamida bitta mavzuni o‘zlashtirganingizdan keyin ochiladi" in html and 'href="/test/sinov"' not in html
    assert "Hali o‘zlashtirilgan mavzu yo‘q" in client.get("/app/ixtiyoriy-test").text
    with app.app_context():
        master(["Sanoq sistemalari"])
    html = client.get("/app/testlar").text
    assert 'href="/test/sinov"' in html
    opt = client.get("/app/ixtiyoriy-test").text
    assert opt.count('name="mavzu"') == 1 and "Sanoq sistemalari</div>" in opt


def test_optional_kinds_use_only_mastered_topics(app):
    from app.cli import demo_user
    from app.models import Question, Subtopic, Topic
    with app.app_context():
        master(["Sanoq sistemalari"])
        uid = demo_user("user").id
        tid = db.session.scalar(select(Topic.id).where(Topic.title == "Sanoq sistemalari"))
        for kind in ("exam", "optional"):
            spec = tb.build(uid, kind)
            ids = [p.question_id for part in spec.parts for p in part]
            tops = set(db.session.scalars(select(Subtopic.topic_id).join(Question).where(Question.id.in_(ids))))
            assert ids and tops == {tid}, kind
        other = db.session.scalar(select(Topic.id).where(Topic.title != "Sanoq sistemalari"))
        with pytest.raises(tb.Unavailable):                                  # o'zlashtirilmagan mavzu tanlansa — savol yo'q
            tb.build(uid, "optional", topic_ids=[other])


# ---------------- Tuzatish 26.11.1 ----------------

@pytest.mark.parametrize("url", ["/app/reja", "/app/tutor", "/app/eslatmalar", "/app/sertifikatlar",
                                 "/app/natijalar", "/test/savol?turi=dars", "/test/sinov"])
def test_sections_closed_until_diagnostic_finished(app, newbie, url):
    newbie.post("/app/boshlash", data={"choice": "diag"})
    r = newbie.get(url)
    assert r.status_code in (302, 404) and (r.status_code == 404 or r.location.endswith("/app/")), url


def test_home_profile_and_logout_stay_open(app, newbie):
    home = newbie.get("/app/").text
    assert 'value="diag"' in home and 'value="plain"' in home and "Bosh sahifa" in home
    assert home.count('class="nav-item is-locked"') >= 8 and "Attestatsiya sanasi belgilanmagan" not in home
    assert 'href="/chiqish"' in home and "Akkauntdan chiqish" in home
    assert newbie.get("/app/profil").status_code == 200
    newbie.post("/app/boshlash", data={"choice": "diag"})
    assert "Diagnostikani boshlash" in newbie.get("/app/").text       # qabul qilingan, test hali boshlanmagan
    assert newbie.get("/app/profil").status_code == 200


def test_finished_diagnostic_opens_everything(app, newbie):
    newbie.post("/app/boshlash", data={"choice": "diag"})
    newbie.get("/test/savol?turi=diagnostika")
    with app.app_context():
        a = db.session.scalar(select(TestAttempt).where(TestAttempt.kind == "diagnostic"))
        while a.status == "in_progress":
            at.finish(a, a.stage)
    assert mode(app) == "tested"
    home = newbie.get("/app/").text
    assert 'class="nav-item is-locked"' not in home and newbie.get("/app/reja").status_code == 200
    # Keyin «rad etish» bosilsa ham reja diagnostika natijasidan qoladi
    newbie.post("/app/boshlash", data={"choice": "plain"})
    assert mode(app) == "tested"


def test_user_deletes_own_account(app, newbie):
    from datetime import date

    from app.models import AuditLog, Certificate, CertificateLayout, Notification
    from app.services import notify
    newbie.post("/app/boshlash", data={"choice": "plain"})
    with app.app_context():
        u = User.by_login(PHONE)
        uid = u.id
        notify.add(uid, notify.PASSWORD)
        layout = CertificateLayout(topics=["Mantiq"])
        db.session.add(layout)
        db.session.flush()
        db.session.add(Certificate(user_id=uid, layout_id=layout.id, issued_on=date(2026, 12, 5), token=1, score=91,
                                   full_name="Malika Tursunova", topic_scores=bytes([91])))
        db.session.commit()
    r = newbie.post("/app/profil/ochirish", data={"confirm": "xato1234", "sure": "1"}, headers=JSON)
    assert r.status_code == 422 and "pw" in r.json["errors"]
    r = newbie.post("/app/profil/ochirish", data={"confirm": "parol1234"}, headers=JSON)
    assert r.status_code == 422 and "sure" in r.json["errors"]
    r = newbie.post("/app/profil/ochirish", data={"confirm": "parol1234", "sure": "1"}, headers=JSON)
    assert r.json["ok"] and r.json["redirect"] == "/" and "Clear-Site-Data" in r.headers
    with app.app_context():
        assert User.by_login(PHONE) is None and db.session.get(User, uid) is None
        assert db.session.scalar(select(func.count()).select_from(Notification)) == 0
        c = db.session.scalar(select(Certificate))
        assert c.user_id is None and c.full_name == "Malika Tursunova"              # sertifikat qoladi
        log = db.session.scalar(select(AuditLog).where(AuditLog.action == "delete_self"))
        assert log.entity_id == str(uid) and log.actor_id is None and log.ip is None
    assert newbie.get("/app/").status_code == 302                                  # sessiya tugadi
    assert newbie.post("/kirish", data={"login": PHONE, "pw": "parol1234"}, headers=JSON).status_code == 422


def test_account_delete_page_and_google_user(app, guest, newbie):
    html = newbie.get("/app/profil").text
    assert 'action="/app/profil/ochirish"' in html and 'name="confirm"' in html
    field = html.split('id="del-pw"')[1].split(">")[0]
    assert 'type="text"' in field and 'autocomplete="off"' in field and "masked" in html.split('id="del-pw"')[0][-80:]
    with app.app_context():
        u = User.by_login(PHONE)
        u.password_hash = None                                                     # Google orqali kirgan
        db.session.commit()
    c = guest.application.test_client()
    with app.app_context():
        sid = User.by_login(PHONE).get_id()
    with c.session_transaction() as s:
        s["_user_id"], s["_fresh"] = sid, True
    assert c.post("/app/profil/ochirish", data={"sure": "1"}, headers=JSON).json["ok"]


# ---------------- Tuzatish 26.11.2: pleyer ----------------

def _diag(app, newbie):
    newbie.post("/app/boshlash", data={"choice": "diag"})
    url = newbie.get("/test/savol?turi=diagnostika").location
    with app.app_context():
        a = db.session.scalar(select(TestAttempt).where(TestAttempt.kind == "diagnostic"))
        return url, a.client_uuid, a.id


def test_player_has_navigator_dont_know_and_pause(app, newbie):
    url, _u, _id = _diag(app, newbie)
    html = newbie.get(url).text
    assert 'class="q-nav' in html and html.count('@click="go(') >= 2 and "Bilmayman" in html
    assert "Testni to‘xtatish" in html and "Davom ettirish" in html and "Test to‘xtatildi" in html
    assert "unanswered" not in html.split("rmTestPlayer")[1][:200]


def test_player_has_calculator_under_navigator(app, newbie):
    """Kalkulyator savollar paneli ostida; forma maydoni yo'q (javob sifatida saqlanmaydi), tugmalar formani yubormaydi."""
    url, _u, _id = _diag(app, newbie)
    html = newbie.get(url).text
    side = html.split('class="q-side')[1]
    assert side.index('class="q-nav') < side.index('x-data="rmCalc()"')
    calc = side.split('x-data="rmCalc()"')[1].split("</section>")[0]
    assert "<input" not in calc and "name=" not in calc
    assert calc.count("<button") == calc.count('type="button"') >= 21
    assert "Kalkulyator" in calc and "x<sup>y</sup>" in calc


def test_dont_know_is_saved_and_scores_zero(app, newbie):
    _url, u, aid = _diag(app, newbie)
    r = newbie.post(f"/api/urinish/{u}/javoblar", json={"kind": "diagnostic", "answers": [{"pos": 0, "v": 1, "dk": True, "at": 5}]})
    assert r.json["ok"]
    with app.app_context():
        item = next(i for i in db.session.get(TestAttempt, aid).items if i.position == 0)
        assert item.answer == {"v": None, "at": 5, "dk": 1}
        assert at.saved_answers(db.session.get(TestAttempt, aid))[0]["dk"] == 1     # boshqa qurilmada ham «Bilmayman»
    assert newbie.post(f"/api/urinish/{u}/javoblar", json={"kind": "diagnostic", "answers": [{"pos": 0, "v": 1, "dk": "x"}]}).status_code == 422
    newbie.post(f"/api/urinish/{u}/yakunlash", json={"kind": "diagnostic", "stage": 1})
    with app.app_context():
        item = next(i for i in db.session.get(TestAttempt, aid).items if i.position == 0)
        assert item.score == 0 and item.answer is None


def test_tests_page_sections_and_best(app, client):
    """22.12: «Ixtiyoriy» va «Majburiy» — alohida bo'limlar, tugmalar — test turlari; ishlangan turda eng yaxshi natija va «Batafsil»."""
    with app.app_context():
        master(["Sanoq sistemalari"])
        a, _new = tb.get_or_start(db.session.scalar(select(User.id).where(User.role == "user")), "optional", n=10)
        while a.status == "in_progress":                                     # bosqichli test
            a = at.finish(a)
        rid, pct = a.id, int(a.score_pct)
    html = client.get("/app/testlar").text
    free, must = html.split('id="ixtiyoriy"')[1].split('id="majburiy"')
    assert free.count('class="tseg-n') == 4 and "Attestatsiya testi" in free and "Kunlik test" not in free
    assert "Kunlik test" in must and "Yakuniy diagnostika" in must and must.count('class="tseg-n') == must.count("card tcard")
    assert f"Eng yaxshi: {pct}%" in free and f'href="/app/natijalar/{rid}"' in free and "Eng yaxshi" not in must


def test_tests_page_open_during_diagnostic(app, newbie):
    assert newbie.get("/app/testlar").location.endswith("/app/")            # hali qaror qilinmagan
    url, u, _id = _diag(app, newbie)
    html = newbie.get("/app/testlar").text
    assert f"/test/urinish/{u}" in html and "Diagnostika yakunlangach boshqa testlar" in html and "Ixtiyoriy testlar" not in html
    assert f'/app/testlar/{u}/bekor' not in html                             # diagnostikani bekor qilib bo'lmaydi
    assert newbie.post(f"/app/testlar/{u}/bekor", headers=JSON).status_code == 403
    home = newbie.get("/app/").text
    assert 'href="/app/testlar"' in home and home.count('class="nav-item is-locked"') >= 8
    assert newbie.get("/app/reja").location.endswith("/app/") and newbie.get("/test/savol?turi=dars").location.endswith("/app/")


def test_sample_flag_never_hides_choice(newbie):
    """Ro'yxatdan o'tgach yo'naltirish va /ekranlar namunasi (?yangi=1) diagnostika tanlovini yashirmaydi."""
    for url in ("/app/", "/app/?yangi=1", "/app/?yangi=1&qadam=1", "/app/?holat=davom"):
        html = newbie.get(url).text
        assert 'value="diag"' in html and 'value="plain"' in html and "3 qadamda" not in html, url


def test_daily_locked_until_a_topic_is_mastered(app, client):
    html = client.get("/app/testlar").text
    assert "Birinchi dars o‘zlashtirilgach ochiladi" in html and 'href="/test/savol?turi=kunlik"' not in html
    assert "zlashtirilgach ochiladi" in client.get("/test/savol?turi=kunlik", follow_redirects=True).text
    with app.app_context():
        assert db.session.scalar(select(func.count()).select_from(TestAttempt)) == 0
        master(["Sanoq sistemalari"])
    assert 'href="/test/savol?turi=kunlik"' in client.get("/app/testlar").text
    assert client.get("/test/savol?turi=kunlik").location.startswith("/test/urinish/")

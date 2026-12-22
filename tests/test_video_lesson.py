"""20.12: dars videosi (YouTube), dars matni bloklari va darsning qo'shimcha manbalari — ekspert va o'quvchi tomoni."""
import io

import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import ContentBlock, LessonResource, Subtopic, Topic
from app.services import video
from tests.conftest import JSON


def test_youtube_havolasi_tanib_olinadi():
    vid = "dQw4w9WgXcQ"
    for url in (f"https://www.youtube.com/watch?v={vid}&t=10", f"https://youtu.be/{vid}?si=x", f"youtube.com/shorts/{vid}",
                f"https://m.youtube.com/embed/{vid}", f"https://www.youtube.com/live/{vid}", vid):
        assert video.youtube_id(url) == vid, url
    for bad in ("https://vimeo.com/123", "https://evil.com/watch?v=dQw4w9WgXcQ", "javascript:alert(1)", "", None,
                "https://www.youtube.com/watch?v=short"):
        assert video.youtube_id(bad) is None, bad
    assert video.normalize(f"https://youtu.be/{vid}") == f"https://www.youtube.com/watch?v={vid}"
    assert video.embed(f"https://youtu.be/{vid}", "http://x/").startswith(f"https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1")


def _lesson(app):
    with app.app_context():
        sub = db.session.scalar(select(Subtopic).join(Topic).where(Topic.is_published.is_(True)).order_by(Subtopic.id))
        return sub.id, sub.topic_id, db.session.get(Topic, sub.topic_id).section_id


def test_ekspert_video_bloklar_va_manbalar(app, as_role, client):
    sid, tid, sec = _lesson(app)
    e = as_role("expert")
    # Video: noto'g'ri havola rad etiladi, to'g'risi saqlanadi (bir xil ko'rinishda), bo'sh — olib tashlanadi
    r = e.post(f"/ekspert/dars/{sid}/video", data={"url": "https://vimeo.com/1"}, headers=JSON)
    assert r.status_code == 422 and "YouTube" in r.json["errors"]["url"]
    assert e.post(f"/ekspert/dars/{sid}/video", data={"url": "https://youtu.be/dQw4w9WgXcQ"}, headers=JSON).json["ok"]
    with app.app_context():
        assert db.session.get(Subtopic, sid).video_url == "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    html = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert "youtube-nocookie.com/embed/dQw4w9WgXcQ" in html and "video va matnli dars" in html and "Dars materiallari" in html
    assert "Test savollarini tahrirlash" not in html and "Darsning barcha savollari" in html and "Darsga savol qo‘shish" in html

    # Dars matni: matn, kod, jadval qo'shiladi; rasm tavsifsiz — xato; tahrir, tartib, o'chirish
    def add(**d):
        return e.post(f"/ekspert/dars/{sid}/blok", data=d, headers=JSON)
    assert add(kind="text", title="Kirish", body="Birinchi xatboshi.\n\nIkkinchi xatboshi.").json["ok"]
    assert add(kind="code", lang="python", code="print('salom')").json["ok"]
    assert add(kind="table", body="Amal | Belgi\nteng | ==", head="1").json["ok"]
    png = b"\x89PNG\r\n\x1a\n" + b"\0" * 64
    r = add(kind="image", image=(io.BytesIO(png), "r.png"))
    assert r.status_code == 422 and "tavsif" in r.json["errors"]["block"]
    assert add(kind="image", alt="Sxema rasmi", image=(io.BytesIO(png), "r.png")).json["ok"]
    assert add(kind="quiz", body="x").status_code == 422                     # mashq bloki — dars matnida yo'q
    with app.app_context():
        blocks = db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == sid).order_by(ContentBlock.position)).all()
        mine = [b for b in blocks if b.author_id is not None]
        text_b, code_b = mine[-4], mine[-3]
        assert [b.kind for b in mine[-4:]] == ["text", "code", "table", "image"]
        assert mine[-2].data["head"] == ["Amal", "Belgi"] and mine[-1].data["src"].startswith("uploads/")
    assert e.post(f"/ekspert/blok/{text_b.id}", data={"action": "save", "title": "Kirish", "body": "Yangilangan matn."}, headers=JSON).json["ok"]
    assert e.post(f"/ekspert/blok/{code_b.id}", data={"action": "up"}).status_code == 302
    with app.app_context():
        tb, cb = db.session.get(ContentBlock, text_b.id), db.session.get(ContentBlock, code_b.id)
        assert tb.data["body"] == "Yangilangan matn." and tb.version == 2 and cb.position < tb.position
    assert e.post(f"/ekspert/blok/{code_b.id}", data={"action": "delete"}).status_code == 302
    with app.app_context():
        assert db.session.get(ContentBlock, code_b.id) is None

    # Dars manbalari (dars sahifasida): havola tekshiriladi, qo'shiladi, tahrirlanadi, tartiblanadi, o'chiriladi
    r = e.post(f"/ekspert/dars/{sid}/manba", data={"title": "", "url": "ftp://x"}, headers=JSON)
    assert r.status_code == 422 and {"title", "url"} <= set(r.json["errors"])
    for t in ("Maqola", "Qo‘llanma PDF"):
        assert e.post(f"/ekspert/dars/{sid}/manba", data={"title": t, "url": "https://example.uz/" + str(len(t)), "note": "PDF"},
                      headers=JSON).json["ok"]
    with app.app_context():
        r1, r2 = db.session.scalars(select(LessonResource).where(LessonResource.subtopic_id == sid).order_by(LessonResource.position)).all()
    e.post(f"/ekspert/manba/{r2.id}", data={"action": "up"})
    assert e.post(f"/ekspert/manba/{r1.id}", data={"action": "save", "title": "Maqola (yangi)", "url": "https://example.uz/m"},
                  headers=JSON).json["ok"]
    html = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert html.index("Qo‘llanma PDF") < html.index("Maqola (yangi)") and 'id="manbalar"' in html
    html = e.get(f"/ekspert/mavzular?bolim={sec}&mavzu={tid}").get_data(as_text=True)
    assert "Qo‘llanma PDF" not in html and "Darsni tahrirlash" not in html and "topic-toggle" in html

    # O'quvchi: manbalar mavzu sahifasida emas, dars materialida; darsda video va matn
    u = as_role("user")
    assert "https://example.uz/m" not in u.get(f"/app/dars/{tid}").get_data(as_text=True)
    html = u.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Qo‘shimcha manbalar" in html and "https://example.uz/m" in html and 'rel="noopener noreferrer"' in html
    assert "youtube-nocookie.com/embed/dQw4w9WgXcQ" in html and "Yangilangan matn." in html and "Sxema rasmi" in html
    assert "Testni boshlash" in html and "print(&#39;salom&#39;)" not in html

    e.post(f"/ekspert/manba/{r1.id}", data={"action": "delete"})
    assert e.post(f"/ekspert/dars/{sid}/video", data={"url": ""}, headers=JSON).json["ok"]
    with app.app_context():
        assert db.session.get(Subtopic, sid).video_url is None and db.session.get(LessonResource, r1.id) is None
    assert "matnli dars" in e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    with app.app_context():                                                # umumiy namunaviy kontent boshqa testlar uchun
        for b in db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == sid, ContentBlock.author_id.is_not(None))):
            db.session.delete(b)
        for x in db.session.scalars(select(LessonResource).where(LessonResource.subtopic_id == sid)):
            db.session.delete(x)
        db.session.commit()


def test_ekspert_huquqisiz_tahrirlay_olmaydi(app, guest):
    sid, tid, _sec = _lesson(app)
    for url in (f"/ekspert/dars/{sid}/video", f"/ekspert/dars/{sid}/blok", f"/ekspert/dars/{sid}/manba"):
        assert guest.post(url, data={}).status_code in (302, 403), url


@pytest.mark.usefixtures("fresh_content")
def test_ekspert_materiallari_oquvchidagi_bilan_bir_xil(app, as_role):
    """22.12: ekspert dars sahifasida materiallar — o'quvchidagi kartalar; qo'shish, surish, o'chirish chegaralarni buzmaydi."""
    from app.services import content_editor as ce
    from app.services import lesson_flow as lf
    from tests.test_lesson_flow import _setup
    with app.app_context():
        _tid, (sid, _s2), _doc = _setup()
    e = as_role("expert")

    def add(**d):
        r = e.post(f"/ekspert/dars/{sid}/blok", data=d, headers=JSON)
        return int(r.json["redirect"].rsplit("#", 1)[1][1:]) if r.json["ok"] else r.json["errors"]["block"]

    def look():
        with app.app_context():
            mine, learner = ce.materials(sid), lf.material(sid)["parts"]
            assert [(p["id"], p["title"], [b["id"] for b in p["blocks"]]) for p in mine] == \
                [(p["id"], p["title"], [b["id"] for b in p["blocks"]]) for p in learner]
            return [[b["id"] for b in p["blocks"]] for p in mine]

    def act(what, bid, action):
        assert e.post(f"/ekspert/{what}/{bid}", data={"action": action}).status_code == 302

    (a,), (b,) = look()
    assert "sarlavha" in add(material="new", kind="text", title="", body="x").lower()
    assert "bo‘sh" in add(material="new", kind="text", title="Yangi", body="")
    assert add(material="99999999", kind="text", body="x") == "Material topilmadi"
    c = add(material="new", kind="text", title="Yangi material", body="Matn")
    t = add(material=str(a), kind="table", title="Jadval", body="x | y\n1 | 2", head="1")
    s = add(material=str(a), kind="text", title="Kichik sarlavha", body="Birinchi material ichida")      # sarlavhali matn ham bo'linmaydi
    n = add(material=str(a), kind="callout", title="Diqqat", body="Eslatma")
    z = add(material=str(a), kind="code", lang="python", code="print(1)")                                # eslatmadan keyin ham
    assert look() == [[a, t, s, n, z], [b], [c]]
    act("material", c, "up")
    assert look() == [[a, t, s, n, z], [c], [b]]
    act("material", a, "up")                                                  # birinchisi — joyida
    act("blok", z, "down")                                                    # chetdagi blok — keyingi materialga
    assert look() == [[a, t, s, n], [c, z], [b]]
    act("blok", z, "up")
    assert look() == [[a, t, s, n], [z, c], [b]]
    act("blok", z, "delete")
    assert look() == [[a, t, s, n], [c], [b]]
    act("blok", a, "delete")                                                  # bosh blok o'chsa ham material qoladi
    assert look() == [[t, s, n], [c], [b]]
    html = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert "3-material" in html and "4-material" in html and "Yangi material qo‘shish" in html and "Shu materialga qo‘shish" in html
    act("material", s, "delete")
    act("material", b, "delete")
    assert look() == [[c]]                                                    # bitta qolsa ham bo'linmaydi
    act("material", c, "delete")
    assert look() == [] and "Darsda hali material yo‘q" in e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert e.post("/ekspert/material/999999", data={"action": "up"}).status_code == 404


def test_takror_blok_ekspertga_belgilanadi(app):
    from app.services import lesson_flow as lf
    rows = [{"id": 1, "kind": "text", "data": {"title": "A", "body": "x"}}, {"id": 2, "kind": "table", "data": {"title": "J", "rows": [["1"]]}},
            {"id": 3, "kind": "callout", "data": {"body": "d"}}, {"id": 4, "kind": "table", "data": {"title": "J", "rows": [["1"]], "tur": 5}},
            {"id": 5, "kind": "text", "data": {"title": "B", "body": "y"}}]
    ids = lambda ps: [[b["id"] for b in p["blocks"]] for p in ps]
    assert ids(lf.parts_of(rows)) == [[1, 2, 3], [5]]
    full = lf.parts_of(rows, with_hidden=True)
    assert ids(full) == [[1, 2, 3, 4], [5]] and [b["id"] for p in full for b in p["blocks"] if b.get("hidden")] == [4]

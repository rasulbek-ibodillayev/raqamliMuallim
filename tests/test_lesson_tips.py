"""22.12: dars materiali va tiplar — material qaysi tipga tegishli, tip savollariga javoblar materialda, yiqilgandan keyin faqat
video va xato qilingan tip materiali."""
import pytest
from sqlalchemy import select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import ContentBlock, Question, Subtopic
from app.services import content_editor as ce
from app.services import lesson_flow as lf
from app.services import lesson_tips as lt
from tests.conftest import JSON, read_all
from tests.test_lesson_flow import _answer, _setup

pytestmark = pytest.mark.usefixtures("fresh_content")


def _parts(sid):
    return lt.attach(lf.material(sid)["parts"], lf.types_of(sid))


def test_material_tipga_boglanadi_va_ekspert_ozgartiradi(app, as_role):
    e = as_role("expert")
    with app.app_context():
        _tid, (sid, sid2), _doc = _setup()
        ta, tb_ = [t.id for t in lf.types_of(sid)]
        other = lf.types_of(sid2)[0].id
        a, b = _parts(sid)
        assert a["tips"] == [ta] and b["tips"] == [tb_]                          # sarlavhasi mos tip
        assert [x["id"] for x in a["qa"]] == [ta] and [x["id"] for x in b["qa"]] == [tb_]
        a, b = a["id"], b["id"]
    url = f"/ekspert/material/{a}"
    assert e.post(url, data={"action": "tips", "tip": [str(tb_), str(other)]}, headers=JSON).json["ok"]
    with app.app_context():
        ps = _parts(sid)
        assert tb_ in ps[0]["tips"] and other not in ps[0]["tips"]               # begona dars tipi olinmadi
        assert ta in ps[0]["tips"] + ps[1]["tips"]                               # materialsiz tip qolmaydi
        assert db.session.get(ContentBlock, a).data["tips"] == [tb_]
    html = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert "Tiplar" in html and "(avtomatik)" in html and "2-material" in html and "Savol va javoblar" in html
    assert e.post(f"/ekspert/blok/{a}", data={"action": "save", "title": "Yangi sarlavha", "body": "Matn"}, headers=JSON).json["ok"]
    with app.app_context():
        assert db.session.get(ContentBlock, a).data["tips"] == [tb_]             # tahrir belgini o'chirmaydi
    assert e.post(url, data={"action": "tips"}, headers=JSON).json["ok"]         # bo'sh — yana avtomatik
    with app.app_context():
        assert "tips" not in db.session.get(ContentBlock, a).data


def test_javoblar_materialda_va_yangi_savol_ham(app, as_role):
    c = as_role("user")
    with app.app_context():
        _tid, (sid, _s2), _doc = _setup()
        t = lf.types_of(sid)[0]
        t.kind = "bilim"
        db.session.add(Question(subtopic_id=sid, ptype_id=t.id, type="single", difficulty="hard", status="approved", source="expert",
                                text="Birinchi kompyuter qaysi?", data={"options": ["ENIAC", "IBM PC"]}, answer={"keys": [0]},
                                explanation="1945-yilda yaratilgan."))
        db.session.add(Question(subtopic_id=sid, ptype_id=t.id, type="open", difficulty="hard", status="review", source="expert",
                                text="Tasdiqlanmagan savol?", data={}, answer={"value": "7"}))
        db.session.commit()
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Birinchi kompyuter qaysi?" in html and "<b>ENIAC</b>" in html and "1945-yilda" in html
    assert "Tasdiqlanmagan savol?" not in html and "Yechish usuli" not in html


def test_hisob_namunasi_testda_oxirgi_navbatda(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        t = lf.types_of(sid)[0]
        for i in range(4):
            db.session.add(Question(subtopic_id=sid, ptype_id=t.id, type="open", difficulty="hard", status="approved", source="expert",
                                    text=f"{i} + 1 nechaga teng?", data={"steps": [f"{i} + 1 = {i + 1}"]}, answer={"value": str(i + 1)}))
        db.session.commit()
        shown = lt.shown_ids(t)
        first = db.session.scalar(select(Question.id).where(Question.text == "0 + 1 nechaga teng?"))
        assert first in shown and "7" not in shown
        ex = next(x for p in _parts(sid) for x in p["qa"] if x["id"] == t.id)["examples"]
        assert {"q": "0 + 1 nechaga teng?", "steps": ["0 + 1 = 1"], "a": "1"}.items() <= next(e for e in ex if e["q"][0] == "0").items()
        for _ in range(3):                                                      # darajada boshqa savol bor ekan — namuna emas
            assert lf._pick(uid, t, "x", set(), None, level="hard").id not in shown


def test_yiqilgach_faqat_video_va_xato_tip_materiali(app, as_role):
    c = as_role("user")
    url = None
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        ta, tb_ = [t.id for t in lf.types_of(sid)]
        sub = db.session.get(Subtopic, sid)
        sub.video_url = "https://youtu.be/dQw4w9WgXcQ"
        db.session.commit()
        v = lf.screen(uid, sid)
        assert len(v["parts"]) == 3 and v["failed"] is None
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
        while lf.screen(uid, sid)["stage"] == "test":
            q = db.session.get(Question, lf.screen(uid, sid)["question"]["id"])
            _answer(uid, sid, right=q.ptype_id != tb_)                            # faqat ikkinchi tip xato
        lf.act(uid, sid, MultiDict({"action": "material"}))
        v = lf.screen(uid, sid)
        second = lf.material(sid)["parts"][1]["id"]
        assert v["parts"] == [0, second] and v["failed"] == ["B. T.01b"]
        assert [a["id"] for p in v["material"]["parts"] for a in p["qa"]] == [tb_]
        url = f"/app/oqim/{sid}"
    html = c.get(url).get_data(as_text=True)
    assert "T.01b nazariyasi" in html and "T.01a nazariyasi" not in html and "Oldingi testda xato qilgan" in html
    first = c.post(url, data={"action": "oqildi", "part": 0}, headers=JSON).json
    assert first["total"] == 2
    c.post(url, data={"action": "oqildi", "part": second}, headers=JSON)
    c.post(url, data={"action": "test"})
    with app.app_context():
        v = lf.screen(uid, sid)
        assert v["stage"] == "test" and db.session.get(Question, v["question"]["id"]).ptype_id == tb_


def test_video_biriktirilmagan_dars(app, as_role):
    c = as_role("user")
    with app.app_context():
        tid, (sid, _s2), _doc = _setup()
        sec = db.session.get(Subtopic, sid).topic.section_id if hasattr(Subtopic, "topic") else None
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Video dars tayyorlanmoqda" in html and html.index("1-material") < html.index("Video dars tayyorlanmoqda") < html.index("2-material")
    e = as_role("expert")
    html = e.get("/ekspert/mavzular" + (f"?bolim={sec}" if sec else "")).get_data(as_text=True)
    assert "ta darsda video yo‘q" in html or sec is None


FLOW = "boshlash\nkiritish: n\nagar: n > 0\n  ha:\n    chiqarish: musbat\n  yo'q:\n    chiqarish: manfiy\ntugash"


@pytest.mark.parametrize("fields, shown", [
    ({"kind": "text", "body": "Oddiy matn"}, ["Oddiy matn"]),
    ({"kind": "mermaid", "fig": "flow", "code": FLOW}, ["fl-cond", "musbat"]),
    ({"kind": "mermaid", "fig": "graph", "code": "A - B 5\nB - C", "intro": "Avval grafga qarang."}, ["gr-node", "Avval grafga qarang."]),
    ({"kind": "mermaid", "fig": "chart", "code": "Word: 40\nExcel: 35,5"}, ["ch-svg", "Excel"]),
    ({"kind": "mermaid", "fig": "scratch", "code": "voqea: bayroq bosilganda\nharakat: [40] qadam yur"}, ["qadam yur"]),
    ({"kind": "table", "body": "x | y\n1 | 2", "head": "1"}, ["<th>x</th>", "<td>2</td>"]),
    ({"kind": "formula", "tex": "N = 2^i"}, ["N = 2^i"]),
    ({"kind": "code", "lang": "python", "code": "print(7)"}, ["print"]),
    ({"kind": "callout", "body": "Diqqat qiling"}, ["Diqqat qiling"])])
def test_yangi_material_har_xil_usulda(app, as_role, fields, shown):
    """22.12: yangi material matndan boshqa usulda ham boshlanadi; o'quvchi uni sarlavhasi bilan alohida kartada ko'radi."""
    e = as_role("expert")
    with app.app_context():
        _tid, (sid, _s2), _doc = _setup()
        n = len(lf.material(sid)["parts"])
    url = f"/ekspert/dars/{sid}/blok"
    r = e.post(url, data={"material": "new", "title": "Yangi usul", **fields}, headers=JSON)
    assert r.json["ok"], r.json
    page = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert "Yangi usul" in page and "Material turi" in page
    with app.app_context():
        ps = lf.material(sid)["parts"]
        assert len(ps) == n + 1 and ps[-1]["title"] == "Yangi usul" and len(ps[-1]["blocks"]) == (2 if "intro" in fields else 1)
    html = as_role("user").get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Yangi usul" in html and all(x in html for x in shown)


def test_yangi_rasmli_material_va_xatolar(app, as_role):
    import base64
    import io
    e = as_role("expert")
    with app.app_context():
        _tid, (sid, _s2), _doc = _setup()
    url = f"/ekspert/dars/{sid}/blok"
    buf = io.BytesIO(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="))
    ok = {"material": "new", "kind": "image", "title": "Rasmli material", "alt": "Oq rasm"}
    assert e.post(url, data={**ok, "image": (buf, "a.png")}, headers=JSON, content_type="multipart/form-data").json["ok"]
    html = as_role("user").get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Rasmli material" in html and 'alt="Oq rasm"' in html
    e = as_role("expert")
    bad = [({"kind": "image", "title": "R"}, "Rasmni yuklang"), ({"kind": "mermaid", "fig": "graph", "code": "A va B", "title": "G"}, "1-qator"),
           ({"kind": "mermaid", "fig": "flow", "code": "salom", "title": "B"}, "Chizma"), ({"kind": "table", "title": "J", "body": ""}, "Jadval bo‘sh"),
           ({"kind": "mermaid", "fig": "flow", "code": FLOW, "title": ""}, "sarlavhasini"), ({"kind": "quiz", "title": "Q"}, "turi noto‘g‘ri")]
    with app.app_context():
        n = len(lf.material(sid)["parts"])
    for f, msg in bad:
        r = e.post(url, data={"material": "new", **f}, headers=JSON).json
        assert not r["ok"] and msg in r["errors"]["block"], (f, r)
    with app.app_context():
        assert len(lf.material(sid)["parts"]) == n                               # xato bo'lsa yarim material qolmaydi

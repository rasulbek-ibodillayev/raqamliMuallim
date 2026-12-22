"""Dars matni yuklagichi (20.12): app/content/dars_matn → «Dars matni» bloklari, rich_text formati."""
import pytest
from sqlalchemy import select

from app.extensions import db
from app.models import ContentBlock
from app.services import content_editor as ce
from app.services import lesson_text as lt
from tests.test_lesson_flow import _setup

SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"></svg>'


def _doc(body="**Asosiy** matn.\n\n- bir\n- ikki"):
    return {"mavzu": "T", "darslar": [{"kod": "T.01", "bloklar": [
        {"kind": "text", "data": {"title": "Kirish", "body": body}},
        {"kind": "mermaid", "data": {"title": "Sxema", "code": "flowchart TD\n A-->B\n", "alt": "A dan B ga", "svg": SVG}},
        {"kind": "callout", "data": {"title": "Diqqat", "body": "Eslatma"}},
    ]}]}


def _blocks(sid, active=True):
    return db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == sid, ContentBlock.is_active.is_(active))
                              .order_by(ContentBlock.position, ContentBlock.id)).all()


def test_tekshiruv_xatolari(app, fresh_content):
    with app.app_context():
        _setup()
        bad = {"darslar": [{"kod": "YO'Q", "bloklar": [{"kind": "text", "data": {"body": "x"}}]},
                           {"kod": "T.01", "bloklar": [{"kind": "text", "data": {"body": " "}},
                                                       {"kind": "mermaid", "data": {"code": "flowchart TD", "alt": "a"}},
                                                       {"kind": "table", "data": {"head": ["a", "b"], "rows": [["1"]]}},
                                                       {"kind": "sandbox", "data": {"lang": "c", "code": "x"}},
                                                       {"kind": "quiz", "data": {}}]}]}
        errs = lt.validate(bad)
        assert len(errs) == 6 and "katalogda yo'q" in errs[0]
        with pytest.raises(lt.LessonTextError):
            lt.load(bad)


def test_yuklash_boshiga_takror_va_ekspert(app, fresh_content):
    with app.app_context():
        _tid, (sid, _), _ = _setup()
        ce.types_to_blocks()
        db.session.commit()
        before = [(b.kind, b.data.get("tur")) for b in _blocks(sid)]
        assert before and all(t for _k, t in before)

        r = lt.load(_doc())
        db.session.commit()
        assert r == {"darslar": 1, "bloklar": 3, "otkazildi": []}
        rows = _blocks(sid)
        assert [b.kind for b in rows[:3]] == ["text", "mermaid", "callout"]
        assert all(b.data["manba"] == "dars_matn" for b in rows[:3])
        assert [b.position for b in rows] == list(range(len(rows)))
        # turlar nazariyasining matni yashirildi (o'chirilmadi), jadval va boshqalar qoldi
        hidden = _blocks(sid, active=False)
        assert hidden and all(b.kind in ("text", "callout") and b.data.get("tur") for b in hidden)
        assert all(b.kind not in ("text", "callout") for b in rows[3:])

        lt.load(_doc("Yangi matn"))                 # qayta yuklash — almashtiradi, ko'paytirmaydi
        db.session.commit()
        rows = _blocks(sid)
        assert sum(1 for b in rows if b.data.get("manba")) == 3 and rows[0].data["body"] == "Yangi matn"

        ce.save_block(sid, "text", {"title": "Kirish", "body": "Ekspert matni"}, None, rows[0].id)   # ekspert tahriri
        db.session.commit()
        assert db.session.get(ContentBlock, rows[0].id).data["manba"] == "dars_matn"
        r = lt.load(_doc("Fayldagi matn"))
        db.session.commit()
        assert r["otkazildi"] == ["T.01"] and _blocks(sid)[0].data["body"] == "Ekspert matni"


def test_rich_text_va_oquvchi_sahifasi(app, fresh_content, as_role):
    with app.app_context():
        f = app.jinja_env.filters["rich_text"]
        html = str(f("A **b** c.\nd\n\n- x\n- y\n\n1. p\n2. q\n\nKod: 2**3 ** 2 <s>"))
        assert "<p>A <b>b</b> c. d</p>" in html and "<ul><li>x</li><li>y</li></ul>" in html
        assert "<ol><li>p</li><li>q</li></ol>" in html and "2**3 ** 2 &lt;s&gt;" in html
        _tid, (sid, _), _ = _setup()
        lt.load(_doc())
        db.session.commit()
    page = as_role("user").get(f"/app/oqim/{sid}").get_data(as_text=True)      # matnli dars — material bosqichi
    assert "<b>Asosiy</b>" in page and "<li>bir</li>" in page and "data:image/svg+xml;base64," in page

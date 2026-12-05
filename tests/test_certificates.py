"""15: sertifikat — yakuniy diagnostika ≥ 70% dan keyin, ixcham saqlash, QR, tekshiruv va ekspertizani kutish."""
from datetime import date

from sqlalchemy import func, select

from app.cli import demo_user
from app.extensions import db
from app.models import AttemptItem, Certificate, CertificateLayout, Question, TestAttempt
from app.services import attempts as at
from app.services import certificates as cs
from app.services import question_bank as qb
from app.services import test_builder as tb
from tests.conftest import master


def _right(snap):
    t, a = snap["type"], snap["answer"]
    return {"single": lambda: a["keys"][0], "multiple": lambda: a["keys"], "matching": lambda: a["pairs"],
            "open": lambda: a["value"]}[t]()


def _final(good=True, review=False):
    """Hamma mavzu o'zlashtirilgan o'qituvchining yakuniy diagnostikasi; good — hammasi to'g'ri yoki hammasi «Bilmayman».
    review — bitta savol ekspertizada (AI zahirasi)."""
    master()
    uid = demo_user("user").id
    a = at.create(uid, tb.build(uid, "final"))
    if review:
        q = db.session.get(Question, a.items[0].question_id)
        q.source, q.status = "ai", "review"
        db.session.commit()
    while a.status == "in_progress":
        snaps = at._snapshots(a)
        at.save_answers(a, [{"pos": p, "v": _right(snaps[p][0]) if good else None, "dk": 0 if good else 1, "at": 1}
                            for p in at.active_positions(a)])
        at.finish(a, stage=a.stage)
    return a


def test_beriladi_va_ixcham(app):
    with app.app_context():
        a = _final()
        c = db.session.scalar(select(Certificate).where(Certificate.attempt_id == a.id))
        assert c is not None and c.score == 100 and c.full_name == demo_user("user").full_name
        no = cs.number(c)
        assert no == f"INF-{date.today().year}-{c.id:06d}" and cs.find(no) is c and cs.find(no.lower()) is c
        assert cs.find(f"INF-1999-{c.id:06d}") is None and cs.find("xyz") is None
        names = db.session.get(CertificateLayout, c.layout_id).topics
        assert len(c.topic_scores) == len(names) > 0 and all(p <= 100 for p in c.topic_scores)
        assert cs.status(a) == {"state": "issued", "cert": c, "number": no}
        # Qayta yakunlash/retry — ikkinchi sertifikat yo'q; ikkinchi sertifikat o'sha layout'ni ishlatadi
        assert cs.issue(a) is None
        assert db.session.scalar(select(func.count()).select_from(CertificateLayout)) == 1
        assert cs.expires_on(c) == c.issued_on.replace(year=c.issued_on.year + 3)


def test_past_natijada_berilmaydi(app):
    with app.app_context():
        a = _final(good=False)
        assert a.score_pct < 70 and db.session.scalar(select(func.count()).select_from(Certificate)) == 0
        assert cs.status(a)["state"] == "low"


def test_ekspertizadagi_savol_tugagach(app, as_role):
    with app.app_context():
        a = _final(review=True)
        assert db.session.scalar(select(func.count()).select_from(Certificate)) == 0 and cs.status(a)["state"] == "waiting"
        qid = db.session.scalar(select(AttemptItem.question_id).where(AttemptItem.attempt_id == a.id, AttemptItem.position == 0))
        expert = demo_user("expert").id
        assert qb.reject(qid, expert)                        # rad etildi: natijadan chiqadi, keyin sertifikat
        assert db.session.scalar(select(Certificate).where(Certificate.attempt_id == a.id)) is not None


def test_sahifalar_va_tekshiruv(app, as_role, client):
    with app.app_context():
        a = _final()
        c = db.session.scalar(select(Certificate).where(Certificate.attempt_id == a.id))
        no, k, name = cs.number(c), cs.key(c), c.full_name
        aid = a.client_uuid
    html = client.get("/app/sertifikatlar").get_data(as_text=True)
    assert no in html and f"k={k}" in html
    html = client.get(f"/app/sertifikat/{no}").get_data(as_text=True)
    assert name in html and "<svg" in html and 'class="cert-qr"' in html and f"/s/{no}" in html
    assert "Sertifikat berildi" in client.get(f"/test/urinish/{aid}/natija").get_data(as_text=True)
    # Boshqa foydalanuvchi bosma sahifani ocholmaydi
    assert as_role("expert").get(f"/app/sertifikat/{no}").status_code in (403, 404)
    # Ommaviy tekshiruv: kalit bilan to'liq ism, usiz — bosh harflar
    full = client.get(f"/s/{no}?k={k}").get_data(as_text=True)
    assert "Sertifikat haqiqiy" in full and name in full
    short = client.get(f"/s/{no}").get_data(as_text=True)
    assert "Sertifikat haqiqiy" in short and name not in short and cs.initials(name) in short
    assert client.get(f"/s/{no}?k=0000").get_data(as_text=True).count(name) == 0
    assert client.get("/s/INF-2026-999999").status_code == 404


def test_muddati_otgan(app, client):
    with app.app_context():
        a = _final()
        c = db.session.scalar(select(Certificate).where(Certificate.attempt_id == a.id))
        c.issued_on = date(2020, 3, 1)
        db.session.commit()
        no = cs.number(c)
        assert not cs.is_valid(c)
    html = client.get(f"/s/{no}").get_data(as_text=True)
    assert "Sertifikat muddati o‘tgan" in html and "01.03.2023" in html


def test_qr_kodlanadi():
    svg = str(cs.qr_svg("https://example.uz/s/INF-2026-000001?k=00ff"))
    assert svg.startswith("<svg") and 'class="cert-qr"' in svg and "<path" in svg
    assert cs.initials("Dilnoza  Karimova") == "D. K."


def test_akkaunt_ochsa_sertifikat_qoladi(app):
    with app.app_context():
        a = _final()
        c = db.session.scalar(select(Certificate).where(Certificate.attempt_id == a.id))
        db.session.delete(db.session.get(TestAttempt, a.id))
        db.session.commit()
        db.session.refresh(c)
        assert c.attempt_id is None and cs.find(cs.number(c)) is c

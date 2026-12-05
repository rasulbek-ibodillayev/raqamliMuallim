"""Sertifikat (15-bosqich): yakuniy diagnostika ≥ 70% (barcha mavzular o'zlashtirilgan) — sertifikat beriladi.

- Ixcham saqlash (talablar 7-bo'lim): raqam id va yildan — INF-2026-000123; mavzular foizi — har mavzuga 1 bayt, nomlari
  `certificate_layouts` da bir marta; PDF fayl yo'q: sahifa qatordan chiziladi, brauzer «PDF'ga saqlash» qiladi.
- Ekspertizadagi (AI zahirasi) savol testda bo'lsa — sertifikat ekspertiza tugagach (`retry`, navbatdagi qaror va rad
  etishdan keyin); rad etilgan savol natijadan chiqadi va foiz qayta hisoblanadi.
- 3 yil amal qiladi. Tekshiruv `/s/<raqam>`: QR havolasidagi kalit (`?k=`) bilan to'liq ism, usiz — bosh harflar
  (raqamlarni ketma-ket terib ismlar yig'ilmasin). Akkaunt o'chsa sertifikat qoladi (user_id NULL).
"""
import io
import re
import secrets
from datetime import date

import segno
from flask import url_for
from markupsafe import Markup
from sqlalchemy import select

from ..extensions import db
from ..models import AttemptItem, Certificate, CertificateLayout, Question, TestAttempt, User, UserTopicProgress
from .scoring import PASS_MIN
from .timefmt import now as tk_now

PREFIX = "INF"
VALID_YEARS = 3
_NUMBER = re.compile(rf"^{PREFIX}-(\d{{4}})-(\d{{6}})$")


def number(c: Certificate) -> str:
    return f"{PREFIX}-{c.issued_on.year}-{c.id:06d}"


def expires_on(c: Certificate) -> date:
    d = c.issued_on
    try:
        return d.replace(year=d.year + VALID_YEARS)
    except ValueError:                                   # 29-fevral
        return d.replace(year=d.year + VALID_YEARS, day=28)


def is_valid(c: Certificate, today: date | None = None) -> bool:
    return (today or tk_now().date()) < expires_on(c)


def key(c: Certificate) -> str:
    return f"{c.token:016x}"


def find(cert_no: str) -> Certificate | None:
    m = _NUMBER.match((cert_no or "").strip().upper())
    if not m:
        return None
    c = db.session.get(Certificate, int(m.group(2)))
    return c if c is not None and c.issued_on.year == int(m.group(1)) else None


def verify_url(c: Certificate, external: bool = True) -> str:
    return url_for("auth.verify_certificate", cert_no=number(c), k=key(c), _external=external)


def initials(full_name: str) -> str:
    """«Dilnoza Karimova» → «D. K.» — kalitsiz tekshiruvda."""
    return " ".join(f"{w[0]}." for w in full_name.split() if w)


def qr_svg(text: str) -> Markup:
    """QR-kod (segno, M darajali tuzatish) — inline SVG, tashqi xizmatsiz."""
    out = io.BytesIO()
    segno.make(text, error="m", micro=False).save(out, kind="svg", xmldecl=False, svgns=True, scale=1, border=2, omitsize=True,
                                                   svgclass="cert-qr", lineclass=None, dark="#0b1220")
    return Markup(out.getvalue().decode())


def topics(c: Certificate) -> list[tuple[str, int]]:
    names = db.session.get(CertificateLayout, c.layout_id).topics
    return list(zip(names, c.topic_scores))


def _layout(names: list[str]) -> CertificateLayout:
    last = db.session.scalar(select(CertificateLayout).order_by(CertificateLayout.id.desc()).limit(1))
    if last is not None and last.topics == names:
        return last
    row = CertificateLayout(topics=names)
    db.session.add(row)
    db.session.flush()
    return row


def waiting(a: TestAttempt) -> bool:
    """Testda ekspertizadagi savol bor — sertifikat ekspertiza tugagach."""
    return db.session.scalar(select(AttemptItem.question_id).join(Question, Question.id == AttemptItem.question_id)
                             .where(AttemptItem.attempt_id == a.id, Question.status == "review").limit(1)) is not None


def status(a: TestAttempt) -> dict:
    """Yakuniy diagnostika natija sahifasi uchun: {"state": issued|waiting|low, "cert"}."""
    c = db.session.scalar(select(Certificate).where(Certificate.attempt_id == a.id))
    if c is not None:
        return {"state": "issued", "cert": c, "number": number(c)}
    if (a.score_pct or 0) < PASS_MIN:
        return {"state": "low", "need": PASS_MIN}
    return {"state": "waiting", "need": PASS_MIN}


def issue(a: TestAttempt) -> Certificate | None:
    """Yakuniy diagnostikadan keyin (attempts.finish, ekspertiza qaroridan keyin retry). Commit qilmaydi."""
    if a.kind != "final" or a.status != "submitted" or (a.score_pct or 0) < PASS_MIN or a.user_id is None:
        return None
    if db.session.scalar(select(Certificate.id).where(Certificate.attempt_id == a.id)) is not None or waiting(a):
        return None
    from .plan import all_topics
    plan_topics = all_topics()
    best = dict(db.session.execute(select(UserTopicProgress.topic_id, UserTopicProgress.best_pct)
                                   .where(UserTopicProgress.user_id == a.user_id)).all())
    layout = _layout([t["name"] for t in plan_topics])
    user = db.session.get(User, a.user_id)
    c = Certificate(user_id=a.user_id, attempt_id=a.id, layout_id=layout.id, issued_on=tk_now().date(),
                    token=secrets.randbits(63), score=int(a.score_pct), full_name=user.full_name[:170],
                    topic_scores=bytes(max(0, min(100, round(best.get(t["id"]) or 0))) for t in plan_topics))
    db.session.add(c)
    db.session.flush()
    return c


def retry(question_id: int) -> int:
    """Savol ekspertizadan o'tdi yoki rad etildi: shu savol bor, sertifikati kutilayotgan yakuniy diagnostikalar.
    Commit qiladi; qaytaradi — berilgan sertifikatlar soni."""
    attempts = db.session.scalars(
        select(TestAttempt).join(AttemptItem, AttemptItem.attempt_id == TestAttempt.id)
        .where(AttemptItem.question_id == question_id, TestAttempt.kind == "final", TestAttempt.status == "submitted")).all()
    n = sum(1 for a in attempts if issue(a) is not None)
    if n:
        db.session.commit()
    return n


SAMPLE_NO = "INF-2026-000123"                         # ishlab chiqishdagi namunaviy ekranlar (/ekranlar)


def view(c: Certificate, full_name: bool = True) -> dict:
    """Sahifalar uchun (ro'yxat, bosma, tekshiruv): sertifikat qatoridan."""
    items = topics(c)
    no, ends = number(c), expires_on(c)
    return {"no": no, "id": c.id, "name": c.full_name if full_name else initials(c.full_name), "masked": not full_name, "total": c.score,
            "topics": items, "n_topics": len(items), "issued": c.issued_on.strftime("%d.%m.%Y"),
            "year": c.issued_on.year, "expires": ends.strftime("%d.%m.%Y"), "valid": is_valid(c),
            "verify_url": verify_url(c), "short": f"/s/{no}", "key": key(c), "qr": qr_svg(verify_url(c))}


def sample_view(topics_list: list) -> dict:
    """Namunaviy sertifikat (/ekranlar): haqiqiy QR bilan, bazasiz."""
    url = url_for("auth.verify_certificate", cert_no=SAMPLE_NO, _external=True)
    total = round(sum(p for _n, p in topics_list) / len(topics_list))
    return {"no": SAMPLE_NO, "id": 123, "name": "Karimova Dilnoza", "masked": False, "total": total, "topics": topics_list,
            "n_topics": len(topics_list), "issued": "20.12.2026", "year": 2026, "expires": "20.12.2029", "valid": True,
            "verify_url": url, "short": f"/s/{SAMPLE_NO}", "key": "0" * 16, "qr": qr_svg(url)}

"""13g: dolzarblik vazni — bo'lim kvotasi (spetsifikatsiya) va dars dolzarbligi bo'yicha test savollarini taqsimlash."""
import random
from collections import Counter

from flask import g
from sqlalchemy import select

from app.extensions import db
from app.models import Section, Setting, Subtopic, Topic
from app.services import spec_catalog
from app.services import test_builder as tb


def test_eng_katta_qoldiq_kvota_va_sigim():
    assert tb._largest_remainder(35, {"a": 5, "b": 2, "c": 3}, {"a": 99, "b": 99, "c": 99}) == {"a": 18, "b": 7, "c": 10}
    # b ning savoli 2 ta — qolgani a va c ga o'z nisbatida o'tadi
    assert tb._largest_remainder(10, {"a": 1, "b": 1, "c": 2}, {"a": 99, "b": 2, "c": 99}) == {"a": 3, "b": 2, "c": 5}
    assert tb._largest_remainder(10, {"a": 1, "b": 1}, {"a": 3, "b": 2}) == {"a": 3, "b": 2}   # hammasi yetmaydi


def test_spetsifikatsiya_kvotalari_jami_35():
    assert sum(s["savollar"] for s in spec_catalog.sections(spec_catalog.load_catalog())) == 35


def _setup(quota: dict[str, int], rel: dict[str, int]) -> dict[int, int]:
    """Namunaviy kontentning ikki bo'limiga kvota, darslariga dolzarblik beradi; {dars id: 100} (sig'im cheksiz)."""
    secs = db.session.scalars(select(Section).order_by(Section.position).limit(2)).all()
    subs = {}
    for name, sec in zip(quota, secs):
        sec.quota = quota[name]
        ids = list(db.session.scalars(select(Subtopic.id).join(Topic).where(Topic.section_id == sec.id)
                                      .order_by(Topic.position, Subtopic.position)))
        subs[name] = ids
    for i, sid in enumerate(subs["x"][:2]):
        db.session.get(Subtopic, sid).relevance = list(rel.values())[i]
    db.session.flush()
    return subs


def test_bolim_kvotasi_va_dolzarblik(app):
    with app.app_context():
        subs = _setup({"x": 3, "y": 1}, {"a": 100, "b": 0})
        avail = {s: 1000 for xs in subs.values() for s in xs}
        plan = tb.by_relevance(40, avail, random.Random(1))
        assert sum(plan.values()) == 40
        assert sum(plan.get(s, 0) for s in subs["x"]) == 30 and sum(plan.get(s, 0) for s in subs["y"]) == 10
        assert list(plan) == [s for s in avail if s in plan]                     # kontent tartibida
        # Bo'lim ichida: kvota darslar sonidan kam bo'lsa, dolzarbligi 100 bo'lgan dars (vazni 1 + 2 × 1 = 3) 0 dagidan
        # (1) ancha ko'p tanlanadi; kvota yetarli bo'lsa — avval hamma dars bir martadan (aylana)
        hot, cold = subs["x"][:2]
        k = len(subs["x"])
        assert k >= 2
        rng = random.Random(7)

        def freq(n_):
            many = Counter()
            for _ in range(4000):
                for s, n in tb.by_relevance(n_, {s: 1000 for s in subs["x"]}, rng).items():
                    many[s] += n
            return many
        many = freq(1)
        assert many[hot] > 1.8 * many[cold]
        assert set(tb.by_relevance(k, {s: 1000 for s in subs["x"]}, rng)) == set(subs["x"])     # aylana: hammasi bittadan
        # Sozlama 0 — bo'lim ichida teng
        db.session.add(Setting(key="relevance_pct", value=0))
        db.session.flush()
        g.pop("settings", None)                                                 # sozlamalar so'rov ichida keshlanadi
        many = freq(1)
        assert 0.75 < many[hot] / many[cold] < 1.33
        db.session.rollback()


def test_bolimda_savol_yetmasa_qolgani_boshqasiga(app):
    with app.app_context():
        subs = _setup({"x": 3, "y": 1}, {"a": 0, "b": 0})
        avail = {s: 1 for s in subs["x"]} | {s: 100 for s in subs["y"]}
        plan = tb.by_relevance(20, avail, random.Random(3))
        assert all(plan.get(s, 0) <= 1 for s in subs["x"]) and sum(plan.values()) == 20
        assert tb.by_relevance(0, avail) == {} and tb.by_relevance(5, {}) == {}
        db.session.rollback()

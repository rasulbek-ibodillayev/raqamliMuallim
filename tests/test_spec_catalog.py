"""13e: sayt mavzulari spetsifikatsiya va darslar katalogidan: bo'lim → bosh mavzu → dars; eski mavzulardagi savollar
mos darsga, generatorlar o'z darsiga ko'chadi."""
from sqlalchemy import func, select

from app.extensions import db
from app.models import Course, Question, Section, Subtopic, Topic, TopicPrerequisite
from app.services import spec_catalog
from app.services.question_templates import TEMPLATES


def _count(model, *where):
    return db.session.scalar(select(func.count()).select_from(model).where(*where))


def _lessons():
    return [l for t in spec_catalog.load_lessons()["mavzular"] for l in t["darslar"]]


def test_darslar_katalogi_spetsifikatsiyani_toliq_qamraydi():
    spec = spec_catalog.load_catalog()
    leaves = {x["kod"] for s in spec["bolimlar"] if not s.get("tashqi") for t in s["mavzular"]
              for x in (t.get("kichik") or [t])}
    cat = spec_catalog.load_lessons()
    used = {spec_catalog.lesson_leaf(t, l) for t in cat["mavzular"] for l in t["darslar"]}
    assert used == leaves                                                 # har bargda kamida bitta dars
    codes = [l["kod"] for l in _lessons()]
    assert len(codes) == len(set(codes)) and len(codes) > 250
    assert {s["kod"] for s in spec_catalog.sections(spec)} == {t["bolim"] for t in cat["mavzular"]}   # P, E yo'q
    for t in cat["mavzular"]:
        levels = [l["daraja"] for l in t["darslar"]]
        # Soddadan murakkabga: mustaqil bosh mavzu tushunchadan, davomi (oldin bor) qo'llashdan kechikmay boshlanadi
        assert levels[0] == 1 or (t["oldin"] and levels[0] <= 2) or t["kod"].endswith("b"), t["kod"]


def test_hamma_generator_mavjud_darsga_biriktirilgan():
    codes = {l["kod"] for l in _lessons()}
    assert set(spec_catalog.GENERATOR_LESSON) == set(TEMPLATES)
    assert set(spec_catalog.GENERATOR_LESSON.values()) <= codes


def test_qolda_yaratilgan_barglar_katalogda_bor():
    leaves = {spec_catalog.lesson_leaf(t, l) for t in spec_catalog.load_lessons()["mavzular"] for l in t["darslar"]}
    assert set(spec_catalog.MANUAL_TO_LEAF.values()) <= leaves


def test_savol_mazmuni_boyicha_darsga_tushadi():
    lessons = [l for t in spec_catalog.load_lessons()["mavzular"] if t["kod"].startswith("1.2.1") for l in t["darslar"]]
    hexq = Question(text="2F₁₆ sonini o‘nlik sanoq sistemasida yozing.", data={})
    addq = Question(text="1010₂ + 0110₂ yig‘indisi ikkilik sanoq sistemasida nechaga teng?", data={})
    assert spec_catalog.best_lesson(hexq, lessons)["kod"] == "1.2.1a.07"
    assert spec_catalog.best_lesson(addq, lessons)["kod"] in ("1.2.1a.03", "1.2.1a.04")


def test_yuklash_va_eskilarini_almashtirish(app):
    runner = app.test_cli_runner()
    with app.app_context():
        n_q = _count(Question)
        assert n_q and _count(Subtopic, Subtopic.code.is_(None))
    n_lessons = len(_lessons())
    try:
        out = runner.invoke(args=["katalog-yuklash"])
        assert out.exit_code == 0, out.output
        assert f"12 bo'lim, 40 mavzu, {n_lessons} dars" in out.output
        assert runner.invoke(args=["katalog-yuklash"]).output.startswith("Yangi: 0 bo'lim, 0 mavzu, 0 dars")  # takrorlanmaydi

        with app.app_context():                                          # ekspert qo'shgan mavzu konspekti
            t = db.session.scalar(select(Topic).where(Topic.code == "1.2.1a"))
            db.session.add(Subtopic(topic_id=t.id, title="Konspekt", code="1.2.1a.K", weight=0, position=99))
            db.session.commit()
        out = runner.invoke(args=["katalog-yuklash", "--eskilarini-almashtirish"])
        assert out.exit_code == 0, out.output
        with app.app_context():
            assert _count(Subtopic, Subtopic.code == "1.2.1a.K") == 1                 # konspekt o'chmadi
            n_1a = len(next(t for t in spec_catalog.load_lessons()["mavzular"] if t["kod"] == "1.2.1a")["darslar"])
            assert db.session.scalar(select(Subtopic.position).where(Subtopic.code == "1.2.1a.K")) == n_1a   # oxirida
            assert _count(Section) == 12 and _count(Topic) == 40 and _count(Subtopic) == n_lessons + 1
            assert _count(Question) == n_q                                # savollar yo'qolmadi
            assert _count(Subtopic, Subtopic.code.is_(None)) == 0
            sub = db.session.scalar(select(Subtopic).where(Subtopic.code == "5.3.1a.05"))
            assert "py_elif" in sub.generators and sub.weight == 1
            assert db.session.scalar(select(Subtopic.weight).where(Subtopic.code == "1.2.1b.06")) == 0   # ④ daraja
            # 13g: bo'lim kvotasi spetsifikatsiyadan (jami 35), dars dolzarbligi katalogdan (0–100)
            assert db.session.scalar(select(func.sum(Section.quota))) == 35
            rel = dict(db.session.execute(select(Subtopic.code, Subtopic.relevance)).all())
            assert max(rel.values()) == 100 and all(0 <= v <= 100 for v in rel.values())
            # Bo'limlar o'qish bosqichi tartibida: mantiq (3) dasturlashdan (5) oldin, texnik ta'minot (2) keyin
            order = list(db.session.scalars(select(Section.code).order_by(Section.position)))
            assert order.index("3") < order.index("5") < order.index("2")
            t = {x.code: x.id for x in db.session.scalars(select(Topic))}
            assert db.session.get(TopicPrerequisite, (t["1.2.1b"], t["1.2.1a"])) is not None
            # Har savol o'z bargining darsida (masalan Python savollari 5.3.1x darslarida)
            codes = set(db.session.scalars(select(Subtopic.code).join(Question, Question.subtopic_id == Subtopic.id)))
            assert codes and all(c.count(".") >= 2 for c in codes)
    finally:                                                             # namunaviy kontent qayta tiklanadi
        with app.app_context():
            from tests.conftest import _all_tables, _delete, _load_seed
            db.session.remove()
            _delete(_all_tables())
            _load_seed()


def test_kursi_yoq_bazada_xato(app, fresh_content):
    out = app.test_cli_runner().invoke(args=["katalog-yuklash"])
    assert out.exit_code != 0 and "Kurs yo'q" in out.output
    with app.app_context():
        assert _count(Course) == 0

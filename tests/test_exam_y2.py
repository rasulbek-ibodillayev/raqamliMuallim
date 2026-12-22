"""13g: attestatsiya testi spetsifikatsiya tarkibida — Y2 (moslashtirish) savollari o'z bo'limidan, oynada 4 ta
kombinatsiya, baholash to'liq to'g'ri yoki 0."""
from sqlalchemy import func, select

from app.cli import demo_user
from app.extensions import db
from app.models import Question, Section, Subtopic, Topic
from app.services import attempts as at
from app.services import scoring
from app.services import test_builder as tb
from tests.conftest import master


def test_attestatsiyada_moslashtirish_toliq_yoki_nol():
    ans = {"pairs": [0, 2, 1]}
    assert scoring.grade("matching", ans, [0, 1, 2]) == 33                    # o'quv testida — qisman
    assert scoring.grade_in("exam", "matching", ans, [0, 1, 2]) == 0
    assert scoring.grade_in("exam", "matching", ans, [0, 2, 1]) == 100
    assert scoring.grade_in("exam", "single", {"keys": [1]}, 1) == 100


def _matching_section():
    """Moslashtirish savoli bor birinchi bo'lim → kodi «6» (Y2 bo'limi)."""
    sec = db.session.scalar(select(Section).join(Topic).join(Subtopic).join(Question, Question.subtopic_id == Subtopic.id)
                            .where(Question.type == "matching", Question.status == "approved").order_by(Section.position))
    old = sec.code
    sec.code = "6"
    db.session.flush()
    return sec, old


def test_attestatsiya_testi_y2_va_kombinatsiyalar(app):
    with app.app_context():
        master()
        sec, old = _matching_section()
        try:
            uid = demo_user("user").id
            spec = tb.build(uid, "exam")
            types = [db.session.get(Question, p.question_id).type for p in spec.parts[0]]
            assert types.count("matching") == 1 and set(types) <= {"single", "matching"}   # bo'limga 1 ta (n = 35)
            a = at.create(uid, spec)
            q = next(x for x in at.play_view(a) if "match" in x)
            pos = q["pos"]
            snap = at._snapshots(a)[pos][0]
            perms, order = at.exam_combos(a, pos, snap)
            assert len(q["options"]) == len(perms) >= 2 and len({tuple(p) for p in perms}) == len(perms)
            assert snap["answer"]["pairs"] in perms and at.exam_combos(a, pos, snap) == (perms, order)    # deterministik
            right = perms.index(snap["answer"]["pairs"])
            # Variant matni: «1–b, 2–a, …» — harf o'ng ustunning ko'rinishdagi o'rni
            first = q["options"][right].split(", ")[0]
            r0 = snap["answer"]["pairs"][0]
            assert first == f"1–{'abcdefghij'[order.index(r0)]}" and q["match"]["right"][order.index(r0)] == snap["data"]["right"][r0]
            # Kombinatsiya raqami yuboriladi — moslik javobi saqlanadi; tiklashda yana raqam
            at.save_answers(a, [{"pos": pos, "v": right, "at": 1}])
            item = next(i for i in a.items if i.position == pos)
            assert item.answer["v"] == snap["answer"]["pairs"] and at.saved_answers(a)[pos]["v"] == right
            at.finish(a)
            assert next(i for i in a.items if i.position == pos).score == 100
        finally:
            sec.code = old
            db.session.commit()


def test_y2_savoli_bolmasa_hammasi_bitta_javobli(app):
    with app.app_context():
        master()
        assert db.session.scalar(select(func.count()).select_from(Section).where(Section.code.in_(["2", "6", "9", "11", "12"]))) == 0
        spec = tb.build(demo_user("user").id, "exam")
        assert {db.session.get(Question, p.question_id).type for p in spec.parts[0]} == {"single"}


def test_y2_fayli_har_bolimga_12_ta_togri_moslik():
    """09.12: app/content/y2.json — II, VI, IX, XI, XII bo'limlariga 12 tadan moslashtirish savoli, kalit to'g'ri."""
    import json
    from collections import Counter
    from pathlib import Path

    from app.services.content_import import check_question
    items = json.loads((Path(__file__).resolve().parent.parent / "app" / "content" / "y2.json").read_text(encoding="utf-8"))["savollar"]
    assert Counter(q["sig"].split(":")[1] for q in items) == {"2": 12, "6": 12, "9": 12, "11": 12, "12": 12}
    assert all(q["dars"].split(".")[0] == q["sig"].split(":")[1] for q in items)        # savol o'z bo'limi darsida
    for q in items:
        assert check_question(q) == [] and sorted(q["answer"]["pairs"]) == list(range(len(q["data"]["left"])))
    assert len({q["text"] + "|".join(q["data"]["left"]) for q in items}) == len(items)


def test_attestatsiya_qiyinligi_haqiqiy_savollar_nisbatida(app):
    """09.12: Y1 qiyinligi dars boshidagi haqiqiy attestatsiya savollari nisbatida (avval asosan oson chiqardi)."""
    with app.app_context():
        sub = db.session.scalar(select(Subtopic).order_by(Subtopic.id))
        rows = [Question(subtopic_id=sub.id, type="single", difficulty=d, text=f"att {i}", data={"options": ["a", "b"]},
                         answer={"keys": [0]}, status="approved", sig=f"oqim:T{i}:att")
                for i, d in enumerate(["easy"] * 4 + ["medium"] * 4 + ["hard"] * 2)]
        db.session.add_all(rows)
        db.session.flush()
        assert tb.exam_mix(30) == {"easy": 12, "medium": 12, "hard": 6}
        db.session.rollback()


def test_qoshimcha_savollar_fayli_toza():
    """09.12: app/content/qoshimcha.json (kurs uy vazifalari, scripts/ys) — har savol bank qoidalaridan o'tadi, darsi katalogda bor,
    ochiq javob — butun son yoki ≤ 3 belgi (dars oqimi qoidasi), sig takrorlanmaydi."""
    import json
    import re
    from pathlib import Path

    from app.services.content_import import check_question
    root = Path(__file__).resolve().parent.parent
    items = json.loads((root / "app" / "content" / "qoshimcha.json").read_text(encoding="utf-8"))["savollar"]
    lessons = {d["kod"] for m in json.loads((root / "ai_service" / "spetsifikatsiya" / "darslar-2025.json").read_text(encoding="utf-8"))["mavzular"]
               for d in m["darslar"]}
    assert len(items) > 600 and len({q["sig"] for q in items}) == len(items)
    for q in items:
        assert check_question(q) == [], q["sig"]
        assert q["dars"] in lessons, q["sig"]
        if q["type"] == "open":
            v = q["answer"]["value"]
            assert re.fullmatch(r"[-+]?\d+", v) or len(v) <= 3 and not re.fullmatch(r"\d+[.,/]\d+", v), q["sig"]


def test_attestatsiya_qiyinligi_yetmasa_generator_bilan_toldiriladi(app, monkeypatch):
    """09.12 (yakuniy tekshiruv): kerakli qiyinlikda savol yo'q, dars savoli faqat generatordan — o'rin bo'sh qolmasin
    (avval test 35 o'rniga 34 savol bilan tuzilardi)."""
    with app.app_context():
        uid = demo_user("user").id
        sec = db.session.scalar(select(Section).order_by(Section.id))
        t = Topic(section_id=sec.id, title="Generator mavzusi", is_published=True)
        db.session.add(t)
        db.session.flush()
        sub = Subtopic(topic_id=t.id, title="Faqat generator", position=0, generators=["hex_bin"])   # darajalari: o'rta, qiyin
        db.session.add(sub)
        db.session.flush()
        monkeypatch.setattr(tb, "exam_mix", lambda n: {"easy": n})
        picked = tb._by_difficulty(uid, {sub.id: 2})
        assert len(picked) == 2 and len({p.question_id for p in picked}) == 2
        db.session.rollback()

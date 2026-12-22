"""Javob yoziladigan savollar (Tuzatish 02.12): o'quv testlarida qisqa javobli savol variantlarsiz beriladi."""
import pytest
from sqlalchemy import select

from app.cli import demo_user
from app.extensions import db
from app.models import Subtopic
from app.services import attempts as at
from app.services import test_builder as tb
from app.services import typed_answer as ta
from app.services.content_import import load
from app.services.scoring import grade, norm_text

pytestmark = pytest.mark.usefixtures("fresh_content")


def snap(text, opts, key=0, **data):
    return {"type": "single", "text": text, "data": {"options": opts, **data}, "answer": {"keys": [key]}}


@pytest.mark.parametrize("s,ok", [
    (snap("Kod natijasi?", ["10", "15", "4", "5"], 1), True),                                 # son
    (snap("Quyidagi Python kodi natijasini aniqlang:", ["10", "15", "4", "5"], 1), True),     # «quyidagi» — kodga ishora
    (snap("Rasmdagi topologiya?", ["Shina", "Halqa", "Yulduz", "To‘liq"], 2), False),         # 3 belgidan uzun matn — yopiq
    (snap("Asosiy qurol?", ["kompyuter", "axborot", "algoritm", "dastur"]), False),           # 06.12 skrinshot
    (snap("Qaysi o‘lchov?", ["Kb", "Mb", "Gb", "Tb"], 1), True),                              # 3 belgigacha matn
    (snap("Quyidagilardan qaysi biri kirish qurilmasi?", ["Klaviatura", "Monitor", "Printer", "Karnay"]), False),
    (snap("Rost yoki yolg‘on?", ["Ha", "Yo‘q"]), False),                                        # ikki variant
    (snap("Qaysi to‘g‘ri?", ["Barcha javoblar to‘g‘ri", "a", "b", "c"]), False),
    (snap("Ta'rif?", ["Ma'lumotni tarmoq orqali uzatish qoidalari", "b", "c", "d"]), False),   # uzun gap
    (snap("Tugma?", ["word.bold", "b", "c", "d"], option_view="ui"), False),                    # rasmli variant
    (snap("Qaysi biri?", ["Klaviatura", "b", "c", "d"], typed=True), False),                     # ekspert «ha» desa ham uzun matn — yopiq (22.12)
    (snap("Qaysi biri son?", ["7", "b", "c", "d"], typed=True), True),                            # ekspert: avto qoidadan ustun
    (snap("Natija?", ["2,5", "2", "3", "4"]), False),                                             # kasr son — doim yopiq (22.12)
    (snap("Natija?", ["2.5", "2", "3", "4"], typed=True), False),
    (snap("Natija?", ["101,11₂", "101,1₂", "11,1₂", "1,11₂"]), False),
    (snap("Necha bayt?", ["1048576", "1024", "2048", "4096"]), True),                             # butun son — uzunligi muhim emas
    (snap("Kod?", ["10", "15", "4", "5"], typed=False), False),                                  # ekspert: variantli
])
def test_rule(s, ok):
    assert ta.applies(s) is ok


@pytest.mark.parametrize("v,ok", [("45", True), ("−7", True), ("1048576", True), ("960 000", True), ("1111000₂", True), ("1F4", True), ("Kb", True),
                                  ("2,5", False), ("0.75", False), ("1/2", False), ("101,11₂", False), ("bayt", False)])
def test_open_answer_shape(v, ok):
    """22.12: ochiq javob — butun son yoki ≤ 3 belgi; kasr son va uzun matn — yopiq. Hamma manba uchun bitta tekshiruv."""
    from app.services.content_import import check_question
    assert ta.fits(v) is ok
    errs = check_question({"type": "open", "difficulty": "easy", "text": "?", "data": {}, "answer": {"value": v}})
    assert (errs == []) is ok


def test_open_templates_give_integers():
    """Generator shablonlarining ochiq savollari ham qoidaga mos (22.12)."""
    import random

    from app.services.question_templates import TEMPLATES
    ochiq = [t for t in TEMPLATES.values() if t.type == "open"]
    assert ochiq
    for t in ochiq:
        for level in t.levels:
            n = 0
            for seed in range(40):
                try:
                    m = t.fn(random.Random(seed), level)
                except ValueError:                  # yaroqsiz parametr: generator qayta uradi (generator.make)
                    continue
                n += 1
                assert ta.fits(m.answer["value"]), (t.name, level, m.answer)
            assert n >= 10, (t.name, level)


def test_convert_and_grade():
    s = ta.convert(snap("Asos?", ["8", "1010", "12", "2"], 1, typed_accept=["1010₂"], notes=["x"]))
    assert s["type"] == "open" and "options" not in s["data"] and s["data"]["typed_from"] == "single"
    assert s["answer"] == {"value": "1010", "accept": ["1010₂"]}
    for v in ("1010", " 1010₂ ", "1010."):
        assert grade("open", s["answer"], v) == 100
    assert grade("open", s["answer"], "1011") == 0
    assert [norm_text(x) for x in ("2,50", "007", "O‘zbek", "DNS.")] == ["2.5", "7", "o'zbek", "dns"]


def _content():
    load({"course": {"slug": "t", "title": "T"}, "sections": [{"title": "S", "topics": [{"title": "T1", "subtopics": [
        {"title": "T1a", "blocks": [{"kind": "text", "data": {"body": "x"}}], "questions": [
            {"type": "single", "difficulty": "easy", "text": "2 + 3 nechaga teng?",
             "data": {"options": ["5", "6", "7", "8"]}, "answer": {"keys": [0]}},
            {"type": "single", "difficulty": "easy", "text": "Quyidagilardan qaysi biri son?",
             "data": {"options": ["bir", "ikki", "uch", "to‘rt"]}, "answer": {"keys": [1]}},
            {"type": "single", "difficulty": "easy", "text": "Bayt necha bit?",
             "data": {"options": ["8", "4", "16", "2"]}, "answer": {"keys": [0]}}]}]}]}]}, status="approved")
    return db.session.scalar(select(Subtopic.id).where(Subtopic.title == "T1a"))


def test_lesson_test_asks_to_type_short_answers(app):
    with app.app_context():
        sid, uid = _content(), demo_user("user").id
        a, _ = tb.get_or_start(uid, "lesson", subtopic_id=sid)
        assert a.settings_snapshot["typed"] is True
        view = {q["text"]: q for q in at.play_view(a)}
        assert view["2 + 3 nechaga teng?"]["kind"] == "ochiq" and "options" not in view["2 + 3 nechaga teng?"]
        assert view["2 + 3 nechaga teng?"]["numeric"] is True                   # raqamli klaviatura
        assert view["Quyidagilardan qaysi biri son?"]["kind"] == "yopiq"         # variantli qoladi
        pos = {q["text"]: q["pos"] for q in view.values()}
        at.save_answers(a, [{"pos": pos["2 + 3 nechaga teng?"], "v": "5", "at": 1},
                            {"pos": pos["Bayt necha bit?"], "v": "8.", "at": 1},
                            {"pos": pos["Quyidagilardan qaysi biri son?"], "v": 1, "at": 1}])
        at.finish(a)
        assert a.score_pct == 100
        review = {r["q"]: r for r in at.review(a)}
        assert review["2 + 3 nechaga teng?"]["kind"] == "ochiq" and review["2 + 3 nechaga teng?"]["mine_text"] == "5"


def test_old_attempts_and_exam_keep_options(app):
    with app.app_context():
        sid, uid = _content(), demo_user("user").id
        a, _ = tb.get_or_start(uid, "lesson", subtopic_id=sid)
        a.settings_snapshot = {k: v for k, v in a.settings_snapshot.items() if k != "typed"}    # oldin boshlangan test
        db.session.commit()
        assert all(q["kind"] == "yopiq" for q in at.play_view(a))
        exam = at._insert(uid, "exam", [[at.Picked(i.question_id, i.question_version, sid) for i in a.items]])
        assert "typed" not in exam.settings_snapshot and all(q["kind"] == "yopiq" for q in at.play_view(exam))


def test_typed_answer_objection_and_key_fix(app):
    """Yozilgan javob e'tiroz statistikasida mos variantga qo'shiladi; kalit tuzatilsa — qayta hisoblanadi."""
    from app.models import Question
    from app.services import objection_review as rv
    from app.services import objections
    with app.app_context():
        load({"course": {"slug": "t", "title": "T"}, "sections": [{"title": "S", "topics": [{"title": "T1", "subtopics": [
            {"title": "T1a", "blocks": [{"kind": "text", "data": {"body": "x"}}], "questions": [
                {"type": "single", "difficulty": "easy", "text": "2 + 3?",                      # kalit xato: «6»
                 "data": {"options": ["5", "6", "7", "8"]}, "answer": {"keys": [1]}}]}]}]}]}, status="approved")
        sid, uid = db.session.scalar(select(Subtopic.id).where(Subtopic.title == "T1a")), demo_user("user").id
        a, _ = tb.get_or_start(uid, "lesson", subtopic_id=sid)
        pos = next(q["pos"] for q in at.play_view(a) if q["text"] == "2 + 3?")
        at.save_answers(a, [{"pos": pos, "v": "5", "at": 1}] + [
            {"pos": p, "v": None, "at": 1} for p in at.active_positions(a) if p != pos])
        at.finish(a)
        assert next(r for r in at.review(a) if r["q"] == "2 + 3?")["score"] == 0
        objections.create(uid, objections.ref(a, pos), "wrong_key", "5 bo'ladi", False)
        qid = db.session.scalar(select(Question.id).where(Question.text == "2 + 3?"))
        d = rv.detail(qid)
        assert [(x["text"], x["pct"]) for x in d["options"]][0] == ("5", 100) and d["given"] == []
        rv.decide(qid, demo_user("expert").id, "key", "Kalit xato edi", [0])
        assert next(r for r in at.review(a) if r["q"] == "2 + 3?")["score"] == 100


# ---------------- Bankdagi savolni ochiqqa o'tkazish (22.12) ----------------

@pytest.mark.parametrize("s,ok", [
    (snap("Kompyuter tizimida ro‘yxatdan o‘tganda parol 25 belgi. Necha bayt?", ["145", "175", "195", "155"], 2), True),   # «ro'yxatdan» emas
    (snap("Javobni ro‘yxatdan tanlang", ["145", "175", "195", "155"], 2), False),
    (snap("2C2₁₆ < b < 1011000100₂. b ni toping", ["1011000110₂", "707₁₀", "1302₈", "2C5₁₆"], 1), False),                # asoslar har xil
    (snap("Ayirmani toping", ["100010₂", "100000₂", "110010₂", "011110₂"]), True),
])
def test_rule_registration_and_bases(s, ok):
    assert ta.applies(s) is ok


def test_to_open_keeps_variants_and_closed_restores():
    s = snap("5 + 5?", ["12", "10", "8", "6"], 1, code="x", lang="python")
    o = ta.to_open(s)
    assert o["type"] == "open" and o["answer"] == {"value": "10"} and o["data"]["variants"] == ["12", "10", "8", "6"]
    assert "options" not in o["data"] and o["data"]["hint"] == "Faqat sonni kiriting" and o["data"]["code"] == "x"
    c = ta.closed(o)
    assert (c["type"], c["data"]["options"], c["answer"]) == ("single", ["12", "10", "8", "6"], {"keys": [1]})
    assert "variants" not in c["data"] and "hint" not in c["data"]
    uzun = snap("Bu nima?", ["klaviatura", "monitor", "printer", "skaner"])
    assert ta.to_open(uzun) is uzun                                          # uzun matnli javob — yopiq qoladi
    assert ta.closed({"type": "open", "data": {}, "answer": {"value": "5"}})["type"] == "open"      # variantsiz
    bad = {**o, "answer": {"value": "11"}}
    assert ta.closed(bad) is bad                                             # javobi variantlar orasida yo'q


def test_bank_open_question_is_closed_in_exam(app):
    """Bankda ochiq (variantlari saqlangan) savol: darsda yoziladi, attestatsiyada variantlari bilan tushadi va baholanadi."""
    from app.models import Question
    with app.app_context():
        sid, uid = _content(), demo_user("user").id
        q = db.session.scalar(select(Question).where(Question.text == "2 + 3 nechaga teng?"))
        o = ta.to_open({"type": "single", "text": q.text, "data": q.data, "answer": q.answer})
        from app.services import question_bank as qb
        qb.save(dict(subtopic_id=sid, type="open", difficulty="easy", text=q.text, data=o["data"], answer=o["answer"], explanation="2 + 3 = 5",
                     time_limit_s=q.time_limit_s), demo_user("expert").id, q.id, "approved")
        assert db.session.scalar(select(Question.id).where(ta.of_types(["single"]), Question.id == q.id)) == q.id
        assert db.session.scalar(select(Question.id).where(ta.of_types(["matching"]), Question.id == q.id)) is None
        lesson, _ = tb.get_or_start(uid, "lesson", subtopic_id=sid)
        assert next(x for x in at.play_view(lesson) if x["text"] == q.text)["kind"] == "ochiq"
        exam = at._insert(uid, "exam", [[at.Picked(q.id, q.version, sid)]])
        v = at.play_view(exam)[0]
        assert v["kind"] == "yopiq" and [v["keys"][i] for i in range(4)] == [["5", "6", "7", "8"].index(x) for x in v["options"]]
        at.save_answers(exam, [{"pos": v["pos"], "v": 0, "at": 1}])
        at.finish(exam)
        assert exam.score_pct == 100
        # Ekspert ochiq savolni tahrirlasa, variantlari yo'qolmaydi
        qb.save(dict(subtopic_id=sid, type="open", difficulty="easy", text="2 + 3?", data={"hint": "son"}, answer={"value": "5"}, explanation="5",
                     time_limit_s=q.time_limit_s), demo_user("expert").id, q.id, "approved")
        assert db.session.get(Question, q.id).data.get("variants") == ["5", "6", "7", "8"]

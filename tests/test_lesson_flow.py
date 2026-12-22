"""Dars oqimi (20.12): matnli dars — o'qish → test (≥ 90%); video dars — video → test (hammasi to'g'ri), xato bo'lsa
video qayta va yangi test; mavzu testi har darsdan bittadan, xato qilingan darslargina qayta."""
import pytest
from sqlalchemy import func, select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import Course, ErrorItem, LessonState, ProblemType, Question, Section, Subtopic, Topic, UserTopicProgress
from app.services import attempts as at
from app.services import content_editor as ce
from app.services import flow_content as fc
from app.services import lesson_flow as lf
from app.services import progress
from app.services import test_builder as tb
from tests.conftest import JSON, read_all


def _q(text, value, steps=2, qtype="open", level="easy"):
    q = {"type": qtype, "difficulty": level, "text": text, "qadamlar": [f"{text} — {k + 1}-qadam" for k in range(steps)]}
    if qtype == "open":
        q["answer"] = {"value": value}
    else:
        q["data"], q["answer"] = {"options": ["to‘g‘ri", "xato"]}, {"keys": [0]}
    return q


def _type(name, n=5):
    return {"nom": name, "nazariya": [{"kind": "text", "data": {"title": f"{name} nazariyasi", "body": "Matn"}}],
            "usullar": [{"nom": "Birinchi usul", "qadamlar": ["a", "b"]}, {"nom": "Ikkinchi usul", "qadamlar": ["c"]}],
            "savollar": [_q(f"{name}-{i}", f"j{i}", qtype="open" if i % 2 == 0 else "single", level=lf.LEVELS[i % 3])
                         for i in range(n)]}


def _setup(codes=("T.01", "T.02")):
    c = db.session.scalar(select(Course))
    if c is None:
        c = Course(slug="k", title="K")
        db.session.add(c)
        db.session.flush()
    sec = Section(course_id=c.id, title="S", code="T")
    db.session.add(sec)
    db.session.flush()
    t = Topic(section_id=sec.id, title="Mavzu T", code="T", is_published=True)
    db.session.add(t)
    db.session.flush()
    for i, code in enumerate(codes):
        db.session.add(Subtopic(topic_id=t.id, title=f"Dars {code}", code=code, position=i))
    db.session.commit()
    doc = {"darslar": [{"kod": code, "turlar": [_type(f"{code}a"), _type(f"{code}b")]} for code in codes]}
    assert fc.load(doc) == {"turlar": 2 * len(codes), "savollar": 10 * len(codes), "yangilandi": 0, "arxivlandi": 0}
    ce.types_to_blocks()                                       # 20.12: turlar nazariyasi — «Dars matni» bloklari
    db.session.commit()
    return t.id, [db.session.scalar(select(Subtopic.id).where(Subtopic.code == c)) for c in codes], doc


def _answer(uid, sid, right=True, dk=False):
    """Joriy test savoliga javob (sahifa ochilganda savol tanlanadi)."""
    v = lf.screen(uid, sid)
    assert v["stage"] == "test", v["stage"]
    q = db.session.get(Question, v["question"]["id"])
    if dk:
        form = MultiDict({"action": "javob", "dk": "1"})
    elif q.type == "single":
        form = MultiDict({"action": "javob", "v": str(q.answer["keys"][0] if right else 1)})
    else:
        form = MultiDict({"action": "javob", "v": q.answer["value"] if right else "xato"})
    lf.act(uid, sid, form)
    return q


def _test(uid, sid, right=True, wrong_at=()):
    """Materialdan testga o'tib, butun testni ishlash: wrong_at — shu tartibdagi (0 dan) savollarga xato javob."""
    if lf.screen(uid, sid)["stage"] == "material":
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
    wrong_at = {wrong_at} if isinstance(wrong_at, int) else set(wrong_at)
    qs = []
    while lf.screen(uid, sid)["stage"] == "test":
        qs.append(_answer(uid, sid, right=right and len(qs) not in wrong_at))
    return qs




@pytest.mark.usefixtures("fresh_content")
def test_matnli_dars_oqish_va_90_foiz(app, as_role):
    """20.12: matnli dars — material (bloklar, tur nazariyasi, usullar) → «O'qib tugatdim» → test (21.12: har tipdan
    Oson, O'rta, Qiyin); ≥ 90% — dars o'tilgan; kam bo'lsa darsni qayta o'qish, so'ng yana test."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), _doc = _setup()
        v = lf.screen(uid, sid)
        assert v["kind"] == "matn" and v["stage"] == "material" and v["video"] is None and v["ready"]
        texts = [b["data"] for b in v["material"]["blocks"] if b["kind"] == "text"]
        assert [(d["title"], d["body"]) for d in texts] == [("T.01a", "T.01a nazariyasi: Matn"), ("T.01b", "T.01b nazariyasi: Matn")]
        lf.act(uid, sid, MultiDict({"action": "javob", "v": "x"}))      # materialda javob — e'tiborsiz
        assert lf.screen(uid, sid)["stage"] == "material"
        first = _test(uid, sid, wrong_at=(0,))                            # 5 / 6 = 83% — o'tmadi
        # 21.12: A tipdan Oson, O'rta, Qiyin, so'ng B tipdan
        assert [q.difficulty for q in first] == list(lf.LEVELS) * 2
        assert [q.ptype_id for q in first] == [first[0].ptype_id] * 3 + [first[3].ptype_id] * 3 != [first[0].ptype_id] * 6
        v = lf.screen(uid, sid)
        assert v["stage"] == "result" and not v["passed"] and v["pct"] == 83 and v["test_kind"] == "matn"
        bad = next(r for r in v["results"] if not r["ok"])                 # 20.12: xato javob tahlili
        if bad.get("options"):
            assert sum(o["right"] for o in bad["options"]) >= 1 and all("letter" in o for o in bad["options"])
        # 20.12: yakunlangan dars testi «Natijalarim»da, xato javoblari «Xatolar analitikasi»da
        att = at.finished(uid, kind="oqim")
        assert len(att) == 1 and att[0].subtopic_id == sid and int(att[0].score_pct) == 83 and att[0].total == 6
        assert sum(1 for r in at.review(att[0]) if r["score"] < 100) == 1
        assert {e.question_id for e in db.session.scalars(select(ErrorItem).where(ErrorItem.user_id == uid))} == {first[0].id}
        assert db.session.get(LessonState, (uid, sid)).data["rid"] == att[0].id
        assert lf.screen(uid, sid)["stage"] == "result"                   # natija yozuvi dars holatiga ta'sir qilmaydi
        from app.models import User
        from app.services import plan as pl
        assert pl.build(db.session.get(User, uid)).has_results           # bosh sahifada «Birinchi darsni o'qing» chiqmaydi
        lf.act(uid, sid, MultiDict({"action": "test"}))                   # natijadan to'g'ridan-to'g'ri testga — yo'q
        assert lf.screen(uid, sid)["stage"] == "result"
        lf.act(uid, sid, MultiDict({"action": "material"}))
        v = lf.screen(uid, sid)
        assert v["stage"] == "material" and v["round"] == 1
        assert lf.screen(uid, sid)["stage"] == "material"
        read_all(uid, sid)
        lf.act(uid, sid, MultiDict({"action": "test"}))
        assert lf.screen(uid, sid)["retry"]
        second = _test(uid, sid)                      # 20.12: faqat xato savol o'rniga shu tip va darajadagisi — 1 / 1
        assert len(second) == 1 and (second[0].ptype_id, second[0].difficulty) == (first[0].ptype_id, "easy")
        v = lf.screen(uid, sid)
        assert v["passed"] and v["pct"] == 100 and v["done"] and v["next"] == sid2 and v["next_flow"]
        assert sid in progress.skipped(db.session.get(UserTopicProgress, (uid, tid)))
        assert lf.passed_pcts(uid)[sid] == 100                            # o'quv rejada foiz ko'rinadi


@pytest.mark.usefixtures("fresh_content")
def test_video_dars_video_test_va_yangi_test(app, as_role):
    """20.12: video darsi — video (va matn) → test (21.12: har tipdan uch daraja); hammasi to'g'ri — keyingi dars;
    aks holda videoni qayta ko'rish va YANGI test (savollar takrorlanmaydi)."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), _doc = _setup()
        db.session.get(Subtopic, sid).video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        db.session.commit()
        v = lf.screen(uid, sid, "http://localhost/")
        assert v["kind"] == "video" and v["stage"] == "material" and v["material"]["blocks"]
        assert v["video"].startswith("https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ?") and "origin=http://localhost" in v["video"]
        first = _test(uid, sid, wrong_at=1)
        assert len({q.id for q in first}) == 6 and len({q.ptype_id for q in first}) == 2
        assert [q.difficulty for q in first] == list(lf.LEVELS) * 2
        v = lf.screen(uid, sid)
        assert v["stage"] == "result" and not v["passed"] and [r["ok"] for r in v["results"]] == [True, False] + [True] * 4
        lf.act(uid, sid, MultiDict({"action": "material"}))
        assert lf.screen(uid, sid)["stage"] == "material"
        second = _test(uid, sid)
        # 20.12: keyingi urinish — faqat xato savol o'rniga shu turdagi YANGI savol
        assert len(second) == 1 and second[0].ptype_id == first[1].ptype_id and second[0].id not in {q.id for q in first}
        v = lf.screen(uid, sid)
        assert v["passed"] and v["done"] and v["next"] == sid2
        lf.act(uid, sid, MultiDict({"action": "javob", "v": "x"}))       # o'tilgan darsda javob — e'tiborsiz
        assert lf.screen(uid, sid)["passed"]


@pytest.mark.usefixtures("fresh_content")
def test_mavzu_testi_har_darsdan_bittadan(app, as_role):
    """18.12: mavzu testi — har darsdan bitta savol; < 70% — faqat xato qilingan darslar qayta o'tiladi va keyingi
    mavzu testi faqat shu darslardan; ≥ 70% — belgilar olinadi."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), _doc = _setup()
        spec = tb.build(uid, "topic", topic_id=tid)
        assert sorted(db.session.get(Question, p.question_id).subtopic_id for p in spec.parts[0]) == sorted([sid, sid2])
        a = at.create(uid, spec)
        snaps = at._snapshots(a)
        ans = []
        for p in at.active_positions(a):
            snap, s, _t = snaps[p]
            good = s == sid2
            v = (snap["answer"]["keys"][0] if snap["type"] == "single" else snap["answer"]["value"]) if good else None
            ans.append({"pos": p, "v": v, "dk": 0 if good else 1, "at": 1})
        at.save_answers(a, ans)
        at.finish(a)
        assert a.score_pct < 70
        row = db.session.get(UserTopicProgress, (uid, tid))
        assert progress.redo(row) == {sid} and progress.retest(row) == {sid}
        assert not lf.state(uid, sid).done                                  # xato dars qaytadan
        spec = tb.build(uid, "topic", topic_id=tid)
        assert [db.session.get(Question, p.question_id).subtopic_id for p in spec.parts[0]] == [sid]   # faqat xato dars
        a = at.create(uid, spec)
        snaps = at._snapshots(a)
        ans = [{"pos": p, "v": (snaps[p][0]["answer"]["keys"][0] if snaps[p][0]["type"] == "single" else snaps[p][0]["answer"]["value"]),
                "dk": 0, "at": 1} for p in at.active_positions(a)]
        at.save_answers(a, ans)
        at.finish(a)
        row = db.session.get(UserTopicProgress, (uid, tid))
        assert a.score_pct == 100 and progress.retest(row) == set()


@pytest.mark.usefixtures("fresh_content")
def test_yuklash_qayta_va_sahifalar(app, as_role):
    c = as_role("user")
    with app.app_context():
        tid, (sid, _s2), doc = _setup()
        uid = demo_user("user").id
        st = lf.state(uid, sid)
        st.type_pos, st.stage, st.done = 1, 2, True
        db.session.commit()
        doc["darslar"][0]["turlar"][0]["savollar"][0]["text"] = "O‘zgargan savol"
        doc["darslar"][0]["turlar"] = doc["darslar"][0]["turlar"][:1]
        assert fc.load(doc) == {"turlar": 3, "savollar": 0, "yangilandi": 1, "arxivlandi": 5}
        assert len(lf.types_of(sid)) == 1                                  # faylda yo'q tur o'chdi, savollari arxivda
        assert db.session.scalar(select(Question.status).where(Question.text == "T.01b-0")) == "archived"
        st = db.session.get(LessonState, (uid, sid))
        assert (st.type_pos, st.stage, st.done) == (0, 0, False)             # turlar o'zgardi — dars boshidan
        st.done = True
        db.session.commit()
        fc.load(doc)
        assert db.session.get(LessonState, (uid, sid)).done is True          # turlar o'sha — holatga tegilmaydi
        lf.reset(uid, sid)
        db.session.commit()
        assert db.session.scalar(select(Question.version).where(Question.text == "O‘zgargan savol")) == 2
        assert fc.validate({"darslar": [{"kod": "YOQ", "turlar": []}]}) == ["YOQ: bunday dars katalogda yo'q"]
        bad = {"darslar": [{"kod": "T.01", "turlar": [_type("x")]}]}
        bad["darslar"][0]["turlar"][0]["savollar"][0]["answer"] = {"value": "kompyuter"}   # 06.12: uzun matn — yopiq bo'lsin
        assert any("3 belgidan uzun" in e for e in fc.validate(bad))
        bad["darslar"][0]["turlar"][0]["savollar"][0]["answer"] = {"value": "2,5"}          # 22.12: kasr son — yopiq bo'lsin
        assert any("kasr son" in e for e in fc.validate(bad))
    html = c.get(f"/app/dars/{tid}").get_data(as_text=True)               # 20.12: mavzu — darslar ro'yxati
    assert f"/app/oqim/{sid}" in html and "O‘qituvchi rejimi" not in html and "Davom etmoqda" in html
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)               # matnli dars: avval material
    assert "T.01a nazariyasi" in html and "O‘qib chiqdim" in html and "Testni ochish uchun" in html and "Yechish usuli" not in html
    with app.app_context():
        read_all(demo_user("user").id, sid)
    c.post(f"/app/oqim/{sid}", data={"action": "test"})
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Dars testi" in html and "1 / 3 savol" in html and "Bilmayman" in html and "90%" in html   # 21.12: bitta tip — 3 daraja
    for _ in range(3):
        assert c.post(f"/app/oqim/{sid}", data={"action": "javob", "dk": "1"}).status_code == 302
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "0 / 3 to‘g‘ri (0%)." in html and "Darsni qayta o‘qish" in html
    # 20.12: natija — xato / to'g'ri / umumiy bo'limlari, barcha variantlar, to'g'ri javob yashil
    assert "Xato javoblar" in html and "To‘g‘ri javoblar" in html and "Umumiy" in html
    assert "ans ans-right" in html and "To‘g‘ri javob" in html and "rf: 'bad'" in html
    c.post(f"/app/oqim/{sid}", data={"action": "material"})
    with app.app_context():
        db.session.get(Subtopic, sid).video_url = "https://youtu.be/dQw4w9WgXcQ"     # endi video dars
        db.session.commit()
    r = c.get(f"/app/oqim/{sid}")
    html = r.get_data(as_text=True)
    assert "youtube-nocookie.com/embed/dQw4w9WgXcQ" in html and "js/lesson-video.js" in html and "data-video-done" in html
    assert "Videoni qayta ko‘ring" in html and "frame-src 'self' https://www.youtube-nocookie.com" in r.headers["Content-Security-Policy"]
    with app.app_context():
        read_all(demo_user("user").id, sid)
    c.post(f"/app/oqim/{sid}", data={"action": "test"})
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    # reset (1) → 2-urinish → 3-urinish; 20.12: faqat oldingi 3 ta xato savol (yoki shu turdagilar)
    assert "3-urinish" in html and "1 / 3 savol" in html and "Faqat oldingi urinishda xato" in html
    with app.app_context():
        bad = {"darslar": [{"kod": "T.01", "turlar": [_type("x")]}]}
        bad["darslar"][0]["turlar"][0]["nazariya"].append({"kind": "quiz", "data": {"type": "choice", "question": "?", "options": ["a"], "answer": 0}})
        assert any("aqliy hujum" in e for e in fc.validate(bad))
    assert c.get("/app/oqim/999999").status_code == 404




@pytest.mark.usefixtures("fresh_content")
def test_qisqa_javob_oqimda_ochiq(app, as_role):
    """Butun son yoki ≤ 3 belgili javobli bitta javobli savol oqimda ochiq beriladi; faylda esa ochiq yozilishi talab qilinadi."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        q = db.session.scalar(select(Question).where(Question.text == "T.01a-1"))
        q.data = {**q.data, "options": ["16", "8", "32", "4"]}
        q.answer = {"keys": [0]}
        db.session.commit()
        st = lf.state(uid, sid)
        st.stage, st.data = lf.TEST, {"round": 1, "qs": [q.id], "ans": [], "kind": "matn"}
        db.session.commit()
        v = lf.screen(uid, sid)
        assert v["question"]["type"] == "open" and "options" not in v["question"]
        lf.act(uid, sid, MultiDict({"action": "javob", "v": "16"}))
        assert lf.screen(uid, sid)["results"][0]["ok"]
        bad = {"darslar": [{"kod": "T.01", "turlar": [_type("x")]}]}
        s0 = bad["darslar"][0]["turlar"][0]["savollar"][1]
        s0["data"], s0["answer"] = {"options": ["16", "8", "32", "4"]}, {"keys": [0]}
        assert any("ochiq savol bo'lsin" in e for e in fc.validate(bad))
        bad["darslar"][0]["turlar"][0]["nazariya"][0]["data"]["body"] = "x" * (fc.THEORY_CHARS + 1)
        assert any("oshmasin" in e for e in fc.validate(bad))


@pytest.mark.usefixtures("fresh_content")
def test_dars_attestatsiya_savolidan_boshlanadi(app, as_role):
    """Video darsining birinchi testida birinchi savol — attestatsiya savoli; keyingi testlarda va «Takrorlash»da qayta
    so'ralmaydi."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), doc = _setup()
        for k, lesson in enumerate(doc["darslar"]):
            lesson["attestatsiya"] = {"manba": "Attestatsiya, 2026", "tur": 1, **_q(f"Att-{k}", "42", steps=2)}
        rep = fc.load(doc)
        assert rep["savollar"] == 2
        db.session.get(Subtopic, sid).video_url = "https://youtu.be/dQw4w9WgXcQ"
        db.session.commit()
        att = lf.attestation(sid)
        assert att.ptype_id is None and att.data["att"] == {"manba": "Attestatsiya, 2026", "tur": 1}
        qs = _test(uid, sid, wrong_at=0)
        assert qs[0].id == att.id
        lf.act(uid, sid, MultiDict({"action": "material"}))
        assert att.id not in [q.id for q in _test(uid, sid)]
        assert lf.screen(uid, sid)["passed"]
        lf.restart(uid, sid)
        assert lf.screen(uid, sid)["stage"] == "material"
        assert att.id not in [q.id for q in _test(uid, sid)]
        assert sid in progress.skipped(db.session.get(UserTopicProgress, (uid, tid)))


@pytest.mark.usefixtures("fresh_content")
def test_dars_testi_kamida_3_va_takrorlash(app, as_role):
    """08.12: dars testi kamida 3 savol (qo'shimchasi attestatsiya savoli turidan); «Takrorlash» — dars boshidan,
    natijalar tozalanadi, testda boshqa savollar; test natijasidan to'g'ridan-to'g'ri darsga."""
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), doc = _setup()
        doc["darslar"][0]["attestatsiya"] = {"manba": "Attestatsiya, 2026", "tur": 1, **_q("Att-0", "42", steps=2)}
        fc.load(doc)
        types = lf.types_of(sid)
        _test(uid, sid)                                                    # dars testi to'g'ri — dars o'tilgan
        assert lf.progress(uid, [sid])[sid]["done"]
        spec = tb.build(uid, "lesson", subtopic_id=sid)
        got = [db.session.get(Question, p.question_id).ptype_id for p in spec.parts[0]]
        assert len(got) == 3 and got.count(types[1].id) == 2               # 2 tur + attestatsiya turidan qo'shimcha
        a = at.create(uid, spec)
        first = {p.question_id for p in spec.parts[0]}
        at.save_answers(a, [{"pos": p, "v": None, "dk": 1, "at": 1} for p in at.active_positions(a)])
        at.finish(a)
        from app.views.test import _lesson_url
        with app.test_request_context():
            assert _lesson_url(a) == f"/app/oqim/{sid}"                   # yiqildi — shu dars oqimiga
        lf.restart(uid, sid)
        assert db.session.scalar(select(func.count()).select_from(at.TestAttempt)
                                 .where(at.TestAttempt.user_id == uid, at.TestAttempt.subtopic_id == sid,
                                        at.TestAttempt.kind == "lesson")) == 0   # dars oqimi testlari natijalarda qoladi
        assert sid not in progress.skipped(db.session.get(UserTopicProgress, (uid, tid)))
        st = lf.state(uid, sid)
        assert st.stage == lf.MATERIAL and not st.done and st.data == {"round": 1}
        st.done = True
        db.session.commit()
        again = {p.question_id for p in tb.build(uid, "lesson", subtopic_id=sid).parts[0]}
        assert not again & first                                           # test savollari boshqa
        st.done = True
        db.session.commit()
    html = c.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert 'name="action" value="qayta"' in html and "data-confirm" in html   # «Takrorlash» — POST forma
    assert c.post(f"/app/oqim/{sid}", data={"action": "qayta"}).status_code == 302
    with app.app_context():
        assert lf.state(uid, sid).done is False


def test_dars_testi_zaxira_tugasa_ham_tuziladi(app, as_role):
    """08.12: dars ko'p marta qayta o'zlashtirilsa ham test 3 savoldan kam bo'lmaydi — yangi savol tugasa, eng uzoq vaqt
    oldin ko'rilgan savollar beriladi (ketma-ket ikki testda bir xil to'plam emas)."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), doc = _setup()
        fc.load(doc)
        prev = set()
        for _ in range(6):
            st = lf.state(uid, sid)
            st.done = True
            db.session.commit()
            spec = tb.build(uid, "lesson", subtopic_id=sid)
            ids = {p.question_id for p in spec.parts[0]}
            assert len(ids) == 3 and ids != prev
            a = at.create(uid, spec)
            at.save_answers(a, [{"pos": p, "v": None, "dk": 1, "at": 1} for p in at.active_positions(a)])
            at.finish(a)
            prev = ids


def test_1_1_kontenti_tekshiriladi(app):
    """app/content/oqim/1.1.json — katalog darslari bilan (test bazasida kodlar yaratiladi)."""
    doc = fc.read("1.1")
    with app.app_context():
        missing = [d["kod"] for d in doc["darslar"]
                   if not db.session.scalar(select(Subtopic.id).where(Subtopic.code == d["kod"]))]
        errs = [e for e in fc.validate(doc) if "katalogda yo'q" not in e]
        assert errs == [] and len(missing) <= len(doc["darslar"])
    for d in doc["darslar"]:
        assert d["attestatsiya"]["manba"]                                 # 08.12: har dars attestatsiya savolidan
        for t in d["turlar"]:
            assert len(t["savollar"]) >= fc.MIN_QUESTIONS and t["tur"] in fc.KINDS   # 21.12: tip — kamida 3


@pytest.mark.usefixtures("fresh_content")
def test_dars_testida_generator_savoli_ikki_marta_chiqmaydi(app, as_role):
    """09.12 (to'liq tekshiruv): bankdagi savol tugab, generator yangi savol tuzsa — u bankka tushadi va o'quvchi uni hali
    ko'rmagan; keyingi o'rinda bankdan yana o'zi tanlanib, bitta testda ikki marta chiqardi (testni yakunlash
    error_items upsert'ida CardinalityViolation bilan yiqilardi)."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid,), _doc = _setup(codes=("T.01",))
        doc = {"darslar": [{"kod": "T.01", "turlar": [{**_type("T.01g", n=1), "generator": "hex_dec_open"}]}]}
        fc.load(doc)
        for _ in range(3):
            st = lf.state(uid, sid)
            st.done = True                                                 # dars o'qildi (yiqilgan test uni boshiga qaytaradi)
            db.session.commit()
            spec = tb.build(uid, "lesson", subtopic_id=sid)
            ids = [p.question_id for p in spec.parts[0]]
            assert len(ids) == 3 and len(set(ids)) == 3
            a = at.create(uid, spec)
            at.finish(a)                                                   # javobsiz — hammasi xato, yiqilmaydi
            db.session.commit()




@pytest.mark.usefixtures("fresh_content")
def test_tur_savoli_tugasa_ai_zahirasi_va_yangi_savol_sorovi(app, as_role, monkeypatch):
    """09.12 (talab 2026-11-24): oqim darsi turida yangi savol tugasa — testga shu turning AI zahirasidagi savoli
    (ekspertizada, «tayyor») tushadi va AI dan yangi savollar so'raladi (fon vazifasi ai_tur_savol). Javob ekspert
    navbatiga shu tur bilan yoziladi; tasdiqlansa bankka, rad etilsa o'quvchi natijasidan chiqariladi."""
    from app.models import Job
    from app.services import ai_drafts, jobs, seen
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid,), _doc = _setup(codes=("T.01",))
        pt_a, pt_b = db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == sid).order_by(ProblemType.position)).all()
        seen.mark(uid, list(db.session.scalars(select(Question.id).where(Question.ptype_id == pt_a.id))))   # A turi tugagan
        ai = Question(subtopic_id=sid, ptype_id=pt_a.id, type="single", difficulty="easy", text="AI savoli?",
                      data={"options": ["a", "b", "c", "d"], "ai_check": {"id": 1, "verdict": "tayyor"}}, answer={"keys": [0]},
                      source="ai", status="review", sig="ai:1")
        db.session.add(ai)
        st = lf.state(uid, sid)
        st.done = True
        db.session.commit()
        spec = tb.build(uid, "lesson", subtopic_id=sid)
        ids = [p.question_id for p in spec.parts[0]]
        assert ai.id in ids and len(set(ids)) == len(ids) == 3
        assert db.session.scalar(select(Job).where(Job.key == f"ai_tur:{pt_a.id}")) is not None        # yangisi so'raldi
        assert db.session.scalar(select(Job).where(Job.key == f"ai_tur:{pt_b.id}")) is None            # B da savol yetarli
        db.session.rollback()

        # Fon vazifasi: AI xizmati javobi shu turga, ekspert navbatiga yoziladi
        def post(path, body, timeout):
            assert path == "/v1/tur-savollari" and body["tur"] == pt_a.title and body["namunalar"]
            q = {"type": "open", "difficulty": "medium", "text": "Yangi tur savoli: 2 + 3 = ?", "data": {}, "answer": {"value": "5"}}
            return {"savollar": [{"id": 77, "question": q, "verdict": "tayyor", "check_answer": "5", "check_target": "m"},
                                 {"id": 78, "question": dict(q), "verdict": "tayyor"}]}          # takror — olinmaydi
        monkeypatch.setattr(ai_drafts, "_post", post)
        assert ai_drafts.request_type_questions(pt_a.id) == {"added": 1, "similar": 1, "bad": 0}
        row = db.session.scalar(select(Question).where(Question.sig == "ai:77"))
        assert (row.ptype_id, row.status, row.source, row.data["ai_check"]["verdict"]) == (pt_a.id, "review", "ai", "tayyor")
        assert "ai_tur_savol" in jobs.load_tasks()


@pytest.mark.usefixtures("fresh_content")
def test_tur_nazariyasi_dars_matniga(app, as_role):
    """20.12: types_to_blocks — har tur bir marta; tur nomi sarlavha, eski sarlavha matn boshida; mashq va qoralama
    o'tmaydi; mavjud bloklar oxiriga; ekspert dars sahifasida tahrirlanadi."""
    from app.models import ContentBlock, ProblemType
    with app.app_context():
        tid, (sid, sid2), doc = _setup()
        rows = db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == sid).order_by(ContentBlock.position)).all()
        assert [(b.kind, b.position, b.data["tur"]) for b in rows] == [("text", 0, rows[0].data["tur"]), ("text", 1, rows[1].data["tur"])]
        assert ce.types_to_blocks() == {"darslar": 0, "turlar": 0, "bloklar": 0}            # qayta — hech narsa
        doc["darslar"][0]["turlar"].append({**_type("T.01c"), "nazariya": [
            {"kind": "table", "data": {"head": ["a"], "rows": [["1"]]}},
            {"kind": "text", "data": {"title": "", "body": "Faqat matn"}},
            {"kind": "quiz", "data": {"type": "choice", "question": "?", "options": ["a", "b"], "answer": 0}},
            {"kind": "sandbox", "data": {"lang": "python", "code": "print(1)", "title": "Sinab ko'ring"}}]})
        fc.load(doc)
        pt = db.session.scalar(select(ProblemType).where(ProblemType.title == "T.01c"))
        r = ce.types_to_blocks([sid])
        db.session.commit()
        assert r == {"darslar": 1, "turlar": 1, "bloklar": 3}
        new = db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == sid, ContentBlock.position > 1)
                                 .order_by(ContentBlock.position)).all()
        assert [b.kind for b in new] == ["table", "text", "sandbox"] and all(b.data["tur"] == pt.id for b in new)
        assert (new[1].data["title"], new[1].data["body"]) == ("T.01c", "Faqat matn")
        draft = ProblemType(subtopic_id=sid2, title="Qoralama", kind="bilim", is_draft=True,
                            theory=[{"kind": "text", "data": {"title": "x", "body": "y"}}], methods=[])
        db.session.add(draft)
        db.session.commit()
        assert ce.types_to_blocks()["turlar"] == 0
        sandbox_id = new[2].id
    e = as_role("expert")
    html = e.get(f"/ekspert/dars/{sid}").get_data(as_text=True)
    assert "Kod muhiti" in html and "print(1)" in html and "js/sandbox.js" in html
    r = e.post(f"/ekspert/blok/{sandbox_id}", data={"action": "save", "title": "Sinab ko'ring", "lang": "php", "code": "x"},
               headers={"Accept": "application/json"})
    assert r.status_code == 422
    assert e.post(f"/ekspert/blok/{sandbox_id}", data={"action": "save", "title": "S", "lang": "sql", "code": "SELECT 1;",
                                                       "izoh": "Bajaring"}, headers={"Accept": "application/json"}).json["ok"]
    with app.app_context():
        b = db.session.get(ContentBlock, sandbox_id)
        assert b.data["lang"] == "sql" and b.data["code"] == "SELECT 1;" and b.data["izoh"] == "Bajaring" and b.data["tur"] == pt.id


@pytest.mark.usefixtures("fresh_content")
def test_yopiq_dars_manzil_orqali_ochilmaydi(app, as_role):
    """22.12: ro'yxatdagi «Oldingi dars o'tilgach ochiladi» manzilni qo'lda yozganda ham amal qiladi (GET va POST);
    boshlangan va o'tilgan darslar ochiq qoladi."""
    with app.app_context():
        tid, (s1, s2, s3), _ = _setup(("T.01", "T.02", "T.03"))
        uid = demo_user("user").id
    c = as_role("user")

    def opened(sid):
        return c.get(f"/app/oqim/{sid}").status_code == 200

    def started(sid):
        with app.app_context():
            return db.session.get(LessonState, (uid, sid)) is not None

    r = c.get(f"/app/oqim/{s2}")
    assert r.status_code == 302 and r.location == f"/app/dars/{tid}#k{s2}"
    assert "Bu dars hali yopiq" in c.get(f"/app/dars/{tid}").get_data(as_text=True)
    for action in ("test", "qayta", "javob"):
        assert c.post(f"/app/oqim/{s2}", data={"action": action}).location == f"/app/dars/{tid}#k{s2}"
    assert not started(s2)                                                  # yopiq dars holati yaratilmaydi
    assert opened(s1)
    with app.app_context():
        _test(uid, s1)
    assert opened(s2) and not opened(s3)                                    # birinchisi o'tildi — faqat keyingisi ochildi
    c.post(f"/app/oqim/{s1}", data={"action": "qayta"})                     # oldingisi takrorlansa ham boshlangani ochiq
    assert opened(s1) and opened(s2) and not opened(s3)


@pytest.mark.usefixtures("fresh_content")
def test_darsdan_ortga_kelgan_joyga(app, as_role):
    """22.12 («tuzatish 22122026»): darsdan ortga va «Testdan chiqish» — darsga kirilgan ro'yxatga: o'quv rejadan (bosh
    sahifadan) kirilgan bo'lsa o'quv rejaga, mavzu darslaridan kirilgan bo'lsa o'sha sahifaga."""
    with app.app_context():
        tid, (s1, _), _ = _setup()
    c = as_role("user")
    plan, topic = f"/app/reja#m{tid}", f"/app/dars/{tid}#k{s1}"

    def back():
        return c.get(f"/app/oqim/{s1}").get_data(as_text=True)

    html = c.get("/app/reja").get_data(as_text=True)
    assert f'id="m{tid}"' in html
    html = back()
    assert f'href="{plan}" aria-label="O‘quv reja"' in html and f'href="{topic}"' not in html
    with app.app_context():
        read_all(demo_user("user").id, s1)
    c.post(f"/app/oqim/{s1}", data={"action": "test"})
    assert c.post(f"/app/oqim/{s1}", data={"action": "chiqish"}).location == plan
    c.get(f"/app/dars/{tid}")
    assert f'href="{topic}" aria-label="Darslar"' in back()
    c.get("/app/")
    assert f'href="{plan}"' in back()


def test_materiallarga_bolish():
    """22.12: sarlavhali matn yangi material; jadval va eslatma oldingisiga; eslatmadan keyingisi alohida; takror blok tashlanadi;
    bitta material chiqsa — har sarlavhali blok alohida."""
    def b(i, kind, title="", **d):
        return {"id": i, "kind": kind, "data": {"title": title, **d}}

    def ids(*blocks):
        return [[x["id"] for x in p["blocks"]] for p in lf.parts_of(list(blocks))]

    assert ids() == []
    assert ids(b(1, "text", "A"), b(2, "table", "J", rows=[["1"]]), b(3, "text"), b(4, "text", "B"), b(5, "callout", "Diqqat"),
               b(6, "sandbox", "Sinab ko‘ring"), b(7, "table", "J", rows=[["1"]], tur=4)) == [[1, 2, 3], [4, 5], [6]]
    assert ids(b(1, "table", "A"), b(2, "table", "B"), b(3, "callout", "Diqqat")) == [[1], [2, 3]]
    assert ids(b(1, "text", "A"), b(2, "callout", "Diqqat")) == [[1], [2]]
    assert ids(b(1, "text", body="x"), b(2, "text", body="y")) == [[1, 2]]


@pytest.mark.usefixtures("fresh_content")
def test_material_oqildi_va_test_ochiladi(app, as_role):
    """22.12: dars sahifasi — material kartalari, «O'qib chiqdim» va yon panel; hammasi o'qilmaguncha test ochilmaydi."""
    c = as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        v = lf.screen(uid, sid)
        a, b = v["parts"]
        assert v["read"] == [] and v["no"] == 1 and v["diag"] is None and v["info"] == {"n": 6, "minutes": 6, "pass": 90}
    url = f"/app/oqim/{sid}"
    html = c.get(url).get_data(as_text=True)
    assert "1-dars" in html and "1-material" in html and "2-material" in html and ">0/2<" in html and "Joriy dars" in html
    assert "6 ta" in html and "6 daqiqa" in html and "data-read-test disabled" in html and "js/lesson-read.js" in html
    c.post(url, data={"action": "test"})                                      # o'qilmagan — server ham ochmaydi
    assert ">0/2<" in c.get(url).get_data(as_text=True)
    r = c.post(url, data={"action": "oqildi", "part": a}, headers=JSON)
    assert r.json == {"ok": True, "read": 1, "total": 2, "next": b}
    assert c.post(url, data={"action": "oqildi", "part": a}, headers=JSON).json["read"] == 1      # ikki marta — bitta
    assert c.post(url, data={"action": "oqildi", "part": 10 ** 9}, headers=JSON).json["read"] == 1  # begona material
    c.post(url, data={"action": "test"})
    assert ">1/2<" in c.get(url).get_data(as_text=True)
    r = c.post(url, data={"action": "oqildi", "part": b})                      # JS'siz — sahifaga qaytadi
    assert r.status_code == 302 and r.location.endswith("#test")
    html = c.get(url).get_data(as_text=True)
    assert ">2/2<" in html and "data-read-test>" in html
    c.post(url, data={"action": "test"})
    assert "1 / 6 savol" in c.get(url).get_data(as_text=True)
    with app.app_context():                                                    # yiqilsa — materiallar qayta o'qiladi
        while lf.screen(uid, sid)["stage"] == "test":
            _answer(uid, sid, right=False)
        lf.act(uid, sid, MultiDict({"action": "material"}))
        v = lf.screen(uid, sid)
        assert v["read"] == [] and v["info"]["n"] == 6 and v["round"] == 1
        db.session.get(Subtopic, sid).video_url = "https://youtu.be/dQw4w9WgXcQ"      # video — birinchi material
        db.session.commit()
        v = lf.screen(uid, sid)
        assert v["parts"] == [0, a, b] and v["info"]["pass"] == 100


@pytest.mark.usefixtures("fresh_content")
@pytest.mark.parametrize("level, pct, name", [(0, 0, "Past daraja"), (2, 67, "O‘rta daraja"), (3, 100, "Yuqori daraja")])
def test_dars_sahifasida_diagnostika_darajasi(app, as_role, monkeypatch, level, pct, name):
    c = as_role("user")
    with app.app_context():
        tid, (sid, _s2), _doc = _setup()
    monkeypatch.setattr(at, "finished", lambda uid, kind=None, limit=None: [object()] if kind == "diagnostic" else [])
    monkeypatch.setattr(at, "diagnostic_levels", lambda a: {tid: {"level": level}})
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert name in html and f">{pct}%</b>" in html

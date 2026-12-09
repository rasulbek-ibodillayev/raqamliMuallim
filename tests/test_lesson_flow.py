"""Dars oqimi masala turlari bo'yicha (dars rejasi 06.12): kirish → nazariya → usul → yarim yechilgan → to'liq masala;
dars testi har turdan bittadan, < 70% — dars qaytadan; mavzu testida xato qilingan darslargina qayta."""
import pytest
from sqlalchemy import func, select
from werkzeug.datastructures import MultiDict

from app.cli import demo_user
from app.extensions import db
from app.models import Course, LessonState, ProblemType, Question, Section, Subtopic, Topic, UserTopicProgress
from app.services import attempts as at
from app.services import flow_content as fc
from app.services import lesson_flow as lf
from app.services import progress
from app.services import test_builder as tb


def _q(text, value, steps=2, qtype="open"):
    q = {"type": qtype, "difficulty": "easy", "text": text, "qadamlar": [f"{text} — {k + 1}-qadam" for k in range(steps)]}
    if qtype == "open":
        q["answer"] = {"value": value}
    else:
        q["data"], q["answer"] = {"options": ["to‘g‘ri", "xato"]}, {"keys": [0]}
    return q


def _type(name, n=5):
    return {"nom": name, "nazariya": [{"kind": "text", "data": {"title": f"{name} nazariyasi", "body": "Matn"}}],
            "usullar": [{"nom": "Birinchi usul", "qadamlar": ["a", "b"]}, {"nom": "Ikkinchi usul", "qadamlar": ["c"]}],
            "savollar": [_q(f"{name}-{i}", f"j{i}", qtype="open" if i % 2 == 0 else "single") for i in range(n)]}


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
    return t.id, [db.session.scalar(select(Subtopic.id).where(Subtopic.code == c)) for c in codes], doc


def _answer(uid, sid, right=True, dk=False):
    lf.screen(uid, sid)                          # sahifa ochiladi — savol shu yerda tanlanadi
    st = lf.state(uid, sid)
    q = db.session.get(Question, st.data["q"])
    if dk:
        form = MultiDict({"action": "javob", "dk": "1"})
    elif q.type == "single":
        form = MultiDict({"action": "javob", "v": str(q.answer["keys"][0] if right else 1)})
    else:
        form = MultiDict({"action": "javob", "v": q.answer["value"] if right else "xato"})
    lf.act(uid, sid, form)
    return q


def _go(uid, sid):
    lf.act(uid, sid, MultiDict({"action": "davom"}))


@pytest.mark.usefixtures("fresh_content")
def test_oqim_bosqichlari(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _sid2), _doc = _setup()
        v = lf.screen(uid, sid)
        assert v["stage"] == 0 and v["question"]["type"] == "open"          # kirish — ochiq savol afzal
        _answer(uid, sid, right=True)                                      # 1-tur: bilgan — o'tkazib yuboriladi
        v = lf.screen(uid, sid)
        assert v["fb"]["ok"] and v["fb"]["reveal"]
        _go(uid, sid)
        v = lf.screen(uid, sid)
        assert v["pos"] == 1 and v["stage"] == 0 and v["known"] == [0]
        entry = _answer(uid, sid, dk=True)                                 # 2-tur: «Bilmayman» — o'rgatiladi
        v = lf.screen(uid, sid)
        assert v["fb"]["dk"] and not v["fb"]["reveal"]                    # yechim 2-bosqichda ko'rsatiladi
        _go(uid, sid)
        assert lf.screen(uid, sid)["theory"][0]["data"]["title"].endswith("nazariyasi")
        _go(uid, sid)
        v = lf.screen(uid, sid)
        assert len(v["methods"]) == 2 and v["entry"]["question"]["id"] == entry.id and v["entry"]["steps"]
        _go(uid, sid)
        v = lf.screen(uid, sid)
        assert v["stage"] == 3 and len(v["question"]["steps"]) == 1       # yarim yechilgan: 2 qadamdan 1 tasi
        half = _answer(uid, sid, right=False)                              # xato — yechim va yangi yarim masala
        assert lf.screen(uid, sid)["fb"]["reveal"]
        _go(uid, sid)
        v = lf.screen(uid, sid)
        assert v["stage"] == 3 and v["question"]["id"] not in (half.id, entry.id)
        _answer(uid, sid, right=True)
        _go(uid, sid)
        assert lf.screen(uid, sid)["stage"] == 4
        _answer(uid, sid, right=False)                                     # to'liq masalada xato — nazariyaga
        _go(uid, sid)
        assert lf.screen(uid, sid)["stage"] == 1
        _go(uid, sid), _go(uid, sid)
        _answer(uid, sid, right=True), _go(uid, sid)                       # yarim — to'g'ri
        _answer(uid, sid, right=True), _go(uid, sid)                       # to'liq — to'g'ri
        assert lf.screen(uid, sid)["done"]
        shown = [q.id for q in db.session.scalars(select(Question).where(Question.ptype_id.is_not(None)))]
        assert len(set(shown)) == len(shown)


@pytest.mark.usefixtures("fresh_content")
def test_dars_va_mavzu_testi_turlar_boyicha(app, as_role):
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), _doc = _setup()
        with pytest.raises(tb.Unavailable):                                 # turlar tugamaguncha test yo'q
            tb.build(uid, "lesson", subtopic_id=sid)
        st = lf.state(uid, sid)
        st.done = True
        db.session.commit()
        spec = tb.build(uid, "lesson", subtopic_id=sid)
        types = {db.session.get(Question, p.question_id).ptype_id for p in spec.parts[0]}
        assert len(spec.parts[0]) == 3 and len(types) == 2                 # har turdan bittadan + kamida 3 (08.12)
        a = at.create(uid, spec)
        at.save_answers(a, [{"pos": p, "v": None, "dk": 1, "at": 1} for p in at.active_positions(a)])
        at.finish(a)                                                       # < 70% — dars qaytadan
        st = db.session.get(LessonState, (uid, sid))
        assert (st.done, st.type_pos, st.stage) == (False, 0, 0)

        # Mavzu testi: ikki darsning har turidan bittadan; xato qilingan dars — qayta
        spec = tb.build(uid, "topic", topic_id=tid)
        assert len(spec.parts[0]) == 4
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
        assert progress.redo(row) == {sid}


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
    html = c.get(f"/app/dars/{tid}").get_data(as_text=True)
    assert "Masala turlari bo‘yicha dars" in html and f"/app/oqim/{sid}" in html
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "Kirish savoli" in html and "Bilmayman" in html
    r = c.post(f"/app/oqim/{sid}", data={"action": "javob", "dk": "1"})
    assert r.status_code == 302
    assert "Hechqisi yo‘q" in c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    c.post(f"/app/oqim/{sid}", data={"action": "davom"})                  # nazariya — o'qituvchi rejimi va «Aqliy hujum»
    html = c.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "data-teacher" in html and "data-tm-choose" in html and 'data-tm-id="t' in html and "O‘qituvchi rejimi" in html
    with app.app_context():
        from app.services import ai_tutor
        pt = lf.types_of(sid)[0]
        pt.theory = pt.theory + [{"kind": "table", "data": {"head": ["a"], "rows": [["b"]]}}]
        db.session.commit()
        found = ai_tutor.find_block(f"t{pt.id}-{len(pt.theory) - 1}")
        assert found and found[0].kind == "table" and found[1].id == sid
        assert ai_tutor.find_block(f"t{pt.id}-0") is None                  # matn bloki — «Tushunmadim» faqat vizual blokda
        bad = {"darslar": [{"kod": "T.01", "turlar": [_type("x")]}]}
        bad["darslar"][0]["turlar"][0]["nazariya"].append({"kind": "quiz", "data": {"type": "choice", "question": "?", "options": ["a"], "answer": 0}})
        assert any("aqliy hujum" in e for e in fc.validate(bad))
    assert c.get("/app/oqim/999999").status_code == 404


@pytest.mark.usefixtures("fresh_content")
def test_bilim_turi_qisqa_oqim(app, as_role):
    """Bilim turi: kirish → eslatma (nazariya, usul va kirish savoli yechimi bitta sahifada) → 2 ta to'g'ri javob."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), doc = _setup()
        for t in doc["darslar"][0]["turlar"]:
            t["tur"] = "bilim"
        fc.load(doc)
        _answer(uid, sid, dk=True)
        _go(uid, sid)
        v = lf.screen(uid, sid)
        assert v["stage"] == 1 and v["type"]["kind"] == "bilim" and v["theory"] and v["methods"] and v["entry"]["steps"]
        _go(uid, sid)                                                      # eslatmadan — to'g'ridan mashqqa
        assert lf.screen(uid, sid)["stage"] == 4
        _answer(uid, sid, right=False), _go(uid, sid)                      # xato — 4 da qoladi
        v = lf.screen(uid, sid)
        assert (v["stage"], v["ok_n"], v["need"]) == (4, 0, 2)
        _answer(uid, sid, right=True), _go(uid, sid)
        assert lf.screen(uid, sid)["ok_n"] == 1
        _answer(uid, sid, right=True)
        v = lf.screen(uid, sid)
        assert v["pos"] == 1 and v["fb"]["ok"] and not v["fb"]["known"]   # 2 ta to'g'ri — keyingi tur


@pytest.mark.usefixtures("fresh_content")
def test_qisqa_javob_oqimda_ochiq(app, as_role):
    """Son yoki ≤ 3 belgili javobli bitta javobli savol oqimda ochiq beriladi; faylda esa ochiq yozilishi talab qilinadi."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        _tid, (sid, _s2), _doc = _setup()
        q = db.session.scalar(select(Question).where(Question.text == "T.01a-1"))
        q.data = {**q.data, "options": ["16", "8", "32", "4"]}
        q.answer = {"keys": [0]}
        db.session.commit()
        st = lf.state(uid, sid)
        st.data = {"q": q.id}
        db.session.commit()
        v = lf.screen(uid, sid)
        assert v["question"]["type"] == "open" and "options" not in v["question"]
        lf.act(uid, sid, MultiDict({"action": "javob", "v": "16"}))
        assert lf.screen(uid, sid)["fb"]["ok"]
        bad = {"darslar": [{"kod": "T.01", "turlar": [_type("x")]}]}
        s0 = bad["darslar"][0]["turlar"][0]["savollar"][1]
        s0["data"], s0["answer"] = {"options": ["16", "8", "32", "4"]}, {"keys": [0]}
        assert any("ochiq savol bo'lsin" in e for e in fc.validate(bad))
        bad["darslar"][0]["turlar"][0]["nazariya"][0]["data"]["body"] = "x" * (fc.THEORY_CHARS + 1)
        assert any("oshmasin" in e for e in fc.validate(bad))


@pytest.mark.usefixtures("fresh_content")
def test_dars_attestatsiya_savolidan_boshlanadi(app, as_role):
    """08.12: dars boshida attestatsiya savoli. To'g'ri — dars o'tilgan, keyingisi ochiladi; xato — turlar nazariyadan,
    savol o'z turining usul bosqichida yechimi bilan; dars qaytadan o'tilsa qayta so'ralmaydi."""
    as_role("user")
    with app.app_context():
        uid = demo_user("user").id
        tid, (sid, sid2), doc = _setup()
        for k, lesson in enumerate(doc["darslar"]):
            lesson["attestatsiya"] = {"manba": "Attestatsiya, 2026", "tur": 1, **_q(f"Att-{k}", "42", steps=2)}
        rep = fc.load(doc)
        assert rep["savollar"] == 2
        att = lf.attestation(sid)
        assert att.ptype_id is None and att.data["att"] == {"manba": "Attestatsiya, 2026", "tur": 1}

        # 1-dars: to'g'ri — dars o'tilgan
        v = lf.screen(uid, sid)
        assert v["att"]["manba"] == "Attestatsiya, 2026" and v["question"]["id"] == att.id
        _answer(uid, sid, right=True)
        v = lf.screen(uid, sid)
        assert v["done"] and v["skipped"] and v["next"] == sid2 and v["next_flow"] and v["fb"]["known"]
        assert sid in progress.skipped(db.session.get(UserTopicProgress, (uid, tid)))

        # 2-dars: xato — 1-tur nazariyadan (kirish savolisiz), attestatsiya savoli 2-turning usulida
        att2 = lf.attestation(sid2)
        _answer(uid, sid2, right=False)
        v = lf.screen(uid, sid2)
        assert not v["fb"]["reveal"]
        _go(uid, sid2)
        v = lf.screen(uid, sid2)
        assert (v["pos"], v["stage"]) == (0, 1) and "att" not in v
        _go(uid, sid2)
        assert "entry" not in lf.screen(uid, sid2)                         # savol 2-turga tegishli — 1-turda yo'q
        _go(uid, sid2)
        assert lf.screen(uid, sid2)["stage"] == 3
        _answer(uid, sid2, right=True), _go(uid, sid2)
        _answer(uid, sid2, right=True), _go(uid, sid2)
        v = lf.screen(uid, sid2)
        assert (v["pos"], v["stage"]) == (1, 1)                            # 2-tur ham nazariyadan
        _go(uid, sid2)
        assert lf.screen(uid, sid2)["entry"]["question"]["id"] == att2.id  # attestatsiya savoli o'z turida
        lf.reset(uid, sid2)
        db.session.commit()
        v = lf.screen(uid, sid2)
        assert (v["pos"], v["stage"]) == (0, 1) and "att" not in v         # qayta — savolsiz, nazariyadan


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
        _answer(uid, sid, right=True)                                      # attestatsiya savoli — dars o'tilgan
        assert lf.progress(uid, [sid])[sid]["skipped"]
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
                                 .where(at.TestAttempt.user_id == uid, at.TestAttempt.subtopic_id == sid)) == 0
        assert sid not in progress.skipped(db.session.get(UserTopicProgress, (uid, tid)))
        v = lf.screen(uid, sid)
        assert (v["pos"], v["stage"], v["done"]) == (0, 1, False) and "att" not in v
        st = lf.state(uid, sid)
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
            assert len(t["savollar"]) >= 6 and t["tur"] in fc.KINDS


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
def test_server_ovozi_dars_oqimi_matnini_taniydi(app):
    """09.12: dars oqimida kontent content_blocks da emas — server ovozi (tts.corpus) tur nazariyasi, usullar va oqim
    savollari matnini ham tanishi kerak, aks holda o'qituvchi rejimida Azure ovozi hech qachon yaratilmasdi."""
    from app.services import tts
    with app.app_context():
        tid, _sids, _doc = _setup()
        words = tts.corpus(tid)
        assert {"nazariyasi", "birinchi", "ikkinchi", "usul"} <= words                  # tur nazariyasi va usullar nomi
        assert tts._words("T.01a nazariyasi. Shu savolning yechimi. Javob: B") <= words  # eslatma sarlavhalari va harflar
        assert not tts._words("Bugun ob-havo juda yaxshi") <= words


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

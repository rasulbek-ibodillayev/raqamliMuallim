"""Dars oqimi masala turlari bo'yicha (dars rejasi 06.12, foydalanuvchi qoidasi).

Dars attestatsiya savolidan boshlanadi (08.12, foydalanuvchi qoidasi): darsda «att» savoli bo'lsa (kontentda
`attestatsiya`, sig «oqim:<dars>:att») — dars boshida shu beriladi. To'g'ri — dars o'tilgan (progress «dars:<id>»,
keyingi dars ochiladi); xato yoki «Bilmayman» — dars tushuntiriladi: turlar kirish savolisiz, nazariyadan boshlanadi,
attestatsiya savoli o'z turining usul bosqichida yechimi bilan ko'rsatiladi. Dars qaytadan o'tilsa (reset) qayta so'ralmaydi.

Har masala turi uchun (attestatsiya savoli bo'lmagan darsda):
  0 — kirish savoli (attestatsiyaga o'xshash, imkon qadar ochiq). To'g'ri — tur o'tkazib yuboriladi (bilgan);
      xato yoki «Bilmayman» — tur o'rgatiladi.
  1 — qisqa nazariya.
  2 — kirish savolining yechish usuli (bir nechta bo'lsa — tanlab ko'rish) va shu savolning yechimi.
  3 — yarim yechilgan masala: yechimning boshi ko'rsatiladi, o'quvchi davom ettirib javob kiritadi. Xato yoki
      «Bilmayman» — to'liq yechim ko'rsatiladi va yangi yarim yechilgan masala (yana 3). To'g'ri — 4.
  4 — shu turdagi to'liq masala. To'g'ri — keyingi tur; xato — yechim ko'rsatiladi va 1-bosqichga qaytadi.
Bilim turi (ta'rif, fakt; ProblemType.kind = "bilim") — qisqa: 0 → 1 (eslatma: nazariya, usullar va kirish savoli
yechimi bitta sahifada) → 4 (jami BILIM_OK ta to'g'ri javob; xato — yechim ko'rsatiladi, 4 da qoladi).
Son yoki ≤ 3 belgili javobli bitta javobli savol oqimda ham ochiq beriladi (typed_answer, testlar kabi).
Turlar tugagach — dars testi (har turdan bittadan, test_builder._lesson); < 70% — dars qaytadan (reset).
Savol takrorlanmaydi: ko'rsatilgan savol «berilgan» bo'ladi (seen), testlarga ham qayta tushmaydi; tur savollari
tugasa — turning generatori, u ham bo'lmasa avval ko'rilganlardan (oqim to'xtab qolmasin).
Javobdan keyin natija ekrani (fb) — «Davom etish» bilan keyingi bosqichga o'tiladi.
"""
import random

from sqlalchemy import func, select

from ..extensions import db
from ..models import LessonState, ProblemType, Question
from . import generator, media, scoring, seen, typed_answer

ASK = (0, 3, 4)                    # savol beriladigan bosqichlar
FLOW_TYPES = ("single", "multiple", "open")
LETTERS = "ABCDEFGH"
BILIM_OK = 2                       # bilim turida mashq: shuncha to'g'ri javob


def types_of(subtopic_id: int) -> list[ProblemType]:
    return list(db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == subtopic_id, ProblemType.is_draft.is_(False))
                                   .order_by(ProblemType.position, ProblemType.id)))


def with_flow(subtopic_ids) -> set[int]:
    """Masala turlari bor darslar (yangi oqim bilan o'tiladi)."""
    ids = list(subtopic_ids)
    if not ids:
        return set()
    return set(db.session.scalars(select(ProblemType.subtopic_id).where(ProblemType.subtopic_id.in_(ids), ProblemType.is_draft.is_(False)).distinct()))


def state(user_id: int, subtopic_id: int, create: bool = True) -> LessonState | None:
    st = db.session.get(LessonState, (user_id, subtopic_id))
    if st is None and create:
        st = LessonState(user_id=user_id, subtopic_id=subtopic_id, type_pos=0, stage=0, done=False, data={})
        db.session.add(st)
        db.session.flush()
    return st


def attestation(subtopic_id: int) -> Question | None:
    """Darsning attestatsiya savoli (dars boshida beriladi). data.att = {"manba", "tur"}."""
    return db.session.scalar(select(Question).where(Question.subtopic_id == subtopic_id, Question.sig.like("oqim:%:att"),
                                                    Question.status == "approved").limit(1))


def _taught(att: Question) -> dict:
    """Attestatsiya savoliga xato javob: dars tushuntiriladi — turlar nazariyadan, savol o'z turida «kirish» bo'ladi."""
    tur = ((att.data or {}).get("att") or {}).get("tur", 0)
    return {"att": "no", "att_q": att.id, "att_tur": tur}


def _start_type(st: LessonState) -> None:
    """Joriy turning boshlanishi: dars tushuntirilayotgan bo'lsa — kirish savolisiz nazariyadan."""
    if st.data.get("att") == "no":
        st.stage = 1
        if st.data.get("att_tur") == st.type_pos:
            st.data = {**st.data, "entry": st.data.get("att_q")}
    else:
        st.stage = 0


def reset(user_id: int, subtopic_id: int) -> None:
    """Dars qaytadan (dars testi < 70% yoki mavzu testida shu darsda xato). Ko'rilgan savollar qayta berilmaydi;
    attestatsiya savoli qayta so'ralmaydi — dars nazariyadan boshlanadi."""
    st = state(user_id, subtopic_id, create=False)
    if st is not None:
        keep = {k: v for k, v in st.data.items() if k in ("att_q", "att_tur")}
        st.type_pos, st.done = 0, False
        st.data = {**keep, "att": "no"} if keep or st.data.get("att") == "ok" else {}
        if st.data and "att_q" not in st.data:              # «bilasiz» deb o'tilgan dars qayta — savol qaytadan topiladi
            att = attestation(subtopic_id)
            st.data = _taught(att) if att is not None else {}
        _start_type(st)


# ---------------- Savol tanlash ----------------

def _pick(user_id: int, pt: ProblemType, purpose: str, avoid: set[int]) -> Question | None:
    """purpose: entry — ochiq savol afzal; half — yechim qadamlari (≥ 2) bor; full — istalgani."""
    base = select(Question).where(Question.ptype_id == pt.id, Question.status == "approved", Question.type.in_(FLOW_TYPES))
    if avoid:
        base = base.where(Question.id.not_in(avoid))
    if purpose == "half":
        base = base.where(func.jsonb_typeof(Question.data["steps"]) == "array", func.jsonb_array_length(Question.data["steps"]) >= 2)
    order = [(Question.type == "open").desc()] if purpose == "entry" else []
    q = db.session.scalar(base.where(seen.is_new(user_id)).order_by(*order, func.random()).limit(1))
    if q is None and pt.generator and purpose != "half":
        made = generator.make(pt.subtopic_id, 1, types=FLOW_TYPES, names=[pt.generator], ptype_id=pt.id)
        q = made[0] if made else None
    if q is None:                                   # hammasi ko'rilgan — oqim to'xtamasin
        q = db.session.scalar(base.order_by(*order, func.random()).limit(1))
    if not pt.generator:                            # yangi savol oz qoldi — AI shu tur uchun yangilarini tuzadi (09.12)
        from . import ai_drafts
        left = db.session.scalar(select(func.count()).select_from(Question).where(
            Question.ptype_id == pt.id, Question.status == "approved", seen.is_new(user_id)))
        ai_drafts.want_type_questions(pt.id, left - (1 if q is not None else 0))
    if q is not None:
        seen.mark(user_id, [q.id])
    return q


# ---------------- Ekran ----------------

def _order(user_id: int, q: Question) -> list[int]:
    """Variantlar tartibi o'quvchi va savol bo'yicha aralashtiriladi (to'g'ri javob doim bir joyda turmasin), qayta ochilganda o'zgarmaydi."""
    order = list(range(len((q.data or {}).get("options") or [])))
    random.Random(f"oqim:{user_id}:{q.id}").shuffle(order)
    return order


def _snap(q: Question) -> dict:
    """Savol o'quvchiga qanday beriladi: son yoki ≤ 3 belgili javob — ochiq (bankdagi savol o'zgarmaydi)."""
    return typed_answer.convert({"type": q.type, "text": q.text, "data": q.data or {}, "answer": q.answer or {}})


def _needs_calc(snap: dict) -> bool:
    """Hisoblanadigan savol: javobi son (ochiq) yoki variantlarining hammasi son."""
    num = typed_answer._NUMBER
    if snap["type"] == "open":
        return bool(num.match(str((snap.get("answer") or {}).get("value") or "")))
    opts = (snap.get("data") or {}).get("options") or []
    return bool(opts) and all(isinstance(o, str) and num.match(o.replace(" ", "")) for o in opts)


def _question(user_id: int, q: Question, steps_shown: int = 0) -> dict:
    snap = _snap(q)
    data = q.data or {}
    out = {"id": q.id, "type": snap["type"], "text": q.text, "media": media.render(data), "image": data.get("image"),
           "table": data.get("table"), "hint": data.get("hint"),
           "calc": _needs_calc(snap)}                                # hisob savoli — yonida kalkulyator
    if snap["type"] in ("single", "multiple"):                   # k — bankdagi indeks (javob shu bilan baholanadi)
        opts = data.get("options") or []
        out["options"] = [{"k": k, "html": media.option(opts[k], data.get("option_view"))} for k in _order(user_id, q)]
    if steps_shown:
        out["steps"] = (data.get("steps") or [])[:steps_shown]
    return out


def _solution(user_id: int, q: Question) -> dict:
    """Javobdan keyin: to'g'ri javob (o'quvchi ko'rgan harf bilan) va yechim qadamlari."""
    snap = _snap(q)
    data, ans = q.data or {}, snap["answer"]
    if snap["type"] in ("single", "multiple"):
        opts, order = data.get("options") or [], _order(user_id, q)
        right = ", ".join(f"{LETTERS[order.index(k)]}) {opts[k]}" for k in sorted(ans.get("keys", []), key=lambda k: order.index(k) if k in order else 99)
                          if 0 <= k < len(opts))
    else:
        right = str(ans.get("value", ""))
    return {"right": right, "steps": data.get("steps") or ([q.explanation] if q.explanation else [])}


def _half(q: Question) -> int:
    n = len((q.data or {}).get("steps") or [])
    return max(1, n // 2)


def screen(user_id: int, subtopic_id: int) -> dict:
    """Joriy ekran: {"types", "pos", "stage", "type", "question"?, "theory"?, "methods"?, "entry"?, "fb"?, "done"}.
    Savol kerak bo'lsa tanlanadi (commit qiladi)."""
    types = types_of(subtopic_id)
    st = state(user_id, subtopic_id)
    out = {"types": [t.title for t in types], "pos": st.type_pos, "stage": st.stage, "done": st.done,
           "known": st.data.get("known", [])}
    if st.done or not types:
        out["done"] = True
        out["skipped"] = st.data.get("att") == "ok"
        out["next"] = _next_lesson(subtopic_id)
        out["next_flow"] = bool(out["next"] and with_flow([out["next"]]))
        fb = st.data.get("fb")
        if fb:                                   # oxirgi javob natijasi (attestatsiya savoli yoki oxirgi turning savoli)
            q = db.session.get(Question, fb["q"])
            out["fb"] = {"ok": fb["ok"], "dk": fb.get("dk"), "mine": fb.get("mine"), "reveal": fb.get("reveal", True),
                         "known": fb.get("known", False), "question": _question(user_id, q) if q else None,
                         **(_solution(user_id, q) if q else {"right": "", "steps": []})}
        db.session.commit()
        return out
    if st.type_pos >= len(types):                   # turlar qayta yuklanib kamaygan — dars boshidan
        st.type_pos, st.stage, st.data = 0, 0, {}
        out["pos"], out["stage"], out["known"] = 0, 0, []
    pt = types[st.type_pos]
    out["type"] = {"id": pt.id, "title": pt.title, "n": st.type_pos + 1, "kind": pt.kind}
    if pt.kind == "bilim":
        out["ok_n"], out["need"] = st.data.get("ok_n", 0), BILIM_OK
    att = attestation(subtopic_id) if "att" not in st.data and not st.done else None
    if att is not None and st.type_pos == 0 and st.stage == 0:
        out["att"] = (att.data or {}).get("att") or {}
        if st.data.get("q") not in (None, att.id) and not st.data.get("fb"):   # oldin tanlangan, javobsiz kirish savoli
            st.data = {k: v for k, v in st.data.items() if k not in ("q", "entry")}
    fb = st.data.get("fb")
    if fb:
        q = db.session.get(Question, fb["q"])
        out["fb"] = {"ok": fb["ok"], "dk": fb.get("dk"), "mine": fb.get("mine"), "reveal": fb.get("reveal", True),
                     "known": fb.get("known", False),
                     "question": _question(user_id, q) if q else None, **(_solution(user_id, q) if q else {"right": "", "steps": []})}
        db.session.commit()
        return out
    if st.stage in ASK and not st.data.get("q"):
        avoid = {st.data.get("entry")} - {None}
        if "att" in out:                            # dars boshida — attestatsiya savoli
            q = att
            seen.mark(user_id, [q.id])
        else:
            q = _pick(user_id, pt, {0: "entry", 3: "half", 4: "full"}[st.stage], avoid)
        if q is None and st.stage == 3:             # yarim yechilgan masala yo'q — to'liq masalaga
            st.stage = 4
            q = _pick(user_id, pt, "full", avoid)
        if q is None:                               # turning savoli umuman yo'q — keyingi tur
            _next_type(st, types)
            db.session.commit()
            return screen(user_id, subtopic_id)
        st.data = {**st.data, "q": q.id, **({"entry": q.id} if st.stage == 0 else {})}
    if st.stage in ASK:
        q = db.session.get(Question, st.data["q"])
        out["question"] = _question(user_id, q, _half(q) if st.stage == 3 else 0)
    elif st.stage == 1:
        out["theory"] = pt.theory or []
    if st.stage == 2 or (st.stage == 1 and pt.kind == "bilim"):
        out["methods"] = pt.methods or []
        entry = db.session.get(Question, st.data.get("entry")) if st.data.get("entry") else None
        if entry is not None:
            out["entry"] = {"question": _question(user_id, entry), **_solution(user_id, entry)}
    db.session.commit()
    return out


# ---------------- Harakatlar ----------------

def _next_lesson(subtopic_id: int) -> int | None:
    """Mavzudagi keyingi dars (tartib bo'yicha) — «Keyingi darsga» havolasi uchun."""
    from ..models import Subtopic
    sub = db.session.get(Subtopic, subtopic_id)
    return db.session.scalar(select(Subtopic.id).where(Subtopic.topic_id == sub.topic_id, Subtopic.code.not_like("%.K"),
                                                       (Subtopic.position > sub.position)
                                                       | ((Subtopic.position == sub.position) & (Subtopic.id > sub.id)))
                             .order_by(Subtopic.position, Subtopic.id).limit(1)) if sub else None


def _next_type(st: LessonState, types: list[ProblemType]) -> None:
    keep = {k: v for k, v in st.data.items() if k in ("known", "att", "att_q", "att_tur")}
    if st.type_pos + 1 >= len(types):
        st.done, st.stage, st.data = True, 0, keep
    else:
        st.type_pos, st.data = st.type_pos + 1, keep
        _start_type(st)


def _value(qtype: str, form) -> object:
    if qtype == "single":
        v = form.get("v")
        return int(v) if v is not None and str(v).isdigit() else None
    if qtype == "multiple":
        return sorted({int(x) for x in form.getlist("v") if str(x).isdigit()}) or None
    v = (form.get("v") or "").strip()
    return v or None


def act(user_id: int, subtopic_id: int, form) -> None:
    """Forma: action = javob (v yoki dk=1) | davom. Bosqichdan tashqari harakat e'tiborsiz (ikki marta bosish)."""
    types = types_of(subtopic_id)
    st = state(user_id, subtopic_id)
    action = form.get("action")
    if st.done and action == "davom" and st.data.get("fb") and st.data.get("att") != "ok":
        st.data = {k: v for k, v in st.data.items() if k != "fb"}      # oxirgi javob natijasidan — dars testiga
        db.session.commit()
        return
    if st.done or not types:
        return
    data = dict(st.data)
    if action == "davom":
        if data.pop("fb", None) is not None:
            st.data = data
        elif st.stage == 1 and types[st.type_pos].kind == "bilim":       # eslatmadan — mashqqa
            st.stage, data["q"] = 4, None
            st.data = data
        elif st.stage == 1:
            st.stage = 2
        elif st.stage == 2:
            st.stage, data["q"] = 3, None
            st.data = data
        db.session.commit()
        return
    if action != "javob" or st.stage not in ASK or not data.get("q") or data.get("fb"):
        return
    q = db.session.get(Question, data["q"])
    snap = _snap(q)
    qtype = snap["type"]
    dk = form.get("dk") == "1"
    value = None if dk else _value(qtype, form)
    ok = not dk and scoring.grade(qtype, snap["answer"], value) == 100
    mine = None
    if not dk and value is not None:
        order = _order(user_id, q)                  # o'quvchi ko'rgan harf (variantlar aralashtirilgan)
        letter = lambda k: LETTERS[order.index(k)] if k in order and order.index(k) < len(LETTERS) else "?"
        mine = ", ".join(letter(i) for i in value) if qtype == "multiple" else (
            letter(value) if qtype == "single" and isinstance(value, int) else str(value))
    # Kirish savolida xato: yechim 2-bosqichda (usul bilan birga) ko'rsatiladi — natija ekranida emas
    data["fb"] = {"q": q.id, "ok": ok, "dk": dk, "mine": mine, "reveal": not (st.stage == 0 and not ok)}
    data["q"] = None
    if st.stage == 0 and st.type_pos == 0 and "att" not in data and (q.sig or "").endswith(":att"):
        if ok:                                      # attestatsiya savolini biladi — dars o'tilgan
            data["fb"]["known"] = True
            st.data, st.done = {**data, "att": "ok"}, True
            _skip_lesson(user_id, subtopic_id)
        else:                                       # dars tushuntiriladi: turlar nazariyadan
            # «entry» — 1-turniki emas: attestatsiya savoli o'z turida (_start_type) ko'rsatiladi
            st.data = {**{k: v for k, v in data.items() if k != "entry"}, **_taught(q)}
            _start_type(st)
        db.session.commit()
        return
    if st.stage == 0:
        if ok:
            data["known"] = sorted({*data.get("known", []), st.type_pos})
            data["fb"]["known"] = True
            st.data = data
            _next_type(st, types)
            st.data = {**st.data, "fb": data["fb"]}
        else:
            st.stage, st.data = 1, data
    elif st.stage == 3:
        st.stage, st.data = (4 if ok else 3), data
    elif st.stage == 4 and types[st.type_pos].kind == "bilim":
        data["ok_n"] = data.get("ok_n", 0) + (1 if ok else 0)
        if data["ok_n"] >= BILIM_OK:
            st.data = data
            _next_type(st, types)
            st.data = {**st.data, "fb": data["fb"]}
        else:
            st.data = data
    elif st.stage == 4:
        if ok:
            st.data = data
            _next_type(st, types)
            st.data = {**st.data, "fb": data["fb"]}
        else:
            st.stage, st.data = 1, data
    db.session.commit()


def restart(user_id: int, subtopic_id: int) -> None:
    """«Takrorlash» (08.12): dars boshidan, oldingi natijalari tozalangan holda — dars testlari, xatolar, takrorlash jadvali,
    «o'tilgan»/«qayta» belgilari o'chadi. Ko'rilgan savollar belgisi qoladi: oqimda va testda boshqa savollar beriladi.
    Attestatsiya savoli qayta so'ralmaydi — dars nazariyadan boshlanadi. Commit qiladi."""
    from sqlalchemy import delete
    from ..models import ErrorItem, ReviewSchedule, Subtopic, TestAttempt
    from . import progress as pr
    sub = db.session.get(Subtopic, subtopic_id)
    db.session.execute(delete(TestAttempt).where(TestAttempt.user_id == user_id, TestAttempt.kind == "lesson",
                                                 TestAttempt.subtopic_id == subtopic_id))
    db.session.execute(delete(ErrorItem).where(ErrorItem.user_id == user_id, ErrorItem.subtopic_id == subtopic_id))
    db.session.execute(delete(ReviewSchedule).where(ReviewSchedule.user_id == user_id, ReviewSchedule.subtopic_id == subtopic_id))
    p = db.session.get(pr.UserTopicProgress, (user_id, sub.topic_id)) if sub else None
    if p is not None:
        p.flags = [f for f in (p.flags or []) if f not in (f"{pr.LESSON_FLAG}{subtopic_id}", f"{pr.REDO_FLAG}{subtopic_id}")]
    st = state(user_id, subtopic_id)
    att = attestation(subtopic_id)
    st.type_pos, st.done = 0, False
    st.data = _taught(att) if att is not None else {}
    _start_type(st)
    db.session.flush()
    if p is not None:
        pr._lesson_pct(user_id, sub.topic_id, p)
    db.session.commit()


def _skip_lesson(user_id: int, subtopic_id: int) -> None:
    """Attestatsiya savoliga to'g'ri javob: dars o'tilgan (diagnostika kabi «dars:<id>»), keyingi dars ochiladi."""
    from ..models import Subtopic
    from . import progress as pr
    sub = db.session.get(Subtopic, subtopic_id)
    p = pr._row(user_id, sub.topic_id)
    p.flags = sorted({*(p.flags or []), f"{pr.LESSON_FLAG}{subtopic_id}"})
    if p.status == "none":
        p.status = "learn"
    pr._lesson_pct(user_id, sub.topic_id, p)


def progress(user_id: int, subtopic_ids) -> dict[int, dict]:
    """Dars sahifasi uchun: {dars: {"done", "pos", "n"}} — boshlangan darslar."""
    ids = list(subtopic_ids)
    if not ids:
        return {}
    n = dict(db.session.execute(select(ProblemType.subtopic_id, func.count()).where(ProblemType.subtopic_id.in_(ids), ProblemType.is_draft.is_(False))
                                .group_by(ProblemType.subtopic_id)).all())
    rows = db.session.scalars(select(LessonState).where(LessonState.user_id == user_id, LessonState.subtopic_id.in_(ids)))
    return {r.subtopic_id: {"done": r.done, "pos": r.type_pos, "n": n.get(r.subtopic_id, 0), "skipped": (r.data or {}).get("att") == "ok"}
            for r in rows}

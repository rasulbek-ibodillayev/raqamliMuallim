"""Dars oqimi (20.12, foydalanuvchi ko'rsatmasi): darslar ikki xil.

0. Material (22.12) kartalarga bo'linadi (parts_of), har birida «O'qib chiqdim» (data.read); hammasi o'qilgach test ochiladi.
   1-material — doim video dars; havolasi hali biriktirilmagan bo'lsa «tayyorlanmoqda» deb turadi va testni to'smaydi.
   Test yiqilsa — faqat video va xato qilingan tiplarning materiali (visible, lesson_tips.link); savollarga javoblar har tip
   materiali oxirida (lesson_tips.answers).
1. Matnli dars (video bog'lanmagan): matn, rasm, chizma, jadval, formula, kod (dars bloklari va masala turlarining
   nazariyasi). O'quvchi «O'qib tugatdim» desa — test. ≥ TEXT_PASS% — dars o'tilgan, keyingi dars;
   aks holda dars qayta o'qiladi va yana test. Savollar takrorlanishi mumkin, har testda variantlar joyi boshqacha.
2. Video va matnli dars (ekspert YouTube havolasini bog'lagan, services/video.py): video (va matn) ko'rilgach —
   test. Hammasi to'g'ri — keyingi dars; aks holda video qayta ko'riladi va YANGI test: savol
   o'quvchiga bir marta beriladi (seen); turda yangi savol oz qolsa AI yangilarini tuzadi (ai_drafts.want_type_questions).

Dars testi (21.12, foydalanuvchi ko'rsatmasi): darsning har tipidan (A, B, C … — ProblemType, position tartibida)
Oson, O'rta va Qiyin darajadagi bittadan savol. Tipda biror darajada savol bo'lmasa — o'rniga qo'shni darajadagi
(boshqa) savol, AI esa shu darajada yangisini tuzadi (ai_drafts.want_level_question, ekspert tasdiqlaydi).
Birinchi testning birinchi savoli — attestatsiya savoli (bo'lsa). Darsda tip bo'lmasa — o'z savollaridan
TEST_N (video) yoki TEXT_N (matnli) ta.

Butun son yoki ≤ 3 belgili javobli bitta javobli savol ochiq beriladi (typed_answer, testlar kabi).
LessonState: stage 1 — material (o'qish/video), 0 — test (data.qs savollar, data.ans javoblar; hammasiga javob
berilgach — natija); data.round — nechanchi test, data.kind — test tuzilgandagi dars turi. done — dars o'tilgan.

Vaqt (20.12): testga savollar vaqtining yig'indisi beriladi (time_limit_s, berilmagan savolga DEFAULT_SECONDS) —
data.secs, data.deadline (ISO). «Testni to'xtatish» va «Testdan chiqish» vaqtni to'xtatadi: qolgan soniya data.left ga,
deadline bo'shaydi; davom ettirilganda (dars sahifasi yoki «Testlar») qaytadan hisoblanadi. Vaqt tugasa javobsiz savollar
xato («vaqt») hisoblanib test yakunlanadi. Eski (vaqtsiz) testlar vaqtsiz davom etadi.
Qayta urinish (20.12): oldingi urinishda xato yoki «Bilmayman» bo'lgan savollargina (data.wrong) — har birining o'rniga
shu turdagi boshqa savol, turi bo'lmasa yoki boshqasi topilmasa o'sha savolning o'zi; savollar soni shunga teng.
"""
import json
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import case, func, select

from ..extensions import db
from ..models import LessonState, ProblemType, Question
from . import generator, lesson_tips, media, scoring, seen, typed_answer

FLOW_TYPES = ("single", "multiple", "open", "matching")   # moslashtirish — 21.12 dan; to'liq to'g'ri bo'lsagina to'g'ri
LETTERS = "ABCDEFGH"
TEST_N = 3                         # tipsiz video darsi testidagi savollar soni (hammasi to'g'ri bo'lsin)
TEXT_N = 10                        # tipsiz matnli dars testidagi savollar soni
LEVELS = ("easy", "medium", "hard")                # har tipdan shu darajalarda bittadan (21.12)
NEAR = {"easy": ("medium", "hard"), "medium": ("easy", "hard"), "hard": ("medium", "easy")}
TEXT_PASS = 90                     # matnli dars: o'tish chegarasi, %
TEST, MATERIAL = 0, 1
NO_MATERIAL = ("quiz", "example")  # matnli darsda ko'rsatilmaydigan bloklar (mashq — testning o'zi)
DEFAULT_SECONDS = 60               # savolda time_limit_s bo'lmasa (attempts.DEFAULT_SECONDS bilan bir xil)
GRACE = 5                          # vaqt tugash paytida yo'lda bo'lgan javob uchun, soniya


def _now() -> datetime:
    return datetime.now(timezone.utc)


def tip_letter(i: int) -> str:
    """Tip belgisi: 0 → A, 1 → B … (ekspert panelida va dars testida)."""
    return chr(65 + i) if 0 <= i < 26 else f"T{i + 1}"


def kind_of(sub) -> str:
    """«video» — YouTube havolasi bog'langan dars, aks holda «matn»."""
    from . import video
    return "video" if sub is not None and video.youtube_id(sub.video_url) else "matn"


def material(subtopic_id: int) -> dict:
    """Dars materiali — «Dars matni» bloklari (ekspert muharriri). Turlar nazariyasi 20.12 da shu bloklarga aylantirilgan
    (content_editor.types_to_blocks); mashq va misol bloklari ko'rsatilmaydi."""
    from ..models import ContentBlock
    blocks = [{"id": b.id, "kind": b.kind, "data": b.data or {}} for b in db.session.scalars(
        select(ContentBlock).where(ContentBlock.subtopic_id == subtopic_id, ContentBlock.is_active.is_(True),
                                   ContentBlock.kind.not_in(NO_MATERIAL)).order_by(ContentBlock.position, ContentBlock.id))]
    return {"blocks": blocks, "parts": parts_of(blocks)}


VIDEO_PART = 0                     # video — alohida material; qolgan materiallar id'si — birinchi blokining id'si


def _same(b: dict) -> str:
    """Blok mazmuni (xizmat maydonlarisiz): bir xil jadval yoki sxema bir darsda ikki marta ko'rsatilmaydi."""
    return json.dumps([b["kind"], {k: v for k, v in b["data"].items() if k not in ("manba", "tur", "viz", "part", "tips")}], sort_keys=True)


def parts_of(blocks: list[dict], with_hidden: bool = False) -> list[dict]:
    """Dars materiallari (22.12): [{"id", "title", "blocks"}]. Ekspert chegarani belgilagan bo'lsa (data.part: True — shu blokdan
    yangi material, False — oldingisiga qo'shilgan; content_editor._store) — o'sha. Belgilanmagan bloklar sarlavhasiga qarab
    bo'linadi: sarlavhali matn yangi material ochadi; jadval, kod, sxema, kod muhiti va «Attestatsiyada diqqat» oldingi matnga
    qo'shiladi (eslatmadan keyingisi yoki matnsiz materialdan keyingisi — alohida). Bitta material chiqsa — har sarlavhali
    blok alohida. with_hidden (ekspert sahifasi): o'quvchiga ko'rsatilmaydigan bloklar ham o'z joyida, hidden=True bilan."""
    seen_, rows = set(), []
    for b in blocks:
        key, part = _same(b), b["data"].get("part")
        hid = b["kind"] in NO_MATERIAL or (key in seen_ and part is not True)
        seen_.add(key)
        rows.append((b, hid, part if isinstance(part, bool) else None))

    def split(fine: bool) -> list[dict]:
        out: list[dict] = []
        lead: list[dict] = []                                # birinchi materialdan oldingi yashirin bloklar
        for b, hid, part in rows:
            if hid:
                if with_hidden:
                    (out[-1]["blocks"] if out else lead).append({**b, "hidden": True})
                continue
            title = (b["data"].get("title") or "").strip()
            kinds = [x["kind"] for x in out[-1]["blocks"] if not x.get("hidden")] if out else []
            if not out:
                new = True
            elif part is not None:
                new = part
            elif fine:
                new = bool(title)
            elif b["kind"] == "callout":
                new = False
            else:
                new = kinds[-1] == "callout" or bool(title) and (b["kind"] == "text" or "text" not in kinds)
            if new:
                out.append({"id": b["id"], "title": title, "blocks": [b]})
            else:
                out[-1]["blocks"].append(b)
        if lead and out:
            out[0]["blocks"] = lead + out[0]["blocks"]
        elif lead:
            out.append({"id": lead[0]["id"], "title": "", "blocks": lead})
        return out
    parts = split(False)
    return parts if len(parts) > 1 else split(True)


def failed_types(data: dict) -> list[ProblemType] | None:
    """Oldingi testda xato qilingan tiplar (data.wrong). None — cheklov yo'q: birinchi o'qish yoki xato savolning tipi noma'lum."""
    wrong = [q for q in (data.get("wrong") or []) if isinstance(q, int)]
    if not wrong:
        return None
    got: dict[int, ProblemType] = {}
    for q in db.session.scalars(select(Question).where(Question.id.in_(wrong))):
        pt = _type_of(q)
        if pt is None:
            return None
        got[pt.id] = pt
    return sorted(got.values(), key=lambda t: (t.position, t.id)) or None


def visible(sub, mat: dict, data: dict) -> list[dict]:
    """O'quvchiga hozir ko'rsatiladigan materiallar: yiqilgan bo'lsa — faqat xato qilgan tiplariniki (22.12)."""
    failed = failed_types(data)
    if failed is None or not mat["parts"]:
        return mat["parts"]
    types = types_of(sub.id)
    linked, ids = lesson_tips.link(mat["parts"], types, lesson_tips.questions(types)), {t.id for t in failed}
    return [p for p in mat["parts"] if ids & set(linked[p["id"]])] or mat["parts"]


def part_ids(sub, mat: dict | None = None, data: dict | None = None) -> list[int]:
    """O'qilishi kerak bo'lgan materiallar: video (havolasi bo'lsa) va matn materiallari (visible)."""
    ids = [p["id"] for p in visible(sub, mat or material(sub.id), data or {})]
    return [VIDEO_PART, *ids] if kind_of(sub) == "video" else ids


def read_ids(data: dict, ids: list[int]) -> list[int]:
    """«O'qib chiqdim» bosilganlari; ekspert o'chirgan materiallar hisobga olinmaydi."""
    return [i for i in ids if i in (data.get("read") or [])]


def mark_read(user_id: int, sub, part: int | None) -> dict:
    """«O'qib chiqdim»: {"read", "total", "next"}. Qator qulflanadi — ketma-ket tez bosishlar bir-birini o'chirmasin."""
    state(user_id, sub.id)
    st = db.session.get(LessonState, (user_id, sub.id), with_for_update=True, populate_existing=True)
    ids = part_ids(sub, data=st.data)
    if part in ids and st.stage == MATERIAL and not st.done and part not in read_ids(st.data or {}, ids):
        st.data = {**(st.data or {}), "read": [*read_ids(st.data or {}, ids), part]}
    read = read_ids(st.data or {}, ids)
    db.session.commit()
    return {"read": len(read), "total": len(ids), "next": next((i for i in ids if i not in read), None)}


def test_info(sub, data: dict) -> dict:
    """Yon paneldagi «Dars testi» (test hali tuzilmagan): {"n", "minutes", "pass"} — _new_test qoidalari bo'yicha."""
    bank = (Question.subtopic_id == sub.id, Question.status == "approved", Question.type.in_(FLOW_TYPES))
    wrong = [q for q in (data.get("wrong") or []) if isinstance(q, int)]
    kind = kind_of(sub)
    if wrong:
        n, secs = len(wrong), _seconds(wrong)
    else:
        att = 1 if not int(data.get("round") or 0) and attestation(sub.id) is not None else 0
        types = types_of(sub.id)
        if types:
            have = dict(db.session.execute(select(Question.ptype_id, func.count()).where(
                Question.ptype_id.in_([t.id for t in types]), Question.status == "approved", Question.type.in_(FLOW_TYPES))
                .group_by(Question.ptype_id)).all())
            n = att + sum(len(LEVELS) if t.generator else min(len(LEVELS), have.get(t.id, 0)) for t in types)
        else:
            n = min(TEXT_N if kind == "matn" else TEST_N, db.session.scalar(select(func.count()).where(*bank)))
        avg = db.session.scalar(select(func.avg(func.coalesce(Question.time_limit_s, DEFAULT_SECONDS))).where(*bank))
        secs = n * float(avg or DEFAULT_SECONDS)
    return {"n": n, "minutes": max(1, round(secs / 60)), "pass": TEXT_PASS if kind == "matn" else 100}


def diagnosed(user_id: int, topic_id: int) -> dict | None:
    """Mavzu bo'yicha oxirgi diagnostika: {"pct", "level": low|mid|high}; diagnostikada bo'lmagan mavzu — None."""
    from . import attempts as at
    for a in at.finished(user_id, kind="diagnostic", limit=1):
        t = at.diagnostic_levels(a).get(topic_id)
        if t is not None:
            pct = round(100 * t["level"] / len(LEVELS))
            return {"pct": pct, "level": "low" if pct < 50 else "mid" if pct < 100 else "high"}
    return None


def lesson_no(sub) -> int:
    """Darsning mavzudagi tartib raqami (1 dan)."""
    from ..models import Subtopic
    return 1 + db.session.scalar(select(func.count()).select_from(Subtopic).where(
        Subtopic.topic_id == sub.topic_id, func.coalesce(Subtopic.code, "").not_like("%.K"),
        (Subtopic.position < sub.position) | ((Subtopic.position == sub.position) & (Subtopic.id < sub.id))))


def types_of(subtopic_id: int) -> list[ProblemType]:
    return list(db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == subtopic_id, ProblemType.is_draft.is_(False))
                                   .order_by(ProblemType.position, ProblemType.id)))


def with_flow(subtopic_ids) -> set[int]:
    """Oqim bilan o'tiladigan darslar: tasdiqlangan savoli (oqim turidagi) yoki masala turi bor darslar."""
    ids = list(subtopic_ids)
    if not ids:
        return set()
    asks = set(db.session.scalars(select(Question.subtopic_id).where(
        Question.subtopic_id.in_(ids), Question.status == "approved", Question.type.in_(FLOW_TYPES)).distinct()))
    typed = set(db.session.scalars(select(ProblemType.subtopic_id).where(
        ProblemType.subtopic_id.in_(ids), ProblemType.is_draft.is_(False)).distinct()))
    return asks | typed


def typed(subtopic_ids) -> set[int]:
    """Masala turlari bor darslar: testlar tuzilishi (test_builder) shularni har turdan bittadan oladi."""
    ids = list(subtopic_ids)
    if not ids:
        return set()
    return set(db.session.scalars(select(ProblemType.subtopic_id).where(
        ProblemType.subtopic_id.in_(ids), ProblemType.is_draft.is_(False)).distinct()))


def type_counts() -> dict[int, int]:
    """{dars: tiplar soni} — mavzu testi hajmini oldindan aytish uchun (reja): har tipdan uch daraja."""
    return dict(db.session.execute(select(ProblemType.subtopic_id, func.count()).where(ProblemType.is_draft.is_(False))
                                   .group_by(ProblemType.subtopic_id)).all())


def state(user_id: int, subtopic_id: int, create: bool = True) -> LessonState | None:
    st = db.session.get(LessonState, (user_id, subtopic_id))
    if st is None and create:
        st = LessonState(user_id=user_id, subtopic_id=subtopic_id, type_pos=0, stage=MATERIAL, done=False, data={})
        db.session.add(st)
        db.session.flush()
    return st


def attestation(subtopic_id: int) -> Question | None:
    """Darsning attestatsiya savoli (birinchi testning birinchi savoli). data.att = {"manba", "tur"}."""
    return db.session.scalar(select(Question).where(Question.subtopic_id == subtopic_id, Question.sig.like("oqim:%:att"),
                                                    Question.status == "approved").limit(1))


def reset(user_id: int, subtopic_id: int) -> None:
    """Dars qaytadan (mavzu testida shu darsda xato): material va yangi test, attestatsiya savoli qayta so'ralmaydi."""
    st = state(user_id, subtopic_id, create=False)
    if st is not None:
        st.stage, st.done = MATERIAL, False
        st.data = {"round": max(1, int((st.data or {}).get("round") or 0))}


def resources(sid: int) -> list:
    """Darsning qo'shimcha manbalari (20.12): ekspert dars sahifasida qo'shadi, o'quvchi dars materialida ko'radi."""
    from ..models import LessonResource
    return db.session.scalars(select(LessonResource).where(LessonResource.subtopic_id == sid)
                              .order_by(LessonResource.position, LessonResource.id)).all()


# ---------------- Savol tanlash ----------------

def _mix(by_type: dict[str, list[int]], n: int, rnd: random.Random | None = None) -> list[int]:
    """Savol xillarini aralashtirish (21.12): har xil (yopiq, ochiq, moslashtirish, ko'p javobli) navbat bilan olinadi —
    bir xil ko'p bo'lsa ham test bir xildan iborat bo'lib qolmaydi; biror xil tugasa, qolganlari to'ldiradi."""
    rnd = rnd or random.Random()
    lists = {t: rnd.sample(ids, len(ids)) for t, ids in by_type.items() if ids}
    kinds = rnd.sample(sorted(lists), len(lists))
    out: list[int] = []
    while len(out) < n and any(lists.values()):
        for t in kinds:
            if lists[t] and len(out) < n:
                out.append(lists[t].pop())
    return out


def _pick(user_id: int, pt: ProblemType, purpose: str, avoid: set[int], prefer: list[str] | None = None,
          level: str | None = None, fresh: bool = True) -> Question | None:
    """purpose: entry — ochiq savol afzal; full — istalgani. prefer — afzal savol xillari (testda hali bo'lmaganlari).
    level (21.12) — shu darajadagi savol afzal, bo'lmasa qo'shni darajadagi (NEAR). fresh=False (matnli dars) — savollar
    takrorlanishi mumkin: ko'rilganlik hisobga olinmaydi."""
    base = select(Question).where(Question.ptype_id == pt.id, Question.status == "approved", Question.type.in_(FLOW_TYPES))
    if avoid:
        base = base.where(Question.id.not_in(avoid))
    order = []
    if level in NEAR:
        order.append(case((Question.difficulty == level, 0), (Question.difficulty == NEAR[level][0], 1), else_=2))
    if not pt.generator and (shown := lesson_tips.shown_ids(pt)):       # materialda yechib ko'rsatilgani — darajada oxirgi
        order.append(Question.id.in_(shown))
    if purpose == "entry":
        order.append((Question.type == "open").desc())
    if prefer:
        order.append(Question.type.in_(prefer).desc())
    if not fresh:
        return db.session.scalar(base.order_by(*order, func.random()).limit(1))
    q = db.session.scalar(base.where(seen.is_new(user_id)).order_by(*order, func.random()).limit(1))
    if q is None and pt.generator:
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


def _pick_own(user_id: int, subtopic_id: int, avoid: set[int]) -> Question | None:
    """Turi yo'q savollar (yoki darsda tur yo'q): darsning o'z tasdiqlangan savollaridan — yangisi, bo'lmasa eng eskisi."""
    base = select(Question).where(Question.subtopic_id == subtopic_id, Question.status == "approved",
                                  Question.type.in_(FLOW_TYPES))
    if avoid:
        base = base.where(Question.id.not_in(avoid))
    q = db.session.scalar(base.where(seen.is_new(user_id)).order_by(func.random()).limit(1)) or \
        db.session.scalar(base.order_by(seen.last_seen(user_id).nulls_first(), func.random()).limit(1))
    if q is not None:
        seen.mark(user_id, [q.id])
    return q


def _type_of(q: Question) -> ProblemType | None:
    """Savol tipi; attestatsiya savolida (turi NULL) — data.att.tur (dars tiplari ichidagi tartib raqami, 0 dan)."""
    if q.ptype_id:
        pt = db.session.get(ProblemType, q.ptype_id)
        return pt if pt is not None and not pt.is_draft else None
    k = ((q.data or {}).get("att") or {}).get("tur")
    if not isinstance(k, int) or k < 0:
        return None
    types = types_of(q.subtopic_id)
    return types[k] if k < len(types) else None


def _retry(user_id: int, wrong: list[int]) -> list[int]:
    """Qayta urinish savollari: har xato savol o'rniga shu turdagi boshqasi (yangisi afzal; generator bo'lsa tuziladi).
    Turi yo'q savol o'rniga — darsning boshqa savoli; topilmasa o'sha savolning o'zi (attestatsiya savoli bundan mustasno —
    u qayta so'ralmaydi). O'chirilgan savollar tashlanadi."""
    qs: list[int] = []
    olds = {q.id: q for q in db.session.scalars(select(Question).where(Question.id.in_(wrong)))}
    for qid in wrong:
        old = olds.get(qid)
        if old is None:
            continue
        avoid = set(wrong) | set(qs)
        pt = _type_of(old)
        new = _pick(user_id, pt, "full", avoid, level=old.difficulty) if pt is not None \
            else _pick_own(user_id, old.subtopic_id, avoid)
        if new is not None and new.id not in qs:
            qs.append(new.id)
        elif not (old.sig or "").endswith(":att") and old.id not in qs:
            qs.append(old.id)
    return qs


def _seconds(qs: list[int]) -> int:
    """Test vaqti — savollar vaqtining yig'indisi (ekspert savol muharririda beradi)."""
    limits = dict(db.session.execute(select(Question.id, Question.time_limit_s).where(Question.id.in_(qs))).all())
    return sum(limits.get(q) or DEFAULT_SECONDS for q in qs)


def _by_tips(user_id: int, types: list[ProblemType], qs: list[int], fresh: bool) -> None:
    """Har tipdan (position tartibida) Oson, O'rta, Qiyin — bittadan (qs ga qo'shadi). Darajada savol yo'q tipga
    AI shu darajada yangisini tuzadi; test o'rniga qo'shni darajadagi savolni oladi."""
    from . import ai_drafts
    have = {(p, d) for p, d in db.session.execute(select(Question.ptype_id, Question.difficulty).where(
        Question.ptype_id.in_([pt.id for pt in types]), Question.status == "approved",
        Question.type.in_(FLOW_TYPES)).distinct())}
    kinds = {t for (t,) in db.session.execute(select(Question.type).where(Question.id.in_(qs)))} if qs else set()
    for pt in types:
        for lv in LEVELS:
            if (pt.id, lv) not in have and not pt.generator:
                ai_drafts.want_level_question(pt.id, lv)
            q = _pick(user_id, pt, "full", set(qs), prefer=[t for t in FLOW_TYPES if t not in kinds], level=lv, fresh=fresh)
            if q is not None and q.id not in qs:
                qs.append(q.id)
                kinds.add(q.type)


def _new_test(user_id: int, subtopic_id: int, st: LessonState, kind: str) -> None:
    """Yangi test: birinchisida attestatsiya savoli, so'ng har tipdan uch daraja (_by_tips). Video darsi — savollar
    takrorlanmaydi (seen); matnli dars — takrorlanishi mumkin. Tipsiz dars: o'z savollaridan TEST_N / TEXT_N ta.
    Oldingi urinish yiqilgan bo'lsa (data.wrong) — faqat xato savollar o'rniga shu tip va darajadagilar (_retry)."""
    rnd = int((st.data or {}).get("round") or 0)
    wrong = [q for q in ((st.data or {}).get("wrong") or []) if isinstance(q, int)]
    qs: list[int] = _retry(user_id, wrong) if wrong else []
    if not qs:
        if rnd == 0:
            att = attestation(subtopic_id)
            if att is not None:
                qs.append(att.id)
                seen.mark(user_id, [att.id])
        types = types_of(subtopic_id)
        if types:
            _by_tips(user_id, types, qs, fresh=kind != "matn")
        elif kind == "matn":
            by_type: dict[str, list[int]] = {}
            for qid, qtype in db.session.execute(select(Question.id, Question.type).where(
                    Question.subtopic_id == subtopic_id, Question.status == "approved", Question.type.in_(FLOW_TYPES),
                    Question.id.not_in(qs or [0]))):
                by_type.setdefault(qtype, []).append(qid)
            qs += _mix(by_type, TEXT_N - len(qs))
        while not types and kind != "matn" and len(qs) < TEST_N:
            q = _pick_own(user_id, subtopic_id, set(qs))
            if q is None:
                break
            qs.append(q.id)
    st.stage, st.done = TEST, False
    now, secs = _now(), _seconds(qs)
    st.data = {"round": rnd + 1, "qs": qs, "ans": [], "kind": kind, "started": now.isoformat(), "retry": bool(wrong and qs),
               "secs": secs, "deadline": (now + timedelta(seconds=secs)).isoformat() if qs else None}


# ---------------- Vaqt ----------------

def _running(data: dict) -> bool:
    """Test boshlangan va hali hamma savolga javob berilmagan."""
    qs = data.get("qs") or []
    return bool(qs) and len(data.get("ans") or []) < len(qs)


def paused(data: dict) -> bool:
    return "left" in data


def left(data: dict) -> int | None:
    """Qolgan soniya; None — vaqtsiz (20.12 dan oldin boshlangan) test."""
    if paused(data):
        return int(data["left"])
    if not data.get("deadline"):
        return None
    return max(0, round((datetime.fromisoformat(data["deadline"]) - _now()).total_seconds()))


def _expire(user_id: int, subtopic_id: int, st: LessonState, grace: int = 0) -> bool:
    """Vaqti tugagan testni yakunlaydi: javobsiz savollar xato («vaqt»). Commit qilmaydi. True — yakunlandi."""
    data = dict(st.data or {})
    if st.done or st.stage != TEST or not _running(data) or paused(data) or not data.get("deadline"):
        return False
    if _now() < datetime.fromisoformat(data["deadline"]) + timedelta(seconds=grace):
        return False
    ans = list(data.get("ans") or [])
    ans += [{"q": q, "ok": False, "dk": False, "mine": None, "v": None, "vaqt": True} for q in data["qs"][len(ans):]]
    st.data = {**data, "ans": ans, "timeout": True}
    _complete(user_id, subtopic_id, st)
    return True


def _complete(user_id: int, subtopic_id: int, st: LessonState) -> None:
    """Hamma savolga javob bor: natija yoziladi, o'tgan bo'lsa dars o'tilgan. Commit qilmaydi."""
    st.data = {**st.data, "rid": _record(user_id, subtopic_id, st.data)}
    if _passed(st.data):
        st.done = True
        _lesson_done(user_id, subtopic_id)


def pause(st: LessonState) -> bool:
    """«Testni to'xtatish» / «Testdan chiqish»: qolgan vaqt saqlanadi. Commit qilmaydi."""
    data = dict(st.data or {})
    if st.done or st.stage != TEST or not _running(data) or paused(data) or not data.get("deadline"):
        return False
    rest = left(data)
    if not rest:
        return False
    data["left"], data["deadline"] = rest, None
    st.data = data
    return True


def resume(st: LessonState) -> bool:
    """Davom ettirish: vaqt qolgan joyidan. Commit qilmaydi."""
    data = dict(st.data or {})
    if st.done or st.stage != TEST or not paused(data):
        return False
    data["deadline"] = (_now() + timedelta(seconds=int(data.pop("left")))).isoformat()
    st.data = data
    return True


def unfinished(user_id: int) -> list[dict]:
    """«Testlar» bo'limi uchun yakunlanmagan dars testlari (vaqti tugaganlari shu yerda yakunlanadi):
    [{"sid", "title", "topic", "i", "n", "left", "paused"}]."""
    from ..models import Subtopic, Topic
    out, changed = [], False
    for st in db.session.scalars(select(LessonState).where(LessonState.user_id == user_id, LessonState.stage == TEST,
                                                           LessonState.done.is_(False)).order_by(LessonState.subtopic_id)):
        data = st.data or {}
        if not _running(data):
            continue
        if _expire(user_id, st.subtopic_id, st):
            changed = True
            continue
        sub = db.session.get(Subtopic, st.subtopic_id)
        topic = db.session.get(Topic, sub.topic_id) if sub else None
        if sub is None or topic is None or not topic.is_published:
            continue
        out.append({"sid": sub.id, "title": sub.title, "topic": topic.title, "i": len(data.get("ans") or []),
                    "n": len(data["qs"]), "left": left(data), "paused": paused(data)})
    if changed:
        db.session.commit()
    return out


def _passed(data: dict) -> bool:
    ans = data.get("ans") or []
    if not ans or len(ans) < len(data.get("qs") or []):
        return False
    right = sum(1 for a in ans if a.get("ok"))
    return right * 100 >= TEXT_PASS * len(ans) if data.get("kind") == "matn" else right == len(ans)


def _order(user_id: int, q: Question, salt: int = 0) -> list[int]:
    """Variantlar tartibi o'quvchi va savol bo'yicha aralashtiriladi (to'g'ri javob doim bir joyda turmasin), qayta ochilganda
    o'zgarmaydi; salt — test raqami (matnli darsda savol qaytsa, variantlar joyi boshqacha)."""
    order = list(range(len((q.data or {}).get("options") or [])))
    random.Random(f"oqim:{user_id}:{q.id}" + (f":{salt}" if salt else "")).shuffle(order)
    return order


def _rorder(user_id: int, q: Question, salt: int = 0) -> list[int]:
    """Moslashtirish: o'ng ustun (javoblar) tartibi — _order kabi barqaror aralash."""
    order = list(range(len((q.data or {}).get("right") or [])))
    random.Random(f"oqim-m:{user_id}:{q.id}:{salt}").shuffle(order)
    return order


def _pairs_text(data: dict, value) -> str:
    """Moslashtirish javobi matn ko'rinishida: «chap — o'ng; …» (tanlanmagani — «—»)."""
    left, right = data.get("left") or [], data.get("right") or []
    return "; ".join(f"{l} — {right[v] if isinstance(v, int) and 0 <= v < len(right) else '—'}"
                     for l, v in zip(left, value or []))


def _snap(q: Question) -> dict:
    """Savol o'quvchiga qanday beriladi: butun son yoki ≤ 3 belgili javob — ochiq (bankdagi savol o'zgarmaydi)."""
    return typed_answer.convert({"type": q.type, "text": q.text, "data": q.data or {}, "answer": q.answer or {}})


def _needs_calc(snap: dict) -> bool:
    """Hisoblanadigan savol: javobi son (ochiq) yoki variantlarining hammasi son."""
    num = typed_answer._NUMBER
    if snap["type"] == "open":
        return bool(num.match(str((snap.get("answer") or {}).get("value") or "")))
    opts = (snap.get("data") or {}).get("options") or []
    return bool(opts) and all(isinstance(o, str) and num.match(o.replace(" ", "")) for o in opts)


def _question(user_id: int, q: Question, salt: int = 0) -> dict:
    snap = _snap(q)
    data = q.data or {}
    out = {"id": q.id, "type": snap["type"], "text": q.text, "media": media.render(data), "image": data.get("image"),
           "table": data.get("table"), "hint": data.get("hint"),
           "calc": _needs_calc(snap)}                                # hisob savoli — yonida kalkulyator
    if snap["type"] in ("single", "multiple"):                   # k — bankdagi indeks (javob shu bilan baholanadi)
        opts = data.get("options") or []
        out["options"] = [{"k": k, "html": media.option(opts[k], data.get("option_view"))} for k in _order(user_id, q, salt)]
    elif snap["type"] == "matching":                             # chap — tartibda, o'ng — aralash; qiymat — asl indeks
        out["left"] = list(data.get("left") or [])
        out["right"] = [{"k": r, "text": data["right"][r]} for r in _rorder(user_id, q, salt)]
    return out


def _solution(user_id: int, q: Question, salt: int = 0) -> dict:
    """Javobdan keyin: to'g'ri javob (o'quvchi ko'rgan harf bilan). Yechim qadamlari testda ko'rsatilmaydi (20.12)."""
    snap = _snap(q)
    data, ans = q.data or {}, snap["answer"]
    if snap["type"] in ("single", "multiple"):
        opts, order = data.get("options") or [], _order(user_id, q, salt)
        right = ", ".join(f"{LETTERS[order.index(k)]}) {opts[k]}" for k in sorted(ans.get("keys", []), key=lambda k: order.index(k) if k in order else 99)
                          if 0 <= k < len(opts))
    elif snap["type"] == "matching":
        right = _pairs_text(data, ans.get("pairs") or [])
    else:
        right = str(ans.get("value", ""))
    return {"right": right}


def _review(user_id: int, q: Question, a: dict, salt: int = 0) -> dict:
    """Natija sahifasi uchun savol tahlili (20.12): barcha variantlar o'quvchi ko'rgan tartibda, har biriga
    right (to'g'ri javob) va mine (o'quvchi tanlagan) belgisi; ochiq savolda mine_text / right_text.
    Tanlangan variantlar saqlangan harflardan (a["mine"], masalan «B» yoki «A, C») tiklanadi."""
    snap = _snap(q)
    item = {"ok": bool(a.get("ok")), "dk": a.get("dk"), "mine": a.get("mine"), "vaqt": bool(a.get("vaqt")),
            "question": _question(user_id, q, salt=salt), **_solution(user_id, q, salt)}
    if snap["type"] in ("single", "multiple"):
        order = _order(user_id, q, salt)
        letters = [x.strip() for x in (a.get("mine") or "").split(",") if x.strip()]
        chosen = {order[LETTERS.index(x)] for x in letters if x in LETTERS and LETTERS.index(x) < len(order)}
        right = set((snap["answer"] or {}).get("keys", []))
        item["options"] = [{**o, "letter": LETTERS[i] if i < len(LETTERS) else "?", "right": o["k"] in right,
                            "chosen": o["k"] in chosen} for i, o in enumerate(item["question"].get("options") or [])]
    elif snap["type"] == "matching":                              # har juftlik: to'g'ri javob va o'quvchi tanlagani
        data, pairs = q.data or {}, (snap["answer"] or {}).get("pairs") or []
        mine = a.get("v") if isinstance(a.get("v"), list) else []
        rights = data.get("right") or []
        name = lambda r: rights[r] if isinstance(r, int) and 0 <= r < len(rights) else None
        item["pairs"] = [{"left": l, "right": name(pairs[i]) if i < len(pairs) else None,
                          "mine": name(mine[i]) if i < len(mine) else None,
                          "ok": i < len(mine) and i < len(pairs) and mine[i] == pairs[i]}
                         for i, l in enumerate(data.get("left") or [])]
    else:
        item["mine_text"], item["right_text"] = a.get("mine") or "", item["right"]
    return item


# ---------------- Ekran ----------------

def screen(user_id: int, subtopic_id: int, origin: str = "") -> dict:
    """Joriy ekran: {"kind", "stage": material|test|result|empty|done, "done", "round", "n", "i", "question"?,
    "results"?, "passed"?, "pct"?, "video"?, "material"?, "next"?}. Test kerak bo'lsa tuziladi (commit qiladi)."""
    from ..models import Subtopic
    from . import video
    sub = db.session.get(Subtopic, subtopic_id)
    st = state(user_id, subtopic_id)
    data = st.data or {}
    out = {"kind": kind_of(sub), "done": st.done, "round": int(data.get("round") or 0), "next": _next_lesson(subtopic_id)}
    out["next_flow"] = bool(out["next"] and with_flow([out["next"]]))
    if st.done and not data.get("qs"):                   # o'tilgan dars (diagnostika yoki eski oqim)
        out["stage"] = "done"
        db.session.commit()
        return out
    if st.stage == MATERIAL and not st.done:
        out["stage"] = "material"
        out["video"] = video.embed(sub.video_url, origin) if out["kind"] == "video" else None
        out["material"] = mat = material(subtopic_id)
        types, failed = types_of(subtopic_id), failed_types(data)
        shown = {p["id"] for p in visible(sub, mat, data)}
        # Tip javoblari shu tipning ko'rinadigan oxirgi materialida; xato qilinmagan tipniki yiqilgandan keyin chiqmaydi
        mat["parts"] = [p for p in lesson_tips.attach(mat["parts"], types) if p["id"] in shown]
        out["failed"] = None
        if failed is not None:
            ids_f = {t.id for t in failed}
            for p in mat["parts"]:
                p["qa"] = [a for a in p["qa"] if a["id"] in ids_f]
            out["failed"] = [f"{tip_letter(i)}. {t.title}" for i, t in enumerate(types) if t.id in ids_f]
        ids = part_ids(sub, mat, data)
        out["parts"], out["read"] = ids, read_ids(data, ids)
        out["no"], out["diag"], out["info"] = lesson_no(sub), diagnosed(user_id, sub.topic_id), test_info(sub, data)
        out["ready"] = bool(with_flow([subtopic_id]))
        db.session.commit()
        return out
    if not data.get("qs") and not st.done:
        _new_test(user_id, subtopic_id, st, out["kind"])
        data = st.data
        out["round"] = data["round"]
    if _expire(user_id, subtopic_id, st):               # vaqt tugagan — natija
        data = st.data
    qs, ans, salt = data.get("qs") or [], data.get("ans") or [], int(data.get("round") or 0)
    out["n"], out["i"], out["test_kind"] = len(qs), len(ans), data.get("kind") or out["kind"]
    out["left"], out["secs"], out["retry"], out["timeout"] = left(data), data.get("secs"), bool(data.get("retry")), bool(data.get("timeout"))
    if not qs:
        out["stage"] = "empty"
    elif len(ans) < len(qs) and paused(data):
        out["stage"] = "paused"
    elif len(ans) < len(qs):
        q = db.session.get(Question, qs[len(ans)])
        if q is None:                                     # savol o'chirilgan — test qaytadan
            st.data = {"round": max(0, out["round"] - 1)}
            db.session.commit()
            return screen(user_id, subtopic_id, origin)
        from . import objections as ob
        out["stage"], out["question"] = "test", _question(user_id, q, salt=salt)
        out["ref"], out["objected"] = ob.lesson_ref(subtopic_id, q.id), q.id in ob.lesson_sent(user_id, [q.id])   # 22.12: e'tiroz test paytida
    else:
        out["stage"] = "result"
        out["passed"] = _passed(data)
        out["pct"] = round(100 * sum(1 for a in ans if a.get("ok")) / len(ans))
        res = []
        from . import objections as ob
        from . import solutions
        sent = ob.lesson_sent(user_id, [a["q"] for a in ans])
        for a in ans:
            q = db.session.get(Question, a["q"])
            if q is not None:                   # 21.12: natijadagi savolga e'tiroz — "dars:<kichik mavzu>:<savol>"
                res.append({**_review(user_id, q, a, salt), "ref": ob.lesson_ref(subtopic_id, q.id), "objected": q.id in sent,
                            "solve": None if a.get("ok") else solutions.lesson_ref(user_id, a, salt)})
        out["results"] = res
    db.session.commit()
    return out


def _next_lesson(subtopic_id: int) -> int | None:
    """Mavzudagi keyingi dars (tartib bo'yicha) — «Keyingi darsga» havolasi uchun."""
    from ..models import Subtopic
    sub = db.session.get(Subtopic, subtopic_id)
    return db.session.scalar(select(Subtopic.id).where(Subtopic.topic_id == sub.topic_id, Subtopic.code.not_like("%.K"),
                                                       (Subtopic.position > sub.position)
                                                       | ((Subtopic.position == sub.position) & (Subtopic.id > sub.id)))
                             .order_by(Subtopic.position, Subtopic.id).limit(1)) if sub else None


def _value(qtype: str, form, n: int = 0) -> object:
    """Formadan javob. matching: m0..m{n-1} — har chap band uchun o'ng ustundagi asl indeks (tanlanmagani None)."""
    if qtype == "matching":
        out = [int(v) if str(v := form.get(f"m{i}") or "").isdigit() else None for i in range(n)]
        return out if any(v is not None for v in out) else None
    if qtype == "single":
        v = form.get("v")
        return int(v) if v is not None and str(v).isdigit() else None
    if qtype == "multiple":
        return sorted({int(x) for x in form.getlist("v") if str(x).isdigit()}) or None
    v = (form.get("v") or "").strip()
    return v or None


def grade_answer(user_id: int, q: Question, form, salt: int) -> dict:
    """Formadagi javobni baholaydi: {"q", "ok", "dk", "mine" (o'quvchi ko'rgan harf yoki matn), "v"}. Bazaga yozmaydi."""
    snap = _snap(q)
    qtype = snap["type"]
    dk = form.get("dk") == "1"
    value = None if dk else _value(qtype, form, len((snap.get("data") or {}).get("left") or []))
    ok = not dk and scoring.grade(qtype, snap["answer"], value) == 100     # moslashtirish ham — faqat hammasi to'g'ri
    mine = None
    if not dk and value is not None and qtype == "matching":
        mine = _pairs_text(snap.get("data") or {}, value)
    elif not dk and value is not None:
        order = _order(user_id, q, salt)            # o'quvchi ko'rgan harf (variantlar aralashtirilgan)
        letter = lambda k: LETTERS[order.index(k)] if k in order and order.index(k) < len(LETTERS) else "?"
        mine = ", ".join(letter(i) for i in value) if qtype == "multiple" else (
            letter(value) if qtype == "single" and isinstance(value, int) else str(value))
    return {"q": q.id, "ok": ok, "dk": dk, "mine": mine, "v": value}


# ---------------- Harakatlar ----------------

def act(user_id: int, subtopic_id: int, form) -> None:
    """Forma: action = test (materialdan testga) | javob (v yoki dk=1) | material (natijadan darsni qayta o'qish/video) |
    pauza («Testni to'xtatish») | chiqish («Testdan chiqish» — ham vaqtni to'xtatadi) | davom (to'xtatilgan testni davom
    ettirish). Bosqichdan tashqari harakat e'tiborsiz (ikki marta bosish, eski sahifa)."""
    from ..models import Subtopic
    st = state(user_id, subtopic_id)
    data = dict(st.data or {})
    qs, ans = list(data.get("qs") or []), list(data.get("ans") or [])
    action = form.get("action")
    if action == "test":
        sub = db.session.get(Subtopic, subtopic_id)
        ids = part_ids(sub, data=data)
        if st.stage == MATERIAL and not st.done and len(read_ids(data, ids)) == len(ids):   # 22.12: avval hamma material
            _new_test(user_id, subtopic_id, st, kind_of(sub))
            db.session.commit()
        return
    if action == "material":
        if st.stage == TEST and not st.done and qs and len(ans) == len(qs) and not _passed(data):
            # Keyingi urinish (20.12) — faqat shu testdagi xato / «Bilmayman» savollar (yoki shu turdagilar)
            st.stage, st.data = MATERIAL, {"round": int(data.get("round") or 0), "wrong": [a["q"] for a in ans if not a.get("ok")]}
            db.session.commit()
        return
    if action in ("pauza", "chiqish", "davom"):
        if not _expire(user_id, subtopic_id, st):
            (resume if action == "davom" else pause)(st)
        db.session.commit()
        return
    if action != "javob" or st.done or st.stage != TEST or len(ans) >= len(qs) or paused(data):
        return
    if _expire(user_id, subtopic_id, st, grace=GRACE):   # javob vaqt tugagandan keyin keldi
        db.session.commit()
        return
    if form.get("q") and str(form.get("q")) != str(qs[len(ans)]):      # boshqa savolning eski formasi
        return
    q = db.session.get(Question, qs[len(ans)])
    if q is None:
        return
    ans.append(grade_answer(user_id, q, form, int(data.get("round") or 0)))
    st.data = {**data, "ans": ans}
    if len(ans) == len(qs):
        _complete(user_id, subtopic_id, st)
    db.session.commit()


def _record(user_id: int, subtopic_id: int, data: dict) -> int:
    """Yakunlangan dars testi (20.12): «Natijalarim»ga urinish (kind = oqim), xato javoblar — «Xatolar analitikasi»ga,
    savol statistikasi yangilanadi. Darsning o'tilgani/foizi dars oqimining o'zida (lesson_states) — bu yozuv unga ta'sir
    qilmaydi (kind = lesson emas: o'tish chegarasi boshqa). Commit qilmaydi; urinish id'si qaytadi."""
    from datetime import datetime, timezone
    import uuid
    from ..models import AttemptItem, Subtopic, TestAttempt
    from . import progress as pr
    sub = db.session.get(Subtopic, subtopic_id)
    ans = data.get("ans") or []
    qs = {q.id: q for q in db.session.scalars(select(Question).where(Question.id.in_([a["q"] for a in ans])))}
    items, snaps = [], {}
    for i, a in enumerate(ans):
        q = qs.get(a["q"])
        if q is None:
            continue
        v = None if a.get("dk") else a.get("v")
        items.append(AttemptItem(position=i, question_id=q.id, question_version=q.version,
                                 answer=None if v is None else {"v": v}, score=100 if a.get("ok") else 0))
        snaps[i] = (_snap(q), q.subtopic_id, sub.topic_id)
    now = datetime.now(timezone.utc)
    pct = scoring.percent([it.score for it in items])
    att = TestAttempt(user_id=user_id, kind="oqim", status="submitted", topic_id=sub.topic_id, subtopic_id=subtopic_id,
                      total=len(items), client_uuid=uuid.uuid4(), settings_snapshot={"typed": True, "lesson_kind": data.get("kind")},
                      score_pct=pct, correct=sum(it.score for it in items) / 100, decision=scoring.decision(int(pct)),
                      started_at=data.get("started") and datetime.fromisoformat(data["started"]) or now, finished_at=now)
    att.items = items
    db.session.add(att)
    db.session.flush()
    pr._errors(att, snaps)
    pr._stats(att)
    return att.id


def _lesson_done(user_id: int, subtopic_id: int) -> None:
    """Test to'liq to'g'ri: dars o'zlashtirilgan, qayta o'rganish belgisi olinadi."""
    from ..models import Subtopic
    from . import progress as pr
    sub = db.session.get(Subtopic, subtopic_id)
    p = pr._row(user_id, sub.topic_id)
    p.flags = sorted({*(f for f in (p.flags or []) if f != f"{pr.REDO_FLAG}{subtopic_id}"), f"{pr.LESSON_FLAG}{subtopic_id}"})
    if p.status == "none":
        p.status = "learn"
    pr._lesson_pct(user_id, sub.topic_id, p)


def passed_pcts(user_id: int) -> dict[int, int]:
    """O'tilgan darslar testining o'zlashtirish foizi: {dars: foiz} (o'quv rejada ko'rsatish uchun, 20.12)."""
    out = {}
    for r in db.session.scalars(select(LessonState).where(LessonState.user_id == user_id, LessonState.done.is_(True))):
        ans = (r.data or {}).get("ans") or []
        if ans:
            out[r.subtopic_id] = round(100 * sum(1 for a in ans if a.get("ok")) / len(ans))
    return out


def progress(user_id: int, subtopic_ids) -> dict[int, dict]:
    """Mavzu sahifasi uchun: {dars: {"done", "round", "stage"}} — boshlangan darslar."""
    ids = list(subtopic_ids)
    if not ids:
        return {}
    rows = db.session.scalars(select(LessonState).where(LessonState.user_id == user_id, LessonState.subtopic_id.in_(ids)))
    return {r.subtopic_id: {"done": r.done, "round": int((r.data or {}).get("round") or 0), "stage": r.stage} for r in rows}

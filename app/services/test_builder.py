"""Test turlari: qaysi testga qaysi kichik mavzulardan nechta savol tushadi.

| Tur        | Savollar                                                                                   |
|------------|--------------------------------------------------------------------------------------------|
| lesson     | Bitta kichik mavzudan 3 ta (B1); dars oqimida — har masala turidan bittadan, turlar tugagach |
| topic      | 2 × darslar soni (xato qilinganlardan); dars oqimida — har darsning har tipidan Oson, O'rta, Qiyin (22.12); < 90% — keyingisi faqat xato darslardan |
| daily      | 5 ta, faqat o'zlashtirilgan darslardan: avval xato qilinganlari, keyin o'rganilayotgan mavzu darslari |
| errors     | tanlangan sonda, faqat xato qilingan (hali tuzatilmagan) kichik mavzulardan                  |
| interim    | rejadagi navbatdagi 3 mavzu (uchalasi o'zlashtirilgan), har kichik mavzudan har bosqichda 1 ta (bosqichli)        |
| weekly     | o'zlashtirilgan mavzulardan 20 ta (bosqichli)                                                |
| monthly    | o'zlashtirilgan mavzulardan 30 ta (bosqichli)                                                |
| optional   | tanlangan mavzulardan 10/20/30 ta (bosqichli); o'zlashtirish foiziga ta'sir qilmaydi         |
| diagnostic | har mavzudan har bosqichda 1 ta: oson → o'rta (to'g'rilar) → qiyin (to'g'rilar); 3/3 — rejadan chiqadi |
| final      | hamma mavzu o'zlashtirilgach, 35 ta (exam_n) — bo'lim kvotasi va dolzarblik bo'yicha (bosqichli) |
| exam       | 35 ta: 30 bitta javobli + 5 moslashtirish (spetsifikatsiya), 120 daqiqa — kvota va dolzarblik |

Soni berilgan testlar (exam, final, weekly, monthly, optional) savollarni `by_relevance` bilan taqsimlaydi: bo'limlarga
rasmiy kvota nisbatida, bo'lim ichida darsga dolzarblik vazni bilan (13g).

Bosqichli test: oson → o'rta → qiyin. Mavzu shu bosqichda < 70% — keyingisiga o'tmaydi; 70–89% — o'tadi, darslarini
takrorlash tavsiya etiladi; ≥ 90% — tavsiyasiz o'tadi (attempts._stage_verdict).
weight = 0 bo'lgan kichik mavzudan savol olinmaydi (dars testidan tashqari).

Takroriy savol berilmaydi: reja foydalanuvchiga berilmagan savollar va shablon generator imkoniyatidan tuziladi. Yetmasa
test qisqaroq bo'ladi, umuman qolmasa — Unavailable.
"""
import math
import random
from dataclasses import dataclass, field

from flask_babel import gettext as _
from sqlalchemy import func, or_, select, true

from ..extensions import db
from ..models import (ErrorItem, Question, Section, Subtopic, TestAttempt, Topic, UserTopicProgress)
from . import attempts as at
from . import generator, seen
from . import settings as conf
from .scoring import PASS_MIN
from .typed_answer import of_types

STAGED = {"diagnostic", "interim", "weekly", "optional", "monthly", "final"}
# Ixtiyoriy testlar faqat o'zlashtirilgan mavzulardan: bunday mavzu bo'lmaguncha ochilmaydi
OPTIONAL = {"exam", "weekly", "optional", "errors"}
MANDATORY = {"lesson", "topic", "daily", "interim", "monthly", "final"}
MASTERED = ("done", "solid")
DIFFICULTIES = ("easy", "medium", "hard")
LESSON_N = 3                # qolgan sonlar — admin sozlamalari (services/settings.py)


class Unavailable(ValueError):
    """Testni hozir tuzib bo'lmaydi (sabab — foydalanuvchiga ko'rsatiladigan matn)."""


@dataclass
class Spec:
    kind: str
    parts: list[list[at.Picked]]                 # bosqichlar (bosqichsiz testda bitta)
    levels: list[str | None] = field(default_factory=lambda: [None])
    topic_id: int | None = None
    subtopic_id: int | None = None
    seconds: int | None = None                   # berilmasa — savollarning time_limit_s yig'indisi
    settings: dict = field(default_factory=dict)


def allocate(n: int, order: list, avail: dict) -> dict:
    """n ta o'rinni order bo'yicha navbat bilan taqsimlaydi; hech biri avail dan oshmaydi. Yetmasa — borincha."""
    got = {k: 0 for k in order}
    left = min(n, sum(avail.get(k, 0) for k in got))
    while left > 0:
        for k in got:
            if left and got[k] < avail.get(k, 0):
                got[k] += 1
                left -= 1
    return {k: v for k, v in got.items() if v}


def _largest_remainder(n: int, shares: dict, cap: dict) -> dict:
    """n ni shares nisbatida butun sonlarga bo'ladi (eng katta qoldiq), hech biri cap dan oshmaydi; sig'magani
    qolganlarga yana o'sha nisbatda o'tadi. Ulushlar musbat."""
    got = {k: 0 for k in shares}
    left = min(n, sum(cap.get(k, 0) for k in shares))
    while left > 0:
        open_ = [k for k in shares if got[k] < cap.get(k, 0)]
        total = sum(shares[k] for k in open_)
        exact = {k: left * shares[k] / total for k in open_}
        add = {k: min(int(exact[k]), cap[k] - got[k]) for k in open_}
        rest = left - sum(add.values())
        for k in sorted(open_, key=lambda k: exact[k] - int(exact[k]), reverse=True):
            if rest and got[k] + add[k] < cap[k]:
                add[k] += 1
                rest -= 1
        for k, v in add.items():
            got[k] += v
        left -= sum(add.values())
    return {k: v for k, v in got.items() if v}


def by_relevance(n: int, avail: dict[int, int], rng: random.Random | None = None,
                 less: dict[int, int] | None = None) -> dict[int, int]:
    """Dolzarblik vazni (13g): n savol avval bo'limlarga rasmiy kvota nisbatida (sections.quota — spetsifikatsiya
    taqsimoti; savoli yetmagan bo'limning qolgani boshqalarga o'tadi), bo'lim ichida esa har savol tasodifiy darsga
    tushadi — ehtimoli 1 + α × dolzarblik (α = relevance_pct / 100, subtopics.relevance 0–100). Avval turli darslar:
    bo'limning hamma darsi bir martadan olinmaguncha dars takrorlanmaydi (aylanalar). Kontent tartibidagi
    navbat bilan taqsimlash birinchi darslarni ustun qo'yardi; bu yerda bo'limlar teng emas, rasmiy ulushda.
    less — {bo'lim id: n}: kvotadan ayiriladi (attestatsiya testida Y2 moslashtirish o'rni alohida olinadi)."""
    if not avail or n <= 0:
        return {}
    rng = rng or random.Random()
    alpha = conf.get("relevance_pct") / 100
    rows = db.session.execute(select(Subtopic.id, Section.id, Section.quota, Subtopic.relevance)
                              .join(Topic, Topic.id == Subtopic.topic_id).join(Section, Section.id == Topic.section_id)
                              .where(Subtopic.id.in_(list(avail)))).all()
    members: dict[int, list[int]] = {}
    quota, weight = {}, {}
    for sid, sec, q, rel in rows:
        members.setdefault(sec, []).append(sid)
        quota[sec] = q or 1                          # kvotasiz (qo'lda yaratilgan) bo'lim — teng ulush
        weight[sid] = 1 + alpha * (rel or 0) / 100
    cap = {s: sum(avail[x] for x in xs) for s, xs in members.items()}
    for sec, k in (less or {}).items():
        if sec in quota:
            quota[sec] -= k
    main = {s: q for s, q in quota.items() if q > 0}
    per_section = _largest_remainder(n, main, cap) if main else {}
    short = n - sum(per_section.values())
    if short > 0:                                    # kvotali bo'limlarda savol yetmadi — qolganlaridan teng
        rest = {s: 1 for s in members if cap[s] > per_section.get(s, 0)}
        extra = _largest_remainder(short, rest, {s: cap[s] - per_section.get(s, 0) for s in rest}) if rest else {}
        for sec, k in extra.items():
            per_section[sec] = per_section.get(sec, 0) + k
    plan: dict[int, int] = {}
    for sec, m in per_section.items():
        left, used = {x: avail[x] for x in members[sec]}, set()
        for _i in range(m):
            pool = [x for x, c in left.items() if c > 0 and x not in used]
            if not pool:                     # bo'limning hamma darsi bir martadan olindi — yangi aylana
                used.clear()
                pool = [x for x, c in left.items() if c > 0]
            x = rng.choices(pool, weights=[weight[p] for p in pool])[0]
            plan[x] = plan.get(x, 0) + 1
            left[x] -= 1
            used.add(x)
    return {s: plan[s] for s in avail if s in plan}       # kontent tartibida


def _exam(user_id: int, mastered: set[int]) -> list[at.Picked]:
    """Attestatsiya testi spetsifikatsiya tarkibida: Y2 (moslashtirish) — o'z bo'limlaridan (II, VI, IX, XI, XII da
    bittadan; exam_n boshqacha bo'lsa — nisbatda), qolgani Y1 (bitta javobli) — bo'lim kvotasidan Y2 o'rni ayirilib.
    Moslashtirish savoli oynada 4 ta moslik kombinatsiyasi bo'lib chiqadi (attempts.exam_combos), baholash — to'liq
    to'g'ri yoki 0 (scoring.grade_in). Bo'limda moslashtirish savoli bo'lmasa — o'rniga bitta javobli."""
    from .spec_catalog import match_quota
    n = conf.get("exam_n")
    single = {s: c for s, c in _available(user_id, types=("single",)).items() if s in mastered}
    match = {s: c for s, c in _available(user_id, types=("matching",)).items() if s in mastered}
    y2, total = match_quota()
    secs = dict(db.session.execute(select(Subtopic.id, Section.id).join(Topic, Topic.id == Subtopic.topic_id)
                                   .join(Section, Section.id == Topic.section_id)
                                   .where(Subtopic.id.in_(list(match)), Section.code.in_(list(y2)))).all()) if match and y2 else {}
    codes = dict(db.session.execute(select(Section.id, Section.code).where(Section.id.in_(set(secs.values())))).all()) if secs else {}
    want = round(sum(y2.values()) * n / total)
    cap = {}
    for sid, sec in secs.items():
        cap[sec] = cap.get(sec, 0) + match[sid]
    # Bo'limga o'z ulushidan ko'p Y2 tushmasin (savoli bor yagona bo'lim beshalasini olmasin)
    cap = {sec: min(c, math.ceil(y2[codes[sec]] * n / total)) for sec, c in cap.items()}
    slots = _largest_remainder(want, {sec: y2[codes[sec]] for sec in cap}, cap) if want and cap else {}
    match_plan: dict[int, int] = {}
    for sec, k in slots.items():
        match_plan.update(by_relevance(k, {s: match[s] for s, x in secs.items() if x == sec}))
    single_plan = by_relevance(n - sum(match_plan.values()), single, less=slots)
    picked = _by_difficulty(user_id, single_plan) + at.pick_questions(user_id, match_plan, types=("matching",))
    order = {sid: i for i, sid in enumerate(_content_order({p.subtopic_id for p in picked}))}
    return sorted(picked, key=lambda p: order[p.subtopic_id])       # bo'limlar tartibida, Y2 o'z bo'limi ichida


LEVELS = ("easy", "medium", "hard")
APPLY = "Qo'llash"            # spetsifikatsiyada bo'lim darajasi: «Bilish» yoki «Qo'llash»


def exam_mix(n: int) -> dict[str, int]:
    """Attestatsiya testi Y1 qismining qiyinlik taqsimoti — haqiqiy attestatsiya savollari (darslar boshidagi, sig
    «oqim:…:att») qiyinligi nisbatida (09.12: avval bankdagi nisbat chiqib, test asosan oson savollardan iborat edi)."""
    rows = dict(db.session.execute(select(Question.difficulty, func.count()).where(
        Question.sig.like("oqim:%:att"), Question.status == "approved").group_by(Question.difficulty)).all())
    shares = {d: rows[d] for d in LEVELS if rows.get(d)}
    return _largest_remainder(n, shares, {d: n for d in shares}) if shares else {}


def _by_difficulty(user_id: int, plan: dict[int, int]) -> list[at.Picked]:
    """Y1 savollari reja bo'yicha, qiyinligi exam_mix nisbatida: o'rta va qiyin o'rinlar avval spetsifikatsiyada
    «Qo'llash» darajali bo'limlarga. Biror qiyinlikda savol yetmasa — o'sha darsdan boshqa qiyinlikdagisi."""
    from .spec_catalog import load_catalog
    slots = [sid for sid, k in plan.items() for _ in range(k)]
    mix = exam_mix(len(slots))
    if not mix:
        return at.pick_questions(user_id, plan, types=("single",))
    level = {str(b["kod"]): b.get("daraja") for b in load_catalog()["bolimlar"]}
    sec = dict(db.session.execute(select(Subtopic.id, Section.code).join(Topic, Topic.id == Subtopic.topic_id)
                                  .join(Section, Section.id == Topic.section_id).where(Subtopic.id.in_(list(plan)))).all())
    random.shuffle(slots)
    slots.sort(key=lambda sid: level.get(str(sec.get(sid))) != APPLY)          # «Qo'llash» o'rinlari oldinda
    want: dict[str, dict[int, int]] = {d: {} for d in LEVELS}
    i = 0
    for d in ("hard", "medium", "easy"):
        for sid in slots[i:i + mix.get(d, 0)]:
            want[d][sid] = want[d].get(sid, 0) + 1
        i += mix.get(d, 0)
    picked: list[at.Picked] = []
    for d in LEVELS:
        picked += at.pick_questions(user_id, want[d], d, types=("single",))
    have = {p.question_id for p in picked}
    short = {sid: k - sum(1 for p in picked if p.subtopic_id == sid) for sid, k in plan.items()}
    for d in ("medium", "easy", "hard"):                                       # yetmagan o'rinlar
        need = {sid: k for sid, k in short.items() if k > 0}
        if not need:
            break
        for p in at.pick_from_bank(user_id, {sid: k + len(have) for sid, k in need.items()}, d, ("single",)):
            if p.question_id not in have and short[p.subtopic_id] > 0:
                picked.append(p)
                have.add(p.question_id)
                short[p.subtopic_id] -= 1
    need = {sid: k for sid, k in short.items() if k > 0}
    if need:              # bankda yo'q — istalgan qiyinlikda generator yoki AI zahirasidan (test 35 tadan kam bo'lmasin)
        for p in at.pick_questions(user_id, need, types=("single",)):
            if p.question_id not in have and short[p.subtopic_id] > 0:
                picked.append(p)
                have.add(p.question_id)
                short[p.subtopic_id] -= 1
    return picked


def _content_order(sids: set[int]) -> list[int]:
    return list(db.session.scalars(select(Subtopic.id).join(Topic, Topic.id == Subtopic.topic_id)
                                   .join(Section, Section.id == Topic.section_id).where(Subtopic.id.in_(list(sids)))
                                   .order_by(Section.position, Section.id, Topic.position, Topic.id, Subtopic.position, Subtopic.id)))


def _available(user_id: int, *, difficulty=None, types=None) -> dict[int, int]:
    """{kichik mavzu: yangi savollar soni + generator imkoniyati}, kontent tartibida.

    Nashr qilingan mavzular, weight > 0 va tasdiqlangan (yoki AI zahirasida) savoli bor kichik mavzular; hech narsa
    qolmagani kirmaydi."""
    fits = [c for c in (Question.difficulty == difficulty if difficulty else None,
                        of_types(types) if types else None) if c is not None]
    new = func.count(Question.id).filter(seen.is_new(user_id), *(fits or [true()]))
    q = (select(Subtopic.id, Subtopic.generators, new)
         .join(Question, Question.subtopic_id == Subtopic.id).join(Topic, Topic.id == Subtopic.topic_id)
         .join(Section, Section.id == Topic.section_id)
         .where(or_(Question.status == "approved", seen.ai_reserve()), Topic.is_published.is_(True), Subtopic.weight > 0)
         .group_by(Subtopic.id, Section.id, Topic.id)
         .order_by(Section.position, Section.id, Topic.position, Topic.id, Subtopic.position, Subtopic.id))
    counts = {sid: n + generator.capacity(names, difficulty, types) for sid, names, n in db.session.execute(q)}
    return {sid: n for sid, n in counts.items() if n}


def _subtopics_of(topic_ids) -> set[int]:
    return set(db.session.scalars(select(Subtopic.id).where(Subtopic.topic_id.in_(list(topic_ids)))))


def _mastered(user_id: int, limit: int | None = None) -> list[int]:
    return list(db.session.scalars(
        select(UserTopicProgress.topic_id).where(UserTopicProgress.user_id == user_id,
                                                 UserTopicProgress.status.in_(MASTERED))
        .order_by(UserTopicProgress.updated_at.desc()).limit(limit)))


def mastered_lessons(user_id: int) -> set[int]:
    """O'zlashtirilgan darslar: o'zlashtirilgan mavzularning hamma darsi, dars testi ≥ 70% topshirilgan yoki diagnostikada
    o'tilgan darslar; mavzu testidan keyin qayta o'tiladigan («qayta:») darslar kirmaydi (kunlik test, talab 06.12)."""
    from .progress import redo, skipped
    out = set(_subtopics_of(_mastered(user_id)))
    out |= set(db.session.scalars(
        select(TestAttempt.subtopic_id).where(TestAttempt.user_id == user_id, TestAttempt.kind == "lesson",
                                              TestAttempt.status == "submitted", TestAttempt.subtopic_id.is_not(None))
        .group_by(TestAttempt.subtopic_id).having(func.max(TestAttempt.score_pct) >= PASS_MIN)))
    for row in db.session.scalars(select(UserTopicProgress).where(UserTopicProgress.user_id == user_id)):
        out |= skipped(row)
        out -= redo(row)
    return out


def weak_subtopics(user_id: int, topic_id: int | None = None) -> list[int]:
    """Tuzatilmagan xatolari bor kichik mavzular, eng ko'p xatodan boshlab."""
    q = (select(ErrorItem.subtopic_id).where(ErrorItem.user_id == user_id)
         .group_by(ErrorItem.subtopic_id).order_by(func.count().desc(), ErrorItem.subtopic_id))
    if topic_id:
        q = q.join(Subtopic, Subtopic.id == ErrorItem.subtopic_id).where(Subtopic.topic_id == topic_id)
    return list(db.session.scalars(q))


def current_topic(user_id: int) -> int | None:
    """Rejada hali o'zlashtirilmagan birinchi mavzu (savoli bor)."""
    return db.session.scalar(
        select(Topic.id).join(Section, Section.id == Topic.section_id)
        .outerjoin(UserTopicProgress, (UserTopicProgress.topic_id == Topic.id) & (UserTopicProgress.user_id == user_id))
        .where(Topic.is_published.is_(True),
               func.coalesce(UserTopicProgress.status, "none").not_in(MASTERED),
               select(Question.id).join(Subtopic, Subtopic.id == Question.subtopic_id)
               .where(Subtopic.topic_id == Topic.id, Question.status == "approved").exists())
        .order_by(Section.position, Section.id, Topic.position, Topic.id).limit(1))


def current_lesson(user_id: int) -> int | None:
    """Joriy mavzudagi dars testi hali topshirilmagan (< 70%) birinchi dars."""
    from .catalog import lesson_scores, lessons_by_topic
    tid = current_topic(user_id)
    if tid is None:
        return None
    from .progress import redo, skipped
    row = db.session.get(UserTopicProgress, (user_id, tid))
    scores, done, again = lesson_scores(user_id, tid), skipped(row), redo(row)
    subs = [x["id"] for x in lessons_by_topic(tid).get(tid, []) if x["testable"]]
    return next((s for s in subs if s in again or (s not in done and scores.get(s, 0) < PASS_MIN)), subs[0] if subs else None)


def _per_topic(avail: dict[int, int], topics: set[int] | None = None, rng: random.Random | None = None) -> dict[int, int]:
    """Har mavzudan bitta savol: mavzu darslaridan biri, ehtimoli 1 + α × dolzarblik (diagnostika). topics — faqat shu
    mavzular (oldingi bosqichda savoli bor mavzular)."""
    rng = rng or random.Random()
    alpha = conf.get("relevance_pct") / 100
    by_topic: dict[int, list[tuple[int, float]]] = {}
    for sid, tid, rel in db.session.execute(select(Subtopic.id, Subtopic.topic_id, Subtopic.relevance)
                                            .where(Subtopic.id.in_(list(avail)))):
        if topics is None or tid in topics:
            by_topic.setdefault(tid, []).append((sid, 1 + alpha * (rel or 0) / 100))
    chosen = {rng.choices([x for x, _w in xs], weights=[w for _x, w in xs])[0] for xs in by_topic.values()}
    return {sid: 1 for sid in avail if sid in chosen}                       # kontent tartibida


def _diagnostic_parts(user_id: int) -> tuple[list, list]:
    """Diagnostika: 1-bosqich — har mavzudan bitta oson savol, 2-bosqich — o'rta, 3-bosqich — qiyin. Keyingi bosqichga
    faqat oldingisida savoli bo'lgan mavzular kiradi; xato yoki «Bilmayman» bo'lgan mavzu u yerda to'xtaydi
    (attempts._next_stage: bosqichda < 70% — keyingi bosqich savollari o'tkazib yuboriladi)."""
    topic_of = dict(db.session.execute(select(Subtopic.id, Subtopic.topic_id)).all())
    parts, levels, allowed = [], [], None
    for d in DIFFICULTIES:
        plan = _per_topic(_available(user_id, difficulty=d), allowed)
        picked = at.pick_questions(user_id, plan, d) if plan else []
        if not picked:
            break
        parts.append(picked)
        levels.append(d)
        allowed = {topic_of[p.subtopic_id] for p in picked}
    return parts, levels


def _staged(user_id, subtopics: set[int] | None, *, n: int | None) -> tuple[list, list]:
    """Bosqichlar: n berilsa — jami n ta savol bosqichlarga teng bo'linadi, aks holda har kichik mavzudan 1 ta."""
    avail = {d: {s: c for s, c in _available(user_id, difficulty=d).items() if subtopics is None or s in subtopics}
             for d in DIFFICULTIES}
    if n is None:
        plans = {d: {s: 1 for s in a} for d, a in avail.items()}
    else:
        quota = allocate(n, list(DIFFICULTIES), {d: sum(a.values()) for d, a in avail.items()})
        plans = {d: by_relevance(quota.get(d, 0), a) for d, a in avail.items()}
    parts, levels = [], []
    for d in DIFFICULTIES:
        picked = at.pick_questions(user_id, plans[d], d)
        if picked:
            parts.append(picked)
            levels.append(d)
    return parts, levels


def by_level(user_id: int, sids: list[int]) -> list[at.Picked]:
    """Mavzu testi (22.12): har darsning har tipidan Oson, O'rta va Qiyin — bittadan. Katakda (tip × daraja) navbat: ko'rilmagan
    savol → AI zahirasi yoki generator → qo'shni darajadagi ko'rilmagani → eng oldin ko'rilgani. Materialda yechib
    ko'rsatilgan namuna — boshqasi bo'lmasa. Darslar, tiplar va darajalar tartibida."""
    from ..models import ProblemType
    from . import lesson_flow as lf
    from . import lesson_tips
    types = db.session.scalars(select(ProblemType).join(Subtopic, Subtopic.id == ProblemType.subtopic_id)
                               .where(ProblemType.subtopic_id.in_(sids), ProblemType.is_draft.is_(False))
                               .order_by(Subtopic.position, Subtopic.id, ProblemType.position, ProblemType.id)).all()
    rows: dict[int, list] = {}
    for r in db.session.execute(
            select(Question, seen.is_new(user_id).label("new"), seen.last_seen(user_id).label("last"))
            .where(Question.ptype_id.in_([t.id for t in types]), Question.status == "approved",
                   Question.type.in_(lf.FLOW_TYPES)).order_by(Question.id)):
        rows.setdefault(r.Question.ptype_id, []).append(r)
    out: list[at.Picked] = []
    have: set[int] = set()

    def add(q) -> None:
        have.add(q.id)
        out.append(at.Picked(q.id, q.version, q.subtopic_id, q.type, q.time_limit_s or at.DEFAULT_SECONDS))
    for pt in types:
        mine = rows.get(pt.id, [])
        shown = {q.id for q in lesson_tips.samples(pt, [r.Question for r in mine])}

        def fresh(levels, sample=False):
            for lv in levels:
                got = [r.Question for r in mine if r.new and r.Question.difficulty == lv and r.Question.id not in have
                       and (r.Question.id in shown) == sample]
                if got:
                    return random.choice(got)
            return None
        for lv in lf.LEVELS:
            q = fresh([lv]) or fresh([lv], sample=True)
            if q is None and pt.generator:
                made = generator.make(pt.subtopic_id, 1, lv, names=[pt.generator], ptype_id=pt.id)
                q = made[0] if made else None
            if q is None and (row := _type_reserve(user_id, pt.id, have, lv)) is not None:
                q = db.session.get(Question, row.id)
            q = q or fresh(lf.NEAR[lv])
            if q is None:
                old = [r for r in mine if r.Question.id not in have]
                old.sort(key=lambda r: (r.Question.difficulty != lv, r.last is not None, r.last.timestamp() if r.last else 0, random.random()))
                q = old[0].Question if old else None
            if q is not None:
                add(q)
    _ask_ai(user_id, [t for t in types if not t.generator], have)
    covered = {p.subtopic_id for p in out}
    for sid in sids:
        if sid in covered:
            continue
        q = lf._pick_own(user_id, sid, have)              # 20.12: tipida savol yo'q dars — o'z tasdiqlangan savolidan
        if q is not None:
            add(q)
    return out


def _by_type(user_id: int, sids: list[int], at_least: int = 0) -> list[at.Picked]:
    """Dars oqimi (masala turlari) darslari uchun: har turdan bitta yangi savol — bankdan, bo'lmasa turning generatori.
    at_least (dars testi, 08.12): savollar kamida shuncha — qo'shimchasi avval dars attestatsiya savoli turidan
    (data.att.tur), keyin qolgan turlardan navbat bilan."""
    from ..models import ProblemType
    from . import lesson_flow as lf
    picked: list[at.Picked] = []
    types = db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id.in_(sids), ProblemType.is_draft.is_(False))
                               .order_by(ProblemType.subtopic_id, ProblemType.position, ProblemType.id)).all()
    have: set[int] = set()
    order = list(types)
    if at_least and len(sids) == 1:
        att = lf.attestation(sids[0])
        tur = ((att.data or {}).get("att") or {}).get("tur") if att is not None else None
        if isinstance(tur, int) and 0 <= tur < len(types):
            order = [types[tur]] + [t for t in types if t is not types[tur]]
    queue = list(types)
    while len(queue) < len(types) + max(0, at_least - len(types)) and order:
        queue += order                                # qo'shimcha savollar: attestatsiya turi birinchi
    queue = queue[:max(len(types), at_least)]
    for pt in queue:
        row = db.session.execute(
            select(Question.id, Question.version, Question.type, Question.time_limit_s)
            .where(Question.ptype_id == pt.id, Question.status == "approved", seen.is_new(user_id),
                   Question.id.not_in(have) if have else true())
            .order_by(func.random()).limit(1)).first()
        if row is not None:
            picked.append(at.Picked(row.id, row.version, pt.subtopic_id, row.type, row.time_limit_s or at.DEFAULT_SECONDS))
            have.add(row.id)
        elif not pt.generator and (row := _type_reserve(user_id, pt.id, have)) is not None:
            # Turda yangi savol qolmadi: AI shu tur uchun tuzgan, ekspertizadagi savol (talab 2026-11-24) — shu o'quvchiga
            picked.append(at.Picked(row.id, row.version, pt.subtopic_id, row.type, row.time_limit_s or at.DEFAULT_SECONDS))
            have.add(row.id)
        elif pt.generator:
            made = generator.make(pt.subtopic_id, 1, names=[pt.generator], ptype_id=pt.id)
            picked += [at.Picked(q.id, q.version, q.subtopic_id, q.type, q.time_limit_s or at.DEFAULT_SECONDS) for q in made]
            # Yangi savol bankka tushdi va o'quvchi uni hali ko'rmagan: keyingi o'rinda bankdan yana o'zi tanlanib, bitta testda
            # ikki marta chiqardi (natijada error_items upsert'i CardinalityViolation bilan yiqilardi)
            have.update(q.id for q in made)
        else:
            # Zaxira tugagan (dars bir necha marta qayta o'zlashtirilgan, 08.12): turning ko'rilgan savollaridan — eng uzoq vaqt
            # oldin ko'rilgani birinchi, shunda ketma-ket testlarda bir xil savollar takrorlanmaydi
            row = db.session.execute(
                select(Question.id, Question.version, Question.type, Question.time_limit_s)
                .where(Question.ptype_id == pt.id, Question.status == "approved", Question.id.not_in(have) if have else true())
                .order_by(seen.last_seen(user_id).nulls_first(), func.random()).limit(1)).first()
            if row is not None:
                picked.append(at.Picked(row.id, row.version, pt.subtopic_id, row.type, row.time_limit_s or at.DEFAULT_SECONDS))
                have.add(row.id)
    _ask_ai(user_id, [t for t in types if not t.generator], have)
    return picked


def _type_reserve(user_id: int, pt_id: int, have: set[int], level: str | None = None):
    """Turdagi AI zahirasidan bitta savol (seen.ai_reserve: «tayyor», ekspertizada, hech kimga berilmagan); qator
    qulflanadi — bir vaqtda ikki o'quvchiga tushmaydi."""
    return db.session.execute(
        select(Question.id, Question.version, Question.type, Question.time_limit_s)
        .where(Question.ptype_id == pt_id, seen.ai_reserve(), seen.is_new(user_id), Question.id.not_in(have) if have else true(),
               Question.difficulty == level if level else true())
        .order_by(Question.id).limit(1).with_for_update(skip_locked=True, of=Question)).first()


def _ask_ai(user_id: int, types, have: set[int]) -> None:
    """Turda o'quvchiga yangi savol oz qolgan bo'lsa — AI yangilarini tuzadi (fon vazifasi, ai_drafts.want_type_questions)."""
    from . import ai_drafts
    for pt in types:
        left = db.session.scalar(select(func.count()).select_from(Question).where(
            Question.ptype_id == pt.id, Question.status == "approved", seen.is_new(user_id),
            Question.id.not_in(have) if have else true()))
        ai_drafts.want_type_questions(pt.id, left)


def _lesson(user_id: int, sid: int) -> list[at.Picked]:
    """3 savol; hammasi bir javobli/ochiq chiqsa, oxirgisi ko'p javobli yoki moslashtirishga almashtiriladi —
    aks holda 70–89% natija chiqishi mumkin emas (B1)."""
    picked = at.pick_from_bank(user_id, {sid: LESSON_N})
    if not any(p.type in at.PARTIAL_TYPES for p in picked):
        picked = picked[:LESSON_N - 1] + at.pick_questions(user_id, {sid: 1}, types=at.PARTIAL_TYPES) + picked[LESSON_N - 1:]
    picked = picked[:LESSON_N]
    # Qolganiga bir javobli/ochiq shablon (xilma-xil bo'lsin), bo'lmasa — istalgani
    picked += at.make_new(sid, LESSON_N - len(picked), types=("single", "open"))
    picked += at.make_new(sid, LESSON_N - len(picked))
    if len(picked) < LESSON_N:                  # tasdiqlangan savol va shablon yetmadi — AI zahirasi (13f)
        have = {p.question_id for p in picked}
        more = [p for p in at.pick_from_bank(user_id, {sid: LESSON_N}, reserve=True) if p.question_id not in have]
        picked += more[:LESSON_N - len(picked)]
    return picked


def build(user_id: int, kind: str, *, topic_id: int | None = None, subtopic_id: int | None = None,
          topic_ids: list[int] | None = None, n: int | None = None) -> Spec:
    """Testni tuzadi (bazaga yozmaydi). Tuzib bo'lmasa — Unavailable."""
    all_done = _("Barcha mavzular o‘zlashtirilgan — yangi dars yoki mavzu testi yo‘q")
    mastered = None
    if kind == "daily":                    # faqat o'zlashtirilgan darslardan (talab 06.12)
        mastered = mastered_lessons(user_id)
        if not mastered:
            raise Unavailable(_("Kunlik test birinchi dars o‘zlashtirilgach ochiladi: savollar faqat o‘zlashtirilgan darslardan tuziladi"))
    if kind in OPTIONAL:
        mastered = _subtopics_of(_mastered(user_id))
        if not mastered:
            raise Unavailable(_("Ixtiyoriy testlar kamida bitta mavzu o‘zlashtirilgach ochiladi: test o‘zlashtirilgan mavzulardan tuziladi"))
    no_questions = _("Bu test uchun yangi savollar qolmagan. Yangi savollar qo‘shilgach, test ochiladi")
    if kind == "lesson":
        sid = subtopic_id or current_lesson(user_id)
        sub = db.session.get(Subtopic, sid) if sid else None
        if sub is None or not sub.topic.is_published:
            raise Unavailable(_("Dars topilmadi") if subtopic_id else all_done)
        from . import lesson_flow as lf
        if lf.typed([sub.id]):
            # Dars oqimi: test turlar o'zlashtirilgach (dars rejasi 06.12), har turdan bittadan savol
            st = lf.state(user_id, sub.id, create=False)
            if st is None or not st.done:
                raise Unavailable(_("Dars testi masala turlari o‘zlashtirilgach ochiladi"))
            spec = Spec(kind, [_by_type(user_id, [sub.id], at_least=LESSON_N)], topic_id=sub.topic_id, subtopic_id=sub.id)
        else:
            spec = Spec(kind, [_lesson(user_id, sub.id)], topic_id=sub.topic_id, subtopic_id=sub.id)
    elif kind == "topic":
        tid = topic_id or current_topic(user_id)
        topic = db.session.get(Topic, tid) if tid else None
        if topic is None or not topic.is_published:
            raise Unavailable(_("Mavzu topilmadi") if topic_id else all_done)
        mine = _subtopics_of([tid])
        avail = {s: c for s, c in _available(user_id).items() if s in mine}
        from .catalog import lessons_by_topic
        lessons = len(lessons_by_topic(tid).get(tid, []))
        from . import lesson_flow as lf
        flow = lf.typed(mine)                    # dars oqimi darslari: har tip × daraja (22.12)
        from . import progress as pr
        again = pr.retest(db.session.get(UserTopicProgress, (user_id, tid)))
        all_flow = flow
        avail = {s: c for s, c in avail.items() if s not in all_flow}
        retesting = bool(again & (flow | avail.keys()))
        if retesting:                                # oldingi mavzu testida xato qilingan darslar — faqat ular
            flow, avail = again & flow, {s: c for s, c in avail.items() if s in again}
        typed = by_level(user_id, sorted(flow)) if flow else []
        weak = [s for s in weak_subtopics(user_id, tid) if s in avail]
        order = weak + [s for s in avail if s not in weak]
        plan = allocate(2 * (lessons - len(all_flow) if lessons and not retesting else len(avail)), order, avail) if avail else {}
        rest = at.pick_questions(user_id, {s: plan[s] for s in avail if s in plan}) if plan else []
        spec = Spec(kind, [typed + rest], topic_id=tid)
    elif kind in ("daily", "errors"):
        avail = _available(user_id)
        if mastered is not None:
            avail = {s: c for s, c in avail.items() if s in mastered}
        weak = [s for s in weak_subtopics(user_id) if s in avail]
        if kind == "errors":
            if not weak:
                raise Unavailable(_("Tuzatilmagan xatolar yo‘q — bu test xato qilingan savollardan tuziladi"))
            plan = allocate(n or 10, weak, avail)
        else:
            learning = _subtopics_of(db.session.scalars(select(UserTopicProgress.topic_id)
                                                        .where(UserTopicProgress.user_id == user_id)))
            plan, left = {}, conf.get("daily_n")
            for tier in (weak, [s for s in avail if s in learning], list(avail)):
                got = allocate(left, [s for s in tier if s not in plan], avail)
                plan.update(got)
                left -= sum(got.values())
        spec = Spec(kind, [at.pick_questions(user_id, plan)])
    elif kind == "exam":
        spec = Spec(kind, [_exam(user_id, mastered)], seconds=conf.get("exam_minutes") * 60)
    elif kind in STAGED:
        subs = None
        if kind in ("interim", "weekly", "monthly"):
            if kind == "interim":
                from .plan import interim_topics
                topics = interim_topics(user_id)          # rejadagi navbatdagi uchlik: uchala mavzu o'zlashtirilgan bo'lishi shart
                if not topics:                            # (Tuzatish 01.12.1) navbat kelmagan bo'lsa — test ochilmaydi
                    raise Unavailable(_("Oraliq sinov navbati hali kelmagan — avval mavzularni o‘zlashtiring"))
                topic_ids = topics
            else:
                topics = _mastered(user_id)
            if not topics:
                raise Unavailable(_("Hali o‘zlashtirilgan mavzu yo‘q — bu test o‘zlashtirilgan mavzulardan tuziladi"))
            subs = _subtopics_of(topics)
        elif kind == "optional":
            subs = (_subtopics_of(topic_ids) & mastered) if topic_ids else mastered
        elif kind == "final":
            published = set(db.session.scalars(
                select(Topic.id).where(Topic.is_published.is_(True), select(Question.id)
                                       .join(Subtopic, Subtopic.id == Question.subtopic_id)
                                       .where(Subtopic.topic_id == Topic.id, Question.status == "approved").exists())))
            if published - set(_mastered(user_id)):
                raise Unavailable(_("Yakuniy diagnostika barcha mavzular o‘zlashtirilgach ochiladi"))
        size = {"weekly": conf.get("weekly_n"), "monthly": conf.get("monthly_n"), "optional": n or 20,
                "final": conf.get("exam_n")}.get(kind)
        parts, levels = _diagnostic_parts(user_id) if kind == "diagnostic" else _staged(user_id, subs, n=size)
        spec = Spec(kind, parts, levels, settings={"topic_ids": sorted(topic_ids)} if topic_ids else {})
    else:
        raise Unavailable(_("Test turi noto‘g‘ri"))
    if not any(spec.parts):
        raise Unavailable(no_questions)
    return spec


def get_or_start(user_id: int, kind: str, **params) -> tuple[TestAttempt, bool]:
    """Yakunlanmagan shu test bo'lsa — o'sha, aks holda yangisi. Natija: (urinish, yangimi).

    Majburiy test yakunlanmagan bo'lsa, boshqa majburiy test boshlanmaydi (Unavailable)."""
    # Ikki marta bosilganda ikkita urinish yaratilmasin: shu foydalanuvchi uchun navbat (tranzaksiya oxirigacha)
    db.session.execute(select(func.pg_advisory_xact_lock(6, int(user_id) % 2_147_483_647)))
    if kind == "lesson" and not params.get("subtopic_id"):
        params["subtopic_id"] = current_lesson(user_id)
    if kind == "topic" and not params.get("topic_id"):
        params["topic_id"] = current_topic(user_id)
    for a in unfinished(user_id):
        same = (a.kind == kind and (kind != "lesson" or a.subtopic_id == params.get("subtopic_id"))
                and (kind != "topic" or a.topic_id == params.get("topic_id")))
        if same:
            return a, False
        if kind in MANDATORY and a.kind in MANDATORY:
            raise Unavailable(_("Avval boshlangan majburiy testni yakunlang"))
    spec = build(user_id, kind, **params)
    return at.create(user_id, spec), True


def unfinished(user_id: int) -> list[TestAttempt]:
    return list(db.session.scalars(select(TestAttempt).where(TestAttempt.user_id == user_id,
                                                             TestAttempt.status == "in_progress")
                                   .order_by(TestAttempt.started_at.desc())))

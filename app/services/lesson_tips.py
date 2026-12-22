"""Dars materiali va savol tiplari (22.12, foydalanuvchi talabi).

1. Har material qaysi tip(lar)ga tegishli (link): dars testidan yiqilgan o'quvchiga video va faqat xato qilgan tiplarining
   materiali ko'rsatiladi. Ekspert belgilagan bo'lsa (material birinchi blokining data.tips — tip id'lari) — o'sha;
   belgilanmaganlari so'zlar o'xshashligi bilan avtomatik topiladi. Har tipga kamida bitta material tegishli.
2. Darsdagi savollarga javoblar materialda bo'lsin (answers): tipning tasdiqlangan savollaridan jonli tuziladi va shu tip
   materiali oxirida chiqadi, shuning uchun bankka yangi savol qo'shilsa, javobi materialda ham paydo bo'ladi. Bilim
   savollari — savol va javob; hisob va kod savollari — har darajadan bittadan qadamma-qadam yechim (yodlanadigan son emas,
   usul o'rgatiladi). Namuna sifatida yechilgan savol testda faqat boshqasi qolmaganda beriladi (shown_ids).
"""

import math
import re
from collections import Counter

from sqlalchemy import select

from ..extensions import db
from ..models import ProblemType, Question
from . import media

LEVELS = ("easy", "medium", "hard")
KEY = "tips"
_MEDIA = ("code", "table", "image", "scratch", "excel", "diagram", "logo", "formula", *media.KEYS)
_STOP = {"qaysi", "qanday", "uchun", "bilan", "bo'lsa", "nima", "necha", "nechta", "quyidagi", "javob", "to'g'ri", "misol", "kerak",
         "bo'lgan", "hisob", "asosiy", "ko'ring", "sinab", "attestatsiyada", "diqqat"}


def _words(s: str) -> list[str]:
    """So'z o'zaklari (birinchi 6 harf — o'zbekcha qo'shimchalar farqini yo'qotadi)."""
    s = re.sub(r"[‘’ʻ`´]", "'", s.lower())
    return [w[:6] for w in re.findall(r"[^\W\d_][\w']{2,}", s) if w not in _STOP]


def _text(v) -> str:
    if isinstance(v, dict):
        return " ".join(_text(x) for k, x in v.items() if k not in ("manba", "tur", "viz", "part", KEY, "svg", "src"))
    if isinstance(v, (list, tuple)):
        return " ".join(_text(x) for x in v)
    return v if isinstance(v, str) else ""


def questions(types: list[ProblemType]) -> dict[int, list[Question]]:
    """Tiplarning tasdiqlangan savollari (id tartibida); attestatsiya savoli ham — o'z tipida (data.att.tur)."""
    out: dict[int, list[Question]] = {t.id: [] for t in types}
    if not types:
        return out
    for q in db.session.scalars(select(Question).where(Question.ptype_id.in_(list(out)), Question.status == "approved")
                                .order_by(Question.id)):
        out[q.ptype_id].append(q)
    for q in db.session.scalars(select(Question).where(Question.subtopic_id == types[0].subtopic_id, Question.ptype_id.is_(None),
                                                       Question.sig.like("oqim:%:att"), Question.status == "approved")):
        k = ((q.data or {}).get("att") or {}).get("tur")
        if isinstance(k, int) and 0 <= k < len(types):
            out[types[k].id].append(q)
    return out


def link(parts: list[dict], types: list[ProblemType], qs: dict[int, list[Question]]) -> dict[int, list[int]]:
    """{material id: [tip id, …]}. Ekspert belgisi (data.tips) ustun; materiali yo'q qolgan tipga eng o'xshash material."""
    ids = [t.id for t in types]
    out: dict[int, list[int]] = {}
    free = []
    for p in parts:
        mark = next((b["data"][KEY] for b in p["blocks"] if isinstance(b["data"].get(KEY), list)), None)
        mark = [i for i in ids if i in (mark or [])]
        if mark:
            out[p["id"]] = mark
        else:
            out[p["id"]] = []
            free.append(p)
    if not types or not parts:
        return out
    bag = {p["id"]: Counter(_words((p["title"] + " ") * 4 + _text([b["data"] for b in p["blocks"]]))) for p in parts}
    tip = {t.id: Counter(_words((t.title + " ") * 6 + " ".join(_text([q.text, (q.data or {}).get("options"), q.answer, q.explanation])
                                                              for q in qs.get(t.id, [])))) for t in types}
    n_tips = {w: sum(w in c for c in tip.values()) for c in tip.values() for w in c}

    heads = {p["id"]: set(_words(p["title"])) for p in parts}
    names = {t.id: set(_words(t.title)) for t in types}
    common = set.intersection(*names.values()) if len(types) > 1 else set()

    flat = {p["id"]: " ".join(p["title"].lower().split()) for p in parts}
    whole = {t.id: " ".join(t.title.lower().split()) for t in types}

    def score(pid: int, tid: int) -> float:
        a, b, h, n = bag[pid], tip[tid], heads[pid] - common, names[tid] - common
        norm = math.sqrt(sum(math.log1p(v) ** 2 for v in b.values())) or 1
        # Hamma tipda uchraydigan so'z tipni ajratmaydi — vazni kichik
        return sum(math.log1p(a[w]) * math.log1p(b[w]) * (0.15 if len(types) > 1 and n_tips[w] == len(types) else 1)
                   for w in a.keys() & b.keys()) / norm + 1.5 * len(h & n) / (len(h | n) or 1) \
            + 3 * (whole[tid] in flat[pid])                             # sarlavhalar mosligi — kuchli belgi
    for p in free:
        marks = [(score(p["id"], i), i) for i in ids]
        top = max(marks)[0]
        # Umumiy material (tiplarga deyarli teng yaqin) — hammasiga tegishli
        out[p["id"]] = [i for s, i in marks if s >= 0.75 * top] if top > 0 else list(ids)
    have = {i for v in out.values() for i in v}
    for t in types:
        if t.id not in have:
            best = max(parts, key=lambda p: score(p["id"], t.id))
            out[best["id"]] = [i for i in ids if i in out[best["id"]] or i == t.id]
    return out


def is_fact(q: Question, kind: str = "hisob") -> bool:
    """Bilim savoli: javobi eslab qolinadi (matn; «bilim» tipida son ham). Kod, jadval, rasmli yoki son javobli — hisob."""
    data = q.data or {}
    if any(data.get(k) for k in _MEDIA) or data.get("option_view"):
        return False
    if q.type == "matching":
        return True
    vals = answer_text(q)
    return kind == "bilim" or not re.fullmatch(r"[-+−–]?[\d\s.,/]+[₀-₉]*\s*\S{0,6}", vals.strip())


def answer_text(q: Question) -> str:
    data, ans = q.data or {}, q.answer or {}
    if q.type in ("single", "multiple"):
        opts = data.get("options") or []
        return "; ".join(str(opts[k]) for k in ans.get("keys", []) if isinstance(k, int) and 0 <= k < len(opts))
    if q.type == "matching":
        left, right = data.get("left") or [], data.get("right") or []
        return "; ".join(f"{a} — {right[r]}" for a, r in zip(left, ans.get("pairs") or []) if 0 <= r < len(right))
    return str(ans.get("value") or "")


def samples(pt: ProblemType, qs: list[Question]) -> list[Question]:
    """Namuna qilib yechiladigan savollar: hisob savollaridan har darajada birinchisi (eng eski). Darajada boshqa savol
    bo'lmasa olinmaydi — testga ko'rilmagan savol qolsin."""
    out = []
    for lv in LEVELS:
        rows = [q for q in qs if q.difficulty == lv and q.ptype_id and not is_fact(q, pt.kind)]
        if len(rows) > 1:
            out.append(rows[0])
    return out


def answers(types: list[ProblemType], qs: dict[int, list[Question]]) -> dict[int, dict]:
    """{tip id: {"id", "title", "letter", "facts": [{"q", "a", "why"}], "examples": [{"q", "media", "image", "steps", "a"}]}}."""
    from .lesson_flow import tip_letter
    out = {}
    for i, t in enumerate(types):
        facts, seen_ = [], set()
        for q in qs.get(t.id, []):
            if not is_fact(q, t.kind):
                continue
            a = answer_text(q)
            key = (" ".join(_words(q.text)), a.lower())
            if not a or key in seen_:
                continue
            seen_.add(key)
            why = (q.explanation or "").strip()
            # Izoh javobni aynan qaytarsa — ortiqcha
            facts.append({"q": q.text, "a": a, "why": "" if why.lower().rstrip(".") in (a.lower().rstrip("."), "javob: " + a.lower().rstrip(".")) else why})
        ex = []
        for q in samples(t, qs.get(t.id, [])):
            d = q.data or {}
            steps = [s for s in d.get("steps") or [] if isinstance(s, str)] or ([q.explanation] if q.explanation else [])
            ex.append({"q": q.text, "media": media.render(d), "image": d.get("image"), "steps": steps, "a": answer_text(q)})
        out[t.id] = {"id": t.id, "title": t.title, "letter": tip_letter(i), "facts": facts, "examples": ex}
    return out


def attach(parts: list[dict], types: list[ProblemType]) -> list[dict]:
    """Materiallarga "tips" (tegishli tiplar) va "qa" (shu material oxirida chiqadigan tip javoblari) qo'shadi. Tip javoblari
    bir marta — shu tipga tegishli oxirgi materialda."""
    qs = questions(types)
    linked = link(parts, types, qs)
    got = answers(types, qs)
    last = {tid: p["id"] for p in parts for tid in linked[p["id"]]}
    for p in parts:
        p["tips"] = linked[p["id"]]
        p["qa"] = [got[t.id] for t in types if last.get(t.id) == p["id"]
                   and (got[t.id]["facts"] or got[t.id]["examples"])]
    return parts


def shown_ids(pt: ProblemType) -> list[int]:
    """Materialda namuna qilib yechilgan savollar: testda oxirgi navbatda beriladi."""
    rows = db.session.scalars(select(Question).where(Question.ptype_id == pt.id, Question.status == "approved").order_by(Question.id)).all()
    return [q.id for q in samples(pt, rows)]

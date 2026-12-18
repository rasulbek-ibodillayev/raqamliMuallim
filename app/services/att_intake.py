"""Yangi attestatsiya savollari: yuklash → ajratish va yechish → tasniflash → ekspert → bank (09.12, takomillashtirish).

1. Admin fayl yuklaydi (PDF, DOCX, rasm) va sessiya (YYYY-MM), turini (attestatsiya, repetitsiya, demo) yozadi:
   fayl AI xizmatiga (`POST /v1/manbalar`), so'ng fon vazifasi «att_ishlash».
2. Vazifa: AI xizmati savollarni ajratadi, spetsifikatsiya va darsga bog'laydi, mustaqil yechadi
   (`POST /v1/manbalar/ishlash`, daqiqalar) → `import_new` savollarni ekspert navbatiga oladi → darslar dolzarbligi
   yangilanadi (`refresh_relevance`: testlarda bo'lim kvotasi darslarga shu bilan bo'linadi, reja tartibi ham).
3. Tasniflash (`classify`): dars — AI bog'lagani (yo'q bo'lsa barg mavzusining birinchi darsi, «dars topilmadi»
   belgisi); masala turi — darsdagi turlar savollari bilan trigram o'xshashligi; mos tur yo'q — «yangi tur nomzodi».
   Darsda deyarli bir xil savol bo'lsa (≥ SIMILAR) — takror, olinmaydi.
4. Ekspert (`approve`/`reject`): javob, dars va turni tasdiqlaydi yoki tuzatadi; tasdiqlangan savol bankka
   (source=att, approved). Kalit bilan AI javobi farq qilsa yoki kalit yo'q bo'lsa — navbatda birinchi.
Savol `data.att_src`: {id, session, kind, key_src: kalit|ai, agree, type_score, no_lesson, verdict} — navbat va tahlil uchun.
"""
import base64
import hashlib
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from flask import current_app
from sqlalchemy import delete, func, select

from ..extensions import db
from ..models import AttUpload, AuditLog, ProblemType, Question, QuestionVersion, Subtopic, Topic
from .ai_drafts import SIMILAR, _grams, similar
from .ai_tutor import Unavailable, _post

SRC = "att_src"
CURSOR = "att_import"
EXTS = (".pdf", ".docx", ".jpg", ".jpeg", ".png")
MAX_BYTES = 30 * 1024 * 1024
PROCESS_TIMEOUT = 1800
TYPE_MIN = 0.3                 # darsdagi tur savollari bilan eng yuqori o'xshashlik shundan past — «yangi tur nomzodi»
LETTERS = "ABCDEFGH"


class UploadError(ValueError):
    pass


# --- 1. yuklash va fon vazifasi ---------------------------------------------------------------------------------------

def upload(file, session: str, kind: str, actor_id: int | None) -> AttUpload:
    """werkzeug FileStorage → AI xizmatiga, vazifa navbatga. UploadError — fayl yaroqsiz; Unavailable — AI ishlamayapti."""
    import re

    from . import jobs
    name = (getattr(file, "filename", "") or "").strip()
    if not name or not name.lower().endswith(EXTS):
        raise UploadError("Faqat PDF, DOCX, JPG yoki PNG fayl yuklang")
    if not re.fullmatch(r"20\d{2}-(0[1-9]|1[0-2])", session or ""):
        raise UploadError("Sessiya oyini tanlang")
    if kind not in ("attestatsiya", "repetitsiya", "demo"):
        raise UploadError("Manba turini tanlang")
    data = file.read(MAX_BYTES + 1)
    if not data or len(data) > MAX_BYTES:
        raise UploadError("Fayl bo‘sh yoki 30 MB dan katta")
    r = _post("/v1/manbalar", {"nom": name, "sessiya": session, "tur": kind,
                               "base64": base64.b64encode(data).decode()}, 120)
    row = AttUpload(file_name=name[:200], stored_name=r.get("fayl"), session=session, kind=kind, created_by=actor_id)
    db.session.add(row)
    db.session.flush()
    jobs.add("att_ishlash", {"id": row.id}, key=f"att_ishlash:{row.id}")
    db.session.add(AuditLog(actor_id=actor_id, action="att_upload", entity="att_uploads", entity_id=str(row.id),
                            data={"fayl": name[:200], "sessiya": session, "tur": kind}))
    db.session.commit()
    return row


def process(upload_id: int) -> dict:
    """Fon vazifasi. AI band — jobs.Retry; AI ishlamasa yoki xato — yuklash «xato» holatida (admin qayta boshlaydi)."""
    from .jobs import Retry
    row = db.session.get(AttUpload, upload_id)
    if row is None or row.status == "tayyor":
        return {"o'tkazildi": True}
    row.status = "ishlanmoqda"
    db.session.commit()
    try:
        ai = _post("/v1/manbalar/ishlash", {"fayl": row.stored_name}, PROCESS_TIMEOUT)
        imp = import_new()
        rel = refresh_relevance()
    except Unavailable as e:
        if e.reason == "busy":
            row.status = "navbat"
            db.session.commit()
            raise Retry(900, "AI xizmati band") from None
        row.status, row.error = "xato", "AI xizmati ishlamayapti yoki faylni o‘qiy olmadi"
        db.session.commit()
        return {"xato": row.error}
    row.status, row.done_at = "tayyor", datetime.now(timezone.utc)
    row.report = {"ai": ai, "import": imp, "dolzarblik": rel}
    row.error = "; ".join(ai.get("xatolar") or [])[:300] or None
    db.session.commit()
    return row.report


def restart(upload_id: int) -> bool:
    from . import jobs
    row = db.session.get(AttUpload, upload_id)
    if row is None or row.status == "ishlanmoqda":
        return False
    row.status, row.error = "navbat", None
    jobs.add("att_ishlash", {"id": row.id}, key=f"att_ishlash:{row.id}")
    db.session.commit()
    return True


# --- 2-3. import va tasniflash ----------------------------------------------------------------------------------------

def _cursor() -> int:
    v = db.session.scalar(select(AuditLog.entity_id).where(AuditLog.action == CURSOR).order_by(AuditLog.id.desc()).limit(1))
    return int(v) if v and v.isdigit() else 0


def _norm_answer(raw, n_opts: int) -> dict | None:
    """Kalit yoki AI javobi (har xil shakl: «B», ["A","C"], {"keys": [1]}, {"value": "45"}, «45») → answer."""
    if raw is None or raw == "" or raw == []:
        return None
    if isinstance(raw, dict):
        if raw.get("keys"):
            keys = sorted({int(k) for k in raw["keys"] if isinstance(k, int) and 0 <= k < max(n_opts, 1)})
            return {"keys": keys} if keys and n_opts >= 2 else None
        return {"value": str(raw["value"]).strip()[:200]} if str(raw.get("value") or "").strip() else None
    items = raw if isinstance(raw, list) else [raw]
    if n_opts >= 2:
        keys = sorted({LETTERS.index(str(x).strip().upper()[0]) for x in items
                       if str(x).strip() and str(x).strip().upper()[0] in LETTERS[:n_opts]})
        return {"keys": keys} if keys else None
    text = " ".join(str(x) for x in items).strip()
    return {"value": text[:200]} if text else None


def _qtype(item: dict, answer: dict) -> str:
    if len(item.get("options") or []) < 2:
        return "open"
    return "multiple" if len(answer.get("keys") or []) > 1 or item.get("qtype") == "multiple" else "single"


def _type_grams(sid: int, cache: dict) -> dict[int, list[frozenset]]:
    if sid not in cache:
        out: dict[int, list[frozenset]] = {pt: [] for pt in db.session.scalars(
            select(ProblemType.id).where(ProblemType.subtopic_id == sid))}
        for pt, text, data in db.session.execute(select(Question.ptype_id, Question.text, Question.data).where(
                Question.subtopic_id == sid, Question.ptype_id.is_not(None), Question.status != "archived")):
            out.setdefault(pt, []).append(_grams(text, data))
        cache[sid] = out
    return cache[sid]


def classify(sid: int, grams: frozenset, cache: dict | None = None) -> tuple[int | None, float]:
    """Darsdagi eng o'xshash masala turi va o'xshashlik (turdagi savollar bilan eng yuqori Jaccard)."""
    best, score = None, 0.0
    for pt, gs in _type_grams(sid, cache if cache is not None else {}).items():
        s = max((similar(grams, g) for g in gs), default=0.0)
        if s > score:
            best, score = pt, s
    return (best, round(score, 3)) if score >= TYPE_MIN else (None, round(score, 3))


def _fetch_image(digest: str) -> str | None:
    """AI xizmatidagi savol rasmi → static/uploads/q (bank savoli rasm bilan ko'rinsin). Bo'lmasa None."""
    url, key = current_app.config.get("AI_SERVICE_URL"), current_app.config.get("AI_SERVICE_KEY")
    if not url or not key or not digest.isalnum():
        return None
    try:
        req = urllib.request.Request(url.rstrip("/") + f"/v1/rasm/{digest}", headers={"X-Api-Key": key})
        with urllib.request.urlopen(req, timeout=20) as r:
            data, ctype = r.read(2 * 1024 * 1024 + 1), r.headers.get("Content-Type", "")
    except (urllib.error.URLError, TimeoutError, OSError):
        return None
    if len(data) > 2 * 1024 * 1024:
        return None
    ext = "png" if "png" in ctype else "jpg"
    name = f"{hashlib.sha256(data).hexdigest()[:24]}.{ext}"
    folder = Path(current_app.static_folder) / "uploads" / "q"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_bytes(data)
    return f"uploads/q/{name}"


def import_new(actor_id: int | None = None, max_pages: int = 50) -> dict:
    """AI xizmatidagi yangi attestatsiya savollari → ekspert navbati (source=att, status=review). Commit qiladi."""
    rep = {"qoshildi": 0, "takror": 0, "kalitsiz": 0, "joysiz": 0, "bor": 0, "yangi_tur": 0, "dars_topilmadi": 0}
    subs = {s.code: s.id for s in db.session.scalars(select(Subtopic).where(Subtopic.code.is_not(None)))}
    first_sub = dict(db.session.execute(
        select(Topic.code, func.min(Subtopic.id)).join(Subtopic, Subtopic.topic_id == Topic.id)
        .where(Topic.code.is_not(None)).group_by(Topic.code)).all())
    known: dict[int, list[frozenset]] = {}
    tcache: dict = {}
    start = last = _cursor()
    for _page in range(max_pages):
        rows = _post(f"/v1/attestatsiya?dan={last}", None, 30).get("savollar") or []
        if not rows:
            break
        for it in rows:
            last = max(last, int(it["id"]))
            sig = f"att:{it['id']}"
            if db.session.scalar(select(Question.id).where(Question.sig == sig)):
                rep["bor"] += 1
                continue
            sid, no_lesson = subs.get(it.get("lesson_code")), False
            if sid is None:
                topic = str(it.get("topic_code") or "")
                sid = next((first_sub[c] for c in (topic, topic.rsplit(".", 1)[0]) if c in first_sub), None)
                no_lesson = True
            if sid is None:
                rep["joysiz"] += 1
                continue
            opts = [str(o).strip() for o in it.get("options") or [] if str(o).strip()][:8]
            key = _norm_answer(it.get("key"), len(opts))
            ai = _norm_answer(it.get("ai"), len(opts))
            answer = key or ai
            if answer is None or not str(it.get("text") or "").strip():
                rep["kalitsiz"] += 1
                continue
            data = {"options": opts} if len(opts) >= 2 else {}
            grams = _grams(it["text"], data)
            if sid not in known:
                known[sid] = [_grams(t, d) for t, d in db.session.execute(
                    select(Question.text, Question.data).where(Question.subtopic_id == sid, Question.status != "archived"))]
            if any(similar(grams, k) >= SIMILAR for k in known[sid]):
                rep["takror"] += 1
                continue
            known[sid].append(grams)
            pt, score = classify(sid, grams, tcache)
            if it.get("image"):
                src = _fetch_image(it["image"])
                if src:
                    data.update(format="rasm", image={"src": src, "alt": ""})
            data[SRC] = {"id": it["id"], "session": it.get("session"), "kind": it.get("kind"),
                         "key_src": "kalit" if key else "ai", "agree": (key == ai) if key and ai else None,
                         "ai": ai, "type_id": pt, "type_score": score, "no_lesson": no_lesson,
                         "verdict": it.get("verdict")}
            q = Question(subtopic_id=sid, type=_qtype(it, answer), difficulty="medium", text=it["text"].strip()[:4000],
                         data=data, answer=answer, source="att", status="review", sig=sig, ptype_id=None)
            db.session.add(q)
            db.session.flush()
            db.session.add(QuestionVersion(question_id=q.id, version=1, change_note="att"))
            rep["qoshildi"] += 1
            rep["yangi_tur"] += pt is None
            rep["dars_topilmadi"] += no_lesson
    if last != start:
        db.session.add(AuditLog(actor_id=actor_id, action=CURSOR, entity="att_savollar", entity_id=str(last),
                                data={"last": last, **rep}))
    db.session.commit()
    return rep


def refresh_relevance() -> int:
    """AI xizmatidagi bog'lanishlardan darslar dolzarbligi (0–100). → o'zgargan darslar soni. Commit qiladi."""
    got = _post("/v1/dolzarblik", None, 60).get("darslar") or {}
    n = 0
    for sub in db.session.scalars(select(Subtopic).where(Subtopic.code.in_(list(got)))):
        v = max(0, min(100, round(100 * float(got[sub.code] or 0))))
        if sub.relevance != v:
            sub.relevance, n = v, n + 1
    db.session.commit()
    return n


# --- 4. ekspert qarori ------------------------------------------------------------------------------------------------

def queue_query(areas=None):
    """Navbat tartibi: kalit va AI kelishmagan → kalitsiz (AI javobi) → dars topilmagan → yangi tur nomzodi → qolgani."""
    q = select(Question).where(Question.source == "att", Question.status == "review")
    if areas is not None:
        q = q.join(Subtopic, Question.subtopic_id == Subtopic.id).join(Topic, Subtopic.topic_id == Topic.id) \
             .where(Topic.section_id.in_(areas))
    src = Question.data[SRC]
    flag = lambda cond: func.coalesce(cond, False).desc()          # NULL (kalit yo'q) DESC da birinchi tushmasin
    return q.order_by(flag(src["agree"].astext == "false"), flag(src["key_src"].astext == "ai"),
                      flag(src["no_lesson"].astext == "true"), flag(src["type_id"].astext.is_(None)), Question.id)


def approve(q: Question, actor_id: int, *, subtopic_id: int, ptype: str, text: str, options: list[str] | None,
            right: list[int], value: str, steps: list[str], explanation: str) -> dict:
    """→ {} yoki maydon xatolari. ptype: «auto» (eng o'xshash), «none» (turi yo'q — yangi tur nomzodi) yoki tur id."""
    from . import question_bank as qb
    errors = {}
    sub = db.session.get(Subtopic, subtopic_id)
    if sub is None:
        return {"subtopic": "Darsni tanlang"}
    text = (text or "").strip()
    if not text:
        errors["text"] = "Savol matnini kiriting"
    data = {k: v for k, v in (q.data or {}).items() if k not in (SRC,)}
    data[SRC] = {k: (q.data or {}).get(SRC, {}).get(k) for k in ("id", "session", "kind")}
    answer = {}
    if q.type in ("single", "multiple"):
        opts = [o.strip() for o in (options or []) if o is not None]
        keep = [i for i, o in enumerate(opts) if o]
        keys = [keep.index(i) for i in right if i in keep]
        if len(keep) < 2:
            errors["opt"] = "Kamida 2 ta javob varianti bo‘lsin"
        elif not keys:
            errors["opt"] = "To‘g‘ri javobni belgilang"
        data["options"], answer = [opts[i] for i in keep], {"keys": keys}
    else:
        if not (value or "").strip():
            errors["opt"] = "To‘g‘ri javobni kiriting"
        answer = {"value": (value or "").strip()[:200]}
    if steps:
        data["steps"] = steps[:10]
    if errors:
        return errors
    pt_id = None
    if ptype == "auto":
        pt_id = classify(sub.id, _grams(text, data))[0]
    elif ptype.isdigit():
        pt_id = db.session.scalar(select(ProblemType.id).where(ProblemType.id == int(ptype), ProblemType.subtopic_id == sub.id))
    snap = qb._snapshot(q)
    qb.save({**snap, "subtopic_id": sub.id, "text": text, "data": data, "answer": answer,
             "explanation": (explanation or "").strip() or snap.get("explanation")}, actor_id, q.id, status="approved", commit=False)
    q.ptype_id, q.reviewer_id, q.reviewed_at = pt_id, actor_id, datetime.now(timezone.utc)
    db.session.add(AuditLog(actor_id=actor_id, action="att_approve", entity="questions", entity_id=str(q.id),
                            data={"dars": sub.code, "tur": pt_id}))
    db.session.commit()
    return {}


def reject(q: Question, actor_id: int) -> None:
    """Navbatdagi savol hech kimga berilmagan — o'chiriladi (sig qolmaydi, lekin kursor oldinga ketgan: qayta olinmaydi)."""
    db.session.add(AuditLog(actor_id=actor_id, action="att_reject", entity="questions", entity_id=str(q.id),
                            data={"text": q.text[:300], "att": (q.data or {}).get(SRC)}))
    db.session.execute(delete(Question).where(Question.id == q.id))
    db.session.commit()


# --- 5. tahlil va o'qituvchilar natijasi --------------------------------------------------------------------------------

def site_pct(user_id: int) -> int | None:
    """O'qituvchining saytdagi eng yaxshi yakuniy natijasi: attestatsiya testi yoki yakuniy diagnostika (foiz)."""
    from ..models import TestAttempt
    v = db.session.scalar(select(func.max(TestAttempt.score_pct)).where(
        TestAttempt.user_id == user_id, TestAttempt.kind.in_(("exam", "final")), TestAttempt.status.in_(("submitted", "expired"))))
    return round(v) if v is not None else None


def save_result(user_id: int, exam_date, score: int, passed: bool | None, questions: str) -> "AttResult":
    from ..models import AttResult
    row = AttResult(user_id=user_id, exam_date=exam_date, score=score, passed=passed, site_pct=site_pct(user_id),
                    questions=(questions or "").strip()[:5000] or None)
    db.session.add(row)
    db.session.commit()
    return row


def _pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sx = sum((x - mx) ** 2 for x in xs) ** 0.5
    sy = sum((y - my) ** 2 for y in ys) ** 0.5
    return round(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy), 2) if sx and sy else None


def stats() -> dict:
    """Admin «Attestatsiya tahlili»: yuklashlar, bank (yil va bo'lim bo'yicha), qamrov bo'shliqlari, eng dolzarb darslar,
    o'qituvchilar natijasi va sayt bashorati bilan bog'liqlik."""
    from ..models import AttResult, Section
    src = Question.data[SRC]
    year = func.left(src["session"].astext, 4)
    uploads = dict(db.session.execute(select(AttUpload.status, func.count()).group_by(AttUpload.status)).all())
    by_year = db.session.execute(select(year, func.count()).where(Question.source == "att", Question.status == "approved")
                                 .group_by(year).order_by(year)).all()
    att = (Question.source == "att")
    sections = db.session.execute(
        select(Section.title, func.count().filter(att & (Question.status == "approved")),
               func.count().filter(att & (Question.status == "review")),
               func.count().filter(att & (Question.status == "approved") & Question.ptype_id.is_(None)))
        .select_from(Section).join(Topic, Topic.section_id == Section.id).join(Subtopic, Subtopic.topic_id == Topic.id)
        .outerjoin(Question, Question.subtopic_id == Subtopic.id).group_by(Section.id, Section.title, Section.position)
        .order_by(Section.position)).all()
    qn = select(func.count()).where(Question.subtopic_id == Subtopic.id, Question.status == "approved").correlate(Subtopic).scalar_subquery()
    top = db.session.execute(select(Subtopic.code, Subtopic.title, Subtopic.relevance, qn).where(Subtopic.relevance > 0)
                             .order_by(Subtopic.relevance.desc(), Subtopic.code).limit(12)).all()
    gaps = db.session.execute(select(Subtopic.id, Subtopic.code, Subtopic.title, func.count()).join(Question, Question.subtopic_id == Subtopic.id)
                              .where(att, Question.status == "approved", Question.ptype_id.is_(None))
                              .group_by(Subtopic.id).order_by(func.count().desc()).limit(15)).all()
    expert_lessons = db.session.scalar(select(func.count()).where(Subtopic.code.op("~")(r"\.E\d+$")))
    results = db.session.scalars(select(AttResult).order_by(AttResult.created_at.desc()).limit(50)).all()
    pairs = [(r.site_pct, r.score) for r in results if r.site_pct is not None]
    n = len(results)
    return {
        "uploads": uploads, "by_year": by_year, "sections": sections, "top": top, "gaps": gaps, "expert_lessons": expert_lessons,
        "review": db.session.scalar(select(func.count()).where(att, Question.status == "review")),
        "approved": db.session.scalar(select(func.count()).where(att, Question.status == "approved")),
        "results": results,
        "summary": {"n": n, "passed": round(100 * sum(1 for r in results if r.passed) / n) if n else None,
                    "avg": round(sum(r.score for r in results) / n) if n else None,
                    "site": round(sum(p for p, _s in pairs) / len(pairs)) if pairs else None,
                    "diff": round(sum(s - p for p, s in pairs) / len(pairs)) if pairs else None,
                    "r": _pearson([p for p, _s in pairs], [s for _p, s in pairs])},
    }

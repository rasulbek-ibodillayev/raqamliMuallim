"""AI qoralamalari ekspert panelida (13e): dars qoralamasi, bosh mavzu konspekti va AI test savollari.

- Qoralamalar AI xizmatida (`raqamli_ai`): `GET /v1/qoralama/<mavzu kodi>`. Sayt ularni o'zi saqlamaydi — ekspert
  «Mavzular va darslar» muharririda darsga qo'yadi, tahrirlaydi va saqlaydi; mavzu nashr qilingach saytda ko'rinadi.
  Qoralama bloklari muharrir maydonlariga aylantiriladi (content_editor._to_form); muharrir bilmaydigan bloklar tashlanadi.
- Mavzu konspekti — mavzu oxiridagi alohida dars (kodi `<mavzu>.K`, weight = 0: testlarga kirmaydi, savoli yo'q —
  keyingi darslarni to'smaydi). Katalogni qayta yuklash uni o'chirmaydi (spec_catalog).
- Chizma: qoralamadagi tayyor SVG `svg_src` (Mermaid matnining xeshi) bilan keladi — matn o'zgarmagan bo'lsa SVG saqlanadi,
  o'zgargan bo'lsa saqlashda AI xizmati qayta chizadi (`POST /v1/chizma`); xizmat ishlamasa chizma matni ko'rinadi.
- AI savollari «Tekshiruv navbati»ga yuklanadi (`import_questions`): source=ai, status=review, sig=`ai:<id>`,
  `data.ai_check` — ikkinchi model tekshiruvi (hukm, uning javobi). Tasdiqlashda ai_check olib tashlanadi. Rad etilgan
  savol qayta yuklanmaydi: kursor (oxirgi yuklangan id) audit jurnalida.
"""
import hashlib
import re
import urllib.parse

from flask_babel import gettext as _
from sqlalchemy import select

from ..extensions import db
from ..models import AuditLog, Question, QuestionVersion, Subtopic, Topic
from .ai_tutor import Unavailable, _post
from .content_import import check_question

KONSPEKT_SUFFIX = ".K"
SVG_MAX = 400_000
VERDICTS = ("muammoli", "tekshirilmadi", "tayyor")
CHECK_KEY = "ai_check"
IMPORT_ACTION = "ai_import"
TIMEOUT = 15
RENDER_TIMEOUT = 90


def konspekt_code(topic_code: str) -> str:
    return topic_code + KONSPEKT_SUFFIX


def is_konspekt(code: str | None) -> bool:
    return bool(code) and code.endswith(KONSPEKT_SUFFIX)


def svg_src(code: str) -> str:
    return hashlib.sha256(code.strip("\n").encode()).hexdigest()[:16]


def valid_svg(svg) -> bool:
    return isinstance(svg, str) and len(svg) <= SVG_MAX and svg.lstrip().startswith("<svg")


def _form_blocks(blocks) -> tuple[list[dict], list[str]]:
    """Qoralama bloklari → muharrir bloklari (id'siz, ya'ni yangi). Ogohlantirishlar: chizilmagan sxema, tashlangan blok."""
    from .content_editor import EDITABLE, _to_form
    out, warn = [], []
    for b in blocks if isinstance(blocks, list) else []:
        kind, data = (b.get("kind"), b.get("data")) if isinstance(b, dict) else (None, None)
        if kind not in EDITABLE or not isinstance(data, dict):
            warn.append(_("«%(k)s» bloki muharrirda yo‘q — tashlandi", k=kind or "?"))
            continue
        form = _to_form(kind, data)
        if kind == "mermaid":
            if valid_svg(data.get("svg")):
                form |= {"svg": data["svg"], "svg_src": svg_src(form.get("code", ""))}
            elif data.get("svg_xato"):
                warn.append(_("Chizma «%(t)s» SVG ga aylanmadi: %(e)s", t=form.get("title") or "—", e=str(data["svg_xato"])[:200]))
        out.append({"kind": kind, "data": form})
    return out, warn


def _draft(d: dict) -> dict:
    blocks, warn = _form_blocks(d.get("blocks"))
    src = [{"nom": str(s.get("nom", ""))[:200], "betlar": [p for p in s.get("betlar") or [] if isinstance(p, int)][:10]}
           for s in (d.get("sources") or [])[:10] if isinstance(s, dict)]
    return {"title": d.get("title") or "", "level": d.get("level"), "blocks": blocks, "warnings": warn, "sources": src,
            "created": (d.get("created_at") or "")[:16].replace("T", " "), "model": d.get("target") or ""}


def for_topic(topic_id: int) -> dict:
    """Muharrir uchun: {"lessons": {sub_id: qoralama}, "konspekt": qoralama|None, "questions": {hukm: soni}}.
    Unavailable — AI xizmati ishlamayapti; LookupError — mavzu yo'q yoki katalog kodi yo'q."""
    t = db.session.get(Topic, topic_id)
    if t is None or not t.code:
        raise LookupError(topic_id)
    raw = _post("/v1/qoralama/" + urllib.parse.quote(t.code, safe=""), None, TIMEOUT)
    subs = {s.code: s.id for s in db.session.scalars(select(Subtopic).where(Subtopic.topic_id == t.id)) if s.code}
    lessons = {str(subs[d["lesson_code"]]): _draft(d) | {"code": d["lesson_code"]}
               for d in raw.get("darslar") or [] if isinstance(d, dict) and d.get("lesson_code") in subs}
    k = raw.get("konspekt")
    code = konspekt_code(t.code)
    konspekt = _draft(k) | {"code": code, "sub_id": subs.get(code)} if isinstance(k, dict) else None
    counts = raw.get("savollar") if isinstance(raw.get("savollar"), dict) else {}
    return {"lessons": lessons, "konspekt": konspekt, "questions": {v: int(counts.get(v) or 0) for v in VERDICTS},
            "missing": sum(1 for c in subs if not is_konspekt(c)) - len(lessons)}


def render_svg(code: str) -> str | None:
    """Mermaid → SVG (AI xizmati). Ishlamasa yoki sxema xato bo'lsa None (saytda chizma matni ko'rinadi)."""
    try:
        svg = _post("/v1/chizma", {"code": code}, RENDER_TIMEOUT).get("svg")
    except Unavailable:
        return None
    return svg if valid_svg(svg) else None


# ---------------- AI savollari → Tekshiruv navbati ----------------

def _cursor() -> int:
    row = db.session.scalar(select(AuditLog).where(AuditLog.action == IMPORT_ACTION).order_by(AuditLog.id.desc()).limit(1))
    return int((row.data or {}).get("last") or 0) if row else 0


def _check(row: dict) -> dict:
    return {"id": row["id"], "verdict": row.get("verdict") if row.get("verdict") in VERDICTS else "tekshirilmadi",
            "answer": row.get("check_answer"), "model": row.get("check_target") or ""}


SIMILAR = 0.9     # matn + variantlar trigramlarining Jaccard o'xshashligi; shablon savollari (faqat sonlar farqli) — o'tadi
_SPACE = re.compile(r"\s+")


def _grams(text: str, data: dict | None) -> frozenset[str]:
    opts = " ".join(str(x) for k in ("options", "left", "right") for x in ((data or {}).get(k) or []))
    s = _SPACE.sub(" ", f"{text} {opts}".lower().replace("’", "'").replace("‘", "'")).strip()
    return frozenset(s[i:i + 3] for i in range(max(1, len(s) - 2)))


def similar(a: frozenset, b: frozenset) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _known(sid: int, cache: dict) -> list[frozenset]:
    """Darsdagi arxivlanmagan savollar trigramlari (bir marta o'qiladi; yangi qo'shilganlari ham shu ro'yxatga)."""
    if sid not in cache:
        cache[sid] = [_grams(t, d) for t, d in db.session.execute(
            select(Question.text, Question.data).where(Question.subtopic_id == sid, Question.status != "archived"))]
    return cache[sid]


def import_questions(actor_id: int | None = None, max_pages: int = 50) -> dict:
    """Yangi AI savollarini navbatga yuklaydi va navbatdagi «tekshirilmadi»larning hukmini yangilaydi.
    → {"added", "skipped", "similar", "no_lesson", "updated"}; similar — darsda deyarli bir xil savol bor
    (trigram ≥ SIMILAR). Unavailable — AI xizmati ishlamayapti."""
    rep = {"added": 0, "skipped": 0, "similar": 0, "no_lesson": 0, "updated": 0}
    seen_grams: dict[int, list[frozenset]] = {}
    last = _cursor()
    subs = {s.code: s.id for s in db.session.scalars(select(Subtopic).where(Subtopic.code.is_not(None)))}
    start = last
    for _page in range(max_pages):
        rows = _post(f"/v1/savollar?dan={last}", None, TIMEOUT).get("savollar") or []
        if not rows:
            break
        for r in rows:
            last = max(last, int(r["id"]))
            q, sid = r.get("question") or {}, subs.get(r.get("lesson_code"))
            if sid is None:
                rep["no_lesson"] += 1
                continue
            sig = f"ai:{r['id']}"
            if check_question(q) or db.session.scalar(select(Question.id).where(Question.sig == sig)):
                rep["skipped"] += 1
                continue
            grams, known = _grams(q["text"], q.get("data")), _known(sid, seen_grams)
            if any(similar(grams, k) >= SIMILAR for k in known):   # darsda deyarli bir xil savol bor (13f)
                rep["similar"] += 1
                continue
            known.append(grams)
            row = Question(subtopic_id=sid, type=q["type"], difficulty=q["difficulty"], text=q["text"].strip(),
                           data={**(q.get("data") or {}), CHECK_KEY: _check(r)}, answer=q["answer"],
                           explanation=q.get("explanation"), source="ai", status="review", sig=sig)
            db.session.add(row)
            db.session.flush()
            db.session.add(QuestionVersion(question_id=row.id, version=1, change_note="ai"))
            rep["added"] += 1
    if last != start:
        db.session.add(AuditLog(actor_id=actor_id, action=IMPORT_ACTION, entity="ai_savollar", entity_id=str(last),
                                data={"last": last, **rep}))
    rep["updated"] = _refresh_verdicts()
    db.session.commit()
    return rep


def _refresh_verdicts() -> int:
    """Navbatdagi «tekshirilmadi» savollar: AI xizmati keyin tekshirgan bo'lsa hukm yangilanadi."""
    pending = list(db.session.scalars(select(Question).where(
        Question.source == "ai", Question.status == "review", Question.data[CHECK_KEY]["verdict"].astext == "tekshirilmadi")))
    by_id = {q.data[CHECK_KEY]["id"]: q for q in pending if isinstance(q.data[CHECK_KEY].get("id"), int)}
    n, ids = 0, list(by_id)
    for i in range(0, len(ids), 200):
        got = _post("/v1/savollar?id=" + ",".join(map(str, ids[i:i + 200])), None, TIMEOUT).get("hukm") or {}
        for key, row in got.items():
            q = by_id.get(int(key))
            if q is not None and row.get("verdict") in VERDICTS and row["verdict"] != "tekshirilmadi":
                q.data = {**q.data, CHECK_KEY: _check(row | {"id": int(key)})}
                n += 1
    return n


def check_info(q: Question) -> dict | None:
    """Navbat kartasi uchun: ikkinchi model hukmi va uning javobi."""
    c = (q.data or {}).get(CHECK_KEY)
    return c if isinstance(c, dict) else None


# --- Dars oqimi turlari: savol yetishmasa AI yangisini tuzadi (talab 2026-11-24, 09.12 da oqim darslariga ulandi) ----------
# O'quvchida shu turda yangi savol LOW tadan kam qolsa, fon vazifasi «ai_tur_savol» AI xizmatidan shu tur uslubida
# yangi savollar so'raydi (ikkinchi model kalitsiz tekshiradi). Ular ekspert navbatiga tushadi (source=ai, status=review,
# ptype_id — shu tur). «tayyor» hukmlisi AI zahirasi: savol tugagan testda shu o'quvchiga beriladi (test_builder._by_type);
# ekspert tasdiqlasa — bankka (hammaga), rad etsa — natija qayta hisoblanadi va o'quvchiga bildirishnoma (question_bank.reject).

LOW = 3               # o'quvchida turda shuncha yangi savol qolganda yangisi so'raladi
RESERVE_MIN = 3       # turda hech kimga berilmagan «tayyor» AI savollari shundan kam bo'lsa
PENDING_MAX = 12      # turda ekspertni kutayotgan AI savollari shundan ko'p bo'lsa, yangisi so'ralmaydi (navbat to'lmasin)
TYPE_BATCH = 4
TYPE_TIMEOUT = 600


def want_type_questions(pt_id: int, new_left: int) -> bool:
    """Kerak bo'lsa «ai_tur_savol» vazifasini qo'yadi (kalit bitta — takror vazifa yo'q). Commit qilmaydi."""
    from sqlalchemy import func

    from . import jobs, seen
    if new_left > LOW:
        return False
    pending, reserve = db.session.execute(
        select(func.count(), func.count().filter(seen.ai_reserve()))
        .where(Question.ptype_id == pt_id, Question.source == "ai", Question.status == "review")).one()
    if reserve >= RESERVE_MIN or pending >= PENDING_MAX:
        return False
    jobs.add("ai_tur_savol", {"pt": pt_id}, key=f"ai_tur:{pt_id}")
    return True


def want_level_question(pt_id: int, level: str) -> bool:
    """Tipda shu darajada tasdiqlangan savol yo'q (21.12): dars testi qo'shni darajadan oladi, AI esa shu darajada
    yangisini tuzadi — ekspert tasdiqlaydi. Navbatda shu darajadagi savol bo'lsa so'ralmaydi. Commit qilmaydi."""
    from . import jobs
    if db.session.scalar(select(Question.id).where(Question.ptype_id == pt_id, Question.difficulty == level,
                                                   Question.status.in_(("approved", "review"))).limit(1)):
        return False
    jobs.add("ai_tur_savol", {"pt": pt_id, "daraja": level}, key=f"ai_tur:{pt_id}:{level}")
    return True


def _sample(q: Question) -> str:
    parts = [q.text]
    if (q.data or {}).get("code"):
        parts.append("Kod:\n" + q.data["code"])
    opts = (q.data or {}).get("options") or []
    if opts:
        parts.append("Variantlar: " + " | ".join(map(str, opts)))
    keys = (q.answer or {}).get("keys")
    right = opts[keys[0]] if opts and keys else (q.answer or {}).get("value")
    steps = (q.data or {}).get("steps") or []
    parts.append(f"Javob: {right}" + (". Yechim: " + " ".join(map(str, steps)) if steps else ""))
    return "\n".join(parts)


def _strings(value):
    """Ichma-ich qiymatdagi barcha matnlar (SVG ichidagi yozuvlar ham)."""
    import re as _re
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k == "svg" and isinstance(v, str):
                yield " ".join(_re.findall(r">([^<>]{1,200})<", v))
            else:
                yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def request_type_questions(pt_id: int, level: str | None = None) -> dict:
    """AI xizmatidan bitta tur uchun yangi savollar → ekspert navbati va AI zahirasi. → {"added", "similar", "bad"}.
    level (21.12) — tipda yetishmagan qiyinlik darajasi: savollar shu darajada so'raladi va belgilanadi.
    Unavailable — AI xizmati ishlamayapti yoki band (vazifa keyinroq qayta urinadi)."""
    from sqlalchemy import func

    from ..models import ProblemType
    pt = db.session.get(ProblemType, pt_id)
    if pt is None:
        return {"added": 0, "similar": 0, "bad": 0}
    sub = db.session.get(Subtopic, pt.subtopic_id)
    topic = db.session.get(Topic, sub.topic_id)
    rows = db.session.scalars(select(Question).where(Question.ptype_id == pt.id, Question.status != "archived")).all()
    approved = [q for q in rows if q.status == "approved"]
    samples = [_sample(q) for q in db.session.scalars(
        select(Question).where(Question.ptype_id == pt.id, Question.status == "approved").order_by(func.random()).limit(5))]
    body = {"lesson_code": sub.code, "topic_code": topic.code, "dars": sub.title, "tur": pt.title, "kind": pt.kind,
            "nazariya": " ".join(_strings(pt.theory or [])), "namunalar": samples,
            "bor": [q.text for q in rows][:60], "soni": TYPE_BATCH}
    if level in ("easy", "medium", "hard"):
        body["daraja"] = level
    got = _post("/v1/tur-savollari", body, TYPE_TIMEOUT).get("savollar") or []
    rep = {"added": 0, "similar": 0, "bad": 0}
    known = [_grams(q.text, q.data) for q in rows]
    for r in got:
        q, sig = r.get("question") or {}, f"ai:{r['id']}"
        if check_question(q) or db.session.scalar(select(Question.id).where(Question.sig == sig)):
            rep["bad"] += 1
            continue
        grams = _grams(q["text"], q.get("data"))
        if any(similar(grams, k) >= SIMILAR for k in known):
            rep["similar"] += 1
            continue
        known.append(grams)
        diff = level if level in ("easy", "medium", "hard") else q["difficulty"]
        row = Question(subtopic_id=sub.id, ptype_id=pt.id, type=q["type"], difficulty=diff, text=q["text"].strip(),
                       data={**(q.get("data") or {}), CHECK_KEY: _check(r)}, answer=q["answer"],
                       explanation=q.get("explanation"), source="ai", status="review", sig=sig,
                       time_limit_s=approved[0].time_limit_s if approved else None)
        db.session.add(row)
        db.session.flush()
        db.session.add(QuestionVersion(question_id=row.id, version=1, change_note="ai"))
        rep["added"] += 1
    return rep

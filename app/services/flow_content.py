"""Dars oqimi kontenti (dars rejasi 06.12): `app/content/oqim/<mavzu>.json` → problem_types va savollar.

Fayl formati:
{"mavzu": "1.1", "darslar": [{"kod": "1.1.05", "turlar": [{
    "nom": "Birliklarni o'tkazish", "tur": "hisob" | "bilim", "generator": "unit_convert" | null,
    "nazariya": [{"kind": "text" | "callout" | "table", "data": {...}}],      # dars bloklari formati
    "usullar": [{"nom": "...", "qadamlar": ["...", "..."]}],                  # bir nechta bo'lsa — tanlab ko'riladi
    "savollar": [{"type": "open" | "single" | "multiple", "difficulty": "easy|medium|hard", "text": "...",
                  "data": {...}, "answer": {...}, "qadamlar": ["...", "..."]}]  # qadamlar — yechim (yarim yechilgan masala)
}],
  "attestatsiya": {"manba": "Attestatsiya, 2026-04", "tur": 0, <savol maydonlari: type, difficulty, text, data, answer, qadamlar>}
}]}
attestatsiya (08.12) — dars boshida beriladigan haqiqiy attestatsiya savoli (manbada bo'lmasa — «Attestatsiyaga
o'xshash»); tur — u qaysi turga tegishli (xato javobda shu turning usul bosqichida yechimi ko'rsatiladi). sig «oqim:<dars>:att».
Qayta yuklash xavfsiz: tur — dars va tartib raqami bo'yicha, savol — `sig` («oqim:<dars>:<tur nomi>:<n>») bo'yicha;
o'zgargan savol yangi versiya oladi (question_bank.save). Faylda yo'q turlar o'chadi, shu darsning faylda yo'q oqim
savollari arxivlanadi (testlarga tushmaydi, tarix saqlanadi).
Tur xili (06.12 kech): «hisob» — to'liq oqim; «bilim» (ta'rif, fakt) — qisqa: kirish → eslatma (nazariya, usullar va
kirish savoli yechimi bitta sahifada) → ketma-ket emas, jami 2 ta to'g'ri javob. Yarim yechilgan masala faqat hisobda.
Uslub (06.12): attestatsiyaga tayyorlash — tur haqiqiy attestatsiya savollaridan, nazariya qisqa (matn ≤ THEORY_CHARS),
faqat yechish uchun kerak narsa; usulda «testda tez yo'l». Son yoki ≤ 3 belgili javob — ochiq savol, qolgani — yopiq.
Mualliflik: savollar Claude tomonidan yozilgan (source=ai), mavzuni foydalanuvchi to'liq tekshirib tasdiqlaydi.
"""
import json
import re
from pathlib import Path

from sqlalchemy import delete, select, update

from ..extensions import db
from ..models import LessonState, ProblemType, Question, Subtopic
from . import question_bank as qb
from . import typed_answer
from .content_import import check_question

DIR = Path(__file__).resolve().parent.parent / "content" / "oqim"
THEORY_KINDS = ("text", "callout", "table", "quiz", "mermaid", "sandbox")   # quiz — «Aqliy hujum» (practice.js); mermaid — oldindan
# chizilgan SVG bilan sxema (09.12, server ishda chizmaydi); sandbox — kod muhiti (JS, HTML, Python, SQL; static/js/sandbox.js)
SANDBOX_LANGS = ("js", "html", "python", "sql")
MIN_QUESTIONS = 3                       # tip: Oson, O'rta, Qiyin — dars testida har darajadan bittadan (21.12)
KINDS = ("hisob", "bilim")
THEORY_CHARS = 900
EDITED = "tahrir"                       # data kaliti: ekspert panelda tahrirlangan oqim savoli (09.12)                      # turning nazariya matni (text, callout) — ortiqcha ma'lumot chalg'itmasin


class FlowError(ValueError):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors[:5]))
        self.errors = errors


def read(topic_code: str) -> dict:
    return json.loads((DIR / f"{topic_code}.json").read_text(encoding="utf-8"))


def _live(doc: dict) -> list[dict]:
    """Fayl darslari, ekspert panelda o'chirganlari (19.12, services/structure) — o'tkazib yuboriladi."""
    from .structure import deleted_codes
    gone = deleted_codes("subtopics")
    return [l for l in doc["darslar"] if not isinstance(l, dict) or l.get("kod") not in gone]


def validate(doc: dict) -> list[str]:
    errs = []
    if not isinstance(doc, dict) or not isinstance(doc.get("darslar"), list):
        return ["darslar ro'yxati yo'q"]
    for lesson in _live(doc):
        code = lesson.get("kod")
        if not db.session.scalar(select(Subtopic.id).where(Subtopic.code == code)):
            errs.append(f"{code}: bunday dars katalogda yo'q")
        att = lesson.get("attestatsiya")
        if att is not None:
            if not isinstance(att.get("tur"), int) or not 0 <= att["tur"] < len(lesson.get("turlar") or []):
                errs.append(f"{code}: attestatsiya.tur — turlar ro'yxatidagi indeks")
            if not str(att.get("manba") or "").strip():
                errs.append(f"{code}: attestatsiya.manba bo'sh")
            errs += [f"{code}/attestatsiya: {e}" for e in _question_errors(att)]
        for i, t in enumerate(lesson.get("turlar") or []):
            where = f"{code}/{i + 1}"
            if not str(t.get("nom") or "").strip():
                errs.append(f"{where}: nom bo'sh")
            kind = t.get("tur", "hisob")
            if kind not in KINDS:
                errs.append(f"{where}: tur — {' yoki '.join(KINDS)}")
            chars = sum(len(str((b.get("data") or {}).get(k) or "")) for b in t.get("nazariya") or []
                        if b.get("kind") in ("text", "callout") for k in ("title", "body"))
            if chars > THEORY_CHARS:
                errs.append(f"{where}: nazariya matni {chars} belgi — {THEORY_CHARS} dan oshmasin")
            if any(b.get("kind") not in THEORY_KINDS for b in t.get("nazariya") or []):   # 21.12: yangi tipda nazariya bo'lmasligi mumkin
                errs.append(f"{where}: nazariya — {', '.join(THEORY_KINDS)} bloklari")
            for k, b in enumerate(t.get("nazariya") or []):
                d = b.get("data") or {}
                if b.get("kind") == "quiz" and not (d.get("type") == "choice" and str(d.get("question") or "").strip()
                                                    and isinstance(d.get("options"), list) and len(d["options"]) >= 2
                                                    and isinstance(d.get("answer"), int) and 0 <= d["answer"] < len(d["options"])):
                    errs.append(f"{where}: nazariya {k + 1}-blok — aqliy hujum: type=choice, question, options (≥ 2), answer (indeks)")
                if b.get("kind") == "mermaid" and not (str(d.get("svg") or "").lstrip().startswith("<svg") and d.get("title")):
                    errs.append(f"{where}: nazariya {k + 1}-blok — sxema: title va oldindan chizilgan svg")
                if b.get("kind") == "sandbox" and (d.get("lang") not in SANDBOX_LANGS or not str(d.get("code") or "").strip()):
                    errs.append(f"{where}: nazariya {k + 1}-blok — kod muhiti: lang ({', '.join(SANDBOX_LANGS)}) va code")
            if any(not m.get("nom") or not m.get("qadamlar") for m in t.get("usullar") or []):
                errs.append(f"{where}: usullar — nom va qadamlar")
            qs = t.get("savollar") or []
            if len(qs) < MIN_QUESTIONS and not t.get("generator"):
                errs.append(f"{where}: kamida {MIN_QUESTIONS} ta savol (yoki generator)")
            if kind == "hisob" and not any(len(q.get("qadamlar") or []) >= 2 for q in qs):
                errs.append(f"{where}: yarim yechilgan masala uchun kamida bitta savolda ≥ 2 qadam")
            for j, q in enumerate(qs):
                errs += [f"{where}/{j + 1}: {e}" for e in _question_errors(q)]
    return errs


def _question_errors(q: dict) -> list[str]:
    errs = []
    steps = q.get("qadamlar")
    if not isinstance(steps, list) or not steps or not all(isinstance(s, str) and s.strip() for s in steps):
        errs.append("qadamlar — yechim qadamlari ro'yxati")
    value = str((q.get("answer") or {}).get("value") or "") if q.get("type") == "open" else ""
    if value and not typed_answer._NUMBER.match(value) and len(value.strip()) > typed_answer.MAX_LEN:
        errs.append("matnli javob 3 belgidan uzun — yopiq (variantli) savol bo'lsin")
    if typed_answer.applies({k: q.get(k) for k in ("type", "text", "data", "answer")}):
        errs.append("javob son yoki 3 belgigacha — ochiq savol bo'lsin")
    return errs + check_question({k: q.get(k) for k in ("type", "difficulty", "text", "data", "answer")})


def load(doc: dict, actor_id: int | None = None) -> dict:
    """Commit qiladi. → {"turlar", "savollar": yangi, "yangilandi"}."""
    errs = validate(doc)
    if errs:
        raise FlowError(errs)
    rep = {"turlar": 0, "savollar": 0, "yangilandi": 0, "arxivlandi": 0}
    for lesson in _live(doc):
        code = lesson["kod"]
        sub = db.session.scalar(select(Subtopic).where(Subtopic.code == code))
        # Faqat fayl turlari: ekspert/AI bazada yaratgani (origin=baza) fayldan mustaqil, qayta yuklash unga tegmaydi (09.12)
        old = {t.position: t for t in db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == sub.id,
                                                                                    ProblemType.origin == "fayl"))}
        turlar = lesson.get("turlar") or []
        was = [None if old[p].locked else old[p].title for p in sorted(old)]   # qulflangan nomi ekspertniki — solishtirilmaydi
        sigs = set()
        for i, t in enumerate(turlar):
            pt = old.get(i) or ProblemType(subtopic_id=sub.id, position=i)
            if not pt.locked:                 # ekspert tahrirlagan tur matni fayldan bosib ketilmaydi (09.12)
                pt.title, pt.theory, pt.generator = t["nom"].strip(), t.get("nazariya") or [], t.get("generator")
                pt.kind = t.get("tur", "hisob")
                pt.methods = [{"title": m["nom"], "steps": m["qadamlar"]} for m in t.get("usullar") or []]
            db.session.add(pt)
            db.session.flush()
            rep["turlar"] += 1
            for j, q in enumerate(t.get("savollar") or []):
                sig = f"oqim:{code}:{_slug(t['nom'])}:{j}"
                sigs.add(sig)
                _save(sub.id, q, sig, pt.id, {}, actor_id, rep)
        att = lesson.get("attestatsiya")
        if att is not None:
            sig = f"oqim:{code}:att"
            sigs.add(sig)
            _save(sub.id, att, sig, None, {"att": {"manba": att["manba"].strip(), "tur": att["tur"]}}, actor_id, rep)
        gone = [p for pos, p in old.items() if pos >= len(turlar)]
        if gone:
            db.session.execute(delete(ProblemType).where(ProblemType.id.in_([p.id for p in gone])))
        stale = db.session.scalars(select(Question).where(Question.subtopic_id == sub.id, Question.sig.like(f"oqim:{code}:%"),
                                                          Question.status != "archived")).all()
        for q in stale:
            if q.sig not in sigs:
                q.status, q.ptype_id = "archived", None
                rep["arxivlandi"] += 1
        # Tur (tip) o'chsa — eski holat unga tayanishi mumkin: dars boshidan. Tip qo'shilsa yoki nomi o'zgarsa
        # progress saqlanadi: dars testi savol id lari bilan ishlaydi (21.12)
        if len(turlar) < len(was):
            db.session.execute(update(LessonState).where(LessonState.subtopic_id == sub.id)
                               .values(type_pos=0, stage=0, done=False, data={}))
    db.session.commit()
    return rep


def _save(sub_id: int, q: dict, sig: str, ptype_id: int | None, extra: dict, actor_id: int | None, rep: dict) -> None:
    have = db.session.scalar(select(Question).where(Question.sig == sig))
    if have is not None and (have.data or {}).get(EDITED):   # ekspert tahrirlagan — fayl matni bosib ketmaydi (09.12)
        if have.status == "archived":
            have.status = "approved"
        if have.ptype_id is None:            # 21.12: ekspert tanlagan tip saqlanadi
            have.ptype_id = ptype_id
        return
    payload = {"subtopic_id": sub_id, "type": q["type"], "difficulty": q["difficulty"], "text": q["text"],
               "data": {**(q.get("data") or {}), "steps": q["qadamlar"], **extra}, "answer": q["answer"],
               "explanation": q.get("explanation") or q["qadamlar"][-1], "time_limit_s": q.get("time_limit_s")}
    before = have.version if have is not None else None
    row = qb.save(payload, actor_id, have.id if have is not None else None, status="approved", commit=False)
    if have is None:
        row.source, row.sig = "ai", sig
        rep["savollar"] += 1
    elif row.version != before:
        rep["yangilandi"] += 1
    row.ptype_id = ptype_id


def _slug(name: str) -> str:
    """Tur nomidan qisqa barqaror kalit (savol sig'i): nom o'zgarmasa, savollar shu turda qoladi."""
    return "-".join(re.findall(r"\w+", name.lower()))[:60]

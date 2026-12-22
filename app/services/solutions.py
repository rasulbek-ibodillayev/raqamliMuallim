"""«Yechimini ko'rish»: yakunlangan testdagi savolning yechimi — AI tutor suhbatida ko'rsatiladi.

Avval bazadagi yechim: to'g'ri javob, yechish qadamlari (data.steps), izoh (explanation) va variantlar izohi (answer.notes).
«AI bilan batafsil» (prompt) shu savolni to'g'ri javobi bilan AI tutorga beradi: u yechish usulini qadam-baqadam yozadi.
Bazada qadamlar bo'lmasa, AI o'zi darhol chaqiriladi (tutor.js). Modelga foydalanuvchi haqida hech narsa yuborilmaydi.

Dars testi (22.12): savol «dars.<imzo>» belgisi bilan keladi — imzoda savol va o'quvchi javobi. Belgi faqat natija sahifasida
beriladi, ya'ni test davomida yechimni ochib bo'lmaydi; «Qayta o'qish» mashqida ham bazaga hech narsa yozilmaydi.
"""
import uuid as uuidlib

from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer
from sqlalchemy import select

from ..extensions import db
from ..models import ContentBlock, Question, Subtopic
from . import attempts as at
from . import media

LESSON = "dars."
LESSON_AGE = 7 * 24 * 3600


def _signer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="dars-yechimi")


def lesson_ref(user_id: int, a: dict, salt: int) -> str:
    """Dars testi natijasidagi javob (lesson_flow: q, mine, v) → AI tutor uchun imzolangan belgi."""
    return LESSON + _signer().dumps([user_id, a["q"], salt, a.get("mine"), a.get("v")])


def for_lesson(user_id: int, ref: str) -> tuple[dict, tuple[int, int] | None] | None:
    """for_attempt bilan bir xil natija — dars testi savoli uchun. Boshqa foydalanuvchiniki yoki buzilgan belgi — None."""
    from . import lesson_flow as lf
    try:
        uid, qid, salt, mine, v = _signer().loads(ref.removeprefix(LESSON), max_age=LESSON_AGE)
    except (BadSignature, ValueError, TypeError):
        return None
    q = db.session.get(Question, qid) if uid == user_id else None
    if q is None:
        return None
    x, data, snap = lf._review(user_id, q, {"mine": mine, "v": v}, salt), q.data or {}, lf._snap(q)
    r = {"key": f"savol-{q.id}", "kind": at.TYPE_TO_KIND[snap["type"]], "q": q.text, "media": media.render(data), "view": data.get("option_view"),
         "table": data.get("table"), "image": data.get("image"), "why": q.explanation, "steps": at.steps_of(data), "notes": None,
         "computed": True}
    if "options" in x:
        opts, notes = data.get("options") or [], (q.answer or {}).get("notes")
        r["options"] = [opts[o["k"]] for o in x["options"]]
        r["right"] = [i for i, o in enumerate(x["options"]) if o["right"]]
        r["mine"] = [i for i, o in enumerate(x["options"]) if o["chosen"]]
        if isinstance(notes, list) and len(notes) == len(opts):
            r["notes"] = [notes[o["k"]] for o in x["options"]]
    elif "pairs" in x:
        r["pairs"] = x["pairs"]
    else:
        r["mine_text"], r["right_text"] = x["mine_text"], x["right_text"]
    return r, (db.session.get(Subtopic, q.subtopic_id).topic_id, q.subtopic_id)


def prompt(r: dict) -> str:
    """AI tutorga savol: matn, variantlar, bazadagi to'g'ri javob (model kalitdan chetga chiqmasin) va so'ralgan ko'rinish."""
    tail = ""
    if r["kind"] in ("yopiq", "kop"):
        tail += "\nVariantlar: " + "; ".join(str(o) for o in r["options"])
        right = "; ".join(str(r["options"][i]) for i in r["right"])
    elif r["kind"] == "ochiq":
        right = str(r["right_text"])
    else:
        right = "; ".join(f"{p['left']} — {p['right']}" for p in r["pairs"])
    tail += f"\nTo‘g‘ri javob: {right}\nShu savolni yechish usulini sodda tilda, qadam-baqadam tushuntiring."
    return "Savol: " + r["q"].strip()[:max(200, 1900 - len(tail))] + tail[-1700:]


def for_attempt(user_id: int, attempt_uuid: uuidlib.UUID, pos: int) -> tuple[dict, tuple[int, int] | None] | None:
    """(savol tahlili — attempts.review qatori, (mavzu, kichik mavzu) — darsi bo'lsa) yoki None.

    Faqat o'zining yakunlangan testi: test davomida (bosqichlar orasida ham) kalit oshkor bo'lmaydi."""
    a = at.get(attempt_uuid)
    if a is None or a.user_id != user_id or a.status != "submitted":
        return None
    r = next((x for x in at.review(a) if x["pos"] == pos), None)
    if r is None:
        return None
    _snap, sid, tid = at._snapshots(a)[pos]
    has_lesson = db.session.scalar(select(ContentBlock.id).where(
        ContentBlock.subtopic_id == sid, ContentBlock.is_active.is_(True), ContentBlock.kind.not_in(("example", "quiz"))).limit(1))
    return r, ((tid, sid) if has_lesson else None)

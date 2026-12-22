"""«Qayta o'qish» (22.12, foydalanuvchi talabi): o'zlashtirilgan darsning hamma materiali va testi yana ochiladi, lekin hech narsa
saqlanmaydi — natija, xato, ko'rilgan savol belgisi, savol statistikasi va o'zlashtirish foizi o'zgarmaydi.

Test holati (savollar, javoblar) bazada emas, sahifaning o'zida — imzolangan belgi (token) ichida turadi: o'quvchi uni o'zgartira
olmaydi va boshqa savol javobini so'rab bo'lmaydi. Bu modul bazaga hech narsa yozmaydi va commit qilmaydi."""
import random

from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer
from sqlalchemy import select

from ..extensions import db
from ..models import Question
from . import lesson_flow as lf
from . import lesson_tips, solutions, video

MAX_AGE = 24 * 3600                                      # ochiq qolgan sahifa bir kundan keyin eskiradi


def _signer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(current_app.config["SECRET_KEY"], salt="dars-qayta-oqish")


def load(token: str | None, user_id: int, sid: int) -> dict | None:
    """Token → test holati; boshqa foydalanuvchi yoki darsniki, buzilgan yoki eskirgan bo'lsa — None."""
    try:
        st = _signer().loads(token or "", max_age=MAX_AGE)
    except BadSignature:
        return None
    return st if st.get("u") == user_id and st.get("s") == sid else None


def questions(sid: int) -> list[int]:
    """Dars testidagi kabi: attestatsiya savoli, so'ng har tipdan Oson, O'rta, Qiyin — tasodifiy. Yangi savol tuzilmaydi, hech biri
    «ko'rilgan» deb belgilanmaydi. Tipsiz dars — o'z savollaridan TEST_N ta."""
    att = lf.attestation(sid)
    out = [att.id] if att is not None else []
    types = lf.types_of(sid)
    for pt in types:
        rows = db.session.scalars(select(Question).where(Question.ptype_id == pt.id, Question.status == "approved",
                                                         Question.type.in_(lf.FLOW_TYPES)).order_by(Question.id)).all()
        shown = {q.id for q in lesson_tips.samples(pt, rows)}
        for lv in lf.LEVELS:
            near = [lv, *lf.NEAR[lv]]
            free = [q for q in rows if q.id not in out and q.difficulty in near]
            if free:                                     # shu daraja → qo'shnisi; materialda yechilgani — oxirgi navbatda
                out.append(min(free, key=lambda q: (near.index(q.difficulty), q.id in shown, random.random())).id)
    if not types:
        ids = db.session.scalars(select(Question.id).where(Question.subtopic_id == sid, Question.status == "approved",
                                                           Question.type.in_(lf.FLOW_TYPES), Question.id.not_in(out))).all()
        out += random.sample(ids, min(len(ids), lf.TEST_N - len(out)))
    return out


def start(user_id: int, sid: int) -> dict:
    return {"u": user_id, "s": sid, "r": random.randrange(1, 10 ** 6), "q": questions(sid), "a": []}


def answer(st: dict, form) -> dict:
    """Joriy savolga javob → yangi holat. Eski savolning formasi e'tiborsiz."""
    qs, ans = st["q"], st["a"]
    if len(ans) >= len(qs) or str(form.get("q")) != str(qs[len(ans)]):
        return st
    q = db.session.get(Question, qs[len(ans)])
    got = lf.grade_answer(st["u"], q, form, st["r"]) if q is not None else {"q": qs[len(ans)], "ok": False, "dk": True, "mine": None, "v": None}
    return {**st, "a": [*ans, got]}


def material(user_id: int, sub, origin: str) -> dict:
    """Hamma material (video ham), tip javoblari bilan — lesson_flow.screen dagi «material» ekrani ko'rinishida."""
    mat = lf.material(sub.id)
    mat["parts"] = lesson_tips.attach(mat["parts"], lf.types_of(sub.id))
    return {"review": True, "stage": "material", "kind": lf.kind_of(sub), "round": 0, "failed": None, "material": mat,
            "video": video.embed(sub.video_url, origin) if lf.kind_of(sub) == "video" else None, "no": lf.lesson_no(sub), "diag": None,
            "parts": [], "read": [], "ready": bool(lf.with_flow([sub.id]))}


def screen(st: dict) -> dict:
    qs, ans, uid, salt = st["q"], st["a"], st["u"], st["r"]
    out = {"review": True, "round": 0, "retry": False, "timeout": False, "left": None, "test_kind": "matn", "n": len(qs), "i": len(ans),
           "token": _signer().dumps(st), "ref": None, "objected": False}
    if not qs:
        return {**out, "stage": "empty"}
    if len(ans) < len(qs):
        q = db.session.get(Question, qs[len(ans)])
        if q is None:                                    # savol shu orada o'chirilgan — o'tkazib yuboriladi
            return screen({**st, "q": [x for i, x in enumerate(qs) if i != len(ans)]})
        return {**out, "stage": "test", "question": lf._question(uid, q, salt=salt)}
    res = [{**lf._review(uid, q, a, salt), "ref": None, "objected": False,
            "solve": None if a.get("ok") else solutions.lesson_ref(uid, a, salt)}
           for a in ans if (q := db.session.get(Question, a["q"])) is not None]
    return {**out, "stage": "result", "passed": False, "results": res, "pct": round(100 * sum(1 for a in ans if a["ok"]) / len(ans))}

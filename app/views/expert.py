"""Ekspert paneli: kontent va uning sifati — ekspertning vazifalari.

- Savollar banki (bosh sahifa): bazadagi savollar, filtrlar, sahifalash; «Tekshiruv navbati» va «Savol qo'shish».
- Tekshiruv navbati: AI tuzgan (source=ai, status=review) savollar. Ekspert tahrirlab tasdiqlaydi yoki rad etadi.
- Savol muharriri: yangi savol yoki mavjudini tahrirlash (?id=), har tahrir yangi versiya.
- Mavzular va darslar: bo'lim, mavzu, dars, bloklar va shablonlar; AI qoralamalari (services/ai_drafts.py) (services/content_editor.py).
- E'tirozlar: savol bo'yicha ko'rib chiqish, natijalarni qayta hisoblash (services/objection_review.py, recalc.py).
- Yechimlar: eski savollarning model yechimlari ekspertizasi, yechish usullari bazasi (services/solution_review.py, 13e).

Huquqlar (services/experts.py): har amal uchun perms (_NEED), mavzular bo'yicha areas. Ko'rish — hammaga, o'z mavzularida.
Ekspert panelidagi atamalar (darslar katalogi, 13e): «Bo'lim» = sections, «Mavzu» = topics, «Dars» = subtopics.
"""
from flask import Blueprint, Response, abort, jsonify, redirect, render_template, request, url_for
from flask_babel import gettext as _
from flask_babel import lazy_gettext as _l
from flask_login import current_user
from sqlalchemy import func, select

from .. import mock as m
from ..extensions import db
from . import account
from ..forms import field, required, respond, validate
from ..services import ai_drafts
from ..services import experts
from ..services import media, text_tables
from ..services import objection_review as rv
from ..services import question_bank as qb
from ..services import stock
from ..services import typed_answer
from ..services import ui_icons
from ..services.highlight import LANGS
from ..services.uploads import UploadError, save_image

bp = Blueprint("expert", __name__, url_prefix="/ekspert")

# Profil: shaxsiy ma'lumotlar, telefon/email, parol, maxfiy so'z (app/views/account.py)
account.register(bp, "expert")


# Amal → kerakli huquq. Bu yerda yo'q sahifalar (savollar banki, profil) hamma ekspertga ochiq
_NEED = {"queue": "review", "queue_decide": "review", "editor": "questions", "editor_save": "questions",
         "editor_preview": "questions", "excel_sample": "questions", "excel_import": "questions", "question_delete": "questions",
         "queue_ai_import": "review", "objections": "objections", "objection_decide": "objections", "objection_pause": "objections"}


@bp.before_request
def _check_perm():
    need = _NEED.get((request.endpoint or "").removeprefix("expert."))
    if need and current_user.is_authenticated and current_user.role == "expert" and need not in experts.perms(current_user):
        abort(403)


# Ichki sahifa → yon menyudagi bo'lim (faol ko'rinishi uchun)
NAV_ALIAS = {**{f"expert.{e}": "expert.types" for e in ("lesson_page", "lesson_questions", "type_edit", "topics")},
             "expert.queue": "expert.questions", "expert.editor": "expert.questions"}


@bp.context_processor
def _nav_counts():
    """Yon menyu: faqat ruxsat etilgan bo'limlar, yonida — kutayotgan AI savollari va e'tirozlar soni (bazadan)."""
    if not current_user.is_authenticated or current_user.role != "expert":
        return {}
    allowed, areas = experts.perms(current_user), experts.my_areas()
    _items, n, _pages, _p = qb.list_questions(qb.Filters(), 1, status="review", areas=areas)
    counts = {"expert.questions": n, "expert.objections": rv.count(areas) if "objections" in allowed else 0}
    nav = dict(m.NAV)
    nav["expert"] = [(e, label, ic, counts.get(e) or None) for e, label, ic, _c in m.NAV["expert"]
                     if _NEED.get(e.removeprefix("expert."), "") in ("", *allowed)]
    return {"nav": nav, "can": allowed, "nav_ep": NAV_ALIAS.get(request.endpoint, request.endpoint)}


def _ctx(**extra):
    return {"panel": "expert", "kinds": m.Q_KINDS, "formats": m.Q_FORMATS, "levels": m.Q_LEVELS,
            "content": qb.content_tree(experts.my_areas()), "langs": LANGS,
            "ui_codes": [(c, f"{ui_icons.program(c)}: {ui_icons.name(c)}", ui_icons.svg(c)) for c in ui_icons.codes()],
            "scratch_cats": list(media.CATEGORIES), **extra}


def _own_question(qid: int | None):
    """Savol — faqat o'z mavzularidan (boshqasi 403, yo'g'i None)."""
    q = qb.get(qid) if qid else None
    if q is not None:
        experts.require_section(experts.section_of_question(q.id))
    return q


def _page():
    try:
        return max(1, int(request.args.get("sahifa", 1)))
    except ValueError:
        return 1


def seen_ever(qid: int) -> bool:
    from ..services import seen
    return seen.ever_given(qid)


def _lessons(tree, section_id: str):
    return next((s["lessons"] for s in tree if str(s["id"]) == section_id), None)


@bp.get("/")
def questions():
    """19.12: savollar jadvali va filtrlar olib tashlandi — «Ekspert nazorati», «Savol yaratish» va ogohlantirishlar.
    Darsning barcha savollari — «Mavzular va darslar» → dars → «Barcha savollar»."""
    areas = experts.my_areas()
    _, queue_n, _, _ = qb.list_questions(qb.Filters(), 1, status="review", areas=areas)
    return render_template("expert/questions.html", queue_n=queue_n, short=qb.shortage(areas), low=stock.current(areas),
                           **_ctx())


@bp.get("/savollar")
def questions_old():
    return redirect(url_for("expert.questions"), 301)


@bp.get("/navbat")
def queue():
    f = qb.Filters.from_args(request.args)
    areas = experts.my_areas()
    items, found, pages, page = qb.list_questions(f, _page(), status="review", areas=areas)
    _, total, _, _ = qb.list_questions(qb.Filters(), 1, status="review", areas=areas)
    ctx = _ctx()
    return render_template("expert/queue.html", items=items, page=page, pages=pages, total=total, found=found,
                           f={k: v for k, v in vars(f).items() if k in ("q", "mavzu", "dars", "daraja")},
                           lessons=_lessons(ctx["content"], f.mavzu), **ctx)


@bp.post("/navbat/ai-yuklash")
def queue_ai_import():
    """AI xizmatidagi yangi savollar navbatga (ikkinchi model hukmi bilan); «tekshirilmadi»lar hukmi yangilanadi."""
    try:
        r = ai_drafts.import_questions(current_user.id)
    except ai_drafts.Unavailable:
        return respond(redirect_to=url_for("expert.queue"), message=_("AI xizmati ishlamayapti — keyinroq urinib ko‘ring"))
    return respond(redirect_to=url_for("expert.queue"),
                   message=_("Yangi AI savollari: %(n)s ta, hukmi yangilangani: %(u)s ta, darsda o‘xshashi borligi uchun olinmagani: %(s)s ta",
                             n=r["added"], u=r["updated"], s=r["similar"]))


@bp.post("/navbat/<int:qid>")
def queue_decide(qid):
    """«Ekspert nazorati» (19.12: har qanday manba). Tasdiqlash (tahrirlangan holda) — savol bankka qo'shiladi; rad etish —
    o'chiriladi (berilgan bo'lsa arxivlanadi, natijalar qayta hisoblanib o'qituvchiga xabar boradi)."""
    from ..services import att_intake
    q = _own_question(qid)
    if q is None or q.status != "review":
        return respond(errors={"text": _("Savol topilmadi yoki allaqachon ko‘rib chiqilgan")}, template="expert/queue.html",
                       items=[], page=1, pages=1, total=0, found=0, f={}, lessons=None, **_ctx())
    if field("action") == "reject":
        if q.source == "att" and not seen_ever(q.id):
            att_intake.reject(q, current_user.id)
        else:
            qb.reject(qid, current_user.id)
        return respond(redirect_to=url_for("expert.queue"), message=_("Savol rad etildi va o‘chirildi"))
    text = field("text") or q.text
    opts = [o.strip() for o in request.form.getlist("opt")]
    right = sorted({int(r) for r in request.form.getlist("right") if r.isdigit()})
    if q.source == "att":                               # attestatsiya savoli: dars va tur bilan birga (att_intake.approve)
        errors = att_intake.approve(q, current_user.id, subtopic_id=q.subtopic_id, ptype=str(q.ptype_id) if q.ptype_id else "auto",
                                    text=text, options=opts if q.type in ("single", "multiple") else None, right=right,
                                    value=opts[0] if q.type == "open" and opts else (q.answer or {}).get("value", ""),
                                    steps=(q.data or {}).get("steps") or [], explanation=q.explanation or "")
        return respond(errors={k: _(v) for k, v in errors.items()}, template="expert/queue.html", items=[], page=1, pages=1,
                       total=0, found=0, f={}, lessons=None, **_ctx(),
                       redirect_to=url_for("expert.queue"), message=_("Savol tasdiqlandi va savollar bankiga qo‘shildi"))
    data, answer = dict(q.data or {}), dict(q.answer or {})
    data.pop(ai_drafts.CHECK_KEY, None)                 # ikkinchi model tekshiruvi faqat navbat uchun
    errors = {}
    if q.type in ("single", "multiple") and opts:
        keep = [i for i, o in enumerate(opts) if o]
        if len(keep) < 2:
            errors = {"opt": _("Kamida 2 ta javob varianti bo‘lsin")}
        keys = [keep.index(i) for i in right if i in keep]
        if not errors and not keys:
            errors = {"opt": _("To‘g‘ri javobni belgilang")}
        data["options"], answer["keys"] = [opts[i] for i in keep], keys
    elif q.type == "open" and opts and opts[0]:
        answer["value"] = opts[0]
    if not errors:
        try:
            qb.save({**qb._snapshot(q), "text": text, "data": data, "answer": answer}, current_user.id, qid)
            from ..services import certificates
            certificates.retry(qid)                     # shu savolni kutayotgan yakuniy diagnostika — sertifikat
        except qb.FormError as e:
            errors = {"opt" if k != "text" else "text": v for k, v in e.errors.items()}
    return respond(errors=errors, template="expert/queue.html", items=[], page=1, pages=1, total=0, found=0, f={},
                   lessons=None, **_ctx(),
                   redirect_to=url_for("expert.queue"), message=_("Savol tasdiqlandi va savollar bankiga qo‘shildi"))


# ---------- Savol muharriri ----------

def _format_of(d: dict) -> str:
    """JSON'dan yuklangan savollarda format yozilmagan bo'ladi: qo'shimchasidan aniqlanadi (aks holda tahrirda yo'qolardi)."""
    for key, fmt in (("sheet", "excel"), ("scratch", "scratch"), ("logo", "logo"), ("ui", "tugma"), ("code", "kod")):
        if d.get(key):
            return fmt
    if d.get("table"):
        return "jadval"
    if d.get("diagram"):
        return "chizma"
    if d.get("image"):
        return "chizma" if d.get("format") == "chizma" else "rasm"
    return "matn"


def _init_from_question(q) -> dict:
    """Mavjud savol → muharrir boshlang'ich holati."""
    from ..models import Subtopic, Topic
    sub = db.session.get(Subtopic, q.subtopic_id)
    topic = db.session.get(Topic, sub.topic_id)
    d, a = q.data or {}, q.answer or {}
    init = {"id": q.id, "topic": str(topic.section_id), "lesson": str(topic.id), "subtopic": str(sub.id),
            "level": qb.DIFF_TO_LEVEL[q.difficulty], "kind": qb.TYPE_TO_KIND[q.type], "fmt": _format_of(d),
            "text": q.text, "why": q.explanation or "", "time": q.time_limit_s or 60,
            "opts": d.get("options") or ["", "", "", ""], "right": a.get("keys") or [0],
            "notes": a.get("notes") or [""] * len(d.get("options") or [0] * 4), "code": d.get("code", ""), "lang": d.get("lang", "python"), "show": d.get("show", "code"), "html": d.get("html", ""),
            "sheet": "\n".join(" | ".join(r) for r in (d.get("sheet") or {}).get("rows", [])), "sheet_active": (d.get("sheet") or {}).get("active", ""),
            "sheet_formula": (d.get("sheet") or {}).get("formula", ""), "scratch": d.get("scratch", ""), "logo": (d.get("logo") or {}).get("src", ""),
            "logo_show": (d.get("logo") or {}).get("show", "both"), "ui": d.get("ui", []), "view": d.get("option_view", ""),
            "typed": {True: "ha", False: "yoq"}.get(d.get("typed"), ""), "typed_alt": ", ".join(d.get("typed_accept", [])),
            "pairs": [[l, d.get("right", [])[r]] for l, r in zip(d.get("left", []), a.get("pairs", []))] or [["", ""]] * 3,
            "answer": a.get("value", ""), "answer_alt": ", ".join(a.get("accept", [])),
            "diagram": d.get("diagram", ""), "image": (d.get("image") or {}).get("src", ""),
            "image_alt": (d.get("image") or {}).get("alt", ""), "table": ([d["table"]["head"]] if (d.get("table") or {}).get("head") else []) + (d.get("table") or {}).get("rows", []),
            "table_head": bool((d.get("table") or {}).get("head")), "steps": "\n".join(d.get("steps") or [])}
    return init


def _init_from_form() -> dict:
    """Xato bilan qaytgan forma — kiritilganlar saqlanadi."""
    g = request.form.getlist
    return {"id": field("id"), "topic": field("topic"), "lesson": field("lesson"), "subtopic": field("subtopic"),
            "level": field("level") or "O‘rta", "kind": field("kind") or "yopiq", "fmt": field("format") or "matn",
            "text": field("text"), "why": field("why"), "time": field("time") or 60, "steps": request.form.get("steps", ""),
            "opts": g("opt") or ["", "", "", ""], "right": [int(r) for r in g("right") if r.isdigit()] or [0],
            "notes": g("opt_note") or [""] * 4, "code": request.form.get("code", ""),
            **{k: field(k) for k in ("lang", "show", "sheet_active", "sheet_formula", "logo_show", "view", "typed", "typed_alt")},
            **{k: request.form.get(k, "") for k in ("html", "sheet", "scratch", "logo")}, "ui": request.form.getlist("ui"),
            "pairs": [list(p) for p in zip(g("left"), g("right_txt"))] or [["", ""]] * 3,
            "answer": field("answer"), "answer_alt": field("answer_alt"), "diagram": field("diagram"),
            "image": field("image_keep"), "image_alt": field("image_alt"), "table": _table_rows(), "table_head": bool(field("table_head")),
            "ptype": field("ptype")}


def _raw(name: str, limit: int) -> str:
    """Ko'p qatorli maydon: boshidagi bo'sh joylar ahamiyatli."""
    return request.form.get(name, "").replace("\r\n", "\n").strip("\n").rstrip()[:limit]


def _media_data(fmt: str) -> tuple[dict, str | None]:
    """Formatga xos data maydonlari (services/media.py) yoki xato matni."""
    if fmt == "kod":
        code, lang, show = _raw("code", media.CODE_MAX), field("lang") or "python", field("show") or "code"
        if not code.strip():
            return {}, _("Kodni kiriting")
        d = {"code": code, "lang": lang}
        if lang in ("html", "css") and show != "code":
            d["show"] = show
            if lang == "css" and _raw("html", media.HTML_MAX).strip():
                d["html"] = _raw("html", media.HTML_MAX)
    elif fmt == "excel":
        rows = [[c.strip()[:100] for c in line.split("|")] for line in _raw("sheet", 8000).split("\n") if line.strip()]
        if not rows:
            return {}, _("Excel kataklarini kiriting")
        sheet = {"rows": rows}
        if field("sheet_active"):
            sheet["active"] = field("sheet_active").upper()
        if field("sheet_formula"):
            sheet["formula"] = field("sheet_formula")
        d = {"sheet": sheet}
    elif fmt == "scratch":
        d = {"scratch": _raw("scratch", 4000)}
    elif fmt == "logo":
        d = {"logo": {"src": " ".join(request.form.get("logo", "").split())[:1000], "show": field("logo_show") or "both"}}
    elif fmt == "tugma":
        d = {"ui": request.form.getlist("ui")}
    else:
        return {}, None
    errs = media.check(d)
    return d, (_("Format xatosi: %(e)s", e=errs[0]) if errs else None)


@bp.post("/savol/korinish")
def editor_preview():
    """Muharrirda oldindan ko'rish: format va variantlar qanday chiqishi (bazaga yozilmaydi)."""
    d, err = _media_data(field("format"))
    view = field("view") if field("view") in media.OPTION_VIEWS else None
    return jsonify(ok=err is None, error=err, html="" if err else str(media.render(d)),
                   src=field("text").replace("\r\n", "\n"), text=str(text_tables.html(field("text"))),
                   options=[str(media.option(o.strip(), view)) for o in request.form.getlist("opt")[:10]])


def _table_rows() -> list[list[str]]:
    try:
        rows_n, cols_n = min(12, int(field("rows") or 0)), min(8, int(field("cols") or 0))
    except ValueError:
        return []
    rows = [[field(f"cell_{r}_{c}")[:200] for c in range(1, cols_n + 1)] for r in range(1, rows_n + 1)]
    return [r for r in rows if any(r)]


def _payload() -> tuple[dict | None, dict]:
    """Forma → savol (question_bank.save uchun) yoki xatolar."""
    kind, level, fmt = field("kind"), field("level"), field("format")
    tree = qb.content_tree(experts.my_areas())
    lessons = _lessons(tree, field("topic")) or []
    subs = next((l["subtopics"] for l in lessons if str(l["id"]) == field("lesson")), [])
    errors = validate({
        "topic": (field("topic"), lambda v: None if lessons else _("Bo‘limni tanlang")),
        "lesson": (field("lesson"), lambda v: None if subs else _("Mavzuni tanlang")),
        "subtopic": (field("subtopic"), lambda v: None if any(str(s["id"]) == v for s in subs) else _("Darsni tanlang")),
        "level": (level, lambda v: None if v in qb.LEVEL_TO_DIFF else _("Qiyinlik darajasini tanlang")),
        "kind": (kind, lambda v: None if v in qb.KIND_TO_TYPE else _("Savol turini tanlang")),
        "format": (fmt, lambda v: None if v in m.Q_FORMATS else _("Savol formatini tanlang")),
        "time": (field("time"), lambda v: None if v.isdigit() and 10 <= int(v) <= 1800 else _("Vaqt 10–1800 soniya oralig‘ida bo‘lsin")),
        "text": (field("text"), lambda v: required(v, _("Savol matnini kiriting"))),
    })
    if errors:
        return None, errors
    part, err = _media_data(fmt)
    if err:
        return None, {"text": err}
    data, answer = {"format": fmt, **part}, {}
    if field("view") and kind in ("yopiq", "kop"):
        data["option_view"] = field("view")
    if kind == "yopiq":                 # o'quv testlarida javob yoziladimi (services/typed_answer.py): avto / ha / yo'q
        if field("typed") in ("ha", "yoq"):
            data["typed"] = field("typed") == "ha"
        alt = [x.strip()[:100] for x in field("typed_alt").split(",") if x.strip()][:10]
        if alt:
            data["typed_accept"] = alt
    g = request.form.getlist
    if kind == "ochiq":
        if not field("answer"):
            return None, {"answer": _("To‘g‘ri javobni kiriting")}
        if not typed_answer.fits(field("answer")):
            return None, {"answer": _("Ochiq savolda javob butun son yoki 3 belgigacha matn bo‘lsin. Kasr son yoki uzunroq javob uchun yopiq savol tuzing")}
        answer = {"value": field("answer")}
        alt = [x.strip() for x in field("answer_alt").split(",") if x.strip()]
        if alt:
            answer["accept"] = alt
    elif kind == "moslash":
        pairs = [(a.strip(), b.strip()) for a, b in zip(g("left"), g("right_txt")) if a.strip() and b.strip()]
        if len(pairs) < 2:
            return None, {"pairs": _("Kamida 2 ta to‘liq juftlik kiriting")}
        data.update(left=[a for a, _b in pairs], right=[b for _a, b in pairs])
        answer = {"pairs": list(range(len(pairs)))}   # testda o'ng ustun aralashtirib beriladi
    else:
        opts = [o.strip() for o in g("opt")]
        keep = [i for i, o in enumerate(opts) if o]
        marks = [int(r) for r in g("right") if r.isdigit() and int(r) in keep]
        if len(keep) < 2:
            return None, {"opt": _("Kamida 2 ta javob varianti bo‘lsin")}
        if not marks:
            return None, {"opt": _("To‘g‘ri javobni belgilang")}
        if kind == "kop" and len(marks) < 2:
            return None, {"opt": _("Ko‘p javobli savolda kamida 2 ta to‘g‘ri javob bo‘lsin")}
        if kind == "yopiq" and len(marks) != 1:
            return None, {"opt": _("Bitta to‘g‘ri javobni belgilang")}
        data["options"] = [opts[i] for i in keep]
        answer = {"keys": sorted(keep.index(i) for i in marks)}
        notes = [n.strip()[:500] for n in g("opt_note")]
        notes = [notes[i] if i < len(notes) else "" for i in keep]
        if any(notes):
            answer["notes"] = notes
    # Format qo'shimchalari
    try:
        if fmt == "rasm":
            src = save_image(request.files.get("image")) or field("image_keep")
            if not src:
                return None, {"text": _("Rasmni yuklang")}
            data["image"] = {"src": src, "alt": field("image_alt")}
        elif fmt == "chizma":
            src = save_image(request.files.get("diagram_file"))
            if src:
                data["image"] = {"src": src, "alt": field("image_alt") or _("Chizma")}
            elif field("diagram"):
                data["diagram"] = field("diagram")[:5000]
            elif field("image_keep"):
                data["image"] = {"src": field("image_keep"), "alt": field("image_alt") or _("Chizma")}
            else:
                return None, {"text": _("Chizma matnini kiriting yoki rasmini yuklang")}
        elif fmt == "jadval":
            rows = _table_rows()
            if not rows:
                return None, {"text": _("Jadvalni to‘ldiring")}
            data["table"] = {"head": rows[0], "rows": rows[1:]} if field("table_head") and len(rows) > 1 else {"rows": rows}
    except UploadError as e:
        return None, {"text": str(e)}
    payload = {"subtopic_id": int(field("subtopic")), "type": qb.KIND_TO_TYPE[kind], "difficulty": qb.LEVEL_TO_DIFF[level],
               "text": field("text")[:3000], "data": data, "answer": answer, "explanation": field("why")[:2000] or None,
               "time_limit_s": int(field("time"))}
    return payload, {}


# Muharrir formasida yo'q, lekin dars oqimi uchun kerak ma'lumotlar: tahrirda saqlanadi (09.12; oldin yo'qolardi)
KEEP_DATA = ("steps", "att", "att_src")


def _keep_flow_data(payload: dict, qid: int | None) -> None:
    """Yechim qadamlari formadan; oqim savoli tahrirlansa «tahrir» belgisi — `flask oqim-yuklash` uni bosib ketmaydi."""
    from ..models import Question
    from ..services import flow_content as fc
    old = db.session.get(Question, qid) if qid else None
    data = payload.setdefault("data", {})
    if old is not None:
        for k in KEEP_DATA:
            if k in (old.data or {}):
                data.setdefault(k, old.data[k])
        if (old.sig or "").startswith("oqim:"):
            data[fc.EDITED] = True
    steps = [" ".join(x.split())[:400] for x in request.form.get("steps", "").splitlines() if x.strip()][:10]
    if steps:
        data["steps"] = steps
    elif "steps" in request.form:
        data.pop("steps", None)


@bp.get("/savol")
def editor():
    qid = request.args.get("id", type=int)
    init = None
    if qid:
        q = _own_question(qid)
        if q is None or q.status == "archived":
            abort(404)
        init = _init_from_question(q)
    elif request.args.get("dars", type=int):            # dars sahifasidan «Savol qo'shish» (19.12): dars oldindan tanlangan
        from ..models import Subtopic, Topic
        sub = db.session.get(Subtopic, request.args.get("dars", type=int))
        if sub is not None:
            experts.require_section(experts.section_of_subtopic(sub.id))
            topic = db.session.get(Topic, sub.topic_id)
            init = {"topic": str(topic.section_id), "lesson": str(topic.id), "subtopic": str(sub.id),
                    "ptype": request.args.get("tip", "")}
    return render_template("expert/editor.html", init=init, **_ctx())


@bp.post("/savol")
def editor_save():
    """Yangi savol yoki tahrir (id maydoni). Turi bo'yicha javoblar: yopiq — bitta to'g'ri; ko'p javobli —
    bir nechta to'g'ri; moslashtirish — juftliklar; ochiq — to'g'ri javob matni (va boshqa yozilishlar)."""
    qid = int(field("id")) if field("id").isdigit() else None
    if qid and _own_question(qid) is None:
        abort(404)
    payload, errors = _payload()
    if not errors:
        _keep_flow_data(payload, qid)
        try:
            row = qb.save(payload, current_user.id, qid)
        except qb.FormError as e:
            errors = e.errors
        else:
            _set_tip(row, request.form.get("ptype", type=int))
    back = field("qaytish")
    return respond(errors=errors, template="expert/editor.html", init=_init_from_form(), **_ctx(),
                   redirect_to=back if back.startswith("/ekspert/") and "//" not in back else url_for("expert.questions"),
                   message=_("Savol yangilandi") if qid else _("Savol saqlandi va savollar bankiga qo‘shildi"))


def _set_tip(q, tid: int | None) -> None:
    """Dars tipi sahifasidan qo'shilgan savol (21.12): shu tipga biriktiriladi."""
    from ..models import ProblemType
    pt = db.session.get(ProblemType, tid) if tid else None
    if pt is not None and pt.subtopic_id == q.subtopic_id:
        q.ptype_id = pt.id
        db.session.commit()


@bp.get("/savol/namuna.xlsx")
def excel_sample():
    """Excel orqali savol qo'shish uchun namunaviy fayl (har bir savol turiga misol)."""
    return _xlsx(qb.excel_sample(), "savollar-namuna.xlsx")


def _xlsx(data: bytes, name: str):
    return Response(data, headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"},
                    mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@bp.get("/savollar/eksport.xlsx")
def questions_export():
    """Filtrdagi savollar Excel'da (import formatida)."""
    return _xlsx(qb.export_excel(qb.Filters.from_args(request.args), experts.my_areas()), "savollar.xlsx")


@bp.post("/savol/excel")
def excel_import():
    """Excel fayldan savollar: yopiq, ko'p javobli, moslashtirish va ochiq (matnli). Fayl to'liq tekshiriladi —
    bitta qatorda xato bo'lsa ham hech narsa yozilmaydi."""
    f = request.files.get("file")
    if not f or not f.filename:
        errors = {"file": _("Excel faylni tanlang")}
    elif not f.filename.lower().endswith(".xlsx"):
        errors = {"file": _("Fayl .xlsx formatida bo‘lsin")}
    else:
        n, errs = qb.import_excel(f.read(), current_user.id, experts.my_areas())
        errors = {"file": "; ".join(errs)} if errs else {}
    return respond(errors=errors, template="expert/editor.html", init=None, **_ctx(),
                   redirect_to=url_for("expert.questions"),
                   message=_("%(n)s ta savol savollar bankiga qo‘shildi", n=n) if not errors else None)


@bp.post("/savollar/<int:qid>/ochirish")
def question_delete(qid):
    """«O'chirish» — arxivlash: savol testlarga tushmaydi, o'tgan natijalar va versiyalar saqlanadi."""
    if _own_question(qid) is None or not qb.archive(qid, current_user.id):
        return respond(errors={"id": _("Savol topilmadi")}, template="expert/questions.html", items=[], found=0, pages=1,
                       page=1, f={}, state=m.Q_STATE, queue_n=0, short=[], lessons=None, **_ctx())
    return respond(redirect_to=url_for("expert.questions"), message=_("Savol o‘chirildi"))


# ---------- E'tirozlar ----------

def _objections_ctx(qid=None):
    areas = experts.my_areas()
    items = rv.queue(areas)
    qid = qid or request.args.get("id", type=int) or (items[0]["id"] if items else None)
    d = rv.detail(qid) if any(o["id"] == qid for o in items) else None
    # 21.12: «Ko'rib chiqilgan» bo'limi (?bolim=yopilgan) — javob berilgan e'tirozlar tarixi
    tab = "done" if request.args.get("bolim") == "yopilgan" else "open"
    return {"items": items, "d": d, "state": m.Q_STATE, "panel": "expert", "tab": tab,
            "done": rv.history(areas) if tab == "done" else [], "done_n": rv.history_count(areas)}


@bp.get("/etirozlar")
def objections():
    return render_template("expert/objections.html", **_objections_ctx())


@bp.post("/etirozlar/<int:qid>")
def objection_decide(qid):
    _own_question(qid)
    action, errors, n = field("action"), {}, 0
    try:
        n = rv.decide(qid, current_user.id, action, field("verdict")[:2000],
                      [int(k) for k in request.form.getlist("keys") if k.isdigit()], field("accept").split(","))
    except qb.FormError as e:
        db.session.rollback()
        errors = e.errors
    to = url_for("expert.editor", id=qid) if action == "fix" else url_for("expert.objections")
    msg = None if errors else (_("Xulosa yuborildi, %(n)s ta natija qayta hisoblandi", n=n) if n else _("Xulosa yuborildi"))
    return respond(errors=errors, template="expert/objections.html", **(_objections_ctx(qid) if errors else {}), redirect_to=to, message=msg)


@bp.post("/etirozlar/<int:qid>/toxtatish")
def objection_pause(qid):
    _own_question(qid)
    on = field("on") == "1"
    ok = rv.pause(qid, current_user.id, on)
    msg = (_("Savol testlardan vaqtincha to‘xtatildi") if on else _("Savol testlarga qaytarildi")) if ok else _("Savol holati o‘zgarmadi")
    return respond(redirect_to=url_for("expert.objections", id=qid), message=msg)


# ---------------- Yechimlar ekspertizasi va yechish usullari (13e) ----------------


# ---------------- Yangi attestatsiya savollari va masala turlari (09.12, services/att_intake.py) ----------------

_NEED.update({"types": "topics", "type_edit": "topics",
              "type_save": "topics", "type_new": "topics", "type_ai": "topics", "lesson_new": "topics"})


def _result(errors: dict | None, url: str, message: str | None = None):
    """JS'li forma — JSON (xato maydon yonida); JS'siz — xato xabar sifatida, sahifaga qaytadi."""
    from flask import flash

    from ..forms import wants_json
    if errors and not wants_json():
        flash(str(next(iter(errors.values()))))
        return redirect(request.referrer or url)
    return respond(errors=errors or None, redirect_to=url, message=message)


def _type_rows(section_id: int | None, areas):
    """Bo'lim darslari: turlari (holati, savollar soni) va turi yo'q tasdiqlangan attestatsiya savollari soni."""
    from ..models import ProblemType, Question, Section, Subtopic, Topic
    secs = db.session.scalars(select(Section).order_by(Section.position)).all()
    if areas is not None:
        secs = [s for s in secs if s.id in areas]
    sec = next((s for s in secs if s.id == section_id), secs[0] if secs else None)
    if sec is None:
        return secs, None, []
    counts = dict(db.session.execute(select(Question.ptype_id, func.count()).where(
        Question.ptype_id.is_not(None), Question.status == "approved").group_by(Question.ptype_id)).all())
    orphans = dict(db.session.execute(select(Question.subtopic_id, func.count()).where(
        Question.source == "att", Question.status == "approved", Question.ptype_id.is_(None)).group_by(Question.subtopic_id)).all())
    review = dict(db.session.execute(select(Question.subtopic_id, func.count()).where(
        Question.status == "review").group_by(Question.subtopic_id)).all())
    load = dict(db.session.execute(select(Question.subtopic_id, func.count()).group_by(Question.subtopic_id)).all())
    topics = []
    for t in db.session.scalars(select(Topic).where(Topic.section_id == sec.id).order_by(Topic.position)):
        lessons = []
        for s in db.session.scalars(select(Subtopic).where(Subtopic.topic_id == t.id).order_by(Subtopic.position)):
            types = db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == s.id)
                                       .order_by(ProblemType.position, ProblemType.id)).all()
            lessons.append({"s": s, "types": [(pt, counts.get(pt.id, 0)) for pt in types], "orphans": orphans.get(s.id, 0),
                            "review": review.get(s.id, 0), "load": load.get(s.id, 0),
                            "konspekt": (s.code or "").endswith(".K")})
        topics.append({"t": t, "lessons": lessons})
    return secs, sec, topics


@bp.get("/turlar")
def types_old():
    return redirect(url_for("expert.types", **request.args), 301)


@bp.get("/mavzular")
def types():
    from ..models import Topic
    areas = experts.my_areas()
    secs, sec, topics = _type_rows(request.args.get("bolim", type=int), areas)
    # Ko'chirish uchun: ruxsatli bo'limlar mavzulari (bo'lim bo'yicha guruhlangan)
    all_topics = [(s, db.session.scalars(select(Topic).where(Topic.section_id == s.id).order_by(Topic.position, Topic.id)).all())
                  for s in secs]
    # 19.12: bo'lim tanlanadi → mavzular; mavzu tanlanadi (?mavzu=) → shu mavzu darslari
    cur = next((t for t in topics if t["t"].id == request.args.get("mavzu", type=int)), None)
    return render_template("expert/types.html", secs=secs, sec=sec, topics=topics, all_topics=all_topics, cur=cur,
                           can_sections=areas is None, **_ctx())


def _own_type(tid: int):
    from ..models import ProblemType
    pt = db.session.get(ProblemType, tid)
    if pt is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(pt.subtopic_id))
    return pt


EDIT_KINDS = ("text", "callout", "table", "sandbox", "mermaid", "quiz")


def _block_form(i: int, b: dict) -> dict:
    """Nazariya bloki → muharrir maydonlari (expert/type_edit.html)."""
    d = b.get("data") or {}
    f = {"i": i, "kind": b.get("kind"), "title": d.get("title", ""), "body": d.get("body") or d.get("text", ""),
         "code": d.get("code", ""), "lang": d.get("lang", ""), "izoh": d.get("izoh", ""), "question": d.get("question", ""),
         "options": "\n".join(str(o) for o in d.get("options") or []), "answer": d.get("answer", 0),
         "head": bool(d.get("head")), "has_svg": bool(d.get("svg"))}
    if b.get("kind") == "table":
        f["rows"] = "\n".join(" | ".join(str(c) for c in r) for r in ([d["head"]] if d.get("head") else []) + list(d.get("rows") or []))
    return f


def _render_svg(code: str) -> str | None:
    from ..services.ai_tutor import Unavailable, _post
    try:
        svg = _post("/v1/chizma", {"code": code}, 90).get("svg")
    except Unavailable:
        return None
    return svg if isinstance(svg, str) and svg.lstrip().startswith("<svg") else None


def _block_from_form(prefix: str, kind: str, old: dict | None, errors: dict) -> dict | None:
    """Forma (<prefix>title, <prefix>body ...) → nazariya bloki. old — oldingi data (svg, why saqlanadi). Xato — errors ga."""
    from ..services import flow_content as fc
    g = lambda k, default="": request.form.get(f"{prefix}{k}", default)
    d = dict(old or {})
    one = lambda v: " ".join(str(v).split())[:200]
    d["title"] = one(g("title", d.get("title", "")))
    if kind in ("text", "callout"):
        d["body"] = g("body", d.get("body") or d.get("text", "")).replace("\r", "").strip()
        d.pop("text", None)
        if not d["body"]:
            return None
    elif kind == "table":
        lines = [x for x in g("rows").replace("\r", "").split("\n") if x.strip()]
        rows = [[c.strip() for c in x.split("|")] for x in lines]
        if not rows:
            return None
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        if g("head"):
            d["head"], d["rows"] = rows[0], rows[1:]
        else:
            d.pop("head", None)
            d["rows"] = rows
    elif kind == "sandbox":
        d["code"] = g("code", d.get("code", "")).replace("\r", "").rstrip() + "\n"
        d["lang"] = g("lang", d.get("lang", "js"))
        d["izoh"] = " ".join(g("izoh", d.get("izoh", "")).split())[:300]
        if d["lang"] not in fc.SANDBOX_LANGS or not d["code"].strip():
            errors["theory"] = _("Kod muhiti: tilni tanlang va kod yozing")
    elif kind == "mermaid":
        code = g("code", d.get("code", "")).replace("\r", "").strip() + "\n"
        if code.strip() and (code != d.get("code") or not d.get("svg")):
            svg = _render_svg(code)
            if svg is None:
                errors["theory"] = _("Sxema chizilmadi: Mermaid matnini tekshiring yoki AI xizmati ishlayotganini tekshiring")
            else:
                d["svg"] = svg
        d["code"] = code
        d["alt"] = d["title"]
        if not d["title"]:
            errors["theory"] = _("Sxemaga sarlavha yozing")
    elif kind == "quiz":
        d["type"] = "choice"
        d["question"] = g("question", d.get("question", "")).strip()
        opts = [x.strip() for x in g("options").replace("\r", "").split("\n") if x.strip()][:6]
        ans = g("answer", str(d.get("answer", 0)))
        d["options"], d["answer"] = opts, int(ans) if ans.isdigit() else 0
        if len(d.get("why") or []) != len(opts):
            d["why"] = [""] * len(opts)
        if not d["question"] or len(opts) < 2 or d["answer"] >= len(opts):
            errors["theory"] = _("Aqliy hujum: savol, kamida 2 variant va to‘g‘ri javob kerak")
    return {"kind": kind, "data": d}


def _type_form(pt) -> dict:
    blocks = [_block_form(i, b) for i, b in enumerate(pt.theory or [])]
    return {"blocks": blocks, "langs": ("js", "python", "sql", "html")}


@bp.get("/tur/<int:tid>")
def type_edit(tid):
    from ..models import Question, Subtopic, Topic
    pt = _own_type(tid)
    sub = db.session.get(Subtopic, pt.subtopic_id)
    qs = db.session.scalars(select(Question).where(Question.ptype_id == pt.id, Question.status.in_(("approved", "review")))
                            .order_by(Question.status, Question.id).limit(60)).all()
    return render_template("expert/type_edit.html", pt=pt, sub=sub, topic=db.session.get(Topic, sub.topic_id), qs=qs,
                           form=_type_form(pt), **_ctx())


@bp.post("/tur/<int:tid>")
def type_save(tid):
    """Tur nomi, xili, nazariya matnlari, usullar, ko'rinishi. Fayl turi tahrirlansa — locked (qayta yuklash bosib ketmaydi)."""
    from ..models import AuditLog, Question
    from ..services import flow_content as fc
    pt = _own_type(tid)
    title = " ".join(field("title").split())[:200]
    errors = {}
    if not title:
        errors["title"] = _("Tur nomini kiriting")
    drop = {int(x) for x in request.form.getlist("drop") if x.isdigit()}
    theory = []
    for i, b in enumerate(pt.theory or []):
        if i in drop:
            continue
        kind = b.get("kind")
        blk = _block_from_form(f"t{i}_", kind, b.get("data"), errors) if kind in EDIT_KINDS else dict(b)
        if blk is not None:
            pos = request.form.get(f"t{i}_pos", "")
            theory.append((float(pos) if pos.replace(".", "", 1).isdigit() else i + 1, i, blk))
    nk = field("new_kind")
    if nk in EDIT_KINDS and nk != "quiz" and (field("new_body") or field("new_code") or field("new_rows")):
        blk = _block_from_form("new_", nk, {}, errors)
        if blk is not None:
            if not blk["data"]["title"]:
                blk["data"]["title"] = title
            theory.append((1e6, 999, blk))
    theory = [b for _p, _i, b in sorted(theory, key=lambda x: (x[0], x[1]))]
    chars = sum(len(str((b.get("data") or {}).get(k) or "")) for b in theory if b.get("kind") in ("text", "callout")
                for k in ("title", "body", "text"))
    if not any(b.get("kind") in ("text", "callout") for b in theory):
        errors["theory"] = _("Kamida bitta nazariya matni bo‘lsin")
    elif chars > fc.THEORY_CHARS + 300:
        errors["theory"] = _("Nazariya matni juda uzun (%(n)s belgi) — qisqartiring", n=chars)
    publish = field("draft") != "1"
    if publish and pt.is_draft:
        n = db.session.scalar(select(func.count()).where(Question.ptype_id == pt.id, Question.status == "approved"))
        if n < fc.MIN_QUESTIONS:
            errors["draft"] = _("O‘quvchilarga ochish uchun turda kamida %(n)s ta tasdiqlangan savol bo‘lsin (hozir %(k)s)",
                                n=fc.MIN_QUESTIONS, k=n)
    if errors:
        return _result(errors, url_for("expert.type_edit", tid=pt.id))
    pt.title, pt.kind = title, field("kind") if field("kind") in ("hisob", "bilim") else pt.kind
    pt.theory, pt.is_draft = theory, not publish                # 20.12: yechish usullari tahrirlanmaydi va ko'rsatilmaydi
    if pt.origin == "fayl":
        pt.locked = True
    db.session.add(AuditLog(actor_id=current_user.id, action="type_edit", entity="problem_types", entity_id=str(pt.id),
                            data={"title": title, "draft": pt.is_draft}))
    db.session.commit()
    return respond(redirect_to=url_for("expert.type_edit", tid=pt.id), message=_("Masala turi saqlandi"))


def _next_position(sid: int) -> int:
    from ..models import ProblemType
    return max(100, (db.session.scalar(select(func.max(ProblemType.position)).where(ProblemType.subtopic_id == sid)) or 0) + 1)


@bp.post("/turlar/yangi")
def type_new():
    from ..models import ProblemType, Subtopic
    sub = db.session.get(Subtopic, request.form.get("subtopic", type=int) or 0)
    if sub is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(sub.id))
    title = " ".join(field("title").split())[:200] or _("Yangi masala turi")
    pt = ProblemType(subtopic_id=sub.id, position=_next_position(sub.id), title=title, origin="baza", is_draft=True,
                     kind=field("kind") if field("kind") in ("hisob", "bilim") else "hisob",
                     theory=[{"kind": "text", "data": {"title": title, "body": ""}}], methods=[])
    db.session.add(pt)
    db.session.commit()
    return redirect(url_for("expert.type_edit", tid=pt.id))


@bp.post("/turlar/ai/<int:sid>")
def type_ai(sid):
    """Darsdagi turi yo'q attestatsiya savollaridan AI yangi tur qoralamasini tuzadi; savollar shu turga o'tadi,
    turga yangi mashq savollari fon vazifasida so'raladi (ekspert navbatiga)."""
    from ..models import ProblemType, Question, Subtopic
    from ..services import jobs
    from ..services.ai_tutor import Unavailable, _post
    sub = db.session.get(Subtopic, sid)
    if sub is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(sub.id))
    qs = db.session.scalars(select(Question).where(Question.subtopic_id == sid, Question.source == "att",
                                                   Question.status == "approved", Question.ptype_id.is_(None)).limit(8)).all()
    if not qs:
        return _result({"ai": _("Bu darsda turi yo‘q attestatsiya savoli yo‘q")}, url_for("expert.types"))
    have = [t.title for t in db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == sid))]
    def render(q):
        opts = (q.data or {}).get("options") or []
        return q.text + ("\n" + "\n".join(f"{'ABCDEFGH'[i]}) {o}" for i, o in enumerate(opts[:8])) if opts else "")
    try:
        d = _post("/v1/tur-qoralama", {"dars": sub.code, "dars_nomi": sub.title, "mavjud_turlar": have,
                                       "savollar": [render(q) for q in qs]}, 150)
    except Unavailable:
        return _result({"ai": _("AI xizmati hozir javob bermadi — keyinroq urinib ko‘ring yoki turni qo‘lda yarating")},
                       url_for("expert.types"))
    pt = ProblemType(subtopic_id=sid, position=_next_position(sid), title=d["nom"][:200], kind=d.get("tur", "hisob"),
                     origin="baza", is_draft=True, theory=[{"kind": "text", "data": {"title": d["nom"][:200], "body": d["nazariya"]}}],
                     methods=[{"title": m["nom"], "steps": m["qadamlar"]} for m in d["usullar"]])
    db.session.add(pt)
    db.session.flush()
    for q in qs:
        q.ptype_id = pt.id
    jobs.add("ai_tur_savol", {"pt": pt.id}, key=f"ai_tur_savol:{pt.id}")
    db.session.commit()
    return respond(redirect_to=url_for("expert.type_edit", tid=pt.id),
                   message=_("AI qoralamasi tayyor. Tekshiring; yangi mashq savollari tekshiruv navbatiga tushadi."))


@bp.post("/darslar/yangi")
def lesson_new():
    """Katalogda mos dars yo'q yangi savollar uchun: mavzuga yangi dars (kodi «<mavzu>.E<n>», katalog qayta yuklansa qoladi)."""
    import re as _re

    from ..models import Subtopic, Topic
    topic = db.session.get(Topic, request.form.get("topic", type=int) or 0)
    title = " ".join(field("title").split())[:200]
    if topic is None or not topic.code:
        abort(404)
    experts.require_section(topic.section_id)
    if not title:
        return _result({"title": _("Dars nomini kiriting")}, _struct_back(topic.section_id, topic_id=topic.id))
    codes = db.session.scalars(select(Subtopic.code).where(Subtopic.topic_id == topic.id)).all()
    n = 1 + max([int(m.group(1)) for c in codes if c for m in [_re.search(r"\.E(\d+)$", c)] if m] or [0])
    pos = (db.session.scalar(select(func.max(Subtopic.position)).where(Subtopic.topic_id == topic.id)) or 0) + 1
    sub = Subtopic(topic_id=topic.id, title=title, code=f"{topic.code}.E{n}", position=pos, weight=1)
    db.session.add(sub)
    db.session.commit()
    return respond(redirect_to=_struct_back(topic.section_id, topic_id=topic.id), message=_("Yangi dars qo‘shildi: %(c)s", c=sub.code))


@bp.post("/nom")
def rename():
    """Mavzu yoki dars nomi (09.12). Katalog qayta yuklansa ham ekspert nomi qoladi (spec_catalog: «title_edit» jurnali)."""
    from ..models import AuditLog, Subtopic, Topic
    from ..models import Section
    model = {"section": Section, "topic": Topic, "lesson": Subtopic}.get(field("kind"))
    obj = db.session.get(model, request.form.get("id", type=int) or 0) if model else None
    if obj is None:
        abort(404)
    sec = obj.id if model is Section else obj.section_id if model is Topic else experts.section_of_subtopic(obj.id)
    experts.require_section(sec)
    title = " ".join(field("title").split())[:200]
    if not title:
        return _result({"title": _("Nomni kiriting")}, url_for("expert.types"))
    db.session.add(AuditLog(actor_id=current_user.id, action="title_edit", entity=model.__tablename__,
                            entity_id=obj.code or str(obj.id), data={"before": obj.title, "after": title}))
    obj.title = title
    db.session.commit()
    back = _struct_back(sec, topic_id=obj.id if model is Topic else obj.topic_id if model is Subtopic else None)
    if field("qaytish").startswith("/ekspert/") and "//" not in field("qaytish"):
        back = field("qaytish")
    return respond(redirect_to=back, message=_("Nom saqlandi"))


_NEED["rename"] = "topics"


def _expert_code(existing, prefix: str) -> str:
    """Ekspert yaratgan bo'lim/mavzu kodi: «<prefix>E<n>» (spec_catalog.EXPERT_RE — katalog qayta yuklansa qoladi)."""
    import re as _re
    n = 1 + max([int(m.group(1)) for c in existing if c for m in [_re.search(r"(?:^|\.)E(\d+)$", c)] if m] or [0])
    return f"{prefix}E{n}"


@bp.post("/bolimlar/yangi")
def section_new():
    """Yangi bo'lim (18.12). Attestatsiya testidagi kvotasi 0 — admin sozlaydi."""
    from ..models import Course, Section
    title = " ".join(field("title").split())[:200]
    if not title:
        return _result({"title": _("Bo‘lim nomini kiriting")}, url_for("expert.types"))
    if experts.my_areas() is not None:
        abort(403)
    course = db.session.scalar(select(Course).order_by(Course.id).limit(1))
    pos = (db.session.scalar(select(func.max(Section.position))) or 0) + 1
    sec = Section(course_id=course.id, title=title, position=pos, code=_expert_code(db.session.scalars(select(Section.code)), ""))
    db.session.add(sec)
    db.session.commit()
    return respond(redirect_to=url_for("expert.types", bolim=sec.id), message=_("Bo‘lim yaratildi"))


@bp.post("/mavzular/yangi")
def topic_new():
    """Bo'lim ichida yangi mavzu (18.12): darhol nashr qilinadi, darslari ekspert qo'shadi."""
    from ..models import Section, Topic
    sec = db.session.get(Section, request.form.get("section", type=int) or 0)
    if sec is None:
        abort(404)
    experts.require_section(sec.id)
    title = " ".join(field("title").split())[:200]
    if not title:
        return _result({"title": _("Mavzu nomini kiriting")}, _struct_back(sec.id))
    codes = db.session.scalars(select(Topic.code).where(Topic.code.like(f"{sec.code}.E%"))).all()
    pos = (db.session.scalar(select(func.max(Topic.position)).where(Topic.section_id == sec.id)) or 0) + 1
    t = Topic(section_id=sec.id, title=title, position=pos, is_published=True, code=_expert_code(codes, f"{sec.code}."))
    db.session.add(t)
    db.session.commit()
    return respond(redirect_to=_struct_back(sec.id, topic_id=t.id), message=_("Mavzu yaratildi"))


_NEED.update({"section_new": "topics", "topic_new": "topics"})


# ---------------- Tuzilma (19.12): o'chirish, tartib, ko'chirish — services/structure ----------------

STRUCT_ERRORS = {
    "has_topics": _l("Bo‘limda mavzular bor — avval ularni o‘chiring yoki boshqa bo‘limga ko‘chiring"),
    "has_lessons": _l("Mavzuda darslar bor — avval ularni o‘chiring yoki boshqa mavzuga ko‘chiring"),
    "need_target": _l("Darsda savollar bor — ular ko‘chiriladigan darsni tanlang"),
    "self_target": _l("Savollar o‘chirilayotgan darsning o‘ziga ko‘chirilmaydi"),
    "konspekt": _l("Mavzu konspekti o‘z mavzusida qoladi"),
}


def _struct_obj():
    """Formadagi kind/id → (obyekt, bo'limi). Bo'lim amallari faqat barcha bo'limlarga ruxsatli ekspertga."""
    from ..models import Section, Subtopic, Topic
    kind = field("kind")
    model = {"section": Section, "topic": Topic, "lesson": Subtopic}.get(kind)
    obj = db.session.get(model, request.form.get("id", type=int) or 0) if model else None
    if obj is None:
        abort(404)
    if model is Section:
        if experts.my_areas() is not None:
            abort(403)
        return obj, obj.id
    sec = obj.section_id if model is Topic else experts.section_of_subtopic(obj.id)
    experts.require_section(sec)
    return obj, sec


def _struct_back(sec_id, anchor: str | None = None, topic_id=None):
    """«Mavzular va darslar»ga qaytish: tanlangan mavzu (formadagi «mavzu») saqlanadi."""
    topic_id = topic_id or request.form.get("mavzu", type=int)
    if not sec_id:
        return url_for("expert.types")
    return url_for("expert.types", bolim=sec_id, mavzu=topic_id or None, _anchor=anchor)


@bp.post("/tuzilma/ochirish")
def struct_delete():
    from ..models import Section, Subtopic, Topic
    from ..services import structure
    obj, sec = _struct_obj()
    topic_back = obj.topic_id if isinstance(obj, Subtopic) else None
    try:
        if isinstance(obj, Section):
            structure.delete_section(obj, current_user.id)
            sec = None
            msg = _("Bo‘lim o‘chirildi")
        elif isinstance(obj, Topic):
            structure.delete_topic(obj, current_user.id)
            msg = _("Mavzu o‘chirildi")
        else:
            target = db.session.get(Subtopic, request.form.get("target", type=int) or 0)
            if target is not None:
                experts.require_section(experts.section_of_subtopic(target.id))
            moved = structure.delete_lesson(obj, current_user.id, target)
            msg = (_("Dars o‘chirildi; %(q)s ta savol va %(t)s ta tur «%(d)s» darsiga ko‘chdi",
                     q=moved["questions"], t=moved["types"], d=target.title) if moved["questions"] else _("Dars o‘chirildi"))
    except structure.StructureError as e:
        db.session.rollback()
        return _result({"struct": str(STRUCT_ERRORS.get(str(e), e))}, _struct_back(sec))
    db.session.commit()
    if isinstance(obj, Topic):
        return respond(redirect_to=url_for("expert.types", bolim=sec), message=msg)
    return respond(redirect_to=_struct_back(sec, topic_id=topic_back), message=msg)


@bp.post("/tuzilma/tartib")
def struct_move():
    from ..models import Subtopic
    from ..services import structure
    obj, sec = _struct_obj()
    structure.move(obj, request.form.get("step", type=int) or 1, current_user.id)
    db.session.commit()
    anchor = f"t{obj.topic_id}" if isinstance(obj, Subtopic) else None
    return respond(redirect_to=_struct_back(sec, anchor), message=_("Tartib saqlandi"))


@bp.post("/tuzilma/kochirish")
def struct_parent():
    from ..models import Section, Subtopic, Topic
    from ..services import structure
    obj, sec = _struct_obj()
    if isinstance(obj, Section):
        abort(400)
    if isinstance(obj, Topic):
        new = db.session.get(Section, request.form.get("parent", type=int) or 0)
        if new is None:
            abort(404)
        experts.require_section(new.id)
        structure.reparent_topic(obj, new, current_user.id)
        to, anchor, keep = new.id, f"t{obj.id}", obj.id
    else:
        new = db.session.get(Topic, request.form.get("parent", type=int) or 0)
        if new is None:
            abort(404)
        experts.require_section(new.section_id)
        try:
            structure.reparent_lesson(obj, new, current_user.id)
        except structure.StructureError as e:
            db.session.rollback()
            return _result({"struct": str(STRUCT_ERRORS.get(str(e), e))}, _struct_back(sec))
        to, anchor, keep = new.section_id, f"t{new.id}", new.id
        if field("qaytish") == "dars":
            db.session.commit()
            return respond(redirect_to=url_for("expert.lesson_page", sid=obj.id), message=_("Ko‘chirildi"))
    db.session.commit()
    return respond(redirect_to=_struct_back(to, anchor, topic_id=keep), message=_("Ko‘chirildi"))


_NEED.update({"struct_delete": "topics", "struct_move": "topics", "struct_parent": "topics"})


# ---------------- Ekspert dars sahifasi (18.12): namunaviy savol, javoblar, usullar va darsning barcha testlari ----------------

def _q_view(q) -> dict:
    d, a = q.data or {}, q.answer or {}
    opts = d.get("options") or []
    keys = a.get("keys") or []
    return {"q": q, "options": [{"text": o, "right": i in keys} for i, o in enumerate(opts)], "value": a.get("value"),
            "pairs": list(zip(d.get("left") or [], [(d.get("right") or [])[k] for k in a.get("pairs") or [] if k < len(d.get("right") or [])])),
            "steps": d.get("steps") or ([q.explanation] if q.explanation else []), "media": media.render(d),
            "ai": (d.get(ai_drafts.CHECK_KEY) or {}).get("verdict")}


def _lesson_data(sid: int) -> dict:
    from ..models import ProblemType, Question, Section, Subtopic, Topic
    sub = db.session.get(Subtopic, sid)
    if sub is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(sid))
    topic = db.session.get(Topic, sub.topic_id)
    sec = db.session.get(Section, topic.section_id)
    types = db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == sid).order_by(ProblemType.position, ProblemType.id)).all()
    rows = db.session.scalars(select(Question).where(Question.subtopic_id == sid, Question.status.in_(("approved", "review")))
                              .order_by(Question.status.desc(), Question.id)).all()
    att = next((q for q in rows if (q.sig or "").endswith(":att")), None)
    return {"sub": sub, "topic": topic, "sec": sec, "types": types, "rows": rows, "att_q": att,
            "att": _q_view(att) if att else None, "total": len(rows), "review": sum(q.status == "review" for q in rows)}


@bp.get("/dars/<int:sid>")
def lesson_page(sid):
    """Ekspert dars sahifasi (20.12): dars turi, video, dars matni, qo'shimcha manbalar, attestatsiya savoli va darsning
    savollariga havola. Masala turlari va yechish usullari bu sahifada ko'rsatilmaydi."""
    d = _lesson_data(sid)
    att = d.pop("att_q")
    info = ((att.data or {}).get("att") or {}) if att else {}
    d.pop("rows")
    from ..services import content_editor as ce
    from ..services import lesson_flow as lf
    from ..services import video
    test = {"kind": lf.kind_of(d["sub"]), "n": lf.TEST_N, "text_n": lf.TEXT_N, "text_pass": lf.TEXT_PASS}
    # 20.12: darsni ko'chirish / o'chirish shu sahifada (Mavzular ro'yxatida faqat tartib)
    from ..models import Question, Section, Subtopic, Topic
    areas = experts.my_areas()
    sec_rows = [s2 for s2 in db.session.scalars(select(Section).order_by(Section.position)) if areas is None or s2.id in areas]
    move_to = [(s2, db.session.scalars(select(Topic).where(Topic.section_id == s2.id).order_by(Topic.position, Topic.id)).all())
               for s2 in sec_rows]
    sid_q = Question.subtopic_id == sid
    manage = {"load": db.session.scalar(select(func.count()).where(sid_q)),
              "orphans": db.session.scalar(select(func.count()).where(sid_q, Question.ptype_id.is_(None),
                                                                      Question.status.in_(("approved", "review")))),
              "konspekt": (d["sub"].code or "").endswith(".K"),
              "siblings": db.session.scalars(select(Subtopic).where(Subtopic.topic_id == d["topic"].id, Subtopic.id != sid)
                                             .order_by(Subtopic.position, Subtopic.id)).all(),
              "move_to": move_to}
    return render_template("expert/lesson_page.html", att_src=info.get("manba"), test=test, manage=manage,
                           video_embed=video.embed(d["sub"].video_url), materials=ce.materials_view(sid, lf.types_of(sid)), resources=lf.resources(sid),
                           block_kinds=ce.LESSON_KINDS, **d, **_ctx())


@bp.get("/dars/<int:sid>/savollar")
def lesson_questions(sid):
    """Darsning barcha savollari tiplar bo'yicha (21.12): har tipda tasdiqlangan savollarning darajalar soni."""
    d = _lesson_data(sid)
    rows, att = d.pop("rows"), d.pop("att_q")
    groups = []
    for pt in d["types"]:
        qs = [q for q in rows if q.ptype_id == pt.id and q is not att]
        levels = {d: sum(q.difficulty == d and q.status == "approved" for q in qs) for d in ("easy", "medium", "hard")}
        groups.append({"pt": pt, "qs": [_q_view(q) for q in qs], "review": sum(q.status == "review" for q in qs), "levels": levels})
    loose = [_q_view(q) for q in rows if q.ptype_id is None and q is not att]
    return render_template("expert/lesson_questions.html", groups=groups, loose=loose, **d, **_ctx())


@bp.post("/dars/savol/<int:qid>")
def lesson_question(qid):
    """Dars sahifasidagi savol: tasdiqlash (tip tanlangan bo'lsin), o'chirish (AI savoli rad etilsa o'quvchiga xabar),
    tip va daraja tanlash (21.12; «Yangi tip» — darsga yangi tip qo'shiladi)."""
    from ..models import ProblemType
    from ..services import att_intake
    q = _own_question(qid)
    if q is None:
        abort(404)
    back = field("qaytish") if field("qaytish").startswith("/ekspert/") and "//" not in field("qaytish") \
        else url_for("expert.lesson_questions", sid=q.subtopic_id)
    action = field("action")
    if action == "approve" and q.status == "review":
        if q.ptype_id is None and not (q.sig or "").endswith(":att"):
            return _result({"q": _("Avval savol tipini tanlang")}, back)
        data = {k: v for k, v in (q.data or {}).items() if k != ai_drafts.CHECK_KEY}
        try:
            qb.save({**qb._snapshot(q), "data": data}, current_user.id, qid, status="approved")
        except qb.FormError as e:
            return _result({"q": next(iter(e.errors.values()))}, back)
        return respond(redirect_to=f"{back}#q{q.id}", message=_("Savol tasdiqlandi"))
    if action == "delete":
        if q.status == "review" and q.source == "att" and not seen_ever(q.id):
            att_intake.reject(q, current_user.id)
        elif q.status == "review":
            qb.reject(qid, current_user.id)
        else:
            qb.archive(qid, current_user.id)
        return respond(redirect_to=back, message=_("Savol o‘chirildi"))
    if action == "tip":
        from ..services import flow_content as fc
        if field("ptype") == "new":
            pt = _new_tip(q.subtopic_id)
        else:
            tid = request.form.get("ptype", type=int)
            pt = db.session.get(ProblemType, tid) if tid else None
        if pt is not None and pt.subtopic_id == q.subtopic_id:
            if (q.sig or "").endswith(":att"):        # attestatsiya savoli alohida: tipi data.att.tur da (0 dan)
                order = [t.id for t in db.session.scalars(select(ProblemType).where(ProblemType.subtopic_id == q.subtopic_id)
                                                          .order_by(ProblemType.position, ProblemType.id))]
                d = dict(q.data or {})
                d["att"] = {**(d.get("att") or {}), "tur": order.index(pt.id)}
                q.data = d
            else:
                q.ptype_id = pt.id
        if field("level") in qb.DIFF_TO_LEVEL:
            q.difficulty = field("level")
        if (q.sig or "").startswith("oqim:"):        # ekspert tanlovi qayta yuklashda fayldan bosib ketilmaydi
            q.data = {**(q.data or {}), fc.EDITED: True}
        db.session.commit()
        return respond(redirect_to=f"{back}#q{q.id}", message=_("Savol tipi va darajasi saqlandi"))
    abort(400)


def _new_tip(sid: int):
    """Darsga yangi tip (21.12): oxirgi o'rinda, nomi «<harf> tip» — tiplar sahifasida o'zgartiriladi."""
    from ..models import ProblemType
    from ..services.lesson_flow import tip_letter
    n = db.session.scalar(select(func.count()).where(ProblemType.subtopic_id == sid))
    last = db.session.scalar(select(func.max(ProblemType.position)).where(ProblemType.subtopic_id == sid))
    pt = ProblemType(subtopic_id=sid, position=(last if last is not None else -1) + 1, title=_("%(l)s tip", l=tip_letter(n)),
                     kind="bilim", origin="baza", theory=[], methods=[])
    db.session.add(pt)
    db.session.flush()
    return pt


_NEED.update({"lesson_page": "topics", "lesson_questions": "topics", "lesson_question": "review"})


# ---------- Dars videosi va qo'shimcha manbalari (20.12) ----------

@bp.post("/dars/<int:sid>/video")
def lesson_video(sid):
    """Dars yechimi video darsi: YouTube havolasi (bo'sh — olib tashlanadi). O'quvchi testdan o'tolmasa shu video ochiladi."""
    from ..models import AuditLog, Subtopic
    from ..services import video
    sub = db.session.get(Subtopic, sid)
    if sub is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(sid))
    back = url_for("expert.lesson_page", sid=sid, _anchor="video")
    raw = field("url").strip()
    url = video.normalize(raw) if raw else None
    if raw and url is None:
        return _result({"url": _("YouTube havolasini kiriting (masalan, https://youtu.be/…)")}, back)
    if url != sub.video_url:
        db.session.add(AuditLog(actor_id=current_user.id, action="video_edit", entity="subtopics", entity_id=sub.code or str(sub.id),
                                data={"before": sub.video_url, "after": url}))
        sub.video_url = url
        db.session.commit()
    return respond(redirect_to=back, message=_("Video bog‘landi") if url else _("Video olib tashlandi"))


def _resource_fields() -> tuple[dict, dict]:
    title = " ".join(field("title").split())[:200]
    url = field("url").strip()[:500]
    note = " ".join(field("note").split())[:300] or None
    errors = {}
    if not title:
        errors["title"] = _("Manba nomini kiriting")
    if not (url.startswith("https://") or url.startswith("http://")) or " " in url or len(url) < 12:
        errors["url"] = _("To‘liq havolani kiriting (https://…)")
    return {"title": title, "url": url, "note": note}, errors


@bp.post("/dars/<int:sid>/manba")
def resource_new(sid):
    """Dars uchun qo'shimcha manba (20.12, dars sahifasida): nomi, havolasi (maqola, PDF, sayt, video), izoh."""
    from ..models import LessonResource, Subtopic
    if db.session.get(Subtopic, sid) is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(sid))
    back = url_for("expert.lesson_page", sid=sid, _anchor="manbalar")
    data, errors = _resource_fields()
    if errors:
        return _result(errors, back)
    last = db.session.scalar(select(func.max(LessonResource.position)).where(LessonResource.subtopic_id == sid))
    db.session.add(LessonResource(subtopic_id=sid, position=(last or 0) + 1, author_id=current_user.id, **data))
    db.session.commit()
    return respond(redirect_to=back, message=_("Manba qo‘shildi"))


@bp.post("/manba/<int:rid>")
def resource_edit(rid):
    """Manbani tahrirlash (action=save), o'chirish (delete) yoki tartibini o'zgartirish (up/down)."""
    from ..models import LessonResource
    r = db.session.get(LessonResource, rid)
    if r is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(r.subtopic_id))
    back = url_for("expert.lesson_page", sid=r.subtopic_id, _anchor="manbalar")
    action = field("action")
    if action == "delete":
        db.session.delete(r)
        db.session.commit()
        return respond(redirect_to=back, message=_("Manba o‘chirildi"))
    if action in ("up", "down"):
        rows = db.session.scalars(select(LessonResource).where(LessonResource.subtopic_id == r.subtopic_id)
                                  .order_by(LessonResource.position, LessonResource.id)).all()
        i = rows.index(r)
        j = i - 1 if action == "up" else i + 1
        if 0 <= j < len(rows):
            rows[i], rows[j] = rows[j], rows[i]
            for k, x in enumerate(rows, 1):
                x.position = k
            db.session.commit()
        return respond(redirect_to=back)
    data, errors = _resource_fields()
    if errors:
        return _result(errors, back)
    for k, v in data.items():
        setattr(r, k, v)
    db.session.commit()
    return respond(redirect_to=back, message=_("Manba saqlandi"))


_NEED.update({"lesson_video": "topics", "resource_new": "topics", "resource_edit": "topics"})


def _block_fields() -> dict:
    """Blok formasi → muharrir maydonlari. Rasm fayli tanlangan bo'lsa — yuklanadi (src)."""
    f = {k: request.form.get(k, "") for k in ("title", "body", "code", "lang", "src", "alt", "caption", "tex", "izoh", "fig", "intro")}
    f["head"] = request.form.get("head") == "1"
    src = save_image(request.files.get("image"))
    if src:
        f["src"] = src
    return f


@bp.post("/dars/<int:sid>/blok")
def lesson_block_new(sid):
    """Yangi material (material=new: sarlavha va tanlangan usul) yoki materialga blok (material=<blok id>): matn, rasm, chizma (sxema),
    jadval, formula, kod yoki eslatma (20.12, materiallar — 22.12). material berilmasa — dars oxiriga."""
    from ..models import Subtopic
    from ..services import content_editor as ce
    if db.session.get(Subtopic, sid) is None:
        abort(404)
    experts.require_section(experts.section_of_subtopic(sid))
    back = url_for("expert.lesson_page", sid=sid, _anchor="matn")
    try:
        to = field("material")
        if to == "new":
            b = ce.add_material(sid, _block_fields(), current_user.id, field("kind") or "text")
        elif to:
            b = ce.add_to_material(sid, int(to) if to.isdigit() else 0, field("kind"), _block_fields(), current_user.id)
        else:
            b = ce.save_block(sid, field("kind"), _block_fields(), current_user.id)
    except (ce.EditError, UploadError) as e:
        db.session.rollback()
        return _result({"block": str(e)}, back)
    db.session.commit()
    return respond(redirect_to=url_for("expert.lesson_page", sid=sid, _anchor=f"{'m' if to == 'new' else 'b'}{b.id}"), message=_("Material qo‘shildi") if to == "new" else _("Blok qo‘shildi"))


@bp.post("/material/<int:bid>")
def lesson_material_edit(bid):
    """Materialni butunligicha surish (up/down) yoki o'chirish (delete); bid — materialdagi istalgan blok."""
    from ..models import ContentBlock
    from ..services import content_editor as ce
    b = db.session.get(ContentBlock, bid)
    if b is None:
        abort(404)
    sid = b.subtopic_id
    experts.require_section(experts.section_of_subtopic(sid))
    action = field("action")
    if action == "delete":
        ce.delete_material(bid, current_user.id)
        db.session.commit()
        return respond(redirect_to=url_for("expert.lesson_page", sid=sid, _anchor="matn"), message=_("Material o‘chirildi"))
    if action == "tips":                               # 22.12: material qaysi tiplarga tegishli
        ce.set_tips(bid, request.form.getlist("tip", type=int), current_user.id)
        db.session.commit()
        return respond(redirect_to=url_for("expert.lesson_page", sid=sid, _anchor=f"m{bid}"), message=_("Material tiplari saqlandi"))
    if action not in ("up", "down"):
        abort(400)
    ce.move_material(bid, -1 if action == "up" else 1)
    db.session.commit()
    return respond(redirect_to=url_for("expert.lesson_page", sid=sid, _anchor=f"m{bid}"))


@bp.post("/blok/<int:bid>")
def lesson_block_edit(bid):
    """Blokni saqlash (action=save), o'chirish (delete) yoki tartibini o'zgartirish (up/down)."""
    from ..models import ContentBlock
    from ..services import content_editor as ce
    b = db.session.get(ContentBlock, bid)
    if b is None:
        abort(404)
    sid = b.subtopic_id
    experts.require_section(experts.section_of_subtopic(sid))
    back = url_for("expert.lesson_page", sid=sid, _anchor="matn")
    action = field("action")
    if action == "delete":
        ce.delete_block(bid, current_user.id)
        db.session.commit()
        return respond(redirect_to=back, message=_("Blok o‘chirildi"))
    if action in ("up", "down"):
        ce.move_block(bid, -1 if action == "up" else 1)
        db.session.commit()
        return respond(redirect_to=url_for("expert.lesson_page", sid=sid, _anchor=f"b{bid}"))
    try:
        ce.save_block(sid, b.kind, _block_fields(), current_user.id, block_id=bid)
    except (ce.EditError, UploadError) as e:
        db.session.rollback()
        return _result({"block": str(e)}, back)
    db.session.commit()
    return respond(redirect_to=url_for("expert.lesson_page", sid=sid, _anchor=f"b{bid}"), message=_("Blok saqlandi"))


_NEED.update({"lesson_block_new": "topics", "lesson_block_edit": "topics", "lesson_material_edit": "topics"})

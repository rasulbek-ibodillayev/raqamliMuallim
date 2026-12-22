"""Admin paneli: faqat adminga tegishli bo'limlar.

- Statistika — sayt ko'rsatkichlari va CSV hisobot (services/admin_stats.py);
- Foydalanuvchilar — o'qituvchilar ro'yxati, to'liq kartasi, bloklash, parol havolasi, o'chirish
  (services/admin_users.py);
- Ekspertlar — taklif qilish (app/invites.py), huquq va mavzularini berish, to'xtatish;
- Sozlamalar — umumiy attestatsiya sanasi (21.12: barcha o'qituvchilar uchun bitta), test va reja sonlari (services/settings.py);
Kontent (mavzular, darslar, savollar) — ekspert vazifasi: app/views/expert.py.
"""
from datetime import date

from flask import Blueprint, Response, abort, redirect, render_template, request, session, url_for
from flask_babel import gettext as _
from flask_login import current_user

from .. import invites
from .. import mock as m
from ..extensions import db
from ..models import ExpertInvite, User
from . import account
from ..forms import (REGIONS, check_date, check_email, check_name, check_phone, field, fmt_phone, norm_phone, required, respond,
                     validate)
from ..services import admin_stats as st
from ..services import admin_users as au
from ..services import experts as ex
from ..services import settings as conf
from ..services.timefmt import when

bp = Blueprint("admin", __name__, url_prefix="/admin")

# Profil: shaxsiy ma'lumotlar, telefon/email, parol, maxfiy so'z (app/views/account.py)
account.register(bp, "admin")


def _download(data: bytes, name: str, mime: str):
    return Response(data, mimetype=mime, headers={"Content-Disposition": f'attachment; filename="{name}"', "Cache-Control": "no-store"})


def _page() -> int:
    return max(1, min(request.args.get("sahifa", 1, type=int) or 1, 100_000))


# ---------------- Statistika ----------------

def _period() -> int:
    return st.PERIODS.get(request.args.get("davr", ""), 30)


@bp.get("/")
def stats():
    return render_template("admin/stats.html", s=st.overview(_period()), period=str(_period()), panel="admin")


@bp.get("/hisobot.csv")
def stats_csv():
    return _download(st.report(_period()), "hisobot.csv", "text/csv")


# ---------------- Foydalanuvchilar ----------------

def _users_ctx(**extra):
    f = au.Filters.from_args(request.args)
    return {"list": au.listing(f, _page()), "f": vars(f), "counts": au.counts(), "topics": au.total_topics(), "regions": REGIONS,
            "panel": "admin", **extra}


@bp.get("/foydalanuvchilar")
def users():
    return render_template("admin/users.html", **_users_ctx())


@bp.get("/foydalanuvchilar.csv")
def users_csv():
    au.log(current_user.id, "export", "user", "csv")
    db.session.commit()
    return _download(au.export(au.Filters.from_args(request.args)), "foydalanuvchilar.csv", "text/csv")


def _teacher(uid) -> User:
    return au.teacher(uid) or abort(404)


@bp.get("/foydalanuvchilar/<int:uid>")
def user_detail(uid):
    u = _teacher(uid)
    link = session.pop("reset_link", None)
    return render_template("admin/user_detail.html", u=au.card(u), status=m.STATUS, decision=m.DECISION, obj_state=m.OBJ_STATE,
                           reset_link=link["url"] if link and link["uid"] == uid else None, panel="admin")


@bp.get("/_namuna")
def sample_user():
    """Faqat ishlab chiqish uchun: namunaviy o'qituvchining kartasi (/ekranlar havolasi)."""
    from ..cli import demo_user
    from .test import is_dev
    if not is_dev():
        abort(404)
    return redirect(url_for("admin.user_detail", uid=demo_user("user").id))


@bp.post("/foydalanuvchilar/<int:uid>/holat")
def user_status(uid):
    """Bloklash / blokdan chiqarish / parolni tiklash havolasi / akkauntni butunlay o'chirish."""
    u, action = _teacher(uid), field("action")
    here = url_for("admin.user_detail", uid=uid)
    if action in ("block", "unblock"):
        au.set_active(u, action == "unblock", current_user.id)
        return respond(redirect_to=here, message=_("Foydalanuvchi bloklandi") if action == "block" else _("Foydalanuvchi blokdan chiqarildi"))
    if action == "reset":
        if not u.is_active:
            return respond(redirect_to=here, message=_("Bloklangan akkauntga havola berilmaydi"))
        # Havola faqat bir marta, shu sahifada ko'rsatiladi (logga va jurnalga yozilmaydi)
        session["reset_link"] = {"uid": uid, "url": url_for("auth.reset_link", token=invites.reset_token(u), _external=True)}
        au.log(current_user.id, "reset_link", "user", uid)
        db.session.commit()
        return respond(redirect_to=here, message=_("Havola tayyor: nusxalab, o‘qituvchiga yuboring"))
    if action == "delete":
        kept = au.delete_account(u, current_user.id)
        return respond(redirect_to=url_for("admin.users"),
                       message=_("Akkaunt o‘chirildi, %(n)s ta sertifikati saqlandi", n=kept) if kept else _("Akkaunt o‘chirildi"))
    abort(400)


# ---------------- Ekspertlar ----------------

def _invite_view(i: ExpertInvite) -> dict:
    return {"id": i.id, "name": i.name, "contact": i.contact, "via": invites.channel(i.contact),
            "shown": i.contact if "@" in i.contact else fmt_phone(i.contact), "sent": when(i.sent_at), "expired": invites.expired(i),
            "link": url_for("auth.invite", token=invites.token(i), _external=True)}


def _experts_ctx(**extra):
    return {"experts": st.expert_rows(), "summary": st.expert_summary(), "perms": m.EXPERT_PERMS,
            "panel": "admin", "invites": [_invite_view(i) for i in invites.pending()], **extra}


@bp.get("/ekspertlar")
def experts():
    return render_template("admin/experts.html", **_experts_ctx())


def _perm_list(values) -> list[str]:
    return [p for p in ex.PERMS if p in values]


def _ready_message(inv: ExpertInvite | None = None):
    from ..services import mail
    if inv is not None and "@" in inv.contact and mail.configured():
        return _("Taklifnoma %(c)s manziliga yuborildi: havola 72 soat amal qiladi", c=inv.contact)
    return _("Taklifnoma tayyor. Havolani nusxalab ekspertga yuboring: u 72 soat amal qiladi")


def _mail_invite(inv: ExpertInvite) -> None:
    from flask_babel import get_locale

    from ..services import mail
    mail.queue_invite(inv, str(get_locale() or ""))


@bp.post("/ekspertlar")
def expert_add():
    """Yangi ekspert: ism-familiya + telefon yoki email (login) → taklif havolasi.
    Ekspert havolani ochib, parolni o'zi o'rnatadi (auth.invite) — admin parolni bilmaydi."""
    raw = field("contact")
    contact = raw.lower() if "@" in raw else norm_phone(raw)
    perms = _perm_list(request.form.getlist("perms"))          # mavzu tanlanmaydi: ekspert barcha mavzular bo'yicha ishlaydi
    errors = validate({
        "name": (field("name"), lambda v: check_name(v.split()[0] if v else "", "first") or
                 (None if len(v.split()) >= 2 and len(v) <= 160 else _("Ism va familiyani kiriting"))),
        "contact": (raw, required, lambda v: check_email(v) if "@" in v else check_phone(v),
                    lambda v: _("Bu telefon yoki email bilan akkaunt allaqachon bor") if User.by_login(contact) else None),
        "perms": (perms, lambda v: None if v else _("Kamida bitta huquq bering")),
    })
    if not errors:
        inv = invites.make(" ".join(field("name").split()), contact, perms, current_user.id)
        au.log(current_user.id, "send", "invite", inv.id)
        _mail_invite(inv)
        db.session.commit()
    return respond(errors=errors, template="admin/experts.html", **(_experts_ctx(add_open=True) if errors else {}),
                   redirect_to=url_for("admin.experts"), message=None if errors else _ready_message(inv))


@bp.post("/ekspertlar/taklif")
def invite_action():
    """Taklifnomani yangilash (yangi havola, 72 soat qaytadan) yoki bekor qilish."""
    action, iid = field("action"), field("id")
    inv = db.session.get(ExpertInvite, int(iid)) if iid.isdigit() and len(iid) < 19 else None
    if action not in {"resend", "cancel"} or inv is None or inv.used_at is not None:
        abort(400)
    au.log(current_user.id, action, "invite", inv.id)
    if action == "cancel":
        db.session.delete(inv)
    else:
        invites.resend(inv)
        _mail_invite(inv)
    db.session.commit()
    return respond(redirect_to=url_for("admin.experts"),
                   message=_ready_message(inv) if action == "resend" else _("Taklifnoma bekor qilindi. Eski havola endi ishlamaydi"))


@bp.post("/ekspertlar/<int:eid>")
def expert_update(eid):
    u, action = db.session.get(User, eid), field("action")
    if u is None or u.role != "expert":
        abort(404)
    if action in ("block", "unblock"):
        u.is_active = action == "unblock"
        au.log(current_user.id, action, "expert", eid)
        msg = _("Ekspert faoliyati to‘xtatildi") if action == "block" else _("Ekspert faollashtirildi")
    elif action == "perms":
        perms = _perm_list(request.form.getlist("perms"))
        ex.save(eid, perms)
        au.log(current_user.id, "perms", "expert", eid, {"perms": perms})
        msg = _("Huquqlar saqlandi")
    else:
        abort(400)
    db.session.commit()
    return respond(redirect_to=url_for("admin.experts"), message=msg)


# ---------------- Sozlamalar ----------------

def _settings_ctx(**extra):
    groups = {k: i.group for k, i in conf.ITEMS.items()} | {"exam_date": "exam"}
    return {"items": [(k, i, conf.get(k)) for k, i in conf.ITEMS.items()], "groups": groups, "exam_date": conf.exam_date(),
            "teachers": au.counts()["active"], "panel": "admin", **extra}


@bp.route("/sozlamalar", methods=["GET", "POST"])
def settings():
    if request.method == "GET":
        return render_template("admin/settings.html", **_settings_ctx())
    values, errors = {}, {}
    raw = field("exam_date")                     # bo'sh — sana olib tashlanadi; o'tgan sana saqlanmaydi
    if raw and (e := check_date(raw)):
        errors["exam_date"] = e
    for key, item in conf.ITEMS.items():
        v = field(key)
        if v.isdigit() and item.low <= int(v) <= item.high:
            values[key] = int(v)
        else:
            errors[key] = _("%(a)s dan %(b)s gacha butun son", a=item.low, b=item.high)
    if not errors:
        changed = conf.save(values, current_user.id)
        if changed:
            au.log(current_user.id, "update", "setting", "tests", changed)
        old = conf.exam_date()
        day = date.fromisoformat(raw) if raw else None
        if conf.set_exam_date(day, current_user.id):
            au.log(current_user.id, "exam_date", "setting", conf.EXAM_KEY,
                   {"old": str(old) if old else None, "new": str(day) if day else None})
            if day and field("notify"):          # barcha faol o'qituvchilarga — fon vazifasi (tasks.exam_date_notify)
                from ..services import jobs
                jobs.add("exam_date_all", {"day": day.isoformat()}, key=f"exam_date_all:{day.isoformat()}")
        db.session.commit()
    return respond(errors=errors, template="admin/settings.html", **(_settings_ctx() if errors else {}),
                   redirect_to=url_for("admin.settings"), message=_("Sozlamalar saqlandi"))


# ---------------- Yangi attestatsiya savollari (09.12, services/att_intake.py) ----------------

@bp.get("/attestatsiya")
def att():
    from sqlalchemy import select

    from ..models import AttUpload
    rows = db.session.scalars(select(AttUpload).order_by(AttUpload.id.desc()).limit(50)).all()
    return render_template("admin/att.html", rows=rows, panel="admin", when=when)


@bp.post("/attestatsiya")
def att_upload():
    from flask import flash

    from ..services import att_intake as ai
    from ..services.ai_tutor import Unavailable
    try:
        row = ai.upload(request.files.get("fayl"), field("sessiya"), field("tur"), current_user.id)
    except ai.UploadError as e:
        flash(_(str(e)))
        return redirect(url_for("admin.att"))
    except Unavailable:
        flash(_("AI xizmati ishlamayapti — fayl qabul qilinmadi. AI xizmatini ishga tushirib, qayta yuklang."))
        return redirect(url_for("admin.att"))
    au.log(current_user.id, "upload", "att", row.file_name)
    flash(_("Fayl qabul qilindi va navbatga qo‘yildi: savollar ajratiladi, darsga bog‘lanadi va yechiladi."))
    return redirect(url_for("admin.att"))


@bp.post("/attestatsiya/amal")
def att_action():
    """Qayta ishlash (xato bo'lgan fayl), AI xizmatidan savollarni qayta olish, dolzarblikni yangilash."""
    from flask import flash

    from ..services import att_intake as ai
    from ..services.ai_tutor import Unavailable
    action = field("action")
    try:
        if action == "restart" and field("id").isdigit():
            ok = ai.restart(int(field("id")))
            flash(_("Qayta navbatga qo‘yildi") if ok else _("Hozir ishlanmoqda — kuting"))
        elif action == "import":
            r = ai.import_new(current_user.id)
            flash(_("Navbatga qo‘shildi: %(n)s ta, takror: %(t)s ta, kalitsiz: %(k)s ta", n=r["qoshildi"], t=r["takror"], k=r["kalitsiz"]))
        elif action == "relevance":
            flash(_("Dolzarblik yangilandi: %(n)s ta dars", n=ai.refresh_relevance()))
        else:
            abort(400)
    except Unavailable:
        flash(_("AI xizmati ishlamayapti — keyinroq urinib ko‘ring"))
    return redirect(url_for("admin.att"))


@bp.get("/attestatsiya/tahlil")
def att_stats():
    from ..services import att_intake as ai
    return render_template("admin/att_stats.html", s=ai.stats(), panel="admin", when=when)


@bp.post("/attestatsiya/natija/<int:rid>")
def att_result_seen(rid):
    from ..models import AttResult
    r = db.session.get(AttResult, rid)
    if r is None:
        abort(404)
    r.status = "korildi"
    db.session.commit()
    return redirect(url_for("admin.att_stats"))

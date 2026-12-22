"""Profil: shaxsiy ma'lumotlar, telefon/email, parol va maxfiy so'z — uchala rol uchun umumiy.

O'qituvchi (user), ekspert va admin profillari bir xil formalardan foydalanadi; farqi — shablon va
blueprint (url'lar /app/profil, /ekspert/profil, /admin/profil). register(bp, ...) shu yo'nalishlarni
berilgan blueprint'ga qo'shadi. Parolni unutganda — umumiy /parol-tiklash (auth.reset) sahifasi.

Parol, maxfiy so'z, ism va telefon/email users jadvalida (current_user) saqlanadi. Tasdiqlash kodi — services/codes.py.
Joriy parol: 15 daqiqada 5 ta xato urinish, hisob bazada (services/limits.py).
"""
from flask import current_app, jsonify, render_template, request, session, url_for
from flask_babel import gettext as _
from flask_login import current_user, login_user
from sqlalchemy.exc import IntegrityError

from .. import mock as m
from ..extensions import db
from ..models.users import User
from ..forms import (DISTRICTS, REGIONS, check_email, check_name, check_otp, check_password, check_phone, check_secret, error_status, field,
                     fmt_phone, norm_phone, otp_code, required, respond, validate)
from ..services import codes, limits, telegram


def mask_phone(p: str | None) -> str:
    """+998901234567 → +998 90 *** ** 67."""
    d = (p or "").lstrip("+")
    return f"+{d[:3]} {d[3:5]} *** ** {d[10:]}" if len(d) == 12 else (p or "")


def with_user(base: dict) -> dict:
    """Namunaviy profil (mock) ustiga kirgan foydalanuvchining haqiqiy ma'lumotlari."""
    from ..services.timefmt import day_month, now
    u = current_user
    if not u.is_authenticated:
        return base
    from ..services.plan import exam_day
    exam = exam_day(now().date())                        # 21.12: umumiy sana (Sozlamalar)
    return {**base, "exam_date": f"{day_month(exam)} {exam.year}" if exam else None,
            "days_left": max(0, (exam - now().date()).days) if exam else None, "first": u.first_name, "last": u.last_name,
            "initials": (u.first_name[:1] + u.last_name[:1]).upper(),
            "phone": mask_phone(u.phone), "phone_raw": u.phone or "", "email": u.email or ""}


def account_of(role: str) -> dict:
    """Profil egasining ma'lumotlari (kirgan foydalanuvchi)."""
    return with_user(m.ME if role == "user" else m.STAFF[role])


def check_current_password(pw: str):
    """Joriy parolni tekshiradi; 5 ta xato urinishdan keyin 15 daqiqaga yopiladi (hamma qurilmada)."""
    if not current_user.password_hash:      # Google orqali ro'yxatdan o'tgan
        return _("Akkauntingizda parol yo‘q. Uni «Parolni tiklash» orqali o‘rnating")
    if not pw:
        return _("Joriy parolni kiriting")
    key = ("pw", current_user.id)
    r = limits.take(key)
    if not r.blocked and current_user.check_password(pw):
        limits.clear(key)
        return None
    return (_("Parol noto‘g‘ri. Yana %(n)s ta urinish qoldi", n=r.left) if r.left
            else _("Parol 5 marta noto‘g‘ri kiritildi. %(t)s keyin qayta urinib ko‘ring",
                   t=limits.wait_text(r.wait or limits.RULES["pw"][1])))


def renew_session() -> None:
    """Parol almashgach: boshqa qurilmalar chiqib ketadi (User.auth_tag), shu qurilma kirgan holda qoladi."""
    remember = current_app.config.get("REMEMBER_COOKIE_NAME", "remember_token") in request.cookies
    login_user(current_user._get_current_object(), remember=remember, duration=current_user.remember_for)


def context(bp_name: str, role: str, **ctx) -> dict:
    """Profil shablonlari uchun umumiy kontekst: kimning profili, qaysi blueprint, aloqani almashtirish holati."""
    cc = session.get("contact_change") or {}
    return {"acct": account_of(role), "acct_bp": bp_name, "cc_pending": bool(cc), "cc_method": cc.get("method"),
            "cc_target": cc.get("target"), "cc_bot": codes.bot_link(cc.get("code")) if cc.get("method") == "phone" else None,
            "tg_bot": telegram.bot_url(), "regions": REGIONS, "districts": DISTRICTS, **ctx}


# ---------- Formalar: har biri (bp_name, role, template) bilan chaqiriladi ----------

def save_info(bp_name, role, template, **extra):
    errors = validate({
        "fn": (field("fn"), lambda v: check_name(v, "first")),
        "ln": (field("ln"), lambda v: check_name(v, "last")),
    })
    if not errors:
        current_user.first_name, current_user.last_name = field("fn"), field("ln")
        db.session.commit()
    return respond(errors=errors, template=template, **context(bp_name, role, open="info", **extra),
                   redirect_to=url_for(bp_name + ".profile"), message=_("Shaxsiy ma’lumotlar saqlandi"))


def password_check():
    """Telefon/emailni almashtirishdan oldin joriy parolni tekshirish: to'g'ri bo'lsa «Kod yuborish» faollashadi."""
    err = check_current_password(request.form.get("pw", ""))
    if err:
        return jsonify(ok=False, errors={"pw": err}), *error_status()
    return jsonify(ok=True, message=_("Parol to‘g‘ri"))


def contact_code(bp_name, role, template, **extra):
    """Telefon yoki emailni almashtirish, 1-qadam: yangi qiymat + joriy parol → yangi qiymatga kod (telefon — Telegram bot).
    Parol shu yerda ham qayta tekshiriladi: «Kod yuborish» tugmasini chetlab o'tib bo'lmaydi."""
    acct = account_of(role)
    method = field("method") if field("method") in ("phone", "email") else "phone"
    value = field("contact")
    current = {"phone": acct["phone_raw"], "email": acct["email"]}[method]
    errors = validate({"contact": (value, required, check_phone if method == "phone" else (lambda v: check_email(v.lower())))})
    target = norm_phone(value) if method == "phone" else value.lower()
    if not errors and target == current:
        errors = {"contact": _("Bu sizning hozirgi ma’lumotingiz. Boshqasini kiriting")}
    # Parol avval: noto'g'ri parol bilan kimning raqami ro'yxatda borligini bilib bo'lmaydi
    pw_error = check_current_password(request.form.get("pw", ""))
    if pw_error:
        errors = {**errors, "pw": pw_error}
    if not errors:
        err = codes.lookup() or (_("Bu telefon/email boshqa akkauntga bog‘langan") if User.by_login(target) is not None else None)
        req = None
        if not err:
            err, req = codes.send(target, codes.CONTACT)
        errors = {"contact": err} if err else {}
    if not errors:
        session["contact_change"] = {"method": method, "target": target, "code": req}
    msg = (_("Telegram botni oching va yangi raqamni ulashing: bot kodni yuboradi") if method == "phone"
           else _("Kod %(c)s manziliga yuborildi", c=target)) if not errors else None
    return respond(errors=errors, template=template, **context(bp_name, role, open="contact", cc_method=method, **extra),
                   redirect_to=url_for(bp_name + ".profile"), message=msg,
                   data={"target": fmt_phone(target) if method == "phone" else target,
                         "bot": codes.bot_link(session["contact_change"]["code"]) if not errors and method == "phone" else None})


def contact_confirm(bp_name, role, template, **extra):
    """2-qadam: kod to'g'ri bo'lsa yangi telefon/email saqlanadi (eskisi shu paytgacha amalda)."""
    cc = session.get("contact_change")
    if not cc:
        return respond(errors={"otp": _("Avval yangi telefon yoki emailni kiriting")}, template=template,
                       **context(bp_name, role, open="contact", **extra))
    code = otp_code()
    errors = validate({"otp": (code, check_otp)})
    if not errors:
        err, dead, req = codes.verify(cc["target"], cc.get("code"), code)
        errors = {"otp": err} if err else {}
        if dead:
            session.pop("contact_change", None)
    if not errors:
        setattr(current_user, cc["method"], cc["target"])
        if cc["method"] == "phone" and req.tg_id and not User.query.filter_by(telegram_id=req.tg_id).first():
            current_user.telegram_id = req.tg_id           # yangi raqamni tasdiqlagan Telegram
        try:
            db.session.commit()
        except IntegrityError:   # shu orada boshqa akkaunt shu raqam/emailni olgan
            db.session.rollback()
            errors = {"otp": _("Bu telefon/email boshqa akkauntga bog‘langan")}
    if not errors:
        session.pop("contact_change", None)
    msg = (_("Telefon raqam yangilandi") if cc["method"] == "phone" else _("Email yangilandi")) if not errors else None
    return respond(errors=errors, template=template, **context(bp_name, role, open="contact", **extra),
                   redirect_to=url_for(bp_name + ".profile"), message=msg)


def save_secret(bp_name, role, template, **extra):
    pw = request.form.get("pw", "")
    errors = validate({"pw": (pw, check_current_password),
                       "secret": (request.form.get("secret", ""), lambda v: check_secret(v, pw))})
    if not errors:
        current_user.set_secret(request.form.get("secret", ""))
        db.session.commit()
    return respond(errors=errors, template=template, **context(bp_name, role, open="secret", **extra),
                   redirect_to=url_for(bp_name + ".profile"), message=_("Maxfiy so‘z yangilandi"))


def change_password(bp_name, role, template, **extra):
    new = request.form.get("new", "")
    errors = validate({
        "old": (request.form.get("old", ""), check_current_password),
        "new": (new, check_password),
        "new2": (request.form.get("new2", ""), lambda v: None if v == new else _("Parollar bir xil emas")),
    })
    if not errors and request.form.get("old") == new:
        errors = {"new": _("Yangi parol joriy paroldan farq qilsin")}
    if not errors:
        current_user.set_password(new)
        db.session.commit()
        renew_session()
    return respond(errors=errors, template=template, **context(bp_name, role, open="pw", **extra),
                   redirect_to=url_for(bp_name + ".profile"), message=_("Parol o‘zgartirildi"))


def register(bp, role: str, template: str = "staff/profile.html", **extra):
    """Ekspert va admin blueprint'lariga profil yo'nalishlarini qo'shadi: /profil, /profil/malumotlar, ..."""
    name = bp.name
    ctx = {"panel": role, **extra}
    bp.add_url_rule("/profil", "profile", lambda: render_template(template, **context(name, role, **ctx)))
    bp.add_url_rule("/profil/malumotlar", "profile_info", lambda: save_info(name, role, template, **ctx), methods=["POST"])
    bp.add_url_rule("/profil/parol-tekshirish", "password_check", password_check, methods=["POST"])
    bp.add_url_rule("/profil/aloqa/kod", "contact_code", lambda: contact_code(name, role, template, **ctx), methods=["POST"])
    bp.add_url_rule("/profil/aloqa/tasdiq", "contact_confirm", lambda: contact_confirm(name, role, template, **ctx), methods=["POST"])
    bp.add_url_rule("/profil/maxfiy-soz", "profile_secret", lambda: save_secret(name, role, template, **ctx), methods=["POST"])
    bp.add_url_rule("/profil/parol", "profile_password", lambda: change_password(name, role, template, **ctx), methods=["POST"])

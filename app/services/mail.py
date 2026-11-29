"""Email: tasdiqlash kodi, ekspert taklifnomasi, bildirishnomalar. SMTP (standart smtplib, qo'shimcha paketsiz).

Sozlama (.env): SMTP_HOST, SMTP_PORT (465 — SSL, 587 — STARTTLS), SMTP_USER, SMTP_PASS, SMTP_FROM. Hozir — Resend
(smtp.resend.com, foydalanuvchi «resend», parol — API kalit). Boshqa provayderga o'tish faqat .env ni almashtirish.
Yuboruvchi domen provayderda tasdiqlangan bo'lishi kerak (SPF, DKIM, DMARC), aks holda xatlar spamga tushadi yoki qaytadi.

Yuborish fon vazifasi orqali (tez yo'lak): sahifa SMTP'ni kutmaydi, vaqtinchalik xatoda (4xx, tarmoq) navbat odatdagidek
qayta urinadi (30 s, 2 daq, 8 daq), manzil rad etilsa (5xx) yoki login xato bo'lsa — to'xtaydi (admin panelida ko'rinadi). Vazifa ma'lumotida kod yo'q: kod yuborish paytida tuziladi, bazada faqat xeshi qoladi.
Manzil vazifada faqat yuborilguncha turadi (bajarilgan vazifa navbatdan o'chadi).

Xat — oddiy matn (text/plain): yengil, spam filtrlariga qulay, har qanday pochta dasturida o'qiladi.
"""
import smtplib
import socket
import ssl
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid, parseaddr

from flask import current_app, has_app_context
from flask_babel import force_locale
from flask_babel import gettext as _
from sqlalchemy import select

from ..extensions import db
from ..models import CodeRequest, ExpertInvite, User
from . import jobs
from .jobs import Fatal, task

TIMEOUT = 20
NAME = "raqamliMuallim"
class MailError(Exception):
    """Vaqtinchalik xato: navbat urinishlar sonini hisoblab qayta yuboradi."""


def configured() -> bool:
    c = current_app.config if has_app_context() else {}
    return bool(c.get("SMTP_HOST") and c.get("SMTP_FROM"))


def _lang(code: str | None) -> str:
    return code if code in ("uz", "ru", "en") else "uz"


def _sender() -> str:
    name, addr = parseaddr(current_app.config["SMTP_FROM"])
    return formataddr((name or NAME, addr))


def build(to: str, subject: str, body: str) -> EmailMessage:
    m = EmailMessage()
    m["From"], m["To"], m["Subject"], m["Date"] = _sender(), to, subject, formatdate(usegmt=True)
    m["Message-ID"] = make_msgid(domain=parseaddr(current_app.config["SMTP_FROM"])[1].rpartition("@")[2] or None)
    m["Auto-Submitted"] = "auto-generated"           # avtojavob («ta'tildaman») qaytmasin
    m.set_content(body + "\n\n— " + NAME + "\n" + _("Bu xat avtomatik yuborildi, unga javob yozmang.") + "\n")
    return m


def send(msg: EmailMessage) -> None:
    """SMTP orqali bitta xat. Xato: MailError (tarmoq, 4xx — vaqtinchalik), Fatal (5xx — manzil yoki xat rad etildi)."""
    c = current_app.config
    host, port = c["SMTP_HOST"], int(c.get("SMTP_PORT") or 465)
    ctx = ssl.create_default_context()
    try:
        if port == 465:
            s = smtplib.SMTP_SSL(host, port, timeout=TIMEOUT, context=ctx)
        else:
            s = smtplib.SMTP(host, port, timeout=TIMEOUT)
            s.starttls(context=ctx)
        with s:
            if c.get("SMTP_USER"):
                s.login(c["SMTP_USER"], c.get("SMTP_PASS") or "")
            s.send_message(msg)
    except smtplib.SMTPAuthenticationError as e:     # kalit noto'g'ri: admin tuzatguncha qayta urinish foydasiz
        raise Fatal(f"SMTP login: {e.smtp_code}") from None
    except smtplib.SMTPRecipientsRefused as e:
        code = next(iter(e.recipients.values()))[0] if e.recipients else 550
        raise (MailError(f"SMTP {code}") if 400 <= code < 500 else Fatal(f"SMTP {code}: manzil rad etildi")) from None
    except smtplib.SMTPResponseException as e:
        raise (MailError(f"SMTP {e.smtp_code}") if 400 <= e.smtp_code < 500 else Fatal(f"SMTP {e.smtp_code}")) from None
    except (smtplib.SMTPException, socket.timeout, OSError) as e:
        raise MailError(f"SMTP: {type(e).__name__}") from None


def _link(endpoint: str, **kw) -> str:
    from flask import url_for
    with current_app.test_request_context(base_url=current_app.config.get("PUBLIC_URL") or "http://localhost"):
        return url_for(endpoint, _external=True, **kw)


# ---------------- Navbatga qo'yish (commit qilmaydi) ----------------

def queue_code(req: CodeRequest, to: str, lang: str | None) -> None:
    jobs.add("mail_code", {"id": req.id, "to": to, "lang": _lang(lang)}, key=f"mail_code:{req.id}")


def queue_invite(inv: ExpertInvite, lang: str | None) -> None:
    if configured() and "@" in inv.contact:
        jobs.add("mail_invite", {"invite": inv.id, "lang": _lang(lang)}, key=f"mail_invite:{inv.id}")


def queue_note(user_id: int, note_id: int) -> None:
    if configured():
        jobs.add("mail_note", {"user": user_id, "id": note_id})


# ---------------- Fon vazifalari ----------------

@task("mail_code", "Email: tasdiqlash kodi", tries=4)
def send_code(data: dict) -> dict:
    """So'rov o'chgan (tasdiqlangan yoki eskirgan) bo'lsa — yubormaydi. Kod shu yerda tuziladi."""
    from . import codes
    req = db.session.get(CodeRequest, data["id"])
    if req is None or req.key != codes.key_of(data["to"]) or not codes.alive(req):
        return {"n": 0}
    code = codes.issue(req)
    with force_locale(_lang(data.get("lang"))):
        msg = build(data["to"], _("Tasdiqlash kodi: %(c)s", c=code),
                    _("Tasdiqlash kodi: %(c)s\n\nKod %(m)s daqiqa amal qiladi. Uni hech kimga aytmang.\n"
                      "Kodni siz so‘ramagan bo‘lsangiz, bu xatga e’tibor bermang.", c=code, m=codes.TTL // 60))
    send(msg)
    db.session.commit()
    return {"n": 1}


@task("mail_invite", "Email: ekspert taklifnomasi", tries=4)
def send_invite(data: dict) -> dict:
    from .. import invites
    inv = db.session.get(ExpertInvite, data["invite"])
    if inv is None or inv.used_at is not None or invites.expired(inv) or "@" not in inv.contact:
        return {"n": 0}
    link = _link("auth.invite", token=invites.token(inv))
    with force_locale(_lang(data.get("lang"))):
        msg = build(inv.contact, _("raqamliMuallim: ekspert sifatida taklif"),
                    _("Assalomu alaykum, %(n)s!\n\nSiz raqamliMuallim platformasiga ekspert sifatida taklif qilindingiz.\n"
                      "Parol o‘rnatish uchun havola (72 soat amal qiladi):\n%(l)s", n=inv.name, l=link))
    send(msg)
    return {"n": 1}


@task("mail_note", "Email: bildirishnoma", tries=4)
def send_note(data: dict) -> dict:
    """Saytdagi bildirishnoma emailga: Telegram ulanmagan, emaili bor faol o'qituvchiga."""
    from ..models import Notification
    from . import notify
    n = db.session.scalar(select(Notification).where(Notification.user_id == data["user"], Notification.id == data["id"]))
    user = db.session.get(User, data["user"])
    if n is None or user is None or not user.email or user.telegram_id or not user.is_active:
        return {"n": 0}
    with current_app.test_request_context(base_url=current_app.config.get("PUBLIC_URL") or "http://localhost"):
        v = notify.view(n)
    msg = build(user.email, v["title"], "\n".join(x for x in (v["title"], v.get("text"), "", v["url"]) if x is not None))
    send(msg)
    return {"n": 1}

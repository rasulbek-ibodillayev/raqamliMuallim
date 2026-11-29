"""Tasdiqlash kodlari: so'rash va tekshirish (ro'yxatdan o'tish, parolni tiklash, telefon/emailni almashtirish).

- Har «Kod yuborish» — code_requests qatori; sessiyada uning id'si turadi. Kod tasodifiy 6 raqam, bazada faqat HMAC.
- Telefon: kod Telegram bot orqali (services/telegram.py). Raqamga Telegram avval ulangan bo'lsa — darhol, aks holda o'qituvchi
  botda raqamini ulashganda.
- Email: kod xat bilan keladi (services/mail.py, fon vazifasi). Parolni tiklashda ro'yxatda yo'q emailga xat yuborilmaydi,
  lekin javob bir xil (kimning emaili borligi oshkor bo'lmasin).
- Kanal ulanmagan bo'lsa (bot tokeni yoki SMTP yo'q): ishlab chiqishda kod 123456, serverda kod qabul qilinmaydi (aks holda
  istalgan akkauntni shu kod bilan egallab olish mumkin bo'lardi).
- Urinishlar chegarasi (services/limits.py): raqam/emailga 15 daqiqada 5 ta, kuniga 15 ta; bitta kodga 5 ta xato.
"""
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from flask import current_app
from flask_babel import gettext as _
from sqlalchemy import delete, select

from ..extensions import db
from ..models import CodeRequest, User
from . import limits

DEMO = "123456"
TTL = 15 * 60
REGISTER, RESET, CONTACT = 1, 2, 3


def target(contact: str) -> str:
    """Chegara kimga yozilishi: «90 123-45-67» va «+998901234567» — bitta raqam."""
    from ..forms import norm_phone
    return contact.strip().lower() if "@" in contact else norm_phone(contact)


def _hmac(*parts) -> bytes:
    return hmac.new(current_app.config["SECRET_KEY"].encode(), "|".join(map(str, parts)).encode(), hashlib.sha256).digest()


def key_of(contact: str) -> int:
    return int.from_bytes(_hmac("code-target", target(contact))[:8], "big", signed=True)


def _code_hash(req: CodeRequest, code: str) -> str:
    return _hmac("code", req.id, code).hex()[:32]


def _dev() -> bool:
    return bool(current_app.debug or current_app.config.get("DEV_TOOLS"))


def _by_telegram(contact: str) -> bool:
    from . import telegram
    return "@" not in contact and telegram.configured()


def _by_mail(contact: str) -> bool:
    from . import mail
    return "@" in contact and mail.configured()


def _delivered(contact: str) -> bool:
    """Kod haqiqiy kanal orqali boradimi (unda 123456 hech qachon qabul qilinmaydi)."""
    return _by_telegram(contact) or _by_mail(contact)


def lookup() -> str | None:
    """Kod so'rashning birinchi qadami: IP chegarasi. «Bunday raqam bor/yo'q» javobidan oldin chaqiriladi."""
    r = limits.take(("code_ip", limits.client_ip()))
    return limits.message(r.wait) if r.blocked else None


def send(contact: str, purpose: int) -> tuple[str | None, int | None]:
    """→ (xato matni, so'rov id). Yangi kod eskisining noto'g'ri urinishlarini tozalaydi. Commit qiladi."""
    if not _delivered(contact) and not _dev():
        return _("Kod yuborish hali ulanmagan. Yordam xizmatiga yozing"), None
    who = target(contact)
    r = limits.take(("code", who), ("code_day", who))
    if r.blocked:
        return limits.message(r.wait), None
    limits.clear(("otp", who))
    req = CodeRequest(key=key_of(who), purpose=purpose, link=secrets.token_urlsafe(9))
    db.session.add(req)
    db.session.flush()
    if _by_telegram(who):
        user = db.session.scalar(select(User).where(User.phone == who, User.telegram_id.is_not(None)))
        if user is not None:                              # Telegram avval ulangan: kod darhol keladi
            from . import jobs
            req.tg_id = user.telegram_id
            jobs.add("tg_code", {"id": req.id}, key=f"tg_code:{req.id}")
    elif _by_mail(who) and (purpose != RESET or User.by_login(who) is not None):
        from flask_babel import get_locale

        from . import mail
        mail.queue_code(req, who, str(get_locale() or ""))
    db.session.commit()
    return None, req.id


def get(req_id) -> CodeRequest | None:
    return db.session.get(CodeRequest, req_id) if isinstance(req_id, int) else None


def by_link(link: str) -> CodeRequest | None:
    req = db.session.scalar(select(CodeRequest).where(CodeRequest.link == link[:16]))
    return req if req is not None and alive(req) else None


def pending_for(tg_id: int, phone: str) -> CodeRequest | None:
    """Bot: shu chat ochgan so'rov, bo'lmasa shu raqamning oxirgi so'rovi."""
    fresh = CodeRequest.created_at > datetime.now(timezone.utc) - timedelta(seconds=TTL)
    req = db.session.scalar(select(CodeRequest).where(CodeRequest.tg_id == tg_id, fresh).order_by(CodeRequest.id.desc()).limit(1))
    return req or db.session.scalar(select(CodeRequest).where(CodeRequest.key == key_of(phone), fresh)
                                    .order_by(CodeRequest.id.desc()).limit(1))


def alive(req: CodeRequest) -> bool:
    return req.created_at > datetime.now(timezone.utc) - timedelta(seconds=TTL)


def issue(req: CodeRequest) -> str:
    """Yangi kod (oldingisi bekor). Commit qilmaydi; kodning o'zi faqat qaytariladi."""
    code = f"{secrets.randbelow(10**6):06d}"
    req.code_hash = _code_hash(req, code)
    req.expires_at = datetime.now(timezone.utc) + timedelta(seconds=TTL)
    return code


def bot_link(req_id) -> str:
    from . import telegram
    req = get(req_id)
    return telegram.bot_url(req.link if req is not None else None)


def verify(contact: str, req_id, code: str) -> tuple[str | None, bool, CodeRequest | None]:
    """→ (xato matni, kod bekor bo'ldimi, tasdiqlangan so'rov). 5 ta xatodan keyin to'g'ri kod ham qabul qilinmaydi.
    So'rov qatori tasdiqlangach o'chadi (kod ikkinchi marta ishlamaydi). So'rovning phone va tg_id'si o'qilib qoladi."""
    who = target(contact)
    r = limits.take(("otp", who))
    if r.blocked:
        return _("Kod 5 marta noto‘g‘ri kiritildi. Yangi kod so‘rang"), True, None
    req = get(req_id)
    if req is not None and req.key == key_of(who):
        if req.code_hash and req.expires_at and req.expires_at > datetime.now(timezone.utc):
            ok = hmac.compare_digest(req.code_hash, _code_hash(req, code))
        else:
            ok = not _delivered(who) and _dev() and hmac.compare_digest(code.encode(), DEMO.encode())
        if ok:
            limits.clear(("otp", who))
            db.session.delete(req)
            db.session.commit()
            return None, False, req
    if not r.left:
        return _("Kod 5 marta noto‘g‘ri kiritildi. Yangi kod so‘rang"), True, None
    if req is not None and req.code_hash is None and _by_telegram(who):
        return _("Kod hali yuborilmagan: Telegram botni oching va raqamingizni ulashing"), False, None
    return _("Kod noto‘g‘ri. Yana %(n)s ta urinish qoldi", n=r.left), False, None


def purge() -> int:
    """Bir kundan eski so'rovlar (fon vazifasi). Commit qilmaydi."""
    return db.session.execute(delete(CodeRequest).where(CodeRequest.created_at < datetime.now(timezone.utc) - timedelta(days=1))
                              .execution_options(synchronize_session=False)).rowcount

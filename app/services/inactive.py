"""6 oy kirilmagan o'qituvchi akkaunti: 14 kun oldin ogohlantirish, keyin o'chirish (talablar-va-yechimlar.md, 7-bo'lim).

- Kirgan vaqt — last_seen_at (kuniga bir marta yangilanadi, services/activity.py); hali bo'lmasa — ro'yxatdan o'tgan vaqt.
- Har kecha (tungi vazifa): 169 kundan beri kirmagan o'qituvchiga ogohlantirish navbatga qo'yiladi — Telegram ulangan bo'lsa
  Telegram'ga, aks holda emailga. users.warned_at faqat xat haqiqatan yuborilgach yoziladi.
- O'chirish: ogohlantirishdan keyin kamida 14 kun o'tgan, shundan beri kirmagan va 183 kundan beri kirmagan akkaunt. Ogohlantirish
  yuborilmagan (kanali yo'q: Telegram ham, email ham ulanmagan) akkaunt o'chirilmaydi.
- Ogohlantirishdan keyin kirsa — hech narsa yozish shart emas: «warned_at < kirgan vaqt» bo'lsa ogohlantirish eskirgan hisoblanadi.
- O'chirish — admin_users.delete_account: bog'liq ma'lumotlar CASCADE, sertifikatlar qoladi, jurnalda IP tozalanadi.
- Ekspert, admin va admin bloklagan akkauntlarga qo'llanmaydi. Bir kechada ko'pi bilan BATCH ta (yuklama tekis taqsimlansin).
"""
from datetime import datetime, timedelta, timezone

from flask_babel import force_locale
from flask_babel import gettext as _
from flask_babel import lazy_gettext as _l
from sqlalchemy import and_, func, or_, select

from ..extensions import db
from ..models import User
from . import jobs
from .jobs import SLOW, Daily, Fatal, task
from .timefmt import TASHKENT, day_month

LIMIT_DAYS, NOTICE_DAYS = 183, 14
BATCH = 500


def _seen():
    return func.coalesce(User.last_seen_at, User.created_at)


def _base():
    return and_(User.role == "user", User.is_active.is_(True))


def _channels():
    from . import mail, telegram
    out = []
    if telegram.configured():
        out.append(User.telegram_id.is_not(None))
    if mail.configured():
        out.append(User.email.is_not(None))
    return out


def to_warn(now: datetime) -> list[int]:
    ch = _channels()
    if not ch:
        return []
    return list(db.session.scalars(select(User.id).where(
        _base(), _seen() < now - timedelta(days=LIMIT_DAYS - NOTICE_DAYS),
        or_(User.warned_at.is_(None), User.warned_at < _seen()), or_(*ch)).order_by(User.id).limit(BATCH)))


def to_delete(now: datetime) -> list[User]:
    return list(db.session.scalars(select(User).where(
        _base(), User.warned_at.is_not(None), User.warned_at >= _seen(), User.warned_at < now - timedelta(days=NOTICE_DAYS),
        _seen() < now - timedelta(days=LIMIT_DAYS)).order_by(User.id).limit(BATCH)))


@task("inactive", _l("Faol bo‘lmagan akkauntlar"), lane=SLOW, lease=1800, every=Daily(3, 15))
def nightly(_data: dict) -> dict:
    """Avval o'chirish (ogohlantirilganlar), keyin yangi ogohlantirishlar navbatga."""
    from . import admin_users
    now = datetime.now(timezone.utc)
    deleted = 0
    for u in to_delete(now):
        admin_users.delete_account(u, None, action="delete_inactive")      # har biri alohida commit
        deleted += 1
    warn = to_warn(now)
    for uid in warn:
        jobs.add("inactive_warn", {"user": uid}, key=f"inactive_warn:{uid}")
    db.session.commit()
    return {"n": deleted, "warn": len(warn)}


def _text(user: User, until: datetime, link: str) -> tuple[str, str]:
    title = _("Akkauntingiz o‘chirilishi mumkin")
    body = _("Assalomu alaykum, %(n)s!\n\nSiz raqamliMuallim platformasiga 6 oyga yaqin kirmadingiz. %(d)s gacha kirmasangiz, "
             "akkauntingiz va barcha ma’lumotlaringiz (natijalar, konspektlar, progress) butunlay o‘chiriladi. "
             "Sertifikatlaringiz saqlanib qoladi.\n\nAkkauntni saqlab qolish uchun bir marta kiring:\n%(l)s",
             n=user.first_name, d=f"{day_month(until.astimezone(TASHKENT).date())} {until.astimezone(TASHKENT).year}", l=link)
    return title, body


@task("inactive_warn", "Faol bo‘lmagan akkaunt: ogohlantirish", tries=4)
def warn(data: dict) -> dict:
    """Telegram (ulangan bo'lsa), aks holda email. Yuborilgach warned_at yoziladi — o'chirish 14 kun shundan keyin."""
    from . import mail, telegram
    user = db.session.get(User, data["user"])
    now = datetime.now(timezone.utc)
    if user is None or not _due(user, now):
        return {"n": 0}
    link = mail._link("auth.login")
    with force_locale("uz"):
        title, body = _text(user, now + timedelta(days=NOTICE_DAYS), link)
    sent = None
    if user.telegram_id and telegram.configured():
        try:
            telegram._send(user.telegram_id, f"<b>{telegram._esc(title)}</b>\n\n{telegram._esc(body)}")
            sent = "telegram"
        except Fatal:                                     # botni bloklagan: Telegram uziladi, email bo'lsa — emailga
            user.telegram_id = None
    if sent is None and user.email and mail.configured():
        mail.send(mail.build(user.email, title, body))
        sent = "email"
    if sent is None:
        db.session.commit()
        return {"n": 0}
    user.warned_at = now
    db.session.commit()
    return {"n": 1, "via": sent}


def _due(user: User, now: datetime) -> bool:
    """Vazifa bajarilguncha foydalanuvchi kirgan yoki bloklangan bo'lishi mumkin: shart qayta tekshiriladi."""
    seen = user.last_seen_at or user.created_at
    return (user.role == "user" and user.is_active and seen < now - timedelta(days=LIMIT_DAYS - NOTICE_DAYS)
            and (user.warned_at is None or user.warned_at < seen))

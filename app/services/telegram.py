"""Telegram bot: webhook (Flask ichida), kod yuborish, ekspert taklifnomasi, bildirishnomalar. Kutubxonasiz (urllib).

Sozlama: TELEGRAM_BOT_TOKEN va TELEGRAM_BOT_NAME (.env). Ulash: `flask telegram-ulash https://<domen>`; ishlab chiqishda —
`flask telegram-tinglash` (getUpdates, ochiq manzil kerak emas).

Raqamni tasdiqlash: o'qituvchi saytda raqamini kiritadi → botni havola bilan ochadi (/start <so'rov>) → «Raqamni ulashish»
tugmasi. Faqat o'z kontakti qabul qilinadi (contact.user_id = yuboruvchi), forward qilingan begona kontakt emas. Raqam
saytdagisiga mos kelsa, bot 6 xonali kod yuboradi. Ro'yxatdan o'tishda Telegram boshqa raqamga ulangan bo'lsa, bot «shu raqam
bilan davom etish»ni taklif qiladi.

Yuborish fon vazifasi orqali (tez yo'lak): webhook darhol javob beradi, Telegram cheklasa (429) kutib qayta yuboriladi. Vazifa
ma'lumotida kod yoki matn yo'q — faqat id: kod yuborish paytida tuziladi va bazada faqat xeshi qoladi.
"""
import hashlib
import hmac
import json
import logging
import urllib.error
import urllib.request

from flask import current_app, has_app_context
from flask_babel import force_locale
from flask_babel import gettext as _
from sqlalchemy import select

from ..extensions import db
from ..models import CodeRequest, ExpertInvite, User
from . import jobs
from .jobs import Fatal, Retry, task

API = "https://api.telegram.org/bot{token}/{method}"
TIMEOUT = 15
log = logging.getLogger("telegram")


class TelegramError(Exception):
    pass


def configured() -> bool:
    return has_app_context() and bool(current_app.config.get("TELEGRAM_BOT_TOKEN"))


def bot_url(start: str | None = None) -> str:
    name = current_app.config.get("TELEGRAM_BOT_NAME") or "raqamliMuallimBot"
    return f"https://t.me/{name}" + (f"?start={start}" if start else "")


def webhook_secret() -> str:
    """X-Telegram-Bot-Api-Secret-Token: begona so'rov botdan kelgandek ko'rinmasin."""
    raw = hmac.new(current_app.config["SECRET_KEY"].encode(), b"telegram-webhook|" + current_app.config["TELEGRAM_BOT_TOKEN"].encode(),
                   hashlib.sha256)
    return raw.hexdigest()[:48]


def api(method: str, **params) -> dict:
    """Telegram Bot API. Xato: TelegramError (400 — so'rov noto'g'ri), Retry (429, tarmoq), Fatal (403 — bot bloklangan)."""
    url = API.format(token=current_app.config["TELEGRAM_BOT_TOKEN"], method=method)
    req = urllib.request.Request(url, data=json.dumps(params).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            body = json.load(r)
    except urllib.error.HTTPError as e:
        try:
            body = json.load(e)
        except ValueError:
            body = {}
        if e.code == 429:
            raise Retry((body.get("parameters") or {}).get("retry_after", 5), "Telegram: 429") from None
        if e.code == 403:
            raise Fatal(f"Telegram 403: {body.get('description', '')}"[:150]) from None
        if e.code >= 500:
            raise Retry(30, f"Telegram {e.code}") from None
        raise TelegramError(f"Telegram {e.code}: {body.get('description', '')}"[:150]) from None
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise Retry(30, f"Telegram: {type(e).__name__}") from None
    if not body.get("ok"):
        raise TelegramError(str(body.get("description", ""))[:150])
    return body.get("result")


# ---------------- Yuborish (fon vazifalari) ----------------

def _lang(code: str | None) -> str:
    return "ru" if (code or "").startswith("ru") else "uz"


def _send(chat_id: int, text: str, **extra) -> None:
    api("sendMessage", chat_id=chat_id, text=text, parse_mode="HTML", disable_web_page_preview=True, **extra)


def _esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


@task("tg_code", "Telegram: tasdiqlash kodi", tries=4)
def send_code(data: dict) -> dict:
    """Kodni shu yerda tuzadi: navbatda (jobs.data) kod turmaydi. So'rov eskirgan bo'lsa — yubormaydi."""
    from . import codes
    req = db.session.get(CodeRequest, data["id"])
    if req is None or not req.tg_id:
        return {"n": 0}
    code = codes.issue(req)
    with force_locale(_lang(data.get("lang"))):
        text = _("Tasdiqlash kodi: <b>%(c)s</b>\nKod %(m)s daqiqa amal qiladi. Uni hech kimga aytmang.", c=code, m=codes.TTL // 60)
    _send(req.tg_id, text, reply_markup={"remove_keyboard": True})
    db.session.commit()
    return {"n": 1}


@task("tg_invite", "Telegram: ekspert taklifnomasi", tries=4)
def send_invite(data: dict) -> dict:
    from flask import url_for

    from .. import invites
    inv = db.session.get(ExpertInvite, data["invite"])
    if inv is None or inv.used_at is not None or invites.expired(inv):
        return {"n": 0}
    with current_app.test_request_context(base_url=current_app.config.get("PUBLIC_URL") or "http://localhost"):
        link = url_for("auth.invite", token=invites.token(inv), _external=True)
    with force_locale(_lang(data.get("lang"))):
        text = _("Siz raqamliMuallim platformasiga ekspert sifatida taklif qilindingiz.\nParol o‘rnatish uchun havola (72 soat):\n%(l)s",
                 l=_esc(link))
    _send(data["chat"], text, reply_markup={"remove_keyboard": True})
    return {"n": 1}


@task("tg_text", "Telegram: xabar", tries=4)
def send_text(data: dict) -> dict:
    """Bot javoblari: matn kaliti bo'yicha (TEXTS), foydalanuvchi tilida."""
    with force_locale(_lang(data.get("lang"))):
        text, markup = _text(data["key"], data.get("args") or {})
    _send(data["chat"], text, **({"reply_markup": markup} if markup else {}))
    return {"n": 1}


@task("tg_note", "Telegram: bildirishnoma", tries=4)
def send_note(data: dict) -> dict:
    """Saytdagi bildirishnoma (services/notify.py) Telegram'ga ham. Akkaunt o'chgan yoki bot uzilgan bo'lsa — yubormaydi."""
    from ..models import Notification
    from . import notify
    n = db.session.scalar(select(Notification).where(Notification.user_id == data["user"], Notification.id == data["id"]))
    user = db.session.get(User, data["user"])
    if n is None or user is None or not user.telegram_id:
        return {"n": 0}
    with current_app.test_request_context(base_url=current_app.config.get("PUBLIC_URL") or "http://localhost"):
        v = notify.view(n)
        text = f"<b>{_esc(v['title'])}</b>" + (f"\n{_esc(v['text'])}" if v.get("text") else "") + f"\n{_esc(v['url'])}"
    try:
        _send(user.telegram_id, text)
    except Fatal:                                         # foydalanuvchi botni bloklagan: endi yubormaymiz
        user.telegram_id = None
        db.session.commit()
    return {"n": 1}


def _text(key: str, args: dict) -> tuple[str, dict | None]:
    share = {"keyboard": [[{"text": _("📱 Raqamni ulashish"), "request_contact": True}]], "resize_keyboard": True, "one_time_keyboard": True}
    if key == "start":
        return _("Assalomu alaykum! Bu raqamliMuallim boti.\nTelefon raqamingizni tasdiqlash uchun pastdagi «Raqamni ulashish» tugmasini bosing."), share
    if key == "not_own":
        return _("Faqat o‘z raqamingizni «Raqamni ulashish» tugmasi orqali yuboring."), share
    if key == "no_request":
        return _("Avval saytda telefon raqamingizni kiriting va «Kod yuborish»ni bosing, keyin shu yerga qayting."), {"remove_keyboard": True}
    if key == "other_phone":
        return (_("Saytda boshqa raqam kiritilgan. Telegram’dagi %(p)s raqami bilan davom etasizmi?", p=args["phone"]),
                {"inline_keyboard": [[{"text": _("Shu raqam bilan davom etish"), "callback_data": f"alt:{args['id']}"}]]})
    if key == "mismatch":
        return _("Bu raqam saytda kiritilgan raqamga mos emas. Saytdagi raqamni tekshiring."), {"remove_keyboard": True}
    if key == "linked":
        return _("Telegram akkauntingiz ulandi: bildirishnomalar shu yerga keladi. O‘chirish uchun /stop yuboring."), {"remove_keyboard": True}
    if key == "stopped":
        return _("Bildirishnomalar o‘chirildi. Qayta yoqish uchun /start yuboring."), {"remove_keyboard": True}
    if key == "expired":
        return _("So‘rov muddati o‘tgan. Saytda kodni qayta so‘rang."), None
    return _("Buyruqni tushunmadim. /start yuboring."), None


def say(chat: int, key: str, lang: str = "uz", **args) -> None:
    jobs.add("tg_text", {"chat": chat, "key": key, "lang": lang, "args": args})


# ---------------- Kiruvchi xabarlar ----------------

def handle(update: dict) -> None:
    """Bitta update. Commit qiladi. Noma'lum turdagi xabar e'tiborsiz qoladi."""
    from . import limits
    if "callback_query" in update:
        q = update["callback_query"]
        user = q.get("from") or {}
        _callback(user.get("id"), q.get("data") or "", _lang(user.get("language_code")))
        api_safe("answerCallbackQuery", callback_query_id=q.get("id"))
    else:
        msg = update.get("message") or {}
        chat, user = (msg.get("chat") or {}), (msg.get("from") or {})
        if chat.get("type") != "private" or not user.get("id") or user.get("is_bot"):
            return
        r = limits.take(("tg", user["id"]))
        if r.blocked:
            return
        lang = _lang(user.get("language_code"))
        if "contact" in msg:
            _contact(user["id"], msg["contact"], lang)
        else:
            _command(user["id"], (msg.get("text") or "").strip(), lang)
    db.session.commit()


def api_safe(method: str, **params) -> None:
    try:
        api(method, **params)
    except (TelegramError, Retry, Fatal) as e:
        log.warning("%s: %s", method, e)


def _command(tg_id: int, text: str, lang: str) -> None:
    from . import codes
    head, _sep, arg = text.partition(" ")
    if head == "/start":
        if arg:
            req = codes.by_link(arg.strip())
            if req is None:
                return say(tg_id, "expired", lang)
            req.tg_id = tg_id                        # shu chat shu so'rovni davom ettiradi (raqam hali tasdiqlanmagan)
        say(tg_id, "start", lang)
    elif head == "/stop":
        user = db.session.scalar(select(User).where(User.telegram_id == tg_id))
        if user is not None:
            user.telegram_id = None
        say(tg_id, "stopped", lang)
    else:
        say(tg_id, "unknown", lang)


def _contact(tg_id: int, contact: dict, lang: str) -> None:
    from ..forms import fmt_phone, norm_phone
    from . import codes
    if contact.get("user_id") != tg_id:                  # forward qilingan yoki qo'lda yozilgan begona kontakt
        return say(tg_id, "not_own", lang)
    phone = norm_phone(contact.get("phone_number") or "")
    _link_user(tg_id, phone)
    invite = db.session.scalar(select(ExpertInvite).where(ExpertInvite.contact == phone, ExpertInvite.used_at.is_(None)))
    if invite is not None:
        jobs.add("tg_invite", {"invite": invite.id, "chat": tg_id, "lang": lang})
    req = codes.pending_for(tg_id, phone)
    if req is None:
        if invite is None:
            say(tg_id, "linked" if _owner(tg_id) else "no_request", lang)
        return
    if req.key == codes.key_of(phone):
        jobs.add("tg_code", {"id": req.id, "lang": lang}, key=f"tg_code:{req.id}")
    elif req.purpose == codes.REGISTER:
        req.phone = phone                                # tugma bosilsa shu raqam bilan davom etiladi
        say(tg_id, "other_phone", lang, phone=fmt_phone(phone), id=req.link)
    else:
        say(tg_id, "mismatch", lang)


def _callback(tg_id: int | None, data: str, lang: str) -> None:
    from . import codes
    kind, _sep, link = data.partition(":")
    req = codes.by_link(link) if kind == "alt" and tg_id else None
    if req is None or req.tg_id != tg_id or not req.phone:
        if tg_id:
            say(tg_id, "expired", lang)
        return
    jobs.add("tg_code", {"id": req.id, "lang": lang}, key=f"tg_code:{req.id}")


def _owner(tg_id: int) -> User | None:
    return db.session.scalar(select(User).where(User.telegram_id == tg_id))


def _link_user(tg_id: int, phone: str) -> None:
    """Shu raqamli akkauntga Telegram bog'lanadi (bildirishnomalar uchun). Raqam Telegram tomonidan tasdiqlangan."""
    user = db.session.scalar(select(User).where(User.phone == phone))
    if user is None or user.telegram_id == tg_id or not user.is_active:
        return
    old = _owner(tg_id)
    if old is not None:                                  # shu Telegram avval boshqa akkauntga ulangan edi
        old.telegram_id = None
        db.session.flush()
    user.telegram_id = tg_id


def notify_user(user_id: int, note_id: int) -> None:
    """services/notify.py chaqiradi (commit qilmaydi)."""
    if configured():
        jobs.add("tg_note", {"user": user_id, "id": note_id})

"""«O'qituvchi rejimi», 3-bosqich: server ovozi (docs/talablar-va-yechimlar.md, 12-bo'lim).

Qurilmada o'zbekcha ovoz bo'lmasa (Chrome, ko'p telefonlar) pleyer bo'lak matnini shu yerdan so'raydi:
- Azure TTS (uz-UZ, neural) REST orqali; kalit .env da (AZURE_SPEECH_KEY, AZURE_SPEECH_REGION, ixtiyoriy TTS_VOICE).
  Kalit bo'lmasa — ulanmagan: pleyer ovozsiz (vaqt bo'yicha) ishlaydi.
- Kalit bo'lsa ham admin sozlamasi «Darsda server ovozi» (tts_on) yoqilmaguncha ishlamaydi: darslar yakunlanib
  tasdiqlanmaguncha ovoz yaratilmaydi va limit sarflanmaydi (talab 2026-12-02).
- Bir matn BIR MARTA yaratiladi: fayl nomi — (ovoz, format, matn) xeshi, instance/audio/ da (bazada emas). Keyingi
  tinglashlar fayldan; brauzer ham uni o'zgarmas fayl sifatida keshlaydi (takroriy tinglash serverga ham kelmaydi).
- Ombor chegarasi — admin sozlamasi (tts_storage_mb). To'lsa eng uzoq tinglanmagan ovozlar o'chiriladi (LRU, used_at),
  kerak bo'lsa qayta yaratiladi. Blok o'zgarsa yoki o'chsa uning ovozlari darhol o'chadi (content_editor).
- Faqat dars matnidan iborat gap aytiladi: har so'zi shu dars bloklarida, sarlavhalarida yoki pleyerning tayyor iboralarida
  bo'lishi shart. Begona matn (masalan, AI javobi) rad etiladi — limit begona matnga sarflanmaydi.
- Formatlar: webm (Opus, 16 kHz — eng kichik) va mp3 (WebM Opus'ni o'ynata olmaydigan eski Safari uchun).
"""
import hashlib
import re
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

from flask import current_app
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import AudioAsset, ContentBlock, ProblemType, Question, Section, Subtopic, Topic
from . import settings

FORMATS = {"webm": ("webm-16khz-16bit-mono-opus", "audio/webm"), "mp3": ("audio-16khz-32kbitrate-mono-mp3", "audio/mpeg")}
DEFAULT_VOICE = "uz-UZ-MadinaNeural"
MAX_TEXT = 1500                  # bitta bo'lak (blokning butun ovozli matni ham sig'adi)
TIMEOUT = 20
TOUCH_EVERY = timedelta(days=1)  # used_at har tinglashda emas, kuniga bir marta yoziladi
MB = 1024 * 1024
# Pleyer o'zi aytadigan iboralar (core.js: tmCheck, tmCode, tmLook, tmRight, tmWrong, tmAskGapSay …)
UI_PHRASES = ("Kod namunasi. Shu qism tugadi. Tushunarli bo‘ldimi? Endi tushunarli bo‘ldimi? Bu jadval rasm chizma formula kod "
              "tushunarli bo‘ldimi? To‘g‘ri! Davom etamiz. To‘g‘ri javob: Qaysi so‘z tushib qoldi? Diqqat: darsda aytilgan "
              "gapni to‘ldiring. Savol "
              # Dars oqimi eslatmasidagi sarlavhalar va variant harflari (lesson_flow.html: methods_and_entry)
              "Boshidagi savol: Testda qanday topiladi Yechish usuli usul Shu savolning yechimi Javob: A B C D E F")
_WORD = re.compile(r"[^\W_]+(?:['’‘ʻʼ`-][^\W_]+)*")


class Unavailable(Exception):
    """reason: off (ulanmagan yoki tarmoq), auth (kalit xato), busy (Azure limiti), error."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


class Rejected(ValueError):
    """Matn shu dars matnidan emas."""


def configured() -> bool:
    """Kalit va mintaqa .env da bor."""
    return bool(current_app.config.get("AZURE_SPEECH_KEY") and current_app.config.get("AZURE_SPEECH_REGION"))


def enabled() -> bool:
    """Kalit bor va admin server ovozini yoqqan (tts_on)."""
    return configured() and settings.get("tts_on") == 1


def voice() -> str:
    return current_app.config.get("TTS_VOICE") or DEFAULT_VOICE


def norm(text: str) -> str:
    return " ".join(str(text or "").split())


def text_hash(text: str, fmt: str) -> str:
    return hashlib.sha256(f"{voice()}\0{fmt}\0{norm(text)}".encode()).hexdigest()


def _words(text: str) -> set[str]:
    t = str(text or "").casefold()
    for ch in "’‘ʻʼ`":
        t = t.replace(ch, "'")
    return set(_WORD.findall(t))


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for k, v in value.items():
            if k == "svg" and isinstance(v, str):
                yield " ".join(re.findall(r">([^<>]{1,200})<", v))
            else:
                yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def corpus(topic_id: int) -> set[str] | None:
    """Nashr qilingan darsning barcha so'zlari (bloklar, sarlavhalar, ovozli matnlar) + pleyer iboralari; dars yo'q — None."""
    row = db.session.execute(select(Topic.title, Section.title).join(Section, Topic.section_id == Section.id)
                             .where(Topic.id == topic_id, Topic.is_published.is_(True))).first()
    if row is None:
        return None
    words = _words(" ".join(row)) | _words(UI_PHRASES)
    for title in db.session.scalars(select(Subtopic.title).where(Subtopic.topic_id == topic_id)):
        words |= _words(title)
    for data, audio in db.session.execute(
            select(ContentBlock.data, ContentBlock.audio_text).join(Subtopic, ContentBlock.subtopic_id == Subtopic.id)
            .where(Subtopic.topic_id == topic_id, ContentBlock.is_active.is_(True))):
        words |= _words(" ".join(_strings(data or {}))) | _words(audio or "")
    # Dars oqimi (13h): o'qituvchi rejimi tur nazariyasi, yechish usullari va savol/yechim matnini o'qiydi — ular
    # content_blocks da emas, problem_types va oqim savollarida (sig «oqim:…»)
    for title, theory, methods in db.session.execute(
            select(ProblemType.title, ProblemType.theory, ProblemType.methods).join(Subtopic, ProblemType.subtopic_id == Subtopic.id)
            .where(Subtopic.topic_id == topic_id)):
        words |= _words(" ".join([title, *_strings(theory or []), *_strings(methods or [])]))
    for text, data, expl in db.session.execute(
            select(Question.text, Question.data, Question.explanation).join(Subtopic, Question.subtopic_id == Subtopic.id)
            .where(Subtopic.topic_id == topic_id, Question.status == "approved", Question.sig.like("oqim:%"))):
        words |= _words(" ".join([text or "", expl or "", *_strings(data or {})]))
    return words


def _root() -> Path:
    return Path(current_app.instance_path) / "audio"


def file_path(asset: AudioAsset) -> Path:
    return _root() / asset.path


def synthesize(text: str, fmt: str) -> bytes:
    cfg = current_app.config
    ssml = (f"<speak version='1.0' xml:lang='uz-UZ'><voice name='{escape(voice())}'>{escape(norm(text))}</voice></speak>")
    req = urllib.request.Request(
        f"https://{cfg['AZURE_SPEECH_REGION']}.tts.speech.microsoft.com/cognitiveservices/v1",
        data=ssml.encode(), method="POST",
        headers={"Ocp-Apim-Subscription-Key": cfg["AZURE_SPEECH_KEY"], "Content-Type": "application/ssml+xml",
                 "X-Microsoft-OutputFormat": FORMATS[fmt][0], "User-Agent": "raqamliMuallim"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        raise Unavailable({401: "auth", 403: "auth", 429: "busy"}.get(e.code, "error")) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise Unavailable("off") from None
    if len(data) < 100:
        raise Unavailable("error")
    return data


def _drop(assets) -> int:
    """Ovozlarni (yozuv + fayl) o'chiradi; bo'shagan baytlar. Commit qilmaydi."""
    freed = 0
    for a in assets:
        try:
            file_path(a).unlink(missing_ok=True)
        except OSError:
            current_app.logger.warning("Ovoz fayli o'chmadi: %s", a.path)
        freed += a.size_bytes or 0
        db.session.delete(a)
    return freed


def drop_for_blocks(block_ids) -> None:
    """Blok o'zgardi yoki o'chdi: eski matnning ovozi endi kerak emas. Commit qilmaydi."""
    ids = [i for i in block_ids if i]
    if ids:
        _drop(list(db.session.scalars(select(AudioAsset).where(AudioAsset.block_id.in_(ids)))))


def prune(keep_id: int | None = None) -> int:
    """Ombor chegaradan oshsa — eng uzoq tinglanmaganlar o'chiriladi (chegaraning 90% igacha). O'chirilganlar soni."""
    limit = settings.get("tts_storage_mb") * MB
    total = db.session.scalar(select(func.coalesce(func.sum(AudioAsset.size_bytes), 0)))
    if total <= limit:
        return 0
    victims, target = [], total - int(limit * 0.9)
    for a in db.session.scalars(select(AudioAsset).where(AudioAsset.id != (keep_id or 0)).order_by(AudioAsset.used_at, AudioAsset.id)):
        if target <= 0:
            break
        victims.append(a)
        target -= a.size_bytes or 0
    _drop(victims)
    return len(victims)


def get(topic_id: int, text: str, fmt: str, block_id: int | None = None) -> tuple[AudioAsset, bool]:
    """(ovoz, yangi yaratildimi). Rejected — matn darsdan emas yoki noto'g'ri; Unavailable — Azure ishlamayapti."""
    text = norm(text)
    if fmt not in FORMATS or not text or len(text) > MAX_TEXT:
        raise Rejected(text[:40])
    h = text_hash(text, fmt)
    asset = db.session.scalar(select(AudioAsset).where(AudioAsset.text_hash == h))
    now = datetime.now(timezone.utc)
    if asset is not None and file_path(asset).is_file():
        if asset.used_at is None or now - asset.used_at > TOUCH_EVERY:
            db.session.execute(update(AudioAsset).where(AudioAsset.id == asset.id).values(used_at=now))
            db.session.commit()
        return asset, False
    words = corpus(topic_id)
    if words is None or not _words(text) or not _words(text) <= words:
        raise Rejected(text[:40])
    if block_id is not None and db.session.scalar(
            select(ContentBlock.id).join(Subtopic, ContentBlock.subtopic_id == Subtopic.id)
            .where(ContentBlock.id == block_id, Subtopic.topic_id == topic_id)) is None:
        block_id = None
    if not enabled():
        raise Unavailable("off")
    data = synthesize(text, fmt)
    rel = f"{h[:2]}/{h}.{fmt}"
    path = _root() / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)                                # yarim yozilgan fayl hech qachon berilmaydi
    if asset is not None:                            # yozuv bor, fayl yo'qolgan — qayta yaratildi
        asset.size_bytes, asset.used_at, asset.path = len(data), now, rel
        db.session.commit()
        return asset, True
    asset = AudioAsset(text_hash=h, block_id=block_id, voice=voice(), path=rel, size_bytes=len(data), used_at=now)
    db.session.add(asset)
    try:
        db.session.flush()
    except IntegrityError:                           # parallel so'rov xuddi shu matnni allaqachon yozdi
        db.session.rollback()
        return db.session.scalar(select(AudioAsset).where(AudioAsset.text_hash == h)), False
    prune(keep_id=asset.id)
    db.session.commit()
    return asset, True


def by_hash(h: str) -> AudioAsset | None:
    return db.session.scalar(select(AudioAsset).where(AudioAsset.text_hash == h)) if re.fullmatch(r"[0-9a-f]{64}", h) else None


def stats() -> tuple[int, int]:
    """(ovozlar soni, jami bayt) — admin sozlamalari sahifasi uchun."""
    n, size = db.session.execute(select(func.count(), func.coalesce(func.sum(AudioAsset.size_bytes), 0))).one()
    return n, size



# --- Oldindan tayyorlash (09.12): admin «Dars ovozlari» sahifasi pleyer bo'laklagan matnlarni yuboradi, fon vazifasi ---
# «tts_pre» ularni mavzu bo'yicha bir marta yaratadi. Yaratilgani o'tkaziladi (qayta ishga tushirish xavfsiz); Azure band
# yoki oylik limit tugagan bo'lsa — vazifa keyinroq davom etadi. Ikkala format: webm (Chrome, Edge, Android) va mp3 (Safari).

PRE_FORMATS = ("webm", "mp3")
PRE_MAX_TEXTS = 3000


def queue_topic(topic_id: int, texts: list[str]) -> int:
    """Mavzu matnlarini navbatga qo'yadi (har format — alohida vazifa). → navbatdagi yangi matnlar soni. Commit qilmaydi."""
    from . import jobs
    texts = list(dict.fromkeys(norm(t) for t in texts if isinstance(t, str) and norm(t) and len(norm(t)) <= MAX_TEXT))[:PRE_MAX_TEXTS]
    for i, fmt in enumerate(PRE_FORMATS):
        jobs.add("tts_pre", {"topic": topic_id, "fmt": fmt, "texts": texts}, key=f"tts_pre:{topic_id}:{fmt}", delay=i * 5)
    return len(texts)


def pregenerate(topic_id: int, fmt: str, texts: list[str]) -> dict:
    """Vazifa: matnlar ovozini yaratadi. → {"yangi", "bor", "rad"}. Azure band — jobs.Retry (yaratilganlari qoladi)."""
    from .jobs import Retry
    rep = {"yangi": 0, "bor": 0, "rad": 0, "xato": 0}
    if not enabled():
        return {**rep, "holat": "server ovozi o‘chiq"}
    for text in texts:
        try:
            _asset, new = get(topic_id, text, fmt)
        except Rejected:
            rep["rad"] += 1
            continue
        except Unavailable as e:
            if e.reason == "error":          # shu matnning o'zi (masalan, faqat «₁₀.» yoki ruscha menyu nomi) — o'tkaziladi,
                rep["xato"] += 1             # pleyer uni ovozsiz ko'rsatadi; aks holda vazifa abadiy qayta urinardi (09.12)
                continue
            if e.reason in ("busy", "off"):
                raise Retry(3600 if e.reason == "busy" else 900, f"Azure: {e.reason}") from None
            return {**rep, "kalit": "Azure kaliti xato"}
        rep["yangi" if new else "bor"] += 1
    return rep

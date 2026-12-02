"""«O'qituvchi rejimi»: o'quvchi «Tushunmadim» bosgan vizual blokni (jadval, rasm, chizma, formula, kod) AI boshqa usulda
tushuntiradi (docs/talablar-va-yechimlar.md, 12-bo'lim, Tuzatish 01.12.4).

- So'rov matni faqat bazadagi blokdan tuziladi (brauzer matn yubormaydi): prompt injection va limitni behuda sarflash yo'q.
- Xabarlarda foydalanuvchiga oid hech narsa yo'q, shuning uchun AI xizmati keshi (ai_cache) bir blokning n-tushuntirishini
  hamma o'quvchi uchun BIR MARTA yaratadi: keyingilar keshdan, AI limiti sarflanmaydi. Foydalanuvchi faqat HMAC xesh bilan
  (AI xizmatining kunlik limiti uchun) uzatiladi.
- AI xizmati: AI_SERVICE_URL + AI_SERVICE_KEY (ai_service/, POST /v1/chat). Ulanmagan yoki band bo'lsa — Unavailable:
  sahifa AI tutor suhbatini taklif qiladi. 13d (SSE, /v1/tushuntirish) tayyor bo'lganda shu modul ichi almashtiriladi.
"""
import hashlib
import hmac
import json
import re
import urllib.error
import urllib.request

from flask import current_app
from sqlalchemy import select

from ..extensions import db
from ..models import ContentBlock, Subtopic, Topic

VISUAL = ("table", "image", "mermaid", "formula", "code")
TRIES = 3                                # bitta blokka nechta turli tushuntirish
PROMPT_VERSION = "tushuntirish_v2"
TIMEOUT = 40
MAX_BLOCK = 4000                         # prompt ichidagi blok matni, belgi

KIND_NAME = {"table": "jadval", "image": "rasm", "mermaid": "chizma (sxema)", "formula": "formula", "code": "kod namunasi"}
# Har urinish — boshqa yo'l: o'quvchi avvalgisini tushunmagan
WAYS = {
    1: "Hayotiy o'xshatish va kichik oddiy misol bilan tushuntir.",
    2: "Avvalgi tushuntirish yetmadi. Endi butunlay boshqa yo'l tanla: qadam-baqadam, har bir qismini alohida, "
       "nima uchun shunday ekanini ko'rsatib tushuntir.",
    3: "Ikki tushuntirish ham yetmadi. Eng sodda tilda, 3–4 ta qisqa savol-javob ko'rinishida tushuntir, "
       "oxirida bir jumlada asosiy fikrni yoz.",
}
SYSTEM = (
    "Sen raqamliMuallim platformasidagi tajribali informatika o'qituvchisisan. O'quvchilaring — attestatsiyaga "
    "tayyorlanayotgan informatika o'qituvchilari. Dars davomida o'quvchi ekrandagi {kind}ni tushunmadi. Uni boshqacha "
    "tushuntir. Faqat o'zbek tilida (lotin yozuvi), 100–180 so'z, 2–5 ta qisqa xatboshi. Markdown sarlavha, jadval va "
    "kod blokidan, ` va * belgilaridan foydalanma; kerak bo'lsa kodni bir qatorda oddiy matn qilib keltir. Salomlashma, "
    "o'quvchiga murojaat qilib kirish so'zi yozma — darhol tushuntirishdan boshla. Blokni to'liq qayta ko'chirma, mazmunini tushuntir. "
    "Darsdan tashqari mavzularga chiqma, o'ylab topilgan faktlar yozma."
)


class Unavailable(Exception):
    """reason: off (ulanmagan), busy (band yoki limit), error (xato javob)."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def block_for(block_id: int):
    """(blok, kichik mavzu, mavzu) — faqat nashr qilingan darsning faol vizual bloki; aks holda None."""
    row = db.session.execute(
        select(ContentBlock, Subtopic, Topic).join(Subtopic, ContentBlock.subtopic_id == Subtopic.id)
        .join(Topic, Subtopic.topic_id == Topic.id)
        .where(ContentBlock.id == block_id, ContentBlock.is_active.is_(True), ContentBlock.kind.in_(VISUAL),
               Topic.is_published.is_(True))).first()
    return tuple(row) if row else None


def _svg_labels(svg: str) -> str:
    return " · ".join(x.strip() for x in re.findall(r"<text[^>]*>([^<]{1,80})</text>", svg or "") if x.strip())[:800]


def describe(b: ContentBlock) -> str:
    """Blok mazmuni oddiy matn ko'rinishida (prompt uchun)."""
    d = b.data or {}
    lines = [f"Sarlavha: {d['title']}"] if d.get("title") else []
    if b.kind == "table":
        rows = ([d["head"]] if d.get("head") else []) + (d.get("rows") or [])
        lines += [" | ".join(str(c) for c in r) for r in rows]
    elif b.kind == "image":
        lines += [f"Rasm tavsifi: {d.get('alt') or '—'}"] + ([f"Rasm osti yozuvi: {d['caption']}"] if d.get("caption") else [])
    elif b.kind == "mermaid":
        if d.get("alt"):
            lines.append(f"Chizma tavsifi: {d['alt']}")
        if d.get("code"):
            lines.append(f"Chizma (Mermaid):\n{d['code']}")
        elif d.get("svg"):
            lines.append(f"Chizmadagi yozuvlar: {_svg_labels(d['svg'])}")
    elif b.kind == "formula":
        lines.append(f"Formula (TeX): {d.get('tex', '')}")
    elif b.kind == "code":
        lines.append(f"Til: {d.get('lang') or 'Python'}\n{d.get('code', '')}")
    if isinstance(d.get("say"), list) and any(isinstance(x, str) and x.strip() for x in d["say"]):
        lines.append("O'qituvchi izohlari: " + " ".join(x.strip() for x in d["say"] if isinstance(x, str) and x.strip()))
    return "\n".join(lines)[:MAX_BLOCK]


def _context(b: ContentBlock) -> str:
    """Blokdan oldingi matn bloki (nima haqida gap ketayotgani) — qisqartirilgan."""
    prev = db.session.scalar(
        select(ContentBlock).where(ContentBlock.subtopic_id == b.subtopic_id, ContentBlock.is_active.is_(True),
                                   ContentBlock.kind.in_(("text", "callout")), ContentBlock.position <= b.position,
                                   ContentBlock.id != b.id)
        .order_by(ContentBlock.position.desc(), ContentBlock.id.desc()).limit(1))
    return " ".join(((prev.data or {}).get("body") or "").split())[:1200] if prev else ""


def messages(b: ContentBlock, sub: Subtopic, topic: Topic, n: int) -> list[dict]:
    ctx = _context(b)
    user = (f"Dars: {topic.title}. Kichik mavzu: {sub.title}.\n"
            + (f"Bu blokdan oldin darsda aytilgan: {ctx}\n" if ctx else "")
            + f"\nO'quvchi tushunmagan {KIND_NAME[b.kind]}:\n{describe(b)}\n\n{WAYS[n]}")
    return [{"role": "system", "content": SYSTEM.format(kind=KIND_NAME[b.kind])}, {"role": "user", "content": user}]


def _user_hash(user_id: int) -> str:
    key = hashlib.sha256(("ai-user\0" + current_app.config["SECRET_KEY"]).encode()).digest()
    return hmac.new(key, str(user_id).encode(), hashlib.sha256).hexdigest()[:32]


def explain(block_id: int, n: int, user_id: int) -> str:
    """n-tushuntirish matni. LookupError — blok yo'q; Unavailable — AI xizmati ishlamayapti."""
    found = block_for(block_id)
    if found is None:
        raise LookupError(block_id)
    url, key = current_app.config.get("AI_SERVICE_URL"), current_app.config.get("AI_SERVICE_KEY")
    if not url or not key:
        raise Unavailable("off")
    b, sub, topic = found
    body = {"profile": "quality", "kind": "tushuntirish", "user": _user_hash(user_id), "topic_id": topic.id,
            "prompt_version": PROMPT_VERSION, "messages": messages(b, sub, topic, max(1, min(TRIES, n))),
            "cache": True, "cache_ttl_days": 90, "max_tokens": 700, "temperature": 0.4}
    req = urllib.request.Request(url.rstrip("/") + "/v1/chat", data=json.dumps(body, ensure_ascii=False).encode(),
                                 method="POST", headers={"Content-Type": "application/json", "X-Api-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            text = json.loads(r.read().decode()).get("text")
    except urllib.error.HTTPError as e:
        raise Unavailable("busy" if e.code in (429, 502, 503) else "error") from None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        raise Unavailable("off") from None
    text = (text or "").strip() if isinstance(text, str) else ""
    if not text:
        raise Unavailable("error")
    return text

"""«O'qituvchi rejimi»: o'quvchi «Tushunmadim» bosgan vizual blokni (jadval, rasm, chizma, formula, kod) AI boshqa usulda
tushuntiradi (docs/talablar-va-yechimlar.md, 12-bo'lim, Tuzatish 01.12.4).

- So'rov matni faqat bazadagi blokdan tuziladi (brauzer matn yubormaydi): prompt injection va limitni behuda sarflash yo'q.
- Xabarlarda foydalanuvchiga oid hech narsa yo'q, shuning uchun AI xizmati keshi (ai_cache) bir blokning n-tushuntirishini
  hamma o'quvchi uchun BIR MARTA yaratadi: keyingilar keshdan, AI limiti sarflanmaydi. Foydalanuvchi faqat HMAC xesh bilan
  (AI xizmatining kunlik limiti uchun) uzatiladi.
- AI xizmati: AI_SERVICE_URL + AI_SERVICE_KEY (ai_service/, 13d): `POST /v1/tushuntirish` (prompt xizmatda, versiyalangan),
  `POST /v1/javob` ("oqim": true — imzoli token). Ulanmagan yoki band bo'lsa — Unavailable: sahifa AI tutor suhbatini
  taklif qiladi.
- AI tutor javobi oqim bilan: brauzer `AI_STREAM_PREFIX<token>` dan EventSource oladi. Serverda nginx shu yo'lni to'g'ridan-
  to'g'ri AI xizmatining `/v1/oqim/` iga uzatadi (uzun oqim sayt worker'ini band qilmaydi); ishlab chiqishda esa
  `/app/tutor/oqim/<token>` sayt ichidagi oddiy uzatgich (stream_proxy).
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
TIMEOUT = 40
MAX_BLOCK = 4000                         # prompt ichidagi blok matni, belgi
MAX_QUESTION = 2000
HISTORY = 6                              # AI tutorga yuboriladigan oldingi xabarlar (qurilmadagi suhbatdan)

KIND_NAME = {"table": "jadval", "image": "rasm", "mermaid": "chizma (sxema)", "formula": "formula", "code": "kod namunasi"}
SERVICE_KIND = {"table": "jadval", "image": "rasm", "mermaid": "chizma", "formula": "formula", "code": "kod"}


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


class FlowBlock:
    """Dars oqimi nazariyasidagi blok (problem_types.theory[n]) — ContentBlock o'rnida «Tushunmadim» uchun."""

    def __init__(self, kind: str, data: dict, context: str):
        self.kind, self.data, self.context = kind, data or {}, context


FLOW_REF = re.compile(r"^t(\d{1,9})-(\d{1,3})$")


def flow_block_for(ref: str):
    """«t<tur>-<n>» → (FlowBlock, kichik mavzu, mavzu) — nashr qilingan mavzuning vizual bloki; aks holda None."""
    from ..models import ProblemType
    m = FLOW_REF.match(ref or "")
    if not m:
        return None
    row = db.session.execute(
        select(ProblemType, Subtopic, Topic).join(Subtopic, ProblemType.subtopic_id == Subtopic.id)
        .join(Topic, Subtopic.topic_id == Topic.id).where(ProblemType.id == int(m[1]), Topic.is_published.is_(True))).first()
    if row is None:
        return None
    pt, sub, topic = row
    theory, n = pt.theory or [], int(m[2])
    if n >= len(theory) or theory[n].get("kind") not in VISUAL:
        return None
    prev = next((b for b in reversed(theory[:n]) if b.get("kind") in ("text", "callout")), None)
    context = " ".join(((prev or {}).get("data", {}).get("body") or "").split())[:1200]
    return FlowBlock(theory[n]["kind"], theory[n].get("data"), context), sub, topic


def find_block(ref):
    """Dars bloki (son) yoki dars oqimi bloki («t<tur>-<n>»)."""
    return flow_block_for(ref) if isinstance(ref, str) and not ref.isdigit() else block_for(int(ref))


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
    if isinstance(b, FlowBlock):
        return b.context
    prev = db.session.scalar(
        select(ContentBlock).where(ContentBlock.subtopic_id == b.subtopic_id, ContentBlock.is_active.is_(True),
                                   ContentBlock.kind.in_(("text", "callout")), ContentBlock.position <= b.position,
                                   ContentBlock.id != b.id)
        .order_by(ContentBlock.position.desc(), ContentBlock.id.desc()).limit(1))
    return " ".join(((prev.data or {}).get("body") or "").split())[:1200] if prev else ""


def _user_hash(user_id: int) -> str:
    key = hashlib.sha256(("ai-user\0" + current_app.config["SECRET_KEY"]).encode()).digest()
    return hmac.new(key, str(user_id).encode(), hashlib.sha256).hexdigest()[:32]


def _post(path: str, body: dict | None, timeout: float = TIMEOUT) -> dict:
    """AI xizmatiga so'rov (body=None — GET). Javob JSON; 422 javobi tanasi bilan Unavailable("error", body)."""
    url, key = current_app.config.get("AI_SERVICE_URL"), current_app.config.get("AI_SERVICE_KEY")
    if not url or not key:
        raise Unavailable("off")
    req = urllib.request.Request(url.rstrip("/") + path, method="GET" if body is None else "POST",
                                 data=None if body is None else json.dumps(body, ensure_ascii=False).encode(),
                                 headers={"Content-Type": "application/json", "X-Api-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise Unavailable("busy" if e.code in (429, 502, 503) else "error") from None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        raise Unavailable("off") from None


def explain_params(b: ContentBlock, sub: Subtopic, topic: Topic, n: int) -> dict:
    """AI xizmatiga faqat bazadagi blok mazmuni boradi (foydalanuvchiga oid hech narsa yo'q — kesh hamma uchun bitta)."""
    return {"tur": SERVICE_KIND[b.kind], "n": n, "mavzu": topic.title, "kichik_mavzu": sub.title, "blok": describe(b),
            "kontekst": _context(b), "topic_id": topic.id}


def explain(block_id: int | str, n: int, user_id: int) -> str:
    """n-tushuntirish matni. LookupError — blok yo'q; Unavailable — AI xizmati ishlamayapti."""
    found = find_block(block_id)
    if found is None:
        raise LookupError(block_id)
    data = _post("/v1/tushuntirish", explain_params(*found, max(1, min(TRIES, n))) | {"user": _user_hash(user_id)})
    text = data.get("text")
    text = text.strip() if isinstance(text, str) else ""
    if not text:
        raise Unavailable("error")
    return text


def _history(raw) -> list[dict]:
    """Qurilmadagi suhbatdan oxirgi xabarlar (matn sifatida, qisqartirilgan). Noto'g'ri bandlar tashlab yuboriladi."""
    out = []
    for h in (raw if isinstance(raw, list) else [])[-HISTORY:]:
        if isinstance(h, dict) and h.get("role") in ("user", "ai") and isinstance(h.get("text"), str) and h["text"].strip():
            out.append({"role": h["role"], "text": h["text"].strip()[:1500]})
    return out


def start_answer(question: str, history, topic: str | None, user_id: int) -> str:
    """AI tutor savoli: AI xizmatida oqim so'rovi ochiladi, brauzer uchun oqim manzili qaytadi."""
    data = _post("/v1/javob", {"savol": question.strip()[:MAX_QUESTION], "tarix": _history(history),
                                "mavzu": (topic or "")[:200], "user": _user_hash(user_id), "oqim": True})
    token = data.get("token")
    if not isinstance(token, str) or not token:
        raise Unavailable("error")
    return current_app.config.get("AI_STREAM_PREFIX", "/app/tutor/oqim/") + token


_OFF = 'event: xato\ndata: {"kod": "off"}\n\n'


def stream_proxy(token: str):
    """Ishlab chiqishda: AI xizmatining SSE oqimini o'zgartirmasdan uzatadi (serverda bu yo'lni nginx o'zi beradi).
    (iterator, status) — xizmat ulanmagan bo'lsa iterator xato hodisasini beradi."""
    url = current_app.config.get("AI_SERVICE_URL")
    if not url:
        return iter([_OFF]), 200
    try:
        resp = urllib.request.urlopen(url.rstrip("/") + "/v1/oqim/" + token, timeout=120)
    except urllib.error.HTTPError as e:
        return iter([]), e.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return iter([_OFF]), 200

    def lines():
        with resp:
            for line in resp:
                yield line
    return lines(), 200

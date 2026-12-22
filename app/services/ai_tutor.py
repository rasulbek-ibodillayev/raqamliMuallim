"""AI tutor (docs/talablar-va-yechimlar.md, 12-bo'lim): o'quvchi savoliga AI xizmati javobi.

- AI xizmati: AI_SERVICE_URL + AI_SERVICE_KEY (ai_service/, 13d): `POST /v1/javob` ("oqim": true — imzoli token).
  Ulanmagan yoki band bo'lsa — Unavailable. Foydalanuvchi faqat HMAC xesh bilan (kunlik limit uchun) uzatiladi.
- Javob oqim bilan: brauzer `AI_STREAM_PREFIX<token>` dan EventSource oladi. Serverda nginx shu yo'lni to'g'ridan-
  to'g'ri AI xizmatining `/v1/oqim/` iga uzatadi; ishlab chiqishda `/app/tutor/oqim/<token>` — sayt ichidagi uzatgich
  (stream_proxy). «O'qituvchi rejimi»dagi blok tushuntirish 20.12 da olib tashlandi.
"""
import hashlib
import hmac
import json
import urllib.error
import urllib.request

from flask import current_app


TIMEOUT = 40
MAX_QUESTION = 2000
HISTORY = 6                              # AI tutorga yuboriladigan oldingi xabarlar (qurilmadagi suhbatdan)


class Unavailable(Exception):
    """reason: off (ulanmagan), busy (band yoki limit), error (xato javob)."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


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


def _history(raw) -> list[dict]:
    """Qurilmadagi suhbatdan oxirgi xabarlar (matn sifatida, qisqartirilgan). Noto'g'ri bandlar tashlab yuboriladi."""
    out = []
    for h in (raw if isinstance(raw, list) else [])[-HISTORY:]:
        if isinstance(h, dict) and h.get("role") in ("user", "ai") and isinstance(h.get("text"), str) and h["text"].strip():
            out.append({"role": h["role"], "text": h["text"].strip()[:1500]})
    return out


# --- RAG-first, 1-qadam: saytning savollar banki (20.12) ---------------------------------------------------------------
# O'quvchi savoli bankdagi tasdiqlangan savolga matn bo'yicha o'xshasa — model chaqirilmaydi: to'g'ri javob, izoh va
# yechim qadamlari bankdan. Chegara 20.12 da o'lchangan (pg_trgm similarity): aynan ko'chirilgan savol 1.0, so'zlari
# o'zgargani 0.57, boshqa savolga noto'g'ri moslik ≤ 0.39.
BANK_SIM = 0.5
BANK_MIN_CHARS = 12


def _right(q) -> str:
    """To'g'ri javob matni (variant raqamlari aralashtirilgan bo'lishi mumkin — harf emas, variantning o'zi)."""
    data, ans = q.data or {}, q.answer or {}
    if q.type in ("single", "multiple"):
        opts = data.get("options") or []
        return "; ".join(str(opts[k]) for k in ans.get("keys", []) if isinstance(k, int) and 0 <= k < len(opts))
    if q.type == "matching":
        left, right = data.get("left") or [], data.get("right") or []
        return "; ".join(f"{left[i]} — {right[r]}" for i, r in enumerate(ans.get("pairs", []))
                         if i < len(left) and isinstance(r, int) and 0 <= r < len(right))
    return str(ans.get("value", ""))


def bank_answer(question: str) -> dict | None:
    """Bankdagi eng o'xshash tasdiqlangan savol (similarity ≥ BANK_SIM) javobi — AI xizmati javobi kabi bloklarda:
    {"bloklar", "manbalar", "tayyor": "bank"}; topilmasa None."""
    from sqlalchemy import text as sql

    from ..extensions import db
    from ..models import Question, Subtopic
    q = (question or "").strip()[:MAX_QUESTION]
    if len(q) < BANK_MIN_CHARS:
        return None
    db.session.execute(sql("SELECT set_config('pg_trgm.similarity_threshold', :t, true)"), {"t": str(BANK_SIM)})
    row = db.session.execute(sql("SELECT id FROM questions WHERE status = 'approved' AND text % :q "
                                 "ORDER BY similarity(text, :q) DESC, id LIMIT 1"), {"q": q}).first()
    if row is None:
        return None
    found = db.session.get(Question, row.id)
    right = _right(found)
    if not right:
        return None
    blocks = [{"t": "p", "text": f"**{found.text.strip()[:400]}**"}, {"t": "p", "text": f"To‘g‘ri javob: **{right}**"}]
    steps = [s for s in ((found.data or {}).get("steps") or []) if isinstance(s, str) and s.strip()]
    if steps:
        blocks.append({"t": "list", "ordered": True, "items": steps})
    elif found.explanation and found.explanation.strip() not in (f"Javob: {right}.", f"Javob: {right}"):
        blocks.append({"t": "p", "text": found.explanation.strip()})
    sub = db.session.get(Subtopic, found.subtopic_id)
    return {"bloklar": blocks, "manbalar": [{"nom": f"savollar banki · {sub.title}" if sub else "savollar banki", "betlar": []}],
            "tayyor": "bank"}


def start_answer(question: str, history, topic: str | None, user_id: int, llm: bool = False) -> str:
    """AI tutor savoli: AI xizmatida oqim so'rovi ochiladi, brauzer uchun oqim manzili qaytadi. AI xizmati avval darslikdan
    tayyor javob qidiradi, topmasa LLM; llm=True («AI bilan batafsil») — to'g'ridan-to'g'ri LLM."""
    data = _post("/v1/javob", {"savol": question.strip()[:MAX_QUESTION], "tarix": _history(history),
                                "mavzu": (topic or "")[:200], "user": _user_hash(user_id), "oqim": True, "llm": bool(llm)})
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

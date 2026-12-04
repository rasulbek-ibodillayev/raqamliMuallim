"""13e: eski (attestatsiya, repetitsiya) savollar yechimlari ekspertizasi va yechish usullari — AI xizmatidagi ma'lumot.

- Navbat: AI xizmati modellari mustaqil yechgan savollar (A — manba bilan to'liq yechim, B/C — tekshiruvchilar),
  hukm bo'yicha: kalit shubhali va kelishmaganlar birinchi. Rasmli savolning rasmi AI xizmatidan proksi orqali.
- Qaror: tasdiqlash (kalitni tuzatish mumkin), rad etish; tasdiqlashda yechim darsning «yechish usuli» bo'ladi —
  AI tutor uchun eng ustuvor manba, o'qituvchiga darsda «Yechish usullari» (`methods`).
- Ekspert id'si AI xizmatiga raqam sifatida boradi (shaxsiy ma'lumot emas).
"""
import time
import urllib.error
import urllib.request

from flask import current_app
from sqlalchemy import select

from ..extensions import db
from ..models import Subtopic, Topic
from .ai_tutor import Unavailable, _post

LETTERS = "ABCDEFGH"
METHODS_TTL = 300                  # dars sahifasidagi usullar keshi (soniya): AI xizmatiga har sahifada so'rov bormasin
_methods_cache: dict[str, tuple[float, list]] = {}


def queue(status: str = "kutmoqda", after: str | None = None) -> dict:
    """{savollar, keyingi, sonlar}; har savolga dars nomi (sayt bazasidan). Unavailable — AI xizmati ishlamayapti."""
    q = f"/v1/yechimlar?holat={status}" + (f"&dan={after}" if after else "")
    data = _post(q, None)
    codes = {x["lesson_code"] for x in data["savollar"] if x.get("lesson_code")}
    names = {}
    if codes:
        for code, sub, topic in db.session.execute(select(Subtopic.code, Subtopic.title, Topic.title)
                                                   .join(Topic, Topic.id == Subtopic.topic_id).where(Subtopic.code.in_(codes))):
            names[code] = (topic, sub)
    for x in data["savollar"]:
        x["where"] = names.get(x.get("lesson_code"))
        x["key_text"] = answer_text(x, x.get("answer"))
        for s in x["yechimlar"]:
            s["answer_text"] = answer_text(x, s.get("answer"))
            s["agree"] = x.get("answer") is not None and s.get("answer") == x.get("answer")
    if data.get("keyingi"):
        data["keyingi"] = ",".join(str(v) for v in data["keyingi"])
    return data


def answer_text(q: dict, ans) -> str | None:
    if not isinstance(ans, dict):
        return None
    if "keys" in ans:
        return ", ".join(LETTERS[k] for k in ans["keys"] if isinstance(k, int) and 0 <= k < len(LETTERS))
    return str(ans.get("value") or "") or None


def decide(qid: int, actor_id: int, form) -> dict:
    """Forma → AI xizmatiga qaror. ValueError — forma xato (maydon nomi bilan)."""
    status = form.get("holat")
    if status not in ("tasdiqlandi", "rad"):
        raise ValueError("holat")
    body = {"holat": status, "ekspert": actor_id, "izoh": (form.get("izoh") or "").strip()[:1000] or None}
    if status == "tasdiqlandi":
        keys = form.getlist("kalit")
        if keys:
            try:
                body["kalit"] = {"keys": sorted({int(k) for k in keys})}
            except ValueError:
                raise ValueError("kalit") from None
        elif (form.get("kalit_qiymat") or "").strip():
            body["kalit"] = {"value": form["kalit_qiymat"].strip()[:300]}
        if form.get("usul") == "1":
            name, text = (form.get("usul_nom") or "").strip(), (form.get("usul_matn") or "").strip()
            if not name or not text:
                raise ValueError("usul")
            body["usul"] = {"nom": name[:200], "matn": text[:6000]}
    try:
        out = _post(f"/v1/yechimlar/{int(qid)}", body)
    except Unavailable as e:
        if e.args and e.args[0] == "error":
            raise ValueError("kalit") from None              # 400: kalit, dars yoki usul noto'g'ri
        raise
    _methods_cache.clear()
    return out


def image(digest: str) -> tuple[bytes, str] | None:
    """Savol rasmi (faqat 64 belgili xesh) — ekspertga proksi orqali; None — topilmadi yoki xizmat ishlamayapti."""
    if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        return None
    url, key = current_app.config.get("AI_SERVICE_URL"), current_app.config.get("AI_SERVICE_KEY")
    if not url or not key:
        return None
    req = urllib.request.Request(url.rstrip("/") + f"/v1/rasm/{digest}", headers={"X-Api-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            mime = r.headers.get_content_type()
            return (r.read(), mime) if mime in ("image/png", "image/jpeg") else None
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def methods(codes: list[str]) -> dict[str, list[dict]]:
    """{dars kodi: [{id, nom, bloklar}]} — keshlangan; AI xizmati ishlamasa — bo'sh (dars sahifasi buzilmaydi)."""
    codes = sorted({c for c in codes if c})
    if not codes:
        return {}
    key, now = ",".join(codes), time.monotonic()
    hit = _methods_cache.get(key)
    if hit and now - hit[0] < METHODS_TTL:
        return hit[1]
    try:
        got = _post("/v1/usullar?darslar=" + key, None, timeout=3).get("usullar") or {}
    except Unavailable:
        got = {}
    if len(_methods_cache) > 500:
        _methods_cache.clear()
    _methods_cache[key] = (now, got)
    return got


def delete_method(mid: int) -> bool:
    out = _post(f"/v1/usullar/{int(mid)}/ochirish", {})
    _methods_cache.clear()
    return bool(out.get("ochirildi"))

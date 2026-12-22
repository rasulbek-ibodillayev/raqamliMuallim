"""Dars videosi (20.12): ekspert darsga YouTube havolasini bog'laydi, o'quvchi testdan o'tolmasa video sahifada ochiladi.

Havola istalgan YouTube ko'rinishida qabul qilinadi (watch?v=, youtu.be/, /embed/, /shorts/, /live/), bazada
`https://www.youtube.com/watch?v=<id>` shaklida saqlanadi. Sahifaga cookie'siz domen (youtube-nocookie.com) bilan
qo'yiladi; CSP frame-src faqat shu domenga ruxsat beradi (security.py).
"""
import re
from urllib.parse import parse_qs, urlparse

_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "youtu.be", "www.youtu.be",
          "youtube-nocookie.com", "www.youtube-nocookie.com"}


def youtube_id(url: str | None) -> str | None:
    """YouTube video id'si yoki None (havola YouTube'niki emas yoki noto'g'ri)."""
    if not url or not isinstance(url, str):
        return None
    raw = url.strip()
    if _ID.match(raw):
        return raw
    if "://" not in raw:
        raw = "https://" + raw
    try:
        u = urlparse(raw)
    except ValueError:
        return None
    host = (u.hostname or "").lower()
    if host not in _HOSTS:
        return None
    parts = [p for p in u.path.split("/") if p]
    if host.endswith("youtu.be"):
        vid = parts[0] if parts else None
    elif parts[:1] == ["watch"]:
        vid = (parse_qs(u.query).get("v") or [None])[0]
    elif len(parts) >= 2 and parts[0] in ("embed", "shorts", "live", "v"):
        vid = parts[1]
    else:
        vid = None
    return vid if vid and _ID.match(vid) else None


def normalize(url: str | None) -> str | None:
    vid = youtube_id(url)
    return f"https://www.youtube.com/watch?v={vid}" if vid else None


def embed(url: str | None, origin: str = "") -> str | None:
    """iframe manzili: JS API (video tugaganini bilish uchun), tavsiya etilgan videolar faqat shu kanaldan."""
    vid = youtube_id(url)
    if not vid:
        return None
    tail = f"&origin={origin.rstrip('/')}" if origin else ""
    return f"https://www.youtube-nocookie.com/embed/{vid}?enablejsapi=1&rel=0&modestbranding=1&playsinline=1{tail}"

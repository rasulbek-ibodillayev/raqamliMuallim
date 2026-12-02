"""Indekslashdagi model chaqiruvlari: zanjir (router) orqali, natija keshda abadiy — qayta ishga tushirish token sarflamaydi.

Fondagi ish saytning AI limitini yeb qo'ymasin: kesh bo'lmagan chaqiruvlar daqiqasiga MAX_RPM tagacha.
Hamma bo'g'in band bo'lsa kutiladi va qayta uriniladi (buyruq uzoq ishlaydi, foydalanuvchi kutmaydi).
"""
import base64
import json
import logging
import time
from pathlib import Path

from .. import router
from ..config import Config

log = logging.getLogger("ai_service.ingest")
PROMPTS = Path(__file__).resolve().parent.parent / "prompts"
MAX_RPM = 15
MAX_WAIT = 900            # bitta sahifa uchun jami kutish, s; oshsa sahifa o'tkazib yuboriladi
RENDER_DPI = 130


def prompt(name: str) -> tuple[str, str]:
    """(matn, versiya) — fayl nomi `<nom>_v<N>.md`, eng yuqori versiya olinadi."""
    files = sorted(PROMPTS.glob(f"{name}_v*.md"), key=lambda p: int(p.stem.rsplit("_v", 1)[1]))
    path = files[-1]
    return path.read_text(encoding="utf-8"), path.stem


class Caller:
    def __init__(self, conn, cfg: Config, sleep=time.sleep, clock=time.monotonic, max_rpm: int = MAX_RPM):
        self.conn, self.cfg, self.sleep, self.clock = conn, cfg, sleep, clock
        self.interval = 60.0 / max_rpm if max_rpm else 0
        self.last = -1e9
        self.calls = self.cached = 0

    def json(self, name: str, content, *, profile: str, required: tuple[str, ...], max_tokens: int = 4096,
             max_wait: float = MAX_WAIT) -> dict:
        """content — matn yoki OpenAI formatidagi qismlar ro'yxati (rasm bilan).

        Hamma bo'g'in rad etsa (masalan RECITATION filtri) yoki jami kutish max_wait dan oshsa — router.Unavailable:
        sahifa o'tkazib yuboriladi va keyingi ishga tushirishda qayta uriniladi; navbat bitta sahifada qotmaydi.
        """
        system, version = prompt(name)
        req = router.Request(profile=profile, kind=f"ingest:{name}", json_mode=True, required_keys=required,
                             prompt_version=version, cache_ttl_days=None, max_tokens=max_tokens, temperature=0,
                             messages=[{"role": "system", "content": system}, {"role": "user", "content": content}])
        waited = 0.0
        while True:
            wait = self.last + self.interval - self.clock()
            if wait > 0:
                self.sleep(wait)
            try:
                out = router.complete(self.conn, self.cfg, req, sleep=self.sleep, clock=self.clock)
            except router.Busy as e:
                if waited + e.retry_after > max_wait:
                    raise router.Unavailable(f"{max_wait:.0f} s ichida bo'sh model topilmadi") from None
                log.info("band, %s s kutiladi", e.retry_after)
                self.sleep(e.retry_after)
                waited += e.retry_after
                continue
            if out["cached"]:
                self.cached += 1
            else:
                self.calls += 1
                self.last = self.clock()
            data = json.loads(out["text"])
            data["_target"] = out["target"]
            return data


def image_part(data: bytes, mime: str = "image/jpeg") -> dict:
    return {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{base64.b64encode(data).decode()}"}}


def render_page(path: Path, number: int, dpi: int = RENDER_DPI, color: bool = False) -> bytes:
    """PDF sahifasi → JPEG. Darslik — kulrang (hajm tejash); test sahifasi — rangli: to'g'ri javob rang bilan belgilangan bo'ladi."""
    import pymupdf
    with pymupdf.open(path) as doc:
        pix = doc[number - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB if color else pymupdf.csGRAY)
        return pix.tobytes("jpeg", jpg_quality=75)

"""Dars matni kontenti (20.12): app/content/dars_matn/<mavzu>.json → «Dars matni» bloklari (darsning boshida).

Fayl: {"mavzu": "1.1", "darslar": [{"kod": "1.1.01", "bloklar": [{"kind": "text", "data": {...}}, ...]}]}.
Fayldan kelgan bloklar data.manba = "dars_matn" belgisi bilan saqlanadi. Qayta yuklash: darsning shu belgili bloklari
almashtiriladi, boshqa bloklar (turlar nazariyasidan aylantirilgan, ekspert qo'shgan) ulardan keyin qoladi. Yangi matn
turlar nazariyasining matnini o'z ichiga oladi, shuning uchun aylantirilgan matn/eslatma bloklari (data.tur, tahrirlanmagan)
yashiriladi (is_active = False, o'chirilmaydi); jadval, sxema va kod muhiti qoladi. Ekspert
belgili blokni tahrirlagan (version > 1) yoki materiallarni o'zgartirgan (data.part) bo'lsa — o'sha dars o'tkazib yuboriladi, ekspert ishi bosib ketilmaydi.
Fayllar scripts/dars_matn_<mavzu>.py dan yoziladi (sxema SVG si o'sha yerda chiziladi).
"""
import json
from pathlib import Path

from sqlalchemy import select

from ..extensions import db
from ..models import AuditLog, ContentBlock, Subtopic
from .content_import import _hash

DIR = Path(__file__).resolve().parent.parent / "content" / "dars_matn"
MARK = "manba"
KINDS = ("text", "callout", "table", "mermaid", "code", "sandbox", "formula")
SANDBOX_LANGS = ("js", "python", "sql", "html")
BODY_MAX, BLOCKS_MAX = 6000, 25


class LessonTextError(Exception):
    def __init__(self, errors: list[str]):
        super().__init__("; ".join(errors[:5]))
        self.errors = errors


def read(code: str) -> dict:
    return json.loads((DIR / f"{code}.json").read_text(encoding="utf-8"))


def _block_errors(where: str, b) -> list[str]:
    if not isinstance(b, dict) or b.get("kind") not in KINDS or not isinstance(b.get("data"), dict):
        return [f"{where}: blok turi noto'g'ri ({b.get('kind') if isinstance(b, dict) else b!r})"]
    k, d = b["kind"], b["data"]
    if k in ("text", "callout"):
        body = d.get("body")
        if not isinstance(body, str) or not body.strip():
            return [f"{where}: matn bo'sh"]
        if len(body) > BODY_MAX:
            return [f"{where}: matn juda uzun ({len(body)} belgi)"]
    elif k == "table":
        rows = d.get("rows")
        if not isinstance(rows, list) or not rows or not all(isinstance(r, list) and r for r in rows):
            return [f"{where}: jadval qatorlari yo'q"]
        width = len(d["head"]) if isinstance(d.get("head"), list) else len(rows[0])
        if any(len(r) != width for r in rows):
            return [f"{where}: jadval ustunlari soni bir xil emas"]
    elif k == "mermaid":
        if not (d.get("code") or "").strip() or not (d.get("svg") or "").lstrip().startswith("<svg"):
            return [f"{where}: sxema matni yoki SVG yo'q (skriptda chizilmagan)"]
        if not (d.get("alt") or d.get("title")):
            return [f"{where}: sxemaga tavsif (alt) yozing"]
    elif k in ("code", "sandbox"):
        if not (d.get("code") or "").strip():
            return [f"{where}: kod bo'sh"]
        if k == "sandbox" and d.get("lang") not in SANDBOX_LANGS:
            return [f"{where}: kod muhiti tili noto'g'ri"]
    elif k == "formula" and not (d.get("tex") or "").strip():
        return [f"{where}: formula bo'sh"]
    return []


def validate(doc: dict) -> list[str]:
    errors = []
    lessons = doc.get("darslar") if isinstance(doc, dict) else None
    if not isinstance(lessons, list) or not lessons:
        return ["darslar ro'yxati yo'q"]
    codes = set(db.session.scalars(select(Subtopic.code)))
    seen = set()
    for i, lesson in enumerate(lessons, 1):
        code = lesson.get("kod") if isinstance(lesson, dict) else None
        if code not in codes:
            errors.append(f"{i}-dars: «{code}» katalogda yo'q")
            continue
        if code in seen:
            errors.append(f"{code}: ikki marta berilgan")
        seen.add(code)
        blocks = lesson.get("bloklar")
        if not isinstance(blocks, list) or not blocks:
            errors.append(f"{code}: bloklar yo'q")
            continue
        if len(blocks) > BLOCKS_MAX:
            errors.append(f"{code}: bloklar juda ko'p ({len(blocks)})")
        for j, b in enumerate(blocks, 1):
            errors += _block_errors(f"{code}/{j}", b)
    return errors


def load(doc: dict) -> dict:
    """Faylni bazaga yozadi (commit qilmaydi). Natija: {"darslar", "bloklar", "otkazildi": [kodlar]}."""
    errors = validate(doc)
    if errors:
        raise LessonTextError(errors)
    out = {"darslar": 0, "bloklar": 0, "otkazildi": []}
    for lesson in doc["darslar"]:
        sub = db.session.scalar(select(Subtopic).where(Subtopic.code == lesson["kod"]))
        rows = db.session.scalars(select(ContentBlock).where(ContentBlock.subtopic_id == sub.id)
                                  .order_by(ContentBlock.position, ContentBlock.id)).all()
        mine = [b for b in rows if (b.data or {}).get(MARK) == "dars_matn"]
        # ekspert tahrirlagan yoki materiallarini o'zgartirgan (data.part, 22.12) — tegilmaydi
        if any(b.version > 1 for b in mine) or any("part" in (b.data or {}) for b in rows):
            out["otkazildi"].append(sub.code)
            continue
        for b in mine:
            db.session.delete(b)
        rest = [b for b in rows if b not in mine]
        new = lesson["bloklar"]
        for k, b in enumerate(new):
            data = {**b["data"], MARK: "dars_matn"}
            db.session.add(ContentBlock(subtopic_id=sub.id, kind=b["kind"], position=k, data=data,
                                        content_hash=_hash(b["kind"], data)))
        for b in rest:
            if (b.data or {}).get("tur") and b.kind in ("text", "callout") and b.version == 1:
                b.is_active = False                         # takror nazariya matni — yashiriladi
        for k, b in enumerate(rest, len(new)):              # turlar nazariyasi va ekspert bloklari — keyin
            b.position = k
        out["darslar"] += 1
        out["bloklar"] += len(new)
    db.session.add(AuditLog(actor_id=None, action="lesson_text_load", entity="content_blocks", entity_id=str(doc.get("mavzu", "-")),
                            data={"darslar": out["darslar"], "bloklar": out["bloklar"], "otkazildi": out["otkazildi"]}))
    return out

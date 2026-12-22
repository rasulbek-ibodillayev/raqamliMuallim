"""Javob yoziladigan savollar (Tuzatish 02.12): taxmin bilan variant belgilash o'zlashtirish foizini oshirmasin.

O'quv testlarida (attestatsiya testidan tashqari hammasi) bitta javobli savol, to'g'ri javobi qisqa bo'lsa — butun son yoki
3 belgigacha matn (masalan, «CB», «Kb») — variantlarsiz beriladi: o'quvchi javobni o'zi yozadi. Bankdagi savol o'zgarmaydi: urinishga
(settings_snapshot.typed) bog'liq holda nusxasi ochiq savolga aylantiriladi (attempts._snapshots), shuning uchun
pleyer, baholash, natija va oflayn paket odatdagi ochiq savol kabi ishlaydi. Oldin boshlangan testlar o'zgarmaydi.

Ekspert savol bo'yicha boshqaradi: data.typed — True (yoziladi, agar javob shakli fits() ga mos bo'lsa) / False (hech qachon) / yo'q (avto);
data.typed_accept — qo'shimcha to'g'ri yozilishlar (masalan, «DNS» va «Domain Name System»).

Ochiq javob shakli (foydalanuvchi qoidasi, 22.12) — fits(): butun son (uzunligidan qat'i nazar) yoki 3 belgigacha matn.
Kasr (haqiqiy) son javobli savol doim yopiq: vergul/nuqta, yaxlitlash bahsli. Hamma manba (ekspert, Excel, AI, dars fayllari)
uchun content_import.check_question da tekshiriladi.

Avto qoida aylantirmaydi: ikki variantli (ha/yo'q — yozish taxminni kamaytirmaydi), variantlarga tayanadigan savollar («quyidagilardan qaysi», «qaysi biri» — javob ochiq
bo'lib qoladi), «barcha javoblar to'g'ri» kabi javoblar, rasmli (option_view) variantlar.

Bankdagi qisqa javobli yopiq savollar ham ochiqqa o'tkazilgan (22.12, to_open): eski variantlari data.variants da qoladi,
chunki haqiqiy attestatsiya to'liq variantli — attestatsiya testi shu savolni variantlari bilan beradi (closed).
"""
import re

from sqlalchemy import and_, or_

from ..models import Question
from .scoring import norm_text

MAX_LEN = 3                 # 06.12: matnli javob 3 belgidan uzun bo'lsa — yopiq test (yozilishi, sinonimlar bahsli)
_NUMBER = re.compile(r"^\s*[-+]?\d+([.,]\d+)?\s*[₀-₉]*\s*$")
_INT = re.compile(r"^\s*[-+−–]?(\d+|\d{1,3}( \d{3})+)\s*[₀-₉]*\s*$")                                  # butun son: 45, −7, 1111000₂
_REAL = re.compile(r"^\s*[-+−–]?(\d+[.,/]\d+|[.,]\d+)\s*[₀-₉]*\s*$")             # kasr son: 2,5; 0.75; 1/2; 101,11₂
# Variantlarga ishora: «quyidagilardan qaysi biri…» (javob ochiq bo'lib qoladi). «Quyidagi kod…» — kodga ishora, aylantiriladi
_REFERS = re.compile(r"quyidagilar|qaysi biri|qaysilari|variant|ro[‘'ʻ`]?yxatdan(?!\s+o[‘'ʻ`]?t)|javoblardan|keltirilganlar", re.I)
_BASE = re.compile(r"[₀-₉]+$")            # 1111000₂, 707₁₀: asosi har xil variantlar — bir sonning bir nechta to'g'ri yozuvi bor
_META = re.compile(r"barcha|hammasi|hech biri|hech qaysi|javob|to[‘'ʻ`]?g[‘'ʻ`]?ri|ikkalasi|yuqoridagi|^[a-d]\s*(va|,)", re.I)


def problem(value: str) -> str | None:
    """Ochiq savol javobi shakli qoidaga mos kelmasa — sababi (xato matni), mos bo'lsa None."""
    if _INT.match(value):
        return None
    if _REAL.match(value):
        return "javobi kasr son — yopiq (variantli) savol bo'lsin"
    if len(value.strip()) > MAX_LEN:
        return "matnli javob 3 belgidan uzun — yopiq (variantli) savol bo'lsin"
    return None


def fits(value: str) -> bool:
    return problem(value) is None


def _right(snap: dict) -> str | None:
    data, keys = snap.get("data") or {}, (snap.get("answer") or {}).get("keys") or []
    opts = data.get("options") or []
    if len(keys) != 1 or not isinstance(keys[0], int) or not 0 <= keys[0] < len(opts):
        return None
    right = opts[keys[0]]
    return right.strip() if isinstance(right, str) and right.strip() else None


def applies(snap: dict) -> bool:
    """Shu bitta javobli savol javob yoziladigan qilib beriladimi."""
    if snap.get("type") != "single":
        return False
    data = snap.get("data") or {}
    right = _right(snap)
    if right is None or data.get("typed") is False or not fits(right):
        return False
    if data.get("typed") is True:
        return True
    if data.get("option_view") or "\n" in right or len(data.get("options") or []) <= 2 or _REFERS.search(snap.get("text") or ""):
        return False
    if len({m[0] for o in data["options"] if (m := _BASE.search(str(o).strip()))}) > 1:
        return False
    return bool(_INT.match(right)) or not _META.search(right)


def to_open(snap: dict) -> dict:
    """Bankdagi savolni butunlay ochiqqa o'tkazish: variantlari attestatsiya testi uchun data.variants da qoladi."""
    out = convert(snap)
    if out["type"] != "open":
        return snap
    data = {k: v for k, v in out["data"].items() if k not in ("typed", "typed_from")}
    hint = "Faqat sonni kiriting" if _NUMBER.match(out["answer"]["value"]) else "Javobni yozing"
    answer = {k: v for k, v in out["answer"].items() if v}
    return {**out, "data": {"hint": hint, **data, "variants": snap["data"]["options"]}, "answer": answer}


def closed(snap: dict) -> dict:
    """Ochiq savol nusxasi → variantli (attestatsiya testi). Variantlari yo'q yoki javobi ular orasida bo'lmasa — o'zi."""
    data = snap.get("data") or {}
    opts = data.get("variants") or []
    if snap.get("type") != "open" or not opts:
        return snap
    right = norm_text((snap.get("answer") or {}).get("value", ""))
    keys = [i for i, o in enumerate(opts) if isinstance(o, str) and norm_text(o) == right]
    if len(keys) != 1:
        return snap
    data = {k: v for k, v in data.items() if k not in ("variants", "hint")}
    return {**snap, "type": "single", "data": {**data, "options": opts}, "answer": {"keys": keys}}


def of_types(types):
    """Savol turi sharti (attestatsiya testi): bitta javobli so'ralsa, variantlari saqlangan ochiq savol ham kiradi."""
    cond = Question.type.in_(types)
    return or_(cond, and_(Question.type == "open", Question.data.has_key("variants"))) if "single" in types and "open" not in types else cond


def convert(snap: dict) -> dict:
    """Bitta javobli savol nusxasi → ochiq savol nusxasi (variantlarsiz, to'g'ri javob — to'g'ri variant matni)."""
    if not applies(snap):
        return snap
    data = {k: v for k, v in (snap.get("data") or {}).items() if k not in ("options", "typed_accept", "notes")}
    accept = [x for x in (snap.get("data") or {}).get("typed_accept") or [] if isinstance(x, str) and x.strip()]
    return {**snap, "type": "open", "data": {**data, "typed_from": "single"}, "answer": {"value": _right(snap), "accept": accept}}

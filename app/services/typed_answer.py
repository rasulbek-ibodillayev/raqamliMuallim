"""Javob yoziladigan savollar (Tuzatish 02.12): taxmin bilan variant belgilash o'zlashtirish foizini oshirmasin.

O'quv testlarida (attestatsiya testidan tashqari hammasi) bitta javobli savol, to'g'ri javobi qisqa bo'lsa — son yoki
3 belgigacha matn (masalan, «CB», «Kb») — variantlarsiz beriladi: o'quvchi javobni o'zi yozadi. Bankdagi savol o'zgarmaydi: urinishga
(settings_snapshot.typed) bog'liq holda nusxasi ochiq savolga aylantiriladi (attempts._snapshots), shuning uchun
pleyer, baholash, natija va oflayn paket odatdagi ochiq savol kabi ishlaydi. Oldin boshlangan testlar o'zgarmaydi.

Ekspert savol bo'yicha boshqaradi: data.typed — True (har doim yoziladi) / False (hech qachon) / yo'q (avto);
data.typed_accept — qo'shimcha to'g'ri yozilishlar (masalan, «DNS» va «Domain Name System»).

Avto qoida aylantirmaydi: ikki variantli (ha/yo'q — yozish taxminni kamaytirmaydi), variantlarga tayanadigan savollar («quyidagilardan qaysi», «qaysi biri» — javob ochiq
bo'lib qoladi), «barcha javoblar to'g'ri» kabi javoblar, rasmli (option_view) variantlar.
"""
import re

MAX_LEN = 3                 # 06.12: matnli javob 3 belgidan uzun bo'lsa — yopiq test (yozilishi, sinonimlar bahsli)
_NUMBER = re.compile(r"^\s*[-+]?\d+([.,]\d+)?\s*[₀-₉]*\s*$")
# Variantlarga ishora: «quyidagilardan qaysi biri…» (javob ochiq bo'lib qoladi). «Quyidagi kod…» — kodga ishora, aylantiriladi
_REFERS = re.compile(r"quyidagilar|qaysi biri|qaysilari|variant|ro[‘'ʻ`]?yxatdan|javoblardan|keltirilganlar", re.I)
_META = re.compile(r"barcha|hammasi|hech biri|hech qaysi|javob|to[‘'ʻ`]?g[‘'ʻ`]?ri|ikkalasi|yuqoridagi|^[a-d]\s*(va|,)", re.I)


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
    if right is None or data.get("typed") is False:
        return False
    if data.get("typed") is True:
        return True
    if data.get("option_view") or "\n" in right or len(data.get("options") or []) <= 2 or _REFERS.search(snap.get("text") or ""):
        return False
    if _NUMBER.match(right):
        return True
    return len(right) <= MAX_LEN and not _META.search(right)


def convert(snap: dict) -> dict:
    """Bitta javobli savol nusxasi → ochiq savol nusxasi (variantlarsiz, to'g'ri javob — to'g'ri variant matni)."""
    if not applies(snap):
        return snap
    data = {k: v for k, v in (snap.get("data") or {}).items() if k not in ("options", "typed_accept", "notes")}
    accept = [x for x in (snap.get("data") or {}).get("typed_accept") or [] if isinstance(x, str) and x.strip()]
    return {**snap, "type": "open", "data": {**data, "typed_from": "single"}, "answer": {"value": _right(snap), "accept": accept}}

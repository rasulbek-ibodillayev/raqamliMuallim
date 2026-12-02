"""Attestatsiya sessiyasi sanasi (yil-oy) fayl nomidan; aniqlab bo'lmaganini manbalar/sessiyalar.json da qo'lda yoziladi.

Fayllar qayta nomlanmaydi: sana alohida faylda (fayl nomi → {"sessiya": "YYYY-MM", "tur": ...}).
"""
import json
import re
from pathlib import Path

SEASONS = {"kuz": 10, "kuzgi": 10, "bahor": 4, "bahorgi": 4, "qish": 1, "qishki": 1, "yoz": 7, "yozgi": 7}

_DMY = re.compile(r"(?<!\d)(\d{2})[.\-_ ]?(\d{2})[.\-_ ]?(20\d{2})(?!\d)")
_YMD = re.compile(r"(?<!\d)(20\d{2})[.\-_](\d{2})(?:[.\-_](\d{2}))?(?!\d)")
_YEAR = re.compile(r"(?<!\d)(20\d{2})(?!\d)")


def guess(name: str) -> dict:
    """{"sessiya": "2024-05" | "2022" | None, "tur": attestatsiya | repetitsiya | demo, "aniq": bool}."""
    low = name.lower()
    kind = "repetitsiya" if "repetits" in low else "demo" if "demo" in low else "attestatsiya"
    m = _YMD.search(name)
    if m and 1 <= int(m.group(2)) <= 12:
        return {"sessiya": f"{m.group(1)}-{m.group(2)}", "tur": kind, "aniq": True}
    m = _DMY.search(name)
    if m and 1 <= int(m.group(2)) <= 12 and 1 <= int(m.group(1)) <= 31:
        return {"sessiya": f"{m.group(3)}-{m.group(2)}", "tur": kind, "aniq": True}
    year = _YEAR.search(name)
    season = next((v for k, v in SEASONS.items() if re.search(rf"(?<![a-z]){k}(?![a-z])", low)), None)
    if year and season:
        return {"sessiya": f"{year.group(1)}-{season:02d}", "tur": kind, "aniq": True}
    return {"sessiya": year.group(1) if year else None, "tur": kind, "aniq": False}


def load(folder: Path) -> dict[str, dict]:
    """Qo'lda yozilgani ustun; yo'q fayllar uchun taxmin."""
    path = folder / "sessiyalar.json"
    manual = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    out = {}
    for f in sorted(p for p in folder.iterdir() if p.is_file() and p.name != "sessiyalar.json"):
        out[f.name] = {**guess(f.name), **manual.get(f.name, {})}
    return out


def write_draft(folder: Path) -> Path:
    """Taxminlar bilan qoralama (mavjud qo'lda yozilganlar saqlanadi)."""
    path = folder / "sessiyalar.json"
    path.write_text(json.dumps(load(folder), ensure_ascii=False, indent=2), encoding="utf-8")
    return path

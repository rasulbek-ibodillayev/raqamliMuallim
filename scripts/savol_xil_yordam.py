"""Dars testida savol xillari (20.12): har darsga moslashtirish va ko'p javobli savollar.

scripts/savol_xil_<mavzu>.py → app/content/oqim/<mavzu>.json dagi turlarning «savollar» ro'yxati oxiriga qo'shadi
(matni bir xil savol qayta qo'shilmaydi; mavjud savollar tartibi va sig'i o'zgarmaydi). Keyin:
    FLASK_RUN_FROM_CLI=true .venv/Scripts/flask oqim-yuklash <mavzu>

Yozish qoidalari: moslashtirishda 3–4 juftlik, o'ng tomondagi javoblar qisqa va bir-biriga o'xshash emas (bittasi
ikkita chap bandga mos kelmasin); ko'p javobli savolda 4–5 variant, 2–3 tasi to'g'ri, matnda «barcha to'g'ri javoblarni
belgilang» bo'lsin. Savollar Claude tomonidan yozilgan (source=ai), mavzuni foydalanuvchi tekshirib tasdiqlaydi.
"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "app" / "content" / "oqim"


SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
DIGITS = "0123456789ABCDEFGHIJ"


def asos(n: int, b: int, belgi: bool = True) -> str:
    """n ni b asosda yozadi; belgi — pastki indeks bilan (1011₂)."""
    s = "0" if n == 0 else ""
    m = abs(n)
    while m:
        s, m = DIGITS[m % b] + s, m // b
    s = ("−" if n < 0 else "") + s
    return s + str(b).translate(SUB) if belgi else s


def KX(tur, text, items, qadamlar, difficulty="medium"):
    """Ko'p javobli, javoblari hisoblanadigan: items = [(variant matni, to'g'rimi), ...] — 2 dan kam yoki hammasi to'g'ri bo'lmasin."""
    keys = [i for i, (_t, ok) in enumerate(items) if ok]
    assert 2 <= len(keys) < len(items), f"{text}: to'g'ri variantlar {len(keys)} / {len(items)}"
    return K(tur, text, [t for t, _ok in items], keys, qadamlar, difficulty)


def M(tur, text, pairs, qadamlar, difficulty="medium"):
    """Moslashtirish: pairs = [(chap, o'ng), ...]; o'ng ustun savol matniga qarab barqaror aralashtiriladi."""
    assert 2 <= len(pairs) <= 6 and len({r for _l, r in pairs}) == len(pairs), f"juftliklar: {text}"
    right = [r for _l, r in pairs]
    random.Random(text).shuffle(right)
    if right == [r for _l, r in pairs]:                       # aralashmagan bo'lsa — bir qadam suriladi
        right = right[1:] + right[:1]
    return tur, {"type": "matching", "difficulty": difficulty, "text": text,
                 "data": {"left": [l for l, _r in pairs], "right": right},
                 "answer": {"pairs": [right.index(r) for _l, r in pairs]}, "qadamlar": list(qadamlar)}


def K(tur, text, options, keys, qadamlar, difficulty="medium"):
    """Ko'p javobli: keys — to'g'ri variantlar indekslari (kamida 2 ta)."""
    assert len(keys) >= 2 and len(set(keys)) == len(keys) and all(0 <= k < len(options) for k in keys), text
    return tur, {"type": "multiple", "difficulty": difficulty, "text": text, "data": {"options": list(options)},
                 "answer": {"keys": sorted(keys)}, "qadamlar": list(qadamlar)}


def add(topic: str, qs: dict) -> None:
    """qs = {"<dars kodi>": [M(...), K(...)]}: tur — dars turlari ichidagi indeks (0 dan)."""
    path = DIR / f"{topic}.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    lessons = {l["kod"]: l for l in doc["darslar"]}
    added = 0
    for code, items in qs.items():
        assert code in lessons, f"{topic}: {code} darsi yo'q"
        types = lessons[code]["turlar"]
        for tur, q in items:
            assert 0 <= tur < len(types), f"{code}: tur {tur}"
            same = [(t, k) for t in types for k, x in enumerate(t["savollar"]) if x["text"] == q["text"]]
            if not same:
                types[tur]["savollar"].append(q)
                added += 1
            elif same[0][0]["savollar"][same[0][1]]["type"] == q["type"]:   # shu skript yozgan — tuzatilgan bo'lsa yangilanadi
                same[0][0]["savollar"][same[0][1]] = q
    missing = [c for c in lessons if c not in qs]
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{topic}: {added} ta savol qo'shildi" + (f"; xilsiz qolgan darslar: {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    sys.exit("savol_xil_<mavzu>.py skriptlarini ishga tushiring")

"""O'zbekcha matnni normallashtirish (2a, 5-g'oya): manba, savol va so'rovga bir xil qo'llanadi.

clean(text) — ko'rsatish uchun: apostroflar, kirill-lotin aralashmasi, bo'g'in ko'chirish, bo'shliqlar. Tuzatishlar ro'yxati qaytadi.
fold(text)  — qidiruv va takrorni aniqlash uchun: kichik harf, bitta apostrof, mantiqiy belgilar so'z bilan.
"""
import re
import unicodedata

# o‘ g‘ (U+2018) va tutuq belgisi ’ (U+2019) — saytdagi matnlar bilan bir xil
_APOS = "'`´ʻʼ‘’′ʹ"
_OG = re.compile(rf"([oOgG])[{_APOS}]")
_TUTUQ = re.compile(rf"(?<=[A-Za-z])[{_APOS}](?=[A-Za-z])")

# Lotin so'z ichida ko'rinishi bir xil kirill harflar (OCR va nusxa ko'chirishdan) va aksincha
_LOOK_CYR2LAT = str.maketrans("АВЕКМНОРСТХаеорсухіІ", "ABEKMHOPCTXaeopcyxiI")
_LOOK_LAT2CYR = str.maketrans("ABEKMHOPCTXaeopcyx", "АВЕКМНОРСТХаеорсух")
_WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
_CYR = re.compile(r"[Ѐ-ӿ]")
_LAT = re.compile(r"[A-Za-z]")
_UZ_CYR = re.compile(r"[ўқғҳЎҚҒҲ]")
_RU_ONLY = re.compile(r"[ыщэЫЩЭ]|(?<![^\W\d_])(?:что|как|это|такое|какой|какая|какие|называется|является|для|или|если|при|чем|нет)(?![^\W\d_])",
                      re.IGNORECASE)

# O'zbek kirill → lotin (1995 alifbosi). Ruscha matn o'girilmaydi (belgi qo'yiladi).
_TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "j", "з": "z", "и": "i", "й": "y",
    "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
    "х": "x", "ц": "s", "ч": "ch", "ш": "sh", "ъ": "’", "ь": "", "э": "e", "ю": "yu", "я": "ya", "ў": "o‘", "қ": "q",
    "ғ": "g‘", "ҳ": "h",
}

_HYPHEN = re.compile(r"([a-zo‘g‘]{2,})-\s*\n\s*([a-z]{2,})")
_SPACES = re.compile(r"[ 	   ]+")
_INVISIBLE = re.compile(r"[­​‌‍﻿]")

_LOGIC = {"∧": " va ", "∨": " yoki ", "¬": " emas ", "→": " implikatsiya ", "↔": " ekvivalensiya ", "⊕": " xor "}
# Faqat tinish belgilari tashlanadi: < > = + - * / ^ % kabi belgilar savol ma'nosini o'zgartiradi
_FOLD_DROP = re.compile(r"[.,;:!?\"«»“”„()\[\]{}…]")


def _translit_word(word: str) -> str:
    out = []
    for i, ch in enumerate(word):
        low = ch.lower()
        if low == "е" and (i == 0 or word[i - 1].lower() in "аеёиоуўэюяъь"):
            lat = "ye"                                  # so'z boshida va unlidan keyin «ye»
        else:
            lat = _TRANSLIT.get(low)
        if lat is None:
            out.append(ch)
            continue
        out.append(lat.capitalize() if ch.isupper() and lat else lat)
    return "".join(out)


def is_russian(text: str) -> bool:
    return bool(_RU_ONLY.search(text)) and not _UZ_CYR.search(text)


def _fix_word(word: str) -> str:
    cyr, lat = len(_CYR.findall(word)), len(_LAT.findall(word))
    if cyr and lat:
        return word.translate(_LOOK_CYR2LAT) if lat >= cyr else word.translate(_LOOK_LAT2CYR)
    return word


def clean(text: str) -> tuple[str, list[str]]:
    """Tozalangan matn va qo'llangan tuzatishlar turlari (fixes jurnali uchun)."""
    fixes = []
    t = unicodedata.normalize("NFC", text)
    new = _INVISIBLE.sub("", t)
    if new != t:
        fixes.append("korinmas_belgi")
    t = new
    new = _WORD.sub(lambda m: _fix_word(m.group()), t)
    if new != t:
        fixes.append("aralash_alifbo")
    t = new
    if _CYR.search(t):
        lines = []
        for line in t.split("\n"):
            if _CYR.search(line) and not is_russian(line):
                line = _WORD.sub(lambda m: _translit_word(m.group()) if _CYR.search(m.group()) else m.group(), line)
            lines.append(line)
        new = "\n".join(lines)
        if new != t:
            fixes.append("kirill_lotin")
        t = new
    new = _TUTUQ.sub("’", t)
    new = _OG.sub(lambda m: m.group(1) + "‘", new)
    if new != t:
        fixes.append("apostrof")
    t = new
    new = _HYPHEN.sub(r"\1\2", t)
    if new != t:
        fixes.append("bogin_kochirish")
    t = new
    lines = [_SPACES.sub(" ", line).strip() for line in t.splitlines()]
    t = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    return t, fixes


def fold(text: str) -> str:
    t, _ = clean(text)
    for sym, word in _LOGIC.items():
        t = t.replace(sym, word)
    t = t.lower().replace("‘", "'").replace("’", "'")
    t = _FOLD_DROP.sub(" ", t)
    return _SPACES.sub(" ", t.replace("\n", " ")).strip()


# Reklama va sahifa sarlavhalari: kanal, sayt, telefon havolalari
_ADS = re.compile(r"(t\.me/|telegram|@[a-z0-9_]{4,}|https?://|www\.|kanal(?:ga|imiz)|obuna bo)", re.IGNORECASE)


def strip_noise(pages: list[str]) -> tuple[list[str], int]:
    """Sahifalarning yarmidan ko'pida takrorlanuvchi qatorlar (sarlavha/kolontitul) va reklama qatorlari olib tashlanadi."""
    from collections import Counter
    if not pages:
        return pages, 0
    counts = Counter()
    for p in pages:
        counts.update({line.strip() for line in p.splitlines() if 3 <= len(line.strip()) <= 120})
    repeated = {line for line, n in counts.items() if len(pages) >= 4 and n > len(pages) / 2 and not line.isdigit()}
    removed, out = 0, []
    for p in pages:
        keep = []
        for line in p.splitlines():
            s = line.strip()
            if s in repeated or (_ADS.search(s) and len(s) < 160) or re.fullmatch(r"[-–—]?\s*\d{1,3}\s*[-–—]?", s):
                removed += 1
                continue
            keep.append(line)
        out.append("\n".join(keep))
    return out, removed

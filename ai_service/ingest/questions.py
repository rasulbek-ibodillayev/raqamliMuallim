"""Ajratilgan savollarni tozalash, tekshirish va birlashtirish (talablar-va-yechimlar.md, «Savollardagi nuqsonlar»).

Model savolni faqat ajratadi; tuzatishlarni shu modul deterministik qiladi va har birini `fixes` ga yozadi. Kalit hech
qachon taxmin qilinmaydi: faqat hujjatdagi belgi yoki kalitlar jadvalidan.
"""
import hashlib
import re
from dataclasses import dataclass, field

from . import uz

LETTERS = "ABCDEFGH"
# Kirill belgilar: «Б», «Г» — faqat kirill alifbosi tartibi (А Б В Г); «С» — lotin C ga o'xshash.
# «В», «Д» ikki ma'noli (lotin B ga o'xshash yoki kirill tartibida uchinchi) — kalit olinmaydi, ekspert hal qiladi
_CYR_LETTERS = {"А": "A", "Б": "B", "Г": "D", "С": "C", "Д": None, "В": None}
_LABEL = re.compile(r"^\s*(?:\(?[A-Ha-hАВСДЕ][).:\-]|\(?[1-8]\)|[•●▪-])\s*")
_GLUED = re.compile(r"(?:^|\s)\(?([A-H])\)\s*")            # bir qatorga yopishgan «A) .. B) .. C) ..»
_NUMBER = re.compile(r"^\s*(\d{1,3})\s*[.)]\s*")
# Rasmga havola: «rasmda», «jadvaldagi», «quyidagi sxema». Oddiy «rasm» so'zi (mavzu: rasm hajmi) havola emas
_IMAGE_HINT = re.compile(r"\b(?:(?:rasm|chizma|sxema|shakl|jadval|diagramma|grafik)(?:da|dagi|dan)\b|"
                         r"(?:quyidagi|berilgan|keltirilgan|yuqoridagi)\s+(?:rasm|chizma|sxema|shakl|jadval|diagramma|grafik))",
                         re.IGNORECASE)
# Ochiq javob oldidagi «Javob:» / «J» (kirillcha «Ж» lotinga o'girilgani). «J.» — ism bosh harfi bo'lishi mumkin, olinmaydi
_ANSWER_PREFIX = re.compile(r"^\s*(?:javob\s*[:.\-]?|j\s*[:\-]?)\s+(?=\S)", re.IGNORECASE)
_SOLE_LABEL = re.compile(r"^\s*A\s+(?!(?:va|yoki|and|or|xor|not)\b|[<=>\-+∧∨&^|→↔])(?=\S)", re.IGNORECASE)
_UNREAD = "[o'qilmadi]"
_TRUEFALSE = {"to'g'ri", "noto'g'ri", "ha", "yo'q", "rost", "yolg'on", "true", "false"}


@dataclass
class Item:
    page: int
    number: int | None
    text: str
    options: list[str]
    answer: object                       # "B" | ["A","C"] | "matn" | None
    qtype: str
    has_image: bool
    raw: str
    quality: str = "yaxshi"
    continued: bool = False              # oldingi sahifadagi savolning davomi
    fixes: list[dict] = field(default_factory=list)
    flags: set[str] = field(default_factory=set)


def from_extraction(page: int, data: dict) -> tuple[list[Item], dict[str, object]]:
    items = []
    for q in data.get("savollar") or []:
        if not isinstance(q, dict) or not str(q.get("matn") or "").strip():
            continue
        options = [str(o) for o in (q.get("variantlar") or []) if str(o).strip()]
        number = q.get("raqam")
        try:
            number = int(number) if number is not None else None
        except (TypeError, ValueError):
            number = None
        raw = str(q["matn"]) + ("\n" + "\n".join(options) if options else "")
        item = Item(page, number, str(q["matn"]), options, q.get("togri"), str(q.get("tur") or "single"),
                    bool(q.get("rasm")), raw, str(data.get("sifat") or "yaxshi"), bool(q.get("davomi")))
        items.append(item)
    keys = {str(k).strip(): v for k, v in (data.get("kalitlar") or {}).items()} if isinstance(data.get("kalitlar"), dict) else {}
    return items, keys


def merge_continuations(items: list[Item]) -> list[Item]:
    """Sahifa chegarasida bo'lingan savol: «davomi» belgisi bo'lgan raqamsiz savol oldingisiga qo'shiladi."""
    out: list[Item] = []
    for it in items:
        if out and it.continued and it.number is None:
            prev = out[-1]
            prev.text = f"{prev.text} {it.text}" if not prev.options else prev.text
            prev.options += it.options
            prev.answer = prev.answer or it.answer
            prev.raw += "\n" + it.raw
            prev.fixes.append({"tur": "sahifa_chegarasi", "oldin": "", "keyin": f"{it.page}-sahifadan qo'shildi"})
            continue
        out.append(it)
    return out


def _letter(value) -> str | None:
    s = str(value).strip().strip("()").rstrip(").").upper()
    s = _CYR_LETTERS.get(s, s)
    return s if s and len(s) == 1 and s in LETTERS else None


def _fix(item: Item, kind: str, before: str, after: str) -> str:
    if before != after:
        item.fixes.append({"tur": kind, "oldin": before[:300], "keyin": after[:300]})
    return after


def _clean(item: Item, text: str) -> str:
    cleaned, kinds = uz.clean(text)
    return _fix(item, "+".join(kinds) or "shakl", text, cleaned) if kinds else cleaned


def _strip_emphasis(item: Item) -> int | None:
    """DOCX'dagi **...** belgisi: faqat bitta variantda bo'lsa — kalit nomzodi. Belgilar matndan olib tashlanadi."""
    marked = [i for i, o in enumerate(item.options) if o.strip().startswith("**") or o.strip().endswith("**")]
    item.options = [o.replace("**", "").strip() for o in item.options]
    item.text = item.text.replace("**", "")
    return marked[0] if len(marked) == 1 else None


def normalize(item: Item) -> Item:
    emphasised = _strip_emphasis(item)
    m = _NUMBER.match(item.text)
    if m:
        item.number = item.number or int(m.group(1))
        item.text = item.text[m.end():]
    if not item.options:
        parts = _GLUED.split(item.text)
        letters = parts[1::2]
        if len(letters) >= 3 and "".join(letters) == LETTERS[:len(letters)]:
            item.options = [p.strip() for p in parts[2::2]]
            item.text = _fix(item, "yopishgan_variantlar", item.text, parts[0].strip())
    item.text = _clean(item, item.text)
    item.options = [_clean(item, _fix(item, "variant_belgisi", o, _LABEL.sub("", o, count=1))) for o in item.options]

    # Savol-javob ko'rinishi («TESTLAR KITOBI»): savol ostida faqat to'g'ri javob — bu bitta variantli test emas,
    # javobi ma'lum ochiq savol
    if len(item.options) == 1 and item.qtype in ("single", "multiple") and item.answer in (None, "", "A", ["A"]):
        # Yagona variant «A » belgisi bilan qolgan bo'lishi mumkin («A cho‘ntak kompyuter»); o'zbekchada «A» alohida so'z
        # emas. Mantiqiy o'zgaruvchi «A va B», «A <=> B» — olinmaydi
        item.answer = _fix(item, "variant_belgisi", item.options[0], _SOLE_LABEL.sub("", item.options.pop(), count=1))
        item.fixes.append({"tur": "savol_javob", "oldin": "1 variant", "keyin": "ochiq savol, javob ma'lum"})

    # Savol turi va javob
    if not item.options and item.qtype in ("single", "multiple"):
        item.qtype = "open"
    if isinstance(item.answer, list):
        letters = [x for x in (_letter(a) for a in item.answer) if x]
        item.answer = {"keys": sorted(LETTERS.index(x) for x in letters)} if letters else None
    elif item.answer not in (None, ""):
        letter = _letter(item.answer) if item.options else None
        if letter:
            item.answer = {"keys": [LETTERS.index(letter)]}
        elif not item.options:
            value = uz.clean(str(item.answer))[0]
            item.answer = {"value": _fix(item, "javob_belgisi", value, _ANSWER_PREFIX.sub("", value, count=1))}
        else:
            item.answer = None
    else:
        item.answer = None
    if item.answer is None and emphasised is not None:
        item.answer = {"keys": [emphasised]}
        item.fixes.append({"tur": "kalit_belgidan", "oldin": "", "keyin": LETTERS[emphasised]})
    return item


def drop_leaked_options(items: list[Item]) -> None:
    """Keyingi savol boshi oldingisining oxirgi varianti bo'lib qolgan (OCR/ajratishda chegara siljigan)."""
    for it, nxt in zip(items, items[1:]):
        last = uz.fold(it.options[-1]) if it.options else ""
        if len(last) >= 8 and uz.fold(nxt.text).startswith(last):
            it.fixes.append({"tur": "keyingi_savol_boshi", "oldin": it.options.pop()[:300], "keyin": ""})


def apply_keys(items: list[Item], keys: dict[str, object]) -> None:
    """Fayldagi kalitlar jadvali raqam bo'yicha bog'lanadi; savoldagi belgi bilan farq qilsa — key_conflict."""
    for it in items:
        if it.number is None or str(it.number) not in keys:
            continue
        letter = _letter(keys[str(it.number)])
        if letter is None or LETTERS.index(letter) >= max(1, len(it.options)):
            continue
        table = {"keys": [LETTERS.index(letter)]}
        if it.answer is None:
            it.answer = table
            it.fixes.append({"tur": "kalit_jadvaldan", "oldin": "", "keyin": letter})
        elif it.answer != table:
            it.flags.add("key_conflict")


def check(item: Item) -> Item:
    if item.answer is None:
        item.flags.add("no_key")
    truefalse = len(item.options) == 2 and {uz.fold(o) for o in item.options} <= _TRUEFALSE
    if item.qtype == "single" and len(item.options) != 4 and not truefalse:
        item.flags.add("options_count")
    folded = [uz.fold(o) for o in item.options]
    if len(set(folded)) != len(folded):
        item.flags.add("duplicate_options")
    if item.answer and "keys" in item.answer and any(k >= len(item.options) for k in item.answer["keys"]):
        item.flags.add("key_out_of_range")
        item.answer = None
        item.flags.add("no_key")
    body = item.text + " ".join(item.options)
    if _UNREAD in body or item.quality == "yomon":
        item.flags.add("ocr_suspect")
    if _IMAGE_HINT.search(item.text) and not item.has_image:
        item.flags.add("needs_image")
    if uz.is_russian(body):
        item.flags.add("russian")
    return item


def text_hash(item: Item) -> str:
    """Takrorni aniqlash: variantlar tartibi farq qilsa ham bir xil savol."""
    key = uz.fold(item.text) + "|" + "|".join(sorted(uz.fold(o) for o in item.options))
    return hashlib.sha256(key.encode()).hexdigest()


def process(pages: list[tuple[int, dict]]) -> list[Item]:
    """Bitta faylning barcha sahifalari (tartib bilan) → tayyor savollar."""
    items, keys = [], {}
    for page, data in pages:
        got, k = from_extraction(page, data)
        items += got
        keys.update(k)
    items = [normalize(it) for it in merge_continuations(items)]
    drop_leaked_options(items)
    apply_keys(items, keys)
    return [check(it) for it in items]

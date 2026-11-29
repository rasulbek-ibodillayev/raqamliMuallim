"""Modelga shaxsiy ma'lumot ketmasin (bepul Gemini shartlari, 2-bo'lim).

Sayt ism va kontakt yubormaydi; bu — ikkinchi himoya qatlami, foydalanuvchi o'zi yozib yuborgan holat uchun.
Oddiy raqamlar olib tashlanmaydi: informatika savollarida ikkilik sonlar, IP manzillar, kodlar bor.
"""
import re

_RULES = (
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[email]"),
    # O'zbekiston telefonlari: +998 90 123 45 67, 998901234567, (90) 123-45-67. Prefikssiz ko'rinish faqat ajratgichlar bilan
    # va operator kodi 2–9 dan boshlansa (ikkilik sonlar ketma-ketligi telefon deb olinmasin)
    (re.compile(r"(?<![\d+])(?:\+?998[\s-]?\(?\d{2}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}"
                r"|\(?[2-9]\d\)?[\s-]\d{3}[\s-]\d{2}[\s-]\d{2})(?!\d)"), "[telefon]"),
    # Pasport (AA1234567) va JSHSHIR (14 raqam)
    (re.compile(r"\b[A-Z]{2}\s?\d{7}\b"), "[hujjat]"),
    (re.compile(r"(?<!\d)(?![01]{14}(?!\d))\d{14}(?!\d)"), "[hujjat]"),
)


def scrub(text: str) -> str:
    for pattern, repl in _RULES:
        text = pattern.sub(repl, text)
    return text


def scrub_messages(messages: list[dict]) -> list[dict]:
    """Faqat foydalanuvchi xabarlari tozalanadi; tizim prompti va matn qismlari (vision) ham hisobga olinadi."""
    out = []
    for m in messages:
        if m["role"] != "user":
            out.append(m)
            continue
        content = m["content"]
        if isinstance(content, str):
            content = scrub(content)
        else:
            content = [{**p, "text": scrub(p["text"])} if p.get("type") == "text" else p for p in content]
        out.append({**m, "content": content})
    return out

"""Baholash qoidalari (B1, 2026-11-23 da tasdiqlangan).

- Bitta javobli: to'g'ri — 100, aks holda 0.
- Ko'p javobli: (to'g'ri belgilangan − noto'g'ri belgilangan) ÷ jami to'g'ri; manfiy bo'lsa 0.
- Moslashtirish: har bir to'g'ri juftlik uchun teng ulush.
- Ochiq javob: answer.value yoki answer.accept dan biriga teng bo'lsa 100. Katta-kichik harf, ortiqcha bo'sh joy,
  tutuq belgisining yozilishi (o‘ / o' / oʻ), oxiridagi nuqta, sanoq asosi (1010₂ = 1010) va kasr vergul/nuqtasi
  (2,5 = 2.5) farqlanmaydi; sonlar qiymati bo'yicha solishtiriladi (2.50 = 2.5).
- Urinish foizi — savollar ballining o'rtachasi, butun songacha yaxlitlanadi; qaror shu yaxlitlangan foiz bo'yicha:
  < 70 — fail (qayta o'zlashtiriladi), 70–89 — warn (tavsiya bilan), ≥ 90 — pass.
"""
import re

PASS_MIN, SOLID_MIN = 70, 90


def _half_up(x: float) -> int:
    """Python'ning round() i yarimni juft songa yaxlitlaydi (66.5 → 66); bizga odatdagi yaxlitlash kerak."""
    return int(x + 0.5)


def _indexes(v) -> set[int]:
    return {x for x in v if isinstance(x, int) and not isinstance(x, bool)} if isinstance(v, list) else set()


_NUM = re.compile(r"[-+]?\d+(?:\.\d+)?")


def norm_text(s) -> str:
    s = re.sub(r"\s+", " ", str(s)).strip().casefold()
    s = re.sub("[‘’ʻʼ`']", "'", s)
    s = re.sub(r"(?<=\d)\s*[₀-₉]+$", "", s).rstrip(".").strip()        # 1010₂ → 1010; oxiridagi nuqta
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)                              # 2,5 → 2.5
    if _NUM.fullmatch(s):                                              # 2.50 → 2.5, 007 → 7
        n = float(s)
        s = str(int(n)) if n.is_integer() else repr(n)
    return s


def grade(qtype: str, answer: dict, value) -> int:
    """Bitta javob bali, 0..100. value — pleyer yuborgan javob (indeks, indekslar ro'yxati yoki matn)."""
    if value is None:
        return 0
    if qtype == "single":
        return 100 if not isinstance(value, bool) and value in answer.get("keys", []) else 0
    if qtype == "multiple":
        keys, mine = set(answer.get("keys", [])), _indexes(value)
        if not keys:
            return 0
        return _half_up(100 * max(0, len(mine & keys) - len(mine - keys)) / len(keys))
    if qtype == "matching":
        pairs = answer.get("pairs", [])
        if not pairs or not isinstance(value, list):
            return 0
        hits = sum(1 for mine, right in zip(value, pairs) if mine is not None and mine == right)
        return _half_up(100 * hits / len(pairs))
    if qtype == "open":
        if not isinstance(value, str) or not value.strip():
            return 0
        return 100 if norm_text(value) in {norm_text(x) for x in [answer.get("value", ""), *answer.get("accept", [])]} else 0
    return 0


WHOLE = {"exam": ("matching",), "diagnostic": ("matching", "multiple")}


def grade_in(kind: str, qtype: str, answer: dict, value) -> int:
    """Test turiga qarab qisman ballsiz: attestatsiyada moslashtirish (Y2) va diagnostikada ko'p javobli/moslashtirish —
    to'liq to'g'ri yoki 0 (diagnostikada har qanday xato mavzuni shu bosqichda to'xtatadi)."""
    score = grade(qtype, answer, value)
    return (100 if score == 100 else 0) if qtype in WHOLE.get(kind, ()) else score


def percent(scores: list[int]) -> int:
    """Savollar bali (0..100) → urinish foizi."""
    return _half_up(sum(scores) / len(scores)) if scores else 0


def pass_min(kind: str | None = None) -> int:
    """O'tish chegarasi, %: mavzu testida 90 (22.12), boshqalarida 70."""
    return SOLID_MIN if kind == "topic" else PASS_MIN


def decision(pct: int, kind: str | None = None) -> str:
    if kind == "topic":
        return "pass" if pct >= SOLID_MIN else "fail"
    return "fail" if pct < PASS_MIN else ("warn" if pct < SOLID_MIN else "pass")

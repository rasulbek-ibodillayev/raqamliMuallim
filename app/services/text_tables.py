"""Savol matniga yozib yuborilgan jadvalni haqiqiy jadval qilib ko'rsatish (23.12). Bazadagi matn o'zgarmaydi — faqat ko'rinish.

| Matndagi yozuv                                            | Jadval                                           |
|-----------------------------------------------------------|--------------------------------------------------|
| | id | fan | | 1 | Fizika |  (bir qatorda yoki satrlarda)  | sarlavha va qatorlar (AI yozgan markdown jadval) |
| A=0 B=1 → X=1; A=1 B=1 → X=0                              | rostlik jadvali: A, B, X                         |
| 1 0 0 → F=1; 1 1 1 → F=0                                  | ustunlar 1, 2, 3 va F                            |
| teachers(id, name): 1 Ali; 2 Vali  yoki  (1, Ali), (2, …) | SQL jadvali                                      |
| «jadval … A–B: 4; A–C: 2; B–C: 1»                         | masofalar jadvali (bo'sh katak — yo'l yo'q)      |

Shubhali bo'lsa (masalan, ustunlar soni mos kelmasa) matn o'z holicha qoladi: ma'lumot yo'qolmaydi.
Matnning qolgan qismi jadvaldan oldin va keyin, o'z o'rnida chiqadi. Hammasi ekranlanadi.
"""
import re

from markupsafe import Markup, escape

_CELL = r"[^|\n]*[^|\s][^|\n]*"
_ROW = rf"\|(?:{_CELL}\|){{2,}}"
_PIPES = re.compile(rf"{_ROW}(?:\s*{_ROW})+")
_LINES = re.compile(r"(?:^[ \t]*\|[^\n]*\|[ \t]*(?:\n|$)){2,}", re.M)
_BIT = r"[^\W\d_]\w*\s*=\s*[01]"
_BITROW = rf"{_BIT}(?:[\s,]+{_BIT})*\s*→\s*{_BIT}"
_BITS = re.compile(rf"{_BITROW}(?:\s*;\s*{_BITROW})+")
_SEQROW = rf"[01](?:\s[01])+\s*→\s*{_BIT}"
_SEQ = re.compile(rf"{_SEQROW}(?:\s*;\s*{_SEQROW})+")
_EDGE = r"\b\w{1,2}\s?[–-]\s?\w{1,2}\s?:\s?\d+\b"
_EDGES = re.compile(rf"{_EDGE}(?:\s*[;,]\s*{_EDGE}){{2,}}")
_COLS = r"\((¬?\w+(?:\s*,\s*¬?\w+)+)\)\s*:\s*"          # ustun nomlari — bo'sh joysiz («yo‘llar uzunligi, km» emas)
_TUPLES = re.compile(_COLS + r"(\([^()]+\)(?:\s*[,;]\s*\([^()]+\))+)")
_REC = r"(?:[^;().\n]|\.(?=\S))+"                       # gap tugagan nuqtagacha (5.5 dagi nuqta — katak ichida)
_RECORDS = re.compile(_COLS + rf"({_REC}(?:;{_REC})+)(?=\.(?:\s|$)|\n|$)")


def _split(s: str) -> list[str]:
    return [x.strip() for x in s.split(",")]


def _pipes(m):
    rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in re.findall(_ROW, m.group())]
    return _ruled(rows)


def _lines(m):
    return _ruled([[c.strip() for c in r.strip()[1:-1].split("|")] for r in m.group().strip().split("\n")])


def _ruled(rows):
    rows = [r for r in rows if not all(re.fullmatch(r":?-+:?", c) for c in r)]      # |---|---| chizig'i
    return rows[0], rows[1:]


def _bits(m):
    rows = [re.findall(r"(\w+)\s*=\s*([01])", r) for r in m.group().split(";")]
    head = [k for k, _v in rows[0]]
    return (head, [[v for _k, v in r] for r in rows]) if all([k for k, _v in r] == head for r in rows) else None


def _seq(m):
    head, rows = None, []
    for r in m.group().split(";"):
        left, right = r.split("→")
        name, value = (x.strip() for x in right.split("="))
        cells = left.split()
        h = [str(i + 1) for i in range(len(cells))] + [name]
        if head not in (None, h):
            return None
        head = h
        rows.append([*cells, value])
    return head, rows


def _edges(m):
    if "jadval" not in m.string[:m.start()].lower():
        return None
    ways = {}
    for a, b, n in re.findall(r"(\w{1,2})\s?[–-]\s?(\w{1,2})\s?:\s?(\d+)", m.group()):
        if a == b or (a, b) in ways:
            return None
        ways[a, b] = ways[b, a] = n
    names = sorted({a for a, _b in ways}, key=lambda x: (len(x), x) if x.isdigit() else (0, x))
    return ["", *names], [[a, *(ways.get((a, b), "") for b in names)] for a in names]


def _tuples(m):
    return _split(m.group(1)), [_split(r) for r in re.findall(r"\(([^()]+)\)", m.group(2))]


def _records(m):
    head, rows = _split(m.group(1)), [_split(r) for r in m.group(2).split(";")]
    if all(len(r) == len(head) - 1 for r in rows):          # «1 Akbarov Botir, …»: tartib raqami vergulsiz
        rows = [[*r[0].split(" ", 1), *r[1:]] for r in rows]
    return head, rows


# (qolip, o'qish, jadvaldan oldingi matnga nima qo'shiladi, birinchi ustun — qator sarlavhasi)
_FORMS = ((_LINES, _lines, "", False), (_PIPES, _pipes, "", False), (_EDGES, _edges, "", True), (_BITS, _bits, "", False),
          (_SEQ, _seq, "", False), (_TUPLES, _tuples, ":", False), (_RECORDS, _records, ":", False))


def parts(text: str | None) -> list:
    """Matn bo'laklari: str yoki {"head", "rows", "side"}. Jadval topilmasa — bitta str."""
    text = (text or "").replace("\r\n", "\n")
    best = None
    for rx, read, lead, side in _FORMS:
        for m in rx.finditer(text):
            if best and m.start() >= best[0].start():
                break
            t = read(m)
            if t and len(t[0]) > 1 and t[1] and all(len(r) == len(t[0]) for r in t[1]):
                best = (m, {"head": t[0], "rows": t[1], "side": side}, lead)
                break
    if not best:
        return [text]
    m, table, lead = best
    before, after = text[:m.start()].rstrip() + lead, re.sub(r"^\s*[.;]?\s*", "", text[m.end():])
    return [*([before] if before else []), table, *(parts(after) if after else [])]


def html(text: str | None) -> Markup:
    """Savol matni (jinja: `q_text`). Jadvalsiz matn — shunchaki ekranlangan matn."""
    out = Markup("")
    for p in parts(text):
        if isinstance(p, str):
            out += escape(p)
            continue
        head = Markup("").join(Markup("<th>{}</th>").format(h) for h in p["head"])
        rows = Markup("").join(Markup("<tr>{}</tr>").format(Markup("").join(
            Markup('<th scope="row">{}</th>' if p["side"] and i == 0 else "<td>{}</td>").format(c) for i, c in enumerate(r))) for r in p["rows"])
        out += Markup('<div class="table-wrap q-table q-text-table"><table class="table"><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>').format(head, rows)
    return out

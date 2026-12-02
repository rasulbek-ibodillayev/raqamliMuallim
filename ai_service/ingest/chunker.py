"""Bo'laklovchi: sahifalar ketma-ketligi → ~1200 belgilik bo'laklar (paragraf chegarasida), 150 belgilik ustma-ust qism.

Versiya indeks versiyasiga kiradi: o'zgartirilsa VERSION oshiriladi va indeks yangidan quriladi (2a, kengaytirish).
"""
import re
from dataclasses import dataclass

VERSION = "c1"
TARGET = 1200
MAX = 1800
OVERLAP = 150
MIN = 200


@dataclass
class Chunk:
    position: int
    text: str
    page_from: int
    page_to: int


def _paragraphs(pages: list[tuple[int, str]]):
    for number, text in pages:
        for para in re.split(r"\n\s*\n|\n(?=\s*(?:\d+[.)]|[•●▪-])\s)", text):
            para = para.strip()
            if not para:
                continue
            while len(para) > MAX:                       # juda uzun paragraf — gap chegarasida bo'linadi
                cut = para.rfind(". ", 0, TARGET) + 1 or TARGET
                yield number, para[:cut].strip()
                para = para[cut:].strip()
            yield number, para


def chunk(pages: list[tuple[int, str]]) -> list[Chunk]:
    out: list[Chunk] = []
    buf, first, last, tail_len = "", None, None, 0
    for number, para in _paragraphs(pages):
        if len(buf) > tail_len and len(buf) + len(para) + 1 > TARGET:
            out.append(Chunk(len(out), buf, first, last))
            tail = buf[-OVERLAP:]
            tail = tail[tail.find(" ") + 1:] if " " in tail else tail
            buf, first, tail_len = tail, last, len(tail)
        buf = f"{buf}\n{para}" if buf else para
        first = number if first is None else first
        last = number
    if len(buf) > tail_len:
        new = buf[tail_len:].strip()
        if out and len(new) < MIN:                       # kichik qoldiq oldingisiga qo'shiladi
            prev = out[-1]
            out[-1] = Chunk(prev.position, prev.text + "\n" + new, prev.page_from, last)
        else:
            out.append(Chunk(len(out), buf, first, last))
    return out

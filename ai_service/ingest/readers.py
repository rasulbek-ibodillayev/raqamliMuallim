"""Fayl o'quvchilar registri: kengaytma → o'quvchi. Yangi format — bitta funksiya va registrga bitta qator.

Har o'quvchi sahifalar ketma-ketligini beradi (DOCX'da sahifa yo'q — bitta «sahifa» = ~3000 belgilik bo'lak, tartib saqlanadi).
Matn qatlami yo'q sahifa `text=""`, `needs_ocr=True` bo'ladi; OCR alohida bosqich (ocr.py).
PyMuPDF faqat indekslash buyrug'ida yuklanadi, API jarayonida emas (xotira).
"""
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator
from xml.etree import ElementTree as ET

MIN_TEXT = 40          # sahifada bundan kam belgi — matn qatlami yo'q deb hisoblanadi


@dataclass
class Page:
    number: int                    # 1 dan
    text: str
    images: int = 0
    needs_ocr: bool = False


class UnsupportedFile(Exception):
    """Format o'qilmaydi (masalan eski .doc) — fayl belgi bilan saqlanadi va hisobotga tushadi."""


def read_pdf(path: Path) -> Iterator[Page]:
    import pymupdf
    with pymupdf.open(path) as doc:
        if doc.needs_pass:
            raise UnsupportedFile("PDF parol bilan himoyalangan")
        for i, page in enumerate(doc, 1):
            text = page.get_text("text", sort=True)
            images = len(page.get_images(full=False))
            yield Page(i, text, images, needs_ocr=len(text.strip()) < MIN_TEXT)


_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _docx_paragraphs(path: Path) -> Iterator[tuple[str, int]]:
    """(paragraf matni, ichidagi rasmlar soni). Jadval kataklari ham paragraf sifatida, tartib bilan."""
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    for p in root.iter(_W + "p"):
        parts = []
        for node in p.iter():
            if node.tag == _W + "t" and node.text:
                parts.append(node.text)
            elif node.tag == _W + "tab":
                parts.append("\t")
            elif node.tag in (_W + "br", _W + "cr"):
                parts.append("\n")
        images = sum(1 for n in p.iter() if n.tag.endswith("}blip") or n.tag.endswith("}imagedata"))
        yield "".join(parts), images


def read_docx(path: Path, page_chars: int = 3000) -> Iterator[Page]:
    try:
        paragraphs = list(_docx_paragraphs(path))
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
        raise UnsupportedFile(f"DOCX o'qilmadi: {e}") from None
    number, buf, images, size = 1, [], 0, 0
    for text, imgs in paragraphs:
        buf.append(text)
        images += imgs
        size += len(text)
        if size >= page_chars:
            yield Page(number, "\n".join(buf), images)
            number, buf, images, size = number + 1, [], 0, 0
    if buf:
        yield Page(number, "\n".join(buf), images)


def read_doc(path: Path) -> Iterator[Page]:
    raise UnsupportedFile("eski .doc formati: Word'da ochib .docx qilib saqlang")
    yield  # pragma: no cover


READERS: dict[str, Callable[[Path], Iterator[Page]]] = {
    ".pdf": read_pdf,
    ".docx": read_docx,
    ".doc": read_doc,
}


def read(path: Path) -> Iterator[Page]:
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        raise UnsupportedFile(f"{path.suffix} formati registrda yo'q")
    return reader(path)


_CYR = re.compile(r"[Ѐ-ӿ]")
_LAT = re.compile(r"[A-Za-z]")


def script_ratio(text: str) -> tuple[float, float]:
    """(kirill ulushi, lotin ulushi) harflar orasida."""
    cyr, lat = len(_CYR.findall(text)), len(_LAT.findall(text))
    total = cyr + lat or 1
    return cyr / total, lat / total


_R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
_A_BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
_V_IMAGEDATA = "{urn:schemas-microsoft-com:vml}imagedata"
_PKG_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"


def _emphasised(run) -> bool:
    """Qalin, tagiga chizilgan, rangli yoki ajratilgan matn — test fayllarida to'g'ri javob shunday belgilanadi."""
    rpr = run.find(_W + "rPr")
    if rpr is None:
        return False
    for tag in ("b", "u", "highlight", "shd"):
        el = rpr.find(_W + tag)
        if el is not None and el.get(_W + "val", "true") not in ("0", "false", "none", "auto", "clear"):
            return True
    color = rpr.find(_W + "color")
    return color is not None and color.get(_W + "val", "auto").lower() not in ("auto", "000000")


def docx_blocks(path: Path) -> list[tuple[str, object]]:
    """Tartib bilan: ("text", paragraf — belgilangan qismlar **...** ichida) va ("image", (nomi, baytlar))."""
    try:
        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("word/document.xml"))
            rels = {}
            if "word/_rels/document.xml.rels" in z.namelist():
                for rel in ET.fromstring(z.read("word/_rels/document.xml.rels")).iter(_PKG_REL):
                    rels[rel.get("Id")] = "word/" + rel.get("Target", "").lstrip("/").removeprefix("word/")
            media = {name: z.read(name) for name in set(rels.values()) if name in z.namelist()}
    except (zipfile.BadZipFile, KeyError, ET.ParseError) as e:
        raise UnsupportedFile(f"DOCX o'qilmadi: {e}") from None
    blocks: list[tuple[str, object]] = []
    for p in root.iter(_W + "p"):
        parts = []
        for run in p.iter(_W + "r"):
            text = "".join(n.text or "" if n.tag == _W + "t" else "\t" if n.tag == _W + "tab" else "\n"
                           for n in run if n.tag in (_W + "t", _W + "tab", _W + "br", _W + "cr"))
            if text.strip() and _emphasised(run):
                text = f"**{text}**"
            parts.append(text)
            for node in run.iter():
                rid = node.get(_R + "embed") if node.tag == _A_BLIP else node.get(_R + "id") if node.tag == _V_IMAGEDATA else None
                name = rels.get(rid) if rid else None
                if name in media:
                    if any(parts):
                        blocks.append(("text", "".join(parts).replace("****", "")))
                        parts = []
                    blocks.append(("image", (name, media[name])))
        if any(s.strip() for s in parts):
            blocks.append(("text", "".join(parts).replace("****", "")))
    return blocks

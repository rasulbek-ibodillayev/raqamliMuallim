"""Manbalar ko'rigi: har fayl uchun sahifalar, matn qatlami, OCR kerakligi, alifbo. Matnning o'zi chiqarilmaydi.

    python -m ai_service.ingest.survey [natija.tsv]
"""
import sys
import time
from collections import defaultdict
from pathlib import Path

from .readers import UnsupportedFile, read, script_ratio

ROOT = Path(__file__).resolve().parent.parent / "manbalar"


def survey_file(path: Path) -> dict:
    row = {"folder": path.parent.name, "file": path.name, "mb": round(path.stat().st_size / 1048576, 1),
           "pages": 0, "ocr_pages": 0, "chars": 0, "images": 0, "cyr": 0.0, "error": ""}
    sample = []
    try:
        for page in read(path):
            row["pages"] += 1
            row["ocr_pages"] += page.needs_ocr
            row["chars"] += len(page.text)
            row["images"] += page.images
            if not page.needs_ocr and len(sample) < 20:
                sample.append(page.text)
    except UnsupportedFile as e:
        row["error"] = str(e)
    except Exception as e:                       # buzilgan fayl ham hisobotga tushadi, ko'rik to'xtamaydi
        row["error"] = f"{type(e).__name__}: {e}"[:150]
    row["cyr"] = round(script_ratio(" ".join(sample))[0], 2)
    return row


def main(argv):
    out = Path(argv[0]) if argv else None
    rows, started = [], time.monotonic()
    for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
        rows.append(survey_file(path))
    cols = list(rows[0])
    if out:
        out.write_text("\t".join(cols) + "\n" + "\n".join("\t".join(str(r[c]) for c in cols) for r in rows),
                       encoding="utf-8")
    by = defaultdict(lambda: defaultdict(float))
    for r in rows:
        f = by[r["folder"]]
        f["files"] += 1
        f["pages"] += r["pages"]
        f["ocr_pages"] += r["ocr_pages"]
        f["mb"] += r["mb"]
        f["errors"] += bool(r["error"])
        f["cyr_files"] += r["cyr"] > 0.5
    for name, f in by.items():
        print(f"{name}: {int(f['files'])} fayl, {f['mb']:.0f} MB, {int(f['pages'])} sahifa, OCR kerak: {int(f['ocr_pages'])}, "
              f"kirillcha: {int(f['cyr_files'])}, xato: {int(f['errors'])}")
    print(f"Vaqt: {time.monotonic() - started:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1:])

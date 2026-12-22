"""Tipda yetishmagan darajaga savol qo'shish (22.12): scripts/qoshimcha/*.txt → app/content/oqim/<mavzu>.json.

Qator: «<dars>/<tip o'rni> <e|m|h> § matn § javob § qadam ~~ qadam [§ python|javascript|sql|html § kod]»; # — izoh.
Javob: bitta qiymat — ochiq savol; «to'g'ri ~ xato ~ xato ~ xato» — yopiq. «=» — kod chiqishi (kod ishga tushiriladi);
til oxirida «!» — kod faqat ko'rsatiladi, bajarilmaydi. Kodda ⏎ — yangi qator. Savol tipning oxiriga qo'shiladi, shuning
uchun eski savollarning sig'i (o'rni) o'zgarmaydi; qayta ishga tushirsa, bor savol takrorlanmaydi.

  python scripts/savol_qosh.py            # yozadi
  python scripts/savol_qosh.py --tekshir  # faqat tekshiradi
"""
import json
import re
import sys
from pathlib import Path

from oqim_yordam import run_js, run_py

HERE = Path(__file__).resolve().parent
OQIM = HERE.parent / "app" / "content" / "oqim"
DIFF = {"e": "easy", "m": "medium", "h": "hard"}


def apos(s: str) -> str:
    """o' g' → o‘ g‘, boshqa harflar orasidagi ' → ’ (kod ichidagi qo'shtirnoqlarga tegmaydi)."""
    s = re.sub(r"(?<=[oOgG])'(?=[^\W\d_])", "‘", s)
    return re.sub(r"(?<=[^\W\d_])'(?=[^\W\d_])", "’", s).strip()


def parse(line: str) -> tuple[str, int, dict]:
    head, text, ans, steps, *code = [p.strip() for p in line.split(" § ")]
    m = re.fullmatch(r"(\S+)/(\d+) ([emh])", head)
    assert m, f"bosh qism: {head}"
    data = {}
    if code:
        lang, src = code
        src = src.replace("⏎", "\n")
        run = not lang.endswith("!")
        data = {"code": src, "lang": lang.rstrip("!")}
        if ans.startswith("="):
            assert run, head
            out = run_py(src) if data["lang"] == "python" else run_js(src)
            ans = out + ans[1:]
    parts = [apos(a) for a in ans.split(" ~ ")]
    q = {"difficulty": DIFF[m[3]], "text": apos(text), "qadamlar": [apos(s) for s in steps.split(" ~~ ")]}
    if len(parts) == 1:
        number = re.fullmatch(r"[-+]?\d+", parts[0])               # 22.12: kasr son — 4 variantli
        q |= {"type": "open", "data": {"hint": "Faqat sonni kiriting" if number else "Javobni yozing", **data}, "answer": {"value": parts[0]}}
        assert number or len(parts[0]) <= 3 and not re.fullmatch(r"\d+[.,/]\d+", parts[0]), f"{head}: ochiq javob uzun «{parts[0]}»"
        if code and run:
            out = run_py(src) if data["lang"] == "python" else run_js(src)
            assert out == parts[0], f"{head}: kod {out!r}, javob {parts[0]!r}"
    else:
        assert len(parts) == 4 and len(set(parts)) == 4, f"{head}: 4 ta har xil variant kerak {parts}"
        # to'g'ri javob har xil o'rinda (ekranda baribir aralashtiriladi, lekin bankda ham hammasi A bo'lmasin)
        k = sum(map(ord, text)) % 4
        opts = parts[1:]
        opts.insert(k, parts[0])
        q |= {"type": "single", "data": {"options": opts, **data}, "answer": {"keys": [k]}}
    return m[1], int(m[2]), q


def main(write: bool) -> None:
    items, errs = {}, []
    for f in sorted((HERE / "qoshimcha").glob("*.txt")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip() or line.startswith("#"):
                continue
            try:
                code, tip, q = parse(line)
                items.setdefault(code, []).append((tip, q))
            except Exception as e:                                   # noqa: BLE001 — hamma xatoni bir yo'la ko'rsatamiz
                errs.append(f"{f.name}:{n}: {e}")
    added = same = 0
    left = []
    for path in sorted(OQIM.glob("*.json")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for lesson in doc["darslar"]:
            for tip, q in items.pop(lesson["kod"], []):
                qs = lesson["turlar"][tip]["savollar"]
                key = (q["text"], q["data"].get("code"))
                if any((x["text"], (x.get("data") or {}).get("code")) == key for t in lesson["turlar"] for x in t["savollar"]):
                    same += 1
                    continue
                qs.append(q)
                added += 1
            for i, t in enumerate(lesson["turlar"]):
                miss = [d for d in DIFF.values() if d not in {x["difficulty"] for x in t["savollar"]}]
                if miss:
                    left.append(f"{lesson['kod']}/{i} {miss}")
        if write and not errs:
            path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    errs += [f"bunday dars yo'q: {c}" for c in items]
    print("qo'shildi" if write and not errs else "qo'shiladi", added, "bor edi", same, "| hali yetishmaydi:", len(left), left[:20])
    print("\n".join(errs) or "xato yo'q")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main("--tekshir" not in sys.argv)

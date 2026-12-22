"""«yangi_savollar» (09.12): foydalanuvchi yuklagan kurs uy vazifalari (ai_service/manbalar/yangi_savollar/*.pdf) → sayt banki.

Ish tartibi:
- `manba()` PDF matn qatlamidan savollarni deterministik ajratadi (OCR va model kerak emas): raqamli qator boshi — savol,
  «a) … b) …» — variantlar. Indeks (i) — shu ro'yxatdagi tartib raqami (k01.py … dagi spetsifikatsiyalar shunga tayanadi).
- Har kurs darsi fayli (scripts/ys/kNN.py) savollarni katalog darsiga bog'laydi va javobini beradi: K(i, dars, javob, …).
  Hisob javoblari kodda hisoblanadi. Rasmsiz yechib bo'lmaydigan, informatikaga oid bo'lmagan yoki noaniq savollar olinmaydi.
- `yoz()` → app/content/qoshimcha.json; bazaga `flask qoshimcha-yuklash` (dars turi, o'xshash savol bo'lsa o'tkaziladi).
Javob shakli dars oqimi qoidasida: son yoki ≤ 3 belgi — ochiq, qolgani — variantli (bitta javob).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SRC = ROOT / "ai_service" / "manbalar" / "yangi_savollar"
OUT = ROOT / "app" / "content" / "qoshimcha.json"
_NUM = re.compile(r"[-+]?\d+")              # 22.12: ochiq javob — butun son; kasr son — variantli


def manba() -> list[dict]:
    import pymupdf
    items = []
    for f in sorted(SRC.glob("*.pdf")):
        if not re.search(r"uyga_vazifa|Tezkor", f.name):
            continue
        doc = pymupdf.open(f)
        text = "\n".join(p.get_text("text", sort=True) for p in doc)
        m = re.match(r"(\d+)", f.name)
        parts = re.split(r"(?m)^\s*(\d{1,2})\s*[.)]\s+", text)
        k = 0
        for j in range(1, len(parts) - 1, 2):
            k += 1
            items.append({"fayl": f.stem, "k": k, "kurs": int(m.group(1)) if m else 0, "matn": " ".join(parts[j + 1].split())})
    return items


def _clean(s: str) -> str:
    s = re.sub(r"^\(?\s*ЕГЭ[^)]*\)\s*", "", s.strip())
    s = re.sub(r"\s+", " ", s).replace("’", "‘").replace("`", "‘")
    return s.strip()


def split(matn: str) -> tuple[str, list[str]]:
    """Savol matni va variantlar (a) … d)). Variant oxiridagi bet raqami («… 2») olib tashlanadi."""
    m = re.split(r"\s(?=[a-eA-E]\)\s)", " " + matn)
    stem, opts = m[0], []
    for o in m[1:]:
        o = re.sub(r"^[a-eA-E]\)\s*", "", o).strip()
        o = re.sub(r"\s+\d{1,2}$", "", o).strip()
        opts.append(o)
    return _clean(stem), opts


SPECS: list[dict] = []


def K(i, dars, javob, d="medium", why="", tur=0, text=None, opts=None, hint=None):
    """i — manba indeksi; javob: int — variant raqami (0 dan), str — ochiq javob."""
    SPECS.append({"i": i, "dars": dars, "javob": javob, "d": d, "why": why, "tur": tur, "text": text, "opts": opts, "hint": hint})


def num(x) -> str:
    if isinstance(x, float):
        x = round(x, 4)
        if x.is_integer():
            x = int(x)
    return str(x).replace(".", ",")


def yoz():
    src = manba()
    out, errs, seen = [], [], set()
    for s in SPECS:
        q = src[s["i"]]
        stem, opts = split(q["matn"])
        text, opts = s["text"] or stem, s["opts"] if s["opts"] is not None else opts
        sig = f"ys:{q['fayl']}:{q['k']}"
        if sig in seen:
            errs.append(f"{s['i']}: takror"); continue
        seen.add(sig)
        if isinstance(s["javob"], int):
            if not (3 <= len(opts) <= 5) or len(set(opts)) != len(opts) or not 0 <= s["javob"] < len(opts):
                errs.append(f"{s['i']}: variantlar {opts} / {s['javob']}"); continue
            body = {"type": "single", "data": {"options": opts}, "answer": {"keys": [s["javob"]]}}
        else:
            v = str(s["javob"])
            if not (_NUM.fullmatch(v) or len(v) <= 3) or re.fullmatch(r"[-+]?\d+[.,/]\d+", v):
                errs.append(f"{s['i']}: ochiq javob uzun: {v}"); continue
            body = {"type": "open", "data": {"hint": s["hint"] or ("Faqat sonni kiriting" if _NUM.fullmatch(v) else "Javobni kiriting")},
                    "answer": {"value": v}}
        out.append({"sig": sig, "dars": s["dars"], "tur": s["tur"], "difficulty": s["d"], "text": text, **body,
                    "explanation": s["why"] or None, "manba": f"Kurs uy vazifasi, {q['kurs']}-dars"})
    for e in errs:
        print("XATO", e)
    old = json.loads(OUT.read_text(encoding="utf-8"))["savollar"] if OUT.exists() else []
    keep = [x for x in old if x["sig"] not in {o["sig"] for o in out}]
    allq = sorted(keep + out, key=lambda x: x["sig"])
    OUT.write_text(json.dumps({"_izoh": "scripts/ys — kurs uy vazifalari (yangi_savollar), javoblar tekshirilgan", "savollar": allq},
                              ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{OUT.name}: +{len(out)} (jami {len(allq)}), xato {len(errs)}")
    return not errs

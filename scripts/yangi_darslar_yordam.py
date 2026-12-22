"""Yangi darslar (22.12) uchun yordamchilar: dars → katalog (darslar-2025.json), dars oqimi (content/oqim) va dars matni
(content/dars_matn). Hammasi faylga dars kodi bo'yicha yoziladi — qayta ishga tushirsa almashtiriladi, boshqa darslarga tegmaydi.

Savol: q(daraja, matn, javob, xatolar | None, qadamlar, ...). xatolar yo'q — ochiq savol. py= — javobni beradigan Python
(kod Python bo'lsa — kodning o'zi) ; js — node bilan. Javob mos kelmasa skript to'xtaydi."""
import json
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ILDIZ / "scripts"))
sys.stdout.reconfigure(encoding="utf-8")
from dars_matn_yordam import CACHE, _run_js, _run_py, _svg  # noqa: E402

DARAJA = {"e": "easy", "m": "medium", "h": "hard"}
KATALOG = ILDIZ / "ai_service" / "spetsifikatsiya" / "darslar-2025.json"


def _teng(a, b):
    return " ".join(str(a).split()).replace("True", "true").replace("False", "false") == " ".join(str(b).split()).replace("True", "true").replace("False", "false")


def q(d, text, javob, xato=None, qadam=(), kod=None, til="python", tekshir=None, hint=None, **data):
    """tekshir: None — kod python/javascript bo'lsa ishga tushiriladi; False — tekshirilmaydi; satr — shu Python kodi."""
    javob = str(javob)
    if kod:
        kod = kod.strip("\n")
        data.update(code=kod, lang=til)
    if tekshir is None and kod and til in ("python", "javascript"):
        out = _run_py(kod) if til == "python" else _run_js(kod)
        assert _teng(out, javob), f"{text[:50]} {kod}\n→ {out!r}, javob {javob!r}"
    elif isinstance(tekshir, str):
        out = _run_py(tekshir)
        assert _teng(out, javob), f"{text[:60]}\n→ {out!r}, javob {javob!r}"
    steps = [qadam] if isinstance(qadam, str) else list(qadam)
    if xato is None:
        assert re.fullmatch(r"-?\d+", javob) or len(javob) <= 3 and not re.fullmatch(r"\d+[.,/]\d+", javob), f"ochiq javob uzun: {text[:60]} {javob}"
        son = re.fullmatch(r"-?\d+", javob)
        body = dict(type="open", data={"hint": hint or ("Faqat sonni kiriting" if son else "Javobni yozing"), **data}, answer={"value": javob})
    else:
        opts = [javob, *map(str, xato)]
        assert len(opts) >= 4 and len(set(opts)) == len(opts), text
        body = dict(type="single", data={"options": opts, **data}, answer={"keys": [0]})
    steps.append(f"Javob: {javob}.")
    return {"type": body["type"], "difficulty": DARAJA[d], "text": text, "data": body["data"], "answer": body["answer"], "qadamlar": steps}


def kop(d, text, togri, xato, qadam):
    return {"type": "multiple", "difficulty": DARAJA[d], "text": text + " Barcha to‘g‘ri javoblarni belgilang.",
            "data": {"options": [*togri, *xato]}, "answer": {"keys": list(range(len(togri)))}, "qadamlar": [qadam]}


def mos(d, text, juft, qadam):
    chap, ong = [a for a, _ in juft], [b for _, b in juft]
    n = len(ong)
    return {"type": "matching", "difficulty": DARAJA[d], "text": text, "data": {"left": chap, "right": [ong[(i + 1) % n] for i in range(n)]},
            "answer": {"pairs": [(i - 1) % n for i in range(n)]}, "qadamlar": [qadam]}


def tip(nom, tur, eslab, quiz, usul, savollar, blok=()):
    """eslab — (sarlavha, matn); quiz — (savol, variantlar, izoh), birinchi variant to'g'ri; usul — [qadam, ...]."""
    s, v, why = quiz
    naz = [{"kind": "text", "data": {"title": eslab[0], "body": eslab[1]}}, *blok,
           {"kind": "quiz", "data": {"type": "choice", "title": "Aqliy hujum", "question": s, "options": v, "answer": 0,
                                     "why": [why] + [""] * (len(v) - 1), "idk": True}}]
    lv = {x["difficulty"] for x in savollar}
    assert lv == {"easy", "medium", "hard"}, (nom, lv)
    return {"nom": nom, "tur": tur, "generator": None, "nazariya": naz,
            "usullar": [{"nom": "Testda qanday topiladi", "qadamlar": usul}], "savollar": savollar}


def att(savol, tur=0, manba="Attestatsiyaga o‘xshash savol"):
    return {"manba": manba, "tur": tur, **savol}


def _joyla(yol: Path, kod: str, dars: dict):
    doc = json.loads(yol.read_text(encoding="utf-8"))
    ls = doc["darslar"]
    i = next((i for i, l in enumerate(ls) if l["kod"] == kod), None)
    if i is None:
        ls.append(dars)
    else:
        ls[i] = dars
    yol.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def dars(kod, nom, daraja, mazmun, usullar, attestatsiya, turlar, matn, manba="", dolzarblik=0.0, barg=None):
    mavzu = kod.rsplit(".", 1)[0]
    kat = json.loads(KATALOG.read_text(encoding="utf-8"))
    ls = next(m for m in kat["mavzular"] if m["kod"] == mavzu)["darslar"]
    yozuv = {"kod": kod, "nom": nom, "daraja": daraja, "mazmun": mazmun, "usullar": usullar, "manba": manba, "dolzarblik": dolzarblik,
             **({"barg": barg} if barg else {})}
    i = next((i for i, l in enumerate(ls) if l["kod"] == kod), None)
    if i is None:
        ls.append(yozuv)
    else:
        ls[i] = yozuv
    KATALOG.write_text(json.dumps(kat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    for b in [*matn, *(b for t in turlar for b in t["nazariya"])]:
        if b["kind"] == "mermaid":
            b["data"]["svg"] = _svg(b["data"]["code"], cache)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    _joyla(ILDIZ / "app/content/oqim" / f"{mavzu}.json", kod, {"kod": kod, "turlar": turlar, "attestatsiya": attestatsiya})
    _joyla(ILDIZ / "app/content/dars_matn" / f"{mavzu}.json", kod, {"kod": kod, "bloklar": matn})
    print(kod, nom, "tiplar:", len(turlar), "savollar:", sum(len(t["savollar"]) for t in turlar))

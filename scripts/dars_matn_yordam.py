"""Dars matni skriptlari uchun yordamchilar (20.12): scripts/dars_matn_<mavzu>.py → app/content/dars_matn/<mavzu>.json.

Matn qoidalari (app/__init__.py rich_text): xatboshilar bo'sh qator bilan; «- » bilan boshlangan qatorlar — ro'yxat,
«1. » — raqamli ro'yxat; **qalin**. Sxema SVG si mmdc bilan chiziladi (ai_service/diagrams.py) va
scripts/.dars_matn_svg.json da keshlanadi — matni o'zgarmagan sxema qayta chizilmaydi.

Yuklash: FLASK_RUN_FROM_CLI=true .venv/Scripts/flask dars-matn-yuklash <mavzu>
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "content" / "dars_matn"
CACHE = ROOT / "scripts" / ".dars_matn_svg.json"
sys.path.insert(0, str(ROOT))


def T(title, body):
    """Matn bloki. title bo'sh bo'lishi mumkin."""
    return {"kind": "text", "data": {"title": title, "body": body.strip()}}


def C(title, body):
    """Eslatma (ajratilgan quti): attestatsiyada e'tibor, tipik xato."""
    return {"kind": "callout", "data": {"title": title, "body": body.strip()}}


def TB(title, head, rows):
    import re   # jadvalda **qalin** ishlamaydi (Python'dagi ** amali esa ruxsat)
    assert not any(re.search(r"\*\*(?=\S)[^*]+?(?<=\S)\*\*", str(c)) for r in [head, *rows] for c in r), f"jadvalda **qalin**: {title}"
    return {"kind": "table", "data": {"title": title, "head": head, "rows": [[str(c) for c in r] for r in rows]}}


def KOD(title, code, lang="python", natija=None):
    """Kod namunasi. natija berilsa (python): kod ishga tushirilib, chiqishi natija bilan tekshiriladi va kod ostida
    «# Natija:» izohi sifatida ko'rsatiladi — darsdagi natija hech qachon xato bo'lmaydi."""
    code = code.strip("\n") + "\n"
    if natija is not None:
        assert lang in ("python", "js"), "natija faqat python va js uchun tekshiriladi"
        out = _run_py(code) if lang == "python" else _run_js(code)
        assert out == natija.strip("\n"), f"{title}: kutilgan {natija!r}, chiqdi {out!r}"
        izoh = "#" if lang == "python" else "//"
        code += f"\n{izoh} Natija:\n" + "".join(f"{izoh} {line}\n" for line in out.split("\n"))
    return {"kind": "code", "data": {"title": title, "code": code, "lang": lang}}


def _run_js(code: str) -> str:
    import subprocess
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=10)
    assert r.returncode == 0, r.stderr
    return r.stdout.rstrip("\n")


def _run_py(code: str, stdin: str = "") -> str:
    import subprocess
    r = subprocess.run([sys.executable, "-c", code], input=stdin, capture_output=True, text=True, timeout=10,
                       env={"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", "")},
                       encoding="utf-8")
    assert r.returncode == 0, r.stderr
    return r.stdout.rstrip("\n")


def SB(lang, code, title="Sinab ko‘ring", izoh=""):
    d = {"lang": lang, "code": code.strip("\n") + "\n", "title": title}
    if izoh:
        d["izoh"] = izoh
    return {"kind": "sandbox", "data": d}


def MM(title, code, alt):
    """Sxema (Mermaid). SVG yozish paytida chiziladi."""
    return {"kind": "mermaid", "data": {"title": title, "code": code.strip() + "\n", "alt": alt}}


def _svg(code: str, cache: dict) -> str:
    key = hashlib.sha256(code.encode()).hexdigest()[:16]
    if key not in cache:
        from ai_service.diagrams import render
        cache[key] = render(code)
    return cache[key]


def yoz(mavzu: str, darslar: list) -> dict:
    """darslar: [(kod, [blok, ...]), ...] → app/content/dars_matn/<mavzu>.json."""
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    for _code, blocks in darslar:
        for b in blocks:
            if b["kind"] == "mermaid":
                b["data"]["svg"] = _svg(b["data"]["code"], cache)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False), encoding="utf-8")
    doc = {"mavzu": mavzu, "darslar": [{"kod": k, "bloklar": b} for k, b in darslar]}
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{mavzu}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    words = sum(len((b["data"].get("body") or "").split()) for _k, bl in darslar for b in bl)
    print(out.name, "darslar:", len(darslar), "bloklar:", sum(len(b) for _k, b in darslar), "so'z:", words)
    return doc

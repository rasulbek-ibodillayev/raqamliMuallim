"""Mermaid chizmalarini SVG ga aylantirish (dars va mavzu konspekti bloklari) — 13e.

Sayt chizmani faqat tayyor SVG (`data.svg`) bo'lsa rasm qilib ko'rsatadi (<img>, SVG ichidagi skript ishlamaydi),
aks holda Mermaid matni kod bo'lib chiqadi. Shuning uchun SVG bir marta, ishlab chiqish kompyuterida tayyorlanadi:
`mmdc` (@mermaid-js/mermaid-cli, npm -g) va o'rnatilgan brauzer (Edge/Chrome; puppeteer Chromium yuklamaydi).

    python -m ai_service chizma [--qayta]

Yozuvlar oddiy SVG matni (htmlLabels o'chiq): <img> ichida foreignObject ishonchsiz. Sintaksis xatosi bo'lsa
blokka `svg_xato` yoziladi (ekspert ko'radi va tuzatadi), SVG yozilmaydi.
Muhit: MMDC — mmdc yo'li, AI_BROWSER — brauzer yo'li.
"""
import json
import logging
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

log = logging.getLogger("ai_service.diagrams")

BROWSERS = (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            "/usr/bin/chromium", "/usr/bin/google-chrome")
CONFIG = {"theme": "default", "htmlLabels": False, "flowchart": {"htmlLabels": False},
          "fontFamily": "Inter, Segoe UI, Arial, sans-serif"}
MAX_SVG = 300_000
TABLES = (("ai_darslar", "lesson_code"), ("ai_mavzu_konspekt", "topic_code"))


class RenderError(RuntimeError):
    pass


def _tool() -> tuple[str, str]:
    mmdc = os.environ.get("MMDC") or shutil.which("mmdc") or shutil.which("mmdc.cmd")
    browser = os.environ.get("AI_BROWSER") or next((b for b in BROWSERS if Path(b).exists()), None)
    if not mmdc or not browser:
        raise RenderError("mmdc yoki brauzer topilmadi: npm i -g @mermaid-js/mermaid-cli, AI_BROWSER=<brauzer yo'li>")
    return mmdc, browser


def render(code: str, timeout: float = 60) -> str:
    """Mermaid matni → SVG matni. Xato bo'lsa RenderError (mmdc xabari bilan)."""
    mmdc, browser = _tool()
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "in.mmd").write_text(code, encoding="utf-8")
        (d / "cfg.json").write_text(json.dumps(CONFIG), encoding="utf-8")
        (d / "pp.json").write_text(json.dumps({"executablePath": browser, "args": ["--no-sandbox"]}), encoding="utf-8")
        cmd = [mmdc, "-i", str(d / "in.mmd"), "-o", str(d / "out.svg"), "-c", str(d / "cfg.json"),
               "-p", str(d / "pp.json"), "-b", "white", "-q"]
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8",
                                  errors="replace", shell=os.name == "nt" and mmdc.lower().endswith(".cmd"))
        except subprocess.TimeoutExpired as e:
            raise RenderError("vaqt tugadi") from e
        out = d / "out.svg"
        if proc.returncode or not out.exists():
            msg = (proc.stderr or proc.stdout or "").strip().splitlines()
            raise RenderError(next((x for x in msg if "Error" in x or "error" in x), msg[-1] if msg else "noma'lum xato")[:300])
        svg = out.read_text(encoding="utf-8")
    if len(svg) > MAX_SVG or "<svg" not in svg:
        raise RenderError("SVG juda katta yoki bo'sh")
    return svg


def render_blocks(blocks: list[dict], again: bool = False, renderer=render) -> tuple[list[dict], dict]:
    """Bloklardagi mermaid chizmalariga svg qo'shadi (yo'q yoki eski bo'lsa). (yangi bloklar, hisobot)."""
    rep = {"chizildi": 0, "xato": 0}
    out = []
    for b in blocks:
        d = b.get("data") or {}
        if b.get("kind") == "mermaid" and d.get("code") and (again or not (d.get("svg") or d.get("svg_xato"))):
            d = {k: v for k, v in d.items() if k not in ("svg", "svg_xato")}
            try:
                d["svg"] = renderer(d["code"])
                rep["chizildi"] += 1
            except RenderError as e:
                d["svg_xato"] = str(e)
                rep["xato"] += 1
            b = {**b, "data": d}
        out.append(b)
    return out, rep


def render_all(conn, again: bool = False, renderer=render) -> dict:
    total = {"chizildi": 0, "xato": 0}
    for table, key in TABLES:
        rows = conn.execute(f"SELECT {key} AS k, blocks FROM {table} WHERE EXISTS (SELECT 1 FROM "
                            f"jsonb_array_elements(blocks) b WHERE b->>'kind' = 'mermaid')").fetchall()
        for r in rows:
            blocks, rep = render_blocks(r["blocks"], again, renderer)
            if rep["chizildi"] or rep["xato"]:
                conn.execute(f"UPDATE {table} SET blocks = %s WHERE {key} = %s",
                             (json.dumps(blocks, ensure_ascii=False), r["k"]))
                log.info("chizma %s %s: %s", table, r["k"], rep)
            for k in total:
                total[k] += rep[k]
    return total


def main(cfg, argv: list[str]) -> int:
    from . import db
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    with db.connect(cfg.database_url) as conn:
        db.migrate(conn)
        rep = render_all(conn, "--qayta" in argv)
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    return 0

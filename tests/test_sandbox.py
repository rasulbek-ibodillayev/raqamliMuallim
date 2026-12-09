"""Kod muhiti (09.12): dars nazariyasidagi sandbox va sxema bloklari, ishlovchi sahifa CSP si, /app/muhit sahifasi."""
import json
import sys
from pathlib import Path

import pytest

from app.services import flow_content as fc
from tests.test_lesson_flow import _setup, _type

ROOT = Path(__file__).resolve().parent.parent


def test_ishlovchi_sahifa_csp(guest):
    r = guest.get("/muhit/ishga")
    assert r.status_code == 200
    csp = r.headers["Content-Security-Policy"]
    assert "https://cdn.jsdelivr.net" in csp and "worker-src 'self' blob:" in csp
    assert "sandbox-runner.js" in r.get_data(as_text=True)
    other = guest.get("/").headers["Content-Security-Policy"]
    assert "jsdelivr" not in other and "blob:;" not in other.split("worker-src")[1].split(";")[0] + ";"


def test_muhit_sahifasi(client):
    html = client.get("/app/muhit").get_data(as_text=True)
    assert html.count("data-sandbox ") == 4
    for lang in ("js", "python", "html", "sql"):
        assert f'data-lang="{lang}"' in html
    assert "/muhit/ishga" in html and "sandbox.js" in html


@pytest.mark.usefixtures("fresh_content")
def test_vizual_bloklar_tekshiriladi(app, client):
    with app.app_context():
        tid, (sid, _), _doc = _setup()
        good = {"darslar": [{"kod": "T.01", "turlar": [_type("v")]}]}
        good["darslar"][0]["turlar"][0]["nazariya"] += [
            {"kind": "sandbox", "data": {"lang": "js", "code": "console.log(1)", "title": "Sinab ko‘ring"}},
            {"kind": "mermaid", "data": {"title": "Sxema", "code": "flowchart LR\n A --> B", "svg": "<svg></svg>"}}]
        assert fc.validate(good) == []
        fc.load(good)
        bad = json.loads(json.dumps(good))
        bad["darslar"][0]["turlar"][0]["nazariya"][1]["data"]["lang"] = "php"
        bad["darslar"][0]["turlar"][0]["nazariya"][2]["data"]["svg"] = ""
        errs = fc.validate(bad)
        assert any("kod muhiti" in e for e in errs) and any("sxema" in e for e in errs)
    client.get(f"/app/oqim/{sid}")                                       # kirish savoli tanlanadi
    client.post(f"/app/oqim/{sid}", data={"action": "javob", "dk": "1"})
    client.get(f"/app/oqim/{sid}")
    client.post(f"/app/oqim/{sid}", data={"action": "davom"})
    html = client.get(f"/app/oqim/{sid}").get_data(as_text=True)
    assert "data-sandbox" in html and 'data-lang="js"' in html and "sandbox.js" in html
    assert "lesson-diagram" in html


def test_kontentdagi_vizual_bloklar():
    """scripts/oqim_vizual.py: har namuna mavjud darsga tushgan, JSON dagi bloklar o'sha namunalar bilan bir xil."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import oqim_vizual as v
    docs = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "app" / "content" / "oqim").glob("*.json")}
    lessons = {l["kod"]: l for d in docs.values() for l in d["darslar"]}
    for kod, blk in {**v.SANDBOX, **v.TABLES}.items():
        assert kod in lessons, kod
        assert blk in lessons[kod]["turlar"][0]["nazariya"], kod
    for kod, blk in v.DIAGRAMS.items():
        have = [b for b in lessons[kod]["turlar"][0]["nazariya"] if b["kind"] == "mermaid" and b["data"].get("viz")]
        assert have and have[0]["data"]["code"] == blk["data"]["code"] and have[0]["data"]["svg"].startswith("<svg"), kod
    js = [k for k in lessons if k.startswith("5.3.2.")]
    assert all(any(b["kind"] == "sandbox" for b in lessons[k]["turlar"][0]["nazariya"]) for k in js)


def test_sxema_tabiiy_kenglikdan_kattalashmaydi(app):
    f = app.jinja_env.filters["svg_width"]
    assert f('<svg width="100%" style="max-width: 168px; background-color: white;" viewBox="4 4 168 489">') == 168
    assert f('<svg viewBox="0 0 320.5 210">') == 320 and f("") == 0
    html = app.jinja_env.from_string('{% from "partials/blocks.html" import render_block with context %}{{ render_block(b) }}').render(
        b={"kind": "mermaid", "data": {"title": "S", "svg": '<svg style="max-width: 900px" viewBox="0 0 900 50"></svg>'}})
    assert 'style="max-width: min(100%, 560px)"' in html

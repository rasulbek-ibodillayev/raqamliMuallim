"""13d: bloklar, oqim (router.stream), imzoli token, /v1/javob, /v1/tushuntirish, modelsiz javob va konspekt."""
import json

import pytest

from ai_service import router, tutor
from ai_service.ingest import embed
from ai_service.tests.conftest import API_KEY

H = {"X-Api-Key": API_KEY}
GEMMA, LITE = "gemma-4-31b-it", "gemini-3.5-flash-lite"


@pytest.fixture(autouse=True)
def _no_embedding(monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)          # faqat matn qidiruvi


def _chunk(conn, folder: str, title: str, text: str, topic: str | None = None):
    src = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status) VALUES (%s, %s, %s, %s, %s, "
                       "'done') RETURNING id", (f"{folder}/{title}", title, folder, title * 8, folder)).fetchone()["id"]
    conn.execute("INSERT INTO rag_chunks (source_id, position, text, text_norm, page_from, topic_code) "
                 "VALUES (%s, 0, %s, lower(%s), 12, %s)", (src, text, text, topic))


def _events(body: str) -> list[tuple[str, dict]]:
    out = []
    for part in body.strip().split("\n\n"):
        if part.startswith(":"):                                             # izoh (ulanish belgisi)
            continue
        lines = dict(line.split(": ", 1) for line in part.split("\n"))
        out.append((lines["event"], json.loads(lines["data"])))
    return out


def test_bloklar():
    text = ("Bayt **8 bit**dan iborat.\nIkkinchi qator.\n\n- birinchi\n- ikkinchi\n  davomi\n\n1. bir\n2. ikki\n\n3. uch\n\n"
            "## Sarlavha\n```python\nprint(1)\n```\n| a | b |\n|---|:-:|\n| 1 | 2 |\n| 3 |\n")
    assert tutor.blocks(text) == [
        {"t": "p", "text": "Bayt **8 bit**dan iborat. Ikkinchi qator."},
        {"t": "list", "ordered": False, "items": ["birinchi", "ikkinchi davomi"]},
        {"t": "list", "ordered": True, "items": ["bir", "ikki"]},
        {"t": "list", "ordered": True, "items": ["uch"], "start": 3},
        {"t": "h", "text": "Sarlavha"},
        {"t": "code", "lang": "python", "code": "print(1)"},
        {"t": "table", "head": ["a", "b"], "rows": [["1", "2"], ["3", ""]]},
    ]


def test_oqim_bolaklar_kesh_va_uzilish(conn, cfg, fake):
    req = lambda: router.Request(profile="quality", kind="t", messages=[{"role": "user", "content": "Bayt?"}])
    fake.on(LITE, ("uzilish", "Bayt sakkiz"))
    fake.on("openai/gpt-oss-120b", "Bayt 8 bit")
    events = list(router.stream(conn, cfg, req()))
    kinds = [k for k, _ in events]
    assert kinds == ["delta", "delta", "reset", "delta", "delta", "delta", "done"]
    assert events[-1][1]["text"] == "Bayt 8 bit " and events[-1][1]["target"] == "groq-gpt-oss"
    again = list(router.stream(conn, cfg, req()))                       # keshdan: bitta bo'lak
    assert again == [("delta", "Bayt 8 bit "), ("done", {"text": "Bayt 8 bit ", "target": "groq-gpt-oss", "cached": True})]


def test_token_imzosi_muddati_va_bir_marta(conn, cfg):
    token = tutor.issue(conn, cfg, "javob", {"savol": "x", "tarix": [], "mavzu": ""}, None)
    sid = token.split(".")[0]
    assert tutor.redeem(conn, cfg, sid + ".0" * 16) is None                 # imzo noto'g'ri
    assert tutor.redeem(conn, cfg, token)["kind"] == "javob"
    assert tutor.redeem(conn, cfg, token) is None                          # ikkinchi marta yo'q
    old = tutor.issue(conn, cfg, "javob", {"savol": "x", "tarix": [], "mavzu": ""}, None)
    conn.execute("UPDATE ai_streams SET expires_at = now() - interval '1 s' WHERE id = %s", (old.split(".")[0],))
    assert tutor.redeem(conn, cfg, old) is None


def test_javob_oqimi_rag_bilan(api, conn, fake):
    _chunk(conn, "darslik", "9-sinf", "Bayt sakkiz bitdan iborat axborot birligi")
    _chunk(conn, "attestatsiya_savollari", "test", "Bayt necha bit? Javob: B")
    fake.on(LITE, "Bayt — **8 bit**.\n\n- 1 bayt = 8 bit")
    r = api.post("/v1/javob", headers=H, json={"savol": "Bayt necha bit?", "mavzu": "Axborot", "user": "u1", "oqim": True,
                                              "tarix": [{"role": "user", "text": "Salom"}, {"role": "ai", "text": "Ha"}]})
    assert r.status_code == 200
    url = r.get_json()["url"]
    s = api.get(url)                                                         # brauzer: X-Api-Key yo'q
    assert s.status_code == 200 and s.mimetype == "text/event-stream"
    events = _events(s.get_data(as_text=True))
    assert events[0][0] == "delta" and events[-1][0] == "bloklar"
    final = events[-1][1]
    assert final["bloklar"][1] == {"t": "list", "ordered": False, "items": ["1 bayt = 8 bit"]}
    assert final["manbalar"] == [{"nom": "9-sinf", "betlar": [12]}] and final["kesh"] is False
    msgs = fake.last_messages
    assert [m["role"] for m in msgs] == ["system", "user", "assistant", "user"]
    assert "9-sinf" in msgs[-1]["content"] and "Javob: B" not in msgs[-1]["content"]
    assert api.get(url).status_code == 403                                   # token bir martalik


def test_javob_ishlamasa_darslik_parchalari(api, conn, fake):
    _chunk(conn, "darslik", "9-sinf", "Bayt sakkiz bitdan iborat axborot birligi")
    for model in (LITE, GEMMA, "openai/gpt-oss-120b"):                       # tutor zanjiri (cloudflare kalitsiz)
        fake.on(model, router.client.ProviderError("auth", "kalit", 401))
    token = api.post("/v1/javob", headers=H, json={"savol": "Bayt necha bit?", "oqim": True}).get_json()["url"]
    events = _events(api.get(token).get_data(as_text=True))
    assert events[-1][0] == "xato" and events[-1][1]["kod"] == "unavailable"
    assert events[-1][1]["parchalar"][0]["nom"] == "9-sinf"


def test_javob_oqimsiz_va_notogri_parametr(api, conn, fake):
    fake.on(LITE, "Bayt — 8 bit.")
    data = api.post("/v1/javob", headers=H, json={"savol": "Bayt?"}).get_json()
    assert data["bloklar"] == [{"t": "p", "text": "Bayt — 8 bit."}] and data["manbalar"] == []
    assert api.post("/v1/javob", headers=H, json={"savol": ""}).status_code == 400
    assert api.post("/v1/javob", headers=H, json={"savol": "x", "tarix": "y"}).status_code == 400
    assert api.post("/v1/javob", json={"savol": "x", "oqim": True}).status_code == 401


def test_tushuntirish_hamma_uchun_bir_marta(api, conn, fake):
    fake.on(LITE, "Jadval — **qatorlar** va ustunlar.")
    body = {"tur": "jadval", "n": 2, "mavzu": "Excel", "kichik_mavzu": "Formulalar", "blok": "A | B\n1 | 2",
            "user": "u1"}
    first = api.post("/v1/tushuntirish", headers=H, json=body).get_json()
    assert first["kesh"] is False and first["bloklar"][0]["t"] == "p"
    assert "qadam-baqadam" in fake.last_messages[1]["content"] and "jadval" in fake.last_messages[0]["content"]
    second = api.post("/v1/tushuntirish", headers=H, json=body | {"user": "u2"}).get_json()
    assert second["kesh"] is True and fake.calls == [LITE]
    assert api.post("/v1/tushuntirish", headers=H, json=body | {"tur": "video"}).status_code == 400


def test_konspekt(api, conn, cfg, fake):
    leaf = next(t for t in tutor.konspekt_topics() if t["kod"] == "1.2.3")
    assert all(not t["kod"].startswith(("P", "E")) for t in tutor.konspekt_topics())
    _chunk(conn, "darslik", "9-sinf", "Fano sharti: hech bir kod boshqasining boshlanishi emas", topic="1.2.3")
    fake.on(LITE, "## Fano sharti\nHech bir kod so'z boshqasining **prefiksi** emas.")
    rep = tutor.konspekt_all(conn, cfg, ["1.2.3"], sleep=lambda s: None)
    assert rep == {"jami": 1, "yozildi": 1, "keshdan": 0, "qoldi": []}
    assert tutor.konspekt_all(conn, cfg, ["1.2.3"])["jami"] == 0             # tayyori qayta yozilmaydi
    data = api.get("/v1/konspekt/1.2.3", headers=H).get_json()
    assert data["title"] == leaf["nom"] and data["blocks"][0] == {"t": "h", "text": "Fano sharti"}
    assert data["sources"] == [{"nom": "9-sinf", "betlar": [12]}]
    assert api.get("/v1/konspekt/9.9", headers=H).status_code == 404


def test_konspekt_limit_tugasa_toxtaydi(conn, cfg, monkeypatch):
    def busy(*a, **k):
        raise router.Busy(retry_after=3600)
    monkeypatch.setattr(tutor, "konspekt", busy)
    rep = tutor.konspekt_all(conn, cfg, ["1.2.1", "1.2.2"], sleep=lambda s: None)
    assert rep["yozildi"] == 0 and rep["qoldi"] == ["1.2.1", "1.2.2"]


def test_latex_oddiy_matnga():
    """09.12: model ba'zan formulani LaTeX da yozadi ($1 \cdot 2^4$) — sayt formulani chizmaydi, oddiy belgilarga aylanadi;
    kod bloki ichidagi $ belgisi o'zgarmaydi."""
    from ai_service.tutor import blocks, delatex
    assert delatex(r"$1 \cdot 2^4 + 0 \cdot 2^{3} = 22_{10}$") == "1 · 2⁴ + 0 · 2³ = 22₁₀"
    assert delatex(r"$\frac{a}{b} \le 5$ va $A \land \neg B$") == "(a)/(b) ≤ 5 va A ∧ ¬B"
    assert blocks("```\nx = $a$\n```")[0]["code"] == "x = $a$"
    assert blocks(r"Javob: $22_{10}$")[0]["text"] == "Javob: 22₁₀"

"""AI tutor RAG-first (20.12): mos darslik parchasi bo'lsa — modelsiz javob, aks holda LLM."""
from ai_service import search, tutor

CHUNK = ("Kodlash jadvallari haqida. ASCII (ingl. American Standard Code for Information Interchange) – xalqaro kodlash "
         "jadvali. ASCII lotin harflari va raqamlarni 8 bitli kod bilan ifodalaydi. Keyingi mavzu – Unicode.")


def _hit(cos, text=CHUNK):
    return {"id": 1, "text": text, "title": "Informatika_7", "page_from": 22, "page_to": 22, "cos": cos, "score": 0.03}


def _params(savol, **kw):
    return {"savol": savol, "tarix": [], "mavzu": "", "llm": False, **kw}


def test_mos_parcha_modelsiz_javob(monkeypatch, conn, cfg):
    monkeypatch.setattr(search, "search", lambda *a, **k: {"results": [_hit(0.72)], "mode": "hybrid"})
    r = tutor.ready(conn, cfg, _params("ASCII nima?"))
    assert r["tayyor"] == "darslik"
    assert "ASCII" in r["bloklar"][0]["text"]
    assert r["manbalar"] == [{"nom": "Informatika 7", "betlar": [22]}]


def test_kosinus_past_yoki_soz_yoq_bolsa_llm(monkeypatch, conn, cfg):
    monkeypatch.setattr(search, "search", lambda *a, **k: {"results": [_hit(0.60)], "mode": "hybrid"})
    assert tutor.ready(conn, cfg, _params("ASCII nima?")) is None
    monkeypatch.setattr(search, "search", lambda *a, **k: {"results": [_hit(0.80)], "mode": "hybrid"})
    assert tutor.ready(conn, cfg, _params("Excelda SUMM funksiyasi nima qiladi?")) is None


def test_suhbat_davomi_sonli_savol_va_batafsil_llm(monkeypatch, conn, cfg):
    calls = []
    monkeypatch.setattr(search, "search", lambda *a, **k: calls.append(1) or {"results": [_hit(0.9)], "mode": "hybrid"})
    assert tutor.ready(conn, cfg, _params("ASCII nima?", tarix=[{"role": "user", "text": "salom"}])) is None
    assert tutor.ready(conn, cfg, _params("ASCII nima?", llm=True)) is None
    assert tutor.ready(conn, cfg, _params("1 kilobayt necha bayt?")) is None
    assert calls == []                                   # qidiruv ham, model ham chaqirilmadi


def test_oqimda_tayyor_javob_model_chaqirmaydi(monkeypatch, conn, cfg, fake):
    monkeypatch.setattr(search, "search", lambda *a, **k: {"results": [_hit(0.75)], "mode": "hybrid"})
    out = "".join(tutor.sse(conn, cfg, {"kind": "javob", "params": _params("ASCII nima?"), "user_hash": "u"}))
    assert "event: bloklar" in out and '"tayyor": "darslik"' in out
    assert fake.calls == []


def test_parcha_oynasi_savol_sozlari_atrofida():
    long = ("Boshqa mavzu. " * 40) + CHUNK
    w = tutor._window(long, tutor._want("ASCII nima?"))
    assert "ASCII" in w and len(w) <= tutor.READY_CHARS


def test_batafsil_parametri_tekshiriladi():
    assert tutor.clean_params("javob", {"savol": "ASCII nima?", "llm": True})["llm"] is True
    assert tutor.clean_params("javob", {"savol": "ASCII nima?", "llm": "ha"})["llm"] is False

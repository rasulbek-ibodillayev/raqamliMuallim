"""13e: AI test savollari (format, tekshiruv, takror yo'q) va bosh mavzu konspekti."""
import json

import pytest

from ai_service import materials
from ai_service.ingest import embed

NO_SLEEP = {"sleep": lambda _s: None}

SINGLE = {"type": "single", "difficulty": "easy", "text": "1101_2 nechaga teng?", "data": {"options": ["11", "13", "15", "12"]},
          "answer": {"keys": [1]}, "explanation": "8+4+1 = 13"}
MULTI = {"type": "multiple", "text": "Qaysilari 2 ning darajasi?", "data": {"options": ["8", "12", "16", "24"]},
         "answer": {"keys": [2, 0]}}
OPEN = {"type": "open", "difficulty": "hard", "text": "2^10 = ?", "data": {}, "answer": {"value": "1024", "accept": ["1 024"]}}
MATCH = {"type": "matching", "text": "Moslang", "data": {"left": ["2", "8", "16"], "right": ["o'n oltilik", "ikkilik", "sakkizlik"]},
         "answer": {"pairs": [1, 2, 0]}}


def test_savol_formati():
    s = materials.check_question(SINGLE)
    assert s["text"] == "1101₂ nechaga teng?" and s["answer"] == {"keys": [1]} and s["difficulty"] == "easy"
    assert materials.check_question(MULTI)["answer"]["keys"] == [0, 2] and materials.check_question(MULTI)["difficulty"] == "medium"
    assert materials.check_question(OPEN)["answer"] == {"value": "1024", "accept": ["1 024", "1024"]}
    assert materials.check_question(MATCH)["data"]["left"] == ["2", "8", "16"]
    bad = [SINGLE | {"answer": {"keys": [0, 1]}}, SINGLE | {"data": {"options": ["1", "1", "2", "3"]}},
           MULTI | {"answer": {"keys": [1]}}, OPEN | {"answer": {"value": " "}},
           MATCH | {"answer": {"pairs": [0, 0, 1]}}, SINGLE | {"type": "essay"}]
    assert all(materials.check_question(b) is None for b in bad)
    code = materials.check_question(SINGLE | {"data": {"options": ["x*2", "2*3", "a", "b"], "code": "x = 2*3"}})
    assert code["data"]["options"][:2] == ["x*2", "2*3"] and code["data"]["code"] == "x = 2*3"   # kod buzilmaydi


@pytest.mark.parametrize("q, raw, want", [
    (SINGLE, ["B"], True), (SINGLE, "A", False), (MULTI, ["A", "C"], True), (MULTI, ["C"], False),
    (OPEN, "1024.", True), (OPEN, "1 024", True), (OPEN, "1000", False),
    (MATCH, ["b", "c", "a"], True), (MATCH, "b, a, c", False), (SINGLE, None, None),
])
def test_tekshiruvchi_javobi(q, raw, want):
    assert materials.agrees(materials.check_question(q), raw) is want


def test_moslashtirish_kalitsiz_korinadi():
    text = materials.render(materials.check_question(MATCH))
    assert "1) 2" in text and "a) o'n oltilik" in text and "pairs" not in text


def _answer(n, javob):
    return {"n": n, "javob": javob}


def test_savollar_tekshiruv_bilan_va_takrorlanmaydi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    gen = cfg.targets[cfg.profiles["quality"][0]]                         # gemini oilasi
    check = cfg.targets["groq-gpt-oss"].model                              # boshqa oila — tekshiruvchi
    fake.on(gen.model, json.dumps({"savollar": [SINGLE, OPEN, SINGLE | {"answer": {"keys": [9]}}]}, ensure_ascii=False))
    fake.on(check, json.dumps({"javoblar": [_answer(1, ["B"]), _answer(2, "1000")]}))
    rep = materials.questions_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)
    assert {k: rep[k] for k in ("jami", "darslar", "tuzildi", "yaroqsiz", "tayyor", "muammoli", "tekshirilmadi")} ==         {"jami": 1, "darslar": 1, "tuzildi": 2, "yaroqsiz": 1, "tayyor": 1, "muammoli": 1, "tekshirilmadi": 0}
    rows = {r["question"]["type"]: r for r in conn.execute("SELECT * FROM ai_savollar")}
    assert rows["single"]["verdict"] == "tayyor" and rows["open"]["verdict"] == "muammoli"
    assert rows["open"]["check_answer"] == "1000" and rows["single"]["check_target"] == "groq-gpt-oss"
    assert "1101₂" in fake.last_messages[1]["content"] and "keys" not in fake.last_messages[1]["content"]
    # Dars savollari bor — qayta so'ralmaydi
    assert materials.questions_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)["jami"] == 0


KONSPEKT = {
    "umumiy": "Sanoq sistemalari sonlarni yozish usullari.",
    "xarita": "mindmap\n  root((Sanoq sistemalari))\n    Ikkilik\n    O'n oltilik",
    "bolimlar": [{"sarlavha": "Ikkilik", "fikrlar": ["0 va 1", "2 ning darajalari"], "formula": "1101_2 = 13"},
                 {"sarlavha": "Bo'sh", "fikrlar": []}],
    "jadvallar": [{"sarlavha": "Asoslar", "ustunlar": ["Asos", "Raqamlar"], "qatorlar": [["2", "0–1"], ["16", "0–F"]]}],
    "chizmalar": [{"sarlavha": "O'tkazish", "izoh": "10 dan 2 ga", "mermaid": "flowchart TD\n A[\"Son\"] --> B[\"2 ga bo'l\"]"},
                  {"sarlavha": "Noto'g'ri", "mermaid": "A -> B"}],
    "usullar": [{"masala": "10 → 2", "qadamlar": ["2 ga bo'l", "qoldiqlarni teskari yoz"]}],
    "xatolar": ["Qoldiqlarni teskari yozmaslik"],
    "takrorlash": [{"savol": "2^5?", "javob": "32"}],
}


def test_mavzu_konspekti_bloklari():
    c = materials.validate_konspekt(KONSPEKT)
    assert len(c["bolimlar"]) == 1 and len(c["chizmalar"]) == 1 and c["bolimlar"][0]["formula"] == "1101₂ = 13"
    kinds = [b["kind"] for b in materials.konspekt_blocks(c)]
    assert kinds == ["callout", "mermaid", "text", "table", "mermaid", "callout", "callout", "text"]
    with pytest.raises(ValueError):
        materials.validate_konspekt(KONSPEKT | {"xatolar": []})


def test_mavzu_konspektini_yozish(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    conn.execute("INSERT INTO ai_darslar (lesson_code, topic_code, leaf_code, title, level, content, blocks, target, "
                 "prompt_version) VALUES ('1.2.1a.03', '1.2.1a', '1.2.1', 'Ikkilik', 1, %s, '[]', 't', 'dars_v1')",
                 (json.dumps({"maqsad": "Ikkilikni o'rganish.", "xulosa": ["2 ning darajalari muhim"]}),))
    fake.on(cfg.targets[cfg.profiles["quality"][0]].model, json.dumps(KONSPEKT, ensure_ascii=False))
    rep = materials.konspekt_all(conn, cfg, codes=["1.2.1a"], **NO_SLEEP)
    assert rep == {"jami": 1, "yozildi": 1, "xato": [], "qoldi": [], "darslarni_kutmoqda": 0}
    sent = fake.last_messages[1]["content"]
    assert "1.2.1a.03 Ikkilik sanoq sistemasi (daraja 1): Ikkilikni o'rganish. Xulosa: 2 ning darajalari muhim" in sent
    assert "1.2.1a.07 O'n oltilik sanoq sistemasi" in sent                  # draft yo'q dars — katalog mazmuni bilan
    row = conn.execute("SELECT * FROM ai_mavzu_konspekt").fetchone()
    assert row["topic_code"] == "1.2.1a" and row["blocks"][1]["kind"] == "mermaid"
    assert materials.konspekt_all(conn, cfg, codes=["1.2.1a"], **NO_SLEEP)["jami"] == 0


def test_oqilmagan_tekshiruv_keyin_qayta_tekshiriladi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    gen, check = cfg.targets[cfg.profiles["quality"][0]].model, cfg.targets["groq-gpt-oss"].model
    fake.on(gen, json.dumps({"savollar": [SINGLE, OPEN]}, ensure_ascii=False))
    fake.on(check, json.dumps({"javoblar": [{"n": "1", "javob": ["B"]}]}))      # 2-savolga javob yo'q, n — satr
    rep = materials.questions_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)
    assert rep["tayyor"] == 1 and rep["tekshirilmadi"] == 1
    fake.on(check, json.dumps({"javoblar": [{"n": 1, "javob": "1024"}]}))
    rep = materials.questions_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)   # yangi dars yo'q, lekin qayta tekshiruv
    assert rep["jami"] == 0 and rep["qayta_tekshirildi"] == {"tayyor": 1, "muammoli": 0, "tekshirilmadi": 0}
    assert {r["verdict"] for r in conn.execute("SELECT verdict FROM ai_savollar")} == {"tayyor"}


def test_qoralamalar_api(api, conn):
    from ai_service.tests.conftest import API_KEY
    h = {"X-Api-Key": API_KEY}
    conn.execute("INSERT INTO ai_darslar (lesson_code, topic_code, leaf_code, title, level, content, blocks, target, "
                 "prompt_version) VALUES ('1.2.1a.03', '1.2.1a', '1.2.1', 'Ikkilik', 1, '{}', %s, 't', 'dars_v1')",
                 (json.dumps([{"kind": "text", "data": {"body": "Matn"}}]),))
    conn.execute("INSERT INTO ai_mavzu_konspekt (topic_code, title, content, blocks, target, prompt_version) "
                 "VALUES ('1.2.1a', 'Sanoq', '{}', '[]', 't', 'mavzu_konspekt_v1')")
    for i, verdict in enumerate(("tayyor", "muammoli", "muammoli")):
        conn.execute("INSERT INTO ai_savollar (lesson_code, topic_code, sig, question, target, verdict, prompt_version) "
                     "VALUES ('1.2.1a.03', '1.2.1a', %s, %s, 't', %s, 'p')",
                     (str(i) * 64, json.dumps(SINGLE, ensure_ascii=False), verdict))
    assert api.get("/v1/qoralama/1.2.1a").status_code == 401
    d = api.get("/v1/qoralama/1.2.1a", headers=h).get_json()
    assert [x["lesson_code"] for x in d["darslar"]] == ["1.2.1a.03"] and d["darslar"][0]["blocks"][0]["kind"] == "text"
    assert d["konspekt"]["title"] == "Sanoq" and d["savollar"] == {"tayyor": 1, "muammoli": 2}
    assert api.get("/v1/qoralama/9.9", headers=h).get_json() == {"topic_code": "9.9", "darslar": [], "konspekt": None,
                                                                  "savollar": {}}
    rows = api.get("/v1/savollar?dan=1&soni=1", headers=h).get_json()["savollar"]
    assert [r["id"] for r in rows] == [2] and rows[0]["question"]["type"] == "single"
    assert api.get("/v1/savollar?id=1,3", headers=h).get_json()["hukm"].keys() == {"1", "3"}
    assert api.get("/v1/savollar?id=x", headers=h).status_code == 400


def test_chizma_api(api, monkeypatch):
    from ai_service import diagrams
    from ai_service.tests.conftest import API_KEY
    h = {"X-Api-Key": API_KEY}

    def fake(code):
        if "xato" in code:
            raise diagrams.RenderError("Parse error")
        return "<svg>ok</svg>"
    monkeypatch.setattr(diagrams, "render", fake)
    assert api.post("/v1/chizma", headers=h, json={"code": "graph TD; A-->B"}).get_json() == {"svg": "<svg>ok</svg>"}
    r = api.post("/v1/chizma", headers=h, json={"code": "xato"})
    assert r.status_code == 422 and r.get_json()["xato"] == "Parse error"
    assert api.post("/v1/chizma", headers=h, json={"code": ""}).status_code == 400
    assert api.post("/v1/chizma", json={"code": "graph TD"}).status_code == 401


def test_qoralamasiz_dars_va_mavzu_kutadi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    conn.execute("INSERT INTO ai_darslar (lesson_code, topic_code, leaf_code, title, level, content, blocks, target, "
                 "prompt_version) VALUES ('1.1.01', '1.1', '1.1', 'D', 1, '{}', '[]', 't', 'dars_v1')")
    fake.on(cfg.targets[cfg.profiles["quality"][0]].model, json.dumps({"savollar": [SINGLE]}, ensure_ascii=False))
    rep = materials.questions_all(conn, cfg, **NO_SLEEP)                  # faqat qoralamasi bor 1.1.01
    assert rep["jami"] == 1 and {r["lesson_code"] for r in conn.execute("SELECT lesson_code FROM ai_savollar")} == {"1.1.01"}
    rep = materials.konspekt_all(conn, cfg, **NO_SLEEP)                   # hech bir mavzuning hamma darsi yo'q
    assert rep["jami"] == 0 and rep["darslarni_kutmoqda"] == 40


def test_tur_savollari_shakl_qoidasi_va_tekshiruv(conn, cfg, fake):
    """09.12: dars oqimi turi uchun savollar — faqat single (4 variant) yoki ochiq (butun son / ≤ 3 belgi; kasr son — olinmaydi), tekshiruv bilan."""
    gen = cfg.targets[cfg.profiles["quality"][0]]
    check = cfg.targets["groq-gpt-oss"].model
    long_open = OPEN | {"answer": {"value": "operativ xotira"}}                 # uzun ochiq javob — olinmaydi
    real_open = OPEN | {"answer": {"value": "2,5"}}                             # kasr son — yopiq bo‘lishi kerak (22.12)
    fake.on(gen.model, json.dumps({"savollar": [SINGLE, OPEN, long_open, real_open, MULTI]}, ensure_ascii=False))
    fake.on(check, json.dumps({"javoblar": [_answer(1, ["B"]), _answer(2, "1024")]}))
    rows = materials.write_type_questions(conn, cfg, {"lesson_code": "1.2.1a.03", "topic_code": "1.2.1a", "tur": "Ikkilikdan o'nlikka",
                                                     "kind": "hisob", "namunalar": ["101₂ = ? Javob: 5"], "bor": ["Eski savol"], "soni": 4},
                                          {"last": 0.0, "interval": 0.0}, sleep=lambda s: None)
    assert [(r["question"]["type"], r["verdict"]) for r in rows] == [("single", "tayyor"), ("open", "tayyor")]
    assert rows[0]["lesson_code"] == "1.2.1a.03" and rows[0]["topic_code"] == "1.2.1a"

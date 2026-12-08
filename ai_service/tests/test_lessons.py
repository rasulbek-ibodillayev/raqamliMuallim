"""13e: dars qoralamalari — katalog tartibi, javobni tekshirish, sayt bloklari, kontekst, davom etish."""
import json

import pytest

from ai_service import lessons
from ai_service.ingest import embed

NO_SLEEP = {"sleep": lambda _s: None}


def _good(**over):
    q = {"savol": "11₂ = ?", "variantlar": ["1", "2", "3"], "togri": 2, "izohlar": ["a", "b", "2 + 1"]}
    data = {
        "maqsadlar": ["Ikkilik sonni o'nlikka o'tkaza olasiz", "Razryad vaznini topa olasiz"],
        "takrorlash": {"savol": "Asos nima?", "variantlar": ["Raqamlar soni", "Eng katta raqam", "Bilmayman"], "togri": 0},
        "bashorat": {"savol": "101₂ = ?", "variantlar": ["5", "101", "3"], "togri": 0, "izohlar": ["x", "y", "z"]},
        "masala_turlari": ["2 → 10", "10 → 2"],
        "bolaklar": [{"sarlavha": "2 ning darajalari", "matn": "Har razryad 2 ning darajasi.", "diqqat": "O'ngdan sanang",
                      "korgazma": {"tur": "jadval", "sarlavha": "Darajalar", "ustunlar": ["n", "2^n"],
                                   "qatorlar": [["3", "8"], ["10", "1024", "ortiqcha"]]},
                      "tekshiruv": q},
                     {"sarlavha": "", "matn": "  "},
                     {"sarlavha": "Kod", "matn": "Sxema", "korgazma": {"tur": "sxema", "mermaid": "A --> B"},
                      "tekshiruv": {"savol": "Takror", "variantlar": ["1", "1", "2"], "togri": 0}}],
        "bashorat_javobi": "101₂ = 5",
        "namunalar": [{"sarlavha": "Yoyish", "shart": "101₂ = ?", "qadamlar": [{"nom": "1-qadam: yoyish", "matn": "1·4 + 0·2 + 1·1"}],
                       "kod": None, "javob": "5", "kuzatish": {"ustunlar": ["razryad", "qiymat"], "qatorlar": [["2", "4"]]},
                       "nega": {"savol": "Nega 4?", "javob": "2^2 = 4"}}],
        "xatoli_namuna": {"shart": "Xatoni toping", "yechim": "101₂ = 1·2 + 0·1 + 1·0 = 2", "izoh": "Darajalar noto'g'ri"},
        "yarim": [{"bosqich": "A", "shart": "To'ldiring", "matn": "110₂ = 4 + 2 + [[0]] = [[6]]", "tanlov": [["0", "1"], ["6", "5", "7"]]},
                  {"bosqich": "B", "shart": "Bo'sh joy yo'q", "matn": "110₂ = 6"},
                  {"bosqich": "C", "shart": "O'zingiz", "matn": "1-qadam: yoying\n2-qadam: qo'shing", "javob": "1·8 + 1 = 9"}],
        "tartib": {"shart": "Tartiblang", "qatorlar": ["s = 0", "for i in range(n):", "    s += i"], "til": "python"},
        "amaliyot": [{"daraja": 2, "shart": "1010₂ = ?", "javob": "10", "qabul": ["10₁₀"], "maslahatlar": ["h1", "h2", "h3"],
                      "xatolar": [{"javob": "5", "sabab": "Oxirgi razryad tushib qolgan"}], "yechim": "8 + 2 = 10"},
                     {"daraja": 1, "shart": "11₂ = ?", "javob": "3"},
                     {"shart": "Javobsiz"}],
        "xatolar": ["O'ngdan chapga emas, chapdan o'ngga darajalash"],
        "xulosa": ["a", "b", "c"],
    }
    return data | over


def test_katalog_tartibi_va_qoshnilar():
    cat = lessons.catalog()
    assert cat[0]["kod"] == "1.1.01" and cat[0]["oldingi"] is None
    by = {l["kod"]: l for l in cat}
    assert by["1.2.1a.04"]["oldingi"] == by["1.2.1a.03"]["nom"] and by["1.2.1a.04"]["barg"] == "1.2.1"
    assert by["12.0.03"]["barg"] == "12.2"                                  # birlashtirilgan bosh mavzu
    order = [l["mavzu"] for l in cat]
    assert order.index("3.1.1") < order.index("5.3.1a") < order.index("2.1")  # o'qish bosqichi tartibi


def test_tekshirish_yaroqsizini_tashlaydi():
    c = lessons.validate(_good())
    assert len(c["bolaklar"]) == 2 and c["bolaklar"][0]["tekshiruv"]["izohlar"][2] == "2 + 1"
    assert c["bolaklar"][1]["korgazma"] is None and c["bolaklar"][1]["tekshiruv"] is None   # mermaid emas, takror variant
    assert c["bolaklar"][0]["korgazma"]["qatorlar"] == [["3", "8"], ["10", "1024"]]
    assert "izohlar" not in c["bashorat"] and "izohlar" not in c["takrorlash"]
    assert [h["bosqich"] for h in c["yarim"]] == ["A", "C"] and c["yarim"][0]["tanlov"] == [["0", "1"], ["6", "5", "7"]]
    assert [t["daraja"] for t in c["amaliyot"]] == [2, 1]
    for key in ("maqsadlar", "namunalar", "amaliyot"):
        with pytest.raises(lessons.BadLesson):
            lessons.validate(_good(**{key: []}))
    bad = _good(yarim=[{"bosqich": "A", "matn": "x = [[1]]", "tanlov": [["2", "3"]]}])   # to'g'ri javob variantlarda yo'q
    assert "tanlov" not in lessons.validate(bad)["yarim"][0]


def test_sayt_bloklari():
    blocks = lessons.to_blocks(lessons.validate(_good()))
    kinds = [(b["kind"], b["data"].get("type") or b["data"].get("title")) for b in blocks]
    assert kinds == [("callout", "Dars maqsadi"), ("quiz", "choice"), ("quiz", "choice"), ("text", "2 ning darajalari"),
                     ("callout", "Diqqat!"), ("table", "Darajalar"), ("quiz", "choice"), ("text", "Kod"),
                     ("callout", "Bashorat savoliga javob"), ("text", "Namuna 1: Yoyish"), ("table", "Namuna 1: kuzatish jadvali"),
                     ("quiz", "self"), ("quiz", "self"), ("quiz", "fill"), ("quiz", "self"), ("quiz", "order"),
                     ("quiz", "task"), ("quiz", "task"), ("callout", "Tipik xatolar"), ("text", "Xulosa")]
    assert "• Ikkilik sonni" in blocks[0]["data"]["body"] and "masala turlari: 2 → 10; 10 → 2" in blocks[0]["data"]["body"]
    assert blocks[2]["data"] | {} == {"type": "choice", "title": "Bashorat qiling", "question": "101₂ = ?",
                                      "options": ["5", "101", "3"], "answer": 0, "idk": True, "later": True}
    assert blocks[6]["data"]["why"] == ["a", "b", "2 + 1"]
    assert "1-qadam: yoyish — 1·4" in blocks[9]["data"]["body"] and "Javob: 5" in blocks[9]["data"]["body"]
    assert blocks[13]["data"]["choices"] == [["0", "1"], ["6", "5", "7"]]
    assert blocks[16]["data"]["level"] == 1 and blocks[17]["data"]["errors"] == [{"answer": "5", "why": "Oxirgi razryad tushib qolgan"}]


def _setup(conn):
    src = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status, session_kind) VALUES "
                       "('a/1', 'Attestatsiya', 'att', 'x', 'attestatsiya_savollari', 'done', 'attestatsiya') RETURNING id"
                       ).fetchone()["id"]
    book = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status) VALUES "
                        "('d/1', 'Informatika 8', 'darslik', 'y', 'darslik', 'done') RETURNING id").fetchone()["id"]
    text = "Ikkilik sanoq sistemasi: sonni o'nlikka o'tkazish uchun razryadlar 2 ning darajalariga ko'paytiriladi"
    conn.execute("INSERT INTO rag_chunks (source_id, position, page_from, text, text_norm, topic_code) "
                 "VALUES (%s, 0, 14, %s, lower(%s), '1.2.1')", (book, text, text))
    q = conn.execute("INSERT INTO src_questions (text_hash, qtype, text, options, answer, topic_code, lesson_code) VALUES "
                     "(%s, 'single', '101101₂ sonini o''nlikka o''tkazing', %s, %s, '1.2.1', '1.2.1a.03') RETURNING id",
                     ("q" * 64, json.dumps(["45", "44", "46", "43"]), json.dumps({"keys": [0]}))).fetchone()["id"]
    conn.execute("INSERT INTO src_question_occurrences (question_id, source_id, raw) VALUES (%s, %s, '')", (q, src))
    conn.execute("INSERT INTO ai_konspekt (topic_code, catalog_version, title, blocks, target, prompt_version) VALUES "
                 "('1.2.1', '2025', 'Sanoq', %s, 't', 'konspekt_v1')",
                 (json.dumps([{"t": "p", "text": "Pozitsion sistemada razryad vazni asosga bog'liq."}]),))


def test_yozish_kontekst_va_davom_etish(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    _setup(conn)
    model = cfg.targets[cfg.profiles["quality"][0]].model
    fake.on(model, json.dumps(_good(), ensure_ascii=False))
    rep = lessons.write_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)
    assert rep == {"jami": 1, "yozildi": 1, "xato": [], "qoldi": []}
    sent = fake.last_messages[1]["content"]
    assert "Dars: 1.2.1a.03 Ikkilik sanoq sistemasi" in sent and "Oldingi dars: Sonning yoyilgan shakli" in sent
    assert "05. Sakkizlik sanoq sistemasi" in sent                          # dars chegarasi: bosh mavzu darslari
    assert "razryad vazni asosga" in sent and "[Informatika 8, 14-bet]" in sent
    assert "Shu darsga oid savollar" in sent and "[attestatsiya] 101101₂" in sent and "Javob: A" in sent
    row = conn.execute("SELECT * FROM ai_darslar WHERE lesson_code = '1.2.1a.03'").fetchone()
    assert row["topic_code"] == "1.2.1a" and row["leaf_code"] == "1.2.1" and row["level"] == 1
    assert row["sources"] == [{"nom": "Informatika 8", "betlar": [14]}] and row["blocks"][-1]["data"]["title"] == "Xulosa"

    calls = len(fake.calls)
    assert lessons.write_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)["jami"] == 0 and len(fake.calls) == calls

    fake.on(model, json.dumps(_good(amaliyot=[]), ensure_ascii=False))
    assert lessons.write_all(conn, cfg, codes=["1.2.1a.04"], **NO_SLEEP)["xato"] == ["1.2.1a.04"]


def test_provayder_ishlamasa_qolgani_saqlanadi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    rep = lessons.write_all(conn, cfg, topic="1.1", n=2, **NO_SLEEP)       # skript yo'q — hamma bo'g'in 503
    assert rep["yozildi"] == 0 and rep["qoldi"] == ["1.1.01", "1.1.02"]


@pytest.mark.parametrize("raw, want", [
    ("13_10 sonini", "13₁₀ sonini"), ("1101_2 = 1*2^3", "1101₂ = 1 · 2^3"), ("2F_16 va 17_{8}", "2F₁₆ va 17₈"),
    ("my_var_2 o'zgaruvchi", "my_var_2 o'zgaruvchi"), ("a_1 indeks", "a_1 indeks"),
])
def test_matnda_sanoq_indeksi_va_kopaytirish(raw, want):
    assert lessons.prose(raw) == want


def test_darslar_katalogi_spetsifikatsiya_versiyasi_emas():
    from ai_service.ingest import spec
    assert spec.current_version() == "2025" and "bolimlar" in spec.catalog()

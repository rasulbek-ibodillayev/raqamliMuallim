"""13e: dars qoralamalari — katalog tartibi, javobni tekshirish, sayt bloklari, kontekst, davom etish."""
import json

import pytest

from ai_service import lessons
from ai_service.ingest import embed

NO_SLEEP = {"sleep": lambda _s: None}


def _good(**over):
    data = {
        "maqsad": "Ikkilik sonni o'nlikka o'tkaza olasiz.",
        "kirish_savoli": "Sanoq sistemasining asosi nima?",
        "tushuntirish": [{"sarlavha": "2 ning darajalari", "matn": "Har razryad 2 ning darajasi."},
                         {"sarlavha": "", "matn": "  "}],
        "korgazma": {"tur": "jadval", "sarlavha": "Darajalar", "ustunlar": ["n", "2^n"], "qatorlar": [["3", "8"], ["10", "1024", "ortiqcha"]]},
        "misollar": [{"shart": "101₂ = ?", "yechim": ["1·4 + 0·2 + 1·1", "= 5"], "javob": "5"}],
        "mashq": [{"savol": "11₂ = ?", "variantlar": ["1", "2", "3", "4"], "togri": 2, "izoh": "2 + 1"},
                  {"savol": "Takror variant", "variantlar": ["1", "1", "2", "3"], "togri": 0},
                  {"savol": "Indeks chegaradan tashqari", "variantlar": ["1", "2", "3", "4"], "togri": 7}],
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
    assert len(c["tushuntirish"]) == 1 and len(c["mashq"]) == 1 and c["mashq"][0]["togri"] == 2
    assert c["korgazma"]["qatorlar"] == [["3", "8"], ["10", "1024"]]
    assert lessons.validate(_good(korgazma={"tur": "sxema", "mermaid": "A --> B"}))["korgazma"] is None   # mermaid emas
    with pytest.raises(lessons.BadLesson):
        lessons.validate(_good(mashq=[]))


def test_sayt_bloklari():
    blocks = lessons.to_blocks(lessons.validate(_good()))
    kinds = [b["kind"] for b in blocks]
    assert kinds == ["callout", "text", "table", "callout", "callout", "text", "quiz"]
    assert "Eslab ko'ring" in blocks[0]["data"]["body"] and blocks[2]["data"]["head"] == ["n", "2^n"]
    assert "1. 1·4" in blocks[3]["data"]["body"] and "Javob: 5" in blocks[3]["data"]["body"]
    assert blocks[-1]["data"] == {"question": "11₂ = ?", "options": ["1", "2", "3", "4"], "answer": 2}


def _setup(conn):
    src = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status, session_kind) VALUES "
                       "('a/1', 'Attestatsiya', 'att', 'x', 'attestatsiya_savollari', 'done', 'attestatsiya') RETURNING id"
                       ).fetchone()["id"]
    book = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status) VALUES "
                        "('d/1', 'Informatika 8', 'darslik', 'y', 'darslik', 'done') RETURNING id").fetchone()["id"]
    text = "Ikkilik sanoq sistemasi: sonni o'nlikka o'tkazish uchun razryadlar 2 ning darajalariga ko'paytiriladi"
    conn.execute("INSERT INTO rag_chunks (source_id, position, page_from, text, text_norm, topic_code) "
                 "VALUES (%s, 0, 14, %s, lower(%s), '1.2.1')", (book, text, text))
    q = conn.execute("INSERT INTO src_questions (text_hash, qtype, text, options, topic_code) VALUES "
                     "(%s, 'single', '101101₂ sonini o''nlikka o''tkazing', %s, '1.2.1') RETURNING id",
                     ("q" * 64, json.dumps(["45", "44", "46", "43"]))).fetchone()["id"]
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
    assert "razryad vazni asosga" in sent and "[Informatika 8, 14-bet]" in sent and "101101₂" in sent
    row = conn.execute("SELECT * FROM ai_darslar WHERE lesson_code = '1.2.1a.03'").fetchone()
    assert row["topic_code"] == "1.2.1a" and row["leaf_code"] == "1.2.1" and row["level"] == 1
    assert row["sources"] == [{"nom": "Informatika 8", "betlar": [14]}] and row["blocks"][-1]["kind"] == "quiz"

    calls = len(fake.calls)
    assert lessons.write_all(conn, cfg, codes=["1.2.1a.03"], **NO_SLEEP)["jami"] == 0 and len(fake.calls) == calls

    fake.on(model, json.dumps(_good(mashq=[]), ensure_ascii=False))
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

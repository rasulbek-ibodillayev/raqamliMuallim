"""RAG baseline: namuna tanlash, kalit sizmasligi (faqat bilim manbalari), hisobot."""
import json

from ai_service import baseline
from ai_service.ingest import embed


def _source(conn, folder: str, title: str) -> int:
    return conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status) VALUES (%s, %s, %s, %s, %s, 'done') "
                        "RETURNING id", (f"{folder}/{title}", title, folder, title * 8, folder)).fetchone()["id"]


def _question(conn, h: str, src: int, flags=(), topic="1.2.1", key=1):
    qid = conn.execute("INSERT INTO src_questions (text_hash, qtype, text, options, answer, topic_code, flags) "
                       "VALUES (%s, 'single', %s, %s, %s, %s, %s) RETURNING id",
                       (h * 64, f"Savol {h}: bayt necha bit?", json.dumps(["8", "4", "2", "1"]),
                        json.dumps({"keys": [key]}), topic, list(flags))).fetchone()["id"]
    conn.execute("INSERT INTO src_question_occurrences (question_id, source_id, raw) VALUES (%s, %s, '')", (qid, src))


def test_bilim_papkalari():
    assert set(baseline.knowledge_folders()) == {"darslik", "spetsifikatsiya"}


def test_namuna_nuqsonli_va_tashqi_savollarsiz(conn):
    att, other = _source(conn, "attestatsiya_savollari", "a"), _source(conn, "namunaviy_savollar", "b")
    _question(conn, "a", att)
    _question(conn, "b", other)
    _question(conn, "c", att, flags=["key_conflict"])
    _question(conn, "d", other, topic="P.1")
    got = baseline.sample(conn, 4)
    assert sorted((r["text"][6], r["att"]) for r in got) == [("a", True), ("b", False)]


def test_ishga_tushirish_va_kalit_sizmasligi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)          # faqat matn qidiruvi
    att, book = _source(conn, "attestatsiya_savollari", "a"), _source(conn, "darslik", "kitob")
    _question(conn, "a", att)
    for src, text in [(att, "Savol a: bayt necha bit? Javob: B"), (book, "Savol a bayt necha bit: bayt 8 bitdan iborat")]:
        conn.execute("INSERT INTO rag_chunks (source_id, position, text, text_norm) VALUES (%s, 0, %s, lower(%s))",
                     (src, text, text))
    model = cfg.profiles["fast"][0]
    target = cfg.targets[model].model
    fake.on(target, '{"izoh": "-", "javob": "A"}', '{"izoh": "-", "javob": "B"}')
    rep = baseline.run(conn, cfg, n=2, model=model)
    assert rep["manbasiz"]["foiz"] == 0 and rep["rag"]["foiz"] == 100 and rep["rag_yordam"] == 1
    rag_prompt = fake.last_messages[1]["content"]
    assert "kitob" in rag_prompt and "Javob: B" not in rag_prompt           # savol bazasi parchasi berilmaydi
    md = baseline.markdown(rep)
    assert "| Hammasi | 0.0% (0/1) | 100.0% (1/1) |" in md

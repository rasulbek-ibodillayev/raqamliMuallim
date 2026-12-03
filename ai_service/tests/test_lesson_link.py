"""13e: eski savollarni darsga bog'lash — katalog sinxroni, hub tuzatishi, hisobot."""
import json

from ai_service import lesson_link
from ai_service.ingest import embed


def vec(*hot: tuple[int, float]) -> str:
    v = [0.0] * 1024
    for i, x in hot:
        v[i] = x
    return embed.vector_literal(v)


def _question(conn, h, text, emb, leaf="1.2.1", att=True, src=None):
    qid = conn.execute("INSERT INTO src_questions (text_hash, qtype, text, topic_code, embedding) VALUES "
                       "(%s, 'single', %s, %s, %s::halfvec) RETURNING id", (h * 64, text, leaf, emb)).fetchone()["id"]
    if att:
        conn.execute("INSERT INTO src_question_occurrences (question_id, source_id, raw) VALUES (%s, %s, '')", (qid, src))
    return qid


def test_sinxron_matn_ozgarsa_embedding_ochadi(conn):
    assert lesson_link.sync(conn) > 250
    conn.execute("UPDATE catalog_lessons SET embedding = %s::halfvec", (vec((0, 1.0)),))
    assert lesson_link.sync(conn) == 0                                    # o'zgarish yo'q — embedding qoladi
    conn.execute("UPDATE catalog_lessons SET text_hash = repeat('0', 64) WHERE code = '1.2.1a.03'")
    assert lesson_link.sync(conn) == 1


def test_boglash_va_hisobot(conn):
    lesson_link.sync(conn)
    src = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status, session, session_kind) "
                       "VALUES ('a', 'A', 'att', 'x', 'attestatsiya_savollari', 'done', '2026-10', 'attestatsiya') "
                       "RETURNING id").fetchone()["id"]
    # 1.2.1 bargidagi hamma darsga o'rtacha yaqinlik; 03 (ikkilik) va 07 (o'n oltilik) — o'z yo'nalishida
    conn.execute("UPDATE catalog_lessons SET embedding = %s::halfvec WHERE leaf_code = '1.2.1'", (vec((0, 1.0)),))
    conn.execute("UPDATE catalog_lessons SET embedding = %s::halfvec WHERE code = '1.2.1a.03'", (vec((0, 0.6), (1, 0.8)),))
    conn.execute("UPDATE catalog_lessons SET embedding = %s::halfvec WHERE code = '1.2.1a.07'", (vec((0, 0.6), (2, 0.8)),))
    q_bin = _question(conn, "a", "1101(2) sonini o'nlikka o'tkazing", vec((0, 0.6), (1, 0.8)), src=src)
    q_hex = _question(conn, "b", "2F(16) nechaga teng", vec((0, 0.6), (2, 0.8)), src=src)
    q_other = _question(conn, "c", "Pedagogik mahorat", vec((3, 1.0)), leaf="P.1", src=src)
    assert lesson_link.link(conn) == {"boglandi": 2}
    got = {r["id"]: r for r in conn.execute("SELECT id, lesson_code, lesson_cos FROM src_questions")}
    assert got[q_bin]["lesson_code"] == "1.2.1a.03" and got[q_hex]["lesson_code"] == "1.2.1a.07"
    assert got[q_other]["lesson_code"] is None and got[q_bin]["lesson_cos"] > 0.99
    st = lesson_link.stats(conn)
    assert st["1.2.1a.03"]["att"] == 1 and st["1.2.1a.03"]["recent"] == 1
    md = lesson_link.markdown(conn)
    assert "| 1.2.1a.03 Ikkilik sanoq sistemasi | 1 | AE | 1 | 1 | 1 | 0 |" in md
    assert "Eng zaif bog'langan" in md and "2F(16)" in md


def test_hub_tuzatishi():
    # Umumiy dars (o'rtacha yaqinligi yuqori) xom kosinus biroz katta bo'lsa ham tanlanmaydi
    code, _ = lesson_link.choose({"umumiy": 0.80, "aniq": 0.78}, {"umumiy": 0.75, "aniq": 0.60}, set(), {})
    assert code == "aniq"
    code, _ = lesson_link.choose({"a": 0.70, "b": 0.70}, {}, {"ikkili"}, {"b": {"ikkili"}})
    assert code == "b"                                                    # dars nomidagi so'z — bonus


def test_til_modeli_attestatsiya_savollarini_boglaydi(conn, cfg, fake):
    lesson_link.sync(conn)
    src = conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status, session, session_kind) "
                       "VALUES ('a', 'A', 'att', 'x', 'attestatsiya_savollari', 'done', '2026-10', 'attestatsiya') "
                       "RETURNING id").fetchone()["id"]
    conn.execute("UPDATE catalog_lessons SET embedding = %s::halfvec WHERE leaf_code = '1.2.1'", (vec((0, 1.0)),))
    q1 = _question(conn, "a", "1101(2) = ?", vec((0, 1.0)), src=src)
    q2 = _question(conn, "b", "MP3 qanday siqadi?", vec((0, 1.0)), src=src)
    q3 = _question(conn, "c", "Attestatsiyada emas", vec((0, 1.0)), att=False)
    lesson_link.link(conn)
    fake.on(cfg.targets["groq-gpt-oss"].model,
            json.dumps({"natijalar": [{"n": "1", "dars": 3}, {"n": 2, "dars": 0, "mavzu": "MP3 siqish turi"}]}))
    rep = lesson_link.classify(conn, cfg, sleep=lambda _s: None)
    assert rep == {"savollar": 2, "boglandi": 1, "mos_emas": 1, "qoldi": 0}
    sent = fake.last_messages[1]["content"]
    assert "3) Ikkilik sanoq sistemasi —" in sent and "Attestatsiyada emas" not in sent
    got = {r["id"]: r for r in conn.execute("SELECT id, lesson_code, lesson_by, lesson_note FROM src_questions")}
    assert got[q1]["lesson_code"] == "1.2.1a.03" and got[q1]["lesson_by"] == "llm"
    assert got[q2]["lesson_code"] is None and got[q2]["lesson_note"] == "MP3 siqish turi"
    assert got[q3]["lesson_by"] == "emb"
    lesson_link.link(conn)                                                # embedding qayta — modelnikiga tegmaydi
    assert conn.execute("SELECT lesson_code FROM src_questions WHERE id = %s", (q1,)).fetchone()["lesson_code"] == "1.2.1a.03"
    assert lesson_link.classify(conn, cfg, sleep=lambda _s: None)["savollar"] == 0
    assert "| 1.2.1 | " in lesson_link.markdown(conn) and "MP3 siqish turi" in lesson_link.markdown(conn)

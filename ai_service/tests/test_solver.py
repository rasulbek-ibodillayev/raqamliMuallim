"""13e: eski savollarni mustaqil yechish — javobni o'qish, hukm, oilalar mustaqilligi, to'liq sikl va to'xtash."""
import json

import pytest

from ai_service import solver
from ai_service.ingest import embed

NO_SLEEP = {"sleep": lambda _s: None}


def _q(options=("8", "4", "2", "1"), answer=None, flags=()):
    return {"id": 1, "text": "Bayt necha bit?", "options": list(options), "answer": answer, "flags": list(flags)}


def _sol(answer, **kw):
    return {"answer": answer} | kw


@pytest.mark.parametrize("raw, want", [
    (["B"], [1]), ("B", [1]), ("b) 4", [1]), ("A, C", [0, 2]), ("A va D", [0, 3]), (["(C)"], [2]),
    ("E", None), ("", None), (None, None),
])
def test_variant_javobini_oqish(raw, want):
    got = solver.parse_answer(_q(), raw)
    assert (got["keys"] if got else None) == want


def test_ochiq_javobni_oqish():
    q = _q(options=())
    assert solver.parse_answer(q, " 8 bit ") == {"value": "8 bit"}
    assert solver.parse_answer(q, ["8", "bit"]) == {"value": "8 bit"}
    assert solver.parse_answer(q, "  ") is None


@pytest.mark.parametrize("key, a, b, c, want", [
    ([1], [1], [1], None, ("kelishgan", 9)),
    ([1], [0], [0], None, ("kalit_shubhali", 1)),        # ikki model bir xil, kalit boshqa — kalit xato bo'lishi mumkin
    ([1], [1], [2], None, ("farq", 3)),
    ([1], [0], [2], None, ("farq", 2)),
    (None, [2], [2], [2], ("kalitsiz_kelishgan", 6)),
    (None, [2], [2], [3], ("kalitsiz_farq", 3)),
    (None, [2], [2], None, ("kalitsiz_kelishgan", 5)),   # uchinchi yechim yo'q — ustuvorroq
    ([1], None, [1], None, ("yechilmadi", 2)),
])
def test_hukm_variantli(key, a, b, c, want):
    q = _q(answer={"keys": key} if key else None)
    sols = {r: _sol({"keys": v} if v else None) for r, v in (("A", a), ("B", b), ("C", c)) if r != "C" or v}
    v, _reasons, p = solver.verdict(q, sols)
    assert (v, p) == want


def test_hukm_nuqson_belgisi_va_past_ishonch_ustuvorlikni_oshiradi():
    q = _q(answer={"keys": [1]}, flags=["ocr_suspect", "no_key"])
    v, reasons, p = solver.verdict(q, {"A": _sol({"keys": [1]}, confidence="past"), "B": _sol({"keys": [1]})})
    assert v == "kelishgan" and p == 7 and reasons == ["ocr_suspect", "past_ishonch"]


@pytest.mark.parametrize("key, mos, asos_xato, want", [
    ("8 bit", {"A": True, "B": True}, False, ("kelishgan", 9)),
    ("8 bit", {"A": False, "B": False}, False, ("kalit_shubhali", 1)),
    ("8 bit", {"A": True, "B": False}, False, ("farq", 3)),
    ("8 bit", {"A": True, "B": True}, True, ("farq", 2)),
    (None, {"B": True, "C": True}, False, ("kalitsiz_kelishgan", 6)),
    (None, {"B": True, "C": False}, False, ("kalitsiz_farq", 3)),
])
def test_hukm_ochiq(key, mos, asos_xato, want):
    q = _q(options=(), answer={"value": key} if key else None)
    sols = {"A": _sol({"value": "x"}), "B": _sol({"value": "y"}), "J": _sol({"mos": mos, "asos_xato": asos_xato})}
    assert solver.verdict(q, sols)[::2] == want


def test_zanjirdan_oila_chiqariladi(cfg):
    name = solver.chain_without(cfg, "tekshiruv", {"gpt-oss"})
    assert name and all(cfg.targets[i].family != "gpt-oss" for i in cfg.profiles[name])
    assert all(cfg.usable(cfg.targets[i]) is None for i in cfg.profiles[name])      # kalitsiz bo'g'in kirmaydi
    assert solver.chain_without(cfg, "tekshiruv", {"gpt-oss", "qwen", "gemma", "llama"}) is None


def _source(conn, folder):
    return conn.execute("INSERT INTO rag_sources (uri, title, kind, checksum, folder, status) VALUES (%s, %s, %s, %s, %s, "
                        "'done') RETURNING id", (f"{folder}/k", f"{folder} kitob", folder, folder * 9, folder)).fetchone()["id"]


def _insert(conn, h, text, options, answer, topic, flags=(), qtype="single"):
    return conn.execute(
        "INSERT INTO src_questions (text_hash, qtype, text, options, answer, topic_code, flags) VALUES (%s, %s, %s, %s, %s, "
        "%s, %s) RETURNING id", (h * 64, qtype, text, json.dumps(options), json.dumps(answer) if answer else None,
                                 topic, list(flags))).fetchone()["id"]


def _js(**kw):
    return json.dumps(kw, ensure_ascii=False)


def test_toliq_sikl(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    book = _source(conn, "darslik")
    conn.execute("INSERT INTO rag_chunks (source_id, position, page_from, text, text_norm) VALUES (%s, 0, 12, %s, lower(%s))",
                 (book, "Bayt necha bit: bayt 8 bitdan iborat", "Bayt necha bit: bayt 8 bitdan iborat"))
    q1 = _insert(conn, "a", "Bayt necha bit?", ["8", "4", "2", "1"], {"keys": [1]}, "1.1")
    q2 = _insert(conn, "b", "Kilobayt necha bayt?", ["1000", "100", "1024", "8"], None, "2.1")
    q3 = _insert(conn, "c", "Bayt necha bitdan iborat?", [], {"value": "8 bit"}, "3.1", qtype="open")
    q4 = _insert(conn, "d", "Pedagogik mahorat nima?", ["a", "b", "c", "d"], {"keys": [0]}, "P.1")
    q5 = _insert(conn, "e", "Rasmdagi blok-sxema natijasi?", ["1", "2", "3", "4"], {"keys": [0]}, "4.1", ["needs_image"])
    oss, gemma, qwen = (cfg.targets[i].model for i in ("groq-gpt-oss", "gemma", "groq-qwen"))

    fake.on(oss, _js(javoblar=[{"n": 1, "javob": ["A"]}]))
    fake.on(gemma, _js(javob=["A"], yechim="1. Bayt — 8 bit.\n2. Javob: A", usul_manbasi="manba", manbalar=[1, 7],
                       ishonch="yuqori"))
    rep = solver.run(conn, cfg, topic="1.1", **NO_SLEEP)
    assert rep["belgilandi"] == {"tashqi": 1, "rasm": 1} and rep["yechildi"] == {"kalit_shubhali": 1}
    a = conn.execute("SELECT * FROM src_solutions WHERE question_id = %s AND role = 'A'", (q1,)).fetchone()
    assert a["family"] == "gemma" and a["answer"] == {"keys": [0]} and a["method_source"] == "manba"
    assert a["sources"] == [{"nom": "darslik kitob", "betlar": [12]}] and a["blocks"][0]["t"] == "list"
    assert "Bayt necha bit?" in fake.last_messages[1]["content"] and "[1] darslik kitob" in fake.last_messages[1]["content"]

    fake.on(oss, _js(javoblar=[{"n": 1, "javob": "C"}]))
    fake.on(gemma, _js(javob=["C"], yechim="2^10 = 1024", usul_manbasi="hisob", manbalar=[], ishonch="yuqori"))
    fake.on(qwen, _js(javoblar=[{"n": 1, "javob": ["C"]}]))                # C — uchinchi oila
    assert solver.run(conn, cfg, topic="2.1", **NO_SLEEP)["yechildi"] == {"kalitsiz_kelishgan": 1}

    fake.on(oss, _js(javoblar=[{"n": 1, "javob": "8 bit"}]),
            _js(natijalar=[{"n": 1, "mos": {"A": True, "B": True}, "asos_xato": False}]))
    fake.on(gemma, _js(javob="sakkiz bit", yechim="Bayt 8 bitdan iborat.", usul_manbasi="umumiy_bilim", ishonch="yuqori"))
    assert solver.run(conn, cfg, topic="3.1", **NO_SLEEP)["yechildi"] == {"kelishgan": 1}
    assert "Asos: 8 bit" in fake.last_messages[1]["content"]

    rows = {r["id"]: r for r in conn.execute("SELECT id, verdict, review_status, review_priority FROM src_questions")}
    assert rows[q4]["review_status"] == "tashqi" and rows[q5]["verdict"] == "rasm"
    assert rows[q1]["review_priority"] == 1 and rows[q2]["review_priority"] == 6
    roles = {r["role"] for r in conn.execute("SELECT role FROM src_solutions WHERE question_id = %s", (q2,))}
    assert roles == {"A", "B", "C"}

    # Kalit tuzatildi (masalan qayta indekslashda) — hukm model chaqirmasdan qayta hisoblanadi
    conn.execute("UPDATE src_questions SET answer = '{\"keys\": [0]}' WHERE id = %s", (q1,))
    calls = len(fake.calls)
    assert solver.rejudge(conn)["kelishgan"] == 2 and len(fake.calls) == calls


def test_provayder_ishlamasa_toxtaydi_va_savol_navbatda_qoladi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    _insert(conn, "a", "Bayt necha bit?", ["8", "4", "2", "1"], {"keys": [0]}, "1.1")
    rep = solver.run(conn, cfg, **NO_SLEEP)                               # skript yo'q — hamma bo'g'in 503
    assert rep["toxtadi"] and rep["yechildi"] == {} and rep["qoldi"] == 1
    assert conn.execute("SELECT count(*) AS n FROM src_solutions").fetchone()["n"] == 0


def test_uzilsa_tayyor_yechimlar_saqlanadi_va_qayta_soralmaydi(conn, cfg, fake, monkeypatch):
    monkeypatch.setattr(embed, "embed_texts", lambda *a, **k: None)
    for h in "ab":
        _insert(conn, h, f"Savol {h}: bayt necha bit?", ["8", "4", "2", "1"], {"keys": [0]}, "1.1")
    oss, gemma = cfg.targets["groq-gpt-oss"].model, cfg.targets["gemma"].model
    a_ok = _js(javob=["A"], yechim="8 bit", usul_manbasi="hisob", ishonch="yuqori")
    fake.on(oss, _js(javoblar=[{"n": 1, "javob": "A"}, {"n": 2, "javob": "A"}]))
    fake.on(gemma, a_ok)                                                  # ikkinchi A — 503, keyin limit
    rep = solver.run(conn, cfg, **NO_SLEEP)
    assert rep["toxtadi"] and rep["qoldi"] == 2
    assert sorted(r["role"] for r in conn.execute("SELECT role FROM src_solutions")) == ["A", "B", "B"]

    conn.execute("DELETE FROM provider_state")                            # provayderlar tiklandi
    oss_calls = fake.calls.count(oss)
    fake.on(gemma, a_ok)
    rep = solver.run(conn, cfg, **NO_SLEEP)
    assert rep["yechildi"] == {"kelishgan": 2} and fake.calls.count(oss) == oss_calls   # B qayta so'ralmadi

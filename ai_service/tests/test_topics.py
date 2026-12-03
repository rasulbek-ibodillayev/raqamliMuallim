"""Mavzuga bog'lash (13c): katalog barglari, kalit so'zlar, hub tuzatishi, bazadagi bog'lash."""
import re

from ai_service import config
from ai_service.ingest import embed, llm, pipeline, spec, topics
from ai_service.tests.test_ingest import manbalar  # noqa: F401 (fikstura)


def _vec(i: int, **extra: float) -> str:
    v = [0.0] * config.EMBED_DIM
    v[i] = 1.0
    for k, x in extra.items():
        v[int(k[1:])] = x
    return embed.vector_literal(v)


def test_katalog_barglari():
    data = spec.catalog("2025")
    codes = [leaf["kod"] for leaf in spec.leaves(data)]
    assert len(codes) == len(set(codes)) and all(len(c) <= 10 for c in codes)
    assert {"1.2.1", "1.2.2", "1.2.3", "9.1.2", "5.3.1", "P.1", "E.1"} <= set(codes)
    assert "1.2" not in codes and "1.1" in codes            # kichik mavzusi bor mavzu bargga kirmaydi
    for leaf in spec.leaves(data):
        for p in leaf.get("kalit") or []:
            re.compile(p)
    tashqi = {s["kod"] for s in data["bolimlar"] if s.get("tashqi")}
    assert tashqi == {"P", "E"}


def test_kalit_matni_qavslarni_saqlaydi():
    assert topics.keyword_text("Print(a)\n  121(7) o‘g‘il") == "print(a) 121(7) o'g'il"
    kw = topics.keyword_index(spec.catalog("2025"))
    hits = lambda code, text: sum(bool(p.search(topics.keyword_text(text))) for p in kw[code])
    assert hits("5.3.1", "a = [1, 2]\nprint(a[-1])") >= 1
    assert hits("1.2.1", "U o‘g‘il bolalar soni 121(7) ta") >= 1
    assert hits("9.1.2", "IP manzil 192.168.10.32/27 bo‘lsa") >= 2
    assert hits("E.1", "Turbo Pascal tilida begin ... end") >= 2


def test_tanlash_hub_va_kalit():
    cos = {"a": 0.50, "b": 0.47}
    assert topics.choose(cos, "", {})[0] == "a"
    assert topics.choose(cos, "", {}, means={"a": 0.10, "b": 0.0})[0] == "b"      # hamma narsaga yaqin mavzu
    kw = {"b": [re.compile(r"\bip\b")]}
    assert topics.choose(cos, "ip manzil", kw)[0] == "b"


def test_bazada_boglash(conn, monkeypatch):
    data = {"bolimlar": [{"kod": "1", "nom": "B", "mavzular": [
        {"kod": "1.1", "nom": "X", "kalit": []},
        {"kod": "1.2", "nom": "Y", "kichik": [{"kod": "1.2.1", "nom": "Y1", "kalit": [r"\bip\b"]},
                                              {"kod": "1.2.2", "nom": "Y2", "kalit": []}]}]}]}
    monkeypatch.setattr(spec, "catalog", lambda version=None: data)
    for i, code in enumerate(["1.1", "1.2.1", "1.2.2"]):
        conn.execute("INSERT INTO spec_topics (version, code, parent, title, embedding) VALUES ('t', %s, '1', %s, %s::halfvec)",
                     (code, code, _vec(i)))
    for h, text, v in [("a", "birinchi", _vec(0)), ("b", "uchinchi", _vec(2)), ("c", "IP manzil", _vec(0, d1=0.94))]:
        conn.execute("INSERT INTO src_questions (text_hash, qtype, text, embedding) VALUES (%s, 'open', %s, %s::halfvec)",
                     (h * 64, text, v))
    assert topics.link(conn, "t") == {"src_questions": 3, "rag_chunks": 0}
    got = {r["text_hash"][0]: r["topic_code"] for r in conn.execute("SELECT text_hash, topic_code FROM src_questions")}
    # «c» kosinus bo'yicha 1.1 ga sal yaqinroq, lekin o'rtacha tuzatish va «ip» kaliti uni 1.2.1 ga olib o'tadi
    assert got == {"a": "1.1", "b": "1.2.2", "c": "1.2.1"}
    assert topics.link(conn, "t") == {"src_questions": 0, "rag_chunks": 0}     # bog'langanlar qayta hisoblanmaydi
    assert topics.link(conn, "t", everything=True)["src_questions"] == 3


def test_variantsiz_savol_matni_embedding_qilinadi(conn, cfg, manbalar, monkeypatch):  # noqa: F811
    """2026-12-02 gacha variantsiz savol matni NULL bo'lib, hammasi bitta « » embedding'iga tushardi."""
    monkeypatch.setattr(llm.Caller, "json", lambda self, name, content, **kw: {
        "savollar": [{"raqam": 1, "matn": "Bayt necha bitdan iborat?", "variantlar": [], "togri": "8", "tur": "open"}],
        "kalitlar": {}, "sifat": "yaxshi", "_target": "gemma"} if name == "savol_ajratish" else
        {"matn": "Skanerlangan sahifa", "sifat": "yaxshi", "_target": "gemma"})
    texts = []
    monkeypatch.setattr(embed, "embed_texts", lambda conn, cfg, batch, sleep=None: (
        texts.extend(batch), [[0.01] * config.EMBED_DIM for _ in batch])[1])
    report = pipeline.run(conn, cfg)
    assert "Bayt necha bitdan iborat?" in texts
    assert report["linked"]["src_questions"] == 1
    assert conn.execute("SELECT topic_code FROM src_questions").fetchone()["topic_code"]

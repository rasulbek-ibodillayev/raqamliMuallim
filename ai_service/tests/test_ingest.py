import json
import zipfile

import pytest

from ai_service import config
from ai_service.ingest import chunker, embed, llm, pipeline, questions, readers, sessions, uz


# --- normallashtirish -------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, expected", [
    ("Mantiqiy ифода qiymati", "Mantiqiy ifoda qiymati"),          # lotin matndagi kirill so'z
    ("Оperatsion tizim", "Operatsion tizim"),                       # so'z ichidagi kirill «О»
    ("Ахборот ўлчов бирлиги", "Axborot o‘lchov birligi"),
    ("o`zgaruvchi g'oya ma'lumot", "o‘zgaruvchi g‘oya ma’lumot"),
    ("infor-\nmatika", "informatika"),
    ("Что такое байт?", "Что такое байт?"),                         # ruscha o'girilmaydi
])
def test_clean(text, expected):
    assert uz.clean(text)[0] == expected


def test_fold_belgilarni_saqlaydi():
    assert uz.fold("b>c>d>a") != uz.fold("b<c<d<a")
    assert uz.fold("O‘zbek  tili.") == uz.fold("o'zbek tili") == "o'zbek tili"
    assert uz.fold("A ∧ B") == "a va b"
    assert uz.is_russian("Что такое байт?") and not uz.is_russian("Ахборот ўлчов")


def test_reklama_va_kolontitul_olinadi():
    pages = [f"Informatika 7-sinf\nMatn {i}\nt.me/kanal_nomi\n{i}" for i in range(6)]
    out, removed = uz.strip_noise(pages)
    assert all(p.strip() == f"Matn {i}" for i, p in enumerate(out)) and removed == 18


def test_bolaklash():
    pages = [(n, "\n\n".join(f"{n}-sahifa {k}-paragraf. " + "so'z " * 40 for k in range(6))) for n in (1, 2, 3)]
    chunks = chunker.chunk(pages)
    assert len(chunks) > 3
    assert all(len(c.text) <= chunker.MAX + chunker.OVERLAP for c in chunks)
    assert chunks[0].page_from == 1 and chunks[-1].page_to == 3
    assert [c.position for c in chunks] == list(range(len(chunks)))


# --- sessiya sanasi ---------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name, sessiya, tur, aniq", [
    ("16.05.2024 yangi savollar.docx", "2024-05", "attestatsiya", True),
    ("Attestatsiya-2022.03.14 (ko'proq).docx", "2022-03", "attestatsiya", True),
    ("Attestatsiya20102022Toshkent.docx", "2022-10", "attestatsiya", True),
    ("KUZ 2024 repetitsion test.pdf", "2024-10", "repetitsiya", True),
    ("Inform 2026 Bahorgi sinov.docx", "2026-04", "attestatsiya", True),
    ("Demo 2026 test.pdf", "2026", "demo", False),
    ("INFORMATIKA ATTESTATSIYA.pdf", None, "attestatsiya", False),
])
def test_sessiya(name, sessiya, tur, aniq):
    assert sessions.guess(name) == {"sessiya": sessiya, "tur": tur, "aniq": aniq}


def test_sessiya_qolda_yozilgani_ustun(tmp_path):
    (tmp_path / "INFORMATIKA ATTESTATSIYA.pdf").write_bytes(b"x")
    (tmp_path / "sessiyalar.json").write_text(json.dumps({"INFORMATIKA ATTESTATSIYA.pdf": {"sessiya": "2023-11"}}))
    assert sessions.load(tmp_path)["INFORMATIKA ATTESTATSIYA.pdf"]["sessiya"] == "2023-11"


# --- savollarni tozalash ----------------------------------------------------------------------------------------------

def _page(*qs, keys=None, sifat="yaxshi"):
    return {"savollar": list(qs), "kalitlar": keys or {}, "sifat": sifat}


def test_savollar_tozalanadi_va_tekshiriladi():
    items = questions.process([
        (1, _page({"raqam": 1, "matn": "1. Bir bayt necha bitga teng?", "variantlar": ["A) 8", "B) 16", "C) 4", "D) 2"],
                   "togri": None, "tur": "single"},
                  {"raqam": 2, "matn": "Quyidagi jadvaldagi qiymat? A) 1 B) 2 C) 3 D) 4", "variantlar": [], "tur": "single"},
                  {"raqam": 3, "matn": "Operatsion tizim", "variantlar": ["Windows", "Windows", "Word", "Excel"],
                   "togri": "Б", "tur": "single"},
                  {"raqam": 5, "matn": "Kalit kirill V", "variantlar": ["a", "b", "c", "d"], "togri": "В"}, keys={"1": "A"})),
        (2, _page({"raqam": None, "matn": "davomi", "variantlar": [], "davomi": True},
                  {"raqam": 4, "matn": "Ikkilik 101 = ?", "variantlar": ["5"], "togri": "A", "tur": "single"})),
    ])
    q1, q2, q3, q5, q4 = items
    assert q5.answer is None and "no_key" in q5.flags                              # «В» — ikki ma'noli
    assert q1.text == "Bir bayt necha bitga teng?" and q1.options == ["8", "16", "4", "2"]
    assert q1.answer == {"keys": [0]} and {"tur": "kalit_jadvaldan", "oldin": "", "keyin": "A"} in q1.fixes
    assert q2.options == ["1", "2", "3", "4"] and "needs_image" in q2.flags and "no_key" in q2.flags
    assert "duplicate_options" in q3.flags and q3.answer == {"keys": [1]}          # kirill «Б» → B
    assert "davomi" not in q3.text                                                # variantli savolga matn qo'shilmaydi
    assert q4.qtype == "open" and q4.answer == {"value": "5"} and not q4.flags     # bitta variant — savol-javob


def test_jadval_va_belgi_farq_qilsa_key_conflict():
    items = questions.process([(1, _page({"raqam": 5, "matn": "S?", "variantlar": ["a", "b", "c", "d"], "togri": "C"},
                                         keys={"5": "D"}))])
    assert items[0].answer == {"keys": [2]} and "key_conflict" in items[0].flags


def test_qalin_variant_kalit_boladi_togri_notogri_savol():
    items = questions.process([(1, _page(
        {"raqam": 1, "matn": "Bayt nima?", "variantlar": ["**8 bit**", "4 bit", "2 bit", "1 bit"]},
        {"raqam": 2, "matn": "Bayt 8 bit", "variantlar": ["To‘g‘ri", "Noto‘g‘ri"], "togri": "A"}))])
    assert items[0].answer == {"keys": [0]} and items[0].options[0] == "8 bit"
    assert items[1].flags == set()


def test_javob_belgisi_va_keyingi_savol_boshi_olinadi():
    items = questions.process([(1, _page(
        {"raqam": 1, "matn": "Cite tegi nima qiladi?", "variantlar": [], "togri": "Ж Og'ma shaklga o'tkazadi"},
        {"raqam": 2, "matn": "Muallif?", "variantlar": [], "togri": "J. Fon Neyman"},
        {"raqam": 3, "matn": "MOOC afzalliklari:", "variantlar": ["Bepul", "Erkin jadval", "Interfaol",
                                                                 "Word2007 da Ribbon tasmasi"]},
        {"raqam": 4, "matn": "Word2007 da Ribbon tasmasi bor.", "variantlar": ["Ha", "Yo'q"]}))])
    assert items[0].answer == {"value": "Og‘ma shaklga o‘tkazadi"}
    assert items[1].answer == {"value": "J. Fon Neyman"}                          # ism bosh harfi saqlanadi
    assert items[2].options == ["Bepul", "Erkin jadval", "Interfaol"]
    assert {"tur": "keyingi_savol_boshi", "oldin": "Word2007 da Ribbon tasmasi", "keyin": ""} in items[2].fixes


def test_takror_savol_bir_xil_xesh():
    a = questions.Item(1, 1, "Bayt nima?", ["8 bit", "4 bit"], None, "single", False, "")
    b = questions.Item(1, 9, "bayt  nima", ["4 bit", "8 bit"], None, "single", False, "")
    assert questions.text_hash(a) == questions.text_hash(b)


# --- DOCX -----------------------------------------------------------------------------------------------------------

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def _docx(path, body: str):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f'<w:document {W}><w:body>{body}</w:body></w:document>')
    return path


def test_docx_bloklari_qalin_belgi(tmp_path):
    path = _docx(tmp_path / "t.docx",
                 '<w:p><w:r><w:t>1. Bayt?</w:t></w:r></w:p>'
                 '<w:p><w:r><w:rPr><w:b/></w:rPr><w:t>A) 8 bit</w:t></w:r></w:p>'
                 '<w:p><w:r><w:rPr><w:b w:val="0"/></w:rPr><w:t>B) 4 bit</w:t></w:r></w:p>')
    assert [b[1] for b in readers.docx_blocks(path)] == ["1. Bayt?", "**A) 8 bit**", "B) 4 bit"]
    assert next(readers.read(path)).text.startswith("1. Bayt?")
    with pytest.raises(readers.UnsupportedFile):
        list(readers.read(tmp_path / "eski.doc"))


# --- to'liq jarayon (soxta model va embedding) ------------------------------------------------------------------------

@pytest.fixture()
def manbalar(tmp_path, monkeypatch):
    import pymupdf
    root = tmp_path / "manbalar"
    (root / "darslik").mkdir(parents=True)
    (root / "attestatsiya_savollari").mkdir()
    doc = pymupdf.open()
    for i in range(3):
        doc.new_page().insert_text((50, 72), f"Sanoq sistemalari {i}. Ikkilik sanoq tizimida faqat 0 va 1 raqamlari "
                                             f"ishlatiladi. Bayt sakkiz bitdan iborat.")
    doc.new_page()                                                                 # bo'sh sahifa — vision bilan o'qiladi
    doc.save(root / "darslik" / "kitob.pdf")
    (root / "darslik" / "kitob nusxa.pdf").write_bytes((root / "darslik" / "kitob.pdf").read_bytes())
    _docx(root / "attestatsiya_savollari" / "Attestatsiya.14.03.2022.docx",
          '<w:p><w:r><w:t>1. Bayt necha bit? A) 8 B) 4 C) 2 D) 1</w:t></w:r></w:p>')
    monkeypatch.setattr(pipeline, "ROOT", root)
    monkeypatch.setattr(pipeline, "IMAGES", root / "_rasmlar")
    monkeypatch.setattr(pipeline, "folders", lambda: {"darslik": {"rol": "bilim"},
                                                      "attestatsiya_savollari": {"rol": "savol", "sessiya": True}})
    calls = []

    def fake_json(self, name, content, **kw):
        calls.append(name)
        if name == "ocr_matn":
            return {"matn": "Skanerlangan sahifa matni", "sifat": "yaxshi", "_target": "gemma"}
        return {"savollar": [{"raqam": 1, "matn": "Bayt necha bit?", "variantlar": ["8", "4", "2", "1"], "togri": "A",
                              "tur": "single"}], "kalitlar": {}, "sifat": "yaxshi", "_target": "gemma"}
    monkeypatch.setattr(llm.Caller, "json", fake_json)
    monkeypatch.setattr(embed, "embed_texts", lambda conn, cfg, texts, sleep=None: [[0.01] * config.EMBED_DIM for _ in texts])
    return root, calls


def test_indekslash_va_takroriy_ishga_tushirish(conn, cfg, manbalar):
    root, calls = manbalar
    report = pipeline.run(conn, cfg)
    assert report["files"] == {"done": 2, "copy": 1} and not report["errors"]
    assert calls == ["ocr_matn", "savol_ajratish"]
    src = conn.execute("SELECT uri, status, session, pages FROM rag_sources ORDER BY uri").fetchall()
    assert [s["uri"].split(" ")[0].removesuffix(".pdf") for s in src] == [
        "attestatsiya_savollari/Attestatsiya.14.03.2022.docx", "darslik/kitob"]       # nusxadan faqat bittasi
    assert all(s["status"] == "done" for s in src)
    assert src[0]["session"] == "2022-03"
    pages = conn.execute("SELECT method, count(*) AS n FROM rag_pages GROUP BY 1 ORDER BY 1").fetchall()
    assert {p["method"]: p["n"] for p in pages} == {"docx": 1, "text": 3, "vision": 1}
    chunk = conn.execute("SELECT text_norm, embedding IS NOT NULL AS e, index_ver FROM rag_chunks").fetchone()
    assert "ikkilik sanoq" in chunk["text_norm"] and chunk["e"] and chunk["index_ver"] == pipeline.INDEX_VER
    q = conn.execute("SELECT text, answer, flags FROM src_questions").fetchone()
    assert q == {"text": "Bayt necha bit?", "answer": {"keys": [0]}, "flags": []}

    # Ikkinchi marta: hech narsa qayta ishlanmaydi
    again = pipeline.run(conn, cfg)
    assert again["files"] == {"skip": 2, "copy": 1} and calls == ["ocr_matn", "savol_ajratish"]

    # Fayl o'chirilsa — indeksdan ham
    (root / "attestatsiya_savollari" / "Attestatsiya.14.03.2022.docx").unlink()
    gone = pipeline.run(conn, cfg)
    assert gone["removed"] == ["attestatsiya_savollari/Attestatsiya.14.03.2022.docx"]
    assert conn.execute("SELECT count(*) AS n FROM src_questions").fetchone()["n"] == 0


def test_qayta_ishlashda_eski_javob_yangilanadi(conn, cfg, manbalar, monkeypatch):
    """Qoida o'zgargach `--qayta`: boshqa faylda tasdiqlanmagan eski javob yangisiga almashadi."""
    pipeline.run(conn, cfg)
    monkeypatch.setattr(llm.Caller, "json", lambda self, name, content, **kw: {
        "savollar": [{"raqam": 1, "matn": "Bayt necha bit?", "variantlar": ["8", "4", "2", "1"], "togri": "B",
                      "tur": "single"}], "kalitlar": {}, "sifat": "yaxshi", "_target": "gemma"})
    pipeline.run(conn, cfg, ["attestatsiya_savollari"], force=True)
    q = conn.execute("SELECT answer, flags FROM src_questions").fetchone()
    assert q == {"answer": {"keys": [1]}, "flags": []}


def test_qidiruv_matn_va_api(conn, cfg, manbalar, api):
    from ai_service import search
    from ai_service.tests.conftest import API_KEY
    pipeline.run(conn, cfg)
    out = search.search(conn, cfg, "ikkilik sanoq tizimi", use_embedding=False)
    assert out["mode"] == "text" and out["results"] and out["results"][0]["title"].startswith("kitob")
    assert search.search(conn, cfg, "ikkilik sanoq")["mode"] == "hybrid"
    r = api.post("/v1/qidiruv", headers={"X-Api-Key": API_KEY}, json={"sorov": "bayt sakkiz bit", "limit": 3})
    assert r.status_code == 200 and r.get_json()["results"][0]["page_from"] in (1, 2, 3)
    assert api.post("/v1/qidiruv", headers={"X-Api-Key": API_KEY}, json={"sorov": "x"}).status_code == 400


def test_sahifa_otkazib_yuboriladi_va_qayta_uriniladi(conn, cfg, manbalar, monkeypatch):
    """Hamma model rad etsa (RECITATION) yoki band bo'lsa — fayl «partial», navbat to'xtamaydi, keyin qayta uriniladi."""
    from ai_service import router
    root, calls = manbalar
    good = llm.Caller.json

    def refuse(self, name, content, **kw):
        if name == "ocr_matn":
            calls.append(name)
            raise router.Unavailable("rad etildi")
        return good(self, name, content, **kw)
    monkeypatch.setattr(llm.Caller, "json", refuse)
    report = pipeline.run(conn, cfg)
    assert report["files"] == {"partial": 1, "done": 1, "copy": 1} and not report["errors"]
    src = conn.execute("SELECT status, error FROM rag_sources WHERE uri LIKE 'darslik/%'").fetchone()
    assert src == {"status": "partial", "error": "1 sahifa o'qilmadi"}
    assert conn.execute("SELECT count(*) AS n FROM rag_chunks").fetchone()["n"] > 0     # o'qilgan sahifalar indeksda

    monkeypatch.setattr(llm.Caller, "json", good)
    again = pipeline.run(conn, cfg)
    assert again["files"] == {"done": 1, "skip": 1, "copy": 1}
    assert conn.execute("SELECT status FROM rag_sources WHERE uri LIKE 'darslik/%'").fetchone()["status"] == "done"


def test_kutish_chegarasi(conn, cfg, monkeypatch):
    from ai_service import router
    slept = []

    def busy(*a, **kw):
        raise router.Busy(retry_after=400)
    monkeypatch.setattr(router, "complete", busy)
    caller = llm.Caller(conn, cfg, sleep=slept.append, clock=lambda: 0.0, max_rpm=0)
    with pytest.raises(router.Unavailable):
        caller.json("ocr_matn", "x", profile="vision", required=("matn",))
    assert slept == [400, 400]                                     # 3-marta kutish 900 s dan oshadi


def test_repetitsiya_vazni_kamroq(conn, cfg, manbalar, monkeypatch):
    root, _ = manbalar
    src = root / "attestatsiya_savollari" / "Attestatsiya.14.03.2022.docx"
    src.rename(src.with_name("2022 repetitsiya testlar.docx"))
    monkeypatch.setattr(pipeline, "folders", lambda: {
        "darslik": {"rol": "bilim"},
        "attestatsiya_savollari": {"rol": "savol", "sessiya": True, "tur_koeffitsiyent": {"repetitsiya": 0.5}}})
    pipeline.run(conn, cfg)
    rows = {r["folder"]: (r["session_kind"], r["weight"]) for r in conn.execute(
        "SELECT folder, session_kind, weight FROM rag_sources")}
    assert rows == {"attestatsiya_savollari": ("repetitsiya", 0.5), "darslik": (None, 1.0)}


def test_bitta_variant_savol_javob():
    """«TESTLAR KITOBI»: savol ostida faqat to'g'ri javob — ochiq savol, javobi ma'lum, belgisiz."""
    items = questions.process([(1, {"savollar": [{"raqam": 1, "matn": "Rekursiya bu ...?",
                                                  "variantlar": ["Funksiyaning o'zini o'zi chaqirishi"], "tur": "single"}]})])
    it = items[0]
    assert (it.qtype, it.options, it.flags) == ("open", [], set())
    assert it.answer == {"value": "Funksiyaning o‘zini o‘zi chaqirishi"}
    # Variant harfi «A » bilan qolgan bo'lsa olinadi
    it = questions.process([(1, {"savollar": [{"raqam": 2, "matn": "Palmtop bu ...?", "variantlar": ["A cho‘ntak kompyuter"],
                                              "tur": "single"}]})])[0]
    assert it.answer == {"value": "cho‘ntak kompyuter"}
    it = questions.process([(1, {"savollar": [{"raqam": 3, "matn": "Ekvivalensiya bu ...?", "variantlar": ["A va B bir xil"],
                                              "tur": "single"}]})])[0]
    assert it.answer == {"value": "A va B bir xil"}                                  # mantiqiy o'zgaruvchi qoladi


def test_key_conflict_fayllar_orasida_qayta_hisoblanadi(conn, cfg, manbalar, monkeypatch):
    """Ikkinchi faylda boshqa kalit — key_conflict; u fayl tuzatilgach belgi olinadi."""
    root, _ = manbalar
    second = root / "attestatsiya_savollari" / "Attestatsiya 15.04.2024.docx"
    _docx(second, '<w:p><w:r><w:t>1. Bayt necha bit? A) 8 B) 4 C) 2 D) 1 (ikkinchi fayl)</w:t></w:r></w:p>')
    answers = {"A": "A"}

    def fake_json(self, name, content, **kw):
        key = "B" if "ikkinchi" in json.dumps(content, ensure_ascii=False) else answers["A"]
        return {"savollar": [{"raqam": 1, "matn": "Bayt necha bit?", "variantlar": ["8", "4", "2", "1"], "togri": key,
                              "tur": "single"}], "kalitlar": {}, "sifat": "yaxshi", "_target": "gemma"}
    monkeypatch.setattr(llm.Caller, "json", fake_json)
    pipeline.run(conn, cfg, ["attestatsiya_savollari"])
    assert conn.execute("SELECT flags FROM src_questions").fetchone()["flags"] == ["key_conflict"]
    answers["A"] = "B"                                      # birinchi fayl tuzatildi
    pipeline.run(conn, cfg, ["attestatsiya_savollari"], force=True)
    assert conn.execute("SELECT answer, flags FROM src_questions").fetchone() == {"answer": {"keys": [1]}, "flags": []}

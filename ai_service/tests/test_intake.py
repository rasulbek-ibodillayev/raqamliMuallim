"""Yangi attestatsiya savollari (09.12, intake.py): fayl qabul qilish, saytga savollar, tur qoralamasi."""
import base64
import json

import pytest

from ai_service import intake
from ai_service.tests.conftest import API_KEY

H = {"X-Api-Key": API_KEY}


def test_fayl_nomi_va_yuklash(tmp_path, monkeypatch):
    monkeypatch.setattr(intake, "folder", lambda: tmp_path)
    assert intake.safe_name("../../yomon nom 2026.PDF") == "yomon_nom_2026.pdf"
    for bad in ("x.exe", "", ".pdf"):
        with pytest.raises(intake.BadUpload):
            intake.safe_name(bad)
    name = intake.save_upload("Att 2026.pdf", b"%PDF-1", "2026-10", "attestatsiya")
    assert (tmp_path / name).read_bytes() == b"%PDF-1"
    assert intake.save_upload("Att 2026.pdf", b"%PDF-2", "2026-11", "demo") == "Att_2026-2.pdf"   # nom band — yangi nom
    meta = json.loads((tmp_path / "sessiyalar.json").read_text(encoding="utf-8"))
    assert meta[name] == {"sessiya": "2026-10", "tur": "attestatsiya"} and meta["Att_2026-2.pdf"]["tur"] == "demo"
    for args in ((b"x", "2026-13", "demo"), (b"x", "2026-10", "boshqa"), (b"", "2026-10", "demo")):
        with pytest.raises(intake.BadUpload):
            intake.save_upload("a.pdf", *args)


def test_api_yuklash(api, conn, tmp_path, monkeypatch):
    monkeypatch.setattr(intake, "folder", lambda: tmp_path)
    r = api.post("/v1/manbalar", headers=H, json={"nom": "a.pdf", "sessiya": "2026-10", "tur": "attestatsiya",
                                                  "base64": base64.b64encode(b"%PDF").decode()})
    assert r.status_code == 200 and r.get_json() == {"fayl": "a.pdf"}
    assert api.post("/v1/manbalar", headers=H, json={"nom": "a.exe", "sessiya": "2026-10", "tur": "demo",
                                                     "base64": "AA=="}).status_code == 400
    assert api.post("/v1/manbalar/ishlash", headers=H, json={"fayl": "yoq.pdf"}).status_code == 404


def test_saytga_savollar(api, conn):
    src = conn.execute("INSERT INTO rag_sources (title, uri, kind, checksum, status, session, session_kind, weight) "
                       "VALUES ('a', 'attestatsiya_savollari/a.pdf', 'savol', repeat('x', 64), 'done', '2026-10', 'attestatsiya', 1.0) "
                       "RETURNING id").fetchone()["id"]
    other = conn.execute("INSERT INTO rag_sources (title, uri, kind, checksum, status) VALUES ('b', 'namunaviy_savollar/b.pdf', 'savol', repeat('y', 64), 'done') "
                         "RETURNING id").fetchone()["id"]
    ids = []
    for i, s in enumerate((src, other)):
        q = conn.execute("INSERT INTO src_questions (text_hash, qtype, text, options, answer, lesson_code, topic_code, fixes) "
                         "VALUES (%s, 'single', %s, '[\"1\", \"2\"]', '{\"keys\": [1]}', '1.2.1a.03', '1.2.1a', "
                         "'[{\"tur\": \"rasm\", \"oldin\": \"\", \"keyin\": \"abc\"}]') RETURNING id",
                         (f"h{i}", f"Savol {i}")).fetchone()["id"]
        conn.execute("INSERT INTO src_question_occurrences (question_id, source_id, page, number, raw) VALUES (%s, %s, 1, 1, '')", (q, s))
        ids.append(q)
    conn.execute("INSERT INTO src_solutions (question_id, role, target, family, answer, prompt_version) "
                 "VALUES (%s, 'A', 't', 'f', '{\"keys\": [0]}', 'v')", (ids[0],))
    got = api.get("/v1/attestatsiya?dan=0", headers=H).get_json()["savollar"]
    assert [x["id"] for x in got] == [ids[0]]                          # faqat attestatsiya_savollari papkasidan
    x = got[0]
    assert (x["key"], x["ai"], x["image"], x["session"], x["kind"], x["lesson_code"]) == (
        {"keys": [1]}, {"keys": [0]}, "abc", "2026-10", "attestatsiya", "1.2.1a.03")
    assert api.get(f"/v1/attestatsiya?dan={ids[0]}", headers=H).get_json()["savollar"] == []


def test_tur_qoralama(api, conn, fake):
    good = {"nom": "Yangi tur", "tur": "hisob", "nazariya": "Qisqa nazariya matni",
            "usullar": [{"nom": "Formula", "qadamlar": ["a", "b"]}, {"nom": "", "qadamlar": ["x"]}]}
    fake.on("gemini-3.5-flash-lite", json.dumps(good))
    r = api.post("/v1/tur-qoralama", headers=H, json={"dars": "1.2.1a.03", "dars_nomi": "D", "mavjud_turlar": ["A"],
                                                      "savollar": ["Savol matni"]})
    assert r.status_code == 200, r.get_json()
    assert r.get_json() == {"nom": "Yangi tur", "tur": "hisob", "nazariya": "Qisqa nazariya matni",
                            "usullar": [{"nom": "Formula", "qadamlar": ["a", "b"]}]}
    assert api.post("/v1/tur-qoralama", headers=H, json={"savollar": []}).status_code == 422
    assert intake._clean_type({"nom": "x", "nazariya": "", "usullar": []}) is None

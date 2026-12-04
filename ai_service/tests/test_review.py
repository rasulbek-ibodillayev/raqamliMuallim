"""13e: eski savollar yechimlari ekspertizasi va yechish usullari bazasi (review.py)."""
import json

from ai_service import review, tutor
from ai_service.tests.conftest import API_KEY

H = {"X-Api-Key": API_KEY}


def _q(conn, h, verdict, prio, options=("1", "2", "3", "4"), answer=None, lesson="1.2.1a.03", image=None):
    fixes = [{"tur": "rasm", "oldin": "", "keyin": image}] if image else []
    qid = conn.execute(
        "INSERT INTO src_questions (text_hash, qtype, text, options, answer, verdict, review_priority, lesson_code, fixes) "
        "VALUES (%s, 'single', %s, %s, %s, %s, %s, %s, %s) RETURNING id",
        (h * 64, f"Savol {h}: 1011₂ ni o'nlik sanoq sistemasiga o'tkazing", json.dumps(list(options)),
         json.dumps(answer) if answer else None, verdict, prio, lesson, json.dumps(fixes))).fetchone()["id"]
    conn.execute("INSERT INTO src_solutions (question_id, role, target, family, answer, blocks, method_source, prompt_version) "
                 "VALUES (%s, 'A', 't', 'f', %s, %s, 'hisob', 'p')",
                 (qid, json.dumps({"keys": [1]}), json.dumps([{"t": "p", "text": "1011₂ = 8 + 2 + 1 = 11"},
                                                               {"t": "list", "items": ["a", "b"], "ordered": True}])))
    return qid


def test_navbat_ustuvorlik_va_qaror(api, conn):
    q_late = _q(conn, "a", "kelishgan", 9, answer={"keys": [1]})
    q_first = _q(conn, "b", "kalit_shubhali", 1, answer={"keys": [0]}, image="c" * 64)
    assert api.get("/v1/yechimlar").status_code == 401
    d = api.get("/v1/yechimlar", headers=H).get_json()
    assert [x["id"] for x in d["savollar"]] == [q_first, q_late] and d["sonlar"] == {"kutmoqda": 2}
    first = d["savollar"][0]
    assert first["rasm"] == "c" * 64 and first["yechimlar"][0]["role"] == "A" and "fixes" not in first
    page = api.get(f"/v1/yechimlar?dan=1,{q_first}", headers=H).get_json()["savollar"]
    assert [x["id"] for x in page] == [q_late]
    assert api.get("/v1/yechimlar?holat=x", headers=H).status_code == 400

    # Kalit tuzatildi va usul olindi
    r = api.post(f"/v1/yechimlar/{q_first}", headers=H, json={
        "holat": "tasdiqlandi", "ekspert": 7, "kalit": {"keys": [1]}, "izoh": "Kalit B",
        "usul": {"nom": "Ikkilikdan o'nlikka o'tkazish", "matn": review.blocks_text(first["yechimlar"][0]["blocks"])}})
    assert r.status_code == 200 and r.get_json()["usul_id"]
    row = conn.execute("SELECT answer, fixes, review_status, reviewed_by, expert_note FROM src_questions WHERE id = %s",
                       (q_first,)).fetchone()
    assert row["answer"] == {"keys": [1]} and row["review_status"] == "tasdiqlandi" and row["reviewed_by"] == 7
    assert row["fixes"][-1] == {"tur": "kalit", "oldin": {"keys": [0]}, "keyin": {"keys": [1]}, "ekspert": 7}
    assert row["expert_note"] == "Kalit B"
    m = api.get("/v1/usullar?darslar=1.2.1a.03,9.9", headers=H).get_json()["usullar"]
    assert list(m) == ["1.2.1a.03"] and m["1.2.1a.03"][0]["bloklar"][1] == {"t": "list", "items": ["a", "b"], "ordered": True}

    # Noto'g'ri qarorlar
    assert api.post(f"/v1/yechimlar/{q_late}", headers=H, json={"holat": "tasdiqlandi", "ekspert": 7, "kalit": {"keys": [9]}}).status_code == 400
    assert api.post(f"/v1/yechimlar/{q_late}", headers=H, json={"holat": "ok", "ekspert": 7}).status_code == 400
    assert api.post("/v1/yechimlar/999999", headers=H, json={"holat": "rad", "ekspert": 7}).status_code == 404
    assert api.post(f"/v1/yechimlar/{q_late}", headers=H, json={"holat": "rad", "ekspert": 7, "izoh": " buzilgan "}).status_code == 200
    assert api.get("/v1/yechimlar?holat=rad", headers=H).get_json()["savollar"][0]["expert_note"] == "buzilgan"
    # Usul o'chiriladi
    mid = m["1.2.1a.03"][0]["id"]
    assert api.post(f"/v1/usullar/{mid}/ochirish", headers=H).get_json() == {"ochirildi": True}
    assert api.get("/v1/usullar?darslar=1.2.1a.03", headers=H).get_json()["usullar"] == {}


def test_darssiz_savoldan_usul_olinmaydi(conn):
    qid = _q(conn, "d", "farq", 2, lesson=None)
    try:
        review.decide(conn, qid, {"holat": "tasdiqlandi", "ekspert": 1, "usul": {"nom": "X", "matn": "Y"}})
    except review.BadDecision as e:
        assert str(e) == "dars"
    else:
        raise AssertionError
    assert conn.execute("SELECT review_status FROM src_questions WHERE id = %s", (qid,)).fetchone()["review_status"] == "kutmoqda"


def test_bloklar_matnga_va_qaytib():
    bs = [{"t": "h", "text": "Usul"}, {"t": "p", "text": "Matn"}, {"t": "list", "items": ["x", "y"], "ordered": False},
          {"t": "code", "lang": "python", "code": "print(1)"}, {"t": "table", "head": ["a", "b"], "rows": [["1", "2"]]}]
    assert tutor.blocks(review.blocks_text(bs)) == bs


def test_tutor_javobida_usul_ustuvor(conn, cfg):
    qid = _q(conn, "e", "kelishgan", 9)
    review.decide(conn, qid, {"holat": "tasdiqlandi", "ekspert": 1,
                              "usul": {"nom": "Ikkilik sonni o'nlikka o'tkazish", "matn": "Razryad vaznlarini qo'shamiz: 8 + 2 + 1."}})
    req, chunks = tutor.build(conn, cfg, "javob", {"savol": "Ikkilik sonni o'nlikka qanday o'tkazish mumkin?", "mavzu": "Sanoq",
                                                   "tarix": []}, None)
    user = req.messages[-1]["content"]
    assert user.startswith("Ekspert tasdiqlagan yechish usullari") and "Razryad vaznlarini" in user
    assert chunks[0]["nom"].startswith("Yechish usuli:")
    assert review.for_query(conn, "Python ro'yxat") == []


def test_rasm(api, tmp_path, monkeypatch):
    monkeypatch.setattr(review, "IMAGES", tmp_path)
    (tmp_path / ("f" * 64 + ".png")).write_bytes(b"\x89PNG")
    r = api.get("/v1/rasm/" + "f" * 64, headers=H)
    assert r.status_code == 200 and r.mimetype == "image/png" and r.data == b"\x89PNG"
    assert api.get("/v1/rasm/../x", headers=H).status_code == 404
    assert api.get("/v1/rasm/" + "a" * 64, headers=H).status_code == 404

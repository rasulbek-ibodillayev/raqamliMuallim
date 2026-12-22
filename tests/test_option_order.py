"""Variantlar tartibi (21.12): o'quv testlarida variantlar urinish va savol bo'yicha aralashtiriladi (to'g'ri javob doim A
emas); javob asl indeksda saqlanadi va baholanadi; natija tahlili o'quvchi ko'rgan tartibda. Attestatsiya testida ham (22.12)."""
import uuid
from types import SimpleNamespace

import pytest

from app.extensions import db
from app.services import attempts as at
from app.services import test_builder as tb
from tests.test_test_flow import _load, _sub, _uid

OPTS = ["to‘g‘ri javob matni", "birinchi xato variant", "ikkinchi xato variant", "uchinchi xato variant"]


def _single(text):
    return {"type": "single", "difficulty": "easy", "text": text, "data": {"options": list(OPTS)}, "answer": {"keys": [0]}}


def test_tartib_barqaror_va_istisnolar():
    a = SimpleNamespace(kind="daily", client_uuid=uuid.uuid4())
    orders = [at.option_order(a, p, OPTS) for p in range(12)]
    assert all(sorted(o) == [0, 1, 2, 3] for o in orders) and orders[3] == at.option_order(a, 3, OPTS)
    assert len({o.index(0) for o in orders}) > 1                         # to'g'ri javob turli harflarda
    exam = SimpleNamespace(kind="exam", client_uuid=a.client_uuid)       # 22.12: attestatsiya testida ham aralash
    assert len({at.option_order(exam, p, OPTS).index(0) for p in range(12)}) > 1
    assert at.option_order(a, 3, ["bir", "ikki", "A va B to‘g‘ri", "hech biri"]) == [0, 1, 2, 3]
    assert at.option_order(a, 3, ["bir", "ikki", "yuqoridagilarning barchasi"]) == [0, 1, 2]


@pytest.mark.usefixtures("fresh_content")
def test_pleyer_baholash_va_tahlil(app):
    with app.app_context():
        _load({"M": {"D": [_single(f"savol {i}") for i in range(12)]}})
        att, _ = tb.get_or_start(_uid(), "lesson", subtopic_id=_sub("D"))
        view = {q["pos"]: q for q in at.play_view(att)}
        assert view and all(q["kind"] == "yopiq" and sorted(q["keys"]) == [0, 1, 2, 3] for q in view.values())
        assert all(q["options"] == [OPTS[k] for k in q["keys"]] for q in view.values())
        assert any(q["keys"][0] != 0 for q in view.values())                 # hamma savolda ham A emas
        poss = sorted(view)
        at.save_answers(att, [{"pos": p, "v": 0 if p == poss[0] else 1, "at": 1} for p in poss])   # asl indeks
        at.finish(at.get(att.client_uuid, lock=True))
        att = at.get(att.client_uuid)
        rev = {r["pos"]: r for r in at.review(att)}
        good, bad = rev[poss[0]], rev[poss[1]]
        assert good["score"] == 100 and bad["score"] == 0
        assert good["options"] == view[poss[0]]["options"] and good["options"][good["right"][0]] == OPTS[0]
        assert good["mine"] == good["right"]
        assert bad["options"][bad["mine"][0]] == OPTS[1] and bad["options"][bad["right"][0]] == OPTS[0]


@pytest.mark.usefixtures("fresh_content")
def test_sahifada_qiymat_asl_indeks(app, as_role):
    c = as_role("user")
    with app.app_context():
        _load({"M": {"D": [_single(f"savol {i}") for i in range(12)]}})
        att, _ = tb.get_or_start(_uid(), "lesson", subtopic_id=_sub("D"))
        first, cu = at.play_view(att)[0], att.client_uuid
        db.session.commit()
    html = c.get(f"/test/urinish/{cu}").get_data(as_text=True)
    k = first["keys"][0]
    assert f'type="radio" name="a0" value="{k}"><span class="key">A</span><span class="grow">{OPTS[k]}' in html


@pytest.mark.usefixtures("fresh_content")
def test_attestatsiya_oynasiga_asl_indekslar_beriladi(app):
    """Attestatsiya oynasi javobni asl indeksda saqlaydi: aralashgan variantlar bilan birga keys ham sahifaga beriladi."""
    from app.views.test import _render_exam
    with app.app_context():
        _load({"M": {"D": [_single(f"savol {i}") for i in range(12)]}})
        lesson, _ = tb.get_or_start(_uid(), "lesson", subtopic_id=_sub("D"))
        exam = at._insert(_uid(), "exam", [[at.Picked(i.question_id, i.question_version, _sub("D")) for i in lesson.items]])
        qs = at.play_view(exam)
        assert any(q["keys"][0] != 0 for q in qs)
        with app.test_request_context():
            html = _render_exam([{**q, "ref": ""} for q in qs], {"uuid": str(exam.client_uuid), "answers": {}, "left": 100})
        assert all(f'"keys": {q["keys"]}' in html or f'"keys":{str(q["keys"]).replace(" ", "")}' in html for q in qs)

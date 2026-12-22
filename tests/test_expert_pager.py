"""Ekspert nazorati sahifalash (21.12): 322 sahifaning hammasi emas — birinchi, oxirgi, joriy ± 2 va «…»; sahifaga o'tish."""
import re

from app.services import question_bank as qb


def test_ixcham_sahifalash(as_role, monkeypatch):
    c = as_role("expert")
    monkeypatch.setattr(qb, "list_questions", lambda f, page, **kw: ([], 1608, 322, min(page, 322)))
    html = c.get("/ekspert/navbat?sahifa=179&q=ascii").get_data(as_text=True)
    nums = re.findall(r'class="btn btn-sm btn-(?:primary|ghost)"[^>]*>(\d+)</a>', html)
    assert nums == ["1", "177", "178", "179", "180", "181", "322"] and html.count("pager-gap") == 2
    assert 'name="sahifa" min="1" max="322" value="179"' in html and 'name="q" value="ascii"' in html
    html = c.get("/ekspert/navbat?sahifa=2").get_data(as_text=True)
    assert re.findall(r'class="btn btn-sm btn-(?:primary|ghost)"[^>]*>(\d+)</a>', html) == ["1", "2", "3", "4", "322"]
    assert html.count("pager-gap") == 1

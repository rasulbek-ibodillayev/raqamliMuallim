"""Mermaid → SVG: faqat svg'siz chizmalar chiziladi, xato blokka yoziladi, qayta ishga tushirish bepul."""
import json

from ai_service import diagrams


def fake_render(code: str) -> str:
    if "XATO" in code:
        raise diagrams.RenderError("Parse error on line 2")
    return f"<svg>{len(code)}</svg>"


BLOCKS = [{"kind": "text", "data": {"body": "x"}},
          {"kind": "mermaid", "data": {"title": "A", "code": "flowchart TD\n A --> B"}},
          {"kind": "mermaid", "data": {"title": "B", "code": "flowchart TD\n XATO"}},
          {"kind": "mermaid", "data": {"title": "C", "code": "graph LR\n A --> B", "svg": "<svg>eski</svg>"}}]


def test_bloklar():
    out, rep = diagrams.render_blocks(BLOCKS, renderer=fake_render)
    assert rep == {"chizildi": 1, "xato": 1}
    assert out[1]["data"]["svg"].startswith("<svg>") and out[2]["data"]["svg_xato"] == "Parse error on line 2"
    assert out[3]["data"]["svg"] == "<svg>eski</svg>" and out[0] == BLOCKS[0]
    again, rep = diagrams.render_blocks(out, renderer=fake_render)
    assert rep == {"chizildi": 0, "xato": 0}                              # xato chizma ham qayta urinilmaydi
    _, rep = diagrams.render_blocks(out, again=True, renderer=fake_render)
    assert rep == {"chizildi": 2, "xato": 1}


def test_bazadagi_dars_va_konspekt(conn):
    conn.execute("INSERT INTO ai_darslar (lesson_code, topic_code, leaf_code, title, level, content, blocks, target, "
                 "prompt_version) VALUES ('1.1.01', '1.1', '1.1', 'D', 1, '{}', %s, 't', 'v')", (json.dumps(BLOCKS[:2]),))
    conn.execute("INSERT INTO ai_mavzu_konspekt (topic_code, title, content, blocks, target, prompt_version) "
                 "VALUES ('1.1', 'K', '{}', %s, 't', 'v')", (json.dumps(BLOCKS[2:3]),))
    assert diagrams.render_all(conn, renderer=fake_render) == {"chizildi": 1, "xato": 1}
    lesson = conn.execute("SELECT blocks FROM ai_darslar").fetchone()["blocks"]
    assert "svg" in lesson[1]["data"]
    assert "svg_xato" in conn.execute("SELECT blocks FROM ai_mavzu_konspekt").fetchone()["blocks"][0]["data"]
    assert diagrams.render_all(conn, renderer=fake_render) == {"chizildi": 0, "xato": 0}

"""Rasmli savol turlari (13f, generator 2-navbat): rasm saqlanmaydi — ixcham tavsif (data), server HTML/SVG chizadi.

| data maydoni | Nima                                                                  | Misol                                                 |
|--------------|-----------------------------------------------------------------------|-------------------------------------------------------|
| flow         | Blok-sxema: qatorlar, ichkari — 2 bo'sh joy (FLOW_KINDS)               | "boshlash\\nkiritish: n\\nsikl: n > 0\\n  amal: …"      |
| robot        | Robot maydoni: {"w", "h", "start": "B2", "prog"} — buyruqlar matni      | {"w": 6, "h": 5, "start": "A1", "prog": "o‘ngga …"}   |
| graph        | Graf: {"nodes", "edges": [[a, b, vazn?]], "directed"}                   | {"nodes": ["A", "B"], "edges": [["A", "B", 3]]}       |
| chart        | Doiraviy diagramma: {"labels", "values"} — sektor nomlari va qiymatlari | {"labels": ["1", "2"], "values": [30, 70]}            |

Hamma matn ekranlanadi (markupsafe). Tekshiruv — errors(); chizish — render().
"""
import math
import re

from flask_babel import gettext as _
from markupsafe import Markup

KEYS = ("flow", "robot", "graph", "chart")
FLOW_KINDS = {"boshlash": "term", "tugash": "term", "kiritish": "io", "chiqarish": "io", "amal": "op", "agar": "if",
              "sikl": "loop", "ha": "yes", "yo‘q": "no"}
FLOW_LINES, ROBOT_MAX, GRAPH_NODES, CHART_PARTS = 40, 10, 9, 6
MOVES = {"yuqoriga": (0, 1), "pastga": (0, -1), "chapga": (-1, 0), "o‘ngga": (1, 0)}
_APOS = str.maketrans({"'": "‘", "ʻ": "‘", "’": "‘", "`": "‘"})


# ---------------- Blok-sxema ----------------

def flow_tree(src: str) -> list[dict]:
    """Qatorlar → [{kind, word, text, children}]: «agar» ichida faqat «ha:» va «yo‘q:», «sikl» ichida tana. Xato — ValueError."""
    root: list[dict] = []
    stack: list[tuple[int, list, str | None]] = [(-1, root, None)]     # (chuqurlik, bolalar ro'yxati, ota turi)
    for no, raw in enumerate(src.translate(_APOS).splitlines(), 1):
        if not raw.strip():
            continue
        depth = (len(raw) - len(raw.lstrip(" "))) // 2
        word, _sep, text = raw.strip().partition(":")
        word = word.strip().lower()
        kind = FLOW_KINDS.get(word)
        if kind is None:
            raise ValueError(f"{no}-qator: {', '.join(FLOW_KINDS)} dan biri bilan boshlansin")
        while stack[-1][0] >= depth:
            stack.pop()
        parent_kind = stack[-1][2]
        if (kind in ("yes", "no")) != (parent_kind == "if"):
            raise ValueError(f"{no}-qator: «agar» ichida faqat «ha:» va «yo‘q:» bo‘ladi")
        node = {"kind": kind, "word": word, "text": text.strip(), "children": []}
        stack[-1][1].append(node)
        stack.append((depth, node["children"], kind))
    if not root:
        raise ValueError("bo‘sh")
    return root


def _flow_list(nodes: list[dict]) -> Markup:
    out = []
    for n in nodes:
        if n["kind"] == "if":
            yes = next((c["children"] for c in n["children"] if c["kind"] == "yes"), [])
            no = next((c["children"] for c in n["children"] if c["kind"] == "no"), [])
            out.append(Markup('<div class="fl-if"><div class="fl-node fl-cond">{}</div><div class="fl-branches">'
                              '<div class="fl-branch"><span class="fl-tag">{}</span>{}</div>'
                              '<div class="fl-branch"><span class="fl-tag">{}</span>{}</div></div></div>')
                       .format(n["text"], _("ha"), _flow_list(yes), _("yo‘q"), _flow_list(no)))
        elif n["kind"] == "loop":
            out.append(Markup('<div class="fl-loop"><div class="fl-node fl-cond">{}</div><div class="fl-body">{}</div>'
                              '<span class="fl-back" aria-hidden="true">↺</span></div>').format(n["text"], _flow_list(n["children"])))
        else:
            label = n["text"]
            if n["kind"] == "io":
                label = Markup("{} {}").format(_("Kiritish:") if n["word"] == "kiritish" else _("Chiqarish:"), label)
            out.append(Markup('<div class="fl-node fl-{}"><span>{}</span></div>').format(n["kind"], label))
    return Markup('<div class="fl-list">{}</div>').format(Markup("").join(out))


def _flow(src: str) -> Markup:
    try:
        tree = flow_tree(src)
    except ValueError:
        return Markup('<pre class="code"><code>{}</code></pre>').format(src)
    for n in tree:                              # «boshlash/tugash» matnsiz bo'lsa ham nomi ko'rinsin
        if n["kind"] == "term" and not n["text"]:
            n["text"] = _("Boshlash") if n["word"] == "boshlash" else _("Tugash")
    return Markup('<figure class="flow" role="img" aria-label="{}">{}</figure>').format(_("Blok-sxema"), _flow_list(tree))


def flow_src(lines: list) -> str:
    """Shablonlar uchun: [("kiritish", "n"), ("sikl", "n > 0", [...]), ("agar", "x > y", [...], [...])] → matn."""
    out = []

    def walk(items, depth):
        pad = "  " * depth
        for it in items:
            word, text = it[0], it[1] if len(it) > 1 else ""
            out.append(f"{pad}{word}{': ' + text if text else ''}")
            if word == "sikl":
                walk(it[2], depth + 1)
            elif word == "agar":
                out.append(f"{pad}  ha:")
                walk(it[2], depth + 2)
                out.append(f"{pad}  yo‘q:")
                walk(it[3], depth + 2)
    walk(lines, 0)
    return "\n".join(out)


# ---------------- Robot ----------------

def cell(x: int, y: int) -> str:
    return f"{'ABCDEFGHIJ'[x]}{y + 1}"


def _parse_cell(c: str) -> tuple[int, int]:
    m = re.fullmatch(r"([A-J])(10|[1-9])", c or "")
    if not m:
        raise ValueError("katak nomi (masalan B2)")
    return "ABCDEFGHIJ".index(m.group(1)), int(m.group(2)) - 1


def robot_run(robot: dict) -> list[tuple[int, int]]:
    """Robot yo'li: [(x, y)] boshlang'ich katakdan; buyruqlar: yuqoriga, pastga, chapga, o‘ngga, takrorla N [ … ].
    Maydondan chiqsa yoki buyruq noto'g'ri bo'lsa — ValueError."""
    w, h = int(robot["w"]), int(robot["h"])
    x, y = _parse_cell(robot["start"])
    tokens = re.findall(r"\[|\]|[^\s\[\]]+", str(robot["prog"]).translate(_APOS).lower())
    path, steps = [(x, y)], [0]

    def run(i: int, stop: bool) -> int:
        nonlocal x, y
        while i < len(tokens):
            t = tokens[i]
            if t == "]":
                if not stop:
                    raise ValueError("ortiqcha «]»")
                return i + 1
            if t in MOVES:
                dx, dy = MOVES[t]
                x, y = x + dx, y + dy
                if not (0 <= x < w and 0 <= y < h):
                    raise ValueError("robot maydondan chiqib ketadi")
                path.append((x, y))
                steps[0] += 1
                if steps[0] > 500:
                    raise ValueError("juda uzun dastur")
                i += 1
            elif t == "takrorla" and i + 2 < len(tokens) and tokens[i + 1].isdigit() and tokens[i + 2] == "[":
                n, start = int(tokens[i + 1]), i + 3
                if not 1 <= n <= 20:
                    raise ValueError("takrorla 1–20 marta")
                end = start
                for _k in range(n):
                    end = run(start, True)
                i = end
            else:
                raise ValueError(f"noma'lum buyruq «{t}»")
        if stop:
            raise ValueError("«]» yetishmaydi")
        return i

    run(0, False)
    return path


def _robot(robot: dict) -> Markup:
    w, h = int(robot["w"]), int(robot["h"])
    sx, sy = _parse_cell(robot["start"])
    s, pad = 28, 18
    cells = []
    for i in range(w):
        cells.append(Markup('<text x="{}" y="{}" class="rb-lbl">{}</text>').format(pad + i * s + s / 2, pad + h * s + 13, "ABCDEFGHIJ"[i]))
    for j in range(h):
        cells.append(Markup('<text x="{}" y="{}" class="rb-lbl">{}</text>').format(pad / 2, pad + (h - 1 - j) * s + s / 2 + 4, j + 1))
    grid = Markup("").join(Markup('<rect x="{}" y="{}" width="{}" height="{}" class="rb-cell"/>').format(pad + i * s, pad + j * s, s, s)
                           for i in range(w) for j in range(h))
    bot = Markup('<circle cx="{}" cy="{}" r="{}" class="rb-bot"/>').format(pad + sx * s + s / 2, pad + (h - 1 - sy) * s + s / 2, s / 3)
    svg = Markup('<svg class="rb-grid" viewBox="0 0 {} {}" role="img" aria-label="{}">{}{}{}</svg>').format(
        pad + w * s + 4, pad + h * s + 20, _("Robot maydoni, robot %(c)s katakda", c=robot["start"]), grid, Markup("").join(cells), bot)
    code = Markup('<div class="code"><div class="code-head"><span>{}</span></div><pre data-lang="plain"><code>{}</code></pre></div>').format(
        _("Robot dasturi"), robot["prog"])
    return Markup('<div class="rb-wrap"><figure class="logo-fig">{}</figure>{}</div>').format(svg, code)


# ---------------- Graf ----------------

def _graph(g: dict) -> Markup:
    nodes, edges, directed = list(g["nodes"]), g["edges"], bool(g.get("directed"))
    n, size = len(nodes), 260
    if directed:          # chapdan o'ngga: tartib bo'yicha, juft-toq navbat bilan yuqori-past
        pos = {v: (24 + i * (size - 48) / max(n - 1, 1), size / 2 + (0 if i in (0, n - 1) else (-1) ** i * 70)) for i, v in enumerate(nodes)}
    else:
        pos = {v: (size / 2 + 100 * math.cos(2 * math.pi * i / n - math.pi / 2), size / 2 + 100 * math.sin(2 * math.pi * i / n - math.pi / 2))
               for i, v in enumerate(nodes)}
    lines, labels = [], []
    for e in edges:
        (x1, y1), (x2, y2) = pos[e[0]], pos[e[1]]
        if directed:                       # o'q uchi tugun doirasiga tegmasin
            d = math.hypot(x2 - x1, y2 - y1) or 1
            x2, y2 = x2 - (x2 - x1) * 15 / d, y2 - (y2 - y1) * 15 / d
        lines.append(Markup('<line x1="{:.1f}" y1="{:.1f}" x2="{:.1f}" y2="{:.1f}" class="gr-edge"{}/>').format(
            x1, y1, x2, y2, Markup(' marker-end="url(#gr-arrow)"') if directed else ""))
        if len(e) > 2:
            # Qirraning uchdan biri: markazda kesishgan qirralar vaznlari ustma-ust tushmasin
            labels.append(Markup('<text x="{:.1f}" y="{:.1f}" class="gr-w">{}</text>').format(x1 + (x2 - x1) * .35, y1 + (y2 - y1) * .35 + 4, e[2]))
    dots = Markup("").join(Markup('<circle cx="{:.1f}" cy="{:.1f}" r="13" class="gr-node"/><text x="{:.1f}" y="{:.1f}" class="gr-name">{}</text>')
                           .format(x, y, x, y + 5, v) for v, (x, y) in pos.items())
    arrow = Markup('<defs><marker id="gr-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                   '<path d="M0 0L10 5L0 10z" class="gr-head"/></marker></defs>') if directed else ""
    return Markup('<figure class="logo-fig"><svg class="gr-svg" viewBox="0 0 {0} {0}" role="img" aria-label="{1}">{2}{3}{4}{5}</svg></figure>').format(
        size, _("Graf"), arrow, Markup("").join(lines), Markup("").join(labels), dots)


# ---------------- Diagramma ----------------

def _chart(c: dict) -> Markup:
    values, labels = [float(v) for v in c["values"]], c["labels"]
    total, r, cx, cy = sum(values), 90, 110, 110
    parts, a = [], -math.pi / 2
    for k, (v, lab) in enumerate(zip(values, labels)):
        b = a + 2 * math.pi * v / total
        large = 1 if b - a > math.pi else 0
        x1, y1, x2, y2 = cx + r * math.cos(a), cy + r * math.sin(a), cx + r * math.cos(b), cy + r * math.sin(b)
        m = (a + b) / 2
        parts.append(Markup('<path d="M{0} {1}L{2:.1f} {3:.1f}A{4} {4} 0 {5} 1 {6:.1f} {7:.1f}Z" class="ch-s{8}"/>'
                            '<text x="{9:.1f}" y="{10:.1f}" class="ch-lbl">{11}</text>').format(
            cx, cy, x1, y1, r, large, x2, y2, k % CHART_PARTS, cx + r * 0.62 * math.cos(m), cy + r * 0.62 * math.sin(m) + 5, lab))
        a = b
    return Markup('<figure class="logo-fig"><svg class="ch-svg" viewBox="0 0 220 220" role="img" aria-label="{}">{}</svg></figure>').format(
        _("Doiraviy diagramma"), Markup("").join(parts))


# ---------------- Tekshiruv va chizish ----------------

def errors(data: dict) -> list[str]:
    errs = []
    if data.get("flow") is not None:
        src = data["flow"]
        if not isinstance(src, str) or len(src) > 3000 or src.count("\n") >= FLOW_LINES:
            errs.append(f"data.flow: {FLOW_LINES} qatorgacha matn")
        else:
            try:
                flow_tree(src)
            except ValueError as e:
                errs.append(f"data.flow: {e}")
    if data.get("robot") is not None:
        rb = data["robot"]
        try:
            if not (isinstance(rb, dict) and 2 <= int(rb["w"]) <= ROBOT_MAX and 2 <= int(rb["h"]) <= ROBOT_MAX
                    and isinstance(rb["prog"], str) and len(rb["prog"]) <= 500):
                raise ValueError(f"{{w, h, start, prog}}, maydon 2–{ROBOT_MAX}")
            sx, sy = _parse_cell(rb["start"])
            if sx >= int(rb["w"]) or sy >= int(rb["h"]):
                raise ValueError("boshlang‘ich katak maydondan tashqarida")
            robot_run(rb)
        except (ValueError, KeyError, TypeError) as e:
            errs.append(f"data.robot: {e}")
    if data.get("graph") is not None:
        g = data["graph"]
        nodes = g.get("nodes") if isinstance(g, dict) else None
        ok = (isinstance(nodes, list) and 2 <= len(nodes) <= GRAPH_NODES and len(set(nodes)) == len(nodes)
              and all(isinstance(v, str) and 0 < len(v) <= 3 for v in nodes) and isinstance(g.get("edges"), list)
              and all(isinstance(e, list) and len(e) in (2, 3) and e[0] in nodes and e[1] in nodes and e[0] != e[1]
                      and (len(e) == 2 or isinstance(e[2], int)) for e in g["edges"]))
        if not ok:
            errs.append(f"data.graph: {{nodes (2–{GRAPH_NODES}, 1–3 belgi), edges: [[a, b, vazn?]], directed}}")
    if data.get("chart") is not None:
        c = data["chart"]
        vals, labs = (c.get("values"), c.get("labels")) if isinstance(c, dict) else (None, None)
        if not (isinstance(vals, list) and isinstance(labs, list) and 2 <= len(vals) == len(labs) <= CHART_PARTS
                and all(isinstance(v, (int, float)) and v > 0 for v in vals) and all(isinstance(x, str) and len(x) <= 6 for x in labs)):
            errs.append(f"data.chart: {{labels, values}} — 2–{CHART_PARTS} ta musbat qiymat")
    return errs


def render(d: dict) -> list[Markup]:
    out = []
    if d.get("flow"):
        out.append(_flow(d["flow"]))
    if d.get("robot"):
        out.append(_robot(d["robot"]))
    if d.get("graph"):
        out.append(_graph(d["graph"]))
    if d.get("chart"):
        out.append(_chart(d["chart"]))
    return out

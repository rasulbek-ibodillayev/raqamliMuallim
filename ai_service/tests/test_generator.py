"""Shablon generatori: tuzilma, takrorlanish va kalitni mustaqil usul bilan qayta hisoblash."""
import contextlib
import io
import re

import pytest

from ai_service import generator as g
from ai_service.ingest import spec

SEEDS = range(150)


@pytest.mark.parametrize("kind", list(g.KINDS))
def test_tuzilma_va_takrorlanish(kind):
    leaves = {leaf["kod"] for leaf in spec.leaves(spec.catalog("2025"))}
    for seed in SEEDS:
        q = g.make(kind, seed)
        assert q.topic in leaves
        assert len(q.options) == 4 and len(set(q.options)) == 4 and 0 <= q.key < 4
        assert q.text and q.explanation
    assert g.make(kind, 3) == g.make(kind, 3)


def _answer(q):
    return q.options[q.key]


def test_sanoq_kalitlari():
    for seed in SEEDS:
        q = g.make("sanoq_otkazish", seed)
        assert int(_answer(q), q.params["dst"]) == q.params["n"]
        q = g.make("sanoq_amal", seed)
        assert int(_answer(q), q.params["dst"]) == q.params["a"] + q.params["b"]
        q = g.make("sanoq_taqqoslash", seed)
        sub = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
        values = {o: int(re.match(r"[0-9A-F]+", o)[0], int(o[len(re.match(r"[0-9A-F]+", o)[0]):].translate(sub)))
                  for o in q.options}
        pick = max if q.params["biggest"] else min
        assert _answer(q) == pick(values, key=values.get)


def test_hajm_kalitlari():
    for seed in SEEDS:
        q = g.make("rasm_hajmi", seed)
        p = q.params
        assert _answer(q) == f"{p['w'] * p['h'] * p['bits'] // 8192} Kbayt"
        q = g.make("tovush_hajmi", seed)
        p = q.params
        assert _answer(q) == f"{p['khz'] * 1000 * p['depth'] * p['ch'] * p['sec'] // 8192} Kbayt"
        q = g.make("minimal_bit", seed)
        bits = next(b for b in range(1, 20) if 2 ** b >= q.params["high"] + 1)
        assert _answer(q) == f"{bits * q.params['count']} bit"


def test_fano_sharti():
    for seed in SEEDS:
        q = g.make("fano", seed)
        known, code = q.params["known"], _answer(q)
        assert all(not a.startswith(code) and not code.startswith(a) for a in known)
        shorter = [o for o in q.options if len(o) < len(code)]
        assert all(any(a.startswith(o) or o.startswith(a) for a in known) for o in shorter)


def _mask_regex(mask: str) -> re.Pattern:
    return re.compile("^" + "".join(".*" if ch == "*" else "." if ch == "?" else re.escape(ch) for ch in mask) + "$")


def test_fayl_maska_kaliti():
    for seed in SEEDS:
        q = g.make("fayl_maska", seed)
        rx = _mask_regex(q.params["mask"])
        assert _answer(q) == str(sum(bool(rx.match(f)) for f in q.params["files"]))


def test_python_natija_haqiqiy_pythonda():
    for seed in SEEDS:
        q = g.make("python_natija", seed)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            exec(q.params["code"], {})
        assert _answer(q) == out.getvalue().strip()


def test_ip_kaliti_bitlar_bilan():
    for seed in SEEDS:
        q = g.make("ip_maska", seed)
        prefix = q.params["prefix"]
        mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF
        ip = sum(int(x) << (24 - 8 * i) for i, x in enumerate(q.params["ip"].split(".")))
        dotted = lambda v: ".".join(str(v >> s & 255) for s in (24, 16, 8, 0))
        expected = {"maska": dotted(mask), "tarmoq": dotted(ip & mask), "uzel": str(2 ** (32 - prefix) - 2)}
        assert _answer(q) == expected[q.params["ask"]]


def test_qidiruv_kaliti():
    for seed in SEEDS:
        q = g.make("qidiruv_sorov", seed)
        p = q.params
        assert _answer(q) == str(p["both"] if p["ask"] == "va" else p["a"] + p["b"] - p["both"])


def test_mavzu_boyicha_turlar():
    assert set(g.for_topic("1.2")) >= {"sanoq_otkazish", "rasm_hajmi", "fano"}
    assert g.for_topic("9.1.2") == ["ip_maska"]
    assert g.for_topic("10.1") == []

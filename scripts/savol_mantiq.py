"""Mantiq savollari uchun yordamchi (3.1.x): ifoda — (yozuvi, funksiyasi); rostlik jadvali, teng kuchlilik, sanash."""
from itertools import product


def imp(a, b):
    return (not a) or b


def eqv(a, b):
    return bool(a) == bool(b)


def xor(a, b):
    return bool(a) != bool(b)


def rows(names: str):
    """'AB' → [{'A':0,'B':0}, {'A':0,'B':1}, ...] (tartib: 00, 01, 10, 11)."""
    return [dict(zip(names, v)) for v in product((0, 1), repeat=len(names))]


def val(fn, r) -> int:
    return int(bool(fn(**r)))


def count(fn, names: str) -> int:
    return sum(val(fn, r) for r in rows(names))


def column(fn, names: str) -> str:
    return "".join(str(val(fn, r)) for r in rows(names))


def same(f, g, names: str) -> bool:
    return column(f, names) == column(g, names)


def row_text(r: dict) -> str:
    return ", ".join(f"{k} = {v}" for k, v in r.items())

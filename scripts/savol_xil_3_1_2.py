"""3.1.2 Rostlik jadvallari — moslashtirish va ko'p javobli savollar (javoblar hisoblanadi)."""
from savol_mantiq import column, count, eqv, imp, row_text, rows, same, val, xor
from savol_xil_yordam import K, KX, M, add

COLS = [("A ∧ B", lambda A, B: A and B), ("A ∨ B", lambda A, B: A or B), ("A → B", lambda A, B: imp(A, B)),
        ("A ↔ B", lambda A, B: eqv(A, B)), ("A ⊕ B", lambda A, B: xor(A, B))]
assert len({column(f, "AB") for _t, f in COLS}) == len(COLS)

F_IMP = ("A → ¬B", lambda A, B: imp(A, not B))

# 02: faqat bitta qatorda yolg'on bo'ladigan diz'yunksiyalar
ONLY0 = [("A ∨ B ∨ C", lambda A, B, C: A or B or C), ("¬A ∨ B ∨ C", lambda A, B, C: (not A) or B or C),
         ("A ∨ ¬B ∨ C", lambda A, B, C: A or (not B) or C), ("¬A ∨ ¬B ∨ ¬C", lambda A, B, C: (not A) or (not B) or (not C))]


def only_false(f):
    rs = [r for r in rows("ABC") if not val(f, r)]
    assert len(rs) == 1
    return row_text(rs[0])


F2 = ("(A ∨ B) ∧ (¬B ∨ C)", lambda A, B, C: (A or B) and ((not B) or C))
R2 = [{"A": 0, "B": 1, "C": 1}, {"A": 1, "B": 0, "C": 0}, {"A": 0, "B": 0, "C": 1}, {"A": 1, "B": 1, "C": 0}, {"A": 1, "B": 1, "C": 1}]

EQ = [("¬A ∨ ¬B", lambda A, B: (not A) or (not B), "¬(A ∧ B)", lambda A, B: not (A and B)),
      ("¬A ∧ ¬B", lambda A, B: (not A) and (not B), "¬(A ∨ B)", lambda A, B: not (A or B)),
      ("A → B", lambda A, B: imp(A, B), "¬A ∨ B", lambda A, B: (not A) or B),
      ("A ↔ B", lambda A, B: eqv(A, B), "(A ∧ B) ∨ (¬A ∧ ¬B)", lambda A, B: (A and B) or ((not A) and (not B)))]
for _a, f, _b, g in EQ:
    assert same(f, g, "AB")
T3 = lambda A, B, C: A or (B and C)  # noqa: E731
OPT3 = [("(A ∨ B) ∧ (A ∨ C)", lambda A, B, C: (A or B) and (A or C)), ("¬(¬A ∧ ¬(B ∧ C))", lambda A, B, C: not ((not A) and not (B and C))),
        ("(A ∨ B) ∧ C", lambda A, B, C: (A or B) and C), ("A ∧ (B ∨ C)", lambda A, B, C: A and (B or C)),
        ("A ∨ (C ∧ B)", lambda A, B, C: A or (C and B))]

REV = [("¬(A ∨ B)", lambda A, B: not (A or B)), ("¬(A ∧ B)", lambda A, B: not (A and B)), ("¬A ∧ B", lambda A, B: (not A) and B),
       ("B → A", lambda A, B: imp(B, A))]
assert len({column(f, "AB") for _t, f in REV}) == len(REV)
FRAG = [{"A": 0, "B": 0, "X": 1}, {"A": 1, "B": 1, "X": 0}]
FRAG_OPTS = [("¬(A ∧ B)", lambda A, B: not (A and B)), ("¬A ∨ ¬B", lambda A, B: (not A) or (not B)), ("A ↔ B", lambda A, B: eqv(A, B)),
             ("A ⊕ B", lambda A, B: xor(A, B)), ("¬A", lambda A, B: not A)]


def fits(f):
    return all(val(f, {k: r[k] for k in "AB"}) == r["X"] for r in FRAG)


CNT = [("A ∧ B ∧ ¬C", lambda A, B, C: A and B and not C), ("A ∧ (B ∨ C)", lambda A, B, C: A and (B or C)),
       ("A ↔ B", lambda A, B, C: eqv(A, B)), ("A → B", lambda A, B, C: imp(A, B)), ("¬A ∨ ¬B ∨ ¬C", lambda A, B, C: not (A and B and C))]
assert len({count(f, "ABC") for _t, f in CNT}) == len(CNT)
CNT4 = [("A ↔ B", lambda A, B, C: eqv(A, B)), ("A ⊕ C", lambda A, B, C: xor(A, C)), ("B", lambda A, B, C: B),
        ("A ∧ B", lambda A, B, C: A and B), ("A ∨ C", lambda A, B, C: A or C)]

ONE = [("A ∧ B", lambda A, B: A and B), ("¬A ∧ B", lambda A, B: (not A) and B), ("A ∧ ¬B", lambda A, B: A and not B),
       ("¬A ∧ ¬B", lambda A, B: (not A) and (not B))]


def only_true(f):
    rs = [r for r in rows("AB") if val(f, r)]
    assert len(rs) == 1
    return row_text(rs[0])


F6 = ("¬x ∧ y ∨ x ∧ ¬y", lambda x, y: ((not x) and y) or (x and not y))

QS = {
    "3.1.2.01": [
        M(0, "A, B qatorlari tartibi: 00, 01, 10, 11. Ifodani rostlik jadvali ustuni bilan moslashtiring.",
          [(t, column(f, "AB")) for t, f in COLS],
          ["Har ifodani 4 ta qatorda hisoblang va natijalarni ketma-ket yozing.", "∧ — 0001, ∨ — 0111, → — 1101, ↔ — 1001, ⊕ — 0110."]),
        KX(0, f"{F_IMP[0]} ifoda qaysi qatorlarda rost? Barcha to‘g‘ri javoblarni belgilang.",
           [(row_text(r), val(F_IMP[1], r)) for r in rows("AB")],
           ["Implikatsiya faqat 1 → 0 da yolg‘on.", "A → ¬B faqat A = 1, B = 1 da yolg‘on."]),
    ],
    "3.1.2.02": [
        M(0, "Har ifoda 8 ta qatordan faqat bittasida yolg‘on. Ifodani o‘sha qator bilan moslashtiring.",
          [(t, only_false(f)) for t, f in ONLY0],
          ["Diz’yunksiya hamma qo‘shiluvchilar 0 bo‘lgandagina yolg‘on.", "¬A ∨ B ∨ C yolg‘on bo‘lishi uchun A = 1, B = 0, C = 0."]),
        KX(0, f"{F2[0]} ifoda qaysi qatorlarda rost? Barcha to‘g‘ri javoblarni belgilang.",
           [(row_text(r), val(F2[1], r)) for r in R2],
           ["Avval qavslarni, keyin ∧ ni hisoblang.", "Ikkala qavs ham 1 bo‘lgan qatorlarni tanlang."]),
    ],
    "3.1.2.03": [
        M(0, "Ifodani unga teng kuchli ifoda bilan moslashtiring.", [(a, b) for a, _f, b, _g in EQ],
          ["De Morgan qonunlari va → ni ¬A ∨ B orqali ifodalashni eslang.", "Natijani rostlik jadvali bilan tekshiring."]),
        KX(0, "Qaysi ifodalar A ∨ (B ∧ C) ga teng kuchli? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, same(f, T3, "ABC")) for t, f in OPT3],
           ["8 ta qatorda ustunlarni solishtiring.", "Taqsimot qonuni: A ∨ B ∧ C = (A ∨ B) ∧ (A ∨ C)."]),
    ],
    "3.1.2.04": [
        M(0, "A, B qatorlari tartibi: 00, 01, 10, 11. Rostlik jadvali ustunini ifoda bilan moslashtiring.",
          [(column(f, "AB"), t) for t, f in REV],
          ["Ustunda 1 turgan qatorlarni toping.", "Faqat 00 da 1 — ¬(A ∨ B); faqat 11 da 0 — ¬(A ∧ B)."]),
        KX(0, "Jadval bo‘lagi: A = 0, B = 0 → X = 1; A = 1, B = 1 → X = 0. Qaysi ifodalar shu bo‘lakka mos? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(t, fits(f)) for t, f in FRAG_OPTS],
           ["Har ifodani ikkala qatorda hisoblang.", "Ikkala qatorda ham X bilan mos kelishi kerak."]),
    ],
    "3.1.2.05": [
        M(0, "A, B, C ning 8 ta to‘plamidan nechtasida ifoda rost? Ifodani son bilan moslashtiring.",
          [(t, str(count(f, "ABC"))) for t, f in CNT],
          ["C ifodada qatnashmasa ham, har bir A, B uchun C ning ikki qiymati bor.", "A → B — 6, A ↔ B — 4, ¬A ∨ ¬B ∨ ¬C — 7."]),
        KX(0, "A, B, C ning 8 ta to‘plamidan aynan 4 tasida rost bo‘ladigan ifodalarni belgilang.",
           [(t, count(f, "ABC") == 4) for t, f in CNT4],
           ["Har ifoda uchun rost qatorlarni sanang.", "A ∧ B — 2 ta, A ∨ C — 6 ta."]),
    ],
    "3.1.2.06": [
        M(0, "Har ifoda 4 ta qatordan faqat bittasida rost. Ifodani o‘sha qator bilan moslashtiring.",
          [(t, only_true(f)) for t, f in ONE],
          ["Kon’yunksiya hamma ko‘paytuvchilar 1 bo‘lgandagina rost.", "¬A ∧ B rost bo‘lishi uchun A = 0, B = 1."]),
        KX(0, f"F = {F6[0]}. Qaysi qatorlarda F = 1? Barcha to‘g‘ri javoblarni belgilang.",
           [(row_text(r), val(F6[1], r)) for r in rows("xy")] + [("hech qaysi qatorda", False)],
           ["Ifoda x ⊕ y ga teng: x va y har xil bo‘lganda rost.", "x = 0, y = 1 va x = 1, y = 0."]),
    ],
}

if __name__ == "__main__":
    add("3.1.2", QS)

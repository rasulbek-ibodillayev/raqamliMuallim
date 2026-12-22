"""3.1.3 Mantiqiy elementlar va sxemalar — moslashtirish va ko'p javobli savollar (javoblar hisoblanadi)."""
from savol_mantiq import row_text, rows, same, val, xor
from savol_xil_yordam import K, KX, M, add

GATES = {"VA": lambda *x: all(x), "YOKI": lambda *x: any(x), "EMAS": lambda x: not x, "XOR": lambda a, b: xor(a, b)}


def run(scheme, inp):
    """scheme: [(nomi, [kirishlar])]; kirish — 'A'/'B'/'C' yoki 1-asosli element raqami. Natija — oxirgi element."""
    out = []
    for g, ins in scheme:
        out.append(bool(GATES[g](*[inp[i] if isinstance(i, str) else out[i - 1] for i in ins])))
    return int(out[-1])


def text(scheme):
    parts = [f"{n}-element {g} ({', '.join(i if isinstance(i, str) else f'{i}-element' for i in ins)})"
             for n, (g, ins) in enumerate(scheme, 1)]
    return "Sxema: " + "; ".join(parts) + f". Chiqish — {len(scheme)}-element."


S1 = [("VA", ["A", "B"]), ("EMAS", ["C"]), ("YOKI", [1, 2])]
INP1 = [{"A": 1, "B": 0, "C": 0}, {"A": 1, "B": 1, "C": 1}, {"A": 0, "B": 1, "C": 1}, {"A": 1, "B": 1, "C": 0}]
assert len({run(S1, r) for r in INP1}) == 2

S2 = [("VA", ["A", "B"]), ("EMAS", [1]), ("VA", [2, "C"])]
INP2 = [r for r in rows("ABC")]

SCHEMES = [([("VA", ["A", "B"]), ("EMAS", ["A"]), ("YOKI", [1, 2])], "(A ∧ B) ∨ ¬A"),
           ([("YOKI", ["A", "B"]), ("EMAS", [1])], "¬(A ∨ B)"),
           ([("EMAS", ["A"]), ("VA", [1, "B"])], "¬A ∧ B"),
           ([("VA", ["A", "B"]), ("EMAS", [1])], "¬(A ∧ B)")]
FORMS = {"(A ∧ B) ∨ ¬A": lambda A, B: (A and B) or not A, "¬(A ∨ B)": lambda A, B: not (A or B),
         "¬A ∧ B": lambda A, B: (not A) and B, "¬(A ∧ B)": lambda A, B: not (A and B)}
for s, f in SCHEMES:
    assert all(run(s, r) == val(FORMS[f], r) for r in rows("AB")), f

LAST = [("¬(A ∨ B)", "EMAS (invertor)"), ("(A ∧ B) ∨ ¬A", "YOKI (diz’yunktor)"), ("¬A ∧ B", "VA (kon’yunktor)"),
        ("(A ∨ B) ⊕ C", "istisno qiluvchi YOKI (XOR)")]
F4 = "(A ∨ B) ∧ ¬C"

HALF = [{"A": a, "B": b} for a in (0, 1) for b in (0, 1)]


def half(r):
    return f"S = {int(xor(r['A'], r['B']))}, P = {int(r['A'] and r['B'])}"


def full(a, b, c):
    s = a + b + c
    return s % 2, s // 2


QS = {
    "3.1.3.01": [
        M(0, "Mantiqiy elementni uning chiqishi 1 bo‘ladigan holat bilan moslashtiring.", [
            ("VA (kon’yunktor)", "barcha kirishlar 1 bo‘lganda"), ("YOKI (diz’yunktor)", "kamida bitta kirish 1 bo‘lganda"),
            ("EMAS (invertor)", "kirish 0 bo‘lganda"), ("XOR (istisno qiluvchi YOKI)", "kirishlar har xil bo‘lganda")],
            ["Har element qaysi mantiqiy amalni bajarishini eslang.", "VA — ∧, YOKI — ∨, EMAS — ¬, XOR — ⊕."], difficulty="easy"),
        KX(0, "Ikki kirishli elementlarga A = 1, B = 0 berildi. Qaysi elementlarning chiqishi 1? Barcha to‘g‘ri javoblarni belgilang.",
           [("YOKI", True), ("XOR", True), ("VA-EMAS (NAND)", True), ("VA", False), ("YOKI-EMAS (NOR)", False)],
           ["Har element jadvalidan A = 1, B = 0 qatorini oling.", "VA = 0, demak NAND = 1; YOKI = 1, demak NOR = 0."]),
    ],
    "3.1.3.02": [
        M(0, text(S1) + " Kirish qiymatlarini elementlar chiqishlari bilan moslashtiring.",
          [(row_text(r), ", ".join(f"{k + 1}-el. = {run(S1[:k + 1], r)}" for k in range(3))) for r in INP1],
          ["Elementlarni tartib bilan hisoblang: avval 1 va 2, keyin 3-element.", "1-el. = A ∧ B, 2-el. = ¬C, 3-el. = 1-el. ∨ 2-el."]),
        KX(0, text(S2) + " Qaysi kirishlarda chiqish 1 bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
           [(row_text(r), run(S2, r)) for r in INP2[:6]],
           ["Chiqish = ¬(A ∧ B) ∧ C.", "C = 1 va A, B ikkalasi birdaniga 1 bo‘lmaganda chiqish 1."]),
    ],
    "3.1.3.03": [
        M(0, "Sxemani uning formulasi bilan moslashtiring.", [(text(s), f) for s, f in SCHEMES],
          ["Elementlarni kirishdan chiqishga qarab formulaga aylantiring.", "Har element natijasini keyingi elementga qo‘ying."]),
        KX(0, text(SCHEMES[0][0]) + " Qaysi formulalar shu sxemaga teng kuchli? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, same(f, FORMS["(A ∧ B) ∨ ¬A"], "AB")) for t, f in
            [("(A ∧ B) ∨ ¬A", FORMS["(A ∧ B) ∨ ¬A"]), ("¬A ∨ B", lambda A, B: (not A) or B), ("A → B", lambda A, B: (not A) or B),
             ("A ∧ B", lambda A, B: A and B), ("¬A", lambda A, B: not A)]],
           ["Sxema formulasi (A ∧ B) ∨ ¬A; uni soddalashtiring.", "(A ∧ B) ∨ ¬A = ¬A ∨ B = A → B."]),
    ],
    "3.1.3.04": [
        M(0, "Ifodani uning sxemasida chiqishga eng yaqin (oxirgi) element bilan moslashtiring.", LAST,
          ["Oxirgi bajariladigan amalni toping (eng past ustuvorlik yoki tashqi qavs).", "¬(…) — invertor; … ∨ … — YOKI; … ∧ … — VA."]),
        K(0, f"{F4} ifodasining sxemasida qaysi elementlar bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["YOKI", "EMAS", "VA", "XOR", "VA-EMAS (NAND)"], [0, 1, 2],
          ["Ifodadagi har amal — bitta element.", "∨ — YOKI, ¬ — EMAS, ∧ — VA."]),
    ],
    "3.1.3.05": [
        M(0, "To‘liq summator kirishlarini (A, B va oldingi ko‘chirish C) uning chiqishlari (S — yig‘indi, P — ko‘chirish) "
             "bilan moslashtiring.",
          [(f"A = {a}, B = {b}, C = {c}", "S = {}, P = {}".format(*full(a, b, c))) for a, b, c in ((0, 0, 0), (1, 0, 0), (1, 1, 0), (1, 1, 1))],
          ["Uchala birni qo‘shing va natijani ikkilikda yozing.", "Kichik raqam — S, katta raqam — P: 2 = 10₂ → S = 0, P = 1."]),
        KX(0, "To‘liq summatorga A = 1, B = 1, C (oldingi ko‘chirish) = 1 berildi. Qaysi tasdiqlar to‘g‘ri? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [("yig‘indi S = 1", full(1, 1, 1)[0] == 1), ("ko‘chirish P = 1", full(1, 1, 1)[1] == 1),
            ("natija ikkilik 11₂ = 3", full(1, 1, 1) == (1, 1)), ("yig‘indi S = 0", full(1, 1, 1)[0] == 0),
            ("ko‘chirish P = 0", full(1, 1, 1)[1] == 0)],
           ["Uchta birni qo‘shing: 1 + 1 + 1 = 3 = 11₂.", "Kichik raqam — S, katta raqam — P."]),
    ],
}

if __name__ == "__main__":
    add("3.1.3", QS)

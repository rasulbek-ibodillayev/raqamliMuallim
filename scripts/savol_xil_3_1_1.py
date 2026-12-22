"""3.1.1 Mantiq asoslari — moslashtirish va ko'p javobli savollar (javoblar hisoblanadi)."""
from itertools import permutations

from savol_mantiq import column, count, eqv, imp, same, val, xor
from savol_xil_yordam import K, KX, M, add

# ---------- 01: «faqat bittasi rost» ----------
NAMES = ("Ali", "Vali", "Soli")


def stmt(who, ball, has):
    return (f"«{who} {ball} ball {'olgan' if has else 'olmagan'}»", lambda p: (p[who] == ball) == has)


def solve(stmts, k):
    """Yagona yechim: 3, 4, 5 ball har xil; mulohazalardan aynan k tasi rost."""
    sols = []
    for perm in permutations((3, 4, 5)):
        p = dict(zip(NAMES, perm))
        if sum(f(p) for _t, f in stmts) == k:
            sols.append(p)
    return sols


def _puzzles(n=4):
    """Har kishiga bittadan mulohaza; yagona yechimli va yechimlari har xil jumboqlar (barqaror tartibda)."""
    from itertools import product
    found, used = [], set()
    opts = [(b, h) for b in (3, 4, 5) for h in (False, True)]
    for k in (1, 0):
        for combo in product(opts, repeat=3):
            st = [stmt(w, b, h) for w, (b, h) in zip(NAMES, combo)]
            s = solve(st, k)
            if len(s) == 1 and tuple(s[0].values()) not in used and sum(h for _b, h in combo) in (1, 2):
                used.add(tuple(s[0].values()))
                found.append((st, k))
                break
        if len(found) >= n:
            break
    while len(found) < n:                        # yetmasa — k = 1 dan keyingilari
        for combo in product(opts, repeat=3):
            st = [stmt(w, b, h) for w, (b, h) in zip(NAMES, combo)]
            s = solve(st, 1)
            if len(s) == 1 and tuple(s[0].values()) not in used:
                used.add(tuple(s[0].values()))
                found.append((st, 1))
                break
        else:
            break
    return found


PUZZLES = _puzzles()
assert len(PUZZLES) == 4, len(PUZZLES)


def sol_text(p):
    return ", ".join(f"{n} – {p[n]}" for n in NAMES)


puzzle_pairs = []
for st, k in PUZZLES:
    s = solve(st, k)
    assert len(s) == 1, (st, k, s)
    cond = "faqat bittasi rost" if k == 1 else "hammasi yolg‘on"
    puzzle_pairs.append((f"{cond}: " + "; ".join(t for t, _f in st), sol_text(s[0])))

REAL = {"Ali": 5, "Vali": 3, "Soli": 4}
CHECK = [stmt("Ali", 5, True), stmt("Vali", 4, False), stmt("Soli", 5, True), stmt("Ali", 3, False), stmt("Soli", 4, False)]

# ---------- ifodalar ----------
E3 = [("A ∧ B ∧ C", lambda A, B, C: A and B and C), ("A ∧ B", lambda A, B, C: A and B), ("A", lambda A, B, C: A),
      ("A ∨ B", lambda A, B, C: A or B), ("A ∨ B ∨ C", lambda A, B, C: A or B or C)]
assert len({count(f, "ABC") for _t, f in E3}) == len(E3)

R2 = {"A": 1, "B": 0, "C": 1}
E_VAL = [("¬A ∨ B", lambda A, B, C: (not A) or B), ("A ∧ ¬B", lambda A, B, C: A and not B), ("A ∧ C", lambda A, B, C: A and C),
         ("¬(A ∨ C)", lambda A, B, C: not (A or C)), ("B ∨ ¬C", lambda A, B, C: B or not C), ("¬B ∧ (A ∨ B)", lambda A, B, C: (not B) and (A or B))]

R3 = {"A": 0, "B": 1}
E_IMP = [("A → B", lambda A, B: imp(A, B)), ("B → A", lambda A, B: imp(B, A)), ("A ↔ B", lambda A, B: eqv(A, B)),
         ("A ⊕ B", lambda A, B: xor(A, B)), ("¬A → ¬B", lambda A, B: imp(not A, not B)), ("(A ↔ B) ∨ B", lambda A, B: eqv(A, B) or B)]

# 04: a ∧ b = 1, ¬a ∨ c = 0 → a = 1, b = 1, c = 0
R4 = {"a": 1, "b": 1, "c": 0}
E4 = [("¬(a ∧ b) ∨ c", lambda a, b, c: (not (a and b)) or c), ("(a ∧ c) ∨ b", lambda a, b, c: (a and c) or b),
      ("a → c", lambda a, b, c: imp(a, c)), ("b ↔ ¬c", lambda a, b, c: eqv(b, not c)), ("¬a ∨ ¬b", lambda a, b, c: (not a) or (not b))]

# 05: sonli shartlar, X ∈ {1, …, 10}
XS = range(1, 11)
E5 = [("(X > 3) ∧ (X < 7)", lambda X: 3 < X < 7), ("(X < 3) ∨ (X > 8)", lambda X: X < 3 or X > 8),
      ("¬(X > 2)", lambda X: not X > 2), ("(X > 1) ∧ ¬(X > 9)", lambda X: 1 < X <= 9)]
assert len({sum(map(f, XS)) for _t, f in E5}) == len(E5)
F5 = ("(X > 2) ∧ ¬(X > 5)", lambda X: X > 2 and not X > 5)

# 06–07: teng kuchlilik
LAWS = [("de Morgan qonuni", "¬(A ∧ B) = ¬A ∨ ¬B", lambda A, B, C: not (A and B), lambda A, B, C: (not A) or (not B)),
        ("yutilish qonuni", "A ∨ A ∧ B = A", lambda A, B, C: A or (A and B), lambda A, B, C: A),
        ("ikki karra inkor", "¬¬A = A", lambda A, B, C: not (not A), lambda A, B, C: A),
        ("taqsimot (distributiv) qonuni", "A ∧ (B ∨ C) = A ∧ B ∨ A ∧ C", lambda A, B, C: A and (B or C), lambda A, B, C: (A and B) or (A and C))]
for _n, _t, f, g in LAWS:
    assert same(f, g, "ABC")
EQS = [("¬(A ∨ B) = ¬A ∧ ¬B", lambda A, B: not (A or B), lambda A, B: (not A) and (not B)),
       ("A → B = ¬A ∨ B", lambda A, B: imp(A, B), lambda A, B: (not A) or B),
       ("A ∧ ¬A = 0", lambda A, B: A and not A, lambda A, B: False),
       ("¬(A ∧ B) = ¬A ∧ ¬B", lambda A, B: not (A and B), lambda A, B: (not A) and (not B)),
       ("A → B = B → A", lambda A, B: imp(A, B), lambda A, B: imp(B, A))]

SIMP = [("(A ∨ B) ∧ (A ∨ ¬B)", lambda A, B: (A or B) and (A or not B), "A", lambda A, B: A),
        ("¬(¬A ∨ ¬B)", lambda A, B: not ((not A) or (not B)), "A ∧ B", lambda A, B: A and B),
        ("A ∨ ¬A ∧ B", lambda A, B: A or ((not A) and B), "A ∨ B", lambda A, B: A or B),
        ("A ∧ ¬A ∨ B", lambda A, B: (A and not A) or B, "B", lambda A, B: B),
        ("¬(A → B)", lambda A, B: not imp(A, B), "A ∧ ¬B", lambda A, B: A and not B)]
for _t, f, _s, g in SIMP:
    assert same(f, g, "AB")
TO_A = [("A ∧ B ∨ A ∧ ¬B", lambda A, B: (A and B) or (A and not B)), ("A ∨ A ∧ B", lambda A, B: A or (A and B)),
        ("A ∧ (A ∨ B)", lambda A, B: A and (A or B)), ("A ∨ B", lambda A, B: A or B), ("A ∧ ¬B", lambda A, B: A and not B)]

# 08: Eyler–Venn
F, S, FS = 300, 200, 50
VENN = [("Futbol | Shaxmat", F + S - FS), ("Futbol & Shaxmat", FS), ("Futbol & ¬Shaxmat", F - FS), ("Shaxmat & ¬Futbol", S - FS)]
assert len({n for _q, n in VENN}) == len(VENN)

# 09: parametrli
P9 = ("¬((X 6 ga karrali) → (X 4 ga karrali))", lambda X: not imp(X % 6 == 0, X % 4 == 0))
P9_OPTS = [6, 12, 18, 24, 30, 9]
P9_M = [("(X 3 ga karrali) ∧ (X > 13)", lambda X: X % 3 == 0 and X > 13),
        ("(X 5 ga karrali) ∧ ¬(X < 20)", lambda X: X % 5 == 0 and not X < 20),
        ("¬(X juft) ∧ (X > 6)", lambda X: X % 2 == 1 and X > 6),
        ("(X 4 ga karrali) ∧ (X 6 ga karrali)", lambda X: X % 4 == 0 and X % 6 == 0)]


def least(f):
    return next(x for x in range(1, 1000) if f(x))


assert len({least(f) for _t, f in P9_M}) == len(P9_M)

QS = {
    "3.1.1.01": [
        M(0, "Ali, Vali va Soli imtihonda 3, 4, 5 dan har xil ball olishdi. Shartni ballar taqsimoti bilan moslashtiring.",
          puzzle_pairs,
          ["Har bir taqsimotda (3! = 6 ta) mulohazalardan nechtasi rost ekanini sanang.",
           "Shartga mos keladigan yagona taqsimotni tanlang."]),
        KX(0, f"Ali {REAL['Ali']}, Vali {REAL['Vali']}, Soli {REAL['Soli']} ball oldi. Qaysi mulohazalar rost? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(t, f(REAL)) for t, f in CHECK],
           ["Har mulohazani haqiqiy ballar bilan solishtiring.", "«olmagan» — inkor: ball boshqa bo‘lsa, rost."]),
    ],
    "3.1.1.02": [
        M(0, "A, B, C o‘zgaruvchilarning 8 ta to‘plamidan nechtasida ifoda rost? Ifodani son bilan moslashtiring.",
          [(t, str(count(f, "ABC"))) for t, f in E3],
          ["∧ — hammasi 1 bo‘lganda, ∨ — kamida bittasi 1 bo‘lganda rost.",
           "A ∧ B ∧ C — 1; A ∧ B — 2; A — 4; A ∨ B — 6; A ∨ B ∨ C — 7."]),
        KX(0, f"A = {R2['A']}, B = {R2['B']}, C = {R2['C']}. Qaysi ifodalar rost? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, val(f, R2)) for t, f in E_VAL],
           ["Avval inkorni, keyin ∧, so‘ng ∨ ni hisoblang.", "Qiymatlarni qo‘yib, har ifodani alohida hisoblang."]),
    ],
    "3.1.1.03": [
        M(0, "Mantiqiy amalni u rost bo‘ladigan holat bilan moslashtiring.", [
            ("implikatsiya A → B", "A = 1, B = 0 dan boshqa barcha hollarda"), ("ekvivalentlik A ↔ B", "A va B bir xil bo‘lganda"),
            ("istisno qiluvchi YOKI A ⊕ B", "A va B har xil bo‘lganda"), ("kon’yunksiya A ∧ B", "faqat A = 1 va B = 1 bo‘lganda")],
            ["Har amalning rostlik jadvalini eslang.", "→ faqat 1 → 0 da yolg‘on; ↔ — tenglik; ⊕ — farq; ∧ — ikkalasi 1."], difficulty="easy"),
        KX(0, f"A = {R3['A']}, B = {R3['B']}. Qaysi ifodalar rost? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, val(f, R3)) for t, f in E_IMP],
           ["A → B faqat A = 1, B = 0 da yolg‘on.", "↔ — qiymatlar teng bo‘lsa rost, ⊕ — har xil bo‘lsa rost."]),
    ],
    "3.1.1.04": [
        M(0, "Mantiqiy amalni bajarilish tartibi (ustuvorligi) bilan moslashtiring.", [
            ("¬ (inkor)", "1-o‘rin"), ("∧ (kon’yunksiya)", "2-o‘rin"), ("∨ (diz’yunksiya)", "3-o‘rin"),
            ("→ (implikatsiya)", "4-o‘rin"), ("↔ (ekvivalentlik)", "5-o‘rin")],
            ["Qavs bo‘lmasa, amallar ustuvorlik bo‘yicha bajariladi.", "¬, ∧, ∨, →, ↔ — shu tartibda."]),
        KX(0, "a ∧ b = 1 va ¬a ∨ c = 0 ekani ma’lum. Qaysi ifodalar rost? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, val(f, R4)) for t, f in E4],
           ["a ∧ b = 1 dan a = 1, b = 1; ¬a ∨ c = 0 dan c = 0.", "Topilgan qiymatlarni har ifodaga qo‘yib hisoblang."]),
    ],
    "3.1.1.05": [
        M(0, "X butun son, 1 ≤ X ≤ 10. Ifodani u rost bo‘ladigan X lar soni bilan moslashtiring.",
          [(t, str(sum(map(f, XS)))) for t, f in E5],
          ["Har ifoda uchun 1 dan 10 gacha X larni tekshiring.", "¬(X > 2) — bu X ≤ 2 degani."]),
        KX(0, f"{F5[0]} ifoda qaysi X larda rost? Barcha to‘g‘ri javoblarni belgilang.",
           [(str(x), F5[1](x)) for x in (2, 3, 4, 5, 6)],
           ["¬(X > 5) — bu X ≤ 5.", "Demak, 2 < X ≤ 5: X = 3, 4, 5."]),
    ],
    "3.1.1.06": [
        M(0, "Mantiq qonunini formulasi bilan moslashtiring.", [(n, t) for n, t, _f, _g in LAWS],
          ["Har qonunning mohiyatini eslang.", "de Morgan — inkorni qavs ichiga kiritish; yutilish — A ∨ A ∧ B = A."]),
        KX(0, "Qaysi tengliklar har qanday A, B da to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, same(f, g, "AB")) for t, f, g in EQS],
           ["Rostlik jadvalining 4 ta qatorida ikki tomonni solishtiring.", "¬(A ∧ B) = ¬A ∨ ¬B bo‘ladi, ¬A ∧ ¬B emas; → amali o‘rin almashtirmaydi."]),
    ],
    "3.1.1.07": [
        M(0, "Ifodani uning soddalashtirilgan ko‘rinishi bilan moslashtiring.", [(t, s) for t, _f, s, _g in SIMP],
          ["De Morgan, yutilish va A ∧ ¬A = 0 qonunlaridan foydalaning.", "Natijani rostlik jadvali bilan tekshiring."]),
        KX(0, "Qaysi ifodalar A ga teng kuchli? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, same(f, lambda A, B: A, "AB")) for t, f in TO_A],
           ["Har ifodani A = 0 va A = 1 holatlarda, B ning ikki qiymatida tekshiring.", "A ∨ B va A ∧ ¬B — A ga teng emas."]),
    ],
    "3.1.1.08": [
        M(0, f"Qidiruv tizimida: «Futbol» — {F} ta, «Shaxmat» — {S} ta, «Futbol & Shaxmat» — {FS} ta sahifa. "
             "So‘rovni topiladigan sahifalar soni bilan moslashtiring.", [(q, str(n)) for q, n in VENN],
          ["Eyler–Venn diagrammasini chizing: kesishma — 50.", f"| — birlashma: {F} + {S} − {FS}; faqat Futbol: {F} − {FS}."]),
        KX(0, f"Ma’lumotlar o‘sha: «Futbol» — {F}, «Shaxmat» — {S}, ikkalasi — {FS}. Qaysi so‘rovlar kamida 200 ta sahifa topadi? "
              "Barcha to‘g‘ri javoblarni belgilang.", [(q, n >= 200) for q, n in VENN] + [("Shaxmat", S >= 200)],
           ["Har so‘rov uchun sonni hisoblang.", "Futbol | Shaxmat — 450, Futbol & ¬Shaxmat — 250, Shaxmat — 200."]),
    ],
    "3.1.1.09": [
        M(0, "X natural son. Ifodani u rost bo‘ladigan eng kichik X bilan moslashtiring.",
          [(t, str(least(f))) for t, f in P9_M],
          ["X = 1, 2, 3, … qiymatlarini ketma-ket tekshiring.", "Ikkala shart bir vaqtda bajarilishi kerak."]),
        KX(0, f"{P9[0]} ifoda rost bo‘lishi uchun X qaysi bo‘lishi mumkin? Barcha to‘g‘ri javoblarni belgilang.",
           [(str(x), P9[1](x)) for x in P9_OPTS],
           ["¬(P → Q) = P ∧ ¬Q: X 6 ga karrali, lekin 4 ga karrali emas.", "6, 18, 30 mos; 12 va 24 — 4 ga ham karrali; 9 — 6 ga karrali emas."]),
    ],
}

if __name__ == "__main__":
    add("3.1.1", QS)

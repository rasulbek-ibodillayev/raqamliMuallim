"""1.2.1a Sanoq sistemalari (o'tkazish, amallar) — moslashtirish va ko'p javobli savollar. Javoblar hisoblab yoziladi."""
from savol_xil_yordam import KX, M, add, asos

V = lambda s, b: int(s, b)                        # noqa: E731 — yozuvning o'nlik qiymati

QS = {
    "1.2.1a.01": [
        M(0, "Sonni u yozilishi mumkin bo‘lgan eng kichik asos bilan moslashtiring.", [
            ("1011", "2"), ("2012", "3"), ("705", "8"), ("A3", "11")],
            ["Asos sondagi eng katta raqamdan bitta katta bo‘ladi.", "1 → 2, 2 → 3, 7 → 8, A (10) → 11."]),
        KX(0, "Qaysi yozuvlar sakkizlik sanoq sistemasida bo‘lishi mumkin? Barcha to‘g‘ri javoblarni belgilang.",
           [(s, all(c in "01234567" for c in s)) for s in ("1777", "2050", "1839", "3608", "654")],
           ["Sakkizlikda faqat 0–7 raqamlari bor.", "8 yoki 9 qatnashgan yozuv sakkizlikda bo‘lishi mumkin emas."]),
    ],
    "1.2.1a.02": [
        M(0, "Sonni o‘nlik qiymati bilan moslashtiring.",
          [(asos(V(s, b), b), str(V(s, b))) for s, b in (("1011", 2), ("123", 4), ("21", 3), ("17", 8))],
          ["Yoyilgan shakl: har raqam asosning o‘z o‘rnidagi darajasiga ko‘paytirilib qo‘shiladi.",
           "1011₂ = 8 + 2 + 1 = 11; 123₄ = 16 + 8 + 3 = 27; 21₃ = 6 + 1 = 7; 17₈ = 8 + 7 = 15."], difficulty="easy"),
        KX(0, "Qaysi sonlar o‘nlik 10 ga teng? Barcha to‘g‘ri javoblarni belgilang.",
           [(asos(V(s, b), b), V(s, b) == 10) for s, b in (("1010", 2), ("12", 8), ("11", 9), ("20", 4), ("101", 2))],
           ["Har bir sonni yoyilgan shakl bilan o‘nlikka o‘tkazing.", "1010₂ = 10, 12₈ = 10, 11₉ = 10; 20₄ = 8, 101₂ = 5."]),
    ],
    "1.2.1a.03": [
        M(0, "O‘nlik sonni ikkilik yozuvi bilan moslashtiring.", [(str(n), asos(n, 2)) for n in (13, 6, 9, 18)],
          ["Sonni 2 ga ketma-ket bo‘lib, qoldiqlarni oxiridan boshiga yozing.", "13 = 1101₂, 6 = 110₂, 9 = 1001₂, 18 = 10010₂."],
          difficulty="easy"),
        KX(0, "Qaysi ikkilik sonlar o‘nlik 20 dan katta? Barcha to‘g‘ri javoblarni belgilang.",
           [(asos(n, 2), n > 20) for n in (21, 19, 25, 16, 31)],
           ["Ikkilik sonni o‘nlikka o‘tkazib, 20 bilan solishtiring.", "10101₂ = 21, 11001₂ = 25, 11111₂ = 31 — katta; 10011₂ = 19, 10000₂ = 16."]),
    ],
    "1.2.1a.04": [
        M(0, "Ikkilikdagi amalni natijasi bilan moslashtiring.",
          [(f"{asos(a, 2)} {op} {asos(b, 2)}", asos({"+": a + b, "−": a - b, "·": a * b}[op], 2))
           for a, op, b in ((11, "+", 6), (12, "−", 5), (5, "·", 3), (7, "+", 1))],
          ["Ikkilikda 1 + 1 = 10 (1 keyingi xonaga o‘tadi); ayirishda qarz olingan xona 2 ga teng.",
           "Tekshirish: o‘nlikka o‘tkazing — 11 + 6 = 17, 12 − 5 = 7, 5 · 3 = 15, 7 + 1 = 8."]),
        KX(0, "Qaysi tengliklar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{asos(a, 2)} + {asos(b, 2)} = {asos(c, 2)}", a + b == c) for a, b, c in ((5, 3, 8), (6, 6, 12), (9, 5, 13), (3, 4, 7), (10, 7, 18))],
           ["Har tenglikni o‘nlikda tekshiring.", "5 + 3 = 8, 6 + 6 = 12, 3 + 4 = 7 — to‘g‘ri; 9 + 5 = 14, 10 + 7 = 17."]),
    ],
    "1.2.1a.05": [
        M(0, "Sakkizlik sonni ikkilik yozuvi bilan moslashtiring.", [(asos(n, 8), asos(n, 2)) for n in (7, 29, 42, 68)],
          ["Har sakkizlik raqamni 3 ta ikkilik raqam (triada) bilan almashtiring.", "35₈ = 011 101 = 11101₂; 52₈ = 101 010; 104₈ = 001 000 100."]),
        KX(0, "Qaysi yozuvlar 101110₂ soniga teng? Barcha to‘g‘ri javoblarni belgilang.",
           [("56₈", True), ("2E₁₆", True), ("46₁₀", True), ("65₈", False), ("56₁₀", False)],
           ["101110₂ ni triadalarga ajrating: 101 110 = 56₈; tetradalarga: 10 1110 = 2E₁₆.", "O‘nlikda: 32 + 8 + 4 + 2 = 46."]),
    ],
    "1.2.1a.06": [
        M(0, "Sakkizlikdagi amalni natijasi bilan moslashtiring.",
          [(f"{asos(a, 8)} {op} {asos(b, 8)}", asos({"+": a + b, "−": a - b, "·": a * b}[op], 8))
           for a, op, b in ((15, "+", 1), (21, "+", 11), (56, "−", 7), (6, "·", 3))],
          ["Sakkizlikda 7 dan keyin 10 keladi: xonadagi yig‘indi 8 dan oshsa, 8 ni ayirib 1 ni keyingi xonaga o‘tkazing.",
           "Tekshirish o‘nlikda: 15 + 1 = 16 = 20₈; 21 + 11 = 32 = 40₈; 56 − 7 = 49 = 61₈; 6 · 3 = 18 = 22₈."]),
        KX(0, "Qaysi tengliklar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{asos(a, 8)} + {asos(b, 8)} = {asos(c, 8)}", a + b == c) for a, b, c in ((7, 1, 8), (12, 12, 24), (30, 5, 36), (63, 1, 64), (20, 20, 41))],
           ["O‘nlikka o‘tkazib tekshiring.", "7 + 1 = 8, 12 + 12 = 24, 63 + 1 = 64 — to‘g‘ri; 30 + 5 = 35, 20 + 20 = 40."]),
    ],
    "1.2.1a.07": [
        M(0, "O‘n oltilik sonni ikkilik yozuvi bilan moslashtiring.", [(asos(n, 16), asos(n, 2)) for n in (10, 243, 28, 128)],
          ["Har o‘n oltilik raqamni 4 ta ikkilik raqam (tetrada) bilan almashtiring.", "F3₁₆ = 1111 0011; 1C₁₆ = 1 1100; 80₁₆ = 1000 0000."]),
        KX(1, "Qaysi o‘n oltilik sonlar o‘nlik 200 dan katta? Barcha to‘g‘ri javoblarni belgilang.",
           [(asos(n, 16), n > 200) for n in (201, 180, 255, 199, 230)],
           ["Ikki xonali o‘n oltilik son: birinchi raqam · 16 + ikkinchi raqam.", "C9₁₆ = 201, FF₁₆ = 255, E6₁₆ = 230 — katta; B4₁₆ = 180, C7₁₆ = 199."]),
    ],
    "1.2.1a.08": [
        M(0, "O‘n oltilikdagi amalni natijasi bilan moslashtiring.",
          [(f"{asos(a, 16)} {op} {asos(b, 16)}", asos(a + b if op == "+" else a - b, 16))
           for a, op, b in ((9, "+", 7), (255, "+", 1), (160, "−", 1), (30, "+", 45))],
          ["O‘n oltilikda F dan keyin 10 keladi: xonadagi yig‘indi 16 dan oshsa, 16 ni ayirib 1 ni keyingi xonaga o‘tkazing.",
           "Tekshirish: 9 + 7 = 16 = 10₁₆; 255 + 1 = 256 = 100₁₆; 160 − 1 = 159 = 9F₁₆; 30 + 45 = 75 = 4B₁₆."]),
        KX(0, "Qaysi tengliklar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{asos(a, 16)} + {asos(b, 16)} = {asos(c, 16)}", a + b == c) for a, b, c in ((10, 5, 15), (15, 15, 30), (26, 6, 33), (200, 56, 256), (171, 1, 170))],
           ["O‘nlikka o‘tkazib tekshiring.", "A + 5 = F, F + F = 1E, C8 + 38 = 100 — to‘g‘ri; 1A + 6 = 20₁₆ (21 emas), AB + 1 = AC."]),
    ],
    "1.2.1a.09": [
        KX(0, "Qaysi ifodalarning qiymati o‘nlik 16 ga teng? Barcha to‘g‘ri javoblarni belgilang.",
           [("10₂ + 16₈", V("10", 2) + V("16", 8) == 16), ("A₁₆ + 110₂", V("A", 16) + V("110", 2) == 16),
            ("11₈ + 111₂", V("11", 8) + V("111", 2) == 16), ("F₁₆ + 10₂", V("F", 16) + V("10", 2) == 16),
            ("20₈ − 1₂", V("20", 8) - 1 == 16)],
           ["Har qo‘shiluvchini o‘nlikka o‘tkazib, keyin hisoblang.", "2 + 14 = 16; 10 + 6 = 16; 9 + 7 = 16; 15 + 2 = 17; 16 − 1 = 15."]),
        M(1, "O‘nlik 10 sonini ko‘rsatilgan asosdagi yozuvi bilan moslashtiring.",
          [(f"{b} lik", asos(10, b)) for b in (3, 4, 5, 6)],
          ["10 ni asosga ketma-ket bo‘lib, qoldiqlarni teskari tartibda yozing.", "10 = 101₃ = 22₄ = 20₅ = 14₆."]),
    ],
}

if __name__ == "__main__":
    add("1.2.1a", QS)

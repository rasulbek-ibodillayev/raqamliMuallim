"""5.3.1b Python: sikllar — moslashtirish va ko'p javobli savollar (natijalar ishga tushirib olinadi)."""
from savol_kod import KC, MC, one, py
from savol_xil_yordam import KX, M, add


def mp(text, codes, hint):
    return M(0, text, [(c, one(py(c))) for c in codes], hint)


W2 = "n = int(input())\nk = 0\nwhile n > 0:\n    n //= 2\n    k += 1\nprint(k)"
B3 = "n = int(input())\nfor i in range(2, n):\n    if n % i == 0:\n        print(i)\n        break\nelse:\n    print('tub')"
N4 = "n = int(input())\nc = 0\nfor i in range(1, n + 1):\n    for j in range(1, n + 1):\n        if i < j:\n            c += 1\nprint(c)"
T5 = "n = int(input())\na = []\nwhile n:\n    a.append(n % 10)\n    n //= 10\nprint(a)"
S6 = "a = int(input())\ns = 0\nfor d in range(1, a + 1):\n    if a % d == 0:\n        s += d\nprint(s)"

QS = {
    "5.3.1b.01": [
        mp("range bilan yozilgan kodni natijasi bilan moslashtiring.",
           ["print(list(range(4)))", "print(list(range(2, 6)))", "print(list(range(1, 10, 3)))", "print(list(range(10, 0, -3)))",
            "print(list(range(5, 2)))"],
           ["range(a, b, h): a dan boshlab, b gacha (b kirmaydi), h qadam bilan.", "Qadam musbat va a ≥ b bo‘lsa — bo‘sh ro‘yxat."]),
        KX(0, "Qaysi kodlar 0 + 1 + … + 9 yig‘indisini (45) chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(c, py(c) == "45") for c in ["print(sum(range(10)))", "print(sum([i for i in range(10)]))",
                                         "print(sum(range(1, 10)))", "print(sum(range(1, 11)))", "print(sum(range(9)))"]],
           ["range(10) — 0 dan 9 gacha; range(1, 10) — 1 dan 9 gacha (yig‘indi o‘zgarmaydi).", "range(1, 11) — 55, range(9) — 36."]),
    ],
    "5.3.1b.02": [
        MC(0, "Dasturga kiritilgan n ni natija bilan moslashtiring.", W2, (1, 5, 8, 100),
           ["Har aylanishda n ikki baravar kamayadi, k — aylanishlar soni.", "Natija — n ning ikkilik yozuvidagi raqamlar soni."],
           label=lambda v: f"n = {v}"),
        KC(0, "Dastur haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", W2,
           [("n = 0 da sikl bajarilmaydi va 0 chiqadi", py(W2, 0) == "0"), ("n = 7 da 3 chiqadi", py(W2, 7) == "3"),
            ("n = 16 da 5 chiqadi", py(W2, 16) == "5"), ("n = 16 da 4 chiqadi", py(W2, 16) == "4"), ("sikl hech qachon to‘xtamaydi", False)],
           ["n // 2 har safar kamayadi, shuning uchun sikl tugaydi.", "16 = 10000₂ — 5 ta raqam."]),
    ],
    "5.3.1b.03": [
        MC(0, "Dasturga kiritilgan n ni natija bilan moslashtiring.", B3, (9, 7, 25, 4),
           ["break — birinchi bo‘luvchida siklni to‘xtatadi; else — sikl break siz tugasa bajariladi.",
            "Eng kichik bo‘luvchi chiqadi: 9 → 3, 25 → 5, 4 → 2; 7 da bo‘luvchi yo‘q — «tub»."],
           label=lambda v: f"n = {v}"),
        KC(0, "Dasturga qaysi n kiritilsa, «tub» chiqadi? Barcha to‘g‘ri javoblarni belgilang.", B3,
           [(f"n = {v}", py(B3, v) == "tub") for v in (13, 2, 17, 21, 25)],
           ["Sikl break siz tugasa (bo‘luvchi topilmasa) else bajariladi.", "n = 2 da range(2, 2) bo‘sh — sikl bajarilmaydi, «tub»."]),
    ],
    "5.3.1b.04": [
        MC(0, "Dasturga kiritilgan n ni natija bilan moslashtiring.", N4, (2, 3, 4, 5),
           ["Ichki sikl har tashqi qadamda to‘liq bajariladi.", "i < j juftliklar soni = n · (n − 1) / 2."],
           label=lambda v: f"n = {v}"),
        KX(0, "Qaysi kodlar 6 chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(c, py(c) == "6") for c in ["print(sum(1 for i in range(2) for j in range(3)))", "print(len([(i, j) for i in range(3) for j in range(2)]))",
                                         "print(sum(i * j for i in range(1, 3) for j in range(1, 3)) - 3)",
                                         "print(sum(1 for i in range(3) for j in range(3)))", "print(len([i for i in range(3)]))"]],
           ["Ichma-ich sikl: tashqi × ichki aylanishlar soni.", "2 × 3 = 6, 3 × 2 = 6, 3 × 3 = 9."]),
    ],
    "5.3.1b.05": [
        MC(0, "Dasturga kiritilgan n ni chiqadigan ro‘yxat bilan moslashtiring.", T5, (123, 9070, 5, 41),
           ["n % 10 — oxirgi raqam, n // 10 — oxirgi raqamni tashlash.", "Raqamlar teskari tartibda yig‘iladi."],
           label=lambda v: f"n = {v}"),
        KC(0, "Dastur haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", T5,
           [("raqamlar teskari tartibda chiqadi", True), ("n = 0 da bo‘sh ro‘yxat chiqadi", py(T5, 0) == "[]"),
            ("n = 100 da [0, 0, 1] chiqadi", py(T5, 100) == "[0, 0, 1]"), ("n = 100 da [1, 0, 0] chiqadi", py(T5, 100) == "[1, 0, 0]"),
            ("sikl n marta bajariladi", False)],
           ["while n: — n nolga teng bo‘lguncha.", "Sikl raqamlar soni marta bajariladi."]),
    ],
    "5.3.1b.06": [
        MC(0, "Dasturga kiritilgan a ni natija bilan moslashtiring.", S6, (6, 7, 12, 1),
           ["Dastur a ning barcha natural bo‘luvchilari yig‘indisini hisoblaydi.", "6: 1 + 2 + 3 + 6 = 12."],
           label=lambda v: f"a = {v}"),
        KC(0, "Dastur haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", S6,
           [("a ning natural bo‘luvchilari yig‘indisini hisoblaydi", True), ("tub a uchun natija a + 1", py(S6, 13) == "14"),
            (f"a = 28 da {py(S6, 28)} chiqadi", True), ("a ning bo‘luvchilari sonini hisoblaydi", False), ("a = 1 da 0 chiqadi", py(S6, 1) == "0")],
           ["s += d — bo‘luvchining o‘zi qo‘shiladi, soni emas.", "Tub sonning bo‘luvchilari: 1 va o‘zi."]),
    ],
}

if __name__ == "__main__":
    add("5.3.1b", QS)

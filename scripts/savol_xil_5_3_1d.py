"""5.3.1d Python: funksiyalar, rekursiya, modullar, fayllar — moslashtirish va ko'p javobli savollar."""
from savol_kod import KC, MC, one, py
from savol_xil_yordam import K, KX, M, add


def mp(text, codes, hint):
    return M(0, text, [(c, one(py(c))) for c in codes], hint)


G2 = "x = 10\ndef f():\n    x = 5\n    return x\ndef g():\n    global x\n    x = 7\nprint(f(), x)\ng()\nprint(x)"
R3 = "def f(n):\n    if n <= 1:\n        return 1\n    return n * f(n - 1)\nprint(f(int(input())))"
R4 = "def F(n):\n    if n <= 2:\n        return n\n    return F(n - 1) + 2 * F(n - 2)\nprint(F(int(input())))"
FW = ("f = open('a.txt', 'w')\nf.write('salom\\n')\nf.close()\nf = open('a.txt', 'a')\nf.write('dunyo\\n')\nf.close()\n"
      "print(open('a.txt').read().split())")

QS = {
    "5.3.1d.01": [
        mp("Funksiyali kodni natijasi bilan moslashtiring.",
           ["f = lambda a, b=2: a * b; print(f(4))",
            "f = lambda a, b=2: a * b; print(f(4, 3))", "f = lambda *a: sum(a); print(f(1, 2, 3, 4))",
            "f = lambda s: s[::-1]; print(f('abc'))", "f = lambda x: x % 3 == 0; print(f(9))"],
           ["Sukut bo‘yicha qiymat argument berilmasa ishlatiladi.", "*a — ixtiyoriy sondagi argumentlar korteji."]),
        K(0, "return haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["return funksiya ishini tugatadi", "return siz funksiya None qaytaradi", "return bir nechta qiymatni kortej qilib qaytarishi mumkin",
           "return dan keyingi qatorlar ham bajariladi", "funksiyada faqat bitta return bo‘lishi mumkin"], [0, 1, 2],
          ["return — funksiyadan chiqish va qiymat qaytarish.", "Bir nechta return bo‘lishi mumkin, lekin birinchisi ishlaydi."]),
    ],
    "5.3.1d.02": [
        M(0, "Atamani ta’rifi bilan moslashtiring.", [
            ("lokal o‘zgaruvchi", "funksiya ichida yaratilib, faqat shu yerda ko‘rinadi"),
            ("global o‘zgaruvchi", "dastur darajasida yaratilib, hamma joyda o‘qiladi"),
            ("global kalit so‘zi", "funksiya ichida global o‘zgaruvchini o‘zgartirishga ruxsat beradi"),
            ("UnboundLocalError", "lokal o‘zgaruvchi qiymat berilmasdan ishlatilgan")],
            ["Ko‘rinish sohasi (scope) — o‘zgaruvchi qayerda mavjud.", "Funksiyada qiymat berilgan nom lokal hisoblanadi."]),
        KC(0, "Dastur natijasi haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", G2,
           [(f"birinchi qatorda «{py(G2).splitlines()[0]}» chiqadi", True), ("f() global x ni o‘zgartirmaydi", True),
            ("oxirgi qatorda 7 chiqadi", py(G2).splitlines()[-1] == "7"), ("birinchi qatorda «5 5» chiqadi", py(G2).splitlines()[0] == "5 5"),
            ("oxirgi qatorda 10 chiqadi", py(G2).splitlines()[-1] == "10")],
           ["f ichidagi x — lokal, global x = 10 qoladi.", "g() global x ni 7 ga o‘zgartiradi."]),
    ],
    "5.3.1d.03": [
        MC(0, "Rekursiv funksiyaga berilgan n ni natija bilan moslashtiring.", R3, (1, 3, 4, 5),
           ["f(n) = n · f(n − 1), f(1) = 1 — bu faktorial.", "4! = 24, 5! = 120."], label=lambda v: f"n = {v}"),
        K(0, "Rekursiv funksiya to‘g‘ri ishlashi uchun nima kerak? Barcha to‘g‘ri javoblarni belgilang.",
          ["to‘xtash (baza) sharti", "har chaqiriqda masala kichrayishi", "funksiya o‘zini chaqirishi", "global o‘zgaruvchi", "while sikli"],
          [0, 1, 2],
          ["Baza sharti bo‘lmasa — RecursionError.", "Global o‘zgaruvchi va sikl shart emas."]),
    ],
    "5.3.1d.04": [
        MC(0, "F(n) = n (n ≤ 2), F(n) = F(n − 1) + 2·F(n − 2) (n > 2). n ni F(n) bilan moslashtiring.", R4, (3, 4, 5, 6),
           ["Jadval tuzing: F(1) = 1, F(2) = 2, so‘ng ketma-ket hisoblang.", "F(3) = 2 + 2 = 4, F(4) = 4 + 4 = 8, …"], label=lambda v: f"F({v})"),
        KC(0, "Funksiya haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", R4,
           [(f"F(7) = {py(R4, 7)}", True), ("F(2) = 2", py(R4, 2) == "2"), ("n > 2 da har F(n) juft son", all(int(py(R4, n)) % 2 == 0 for n in range(3, 10))),
            ("F(5) = 10", py(R4, 5) == "10"), ("F(1) = 0", py(R4, 1) == "0")],
           ["F(n) = 2ⁿ⁻¹ (n ≥ 1) ekani ko‘rinadi.", "F(5) = 16."]),
    ],
    "5.3.1d.05": [
        mp("Modul funksiyali kodni natijasi bilan moslashtiring.",
           ["import math; print(math.ceil(4.2))", "import math; print(math.floor(4.8))", "import math; print(math.sqrt(49))",
            "import math; print(math.factorial(5))", "import math; print(math.gcd(12, 18))"],
           ["ceil — yuqoriga, floor — pastga yaxlitlash; sqrt — float qaytaradi.", "factorial(5) = 120, gcd — EKUB."]),
        K(0, "random.randint(1, 6) qaysi qiymatlarni qaytarishi mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["1", "6", "3", "0", "7"], [0, 1, 2],
          ["randint(a, b) — a dan b gacha (ikkalasi ham kiradi) butun son.", "0 va 7 — oraliqdan tashqarida."]),
    ],
    "5.3.1d.06": [
        M(0, "open() rejimini vazifasi bilan moslashtiring.", [
            ("'r'", "faqat o‘qish (fayl bo‘lishi shart)"), ("'w'", "yozish (eski mazmun o‘chadi)"),
            ("'a'", "oxiriga qo‘shish"), ("'x'", "faqat yangi fayl yaratish (bor bo‘lsa — xato)")],
            ["r — read, w — write, a — append, x — exclusive.", "'w' faylni tozalab yozadi."]),
        KC(0, "Dastur haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", FW,
           [(f"natija {py(FW)}", True), ("'a' rejimi eski mazmunni saqlaydi", True), ("faylda 2 ta qator bor", True),
            ("natija ['dunyo']", False), ("'a' rejimi faylni tozalaydi", False)],
           ["'w' — yangidan yozadi, 'a' — oxiriga qo‘shadi.", "Faylda «salom» va «dunyo» qatorlari."]),
    ],
}

if __name__ == "__main__":
    add("5.3.1d", QS)

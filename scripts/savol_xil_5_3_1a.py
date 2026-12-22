"""5.3.1a Python: print, turlar, shartlar — moslashtirish va ko'p javobli savollar (natijalar ishga tushirib olinadi)."""
from savol_kod import KC, MC, one, py
from savol_xil_yordam import KX, M, add


def mp(text, codes, hint):
    """Bir qatorli kod → natija moslashtirish."""
    return M(0, text, [(c, one(py(c))) for c in codes], hint)


def kp(text, codes, want, hint):
    """Natijasi `want` bo'lgan bir qatorli kodlarni belgilash."""
    return KX(0, text, [(c, py(c) == want) for c in codes], hint)


P3 = "x = int(input())\nif x % 2 == 0:\n    print('juft')\nelse:\n    print('toq')\nif x > 5:\n    print('katta')"
P5 = ("b = int(input())\nif b >= 86:\n    print('a’lo')\nelif b >= 71:\n    print('yaxshi')\n"
      "elif b >= 56:\n    print('qoniqarli')\nelse:\n    print('qoniqarsiz')")
P5K = "x = int(input())\nif x > 20:\n    print('A')\nelif x > 10:\n    print('B')\nelse:\n    print('C')"
P6 = ("a = int(input())\nb = int(input())\nif a > 0:\n    if b > 0:\n        print('I')\n    else:\n        print('IV')\n"
      "else:\n    if b > 0:\n        print('II')\n    else:\n        print('III')")

QS = {
    "5.3.1a.01": [
        mp("Python kodini u chiqaradigan natija bilan moslashtiring.",
           ["print(1, 2, 3)", "print(1, 2, 3, sep='-')", "print('1' + '2' + '3')", "print(1, 2, 3, sep=', ')", "print('1' * 3)"],
           ["print qiymatlarni sukut bo‘yicha probel bilan ajratadi; sep — ajratuvchi.", "Satrlarni + birlashtiradi, * takrorlaydi."]),
        kp("Qaysi kodlar ekranga 10 chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print(5 * 2)", "print('1' + '0')", "print(int('5') + 5)", "print('5' * 2)", "print(5 + 5.0)"], "10",
           ["Har kodni bajaring: tur muhim.", "'5' * 2 — '55'; 5 + 5.0 — 10.0."]),
    ],
    "5.3.1a.02": [
        mp("Turlarni o‘zgartiruvchi kodni natijasi bilan moslashtiring.",
           ["print(type(3 + 4.0).__name__)", "print(int(7.9))", "print(round(7.5))", "print(float(7))", "print(str(7) * 2)"],
           ["int() kasr qismni tashlaydi, round(7.5) — 8.", "float(7) — 7.0, str(7) * 2 — '77'."]),
        kp("Qaysi kodlar True chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print(type(5) == int)", "print(isinstance(5.0, float))", "print(bool('0'))", "print(bool(0))", "print(type('5') == int)"], "True",
           ["Bo‘sh bo‘lmagan satr — True, 0 — False.", "'5' — str, int emas."]),
    ],
    "5.3.1a.03": [
        MC(0, "Dasturga kiritilgan x ni ekranga chiqadigan natija bilan moslashtiring.", P3, (4, 8, 7, 3),
           ["Ikkala if alohida tekshiriladi: biri juft/toq, ikkinchisi x > 5.", "8 — «juft» va «katta», 3 — faqat «toq»."],
           label=lambda v: f"x = {v}"),
        kp("Qaysi kodlar «ha» chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print('ha' if not 0 else 'yo‘q')", "print('ha' if 5 else 'yo‘q')", "print('ha' if '' == '' else 'yo‘q')",
            "print('ha' if [] else 'yo‘q')", "print('ha' if 0 else 'yo‘q')"], "ha",
           ["0, '' va [] — yolg‘on (False) qiymatlar.", "not 0 — True."]),
    ],
    "5.3.1a.04": [
        mp("Mantiqiy amalli kodni natijasi bilan moslashtiring.",
           ["print(5 > 3 and 3 > 1)", "print(5 > 3 and 3 > 4)", "print(0 or 7)", "print(3 and 0)", "print('' or 'x')"],
           ["and — birinchi yolg‘on qiymatni (yoki oxirgisini), or — birinchi rost qiymatni qaytaradi.", "0 or 7 → 7; 3 and 0 → 0; '' or 'x' → x."]),
        kp("Qaysi kodlar «toq» chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print('toq' if 7 % 2 else 'juft')", "print('juft' if 7 % 2 == 0 else 'toq')", "print('toq' if 9 % 2 == 1 else 'juft')",
            "print('toq' if 7 % 2 == 0 else 'juft')", "print('toq' if 7 // 2 == 1 else 'juft')"], "toq",
           ["7 % 2 = 1 (rost), 7 // 2 = 3.", "Shart va tarmoqlarni diqqat bilan tekshiring."]),
    ],
    "5.3.1a.05": [
        MC(0, "Dasturga kiritilgan ballni natija bilan moslashtiring.", P5, (90, 75, 60, 40),
           ["elif zanjirida birinchi rost shart bajariladi, qolganlari tekshirilmaydi.", "90 — a’lo, 75 — yaxshi, 60 — qoniqarli."],
           label=lambda v: f"b = {v}"),
        KC(0, "Dasturga qaysi x kiritilsa, «B» chiqadi? Barcha to‘g‘ri javoblarni belgilang.", P5K,
           [(f"x = {v}", py(P5K, v) == "B") for v in (15, 11, 20, 10, 25)],
           ["B uchun 10 < x ≤ 20.", "x = 10 — C, x = 25 — A."]),
    ],
    "5.3.1a.06": [
        MC(0, "Dasturga kiritilgan a va b ni natija bilan moslashtiring.", P6, ((3, 2), (-1, 5), (-2, -2), (4, -1)),
           ["Avval tashqi shartni (a > 0), keyin ichkisini (b > 0) tekshiring.", "Dastur nuqta qaysi koordinata choragida ekanini aniqlaydi."],
           label=lambda v: f"a = {v[0]}, b = {v[1]}"),
        KC(0, "Dasturga qaysi a, b kiritilsa, «II» yoki «III» chiqadi? Barcha to‘g‘ri javoblarni belgilang.", P6,
           [(f"a = {a}, b = {b}", py(P6, a, b) in ("II", "III")) for a, b in ((-1, 5), (0, 3), (-2, -2), (4, -1), (1, 1))],
           ["a > 0 bo‘lmasa (a = 0 ham), else tarmog‘i bajariladi.", "Demak a ≤ 0 bo‘lsa — II yoki III."]),
    ],
}

if __name__ == "__main__":
    add("5.3.1a", QS)

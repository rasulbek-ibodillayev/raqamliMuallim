"""4.2.2 Blok-sxemalar — moslashtirish va ko'p javobli savollar (natijalar hisoblanadi)."""
from savol_xil_yordam import K, KX, M, add


def linear(a, b):
    c = a + b
    a = c - a
    b = c - b
    return a, b


def branch(x):
    return x + 2 if x < 0 else x - 2


def loop_sum(n):
    s, i = 0, 1
    while i <= n:
        s += i * i
        i += 2
    return s


def gcd_steps(a, b):
    k = 0
    while b:
        a, b = b, a % b
        k += 1
    return a, k


LIN = "1) a, b kiritilsin 2) c := a + b 3) a := c − a 4) b := c − b 5) a, b chiqarilsin"
BR = "1) x kiritilsin 2) agar x < 0 bo‘lsa x := x + 2, aks holda x := x − 2 3) x chiqarilsin"
LOOP = "1) n kiritilsin 2) S := 0, i := 1 3) i ≤ n ekan: S := S + i · i; i := i + 2 4) S chiqarilsin"
GCD = "1) a, b kiritilsin 2) b ≠ 0 ekan: r := a mod b; a := b; b := r 3) a chiqarilsin"

QS = {
    "4.2.2.01": [
        M(0, "Blok-sxemadagi yozuvni u joylashadigan blok bilan moslashtiring.", [
            ("S := S + i", "to‘g‘ri to‘rtburchak"), ("a, b ni kiriting", "parallelogramm"), ("x > 0 ?", "romb"),
            ("Boshlash", "oval"), ("i := 1 dan n gacha", "oltiburchak")],
            ["Amal — to‘rtburchak, kiritish/chiqarish — parallelogramm, shart — romb.", "Boshlash/tugash — oval, parametrli sikl — oltiburchak."],
            difficulty="easy"),
        K(0, "Romb (shart) blokidan nechta va qanday chiqish bo‘ladi? To‘g‘ri tasdiqlarni belgilang.",
          ["ikkita chiqish bor", "chiqishlar «ha» va «yo‘q» deb belgilanadi", "ichida taqqoslash yoki mantiqiy ifoda yoziladi",
           "faqat bitta chiqish bor", "ichida kiritish buyrug‘i yoziladi"], [0, 1, 2],
          ["Shart rost yoki yolg‘on bo‘ladi.", "Shuning uchun romb ikki yo‘nalishga ajraladi."], difficulty="easy"),
    ],
    "4.2.2.02": [
        M(0, f"Blok-sxema: {LIN}. Kiritilgan a, b ni chiqariladigan a, b bilan moslashtiring.",
          [(f"a = {a}, b = {b}", "a = {}, b = {}".format(*linear(a, b))) for a, b in ((3, 7), (5, 2), (-1, 4), (0, 9))],
          ["Qadamlarni ketma-ket bajaring.", "c = a + b; yangi a = c − a = b; yangi b = c − yangi a = a — qiymatlar almashadi."]),
        KX(0, f"Blok-sxema: {LIN}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("a va b qiymatlari almashadi", True), ("qo‘shimcha c o‘zgaruvchisi ishlatiladi", True), ("blok-sxema chiziqli", True),
            ("a = 3, b = 7 da 7, 3 chiqadi", linear(3, 7) == (7, 3)), ("blok-sxemada shart bor", False), ("a ikki baravar oshadi", False)],
           ["Qadamlarda shart ham, takror ham yo‘q.", "Natija — qiymatlar almashinuvi."]),
    ],
    "4.2.2.03": [
        M(0, f"Blok-sxema: {BR}. Kiritilgan x ni chiqariladigan qiymat bilan moslashtiring.",
          [(str(x), str(branch(x))) for x in (-5, 0, 7, -1)],
          ["Avval shartni tekshiring: x < 0 mi?", "Manfiy bo‘lsa +2, aks holda (0 ham) −2."]),
        KX(0, f"Blok-sxema: {BR}. Qaysi kiritishlarda natija manfiy bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
           [(str(x), branch(x) < 0) for x in (-5, 0, 1, -3, 2, 5)],
           ["Har x uchun natijani hisoblang.", "; ".join(f"{x} → {branch(x)}" for x in (-5, 0, 1, -3, 2, 5)) + "."]),
    ],
    "4.2.2.04": [
        M(0, f"Blok-sxema: {LOOP}. Kiritilgan n ni chiqariladigan S bilan moslashtiring.",
          [(str(n), str(loop_sum(n))) for n in (1, 3, 5, 7)],
          ["i = 1, 3, 5, … (toq sonlar) n dan oshmaguncha kvadratlari qo‘shiladi.", "n = 5: 1 + 9 + 25 = 35."]),
        KX(0, f"Blok-sxema: {LOOP}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("n dan oshmaydigan toq sonlar kvadratlari yig‘indisi hisoblanadi", True), ("n = 4 da S = 10", loop_sum(4) == 10),
            ("n = 0 da sikl bir marta ham bajarilmaydi", loop_sum(0) == 0), ("n = 2 da S = 5", loop_sum(2) == 5),
            ("juft sonlar kvadratlari qo‘shiladi", False)],
           ["i 1 dan boshlab 2 ga oshadi.", "n = 4: 1 + 9 = 10; n = 2: faqat 1."]),
    ],
    "4.2.2.05": [
        M(0, f"Blok-sxema: {GCD}. Kiritilgan a, b ni chiqariladigan a bilan moslashtiring.",
          [(f"a = {a}, b = {b}", str(gcd_steps(a, b)[0])) for a, b in ((48, 18), (35, 21), (17, 5), (100, 75))],
          ["Har qadamda (a, b) → (b, a mod b), b = 0 bo‘lguncha.", "Natija — EKUB: 48, 18 → 18, 12 → 12, 6 → 6, 0."]),
        KX(0, f"Blok-sxema: {GCD}. a = 48, b = 18 kiritildi. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"sikl {gcd_steps(48, 18)[1]} marta bajariladi", True), ("natija 6", gcd_steps(48, 18)[0] == 6),
            ("birinchi qadamdan keyin a = 18, b = 12", True), ("natija 18", False), ("sikl 1 marta bajariladi", False)],
           ["Qadamlar: (48, 18) → (18, 12) → (12, 6) → (6, 0).", "3 marta takrorlanadi, natija — 6."]),
    ],
    "4.2.2.06": [
        M(0, "«?» o‘rniga qo‘yiladigan shart yoki amalni vazifa bilan moslashtiring.", [
            ("S := 0; i := 1; [?] ekan: S := S + i; i := i + 1 — 1 dan n gacha yig‘indi", "i ≤ n"),
            ("P := 1; i := 1; i ≤ n ekan: [?]; i := i + 1 — n!", "P := P · i"),
            ("k := 0; n > 0 ekan: k := k + 1; [?] — n ning raqamlari soni", "n := n div 10"),
            ("S := 0; n > 0 ekan: [?]; n := n div 10 — raqamlar yig‘indisi", "S := S + n mod 10")],
            ["Har algoritmning maqsadini aniqlang.", "Sikl to‘xtashi uchun shart yoki o‘zgaruvchini kamaytirish kerak."]),
        KX(0, "S := 0; i := 2; [?] ekan: S := S + i; i := i + 2. 2 dan 10 gacha (10 kiradi) juft sonlar yig‘indisi uchun «?» o‘rniga "
              "qaysi shartlar yaroqli? Barcha to‘g‘ri javoblarni belgilang.",
           [("i ≤ 10", True), ("i < 11", True), ("i < 12", True), ("i < 10", False), ("i ≤ 8", False)],
           ["i qiymatlari: 2, 4, 6, 8, 10, 12.", "10 kirishi, 12 kirmasligi kerak."]),
    ],
    "4.2.2.07": [
        M(0, "Blok-sxema elementini Python kodi bilan moslashtiring.", [
            ("parallelogramm «x ni kiriting»", "x = int(input())"), ("parallelogramm «x ni chiqaring»", "print(x)"),
            ("romb «x > 0?»", "if x > 0:"), ("to‘rtburchak «S := S + x»", "S = S + x"),
            ("oltiburchak «i := 1 dan n gacha»", "for i in range(1, n + 1):")],
            ["Kiritish — input, chiqarish — print, shart — if, sikl — for.", "range(1, n + 1) — 1 dan n gacha."]),
        K(0, "Takrorlanuvchi blok-sxemani Python da qaysi operatorlar bilan yozish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["for", "while", "for va break birgalikda", "if (yolg‘iz)", "print (yolg‘iz)"], [0, 1, 2],
          ["Sikl — for yoki while.", "if — tarmoqlanish, print — chiqarish."]),
    ],
}

if __name__ == "__main__":
    add("4.2.2", QS)

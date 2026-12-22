"""5.3.1c Python: satrlar, ro'yxatlar, kortej/to'plam/lug'at — moslashtirish va ko'p javobli savollar."""
from savol_kod import KC, one, py
from savol_xil_yordam import KX, M, add


def mp(text, codes, hint):
    return M(0, text, [(c, one(py(c))) for c in codes], hint)


def kp(text, codes, want, hint):
    return KX(0, text, [(c, py(c) == want) for c in codes], hint)


S = "s = 'informatika'"
L5 = "a = [5, 2, 8, 1, 9]\nfor i in range(len(a) - 1):\n    if a[i] > a[i + 1]:\n        a[i], a[i + 1] = a[i + 1], a[i]\nprint(a)"

QS = {
    "5.3.1c.01": [
        mp(f"{S} bo‘lsa, kodni natijasi bilan moslashtiring.",
           [f"{S}; print(s[2:6])", f"{S}; print(s[-4:])", f"{S}; print(s[::3])", f"{S}; print(s.count('a'))", f"{S}; print(s.upper()[:3])"],
           ["s[a:b] — a dan b gacha (b kirmaydi); manfiy indeks oxiridan sanaladi.", "s[::3] — har uchinchi belgi."]),
        kp("Qaysi kodlar «olma» chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print('amlo'[::-1])", "print('OLMA'.lower())", "print(' olma '.strip())", "print('olmalar'[:-2])", "print('olma'.title())"], "olma",
           ["[::-1] — teskari, lower — kichik harf, strip — chetdagi probellarni olib tashlaydi.", "'olmalar'[:-2] — 'olmal', title — 'Olma'."]),
    ],
    "5.3.1c.02": [
        mp("Ro‘yxat bilan ishlovchi kodni natijasi bilan moslashtiring.",
           ["a = [1, 2, 3]; a.append(4); print(a)", "a = [1, 2, 3]; a.insert(0, 9); print(a)", "a = [1, 2, 3]; a.pop(); print(a)",
            "a = [1, 2, 3]; a.extend([7, 8]); print(a)", "a = [3, 1, 2]; a.sort(reverse=True); print(a)"],
           ["append — oxiriga bitta element, extend — ro‘yxatni qo‘shadi, insert(i, x) — i-o‘ringa.", "pop() — oxirgisini olib tashlaydi."]),
        kp("Qaysi kodlar [1, 2, 3] chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print(sorted([3, 1, 2]))", "print([1, 2] + [3])", "print(list(range(1, 4)))", "print([1, 2, 3, 4][1:])", "print([3, 2, 1][::1])"],
           "[1, 2, 3]",
           ["sorted — yangi tartiblangan ro‘yxat, + — birlashtirish.", "[1, 2, 3, 4][1:] — [2, 3, 4]; [::1] tartibni o‘zgartirmaydi."]),
    ],
    "5.3.1c.03": [
        mp("Ro‘yxat generatori yoki funksiyali kodni natijasi bilan moslashtiring.",
           ["print([x * 3 for x in range(4)])", "print([x for x in range(10) if x % 4 == 0])", "print(list(map(len, ['ab', 'c', 'def'])))",
            "print(list(filter(lambda x: x > 2, [1, 5, 2, 7])))", "print(sum([1, 2, 3]), max([4, 9, 2]))"],
           ["[ifoda for x in … if shart] — shartni qanoatlantirganlarga ifoda.", "map — har elementga funksiya, filter — shart bo‘yicha saralash."]),
        kp("Qaysi kodlar 3 chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["print(len([1, 2, 3]))", "print(min([7, 3, 5]))", "print([1, 2, 3].index(3) + 1)", "print(len('abcd'))", "print([1, 2, 3][3 - 1] + 1)"],
           "3",
           ["len — elementlar soni, min — eng kichigi, index — o‘rni (0 dan).", "[1, 2, 3].index(3) = 2, +1 → 3."]),
    ],
    "5.3.1c.04": [
        mp("Kortej, to‘plam yoki lug‘at bilan ishlovchi kodni natijasi bilan moslashtiring.",
           ["print(len({1, 2, 2, 3, 3}))", "print(sorted({3, 1} | {2, 3}))", "print(sorted({1, 2, 3} & {2, 3, 4}))",
            "d = {'a': 1, 'b': 2}; print(d['b'])", "t = (1, 2, 3); print(t[-1] * 2)"],
           ["To‘plam takrorlarni saqlamaydi; | — birlashma, & — kesishma.", "Lug‘atdan qiymat kalit bo‘yicha olinadi."]),
        KX(0, "Qaysi amallar xato beradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(c, py(c) not in ("", "OK") and py(c).endswith("Error")) for c in
            ["t = (1, 2); t[0] = 5", "d = {'a': 1}; print(d['b'])", "s = {1, 2}; print(s[0])", "d = {'a': 1}; print(d.get('b'))",
             "t = (1, 2); print(t + (3,))"]],
           ["Kortej o‘zgarmas, to‘plamda indeks yo‘q, lug‘atda yo‘q kalit — KeyError.", "get() yo‘q kalit uchun None qaytaradi."]),
    ],
    "5.3.1c.05": [
        M(0, "Algoritmni uning nomi bilan moslashtiring.", [
            ("qo‘shni elementlarni taqqoslab, kattasini oxiriga «suzdirish»", "pufakcha (bubble) saralash"),
            ("har qadamda eng kichigini topib, oldinga qo‘yish", "tanlash (selection) saralash"),
            ("har elementni tartiblangan qismdagi o‘z o‘rniga qo‘yish", "qo‘yish (insertion) saralash"),
            ("tartiblangan massivda o‘rtadan taqqoslab, yarmini tashlash", "ikkilik qidiruv"),
            ("elementlarni birma-bir boshidan tekshirish", "chiziqli qidiruv")],
            ["Har algoritm nomi uning ishlash usulini aytadi.", "Pufakcha — qo‘shnilar, tanlash — minimum, qo‘yish — o‘rniga qo‘yish."]),
        KC(0, "Dasturda pufakcha saralashning bitta o‘tishi bajariladi. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", L5,
           [(f"natija {py(L5)}", True), ("eng katta element (9) oxirida turibdi", py(L5).endswith("9]")),
            ("massiv to‘liq tartiblanadi", py(L5) == "[1, 2, 5, 8, 9]"), ("birinchi element 5 dan 2 ga almashadi", py(L5).startswith("[2")),
            ("massiv o‘zgarmaydi", py(L5) == "[5, 2, 8, 1, 9]")],
           ["Bitta o‘tishda qo‘shnilar taqqoslanib almashadi.", "Bir o‘tishdan keyin faqat eng katta element joyiga tushadi."]),
    ],
}

if __name__ == "__main__":
    add("5.3.1c", QS)

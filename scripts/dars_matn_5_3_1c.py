"""5.3.1c Python: satrlar va to'plamlar — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, T, TB, yoz

D01 = [
    T("Satr: indeks va kesma", """
**Satr (str)** — belgilar ketma-ketligi. Har bir belgining **indeksi** bor: chapdan 0, 1, 2, …, o‘ngdan −1, −2, …

**Kesma** s[a:b:k] — a dan b gacha (**b kirmaydi**), k qadam bilan:
- s[2:5] — 2, 3, 4-belgilar;
- s[:3] — boshidan 3 ta; s[3:] — 3-dan oxirigacha;
- s[::-1] — teskari satr; s[::2] — har ikkinchi belgi.

Satr **o‘zgarmas**: s[0] = 'A' xato beradi; o‘zgartirish uchun yangi satr hosil qilinadi.
"""),
    TB("Satr metodlari", ["Metod", "Natija ('Salom dunyo')"], [
        ["upper() / lower()", "'SALOM DUNYO' / 'salom dunyo'"], ["len(s)", "11"],
        ["find('d')", "6 (topilmasa −1)"], ["count('o')", "2"], ["replace('o', '0')", "'Sal0m duny0'"],
        ["split()", "['Salom', 'dunyo']"], ["s.startswith('Sa')", "True"],
    ]),
    KOD("Kesmalar", """
s = "Informatika"
print(s[2:6], s[-4:], s[::3])
print(s[::-1][:4], len(s), s.count("a"))
print(s.replace("a", "").upper())
""", natija="form tika Ioak\nakit 11 2\nINFORMTIK"),
    C("Attestatsiyada diqqat", """
Kesmada **oxirgi indeks kirmaydi**: s[2:6] — 4 ta belgi. Manfiy indeks o‘ngdan: s[-1] — oxirgi belgi.
"""),
]

D02 = [
    T("Ro‘yxat (list)", """
**Ro‘yxat** — kvadrat qavs **[ ]** ichidagi elementlar ketma-ketligi; elementlar har xil turda bo‘lishi mumkin va ro‘yxat **o‘zgaruvchan**.

Indeks va kesmalar satrdagidek ishlaydi. Asosiy metodlar:
- append(x) — oxiriga qo‘shish; insert(i, x) — i-o‘ringa qo‘yish;
- pop() — oxirgisini olib tashlash (pop(i) — i-chisini); remove(x) — birinchi x ni o‘chirish;
- sort(), reverse() — joyida saralash/teskarilash; index(x), count(x).
"""),
    KOD("Ro‘yxat ustida amallar", """
a = [5, 2, 8, 1]
a.append(7)
a.insert(1, 9)
a.remove(8)
x = a.pop()
print(a, x)
a[1::2] = [0, 0]
print(a)
""", natija="[5, 9, 2, 1] 7\n[5, 0, 2, 0]"),
    C("Attestatsiyada diqqat", """
append, insert, sort kabi metodlar **ro‘yxatni o‘zgartiradi va None qaytaradi**: b = a.sort() bo‘lsa, b = None. Kesmaga qiymat berish (a[1::2] = …) bir nechta elementni almashtiradi.
"""),
]

D03 = [
    T("Ro‘yxat funksiyalari", """
- len(a), sum(a), min(a), max(a), sorted(a) — yangi saralangan ro‘yxat (asl o‘zgarmaydi).
- **Generator (ro‘yxat yig‘ish)**: [ifoda for x in … if shart] — qisqa yozuv.
- **in** — element ro‘yxatda bormi: 3 in [1, 2, 3] → True.
- Ro‘yxatlarni qo‘shish (+) va takrorlash (*): [1] * 3 = [1, 1, 1].
"""),
    KOD("Generatorlar", """
a = [3, 8, 5, 12, 7]
juft = [x for x in a if x % 2 == 0]
kv = [x * x for x in range(1, 5)]
print(juft, kv)
print(sum(a) // len(a), max(a) - min(a), sorted(a)[1])
""", natija="[8, 12] [1, 4, 9, 16]\n7 9 5"),
    C("Attestatsiyada diqqat", """
Ro‘yxat — **kvadrat qavs [ ]**; kortej — oddiy qavs ( ), to‘plam va lug‘at — figurali qavs { }. sorted() yangi ro‘yxat qaytaradi, sort() esa asl ro‘yxatni o‘zgartiradi.
"""),
]

D04 = [
    TB("To‘plam turlari", ["Tur", "Yozilishi", "Xususiyati"], [
        ["Kortej (tuple)", "(1, 2, 3)", "o‘zgarmas, tartibli"],
        ["To‘plam (set)", "{1, 2, 3}", "takrorsiz elementlar, tartibsiz"],
        ["Lug‘at (dict)", "{'a': 1, 'b': 2}", "kalit → qiymat juftliklari"],
    ]),
    T("To‘plam amallari", """
- a | b — birlashma; a & b — kesishma; a − b — ayirma; a ^ b — simmetrik ayirma.
- set(ro‘yxat) — takrorlarni olib tashlaydi.

**Lug‘at**: d[kalit] — qiymatni olish; d[kalit] = qiymat — qo‘shish yoki o‘zgartirish; d.keys(), d.values(), d.items(); d.get(k, 0) — kalit bo‘lmasa 0.
"""),
    KOD("To‘plam va lug‘at", """
a = {1, 2, 3, 4}
b = {3, 4, 5}
print(a | b, a & b, a - b)
print(len(set([1, 1, 2, 3, 3, 3])))
d = {}
for h in "kitob":
    d[h] = d.get(h, 0) + 1
print(d["o"], len(d))
""", natija="{1, 2, 3, 4, 5} {3, 4} {1, 2}\n3\n1 5"),
    C("Attestatsiyada diqqat", """
To‘plamda takror element **saqlanmaydi**: len({1, 1, 2}) = 2. Butun sonlar to‘plami chop etilganda odatda o‘sish tartibida ko‘rinadi, lekin to‘plam tartibsiz tur.
"""),
]

D05 = [
    T("Massivda qidiruv va saralash", """
**Eng katta element va uning indeksi**: max(a), a.index(max(a)).

**Chiziqli qidiruv**: ro‘yxatni boshidan ko‘rib chiqish; topilsa — indeks, aks holda −1.

**Saralash**: sort() yoki sorted(); teskari — reverse=True; kalit bo‘yicha — key=len, key=abs va hokazo.

**Almashtirish**: a[i], a[j] = a[j], a[i].
"""),
    KOD("Saralash va almashtirish", """
a = [9, 2, 6, 1]
a[0], a[-1] = a[-1], a[0]
print(a)
print(sorted(a, reverse=True), sorted(["olma", "anor", "un"], key=len))
i = a.index(max(a))
print(i)
""", natija="[1, 2, 6, 9]\n[9, 6, 2, 1] ['un', 'olma', 'anor']\n3"),
    C("Attestatsiyada diqqat", """
key=len bo‘yicha saralashda uzunligi teng elementlar **asl tartibini saqlaydi** (barqaror saralash): «olma» «anor» dan oldin qoladi.
"""),
]

if __name__ == "__main__":
    yoz("5.3.1c", [("5.3.1c.01", D01), ("5.3.1c.02", D02), ("5.3.1c.03", D03), ("5.3.1c.04", D04), ("5.3.1c.05", D05)])

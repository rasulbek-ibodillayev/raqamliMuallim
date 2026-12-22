"""3.1.1 Mantiqiy amallar va ifoda qiymati — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Mulohaza", """
**Mulohaza** — rost yoki yolg‘onligi haqida aniq aytish mumkin bo‘lgan darak gap. «Toshkent — O‘zbekiston poytaxti» — rost mulohaza; «5 < 2» — yolg‘on mulohaza. «Soat necha?» yoki «x > 3» (x noma’lum) — mulohaza emas.

Mantiqda rost **1** (ROST, True), yolg‘on **0** (YOLG‘ON, False) bilan belgilanadi.
"""),
    T("«Faqat bittasi rost» masalalari", """
Bunday masalalarda **barcha mumkin bo‘lgan holatlarni** jadvalga yozib, har birida nechta mulohaza rost ekanini sanash eng ishonchli yo‘l.

**Misol.** Olim, Bek va Jasur 1-, 2-, 3-o‘rinlarni egallashdi. Mulohazalardan faqat bittasi rost: «Olim — 1-o‘rin», «Bek 1-o‘rin emas», «Jasur — 3-o‘rin». Jasur 1-o‘rin olmagani ma’lum.
"""),
    TB("Holatlarni tekshirish", ["Olim", "Bek", "Jasur", "Rostlar soni"], [
        ["1", "2", "3", "3"], ["1", "3", "2", "2"], ["2", "1", "3", "1 ✓"],
        ["2", "3", "1", "Jasur 1-o‘rin — shartga zid"], ["3", "1", "2", "0"], ["3", "2", "1", "Jasur 1-o‘rin — shartga zid"],
    ]),
    T("Javob", """
Faqat bitta holat qoladi: **Olim — 2, Bek — 1, Jasur — 3**.

Tezroq usul: har bir mulohazani navbat bilan «rost» deb faraz qiling, qolganlarini «yolg‘on» deb oling va ziddiyat chiqmasligini tekshiring.
"""),
    C("Attestatsiyada diqqat", """
Qo‘shimcha shartni («… olmagani ma’lum») unutmang — usiz bir nechta javob chiqishi mumkin. «Hammasi yolg‘on» masalasida har bir mulohazaning **inkorini** rost deb oling.
"""),
]

D02 = [
    T("Asosiy mantiqiy amallar", """
- **Inkor (EMAS, ¬A)** — qiymatni teskarisiga o‘zgartiradi: ¬1 = 0, ¬0 = 1.
- **Kon’yunksiya (VA, A ∧ B, mantiqiy ko‘paytirish)** — faqat **ikkalasi ham 1** bo‘lsa 1.
- **Diz’yunksiya (YOKI, A ∨ B, mantiqiy qo‘shish)** — **kamida bittasi 1** bo‘lsa 1.

Dasturlashda: not, and, or (Python); !, &&, || (JavaScript).
"""),
    TB("Rostlik jadvali", ["A", "B", "¬A", "A ∧ B", "A ∨ B"], [
        ["0", "0", "1", "0", "0"], ["0", "1", "1", "0", "1"], ["1", "0", "0", "0", "1"], ["1", "1", "0", "1", "1"],
    ]),
    T("Jadval ustunini yozish", """
Attestatsiyada natija ustuni AB = 00, 01, 10, 11 tartibida ketma-ket yoziladi: A ∧ B → **0001**, A ∨ B → **0111**.

**Misol.** ¬A ∧ B: avval ¬A ustuni 1100, keyin B (0101) bilan VA: 1·0, 1·1, 0·0, 0·1 → **0100**.
"""),
    C("Attestatsiyada diqqat", """
Qatorlar tartibi **00, 01, 10, 11** (ikkilik sanoq kabi). Boshqa tartibda yozilsa, javob boshqacha ko‘rinadi.
"""),
]

D03 = [
    T("Implikatsiya, ekvivalentlik, XOR", """
- **Implikatsiya (A → B, «agar A bo‘lsa, B»)** — faqat **A = 1, B = 0** bo‘lganda 0, qolgan hollarda 1. «Rostdan yolg‘on kelib chiqmaydi».
- **Ekvivalentlik (A ↔ B, A ≡ B)** — qiymatlar **teng** bo‘lsa 1.
- **XOR (A ⊕ B, istisno YOKI)** — qiymatlar **har xil** bo‘lsa 1; ekvivalentlikning inkori.
"""),
    TB("Rostlik jadvali", ["A", "B", "A → B", "A ↔ B", "A ⊕ B"], [
        ["0", "0", "1", "1", "0"], ["0", "1", "1", "0", "1"], ["1", "0", "0", "0", "1"], ["1", "1", "1", "1", "0"],
    ]),
    T("Implikatsiyani almashtirish", """
Foydali formula: **A → B = ¬A ∨ B**.

**Misol.** A → ¬B: faqat A = 1 va ¬B = 0 (ya’ni B = 1) bo‘lsa 0. Ustun: 00 → 1, 01 → 1, 10 → 1, 11 → 0 → **1110**.
"""),
    C("Attestatsiyada diqqat", """
Implikatsiya **yolg‘on asosda doim rost**: A = 0 bo‘lsa, B qanday bo‘lishidan qat’i nazar A → B = 1. A → B va B → A bir xil emas.
"""),
]

D04 = [
    T("Amallar ustuvorligi", """
Qavs bo‘lmasa, amallar quyidagi tartibda bajariladi:

1. **¬** (inkor)
2. **∧** (VA)
3. **∨** (YOKI), ⊕
4. **→** (implikatsiya)
5. **↔** (ekvivalentlik)

Masalan, A ∨ B ∧ C = A ∨ (B ∧ C); ¬A ∧ B = (¬A) ∧ B.
"""),
    T("Berilgan shartlardan qiymat topish", """
**Misol.** a ∧ b = 1 va ¬a ∨ c = 0 bo‘lsa:
1. a ∧ b = 1 → **a = 1, b = 1**.
2. ¬a ∨ c = 0 → ikkalasi ham 0 → ¬a = 0 (mos) va **c = 0**.

Endi ifodalarni hisoblaymiz:
- ¬(a ∧ b) ∨ c = ¬1 ∨ 0 = 0 → «= 1» degan da’vo **noto‘g‘ri**.
- (a ∧ c) ∧ (b ∨ c) = 0 ∧ 1 = 0 → «= 0» **to‘g‘ri**.
"""),
    SB("python", """
a, b, c = True, True, False
print("not (a and b) or c =", not (a and b) or c)
print("(a and c) and (b or c) =", (a and c) and (b or c))
print("(b or not c) and (not a or c) =", (b or not c) and (not a or c))
""", "Ifoda qiymatini hisoblash", "Qiymatlarni o‘zgartiring. Python’da ham not > and > or ustuvorligi amal qiladi."),
    C("Attestatsiyada diqqat", """
Avval berilgan shartlardan **har bir o‘zgaruvchining qiymatini** toping, so‘ng ifodalarni hisoblang. «VA = 1» — hammasi 1; «YOKI = 0» — hammasi 0.
"""),
]

D05 = [
    T("Sonli shartlar", """
Mulohaza ichida taqqoslashlar bo‘lishi mumkin: (X > 3) ∧ (X < 10). Avval har bir taqqoslashni alohida yeching, keyin mantiqiy amalni qo‘llang:
- **∧** — ikkala shart **bir vaqtda** bajarilishi kerak (oraliqlar kesishmasi);
- **∨** — kamida bittasi (oraliqlar birlashmasi);
- **¬(X < 6)** — bu X ≥ 6.
"""),
    T("Misol: eng katta qiymat", """
(X · (X + 1) < 42) ∧ (X · X < 50) rost bo‘ladigan eng katta butun X?

1. X · (X + 1) < 42: X = 5 → 30 ✓, X = 6 → 42 < 42 ✗. Demak X ≤ 5.
2. X · X < 50: X ≤ 7.
3. Ikkalasi bir vaqtda: X ≤ 5 → javob **5**.

Eng katta qiymatni topishda chegaradagi sonni **albatta tekshiring**: qat’iy tengsizlikda (<) chegara kirmaydi.
"""),
    SB("python", """
for x in range(10, -1, -1):
    if x * (x + 1) < 42 and x * x < 50:
        print("eng katta X =", x)
        break
""", "Tanlab tekshirish", "Shartlarni o‘zgartiring yoki eng kichik X ni toping."),
    C("Attestatsiyada diqqat", """
**¬(X < 6)** = X ≥ 6 (X > 6 emas!). Inkor qat’iy tengsizlikni noqat’iyga aylantiradi.
"""),
]

D06 = [
    TB("Mantiq qonunlari", ["Qonun", "Formula"], [
        ["Ikki karra inkor", "¬¬A = A"],
        ["De Morgan", "¬(A ∧ B) = ¬A ∨ ¬B;  ¬(A ∨ B) = ¬A ∧ ¬B"],
        ["O‘rin almashtirish", "A ∧ B = B ∧ A;  A ∨ B = B ∨ A"],
        ["Taqsimot", "A ∧ (B ∨ C) = A ∧ B ∨ A ∧ C;  A ∨ B ∧ C = (A ∨ B) ∧ (A ∨ C)"],
        ["Idempotentlik", "A ∧ A = A;  A ∨ A = A"],
        ["Uchinchisi istisno", "A ∨ ¬A = 1;  A ∧ ¬A = 0"],
        ["Yutilish", "A ∨ A ∧ B = A;  A ∧ (A ∨ B) = A"],
        ["Implikatsiya", "A → B = ¬A ∨ B"],
    ]),
    T("De Morgan qonuni — misol", """
Inkorni qavs ichiga kiritganda: har bir o‘zgaruvchi inkor qilinadi va **∧ ↔ ∨ almashadi**.

¬(A ∨ ¬B) = ¬A ∧ ¬¬B = **¬A ∧ B**.

¬(A ∧ B) = **¬A ∨ ¬B**.
"""),
    C("Attestatsiyada diqqat", """
Inkorni qavsga kiritganda amal belgisini almashtirishni unutmang: ¬(A ∧ B) ≠ ¬A ∧ ¬B. Ikki inkor bir-birini yo‘qotadi: ¬¬B = B.
"""),
]

D07 = [
    T("Soddalashtirish usullari", """
Ifodani soddalashtirish — qonunlar yordamida unga teng kuchli, qisqaroq ifodani topish. Ko‘p ishlatiladigan qadamlar:

1. Implikatsiyani almashtirish: A → B = ¬A ∨ B.
2. Inkorni De Morgan bilan qavs ichiga kiritish.
3. Umumiy ko‘paytuvchini qavsdan chiqarish.
4. A ∨ ¬A = 1, A ∧ ¬A = 0, A ∧ 1 = A, A ∨ 0 = A.
"""),
    T("Misollar", """
**A ∨ A ∧ ¬B** = A ∧ (1 ∨ ¬B) = A ∧ 1 = **A** (yutilish qonuni).

**A ∧ B ∨ A ∧ ¬B** = A ∧ (B ∨ ¬B) = A ∧ 1 = **A**.

**(A ∨ B) ∧ (A ∨ ¬B)** = A ∨ (B ∧ ¬B) = A ∨ 0 = **A**.
"""),
    SB("python", """
from itertools import product
f = lambda A, B: (A or B) and (A or not B)
g = lambda A, B: A
print("teng kuchli:", all(f(A, B) == g(A, B) for A, B in product([0, 1], repeat=2)))
""", "Teng kuchlilikni tekshirish", "f va g ga boshqa ifodalar yozing."),
    C("Attestatsiyada diqqat", """
Shubha bo‘lsa, ikkala ifoda uchun **rostlik jadvalini** tuzib solishtiring: barcha qatorlarda natija bir xil bo‘lsa — teng kuchli.
"""),
]

D08 = [
    T("Eyler–Venn diagrammalari", """
To‘plamlar orasidagi munosabatni doiralar bilan tasvirlash. Mantiq bilan bog‘lanishi:
- **A ∧ B (VA, &)** — doiralar **kesishmasi**;
- **A ∨ B (YOKI, |)** — doiralar **birlashmasi**;
- **¬A** — A doirasidan tashqari soha.

Qidiruv tizimlarida so‘rovlar xuddi shunday ishlaydi: «Informatika & Matematika» — ikkala so‘z bor sahifalar.
"""),
    MM("Ikki to‘plam", """
flowchart LR
  A["Faqat A<br/>(A & ¬B)"] --- AB["A & B<br/>kesishma"] --- B["Faqat B<br/>(¬A & B)"]
""", "Ikki to‘plam: faqat A, kesishma A va B, faqat B; birlashma — uchala qism"),
    T("Asosiy formula", """
**|A ∨ B| = |A| + |B| − |A ∧ B|**

Kesishma ikki marta sanalgani uchun bir marta ayiriladi.

**Misol.** «Informatika» — 560, «Matematika» — 420, «Informatika & Matematika» — 180. «Informatika | Matematika» = 560 + 420 − 180 = **800**.

**Teskari masala.** Futbol 450, Shaxmat 380, Futbol | Shaxmat 710 → Futbol & Shaxmat = 450 + 380 − 710 = **120**.
"""),
    C("Attestatsiyada diqqat", """
**&** — kamroq natija (kesishma), **|** — ko‘proq (birlashma). Uch so‘zli so‘rovlarda diagramma chizib, har bir sohani alohida hisoblang.
"""),
]

D09 = [
    T("Parametrli masalalar", """
Ifodada X ga bog‘liq mulohazalar bo‘ladi (masalan, «X 3 ga karrali»). Ifodani avval **soddalashtiring**, so‘ng X ga qo‘yiladigan shartni aniqlang.

Asosiy almashtirish: **¬(P → Q) = P ∧ ¬Q**, chunki implikatsiya faqat P = 1, Q = 0 da yolg‘on.
"""),
    T("Misol", """
¬((X 6 ga karrali) → (X 4 ga karrali)) rost bo‘lishi uchun:
X **6 ga karrali** VA X **4 ga karrali emas**.

Variantlar: 12 (4 ga karrali ✗), 18 (6 ga karrali, 4 ga emas ✓), 24 (✗), 9 (6 ga emas ✗). Javob: **18**.
"""),
    SB("python", """
for x in [9, 12, 18, 24, 30]:
    p, q = x % 6 == 0, x % 4 == 0
    print(x, "→", not ((not p) or q))      # ¬(P → Q)
""", "Variantlarni tekshirish", "Shartlarni o‘zgartiring (masalan, 3 va 7 ga karrali)."),
    C("Attestatsiyada diqqat", """
**¬(P → Q)** — bu «P rost, Q yolg‘on». Ko‘pincha xato qilib «Q → P» yoki «¬P → ¬Q» deb o‘qiladi.
"""),
]

if __name__ == "__main__":
    yoz("3.1.1", [("3.1.1.01", D01), ("3.1.1.02", D02), ("3.1.1.03", D03), ("3.1.1.04", D04), ("3.1.1.05", D05),
                  ("3.1.1.06", D06), ("3.1.1.07", D07), ("3.1.1.08", D08), ("3.1.1.09", D09)])

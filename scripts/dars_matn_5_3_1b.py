"""5.3.1b Python: sikllar — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, T, TB, yoz

D01 = [
    T("for sikli", """
**for** sikli ketma-ketlik (range, satr, ro‘yxat) elementlarini navbat bilan oladi:

for i in range(…):
    tana

**range** shakllari:
- range(n) — 0, 1, …, n − 1
- range(a, b) — a, a + 1, …, b − 1 (**b kirmaydi**)
- range(a, b, k) — a dan k qadam bilan; k manfiy bo‘lsa — kamayib boradi
"""),
    TB("range misollari", ["Ifoda", "Qiymatlar"], [
        ["range(4)", "0, 1, 2, 3"], ["range(2, 6)", "2, 3, 4, 5"], ["range(1, 10, 3)", "1, 4, 7"],
        ["range(10, 0, -3)", "10, 7, 4, 1"], ["range(5, 5)", "bo‘sh"],
    ]),
    KOD("Satr va ro‘yxat bo‘yicha sikl", """
s = 0
for i in range(1, 10, 3):
    s += i
print(s)
for harf in "abc":
    print(harf * 2, end=" ")
""", natija="12\naa bb cc "),
    C("Attestatsiyada diqqat", """
range ning **ikkinchi chegarasi kirmaydi**. Aylanishlar soni: range(a, b) da b − a ta. Manfiy qadamda boshlang‘ich son katta bo‘lishi kerak.
"""),
]

D02 = [
    T("while sikli", """
**while** sikli shart **rost ekan** takrorlanadi. Aylanishlar soni oldindan noma’lum bo‘lganda ishlatiladi. Tana ichida shartga ta’sir qiluvchi o‘zgaruvchi o‘zgarishi shart — aks holda sikl **cheksiz** bo‘ladi.
"""),
    KOD("2 ning darajalari", """
n = 1
k = 0
while n < 100:
    n *= 2
    k += 1
print(n, k)
""", natija="128 7"),
    T("Kuzatish", """
n: 1 → 2 → 4 → 8 → 16 → 32 → 64 → 128. 128 < 100 yolg‘on — to‘xtaydi. Natija: n = **128**, aylanishlar k = **7**.

Siklning **oxirgi** qiymati shartdan **oshib ketgan** bo‘ladi — chunki shart tana bajarilgandan keyin tekshiriladi.
"""),
    C("Attestatsiyada diqqat", """
Sikldan keyingi o‘zgaruvchi qiymati shartni **buzgan** birinchi qiymat (128, 64 emas). Chegarani tekshirishda < va <= farqiga e’tibor bering.
"""),
]

D03 = [
    T("break, continue, else", """
- **break** — siklni darhol to‘xtatadi.
- **continue** — joriy aylanishning qolgan qismini o‘tkazib, keyingisiga o‘tadi.
- **sikl else** — sikl **break siz** (oxirigacha) tugasa bajariladi.
"""),
    KOD("continue va break", """
for i in range(1, 10):
    if i % 3 == 0:
        continue
    if i > 7:
        break
    print(i, end=" ")
""", natija="1 2 4 5 7 "),
    KOD("Sikl else: tub sonni tekshirish", """
n = 21
for d in range(2, n):
    if n % d == 0:
        print("tub emas, bo‘luvchi", d)
        break
else:
    print("tub")
""", natija="tub emas, bo‘luvchi 3"),
    C("Attestatsiyada diqqat", """
continue **siklni tugatmaydi**, faqat qolgan qatorlarni o‘tkazib yuboradi. Sikl else break bo‘lmasagina ishlaydi.
"""),
]

D04 = [
    T("Ichma-ich sikllar", """
Ichki sikl tashqi siklning **har bir** aylanishida to‘liq bajariladi. Ichki tananing bajarilishlar soni = tashqi × ichki (agar ichki range tashqi o‘zgaruvchiga bog‘liq bo‘lmasa).

Ichki range tashqi o‘zgaruvchiga bog‘liq bo‘lsa (range(i)), har aylanishni alohida sanang.
"""),
    KOD("Sanash", """
k = 0
for i in range(3):
    for j in range(4):
        k += 1
print(k)
t = 0
for i in range(1, 5):
    for j in range(i):
        t += 1
print(t)
""", natija="12\n10"),
    T("Ikkinchi siklni tushuntirish", """
i = 1 → 1 marta, i = 2 → 2, i = 3 → 3, i = 4 → 4. Jami 1 + 2 + 3 + 4 = **10**.
"""),
    C("Attestatsiyada diqqat", """
Ichki range ning chegarasi **i ga bog‘liq** bo‘lsa, ko‘paytirmang — yig‘indini hisoblang.
"""),
]

D05 = [
    T("Ro‘yxatni o‘zgartiruvchi sikllar", """
Sikl ichida ro‘yxatga element qo‘shish (**append**), o‘zgartirish yoki almashtirish natijani qadam-baqadam kuzatishni talab qiladi.

Foydali usul: jadval tuzing — aylanish raqami, i, ro‘yxatning holati.
"""),
    KOD("append bilan to‘ldirish", """
a = []
for i in range(1, 5):
    for j in range(i):
        a.append(2 * i - 1)
print(a)
""", natija="[1, 3, 3, 5, 5, 5, 7, 7, 7, 7]"),
    KOD("Qo‘shni elementlarni almashtirish", """
a = [4, 1, 3, 2]
for i in range(len(a) - 1):
    if a[i] > a[i + 1]:
        a[i], a[i + 1] = a[i + 1], a[i]
print(a)
""", natija="[1, 3, 2, 4]"),
    C("Attestatsiyada diqqat", """
Almashtirishdan keyin keyingi taqqoslash **yangi** ro‘yxat bilan bajariladi. Pufakchali saralashning bitta o‘tishi faqat eng katta elementni oxiriga olib boradi, ro‘yxat to‘liq saralanmaydi.
"""),
]

D06 = [
    T("Sonlar bilan algoritmlar", """
- **Raqamlar yig‘indisi**: while n > 0: s += n % 10; n //= 10.
- **Bo‘luvchilar**: for d in range(1, n + 1): if n % d == 0.
- **Tub son**: 1 va o‘zidan boshqa bo‘luvchisi yo‘q.
- **EKUB**: Evklid algoritmi — while b: a, b = b, a % b.
- **Mukammal son**: o‘zidan boshqa bo‘luvchilari yig‘indisi o‘ziga teng (6, 28, 496).
"""),
    KOD("Bir nechta algoritm", """
n = 3594
s = 0
while n > 0:
    s += n % 10
    n //= 10
print(s)
print(sum(d for d in range(1, 11) if 10 % d == 0))
a, b = 84, 36
while b:
    a, b = b, a % b
print(a)
""", natija="21\n18\n12"),
    C("Attestatsiyada diqqat", """
«Dastur nimani hisoblaydi?» savolida kichik son (masalan, 6) bilan kodni qo‘lda bajarib ko‘ring: 1 + 2 + 3 + 6 = 12 chiqsa — bo‘luvchilar yig‘indisi.
"""),
]

if __name__ == "__main__":
    yoz("5.3.1b", [("5.3.1b.01", D01), ("5.3.1b.02", D02), ("5.3.1b.03", D03), ("5.3.1b.04", D04),
                   ("5.3.1b.05", D05), ("5.3.1b.06", D06)])

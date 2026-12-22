"""1.2.1b Sanoq sistemalari: murakkab masalalar va kompyuter arifmetikasi — dars matni (20.12)."""
from dars_matn_yordam import C, SB, T, TB, yoz

D01 = [
    T("Turli asosdagi sonlarni taqqoslash", """
Har xil asosda yozilgan sonlarni bevosita solishtirib bo‘lmaydi: 100₂ (= 4) 99₁₀ dan kichik, garchi «uzunroq» ko‘rinsa ham. Ishonchli usul:

1. Har bir sonni **o‘nlikka** o‘tkazing.
2. O‘nlikdagi qiymatlarni solishtiring.
3. Javobni **sonlarning tartib raqamlari** bilan yozing (masalan, 3, 1, 2).

Tezroq usul — hammasini **ikkilikka** o‘tkazish (sakkizlik va o‘n oltilikdan ikkilikka guruhlar bilan bir zumda o‘tiladi) va ikkilik yozuvlarni uzunligi, so‘ng chapdan solishtirish.
"""),
    T("Misol", """
«O‘sish tartibida joylashtiring: 1) 10011100₂ 2) 9F₁₆ 3) 222₈»

- 10011100₂ = 128 + 16 + 8 + 4 = 156
- 9F₁₆ = 9·16 + 15 = 159
- 222₈ = 2·64 + 2·8 + 2 = 146

O‘sish tartibi: 146 < 156 < 159 → **3, 1, 2**.
"""),
    SB("python", """
sonlar = [("10011100", 2), ("9F", 16), ("222", 8)]
qiymat = [(int(s, q), i + 1, f"{s}({q})") for i, (s, q) in enumerate(sonlar)]
for v, nomer, yozuv in sorted(qiymat):
    print(nomer, yozuv, "=", v)
""", "Taqqoslab tartiblash", "sonlar ro‘yxatiga o‘zingiz son qo‘shing."),
    C("Attestatsiyada diqqat", """
Savolda **o‘sish** yoki **kamayish** tartibi so‘ralganini tekshiring — ikkala variant ham javoblar ichida bo‘ladi. Javob sonlarning qiymati emas, ularning **tartib raqamlari** bilan yoziladi.
"""),
]

D02 = [
    T("Shartli eng kichik va eng katta sonlar", """
q asosda **eng kichik k xonali** son — 100…0 (qᵏ⁻¹), **eng katta** — barcha raqamlari q − 1 bo‘lgan son (qᵏ − 1).

Agar sonda ma’lum raqam **albatta qatnashishi** kerak bo‘lsa, eng kichik son uchun o‘sha raqamni **eng o‘ngdagi** (eng kichik og‘irlikdagi) razryadga qo‘yamiz, qolganini iloji boricha kichik qilamiz:
- 8 likda 5 qatnashgan eng kichik 3 xonali son: **105₈** = 69.
- 16 likda C qatnashgan eng kichik 3 xonali son: **10C₁₆** = 268.
"""),
    T("Oraliqdagi sonlar soni", """
A dan B gacha (ikkala chegara ham kiradi) butun sonlar soni: **B − A + 1**. Chegaralar kirmasa — B − A − 1.

**Misol.** 105₈ = 69 va 10C₁₆ = 268 orasida (chegaralar bilan): 268 − 69 + 1 = **200** ta son.
"""),
    T("Ketma-ket yozilgan raqamlar", """
«1 dan N gacha sonlar ketma-ket yozilsa, nechta raqam ishlatiladi?» kabi masalalarda sonlarni **xonalar soni** bo‘yicha guruhlang. O‘nlikda: 1–9 → 9 ta bir xonali, 10–99 → 90 ta ikki xonali, 100–999 → 900 ta uch xonali. q asosda xuddi shunday: bir xonalilar q − 1 ta, ikki xonalilar (q − 1)·q ta va hokazo.
"""),
    C("Attestatsiyada diqqat", """
«Orasida» so‘zidan keyin **chegaralar kiradimi** — qavsdagi izohni albatta o‘qing. +1 ni unutish — eng ko‘p uchraydigan xato.
"""),
]

D03 = [
    T("Kasr qismli sonlar", """
Verguldan keyingi razryadlar asosning **manfiy darajalariga** mos keladi: q⁻¹, q⁻², …

**Ikkilikdan o‘nlikka:** 101,11₂ = 4 + 1 + 1·2⁻¹ + 1·2⁻² = 5 + 0,5 + 0,25 = **5,75**.

Eslab qoling: 2⁻¹ = 0,5; 2⁻² = 0,25; 2⁻³ = 0,125; 2⁻⁴ = 0,0625.
"""),
    T("O‘nlik kasrni ikkilikka", """
Butun qism odatdagidek bo‘lish orqali o‘tkaziladi. Kasr qism esa **2 ga ketma-ket ko‘paytiriladi**: har safar hosil bo‘lgan butun qism (0 yoki 1) navbatdagi raqam bo‘ladi va u yuqoridan pastga o‘qiladi.

**Misol.** 0,375: 0,375·2 = 0,75 (0); 0,75·2 = 1,5 (1); 0,5·2 = 1,0 (1). Javob: **0,011₂**.

Kasrli sonlar ustida amallarda vergullarni bir ustunga tekislang: 101011₂ − 10101,1₂ = 43 − 21,5 = 21,5 = **10101,1₂**.
"""),
    SB("python", """
x = 0.375
raqamlar = []
for _ in range(8):
    x *= 2
    raqamlar.append(int(x))
    x -= int(x)
    if x == 0:
        break
print("0," + "".join(map(str, raqamlar)))
""", "Kasrni ikkilikka", "x ga 0.1 yozib ko‘ring — ikkilikda u cheksiz davriy kasr bo‘ladi."),
    C("Attestatsiyada diqqat", """
Kasr qismni o‘tkazishda **ko‘paytiriladi**, butun qismni — **bo‘linadi**. Kasr raqamlari **yuqoridan pastga** o‘qiladi (butun qismdagiga teskari).
"""),
]

D04 = [
    T("Noma’lum asosni topish", """
«245 + 164 = 420 qaysi sanoq sistemasida?» kabi savollarda ikki yo‘l bor:

**1. Pastki chegara.** Eng katta raqam 6 → asos kamida 7.

**2. Ustunlab tekshirish.** O‘ngdan: 5 + 4 = 9, natijada 0 yozilgan va 1 o‘tgan bo‘lishi kerak → 9 = q + 0 → **q = 9**. Keyingi ustun: 4 + 6 + 1 = 11 = 9 + 2 → 2 ✓. Oxirgi: 2 + 1 + 1 = 4 ✓.
"""),
    T("Tenglama tuzish usuli", """
Har bir sonni q orqali yoyib, tenglama tuzish mumkin:

54 + 43 = 107 → (5q + 4) + (4q + 3) = q² + 7 → 9q + 7 = q² + 7 → q² = 9q → **q = 9**.

Tenglama usuli ko‘paytirish va murakkab ifodalarda qulay; qo‘shishda ustunlab tekshirish tezroq.
"""),
    SB("python", """
def tekshir(a, b, c):
    for q in range(2, 17):
        try:
            if int(a, q) + int(b, q) == int(c, q):
                print("asos:", q)
        except ValueError:
            pass        # bu asosda bunday raqam yo‘q
tekshir("36", "25", "63")
""", "Asosni tanlab topish", "Boshqa tengliklarni tekshiring; ba’zan bir nechta asos to‘g‘ri chiqadi."),
    C("Attestatsiyada diqqat", """
Javob variantidagi asos sondagi **eng katta raqamdan katta** bo‘lishi shart — kichik asosli variantlarni darhol tashlang. Topgan asosingizni barcha ustunlarda tekshiring.
"""),
]

D05 = [
    T("Oxirgi raqam — qoldiq", """
Sonning q asosdagi **oxirgi raqami** — uni **q ga bo‘lgandagi qoldiq**. Oxirgi k ta raqam — qᵏ ga bo‘lgandagi qoldiq.

Shu sababli «aⁿ soni q likda qanday raqam bilan tugaydi?» savoli — «aⁿ ni q ga bo‘lgandagi qoldiq nechaga teng?» degani.
"""),
    T("Darajaning qoldig‘i", """
Qoldiqlar davriy takrorlanadi. 7 ni 8 ga bo‘lgan qoldiq 7, ya’ni −1 ga teng:
- 7¹ → 7, 7² = 49 → 1, 7³ → 7, 7⁴ → 1, …
- Toq daraja → **7**, juft daraja → **1**.

Demak 7²⁷ 8 likda **7** bilan, 7³⁰ esa **1** bilan tugaydi.

3 ni 4 ga bo‘lganda qoldiq 3 (≡ −1): 3¹⁰ — juft daraja → **1**.
"""),
    TB("Boshqa foydali xossalar", ["Xossa", "Misol"], [
        ["Ikkilikda juft son 0 bilan, toq son 1 bilan tugaydi", "14 = 1110₂, 15 = 1111₂"],
        ["qᵏ soni q likda 1 va k ta noldan iborat", "8³ = 1000₈, 2⁵ = 100000₂"],
        ["qᵏ − 1 soni q likda k ta (q − 1) raqamidan iborat", "2⁵ − 1 = 11111₂, 8² − 1 = 77₈"],
    ]),
    SB("python", """
a, n, q = 7, 27, 8
print("qoldiq:", pow(a, n, q))
print("oxirgi raqam (8 likda):", oct(a ** n)[-1])
""", "Oxirgi raqamni tekshirish", "a, n, q ni o‘zgartirib, qoldiqlar davrini kuzating."),
    C("Attestatsiyada diqqat", """
Katta darajani hisoblashga urinmang — **qoldiqlar davrini** toping (odatda 1–4 qadamda takrorlanadi).
"""),
]

D06 = [
    T("Bitli (razryadli) amallar", """
Bitli amallar sonlarning **ikkilik yozuvidagi har bir razryad** ustida alohida bajariladi:

- **&** (VA) — ikkala bit 1 bo‘lsa 1.
- **|** (YOKI) — kamida bittasi 1 bo‘lsa 1.
- **^** (XOR) — bitlar har xil bo‘lsa 1.
- **~** (inkor) — Python’da ~x = −x − 1.
- **<<**, **>>** — siljitish: x << k = x · 2ᵏ, x >> k = x // 2ᵏ.
"""),
    TB("Misol: 6 va 11", ["", "8", "4", "2", "1", "Natija"], [
        ["6", "0", "1", "1", "0", ""], ["11", "1", "0", "1", "1", ""],
        ["6 & 11", "0", "0", "1", "0", "2"], ["6 | 11", "1", "1", "1", "1", "15"], ["6 ^ 11", "1", "1", "0", "1", "13"],
    ]),
    T("Hisoblash tartibi", """
1. Ikkala sonni ikkilikka o‘tkazing va bir xil uzunlikka keltiring (oldiga nol qo‘shing).
2. Har bir ustunda amalni bajaring.
3. Natijani o‘nlikka qaytaring.

**Misol.** 12 & 10: 1100 & 1010 = 1000 = **8**. 5 << 2 = 5 · 4 = **20**.
"""),
    SB("python", """
a, b = 6, 11
print(f"{a:04b} & {b:04b} = {a & b:04b} = {a & b}")
print(f"{a:04b} | {b:04b} = {a | b:04b} = {a | b}")
print(f"{a:04b} ^ {b:04b} = {a ^ b:04b} = {a ^ b}")
print("~a =", ~a, "| a << 2 =", a << 2, "| b >> 1 =", b >> 1)
""", "Bitli amallar", "a va b ni o‘zgartirib, har bir ustunni o‘zingiz tekshiring."),
    C("Attestatsiyada diqqat", """
**|** — bu qo‘shish emas: 6 | 11 = 15, 6 + 11 = 17. Ikkala sonda 1 bo‘lgan razryad faqat bir marta hisobga olinadi.
"""),
]

D07 = [
    T("Manfiy sonlar: qo‘shimcha kod", """
Kompyuter manfiy butun sonlarni **qo‘shimcha kodda** saqlaydi. −x ni hosil qilish:
1. x ning ikkilik kodini yozing.
2. Barcha bitlarni teskarisiga almashtiring (inversiya).
3. 1 qo‘shing.

**Misol (8 bit).** 9 = 00001001 → inversiya 11110110 → +1 → **11110111** = −9.

Eng chap (ishora) biti: 0 — musbat, 1 — manfiy. Python’da sonlar cheksiz uzunlikda, ammo bitli amallar xuddi shu qoida bo‘yicha ishlaydi: manfiy sonning chap tomoni cheksiz 1 lar bilan to‘ldirilgan deb qaraladi.
"""),
    T("Manfiy son bilan & amali", """
**−9 & 8:** −9 = …11110111, 8 = 00001000. 8 ning yagona 1 biti (3-razryad) −9 da 0 → natija **0**.

**−10 & 6:** 10 = 1010 → inversiya …0101 → +1 → …0110, ya’ni −10 = …11110110. 6 = 0110 → & → 0110 = **6**.

Foydali qoida: **−x = ~x + 1**, ya’ni ~x = −x − 1.
"""),
    SB("python", """
x = -10
print(format(x & 0xFF, "08b"), "(-10 ning 8 bitli qo‘shimcha kodi)")
print("-10 & 6 =", -10 & 6, "| -9 & 8 =", -9 & 8, "| ~5 =", ~5)
""", "Qo‘shimcha kod", "x ni o‘zgartiring; x & 0xFF manfiy sonning oxirgi 8 bitini ko‘rsatadi."),
    C("Attestatsiyada diqqat", """
Qo‘shimcha kodda avval **inversiya**, keyin **+1** — tartibni almashtirmang. Natijani tekshirish: x + (−x) ning oxirgi 8 biti 00000000 bo‘lishi kerak.
"""),
]

D08 = [
    T("Haqiqiy sonlar: suzuvchi nuqta", """
Kompyuter haqiqiy (kasr) sonlarni **suzuvchi nuqtali** (normallashgan) shaklda saqlaydi:

**X = m · qᵖ**

- **m — mantissa**: sonning qiymatli raqamlari; normallashgan shaklda 0,1 ≤ |m| < 1 (birinchi raqami 0 emas).
- **p — tartib (daraja)**: asos qaysi darajaga ko‘tarilishini, ya’ni vergul qayerga «suzib» borishini bildiradi.
- **q — asos** (o‘nlikda 10, kompyuterda 2).
"""),
    T("Misollar", """
- 0,00345 = **0,345 · 10⁻²** (vergul 2 xona o‘ngga surildi → tartib −2).
- 1234,5 = **0,12345 · 10⁴**.
- −0,07 = −0,7 · 10⁻¹.

Mantissaga ajratilgan bitlar **aniqlikni**, tartibga ajratilganlar esa sonlarning **diapazonini** (qanchalik katta yoki kichik bo‘lishini) belgilaydi.
"""),
    SB("python", """
print(0.1 + 0.2)              # ikkilikda 0,1 aniq yozilmaydi
print(0.1 + 0.2 == 0.3)
print(f"{0.00345:e}")         # ilmiy (suzuvchi nuqta) yozuv
""", "Suzuvchi nuqtaning aniqligi", "Natija nega 0.30000000000000004 ekanini o‘ylab ko‘ring."),
    C("Attestatsiyada diqqat", """
Normallashgan shaklda mantissa **0,1 dan kichik bo‘lmaydi**: 0,0345 · 10⁻¹ — normallashgan emas, to‘g‘risi 0,345 · 10⁻². Tartib vergul **o‘ngga** surilsa manfiy, **chapga** surilsa musbat.
"""),
]

if __name__ == "__main__":
    yoz("1.2.1b", [("1.2.1b.01", D01), ("1.2.1b.02", D02), ("1.2.1b.03", D03), ("1.2.1b.04", D04),
                   ("1.2.1b.05", D05), ("1.2.1b.06", D06), ("1.2.1b.07", D07), ("1.2.1b.08", D08)])

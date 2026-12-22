"""3.1.2 Rostlik jadvali — dars matni (20.12)."""
from dars_matn_yordam import C, SB, T, TB, yoz

D01 = [
    T("Rostlik jadvali", """
**Rostlik jadvali** — mantiqiy ifodaning o‘zgaruvchilar qiymatlarining **barcha** mumkin bo‘lgan to‘plamlarida qanday qiymat olishini ko‘rsatuvchi jadval.

n ta o‘zgaruvchi bo‘lsa, jadvalda **2ⁿ** ta qator bo‘ladi: 2 o‘zgaruvchi — 4 qator, 3 — 8, 4 — 16.
"""),
    T("Tuzish tartibi", """
1. Qatorlar sonini toping: 2ⁿ.
2. O‘zgaruvchilar qiymatlarini ikkilik sanoq tartibida yozing: 000, 001, 010, …, 111.
3. Amallar ustuvorligiga qarab **oraliq ustunlar** qo‘shing (avval ¬, keyin ∧, keyin ∨, →).
4. Oxirgi ustun — ifodaning qiymati.
"""),
    TB("Namuna: (A ∨ B) ∧ ¬A", ["A", "B", "A ∨ B", "¬A", "Natija"], [
        ["0", "0", "0", "1", "0"], ["0", "1", "1", "1", "1"], ["1", "0", "1", "0", "0"], ["1", "1", "1", "0", "0"],
    ]),
    T("Sonli shart bilan", """
(X > 1) ∧ (X < 3) rost bo‘lishi uchun ikkala qism ham rost bo‘lishi kerak: 1 < X < 3 → butun son **X = 2**. Bu ham rostlik jadvalining bir qatori: (X > 1) = 1, (X < 3) = 1.
"""),
    C("Attestatsiyada diqqat", """
Qatorlar soni o‘zgaruvchilar soniga bog‘liq, ifodaning uzunligiga emas: 4 o‘zgaruvchi → **16** qator.
"""),
]

D02 = [
    T("Murakkab ifoda: jadval bo‘lagi", """
Ko‘p o‘zgaruvchili (masalan, 6 ta) ifoda uchun to‘liq jadval 64 qator bo‘ladi, shuning uchun attestatsiyada faqat **bir necha qator** beriladi va qaysi ifoda shu qatorlarga mos kelishi so‘raladi.

Usul: har bir variantni berilgan qatorlarga **qo‘yib** tekshiring. Bitta qatorda mos kelmasa — variant tashlanadi.
"""),
    T("Tez tekshirish", """
- **∧ bilan bog‘langan qavslar** (… ) ∧ ( … ) ∧ ( … ): natija 0 bo‘lishi uchun bitta qavs 0 bo‘lishi yetarli. Natijasi 0 bo‘lgan qatorni toping va har bir variantda biror qavs 0 bo‘ladimi — qarang.
- **∨ bilan bog‘langan qavslar**: natija 1 bo‘lishi uchun bitta qavs 1 bo‘lishi yetarli. Natijasi 1 bo‘lgan qatordan boshlang.

**Misol.** Qator A=1 B=1 C=0 D=0 E=0 F=0, X = 0. (A ∨ D) ∧ (B ∨ E) ∧ (C ∨ F): C ∨ F = 0 → natija 0 ✓. Variant (A ∧ B) ∨ (C ∧ F) esa bu qatorda 1 beradi → tashlanadi.
"""),
    SB("python", """
qatorlar = [((1,1,0,0,0,0), 0), ((1,0,1,0,1,0), 1), ((0,1,0,1,1,1), 1), ((0,0,1,1,0,1), 0)]
f = lambda A, B, C, D, E, F: (A or D) and (B or E) and (C or F)
for q, x in qatorlar:
    print(q, "kutilgan", x, "→", int(bool(f(*q))))
""", "Variantni qatorlarda tekshirish", "f ga boshqa variant yozib, qaysi qatorda mos kelmasligini toping."),
    C("Attestatsiyada diqqat", """
Variant **barcha** berilgan qatorlarda mos kelishi kerak. Avval eng «qulay» qatorni tekshiring — u ko‘p variantni birdaniga tashlab yuboradi.
"""),
]

D03 = [
    T("Teng kuchli ifodalar", """
Ikki ifoda **teng kuchli** (≡), agar o‘zgaruvchilarning **barcha** qiymatlarida ularning natijasi bir xil bo‘lsa. Tekshirishning ikki yo‘li:
1. Ikkala ifoda uchun rostlik jadvalini tuzib, natija ustunlarini solishtirish.
2. Mantiq qonunlari bilan birini ikkinchisiga aylantirish.
"""),
    T("Misollar", """
**¬(A ∧ ¬B)** = ¬A ∨ B = **A → B**.

**A ∨ (B ∧ C)** = **(A ∨ B) ∧ (A ∨ C)** (taqsimot qonuni).

**¬A ∨ ¬B** = **¬(A ∧ B)** (De Morgan).
"""),
    TB("Tekshiruv: ¬(A ∧ ¬B) va A → B", ["A", "B", "¬(A ∧ ¬B)", "A → B"], [
        ["0", "0", "1", "1"], ["0", "1", "1", "1"], ["1", "0", "0", "0"], ["1", "1", "1", "1"],
    ]),
    C("Attestatsiyada diqqat", """
Ikki ifoda bitta qatorda farq qilsa ham **teng kuchli emas**. Implikatsiyani doim ¬A ∨ B ga almashtirib solishtiring.
"""),
]

D04 = [
    T("Jadval bo‘lagidan ifodani aniqlash", """
Bu masala oldingi darsning teskarisi: qatorlar va X qiymatlari berilgan, variantlardan qaysi biri X ni ifodalashini topish kerak.

**∨ bilan bog‘langan juftliklar** (A ∧ B) ∨ (C ∧ D) ∨ (E ∧ F) uchun:
- X = 1 bo‘lgan qatorda kamida bitta juftlik ikkalasi 1 bo‘lishi kerak;
- X = 0 bo‘lgan qatorda **hech bir** juftlik to‘liq 1 bo‘lmasligi kerak.
"""),
    T("Misol", """
Qator A=0 B=1 C=0 D=1 E=0 F=1, X = 0. (A ∧ B) = 0, (C ∧ D) = 0, (E ∧ F) = 0 → natija 0 ✓.
Qator A=1 B=1 C=1 D=0 E=0 F=0, X = 1. (A ∧ B) = 1 → natija 1 ✓.

Agar variantda (A ∨ B) ∧ … kabi tuzilma bo‘lsa, birinchi qatordayoq A ∨ B = 1 bo‘lib, tekshirish davom etadi — shunday qilib har bir variant qatorma-qator tekshiriladi.
"""),
    C("Attestatsiyada diqqat", """
Natijasi **0** bo‘lgan qatorlar ko‘pincha noto‘g‘ri variantlarni tezroq tashlaydi: ∨ li ifoda 0 bo‘lishi uchun **hamma** qismi 0 bo‘lishi kerak.
"""),
]

D05 = [
    T("Rost qatorlar sonini sanash", """
Ifoda nechta qatorda 1 bo‘lishini topish uchun to‘liq jadval tuzish yoki **mantiqiy mulohaza** bilan sanash mumkin.

**Misol.** ¬A ∨ B ∧ C (3 o‘zgaruvchi, 8 qator):
- A = 0 bo‘lsa, ¬A = 1 → B, C qanday bo‘lmasin 1: **4** qator.
- A = 1 bo‘lsa, B ∧ C = 1 bo‘lishi kerak: **1** qator.
- Jami: **5**.

**Misol.** A ∨ B ∨ C — faqat hammasi 0 bo‘lgan qatorda 0: 8 − 1 = **7**.
"""),
    SB("python", """
from itertools import product
f = lambda A, B, C: (not A) or (B and C)
rost = [q for q in product([0, 1], repeat=3) if f(*q)]
print(len(rost), "ta qator:", rost)
""", "Rost qatorlarni sanash", "f ni o‘zgartiring: A and not B or not C."),
    C("Attestatsiyada diqqat", """
Ko‘pincha **0 qatorlarni** sanash osonroq: natija = 2ⁿ − (yolg‘on qatorlar). ∨ ifoda faqat hamma qismi 0 bo‘lganda 0.
"""),
]

D06 = [
    T("Ustunlarni o‘zgaruvchilarga moslash", """
Jadval bo‘lagida ustunlar sarlavhasiz (aralash tartibda) berilsa, har bir mumkin bo‘lgan moslikni tekshirish kerak. 3 o‘zgaruvchi uchun 3! = 6 ta moslik bor.

Tezlashtirish: ifodaning tuzilishidan foydalaning. Masalan, F = (x ∧ ¬y) ∨ ¬z da **F = 0** bo‘lishi uchun z = 1 va (x ∧ ¬y) = 0 bo‘lishi shart. F = 0 bo‘lgan qatorlarda qaysi ustun doim 1 — o‘sha **z**.
"""),
    T("Kichik misol", """
F(x, y) = x ∧ ¬y. Qatorlar: «1 0 → F = 0», «0 1 → F = 1».
- 1-ustun = x, 2-ustun = y bo‘lsa: (x = 1, y = 0) → F = 1, lekin jadvalda 0 ✗.
- 1-ustun = y, 2-ustun = x: (y = 1, x = 0) → 0 ✓; (y = 0, x = 1) → 1 ✓.

Javob: **yx**.
"""),
    SB("python", """
from itertools import permutations
F = lambda x, y, z: (x or y) and not z
qatorlar = [((1, 0, 0), 1), ((0, 1, 1), 0), ((0, 0, 0), 0), ((1, 1, 0), 0)]
for nomlar in permutations("xyz"):
    if all(int(bool(F(**dict(zip(nomlar, q))))) == f for q, f in qatorlar):
        print("".join(nomlar))
""", "Barcha mosliklarni tekshirish", "F va qatorlarni o‘zgartirib, nechta tartib mos kelishini kuzating."),
    C("Attestatsiyada diqqat", """
Jadvalda **bitta** o‘zgaruvchi aniqlansa, qolgan ikkitasi uchun faqat 2 ta variant qoladi — har birini barcha qatorlarda tekshiring.
"""),
]

if __name__ == "__main__":
    yoz("3.1.2", [("3.1.2.01", D01), ("3.1.2.02", D02), ("3.1.2.03", D03), ("3.1.2.04", D04),
                  ("3.1.2.05", D05), ("3.1.2.06", D06)])

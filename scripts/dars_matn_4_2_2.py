"""4.2.2 Blok-sxemalar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    TB("Blok-sxema elementlari", ["Blok", "Ichiga nima yoziladi", "Misol"], [
        ["Oval", "Boshlash / Tugatish", "Boshlash"],
        ["Parallelogramm", "kiritish yoki chiqarish", "a, b ni kiriting; S ni chiqaring"],
        ["To‘g‘ri to‘rtburchak", "hisoblash, o‘zlashtirish", "S := S + i"],
        ["Romb", "shart; chiqishlari «ha» va «yo‘q»", "a > b?"],
        ["Oltiburchak", "parametrli sikl", "i := 1 dan n gacha"],
    ]),
    T("Qoidalar", """
- Blok-sxema bitta **Boshlash** va bitta **Tugatish** blokiga ega.
- Bloklar **strelkalar** bilan tutashtiriladi; yo‘nalish ko‘rsatilmasa — yuqoridan pastga.
- Rombdan **ikkita** chiqish bor: shart rost (ha) va yolg‘on (yo‘q).
- «:=» — **o‘zlashtirish** belgisi: o‘ng tomondagi qiymat chapdagi o‘zgaruvchiga yoziladi.
"""),
    C("Attestatsiyada diqqat", """
Tarmoqlanuvchi jarayon — **romb**. Hisoblash amali «S := S + i» — **to‘g‘ri to‘rtburchak** (romb emas, chunki bu shart emas).
"""),
]

D02 = [
    T("Chiziqli blok-sxema", """
Chiziqli blok-sxemada bloklar ketma-ket, bir martadan bajariladi. Natijani topish uchun **kuzatish jadvali** tuzing: har bir qadamdan keyin barcha o‘zgaruvchilar qiymatini yozing.

O‘zlashtirishda avval o‘ng tomon **eski qiymatlar** bilan hisoblanadi, so‘ng chapdagi o‘zgaruvchi yangilanadi.
"""),
    TB("Misol: a := 4; b := a · 3; a := b − a; b := a + b", ["Qadam", "a", "b"], [
        ["a := 4", "4", "—"], ["b := a · 3", "4", "12"], ["a := b − a", "8", "12"], ["b := a + b", "8", "20"],
    ]),
    T("Qiymatlarni almashtirish", """
Uchinchi o‘zgaruvchisiz almashtirish: a := a + b; b := a − b; a := a − b. a = 3, b = 10:
1. a := 13
2. b := 13 − 10 = 3
3. a := 13 − 3 = 10
Natija: a = 10, b = 3 — qiymatlar almashdi.
"""),
    C("Attestatsiyada diqqat", """
Har qadamda **eng oxirgi** qiymatdan foydalaning: a := b − a dagi a — oldingi qadamdagi a. Jadvalsiz «boshda» hisoblash xatoga olib keladi.
"""),
]

D03 = [
    T("Tarmoqlanuvchi blok-sxema", """
Romb shartini tekshiradi: rost bo‘lsa «ha» tarmog‘i, yolg‘on bo‘lsa «yo‘q» tarmog‘i bajariladi, keyin tarmoqlar qayta birlashadi.

**To‘liq tarmoqlanish** — ikkala tarmoqda ham amal bor. **Qisqa tarmoqlanish** — faqat bitta tarmoqda amal, ikkinchisi to‘g‘ridan birlashadi.
"""),
    MM("Misol", """
flowchart TD
  B(["Boshlash"]) --> K[/"x ni kiriting"/]
  K --> R{"x mod 2 = 0?"}
  R -- ha --> H["y := x div 2"]
  R -- yo‘q --> Y["y := 3 · x + 1"]
  H --> CH[/"y ni chiqaring"/]
  Y --> CH
  CH --> T(["Tugatish"])
""", "Tarmoqlanuvchi blok-sxema: x juft bo‘lsa y = x div 2, aks holda y = 3x + 1; y chiqariladi"),
    T("Kuzatish", """
x = 7: 7 mod 2 = 1 ≠ 0 → «yo‘q» → y := 3 · 7 + 1 = **22**.
x = 12: juft → y := 12 div 2 = **6**.

**mod** — bo‘linmaning qoldig‘i, **div** — butun qismi: 17 mod 5 = 2, 17 div 5 = 3.
"""),
    C("Attestatsiyada diqqat", """
Shartni **manfiy sonlar** bilan ehtiyot bo‘lib tekshiring: x = −3 da x < 0 rost. «Blok-sxema qanday vazifani bajaradi?» savolida ikkala tarmoqni ham so‘z bilan ifodalang.
"""),
]

D04 = [
    T("Takrorlanuvchi blok-sxema", """
Sikl — shart **rost ekan** tana takrorlanadi. Har aylanishda sikl o‘zgaruvchisi (i) o‘zgaradi; shart yolg‘on bo‘lganda sikldan chiqiladi.

Natijani topish uchun **har bir aylanishni** jadvalga yozing: i, shart, S.
"""),
    TB("Misol: S := 0; i := 2; i ≤ 8 ekan: S := S + i; i := i + 2", ["Aylanish", "i", "i ≤ 8?", "S"], [
        ["boshida", "2", "", "0"], ["1", "2 → 4", "ha", "2"], ["2", "4 → 6", "ha", "6"],
        ["3", "6 → 8", "ha", "12"], ["4", "8 → 10", "ha", "20"], ["—", "10", "yo‘q", "20 (chiqariladi)"],
    ]),
    T("Vazifani aniqlash", """
Yuqoridagi sikl 2 dan 8 gacha **juft sonlar yig‘indisini** hisoblaydi: 2 + 4 + 6 + 8 = **20**.

Ko‘paytma (P := P · i) uchun boshlang‘ich qiymat **1**, yig‘indi (S := S + i) uchun **0** bo‘ladi.
"""),
    C("Attestatsiyada diqqat", """
Oxirgi aylanishni tekshiring: shart **i ≤ 8** bo‘lsa, i = 8 ham qo‘shiladi; **i < 8** bo‘lsa — qo‘shilmaydi. Qadam (i := i + 2) sonlarning juft yoki toqligini belgilaydi.
"""),
]

D05 = [
    T("Blok-sxemani ijro etish", """
Murakkab blok-sxemalarda sikl ichida tarmoqlanish bo‘ladi. Eng mashhur misol — **Evklid algoritmi** (EKUB):

a ≠ b ekan: agar a > b bo‘lsa a := a − b, aks holda b := b − a. Natija — a.
"""),
    TB("Misol: a = 48, b = 30", ["Qadam", "a", "b"], [
        ["boshida", "48", "30"], ["a > b", "18", "30"], ["b > a", "18", "12"], ["a > b", "6", "12"], ["b > a", "6", "6"],
    ]),
    T("Natija", """
a = b = **6** — bu 48 va 30 ning eng katta umumiy bo‘luvchisi (EKUB).

Agar sonlardan biri ikkinchisiga bo‘linsa (36 va 144), natija kichik songa teng: EKUB = 36.
"""),
    SB("python", """
a, b = 48, 30
while a != b:
    if a > b:
        a -= b
    else:
        b -= a
    print(a, b)
print("EKUB =", a)
""", "Evklid algoritmi", "Boshqa juftliklarni sinab ko‘ring."),
    C("Attestatsiyada diqqat", """
Agar blok-sxema EKUB ni hisoblashini tanib olsangiz, qadamlarni sanamay ham javobni topasiz: 45 va 75 uchun EKUB = 15.
"""),
]

D06 = [
    T("Yetishmayotgan shartni topish", """
Blok-sxemaning bir qismi «?» bilan berilib, vazifasi aytiladi. Har bir variantni **chegaraviy qiymatlarda** tekshiring.

**Misol.** S := 0; i := a; [?] ekan: S := S + i · i; i := i + 1. Vazifa — a dan b gacha (b kiradi) kvadratlar yig‘indisi.
- **i ≤ b** — i = b da ham tana bajariladi ✓
- i < b — b ning kvadrati qo‘shilmaydi ✗
- i ≤ b + 1 — ortiqcha (b + 1)² qo‘shiladi ✗
"""),
    T("Yetishmayotgan amalni topish", """
P := 1; i := 1; i ≤ n ekan: [?]; i := i + 1. Vazifa — n! (1 · 2 · … · n). Tana **P := P · i** bo‘lishi kerak.

Tekshirish uchun kichik n (masalan, n = 3) olib, har variantni qo‘lda bajaring: natija 6 chiqishi kerak.
"""),
    C("Attestatsiyada diqqat", """
**≤ va < farqi** bitta qo‘shimcha aylanish beradi — bu farq aynan javob variantlarida tekshiriladi. Kichik qiymatlar bilan sinab ko‘ring.
"""),
]

D07 = [
    TB("Blok-sxemadan Python’ga", ["Blok-sxema", "Python"], [
        ["Parallelogramm «x ni kiriting»", "x = int(input())"],
        ["Parallelogramm «S ni chiqaring»", "print(S)"],
        ["To‘rtburchak «S := S + i»", "S = S + i  (yoki S += i)"],
        ["Romb «x > 0?» ha/yo‘q", "if x > 0: … else: …"],
        ["Sikl «i ≤ n ekan»", "while i <= n:"],
        ["Parametrli sikl «i = 1…n»", "for i in range(1, n + 1):"],
    ]),
    T("range bilan sikl", """
**range(a, b, k)** — a dan boshlab k qadam bilan, **b gacha (b kirmaydi)**.

**Misol.** s = 0; for i in range(2, 12, 4): s += i. i qiymatlari: 2, 6, 10 (14 > 12 — to‘xtaydi). s = 2 + 6 + 10 = **18**.
"""),
    SB("python", """
s = 0
for i in range(2, 12, 4):
    s += i
    print("i =", i, "s =", s)
print(s)
""", "Siklni kuzatish", "range parametrlarini o‘zgartiring."),
    C("Attestatsiyada diqqat", """
range ning **oxirgi qiymati kirmaydi**: range(1, 10) — 1 dan 9 gacha. Blok-sxemadagi «i ≤ n» Python’da range(…, n + 1) bo‘ladi.
"""),
]

if __name__ == "__main__":
    yoz("4.2.2", [("4.2.2.01", D01), ("4.2.2.02", D02), ("4.2.2.03", D03), ("4.2.2.04", D04),
                  ("4.2.2.05", D05), ("4.2.2.06", D06), ("4.2.2.07", D07)])

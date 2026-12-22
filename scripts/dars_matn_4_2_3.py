"""4.2.3 Ijrochilar: Robot, Toshbaqa, chizuvchi — dars matni (20.12)."""
from dars_matn_yordam import C, SB, T, TB, yoz

D01 = [
    T("O‘quv ijrochilari", """
Algoritmlashni o‘rganishda **o‘quv ijrochilari** ishlatiladi: ularning buyruqlar tizimi kichik va natija ko‘zga ko‘rinadi.

- **Robot** — katakli maydonda yuradi, devorlarni tekshiradi, kataklarni bo‘yaydi.
- **Toshbaqa (LOGO tili)** — ekranda yurib, iz (chiziq) qoldiradi.
- **Chizuvchi** — koordinata tekisligida pero bilan chizadi.
"""),
    TB("Toshbaqa (LOGO) buyruqlari", ["Buyruq", "Vazifa"], [
        ["FD n (FORWARD)", "n qadam oldinga"], ["BK n (BACK)", "n qadam orqaga"],
        ["RT a (RIGHT)", "a gradusga o‘ngga burilish"], ["LT a (LEFT)", "a gradusga chapga burilish"],
        ["PU (PEN UP)", "peroni ko‘tarish — iz qoldirmaydi"], ["PD (PEN DOWN)", "peroni tushirish — iz qoldiradi"],
        ["REPEAT n [ … ]", "qavs ichidagi buyruqlarni n marta takrorlash"],
    ]),
    C("Attestatsiyada diqqat", """
**LT** — chapga, **RT** — o‘ngga burilish (left/right). Burilish buyruqlari toshbaqani **joyidan siljitmaydi**, faqat yo‘nalishini o‘zgartiradi. PU dan keyin toshbaqa yuradi, lekin chizmaydi.
"""),
]

D02 = [
    T("Robot ijrochisi", """
Robot katakli maydonda yuradi. Buyruqlari: **YUQORIGA**, **PASTGA**, **CHAPGA**, **O‘NGGA** (yonidagi son — kataklar soni, son bo‘lmasa — 1 katak), shuningdek devorni tekshirish va katakni bo‘yash.

Oxirgi joyni topish uchun **gorizontal** va **vertikal** siljishlarni alohida qo‘shing: o‘ngga +, chapga −; yuqoriga +, pastga −.
"""),
    T("Misol", """
O‘NGGA 2, YUQORIGA 3, CHAPGA 5, PASTGA:
- gorizontal: +2 − 5 = −3 → **3 katak chapda**;
- vertikal: +3 − 1 = +2 → **2 katak yuqorida**.

TAKRORLA 3 [YUQORIGA 2, O‘NGGA]: har aylanishda +2 yuqoriga, +1 o‘ngga → 3 ta aylanishda **6 yuqoriga, 3 o‘ngga**.
"""),
    C("Attestatsiyada diqqat", """
Sonsiz buyruq (masalan, «O‘NGGA») — **1 katak**. TAKRORLA ichidagi siljishlarni aylanishlar soniga ko‘paytiring.
"""),
]

D03 = [
    T("Toshbaqaning harakati", """
Toshbaqa boshida odatda **yuqoriga** qaragan bo‘ladi. FD — qaragan tomonga yuradi, RT 90 — o‘ngga buriladi.

Masofa so‘ralsa, harakatni **koordinatalar** bilan kuzating: yuqoriga — y ortadi, o‘ngga — x ortadi.
"""),
    T("Misol: boshlang‘ich nuqtagacha masofa", """
FD 50 RT 90 FD 120:
1. FD 50 — 50 birlik yuqoriga: (0, 50).
2. RT 90 — endi o‘ngga qaraydi.
3. FD 120 — 120 birlik o‘ngga: (120, 50).

Boshlang‘ich nuqtagacha masofa — to‘g‘ri burchakli uchburchak gipotenuzasi: √(120² + 50²) = √16 900 = **130**.

Pifagor uchliklari tez-tez uchraydi: 3–4–5, 5–12–13, 6–8–10, 9–12–15.
"""),
    SB("python", """
import math
x, y, burchak = 0, 0, 90          # 90° — yuqoriga
for buyruq, n in [("FD", 50), ("RT", 90), ("FD", 120)]:
    if buyruq == "FD":
        x += n * math.cos(math.radians(burchak)); y += n * math.sin(math.radians(burchak))
    elif buyruq == "RT":
        burchak -= n
    elif buyruq == "LT":
        burchak += n
print(round(x, 2), round(y, 2), "masofa:", round(math.hypot(x, y), 2))
""", "Toshbaqa koordinatalari", "Buyruqlar ro‘yxatini o‘zgartiring."),
    C("Attestatsiyada diqqat", """
Masofa — **to‘g‘ri chiziq** bo‘yicha (Pifagor), bosib o‘tilgan yo‘l emas: 50 + 120 = 170 — noto‘g‘ri javob.
"""),
]

D04 = [
    T("REPEAT va muntazam ko‘pburchak", """
**REPEAT n [FD a RT 360/n]** — tomoni a bo‘lgan **muntazam n burchak** chizadi. Toshbaqa to‘liq aylanib (360°) boshlang‘ich nuqtaga qaytadi.

Perimetr = n · a.
"""),
    TB("Muntazam ko‘pburchaklar", ["Buyruq", "Shakl", "Perimetr (a = 20)"], [
        ["REPEAT 3 [FD 20 RT 120]", "teng tomonli uchburchak", "60"],
        ["REPEAT 4 [FD 20 RT 90]", "kvadrat", "80"],
        ["REPEAT 5 [FD 20 RT 72]", "muntazam beshburchak", "100"],
        ["REPEAT 6 [FD 20 RT 60]", "muntazam oltiburchak", "120"],
        ["REPEAT 8 [FD 20 RT 45]", "muntazam sakkizburchak", "160"],
    ]),
    C("Attestatsiyada diqqat", """
Burilish burchagi — **tashqi** burchak (360/n), ichki burchak emas: uchburchak uchun RT 120, RT 60 emas. RT 360/n · n ≠ 360 bo‘lsa, shakl yopilmaydi.
"""),
]

D05 = [
    T("Ichma-ich REPEAT", """
**REPEAT m [REPEAT n [FD a RT 360/n] RT 360/m]** — m ta bir xil ko‘pburchak, har biri oldingisidan 360/m gradusga burilgan holda bitta nuqta atrofida chiziladi («gul» shakli).

**Misol.** REPEAT 6 [REPEAT 3 [FD 40 RT 120] RT 60] — 6 ta uchburchak, har biri 60° burilgan.
"""),
    T("Yurilgan masofa", """
Ichma-ich siklda yurilgan yo‘l = tashqi aylanishlar × ichki aylanishlar × qadam.

REPEAT 6 [REPEAT 3 [FD 40 RT 120] RT 60] → 6 · 3 · 40 = **720**.
"""),
    T("Shakldan buyruqni topish", """
1. Shakl nechta bir xil bo‘lakdan iborat → tashqi REPEAT soni m.
2. Har bir bo‘lak qanday ko‘pburchak → ichki REPEAT n va burchak 360/n.
3. Bo‘laklar orasidagi burilish → 360/m.

Chapga yoki o‘ngga burilish yo‘nalishi shaklning ko‘rinishiga ta’sir qiladi, lekin yo‘l uzunligiga ta’sir qilmaydi.
"""),
    C("Attestatsiyada diqqat", """
Masofani hisoblashda faqat **FD** (va BK) buyruqlari qo‘shiladi; burilishlar masofa bermaydi.
"""),
]

D06 = [
    T("To‘g‘ri to‘rtburchak: perimetr va yuz", """
**REPEAT 2 [FD a RT 90 FD b RT 90]** — tomonlari a va b bo‘lgan to‘g‘ri to‘rtburchak.
- Perimetr = 2 · (a + b)
- Yuz = a · b

**Misol.** REPEAT 2 [FD 6 RT 90 FD 4 RT 90]: perimetr 20, yuz **24**.
"""),
    T("Ichki butun nuqtalar soni", """
Uchlari butun koordinatalarda bo‘lgan a × b to‘g‘ri to‘rtburchak **ichidagi** (chegaradan tashqari) butun koordinatali nuqtalar soni:

**(a − 1) · (b − 1)**

Chegaradagi nuqtalar ham kerak bo‘lsa: (a + 1) · (b + 1).

**Misol.** 6 × 4: ichida (6 − 1) · (4 − 1) = **15** nuqta; chegara bilan 7 · 5 = 35.
"""),
    SB("python", """
a, b = 6, 4
ichki = sum(1 for x in range(1, a) for y in range(1, b))
print("ichida:", ichki, "| chegara bilan:", (a + 1) * (b + 1))
""", "Nuqtalarni sanash", "a va b ni o‘zgartiring."),
    C("Attestatsiyada diqqat", """
Shart «chegarasiz» yoki «chegara bilan» ekanini tekshiring — javoblar keskin farq qiladi. Yuz (a · b) va nuqtalar soni har xil narsa.
"""),
]

D07 = [
    T("Chizuvchi ijrochisi", """
Chizuvchi koordinata tekisligida ishlaydi. **Siljit(a, b)** — joriy nuqtadan x bo‘yicha a ga, y bo‘yicha b ga siljiydi: (x, y) → (x + a, y + b). **Takrorla n [ … ]** — ichidagi buyruqlarni n marta bajaradi.

Oxirgi nuqtani topish: barcha siljishlarni **alohida x va y bo‘yicha qo‘shing**.
"""),
    T("Misol", """
(0, 0) dan: Takrorla 3 [Siljit(1, 2) Siljit(2, −1)].
- Bir aylanish: x bo‘yicha 1 + 2 = 3, y bo‘yicha 2 − 1 = 1.
- 3 aylanish: (9, 3).
- Koordinatalar yig‘indisi: 9 + 3 = **12**.

Takrorlashdan tashqaridagi buyruqlarni ham qo‘shishni unutmang.
"""),
    T("Muharrir ijrochisi", """
**Muharrir** satrlar bilan ishlaydi: **almashtir(v, w)** — satrdagi birinchi v ni w ga almashtiradi; **topildi(v)** — satrda v bormi. «topildi ekan, almashtir» sikli satr o‘zgarmay qolguncha bajariladi. Har qadamda satrni yozib boring.
"""),
    C("Attestatsiyada diqqat", """
Takrorla ichidagi siljishlarni **avval bir aylanish uchun** qo‘shing, keyin aylanishlar soniga ko‘paytiring — bu eng tez va ishonchli yo‘l.
"""),
]

if __name__ == "__main__":
    yoz("4.2.3", [("4.2.3.01", D01), ("4.2.3.02", D02), ("4.2.3.03", D03), ("4.2.3.04", D04),
                  ("4.2.3.05", D05), ("4.2.3.06", D06), ("4.2.3.07", D07)])

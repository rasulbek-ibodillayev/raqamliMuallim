"""5.2 Scratch dasturlash muhiti — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Scratch", """
**Scratch** — MIT (AQSh) da yaratilgan vizual dasturlash muhiti: dastur matn bilan emas, rangli **bloklarni** sudrab, bir-biriga ulash orqali tuziladi.

Asosiy tushunchalar:
- **Sahna** — harakat bo‘ladigan maydon (480 × 360 piksel).
- **Sprayt** — sahnadagi obyekt (qahramon); har bir spraytning o‘z **skriptlari**, **kostyumlari** va tovushlari bor.
- **Skript** — ulangan bloklar ketma-ketligi.
- Loyiha fayli kengaytmasi — **.sb3** (eski versiyalarda .sb2, .sb).
"""),
    MM("Sahna koordinatalari", """
flowchart TD
  T["yuqori chekka: y = 180"] --- M["markaz: x = 0, y = 0"]
  L["chap chekka: x = −240"] --- M
  M --- R["o‘ng chekka: x = 240"]
  M --- B["pastki chekka: y = −180"]
""", "Scratch sahnasi: markaz (0, 0), x −240 dan 240 gacha, y −180 dan 180 gacha"),
    C("Attestatsiyada diqqat", """
Sahna markazi — **(0, 0)**; x: **−240 … 240**, y: **−180 … 180**. Yo‘nalish: 90° — o‘ngga, 0° — yuqoriga, −90° — chapga, 180° — pastga.
"""),
]

D02 = [
    TB("Harakat bloklari", ["Blok", "Vazifa"], [
        ["(10) qadam yur", "joriy yo‘nalishda 10 piksel yuradi"],
        ["o‘ngga (15) gradus buril", "yo‘nalishni o‘zgartiradi"],
        ["x: (0) y: (0) ga o‘t", "aniq nuqtaga o‘tadi"],
        ["x ni (10) ga o‘zgartir", "x = x + 10"],
        ["y ni (−20) ga o‘zgartir", "y = y − 20"],
        ["(90) yo‘nalishga buril", "yo‘nalishni aniq o‘rnatadi"],
    ]),
    T("Koordinatani kuzatish", """
Sprayt boshida (0, 0), yo‘nalish 90° (o‘ngga). Skript:
1. 30 qadam yur → (30, 0)
2. y ni −40 ga o‘zgartir → (30, −40)
3. 180 yo‘nalishga buril (pastga)
4. 10 qadam yur → (30, −50)
5. x ni −50 ga o‘zgartir → **(−20, −50)**

Yo‘nalish faqat «qadam yur» blokiga ta’sir qiladi; «x/y ni o‘zgartir» bloklari yo‘nalishga qaramaydi.
"""),
    T("Ko‘rinish bloklari", """
«salom de (2) soniya», «kostyumni almashtir», «o‘lchamni (10) ga o‘zgartir», «ko‘rsat / yashir». Ular spraytning tashqi ko‘rinishini o‘zgartiradi, joylashuvini emas.
"""),
    C("Attestatsiyada diqqat", """
Har blokdan keyin (x, y) ni yozib boring. «qadam yur» joriy **yo‘nalishga** bog‘liq: 180° da y kamayadi, −90° da x kamayadi.
"""),
]

D03 = [
    T("Hodisalar", """
Skript **hodisa bloki** bilan boshlanadi: «yashil bayroq bosilganda», «[probel] tugmasi bosilganda», «sprayt bosilganda», «[xabar] olinganda».
"""),
    TB("Boshqaruv bloklari", ["Blok", "Python’dagi o‘xshashi"], [
        ["(10) marta takrorla", "for i in range(10):"],
        ["doimo takrorla", "while True:"],
        ["… gacha takrorla", "while not shart:"],
        ["agar … bo‘lsa", "if shart:"],
        ["agar … bo‘lsa, aks holda", "if … else"],
        ["(1) soniya kut", "time.sleep(1)"],
    ]),
    T("Misol", """
«bayroq bosilganda → 4 marta takrorla [10 qadam yur]» — sprayt jami 4 · 10 = **40** qadam yuradi.

«… gacha takrorla» sikli shart **rost bo‘lguncha** ishlaydi (Python’dagi while dan farqli: u yerda shart rost **ekan** ishlaydi).
"""),
    C("Attestatsiyada diqqat", """
**«… gacha takrorla»** — shart rost bo‘lganda **to‘xtaydi**. Masalan, «son > 4 gacha takrorla [son ni 1 ga o‘zgartir]» son 0 dan boshlansa, 5 da to‘xtaydi.
"""),
]

D04 = [
    T("O‘zgaruvchilar", """
«O‘zgaruvchilar» bo‘limida yangi o‘zgaruvchi yaratiladi. Bloklar:
- **[son] ni (0) ga o‘rnat** — qiymat beradi (son = 0);
- **[son] ni (1) ga o‘zgartir** — qiymatga qo‘shadi (son = son + 1).

Hisoblash uchun yashil **operatorlar** bloklari: ( ) + ( ), ( ) * ( ), ( ) mod ( ), tasodifiy son va taqqoslash ( ) > ( ).
"""),
    T("Misol", """
«s ni 0 ga o‘rnat; i ni 1 ga o‘rnat; 4 marta takrorla [s ni (i) ga o‘zgartir; i ni 2 ga o‘zgartir]; (s) de»
- 1-aylanish: s = 1, i = 3
- 2: s = 4, i = 5
- 3: s = 9, i = 7
- 4: s = 16, i = 9
Sprayt **16** deydi (birinchi 4 ta toq son yig‘indisi).
"""),
    C("Attestatsiyada diqqat", """
**«o‘rnat»** — qiymatni almashtiradi, **«o‘zgartir»** — qo‘shadi. Bu ikki blokni chalkashtirish — eng ko‘p uchraydigan xato.
"""),
]

D05 = [
    T("Qalam (Pen) kengaytmasi", """
Qalam bloklari spraytni chizuvchiga aylantiradi:
- **qalamni tushir** — sprayt yurganda iz qoldiradi;
- **qalamni ko‘tar** — iz qoldirmaydi;
- **hammasini o‘chir** — sahnadagi chizmalarni tozalaydi;
- qalam rangi va qalinligini o‘rnatish.
"""),
    T("Shaklni aniqlash", """
Harakatlarni koordinatalarda kuzatib, chiziqlarni qog‘ozga chizing.

**Misol.** (0, 0) dan, qalam tushirilgan: x: 50 y: 0 ga o‘t → x: 50 y: 60 ga o‘t → x: 0 y: 60 ga o‘t.
Chiziqlar: o‘ngga, yuqoriga, chapga — chap tomoni ochiq to‘rtburchak (**⊐ shakli**). Agar oxirgi buyruq x: 0 y: 0 bo‘lsa, diagonal chiziq tushib, **uchburchak** hosil bo‘lardi.
"""),
    C("Attestatsiyada diqqat", """
Qalam **ko‘tarilgan** paytdagi harakatlar chizilmaydi — shakl uzilishi mumkin. Har bir harakatning boshlanish va tugash nuqtasini yozib boring.
"""),
]

D06 = [
    T("O‘z bloklari (protseduralar)", """
«Mening bloklarim» bo‘limida yangi blok yaratiladi — bu boshqa tillardagi **funksiya (protsedura)**. Blokka **parametrlar** (kirish qiymatlari) qo‘shish mumkin.

**Misol.** «ko‘pburchak (n) (a)»: (n) marta takrorla [(a) qadam yur; o‘ngga (360 / n) gradus buril].
«ko‘pburchak [4] [25]» chaqirilsa — tomoni 25 bo‘lgan kvadrat: perimetr 4 · 25 = **100**, har burilish 360 / 4 = 90°.
"""),
    C("Attestatsiyada diqqat", """
Perimetr = n · a, burilish = 360 / n. Parametrlar qaysi tartibda berilganiga qarang: «ko‘pburchak [6] [30]» da n = 6, a = 30.
"""),
]

D07 = [
    T("Ichma-ich sikllar", """
Sikl ichida sikl bo‘lsa, ichki sikl tashqi siklning **har bir aylanishida** to‘liq bajariladi. Ichki tana jami **tashqi × ichki** marta ishlaydi.

**Misol.** «son ni 0 ga o‘rnat; 3 marta takrorla [4 marta takrorla [son ni 2 ga o‘zgartir]]; (son) de» → 3 · 4 · 2 = **24**.
"""),
    T("Aralash sikl", """
Ichki siklda ham, tashqi siklda ham amal bo‘lsa, ularni alohida hisoblang:
«s ni 0 ga o‘rnat; 4 marta [s ni 1 ga o‘zgartir; 3 marta [s ni 5 ga o‘zgartir]]» → tashqi: 4 · 1 = 4, ichki: 4 · 3 · 5 = 60 → jami **64**.
"""),
    C("Attestatsiyada diqqat", """
Qaysi blok **qaysi sikl ichida** turganiga diqqat qiling (bloklar chekkasi bo‘yicha). Tashqi sikldagi amal ichki sikl soniga ko‘paytirilmaydi.
"""),
]

D08 = [
    T("Xabarlar", """
Spraytlar bir-biri bilan **xabarlar** orqali muloqot qiladi:
- **[xabar] yuborish** — barcha spraytlarga xabar jo‘natadi;
- **[xabar] yuborish va kutish** — qabul qiluvchilarning skriptlari tugashini kutadi;
- **[xabar] olinganda** — hodisa bloki: xabar kelganda skript ishga tushadi.

Shunday qilib bir spraytdan boshqa spraytning skriptini ishga tushirish mumkin.
"""),
    T("Klonlar", """
**Klon** — spraytning ish paytida yaratiladigan nusxasi (masalan, ko‘plab o‘q yoki yomg‘ir tomchilari).
- **[o‘zim] nusxasini yarat** — klon yaratadi;
- **men nusxa sifatida boshlanganda** — klon uchun hodisa bloki;
- **bu nusxani o‘chir** — klonni yo‘q qiladi.
"""),
    C("Attestatsiyada diqqat", """
Spraytlar orasida skriptni ishga tushirish — **«xabar yuborish»**. Klonning o‘z skripti **«men nusxa sifatida boshlanganda»** blokidan boshlanadi (bayroq bosilganda emas).
"""),
]

if __name__ == "__main__":
    yoz("5.2", [("5.2.01", D01), ("5.2.02", D02), ("5.2.03", D03), ("5.2.04", D04), ("5.2.05", D05),
                ("5.2.06", D06), ("5.2.07", D07), ("5.2.08", D08)])

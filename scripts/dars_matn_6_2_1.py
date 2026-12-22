"""6.2.1 MS Excel: formulalar, funksiyalar va havolalar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Excel oynasi", """
**MS Excel** — elektron jadval: hisob-kitob, jadval va diagrammalar uchun. Fayl — **kitob** (.xlsx), u **varaqlardan** (лист) iborat, varaq — **kataklar** to‘ri.

- Ustunlar harflar bilan: A, B, …, Z, AA, AB, … (jami 16 384 ta, oxirgisi XFD).
- Qatorlar raqamlar bilan: 1 … 1 048 576.
- **Katak manzili** — ustun + qator: B3.
- **Diapazon** — to‘rtburchak kataklar guruhi: B2:C5 (chap yuqori : o‘ng pastki).
"""),
    T("Diapazondagi kataklar soni", """
Kataklar soni = **ustunlar soni × qatorlar soni**.

- C3:D7 → ustunlar C, D (2 ta), qatorlar 3–7 (5 ta) → **10**.
- A2:C8 → 3 × 7 = **21**.
- D1:F2 → 3 × 2 = 6.

Bir nechta diapazon nuqtali vergul bilan: (A1:A3; C1) — 4 katak.
"""),
    C("Attestatsiyada diqqat", """
Qatorlar soni: oxirgi − birinchi **+ 1** (3 dan 7 gacha — 5 ta, 4 emas). Ustun harflarini ham shunday sanang.
"""),
]

D02 = [
    T("Ma’lumot turlari", """
Katakda uch xil ma’lumot bo‘ladi:
- **Son** — odatda o‘ngga tekislanadi; kasr ajratuvchisi rus sozlamalarida **vergul** (2,5).
- **Matn** — chapga tekislanadi.
- **Formula** — **=** bilan boshlanadi; katakda natija, formulalar satrida formula ko‘rinadi.
"""),
    TB("Sonli formatlar («Формат ячеек», Ctrl + 1)", ["Format", "0,42 qanday ko‘rinadi"], [
        ["Общий", "0,42"], ["Числовой (2 xona)", "0,42"], ["Процентный", "42%"],
        ["Денежный", "0,42 ₽ / so‘m"], ["Экспоненциальный", "4,20E-01"], ["Дата", "sana sifatida"],
    ]),
    C("Attestatsiyada diqqat", """
**Процентный** format qiymatni **100 ga ko‘paytirib** ko‘rsatadi: 0,08 → 8%. Katakdagi haqiqiy qiymat o‘zgarmaydi. Format oynasi — **Ctrl + 1**.
"""),
]

D03 = [
    T("Formulalar", """
Formula **=** belgisi bilan boshlanadi va katak manzillari, sonlar, amallar va funksiyalardan iborat. Amallar: + − * / ^ (daraja), & (matnni ulash), taqqoslash = < > <= >= <>.

Ustuvorlik matematikadagidek: avval qavs, keyin ^, keyin * va /, keyin + va −.

Parallelogramm yuzi (tomon × balandlik): **=A1*B1**. Uchburchak yuzi: =A1*B1/2.
"""),
    T("Misol", """
A1 = 12, B1 = 6, C1 = 3, D1 = 1. =(A1+B1)/C1-D1 → (12 + 6) / 3 − 1 = 6 − 1 = **5**.
=A1-B1*C1^D1 → 12 − 6 · 3¹ = 12 − 18 = **−6**.
"""),
    C("Attestatsiyada diqqat", """
Formula **=** siz yozilsa — matn sifatida qoladi. Qavslarga e’tibor bering: =A1+B1/C1 va =(A1+B1)/C1 har xil.
"""),
]

D04 = [
    T("Havola turlari", """
Formula ko‘chirilganda (nusxalanganda) havolalar o‘zgarishi mumkin:
- **Nisbiy** (A1) — ustun ham, qator ham siljiydi.
- **Mutlaq** ($A$1) — hech narsa o‘zgarmaydi.
- **Aralash**: $A1 — ustun qotirilgan, qator siljiydi; A$1 — qator qotirilgan, ustun siljiydi.

$ belgisi **o‘zidan keyingi** qismni qotiradi. F4 tugmasi havola turini almashtiradi.
"""),
    T("Ko‘chirish qoidasi", """
1. Formula qayerdan qayerga ko‘chganini toping: ustunlar bo‘yicha siljish (Δustun) va qatorlar bo‘yicha (Δqator).
2. $ siz har bir qismga siljishni qo‘shing.

**Misol.** D3 dagi =A1+$B2+C$1 formulasi F5 ga ko‘chirildi: Δustun = +2 (D → F), Δqator = +2.
- A1 → **C3**
- $B2 → **$B4** (faqat qator)
- C$1 → **E$1** (faqat ustun)
Natija: **=C3+$B4+E$1**.
"""),
    C("Attestatsiyada diqqat", """
Siljishni **formula kataklari orasidagi** farqdan oling (D3 → F5), formuladagi manzillardan emas. $ turgan qism **o‘zgarmaydi**.
"""),
]

D05 = [
    T("Ko‘chirilgan formula qiymati", """
Bunday savollarda ikki qadam bor:
1. Ko‘chirilgandan keyingi **yangi formulani** yozing (oldingi dars qoidasi).
2. Yangi formulani jadvaldagi qiymatlar bilan **hisoblang**.

**Misol.** A1 = 2, A2 = 5, A3 = 9, B1 = 4. C1 dagi =$A$1+A2*$B1 formulasi C2 ga ko‘chirildi (Δqator = +1):
- yangi formula: =$A$1+A3*$B2;
- B2 bo‘sh → 0 deb olinadi;
- natija: 2 + 9 · 0 = **2**.
"""),
    C("Attestatsiyada diqqat", """
**Bo‘sh katak** formulada **0** sifatida hisoblanadi. Ko‘chirish chapga yoki yuqoriga bo‘lsa, siljish manfiy: E5 → D4 da Δustun = −1, Δqator = −1.
"""),
]

D13 = [
    T("Avtoto‘ldirish", """
**To‘ldirish markeri** — belgilangan katakning o‘ng pastki burchagidagi kichik kvadrat. Uni tortganda:
- bitta son — nusxalanadi (Ctrl bilan — 1 qadamli progressiya);
- ikki son belgilansa (5 va 6) — **farqi qadam** bo‘lgan arifmetik progressiya davom etadi;
- matn + son (Talaba1), oylar, hafta kunlari — ketma-ket davom etadi;
- formula — havolalar siljigan holda nusxalanadi.
"""),
    T("Progressiya masalalari", """
k-katakdagi qiymat: **a₁ + d · (k − 1)**, bunda a₁ — birinchi qiymat, d — qadam.

**Misol.** A1 = 2, qadam 4. 58 qaysi katakda? 2 + 4(k − 1) = 58 → k = 15 → **A15**.

**Ustun harflari soni**: A–Z — 1…26, AA — 27, AZ — 52, **BA — 53**. A1 = 3, B1 = 5 belgilanib AA1 gacha tortilsa: AA — 27-ustun → 3 + 2 · 26 = **55**.
"""),
    C("Attestatsiyada diqqat", """
Ustun raqamini to‘g‘ri toping: AA = 27, BA = 53, CA = 79 (har 26 tadan). Formuladagi (k − 1) ni unutmang.
"""),
]

D06 = [
    TB("Statistik funksiyalar", ["Rus", "Ingliz", "Vazifa"], [
        ["СУММ", "SUM", "yig‘indi"], ["СРЗНАЧ", "AVERAGE", "o‘rta arifmetik"], ["МАКС / МИН", "MAX / MIN", "eng katta / eng kichik"],
        ["СЧЁТ", "COUNT", "sonli kataklar soni"], ["СЧЁТЗ", "COUNTA", "bo‘sh bo‘lmagan kataklar soni"],
    ]),
    T("Misollar", """
A1 = 4, A2 = 9, A3 = 2, A4 = «matn», A5 bo‘sh.
- =СУММ(A1:A5) → 15 (matn va bo‘sh hisobga olinmaydi)
- =СРЗНАЧ(A1:A5) → 15 / 3 = **5** (faqat sonlar bo‘yicha)
- =СЧЁТ(A1:A5) → 3; =СЧЁТЗ(A1:A5) → 4
- =МАКС(19;20;23) → 23

Rus sozlamalarida argumentlar **nuqtali vergul** (;) bilan ajratiladi.
"""),
    C("Attestatsiyada diqqat", """
СРЗНАЧ bo‘sh va matnli kataklarni **sanamaydi** — bo‘luvchi faqat sonlar soni. A1:B2 diapazoni 4 katakni oladi (A1, B1, A2, B2).
"""),
]

D07 = [
    T("ЕСЛИ (IF) funksiyasi", """
**=ЕСЛИ(shart; rost_bo‘lsa; yolg‘on_bo‘lsa)**

Ichma-ich ЕСЛИ — ko‘p tarmoqli tanlov: birinchi shart yolg‘on bo‘lsa, ikkinchi ЕСЛИ tekshiriladi.

Shartlarni birlashtirish: **И(sh1; sh2)** — hammasi rost; **ИЛИ(sh1; sh2)** — kamida bittasi rost.
"""),
    T("Misol: chegirma", """
=ЕСЛИ(B2<=150000; B2-10%*B2; ЕСЛИ(B2<=200000; B2-20%*B2; B2-30%*B2))

B2 = 140000: birinchi shart rost → 140000 − 14000 = **126000**.
B2 = 300000: ikkala shart yolg‘on → 300000 − 90000 = **210000**.
"""),
    MM("Ichma-ich ЕСЛИ", """
flowchart TD
  A{"B2 <= 150000?"} -- ha --> R1["10% chegirma"]
  A -- yo‘q --> B{"B2 <= 200000?"}
  B -- ha --> R2["20% chegirma"]
  B -- yo‘q --> R3["30% chegirma"]
""", "Ichma-ich ЕСЛИ: 150000 gacha 10%, 200000 gacha 20%, undan ko‘p 30% chegirma"),
    C("Attestatsiyada diqqat", """
Shartlar **tartib bilan** tekshiriladi; birinchi rost shart javobni beradi. 20%*B2 — B2 ning 20 foizi (0,2 · B2).
"""),
]

D08 = [
    T("Shartli hisoblash", """
- **=СЧЁТЕСЛИ(diapazon; shart)** (COUNTIF) — shartni qanoatlantiruvchi kataklar soni.
- **=СУММЕСЛИ(diapazon; shart; [yig‘indi_diapazoni])** (SUMIF) — shart bajarilgan qatorlar bo‘yicha yig‘indi.

Shart qo‘shtirnoqda yoziladi: ">0", "<=5", "<>0", "Toshkent".
"""),
    T("Misollar", """
A1:A6 = 5, −3, 0, 8, −1, 2. =СЧЁТЕСЛИ(A1:A6;">0") → 5, 8, 2 → **3** (0 musbat emas).

A1:A3 = 1, 4, 2; B1:B3 = 10, 30, 50. =СУММЕСЛИ(A1:A3;">1";B1:B3) → A2 va A3 shartga mos → B2 + B3 = **80**.
"""),
    C("Attestatsiyada diqqat", """
**0** — musbat ham, manfiy ham emas: ">0" uni sanamaydi, ">=0" sanaydi. СУММЕСЛИ da shart birinchi diapazonga, yig‘indi esa uchinchisiga qo‘llanadi.
"""),
]

D09 = [
    TB("Matematik funksiyalar", ["Rus", "Ingliz", "Vazifa", "Misol"], [
        ["КОРЕНЬ", "SQRT", "kvadrat ildiz", "=КОРЕНЬ(16) → 4"], ["ABS", "ABS", "modul", "=ABS(−7) → 7"],
        ["ЦЕЛОЕ", "INT", "pastga butun qism", "=ЦЕЛОЕ(−6,2) → −7"], ["ОКРУГЛ", "ROUND", "yaxlitlash", "=ОКРУГЛ(3,456;1) → 3,5"],
        ["ОСТАТ", "MOD", "qoldiq", "=ОСТАТ(17;5) → 2"], ["СТЕПЕНЬ", "POWER", "daraja", "=СТЕПЕНЬ(2;5) → 32"],
        ["ПИ", "PI", "π", "3,14159…"],
    ]),
    T("Misol", """
A1 = −3, B1 = 16, B2 = 5. =КОРЕНЬ(B1)+ABS(A1)*B2-ЦЕЛОЕ(2,7) → 4 + 3 · 5 − 2 = **17**.
"""),
    C("Attestatsiyada diqqat", """
**ЦЕЛОЕ** manfiy sonni **pastga** yaxlitlaydi: ЦЕЛОЕ(−6,985) = **−7** (−6 emas). ОКРУГЛ esa eng yaqin songa yaxlitlaydi.
"""),
]

D14 = [
    TB("Matn funksiyalari", ["Rus", "Ingliz", "Vazifa"], [
        ["ДЛСТР(matn)", "LEN", "belgilar soni"], ["ЛЕВСИМВ(matn; n)", "LEFT", "chapdan n ta belgi"],
        ["ПРАВСИМВ(matn; n)", "RIGHT", "o‘ngdan n ta belgi"], ["ПСТР(matn; boshi; n)", "MID", "«boshi»-belgidan n ta belgi"],
        ["СЦЕПИТЬ(m1; m2; …)", "CONCATENATE", "matnlarni ulash (yoki &)"], ["ПРОПИСН / СТРОЧН", "UPPER / LOWER", "katta / kichik harf"],
    ]),
    T("Misol", """
=ПСТР("informatika";3;5): 3-belgidan (f) 5 ta → **forma**.
=СЦЕПИТЬ(ЛЕВСИМВ("bahor";3);ПРАВСИМВ("kitob";2)) → "bah" + "ob" = **bahob**.
=ДЛСТР("Toshkent") → **8**.
"""),
    C("Attestatsiyada diqqat", """
ПСТР da belgilar **1 dan** sanaladi (Python’dagidek 0 dan emas). Probel ham belgi hisoblanadi.
"""),
]

D10 = [
    T("Formula zanjirlari", """
Katak boshqa formulali katakka havola qilishi mumkin. Hisoblashni **bog‘liqlik tartibida** bajaring: avval boshqa kataklarga bog‘liq bo‘lmaganlar.

**Misol.** D1 = 4, E1 = =D1*3, F1 = =КОРЕНЬ(E1+13).
1. E1 = 12
2. F1 = √(12 + 13) = √25 = **5**
"""),
    T("Natijasi berilgan formulani topish", """
«Natijasi 9 bo‘ladigan formulani toping» savolida har bir variantni berilgan qiymatlar bilan hisoblang. Ko‘pincha МАКС/МИН, ABS va manfiy sonlar aralashadi — har bir ichki qismni alohida yozib boring.

A1 = −5, B1 = 3: =МАКС(ABS(A1)+B1; A1*B1) → МАКС(8; −15) = **8**.
"""),
    C("Attestatsiyada diqqat", """
Manfiy sonlarni ko‘paytirishda ishorani kuzating. Ichki funksiyalardan boshlab, tashqariga qarab hisoblang.
"""),
]

D11 = [
    T("Saralash va filtr", """
- **Saralash** — **Данные → Сортировка**: bir yoki bir nechta ustun bo‘yicha (А→Я, kichikdan kattaga va teskari). Qatorlar butunligicha ko‘chadi.
- **Filtr** — **Данные → Фильтр** (Ctrl + Shift + L): sarlavhalarda ochiluvchi ro‘yxat paydo bo‘ladi; shartga mos qatorlarni **vaqtincha ko‘rsatadi**, qolganlarini yashiradi (o‘chirmaydi).
"""),
    T("Shartli formatlash", """
**Главная → Условное форматирование** — katak qiymatiga qarab avtomatik formatlash: 50 dan katta sonlarni qizil qilish, takroriy qiymatlarni belgilash, ma’lumotlar gistogrammasi, rang shkalasi.
"""),
    C("Attestatsiyada diqqat", """
Faqat ma’lum qatorlarni **vaqtincha** ko‘rsatish — **filtr** (saralash emas: u tartibni o‘zgartiradi, hech narsani yashirmaydi).
"""),
]

D12 = [
    T("Foiz va soliq hisoblari", """
- x ning p foizi: **=x*p%** yoki =x*p/100.
- p foiz chegirma: **=x-x*p%** yoki =x*(1-p%).
- p foiz qo‘shimcha: =x*(1+p%).

Stavka bitta katakda turganda, formulani pastga ko‘chirish uchun unga **mutlaq havola** beriladi: =B3*$B$1.
"""),
    T("Misol", """
B1 = 12% (0,12), B3 = 2500000. C3 = =B3*$B$1 → 2500000 · 0,12 = **300000**.
Qo‘lga tegadigan summa: =B3-C3 → **2200000**.

Formula C4, C5 ga ko‘chirilsa: =B4*$B$1, =B5*$B$1 — stavka o‘zgarmaydi.
"""),
    C("Attestatsiyada diqqat", """
13% = **0,13**. Stavka katagini $ siz yozsangiz, ko‘chirganda havola siljib, bo‘sh katakka (0) tushadi.
"""),
]

if __name__ == "__main__":
    yoz("6.2.1", [("6.2.1.01", D01), ("6.2.1.02", D02), ("6.2.1.03", D03), ("6.2.1.04", D04), ("6.2.1.05", D05),
                  ("6.2.1.13", D13), ("6.2.1.06", D06), ("6.2.1.07", D07), ("6.2.1.08", D08), ("6.2.1.09", D09),
                  ("6.2.1.14", D14), ("6.2.1.10", D10), ("6.2.1.11", D11), ("6.2.1.12", D12)])

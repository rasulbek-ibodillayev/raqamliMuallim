"""6.1 MS Word matn protsessori — dars matni (20.12). Interfeys nomlari rus tilidagi Office bo'yicha (attestatsiyadagidek)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Word oynasi", """
**MS Word** — matn protsessori: hujjat yaratish, tahrirlash, formatlash va chop etish dasturi. Word 2007 dan boshlab hujjat fayli **.docx** (eski versiyalarda .doc); shablon — .dotx.

Word 2007 dan boshlab eski menyular o‘rniga **lenta (ribbon)** ishlatiladi: buyruqlar **yorliqlar** (вкладки) va ular ichidagi **guruhlarga** joylashgan.
"""),
    TB("Asosiy yorliqlar", ["Yorliq", "Nimalar bor"], [
        ["Файл", "saqlash, ochish, chop etish, parametrlar"],
        ["Главная (Bosh)", "shrift, abzas, uslublar, qidirish — Word ochilganda faol"],
        ["Вставка (Qo‘yish)", "jadval, rasm, shakl, SmartArt, kolontitul, sahifa raqami, formula, belgi"],
        ["Макет / Разметка страницы", "maydonlar, orientatsiya, o‘lcham, ustunlar"],
        ["Ссылки", "mundarija, izohlar (snoska)"], ["Рецензирование", "imlo, izohlar, tuzatishlar"],
        ["Вид", "ko‘rinish rejimlari, masshtab"],
    ]),
    C("Attestatsiyada diqqat", """
Word 2007+ da **lenta bor** (menyu satri o‘rniga). Word ochilganda faol yorliq — **Главная**. Kengaytma — **.docx**.
"""),
]

D02 = [
    TB("Matnni belgilash", ["Harakat", "Nima belgilanadi"], [
        ["So‘z ustida 2 marta bosish", "shu so‘z"], ["Abzas ichida 3 marta bosish", "butun abzas"],
        ["Chap maydonda (qator chetida) 1 marta", "qator"], ["Ctrl + so‘z ustida bosish", "gap"],
        ["Ctrl + A", "butun hujjat"], ["Shift + strelkalar", "belgima-belgi"],
    ]),
    T("Tahrirlash", """
- **Backspace** — kursordan **chapdagi** belgini o‘chiradi; **Delete** — **o‘ngdagini**.
- Kursor abzas oxirida bo‘lsa, **Delete** keyingi abzasni shu abzasga **ulaydi**; abzas boshida Backspace — oldingisiga ulaydi.
- **Enter** — yangi abzas; **Shift + Enter** — shu abzas ichida yangi qator; **Ctrl + Enter** — yangi sahifa.
- **Insert** — qo‘shish va almashtirish rejimlari.
"""),
    C("Attestatsiyada diqqat", """
Ikki marta bosish — **so‘z**, uch marta — **abzas**. Enter va Shift + Enter farqi: birinchisi yangi abzas, ikkinchisi faqat yangi qator.
"""),
]

D03 = [
    TB("Shrift tezkor tugmalari", ["Tugmalar", "Vazifa"], [
        ["Ctrl + B", "qalin (полужирный)"], ["Ctrl + I", "kursiv (yotiq)"], ["Ctrl + U", "tagiga chizilgan"],
        ["Shift + F3", "registrni almashtirish (katta/kichik harf)"], ["Ctrl + ] / Ctrl + [", "shriftni 1 punktga kattalashtirish / kichraytirish"],
        ["Ctrl + Shift + > / <", "shrift o‘lchamini kattalashtirish / kichraytirish"], ["Ctrl + D", "«Шрифт» oynasi"],
        ["Ctrl + = / Ctrl + Shift + =", "pastki / yuqori indeks (H₂O, x²)"],
    ]),
    T("Shrift parametrlari", """
Shrift **nomi** (Times New Roman, Arial), **o‘lchami** (punktlarda, 1 pt ≈ 0,35 mm), **uslubi** (qalin, kursiv), **rangi**, **effektlar** (ustidan chizilgan, indekslar), belgilar orasidagi interval. «Формат по образцу» (mo‘yqalam) — formatni boshqa matnga ko‘chiradi.
"""),
    C("Attestatsiyada diqqat", """
Registrni almashtirish — **Shift + F3** (har bosishda: hammasi kichik → hammasi katta → bosh harf katta). Ctrl + B — Bold, I — Italic, U — Underline.
"""),
]

D12 = [
    TB("Maxsus belgilar", ["Belgi", "Kiritish"], [
        ["‘ (o‘, g‘ dagi tutuq)", "Alt + 0145"], ["’ (apostrof)", "Alt + 0146"], ["©", "Ctrl + Alt + C"],
        ["®", "Ctrl + Alt + R"], ["™", "Ctrl + Alt + T"], ["— (uzun tire)", "Ctrl + Alt + − (raqamli klaviaturada)"],
        ["Bo‘linmas probel", "Ctrl + Shift + probel"],
    ]),
    T("Belgi qo‘yish oynasi", """
Klaviaturada yo‘q belgilar **Вставка → Символ** orqali qo‘yiladi. Alt + kod usuli: **Alt** bosib turilib, **raqamli klaviaturada** kod teriladi (Alt + 0145).

O‘zbek lotin yozuvida o‘ va g‘ harflaridagi belgi — **‘** (Alt + 0145), tutuq belgisi (ma’no) — **’** (Alt + 0146).
"""),
    C("Attestatsiyada diqqat", """
o‘ va g‘ uchun — **Alt + 0145**, tutuq belgisi uchun — Alt + 0146. Kod raqamli klaviaturada teriladi.
"""),
]

D04 = [
    TB("Tekislash", ["Tugmalar", "Tekislash"], [
        ["Ctrl + L", "chapga (Left)"], ["Ctrl + E", "markazga (cEnter)"], ["Ctrl + R", "o‘ngga (Right)"],
        ["Ctrl + J", "ikki tomondan — kenglik bo‘yicha (Justify)"],
    ]),
    T("Abzas parametrlari", """
**Abzas** — Enter bosilgunga qadar yozilgan matn. Parametrlari («Абзац» oynasi):
- **tekislash**;
- **chekinishlar** — chapdan, o‘ngdan, **birinchi qator** (xatboshi);
- **intervallar** — abzasdan oldin/keyin va **qatorlar orasidagi** interval (1; 1,5; 2). Ctrl + 1, Ctrl + 5, Ctrl + 2.

**Ro‘yxatlar**: markerli (•) va raqamli (1, 2, 3); ko‘p darajali ro‘yxat.
"""),
    C("Attestatsiyada diqqat", """
Ctrl + **E** — markaz (C emas! Ctrl + C — nusxa olish). Ctrl + **J** — ikki tomondan tekislash.
"""),
]

D05 = [
    T("Sahifa parametrlari", """
**Макет (Разметка страницы)** yorlig‘ida:
- **Поля** — maydonlar (chekkalardan masofa);
- **Ориентация** — kitob (vertikal) yoki **albom** (gorizontal);
- **Размер** — qog‘oz o‘lchami (A4 = 210 × 297 mm);
- **Колонки** — matnni ustunlarga bo‘lish;
- **Разрывы** — sahifa yoki bo‘lim uzilishi.
"""),
    T("Kolontitul va sahifa raqami", """
**Kolontitul** — sahifaning **yuqori** va **pastki** qismidagi har sahifada takrorlanuvchi matn (sarlavha, muallif, sana). **Вставка → Верхний / Нижний колонтитул**.

Sahifalarni raqamlash — **Вставка → Номер страницы**. Birinchi sahifada raqamni yashirish — «Особый колонтитул для первой страницы».
"""),
    C("Attestatsiyada diqqat", """
Kolontitul — **yuqorida va pastda** (chap va o‘ngda emas). Sahifa raqami va kolontitul — **Вставка** yorlig‘ida; orientatsiya — **Макет**da.
"""),
]

D06 = [
    T("Jadval yaratish", """
**Вставка → Таблица**: kataklarni sichqoncha bilan belgilash, «Вставить таблицу» (ustun va qatorlar sonini kiritish) yoki «Нарисовать таблицу».

Jadval tanlanganda ikki qo‘shimcha yorliq paydo bo‘ladi: **Конструктор** (uslub, chegaralar) va **Макет** (qator/ustun qo‘shish, birlashtirish, bo‘lish, saralash, formula).
"""),
    TB("Jadvalda klaviatura", ["Tugma", "Vazifa"], [
        ["Tab", "keyingi katakka; oxirgi katakda — yangi qator qo‘shadi"], ["Shift + Tab", "oldingi katakka"],
        ["Backspace (qator belgilangan)", "qatorni o‘chiradi"], ["Delete (qator belgilangan)", "faqat mazmunini tozalaydi"],
        ["Ctrl + Tab", "katak ichiga tabulyatsiya belgisi"],
    ]),
    C("Attestatsiyada diqqat", """
Oxirgi katakda **Tab** — yangi qator. Belgilangan qatorni o‘chirish — **Backspace**; Delete faqat matnni o‘chiradi.
"""),
]

D11 = [
    T("Word jadvalida formulalar", """
**Макет → Формула** orqali katakka formula qo‘yiladi. Kataklar Exceldagidek nomlanadi: ustunlar A, B, C…, qatorlar 1, 2, 3…

Yo‘nalish so‘zlari:
- **=SUM(LEFT)** — chapdagi sonlar yig‘indisi;
- **=SUM(ABOVE)** — yuqoridagi sonlar yig‘indisi;
- RIGHT, BELOW — o‘ngdagi, pastdagi.

Funksiyalar: SUM, AVERAGE, MAX, MIN, PRODUCT, COUNT. Kataklar ham ko‘rsatilishi mumkin: =MAX(A1:C1).
"""),
    T("Misol", """
1-qator: A1 = 6, B1 = 14, C1 = 10.
- D1 ga =SUM(LEFT) → 30.
- =AVERAGE(LEFT) → 10.
- =MAX(A1:C1) − MIN(A1:C1) → 14 − 6 = 8.

Word formulalari **avtomatik yangilanmaydi**: qiymat o‘zgarsa, F9 bosiladi.
"""),
    C("Attestatsiyada diqqat", """
LEFT — **chapdagi** barcha sonli kataklar; matnli kataklar hisobga olinmaydi. Ma’lumotlar o‘zgarsa natijani yangilash — **F9**.
"""),
]

D07 = [
    TB("Вставка yorlig‘idagi obyektlar", ["Obyekt", "Qayerda"], [
        ["Rasm", "Вставка → Рисунки"], ["Ekran tasviri (skrinshot)", "Вставка → Иллюстрации → Снимок"],
        ["Shakllar", "Вставка → Фигуры"], ["SmartArt (sxema, ierarxiya)", "Вставка → SmartArt"],
        ["Diagramma", "Вставка → Диаграмма"], ["WordArt (bezakli matn)", "Вставка → WordArt"],
        ["Formula", "Вставка → Уравнение (Alt + =)"], ["Gipermurojaat", "Ctrl + K"],
    ]),
    T("Rasm va matn joylashuvi", """
Rasm qo‘yilgach, **matn bilan o‘ralish** (обтекание) tanlanadi: «в тексте», «вокруг рамки», «за текстом», «перед текстом». Bu rasmni matnga nisbatan erkin joylashtirish imkonini beradi.
"""),
    C("Attestatsiyada diqqat", """
Skrinshot — **Вставка → Иллюстрации → Снимок**. Formula — **Alt + =**. Bezakli matn — **WordArt**.
"""),
]

D08 = [
    T("Uslublar", """
**Uslub** — nomlangan formatlar to‘plami (shrift, o‘lcham, interval). Sarlavhalarga **Заголовок 1, 2, 3** uslublari berilsa:
- hujjat tuzilishi aniq bo‘ladi;
- **avtomatik mundarija** tuzish mumkin;
- navigatsiya panelida bo‘limlar ko‘rinadi.
"""),
    MM("Avtomatik mundarija", """
flowchart TD
  A["Sarlavhalarga «Заголовок 1/2» uslubi"] --> B["Ссылки → Оглавление"]
  B --> C["Mundarija: sarlavhalar va sahifa raqamlari"]
  C --> D["Hujjat o‘zgardi → «Обновить таблицу» (F9)"]
""", "Avtomatik mundarija: sarlavhalarga uslub beriladi, Ссылки → Оглавление, o‘zgarishdan keyin Обновить таблицу (F9)"),
    C("Attestatsiyada diqqat", """
Mundarija — **Ссылки → Оглавление** (Вставка emas!). Yangilash — **«Обновить таблицу»** yoki F9.
"""),
]

D09 = [
    TB("Word tezkor tugmalari", ["Tugmalar", "Vazifa"], [
        ["Ctrl + F", "qidirish"], ["Ctrl + H", "almashtirish"], ["Ctrl + G (F5)", "o‘tish (sahifaga)"],
        ["Alt + Shift + D", "joriy sana"], ["Alt + Shift + T", "joriy vaqt"],
        ["Ctrl + S / F12", "saqlash / boshqa nom bilan saqlash"], ["Ctrl + N / Ctrl + O", "yangi / ochish"],
        ["Ctrl + P", "chop etish"], ["Ctrl + Z / Ctrl + Y", "bekor qilish / qaytarish"], ["Ctrl + Home / End", "hujjat boshi / oxiri"],
    ]),
    T("Qidirish va almashtirish", """
**Ctrl + H** oynasida «Найти» va «Заменить на» maydonlari to‘ldiriladi. «Заменить все» — hamma joyda almashtiradi. «Больше» tugmasi qo‘shimcha parametrlarni ochadi: registrni hisobga olish, faqat butun so‘z, maxsus belgilar (masalan, ^p — abzas belgisi).
"""),
    C("Attestatsiyada diqqat", """
Sana — Alt + Shift + **D** (Date), vaqt — Alt + Shift + **T** (Time). Qidirish — Ctrl + **F**, almashtirish — Ctrl + **H**.
"""),
]

D10 = [
    T("Imlo tekshirish", """
- **Qizil to‘lqinli** chiziq — imlo xatosi (lug‘atda yo‘q so‘z).
- **Ko‘k (yoki yashil)** chiziq — grammatik yoki uslubiy xato.
- **F7** — imlo va grammatikani tekshirish («Правописание»). Рецензирование yorlig‘ida joylashgan.
"""),
    TB("Ko‘rinish rejimlari (Вид)", ["Rejim", "Vazifa"], [
        ["Разметка страницы", "chop etilgandagidek ko‘rinish (asosiy)"], ["Режим чтения", "o‘qish uchun"],
        ["Веб-документ", "veb-sahifa ko‘rinishida"], ["Структура", "sarlavhalar darajalari; qismlarni ko‘chirish oson"],
        ["Черновик", "faqat matn, tez tahrirlash"],
    ]),
    T("Chop etish", """
**Ctrl + P** — chop etish oynasi: printer, nusxalar soni, sahifalar (masalan, «1-3; 5»), bir varaqqa nechta sahifa, ikki tomonlama chop etish. Chapda oldindan ko‘rish ko‘rinadi.
"""),
    C("Attestatsiyada diqqat", """
Imlo xatosi — **qizil to‘lqinli** chiziq; tekshirish tugmasi — **F7**. «Структура» rejimi hujjatning sarlavhalar tuzilishini ko‘rsatadi.
"""),
]

if __name__ == "__main__":
    yoz("6.1", [("6.1.01", D01), ("6.1.02", D02), ("6.1.03", D03), ("6.1.12", D12), ("6.1.04", D04), ("6.1.05", D05),
                ("6.1.06", D06), ("6.1.11", D11), ("6.1.07", D07), ("6.1.08", D08), ("6.1.09", D09), ("6.1.10", D10)])

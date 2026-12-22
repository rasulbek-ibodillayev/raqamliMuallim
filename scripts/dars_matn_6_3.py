"""6.3 MS PowerPoint taqdimotlar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("PowerPoint oynasi", """
**MS PowerPoint** — taqdimotlar (prezentatsiyalar) yaratish dasturi. Taqdimot **slaydlardan** iborat; fayl kengaytmasi — **.pptx**.

Oynaning asosiy qismlari: lenta (yorliqlar), chapda **slaydlar eskizlari**, markazda joriy slayd, pastda **zametkalar** (ma’ruzachi izohlari), holat satri va ko‘rinish tugmalari.
"""),
    TB("Slaydlar bilan ishlash", ["Amal", "Qanday"], [
        ["Yangi slayd", "Ctrl + M yoki Главная → Создать слайд"], ["Slayd nusxasi", "Ctrl + D"],
        ["Slaydni o‘chirish", "eskizni tanlab Delete"], ["Tartibini o‘zgartirish", "eskizni sudrash"],
        ["Ko‘rinish rejimlari", "Обычный, Сортировщик слайдов, Страницы заметок, Режим чтения"],
    ]),
    C("Attestatsiyada diqqat", """
Yangi slayd — **Ctrl + M**, nusxa — **Ctrl + D**. Slaydlar tartibini ko‘rish va o‘zgartirishga qulay rejim — «Сортировщик слайдов».
"""),
]

D02 = [
    T("Maket", """
**Maket (макет)** — slayddagi joy egallovchilar (sarlavha, matn, rasm) joylashuvi. Asosiy maketlar: **Титульный слайд** (birinchi, sarlavha slaydi), «Заголовок и объект», «Два объекта», «Только заголовок», «Пустой слайд».
"""),
    T("Mavzu va namuna slayd", """
- **Mavzu (тема)** — **ranglar, shriftlar va effektlar** to‘plami; Дизайн yorlig‘ida tanlanadi va barcha slaydlarga qo‘llanadi.
- **Namuna slayd (Образец слайдов)** — Вид yorlig‘ida. Unda o‘zgartirilgan shrift, fon, logotip **barcha slaydlarda** bir yo‘la o‘zgaradi.
- **Fon** — Дизайн → Формат фона: rang, gradient, rasm.
"""),
    C("Attestatsiyada diqqat", """
Barcha slaydlarda bir joyda o‘zgartirish — **Образец слайдов** (Вид yorlig‘i). Mavzu — ranglar + shriftlar + effektlar.
"""),
]

D03 = [
    TB("Вставка yorlig‘i", ["Obyekt", "Buyruq"], [
        ["Rasm", "Вставка → Рисунки"], ["Video / Audio", "Вставка → Видео / Звук"], ["Jadval, diagramma", "Вставка → Таблица / Диаграмма"],
        ["SmartArt", "Вставка → SmartArt"], ["Shakllar", "Вставка → Фигуры"], ["Matn maydoni (надпись)", "Вставка → Надпись"],
    ]),
    T("Obyektlarni boshqarish", """
**Область выделения** (Главная → Выделить → Область выделения) — slayddagi barcha obyektlar ro‘yxati:
- obyektni **qayta nomlash** — nomini 2 marta bosish (yoki F2);
- ko‘rinishini yoqish/o‘chirish (ko‘z belgisi);
- qatlamlar tartibini o‘zgartirish (oldinga/orqaga).

Obyektlarni **guruhlash** — Ctrl + G, guruhni ajratish — Ctrl + Shift + G.
"""),
    C("Attestatsiyada diqqat", """
Obyekt nomi animatsiyalar ro‘yxatida ko‘rinadi — uni o‘zgartirish **Область выделения** orqali bajariladi.
"""),
]

D04 = [
    MM("Animatsiya effektlari guruhlari", """
flowchart TD
  A["Animatsiya effektlari"] --> V["Вход (kirish) — yashil"]
  A --> B["Выделение (ajratish) — sariq"]
  A --> X["Выход (chiqish) — qizil"]
  A --> Y["Пути перемещения (harakat yo‘li)"]
""", "Animatsiya guruhlari: kirish, ajratish, chiqish va harakat yo‘llari"),
    T("Animatsiya vaqtlari", """
Har bir effektning parametrlari: **boshlash** (по щелчку, вместе с предыдущим, после предыдущего), **davomiylik** va **kechikish** (задержка).

Bir obyektning **jami animatsiya vaqti** (effektlar ketma-ket bo‘lsa) = barcha effektlarning **kechikish + davomiylik** yig‘indisi.

**Misol.** «Romb»: kirish 1,5 s (kechikish 0,5 s), chiqish 0,75 s (kechikish 0,25 s) → 0,5 + 1,5 + 0,25 + 0,75 = **3 s**.
«Uchburchak»: kirish 2 s, chiqish 1,25 s → **3,25 s**. Eng uzuni — uchburchak.
"""),
    T("O‘tishlar", """
**O‘tish (переход)** — bir slayddan keyingisiga o‘tish effekti (Переходы yorlig‘i). Animatsiya esa **slayd ichidagi obyektga** qo‘llanadi.
"""),
    C("Attestatsiyada diqqat", """
**Kechikishlarni** ham qo‘shishni unutmang. Animatsiya — obyektga, o‘tish — slaydga.
"""),
]

D05 = [
    T("Giperhavolalar", """
**Giperhavola** — bosilganda boshqa slaydga, faylga yoki veb-sahifaga o‘tish. Matn yoki obyekt tanlanib **Ctrl + K** (Вставка → Ссылка) bosiladi; «Место в документе» — taqdimotdagi slayd.

**Действие** (Вставка → Действие) — obyektga bosilganda yoki ustiga kelganda bajariladigan amal: «Перейти по гиперссылке → Слайд N», dastur ishga tushirish, tovush.
"""),
    T("Boshqaruv tugmalari", """
**Вставка → Фигуры → Управляющие кнопки** — tayyor tugmalar: oldinga, orqaga, boshiga, oxiriga, uyga. Tugma chizilgach «Действие» oynasi avtomatik ochiladi.
"""),
    C("Attestatsiyada diqqat", """
Giperhavola — **Ctrl + K**. Boshqaruv tugmalari — **Фигуры** ro‘yxatining oxirida.
"""),
]

D06 = [
    TB("Namoyish rejimi tugmalari", ["Tugma", "Vazifa"], [
        ["F5", "namoyishni 1-slayddan boshlash"], ["Shift + F5", "joriy slayddan boshlash"],
        ["N, →, ↓, Page Down, Enter, probel", "keyingi slayd (yoki animatsiya)"], ["P, ←, ↑, Page Up, Backspace", "oldingi slayd"],
        ["Home / End", "birinchi / oxirgi slayd"], ["raqam + Enter", "shu raqamli slaydga"],
        ["B / W", "qora / oq ekran"], ["Esc", "namoyishni tugatish"],
    ]),
    T("Kuzatish misoli", """
10 ta slayd, tahrir rejimida 6-slayd tanlangan. Ketma-ket: **F5, End, P, P, Home, N**.
- F5 → 1-slayd (joriy slayd muhim emas!)
- End → 10
- P → 9, P → 8
- Home → 1
- N → **2**
"""),
    C("Attestatsiyada diqqat", """
**F5** — har doim **1-slayddan**; **Shift + F5** — tanlangan slayddan. Oxirgi slaydda «keyingi» bosilsa — qora ekran (namoyish oxiri).
"""),
]

D08 = [
    TB("Saqlash formatlari", ["Kengaytma", "Nima"], [
        [".pptx", "oddiy taqdimot (2007+)"], [".ppt", "eski format (97–2003)"],
        [".ppsx", "namoyish: ochilganda darhol slayd-shou boshlanadi"], [".potx", "shablon"],
        [".pdf", "PDF hujjat"], [".mp4", "video"], [".png / .jpg", "slaydlar rasm sifatida"],
    ]),
    TB("Tezkor tugmalar", ["Tugmalar", "Vazifa"], [
        ["Ctrl + S", "saqlash"], ["F12", "boshqacha saqlash (Сохранить как)"], ["Shift + F12", "saqlash"],
        ["Ctrl + O / Ctrl + F12", "ochish"], ["Ctrl + N", "yangi taqdimot"], ["Ctrl + P", "chop etish"],
    ]),
    C("Attestatsiyada diqqat", """
**Ctrl + F12** — faylni **ochish** (saqlash emas). Ochilganda darhol namoyish — **.ppsx**; shablon — **.potx**.
"""),
]

D07 = [
    T("Taqdimot dizayni tamoyillari", """
- **6×6 qoidasi** — slaydda **6 qatorgacha**, har qatorda **6 so‘zgacha** matn.
- Bir slayd — bitta asosiy fikr.
- Shrift: sarlavha ≥ 32 pt, matn ≥ 20–24 pt; taqdimotda 2 xildan ko‘p shrift ishlatmang.
- **Kontrast**: to‘q fonda och matn yoki aksincha. Sariq fonda oq matn, ko‘k fonda qizil matn — o‘qilishi qiyin.
- Animatsiyani me’yorida ishlating; rasmlar sifatli bo‘lsin.
- Ma’ruzachi slayddagi matnni o‘qimaydi — slayd uni to‘ldiradi.
"""),
    C("Attestatsiyada diqqat", """
6×6 — **qator** va **so‘z** soni (slaydlar soni emas). Rang juftligida **kontrast** past bo‘lsa — o‘qish qiyin.
"""),
]

if __name__ == "__main__":
    yoz("6.3", [("6.3.01", D01), ("6.3.02", D02), ("6.3.03", D03), ("6.3.04", D04), ("6.3.05", D05),
                ("6.3.06", D06), ("6.3.08", D08), ("6.3.07", D07)])

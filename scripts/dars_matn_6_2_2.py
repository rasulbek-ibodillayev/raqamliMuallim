"""6.2.2 MS Excel: diagrammalar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    TB("Diagramma turlari", ["Tur", "Qachon ishlatiladi"], [
        ["Gistogramma (ustunli)", "kategoriyalarni solishtirish (sinflar ballari, oylar bo‘yicha savdo)"],
        ["Chiziqli (линейчатая)", "gorizontal ustunlar, uzun nomli kategoriyalar"],
        ["Grafik", "vaqt bo‘yicha o‘zgarish, tendensiya (yillar bo‘yicha aholi)"],
        ["Doiraviy", "butunning qismlari, ulushlar (foizlar)"],
        ["Nuqtali (точечная)", "ikki son kattaligi orasidagi bog‘liqlik, funksiya grafigi"],
        ["Maydonli (с областями)", "vaqt bo‘yicha jami hajm"],
    ]),
    MM("Diagramma turini tanlash", """
flowchart TD
  Q{"Nimani ko‘rsatish kerak?"} --> A["Qismlar ulushi"] --> P["Doiraviy"]
  Q --> B["Kategoriyalarni solishtirish"] --> G["Gistogramma"]
  Q --> V["Vaqt bo‘yicha o‘zgarish"] --> L["Grafik"]
  Q --> X["Ikki kattalik bog‘liqligi"] --> N["Nuqtali"]
""", "Diagramma tanlash: ulush — doiraviy, solishtirish — gistogramma, vaqt — grafik, bog‘liqlik — nuqtali"),
    T("Doiraviy diagrammada ulush", """
Sektor ulushi = **qiymat / jami × 100%**. Sektor burchagi = ulush × 360°.

**Misol.** Olma — 150, nok — 90, uzum — 210, gilos — 50. Jami 500.
- uzum: 210 / 500 = **42%** (≈ 151°);
- nok: 90 / 500 = **18%**;
- gilos: 50 / 500 = 10%.
"""),
    C("Attestatsiyada diqqat", """
Ulushni topishda avval **jami** yig‘indini hisoblang. Doiraviy diagramma faqat **bitta qator** (bitta ustun yoki qator) ma’lumotni ko‘rsatadi.
"""),
]

D02 = [
    T("Diagramma yaratish", """
1. Ma’lumotlar diapazonini (sarlavhalar bilan) belgilang.
2. **Вставка → Диаграммы** — turini tanlang. Tezkor yo‘llar: **Alt + F1** — joriy varaqda, **F11** — alohida diagramma varag‘ida.
3. Diagramma tanlanganda **Конструктор** va **Формат** yorliqlari paydo bo‘ladi.
"""),
    TB("Tahrirlash buyruqlari", ["Buyruq", "Vazifa"], [
        ["Строка/столбец", "qatorlar va kategoriyalarni almashtirish"], ["Выбрать данные", "ma’lumot diapazonini o‘zgartirish"],
        ["Изменить тип диаграммы", "turini almashtirish"], ["Элементы диаграммы (+)", "sarlavha, afsona (легенда), ma’lumot yorliqlari, o‘qlar"],
        ["Переместить диаграмму", "boshqa varaqqa ko‘chirish"],
    ]),
    T("Diagramma elementlari", """
- **Sarlavha** — diagramma nomi;
- **Afsona (легенда)** — qaysi rang qaysi qatorga tegishli;
- **O‘qlar** — kategoriyalar (gorizontal) va qiymatlar (vertikal) o‘qi;
- **Ma’lumot yorliqlari** — ustun yoki sektor ustidagi son.

Jadvaldagi qiymat o‘zgarsa, diagramma **avtomatik yangilanadi**.
"""),
    C("Attestatsiyada diqqat", """
**F11** — yangi varaqda, **Alt + F1** — shu varaqda. Qator va ustunlarni almashtirish — **«Строка/столбец»**.
"""),
]

D03 = [
    T("Jadval va diagramma mosligi", """
Bunday savollarda jadval qiymatlaridan diagramma ko‘rinishi aniqlanadi yoki aksincha:
- eng katta ustun / sektor — eng katta qiymat;
- bir nechta kategoriyaning **birgalikdagi** ulushi — ularning qiymatlari yig‘indisi / jami.

**Misol.** Paxta — 70, g‘alla — 130, sabzavot — 50, poliz — 50. Jami 300.
- g‘alla ulushi: 130 / 300 ≈ **43%**;
- sabzavot va poliz birga: 100 / 300 ≈ **33%** — doiraning uchdan biri (120°).
"""),
    T("Yaxlitlash", """
Ulush butun son chiqmasa, «butungacha yaxlitlang» talabiga ko‘ra: 43,33… → 43; 16,67 → 17. Barcha yaxlitlangan ulushlar yig‘indisi ba’zan 99% yoki 101% bo‘lishi mumkin.
"""),
    C("Attestatsiyada diqqat", """
Ingliz tilidagi diagrammada kategoriyalar nomi tarjimada beriladi (Rice — sholi, Barley — arpa, Wheat — bug‘doy). Nom va qiymatni chalkashtirmang.
"""),
]

D04 = [
    T("Formulalar natijasidan diagramma", """
Diagramma formulali kataklar asosida qurilgan bo‘lsa, katakda formula emas, **uning natijasi** ko‘rsatiladi. Avval har bir formulani hisoblang, keyin diagrammani tahlil qiling.

**Misol.** A1 = 4, B1 = 9, C1 = 2.
- A2 = =A1*C1 → 8
- B2 = =КОРЕНЬ(B1)+A1 → 3 + 4 = 7
- C2 = =ЦЕЛОЕ(B1/A1)*5 → ЦЕЛОЕ(2,25) · 5 = 10
- D2 = 5

A2:D2 doiraviy diagrammasida: jami 30, eng katta sektor — C2 (**10**, 33%), eng kichik — D2 (5, 17%).
"""),
    C("Attestatsiyada diqqat", """
**ЦЕЛОЕ** kasr qismni tashlaydi (musbat sonda): ЦЕЛОЕ(8/3) = 2. Formulalar bir-biriga bog‘liq bo‘lsa, tartib bilan hisoblang.
"""),
]

if __name__ == "__main__":
    yoz("6.2.2", [("6.2.2.01", D01), ("6.2.2.02", D02), ("6.2.2.03", D03), ("6.2.2.04", D04)])

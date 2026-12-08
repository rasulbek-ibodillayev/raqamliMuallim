"""6.2.2 «Excel diagrammalari» dars oqimi: app/content/oqim/6.2.2.json.

Haqiqiy savollar rasmli (doiraviy diagrammada ulush, jadvalga mos diagramma); ular jadval ma'lumoti bilan matnli shaklda
— «Attestatsiyaga o'xshash savol». Ulushlar (foizlar) kod bilan hisoblanadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_6_2_2.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402


def share(data, keys, d="medium", what="ulushi"):
    tot = sum(data.values())
    part = sum(data[k] for k in keys)
    p = round(part * 100 / tot)
    rows = ", ".join(f"{k} — {v}" for k, v in data.items())
    return O(f"Jadval: {rows}. Doiraviy diagrammada {' va '.join(keys)} {what} necha foiz bo‘ladi (butungacha yaxlitlang)?", p,
             [f"Jami: {tot}.", f"{' + '.join(str(data[k]) for k in keys)} = {part}.", f"{part} / {tot} · 100 ≈ {p}%."], d)


def sector(data, key, d="medium"):
    tot = sum(data.values())
    g = round(data[key] * 360 / tot)
    rows = ", ".join(f"{k} — {v}" for k, v in data.items())
    return O(f"Jadval: {rows}. Doiraviy diagrammada «{key}» sektori necha gradusli bo‘ladi?", g,
             [f"Jami: {tot}.", f"{data[key]} / {tot} · 360° = {g}°."], d)


t01 = bilim("Diagramma turlari",
            "Excel diagrammalari («Вставка → Диаграммы»): gistogramma (ustunli) — kategoriyalarni solishtirish; chiziqli (линейчатая) — gorizontal "
            "ustunlar; grafik — vaqt bo‘yicha o‘zgarish; doiraviy (круговая) — butunning ulushlari (faqat bitta qator ma’lumot, yig‘indi 100%); "
            "halqasimon — bir necha qator ulushlari; nuqtali (точечная) — ikki son o‘zgaruvchi bog‘liqligi; yuzali — jamlanma o‘zgarish. Afsona "
            "(legend) — qatorlar nomi, o‘qlar — kategoriya va qiymat, ma’lumot belgilari — sonlar.",
            Q("Butunning qismlari ulushini ko‘rsatish uchun qaysi diagramma?", ["doiraviy", "grafik", "nuqtali", "gistogramma"], 0, "To‘g‘ri: doiraviy — ulushlar."),
            ["Solishtirish — gistogramma; vaqt — grafik; ulush — doiraviy.", "Doiraviy — bitta qator, 100%.", "Ikki son bog‘liqligi — nuqtali."],
            [SQ("Yillar bo‘yicha aholi o‘sishini ko‘rsatishga qulay diagramma?", "grafik", ["doiraviy", "halqasimon", "piramida"], "Vaqt — chiziq."),
             SQ("Sinflarning o‘rtacha ballarini solishtirish uchun?", "gistogramma", ["doiraviy", "nuqtali", "yuzali"], "Kategoriyalar."),
             SQ("Doiraviy diagramma nechta ma’lumot qatorini ko‘rsatadi?", "bitta", ["ikkita", "istalgancha", "uchta"], "Bitta qator ulushlari."),
             SQ("Diagrammadagi afsona (legend) nima?", "ma’lumot qatorlari nomlari va ranglari izohi", ["sarlavha", "o‘q nomi", "jadval"], "Legend."),
             SQ("Bo‘y va vazn orasidagi bog‘liqlikni ko‘rsatish uchun?", "nuqtali (точечная) diagramma", ["doiraviy", "halqasimon", "gistogramma"], "Scatter.", "medium"),
             SQ("Diagramma qaysi yorliqdan qo‘yiladi?", "Вставка", ["Данные", "Главная", "Вид"], "Insert."),
             SQ("Gorizontal ustunli diagramma Excel da qanday ataladi?", "линейчатая", ["график", "круговая", "точечная"], "Bar chart.", "medium"),
             SQ("Bir necha qatorning ulushlarini halqalar ko‘rinishida?", "halqasimon (кольцевая)", ["doiraviy", "grafik", "gistogramma"], "Doughnut.", "medium"),
             SQ("Sektorlar ustidagi foizlar nima deb ataladi?", "ma’lumot belgilari (подписи данных)", ["afsona", "o‘q", "sarlavha"], "Data labels.", "medium"),
             SQ("Doiraviy diagramma sektorlari yig‘indisi necha foiz?", "100%", ["360%", "50%", "ma’lumotlarga bog‘liq"], "Butun — 100%."),
             SQ("Yuzali (областная) diagramma nimani yaxshi ko‘rsatadi?", "vaqt bo‘yicha jamlanma o‘zgarishni", ["bitta qator ulushini", "ikki son bog‘liqligini", "matn uzunligini"],
                "Area chart.", "hard")])

t02 = bilim("Diagramma yaratish va tahrirlash",
            "Diagramma: ma’lumot diapazonini belgilang → Вставка → tur. Tahrirlash: «Конструктор» — turini o‘zgartirish, «Выбрать данные» (diapazon), "
            "«Строка/столбец» (qator va ustunni almashtirish), tayyor maket va uslublar; «Формат» — ranglar. Elementlar («+» tugma): sarlavha, o‘q "
            "nomlari, afsona, ma’lumot belgilari, to‘r chiziqlari. Jadvaldagi qiymat o‘zgarsa diagramma avtomatik yangilanadi. F11 — alohida varaqda "
            "diagramma, Alt+F1 — joriy varaqda.",
            Q("Jadval qiymati o‘zgarsa diagramma?", ["avtomatik yangilanadi", "o‘zgarmaydi", "o‘chib ketadi", "qayta yaratish kerak"], 0, "To‘g‘ri: bog‘langan."),
            ["Diapazonni belgilab Вставка → tur.", "«Выбрать данные», «Строка/столбец» — Конструктор.", "F11 — alohida varaq, Alt+F1 — joriy varaq."],
            [SQ("Diagrammani alohida varaqda tez yaratish tugmasi?", "F11 tugmasi", ["F2 tugmasi", "F4 tugmasi", "F9 tugmasi"], "Chart sheet."),
             SQ("Joriy varaqda tez diagramma?", "Alt+F1", ["Ctrl+F1", "Shift+F11", "Ctrl+D"], "Embedded chart.", "medium"),
             SQ("Diagramma ma’lumot diapazonini o‘zgartirish?", "Конструктор → Выбрать данные", ["Главная → Найти", "Вид → Масштаб", "Данные → Фильтр"], "Select Data."),
             SQ("Qator va ustunlarni almashtirish tugmasi?", "«Строка/столбец»", ["«Сортировка»", "«Транспонировать» filtri", "«Объединить»"], "Switch Row/Column.", "medium"),
             SQ("Diagramma turini o‘zgartirish?", "Конструктор → Изменить тип диаграммы", ["o‘chirib qayta chizish shart", "Данные → Тип", "Вид → Тип"], "Change chart type."),
             SQ("Diagramma sarlavhasini qo‘shish?", "diagramma elementlari («+») → Название диаграммы", ["Главная → Заголовок", "Вставка → Колонтитул", "Данные → Название"], "Chart title."),
             SQ("Diagramma qaysi ma’lumotga asoslanadi?", "belgilangan jadval diapazoniga", ["rasmga", "matn faylga", "boshqa diagrammaga"], "Data range."),
             SQ("Ustunlarga sonlarni chiqarish?", "Подписи данных (ma’lumot belgilari)", ["Легенда", "Сетка", "Оси"], "Data labels."),
             SQ("Diagramma rangini o‘zgartirish qaysi yorliqda?", "Формат (yoki Конструктор → Стили)", ["Данные", "Рецензирование", "Формулы"], "Format."),
             SQ("Afsonani olib tashlash?", "diagramma elementlarida «Легенда» belgisini olish", ["diagrammani o‘chirish", "jadvalni o‘chirish", "Ctrl+Z"], "Legend off."),
             SQ("Diagramma alohida varaqqa ko‘chirilsa jadval bilan bog‘liqlik?", "saqlanadi", ["uziladi", "faqat rasm bo‘lib qoladi", "xato beradi"], "Move chart.", "medium")])

F1 = {"bug‘doy": 450, "arpa": 150, "sholi": 300, "makkajo‘xori": 100}
F2 = {"Cobalt": 120, "Nexia": 80, "Spark": 60, "Malibu": 40}
F3 = {"sentabr": 25, "oktabr": 35, "noyabr": 40}

t03 = tur("Diagrammani jadvalga moslash: ulush va sektor", "hisob", [
    T("Ulush = qism / jami",
      "Doiraviy diagrammada har sektor ulushi = qiymat / jami · 100%, sektor burchagi = ulush · 360°. Bir necha qatorni birlashtirish (masalan, «arpa va "
      "sholi birgalikda») — qiymatlarni qo‘shib, keyin bo‘ling. Diagrammani tanlashda: eng katta qiymat — eng katta sektor; tartibni va taxminiy "
      "foizlarni solishtiring (25% — chorak, 50% — yarim). Testda tez yo‘l: ulushlarni yaxlitlab, eng yaqin variantni tanlang."),
    Q("Jami 400, «arpa» 100. Ulushi?", ["25%", "40%", "10%", "100%"], 0, "To‘g‘ri: 100 / 400 = 1/4."),
], [M("Hisob", ["Jami yig‘indini toping.", "Kerakli qiymatlar yig‘indisini toping.", "Ulush = qism / jami · 100; burchak = ulush · 3,6."])],
    [share(F1, ["arpa"], "easy"), share(F1, ["bug‘doy"], "easy"), share(F1, ["arpa", "sholi"]), sector(F1, "sholi"), share(F2, ["Cobalt"], "easy"),
     share(F2, ["Spark", "Malibu"]), sector(F2, "Nexia"), share(F3, ["oktabr", "noyabr"]), sector(F3, "sentabr", "easy"),
     O("Doiraviy diagrammada sektor 72°. U necha foiz?", 20, ["72 / 360 · 100 = 20%."], "medium"),
     O("Uch mahsulot ulushlari 45% va 30%. Uchinchisi necha foiz?", 25, ["100 − 45 − 30 = 25%."], "easy")])

t04 = tur("Formula natijasidan diagramma", "hisob", [
    T("Avval hisobla, keyin chiz",
      "Diagramma formulalar natijasi asosida qurilsa: avval har katak formulasini hisoblang (masalan, A2:D2 dagi =6*ЦЕЛОЕ(D1/A1), =КОРЕНЬ(C1+D1)+B1 …), "
      "keyin hosil bo‘lgan sonlar bo‘yicha ulush yoki eng katta/kichik sektorni toping. Savol «eng katta sektor qaysi katakka mos» bo‘lsa — eng katta "
      "natijali katak."),
    Q("A2 = 12, B2 = 10, C2 = 4, D2 = 14. Doiraviy diagrammada eng katta sektor qaysi katakka mos?", ["D2", "A2", "B2", "C2"], 0, "To‘g‘ri: 14 — eng katta."),
], [M("Ikki qadam", ["Har formulani hisoblang.", "Natijalardan ulush/eng kattasini toping."])],
    [O("A1 = 3, B1 = 6, C1 = 8, D1 = 8. A2 = =6*ЦЕЛОЕ(D1/A1), B2 = =КОРЕНЬ(C1+D1)+B1, D2 = =B1+D1. A2 + B2 + D2 = ?", 12 + 10 + 14, ["A2 = 6 · 2 = 12; B2 = 4 + 6 = 10; D2 = 14.", "Jami 36."], "medium"),
     O("Yuqoridagi kataklar (A2 = 12, B2 = 10, C2 = 4, D2 = 14) doiraviy diagrammasida D2 ulushi necha foiz?", 35, ["Jami 40.", "14 / 40 = 35%."], "medium"),
     O("A2 = 12, B2 = 10, C2 = 4, D2 = 14. C2 sektori necha gradus?", 36, ["4 / 40 · 360 = 36°."], "medium"),
     share({"A2 (=2*5)": 10, "B2 (=3^2)": 9, "C2 (=СУММ(1;2;3))": 6}, ["A2 (=2*5)"], "medium", "ulushi"),
     O("B1 = 20, B2 = =B1*2, B3 = =B2+B1. B1:B3 doiraviy diagrammasida B3 ulushi necha foiz?", 50, ["B2 = 40, B3 = 60; jami 120.", "60 / 120 = 50%."], "medium"),
     O("A1 = 5, A2 = =A1^2, A3 = =A2-A1. Gistogrammada eng baland ustun qiymati?", 25, ["A2 = 25, A3 = 20.", "Eng kattasi 25."], "easy"),
     O("C1 = =ОСТАТ(17;5), C2 = =ЦЕЛОЕ(17/5), C3 = =C1+C2+5. Doiraviy diagrammada C3 ulushi necha foiz?", 50, ["C1 = 2, C2 = 3, C3 = 10; jami 20.", "10 / 20 = 50%."], "hard"),
     O("D1 = 30, D2 = =D1/3, D3 = =D2*2. D1:D3 bo‘yicha diagrammada D2 sektori necha gradus?", 60, ["D2 = 10, D3 = 20; jami 60.", "10 / 60 · 360 = 60°."], "medium"),
     O("E1 = =МАКС(4;9;2), E2 = =МИН(4;9;2), E3 = =E1-E2. E1:E3 yig‘indisi?", 9 + 2 + 7, ["9 + 2 + 7 = 18."], "easy"),
     O("A1:A4 = 5, 15, 20, 10. Doiraviy diagrammada eng kichik sektor necha gradus?", 36, ["Jami 50.", "5 / 50 · 360 = 36°."], "medium"),
     SQ("Formula natijalari o‘zgarsa unga bog‘langan diagramma?", "avtomatik qayta chiziladi", ["o‘zgarmaydi", "xato beradi", "o‘chadi"], "Dinamik bog‘lanish.", "easy")])

ATT = {
    # 18308 (Attestatsiya 2026) — rasmli; jadval ko'rinishi
    "6.2.2.01": A("Attestatsiyaga o‘xshash savol", 0, share({"bug‘doy": 500, "arpa": 200, "sholi": 250, "suli": 50}, ["arpa"], "easy")),
    "6.2.2.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Diagrammadagi qator va ustunlarni (kategoriya va qatorlarni) almashtirish uchun qaysi buyruq?", "«Строка/столбец»",
                                                         ["«Выбрать данные» → O‘chirish", "«Изменить тип»", "«Легенда»"], "Switch Row/Column.", "medium")),
    # 18358 (Attestatsiya 2026-04) — rasmli; jadval ko'rinishi
    "6.2.2.03": A("Attestatsiyaga o‘xshash savol", 0, share({"sholi (Rice)": 90, "arpa (Barley)": 60, "bug‘doy (Wheat)": 150}, ["sholi (Rice)", "arpa (Barley)"], "medium",
                                                             "birgalikdagi ulushi")),
    # 19475 (Attestatsiya 2024-10) shakli
    "6.2.2.04": A("Attestatsiyaga o‘xshash savol", 0, O("A1 = 3, B1 = 6, C1 = 8, D1 = 8; A2 = =6*ЦЕЛОЕ(D1/A1), B2 = =КОРЕНЬ(C1+D1)+B1, D2 = =B1+D1, C2 = 4. A2:D2 doiraviy diagrammasida "
                                                        "eng katta sektor qiymati?", 14, ["A2 = 12, B2 = 10, C2 = 4, D2 = 14.", "Eng kattasi — D2 = 14."], "medium")),
}

if __name__ == "__main__":
    yoz("6.2.2", [(f"6.2.2.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04], 1)], ATT)

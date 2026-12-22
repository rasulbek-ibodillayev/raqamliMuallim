"""6.2.2 Excel diagrammalari — moslashtirish va ko'p javobli savollar (ulush va burchaklar hisoblanadi)."""
from savol_xil_yordam import K, KX, M, add

DATA = {"A": 20, "B": 50, "C": 30, "D": 100}
TOTAL = sum(DATA.values())
PCT = {k: v * 100 / TOTAL for k, v in DATA.items()}
DEG = {k: v * 360 / TOTAL for k, v in DATA.items()}
assert all(float(x).is_integer() for x in list(PCT.values()) + list(DEG.values()))

F = {"A1": 2, "B1": 4}
FORM = {"C1": ("=A1*3", F["A1"] * 3), "D1": ("=B1*A1+1", F["B1"] * F["A1"] + 1), "E1": ("=B1*B1-A1", F["B1"] ** 2 - F["A1"])}

QS = {
    "6.2.2.01": [
        M(0, "Vazifani unga eng mos diagramma turi bilan moslashtiring.", [
            ("yillar bo‘yicha aholi o‘sishi", "grafik (chiziqli)"), ("butunning qismlarga bo‘linishi", "doiraviy"),
            ("bir nechta sinf baholarini taqqoslash", "gistogramma (ustunli)"), ("ikki kattalik orasidagi bog‘liqlik", "nuqtali (точечная)")],
            ["Vaqt bo‘yicha o‘zgarish — chiziq, ulush — doira.", "Taqqoslash — ustunlar, bog‘liqlik — nuqtalar."]),
        K(0, "Qaysilari Excel diagramma turlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Гистограмма", "Круговая", "Линейчатая", "Пирамидальная таблица", "Текстовая"], [0, 1, 2],
          ["Diagramma turlari Вставка → Диаграммы bo‘limida.", "«Пирамидальная таблица» va «Текстовая» — mavjud emas."]),
    ],
    "6.2.2.02": [
        M(0, "Diagramma elementini vazifasi bilan moslashtiring.", [
            ("legenda", "ranglar qaysi qatorga tegishliligini ko‘rsatadi"), ("diagramma sarlavhasi", "diagramma nomi"),
            ("ma’lumot belgilari (подписи данных)", "har ustun yoki sektor ustidagi qiymat"), ("o‘q (ось)", "qiymatlar shkalasi")],
            ["Har element diagrammaning qaysi qismida ekanini eslang.", "Legenda — ranglar izohi."]),
        K(0, "Diagrammani qanday yaratish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["ma’lumotlarni belgilab Вставка → Диаграммы", "ma’lumotlarni belgilab F11 (alohida varaqda)", "ma’lumotlarni belgilab Alt+F1 (shu varaqda)",
           "Ctrl+D", "Главная → Шрифт"], [0, 1, 2],
          ["F11 — alohida varaqda, Alt+F1 — joriy varaqda.", "Ctrl+D — pastga to‘ldirish."]),
    ],
    "6.2.2.03": [
        M(0, f"Doiraviy diagramma ma’lumotlari: {', '.join(f'{k} = {v}' for k, v in DATA.items())}. Qatorni sektor burchagi bilan moslashtiring.",
          [(k, f"{int(DEG[k])}°") for k in DATA],
          [f"Burchak = qiymat / jami · 360°, jami = {TOTAL}.", f"A: {DATA['A']} / {TOTAL} · 360 = {int(DEG['A'])}°."]),
        KX(0, f"Ma’lumotlar: {', '.join(f'{k} = {v}' for k, v in DATA.items())}. Doiraviy diagramma haqida qaysi tasdiqlar to‘g‘ri? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(f"D sektori diagrammaning {int(PCT['D'])}% ini egallaydi", True), ("D sektori yarim doira", DEG["D"] == 180),
            (f"A va C birgalikda {int(PCT['A'] + PCT['C'])}%", True), ("B sektori to‘g‘ri burchak (90°)", DEG["B"] == 90),
            ("C sektori 30°", DEG["C"] == 30)],
           ["Foiz = qiymat / jami · 100.", f"Burchaklar: " + ", ".join(f"{k} = {int(v)}°" for k, v in DEG.items()) + "."]),
    ],
    "6.2.2.04": [
        M(0, f"A1 = {F['A1']}, B1 = {F['B1']}. C1:E1 dagi formulalar natijasi asosida diagramma quriladi. Katakni ustun balandligi bilan moslashtiring.",
          [(f"{c} {f}", str(v)) for c, (f, v) in FORM.items()],
          ["Avval har formulani hisoblang.", "Ustun balandligi — katakdagi qiymat."]),
        K(0, "Diagramma bog‘langan katakdagi formula natijasi o‘zgarsa nima bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["diagramma avtomatik qayta chiziladi", "ustun balandligi yangi qiymatga moslashadi", "diagrammani qayta yaratish shart emas",
           "diagramma o‘chib ketadi", "diagramma eski qiymatda qoladi"], [0, 1, 2],
          ["Diagramma kataklarga bog‘langan.", "Ma’lumot o‘zgarsa, diagramma ham yangilanadi."]),
    ],
}

if __name__ == "__main__":
    add("6.2.2", QS)

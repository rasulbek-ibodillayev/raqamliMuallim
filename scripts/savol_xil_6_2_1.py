"""6.2.1 MS Excel — moslashtirish va ko'p javobli savollar (formulalar va havolalar dastur bilan hisoblanadi)."""
import math
import re
from statistics import mean

from savol_xil_yordam import K, KX, M, add


def col(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n


def colname(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def shift(formula, dr, dc):
    """Formulani dr qator, dc ustun siljitib nusxalash ($ — mahkamlangan)."""
    def f(m):
        c1, c, r1, r = m.groups()
        nc = c if c1 else colname(col(c) + dc)
        nr = r if r1 else str(int(r) + dr)
        return f"{c1}{nc}{r1}{nr}"
    return re.sub(r"(\$?)([A-Z]{1,2})(\$?)(\d+)", f, formula)


def move(formula, src, dst):
    s, d = re.fullmatch(r"([A-Z]+)(\d+)", src).groups(), re.fullmatch(r"([A-Z]+)(\d+)", dst).groups()
    return shift(formula, int(d[1]) - int(s[1]), col(d[0]) - col(s[0]))


def num(v):
    return str(int(v)) if float(v).is_integer() else str(round(v, 2)).replace(".", ",")


A = [4, 9, 2, 7, 8]          # A1:A5
B = ["Avtomexanik"]

COPIES = [("=A1*$B$1", "C3", "C6"), ("=$A1+B$2", "C3", "E5"), ("=A$1*$B2", "B2", "D4"), ("=СУММ(A1:A3)", "B4", "C6")]
RES = [move(f, s, d) for f, s, d in COPIES]
assert len(set(RES)) == len(RES)

STAT = [("=СУММ(A1:A5)", sum(A)), ("=СРЗНАЧ(A1:A5)", mean(A)), ("=МАКС(A1:A5)", max(A)), ("=МИН(A1:A5)", min(A)),
        ("=СЧЁТ(A1:A5)", len(A))]
assert len({v for _f, v in STAT}) == len(STAT)

X, Y = 3, 2
LOG = [("=ЕСЛИ(A1>B1;\"ha\";\"yo‘q\")", "ha" if X > Y else "yo‘q"), ("=И(A1>2;B1>2)", X > 2 and Y > 2),
       ("=ИЛИ(A1>2;B1<0)", X > 2 or Y < 0), ("=НЕ(A1=3)", not X == 3), ("=ЕСЛИ(И(A1>0;B1>0);A1+B1;0)", X + Y if X > 0 and Y > 0 else 0)]


def xl(v):
    return {True: "ИСТИНА", False: "ЛОЖЬ"}.get(v, v) if isinstance(v, bool) else str(v)


CND = [3, 8, 5, 12, 7, 5]   # A1:A6
CF = [("=СЧЁТЕСЛИ(A1:A6;\">5\")", sum(1 for x in CND if x > 5)), ("=СУММЕСЛИ(A1:A6;\">5\")", sum(x for x in CND if x > 5)),
      ("=СЧЁТЕСЛИ(A1:A6;5)", CND.count(5)), ("=СУММЕСЛИ(A1:A6;\"<=5\")", sum(x for x in CND if x <= 5))]
assert len({v for _f, v in CF}) == len(CF)

MATH = [("=ОКРУГЛ(3,456;1)", 3.5), ("=ЦЕЛОЕ(-3,7)", math.floor(-3.7)), ("=ОСТАТ(17;5)", 17 % 5), ("=КОРЕНЬ(81)", 9),
        ("=СТЕПЕНЬ(2;5)", 2 ** 5), ("=ABS(-6)", 6)]
assert len({v for _f, v in MATH}) == len(MATH)

S = B[0]
TXT = [("=ПСТР(A1;2;4)", S[1:5]), ("=ЛЕВСИМВ(A1;4)", S[:4]), ("=ПРАВСИМВ(A1;3)", S[-3:]), ("=ДЛСТР(A1)", str(len(S))),
       ("=СЦЕПИТЬ(\"Avto\";\"bus\")", "Avtobus")]
assert len({v for _f, v in TXT}) == len(TXT)

G = {"A1": -4, "A2": -1, "B1": 8, "B2": 5}
MIX = [("=МАКС(ABS(A1)+B2;A2+B1)", max(abs(G["A1"]) + G["B2"], G["A2"] + G["B1"])), ("=МИН(A1;A2)*B2", min(G["A1"], G["A2"]) * G["B2"]),
       ("=СУММ(A1:B2)", sum(G.values())), ("=ЕСЛИ(A1>A2;B1;B2)", G["B1"] if G["A1"] > G["A2"] else G["B2"])]
assert len({v for _f, v in MIX}) == len(MIX)

MARKS = {"B2": 95, "C2": 88, "D2": 85}

QS = {
    "6.2.1.01": [
        M(0, "Excel tushunchasini ta’rifi bilan moslashtiring.", [
            ("ishchi kitob", "Excel fayli (bir nechta varaqdan iborat)"), ("varaq", "kitob ichidagi bitta jadval"),
            ("katak", "qator va ustun kesishmasi"), ("katak manzili", "ustun harfi va qator raqami (masalan, C5)"),
            ("formulalar qatori", "faol katak mazmuni ko‘rinadigan va tahrirlanadigan joy")],
            ["Kitob → varaq → katak.", "Manzil — ustun harfi + qator raqami."], difficulty="easy"),
        KX(0, "Qaysilari to‘g‘ri katak manzili? Barcha to‘g‘ri javoblarni belgilang.",
           [("B7", True), ("AA12", True), ("$C$3", True), ("7B", False), ("C-3", False)],
           ["Manzil: avval ustun harfi(lari), keyin qator raqami; $ — mahkamlash.", "Raqam oldin kela olmaydi, «-» belgisi yo‘q."]),
    ],
    "6.2.1.02": [
        M(0, "Katak formatini ko‘rinish namunasi bilan moslashtiring (katakda 0,25 soni).", [
            ("Процентный", "25%"), ("Числовой (2 xona)", "0,25"), ("Дробный", "1/4"), ("Экспоненциальный", "2,50E-01")],
            ["Format qiymatni o‘zgartirmaydi, faqat ko‘rinishini.", "Foiz formatida 0,25 → 25%."]),
        K(0, "Excel katakka kiritilgan qaysi ma’lumotlar son sifatida qabul qilinadi (sukut bo‘yicha o‘ngga tekislanadi)? "
             "Barcha to‘g‘ri javoblarni belgilang.",
          ["125", "3,5", "15.03.2026", "12a", "'125"], [0, 1, 2],
          ["Sana ham ichida son sifatida saqlanadi.", "Harf aralash yoki apostrof bilan boshlangan — matn."]),
    ],
    "6.2.1.03": [
        M(0, "A1 = 4, B1 = 5, C1 = 6. Formulani natija bilan moslashtiring.", [
            ("=A1*B1-C1", "14"), ("=A1+B1*C1", "34"), ("=(A1+B1)*C1", "54"), ("=C1/A1", "1,5"), ("=A1*B1>C1*10", "ЛОЖЬ")],
            ["Amallar tartibi: ^, keyin * va /, so‘ng + va −; taqqoslash eng oxirida.", "20 > 60 — ЛОЖЬ."]),
        K(0, "Excel formulasi haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["formula «=» belgisi bilan boshlanadi", "darajaga ko‘tarish belgisi — ^", "formulada katak manzillari ishlatiladi",
           "formula «:» bilan boshlanadi", "ko‘paytirish belgisi — x"], [0, 1, 2],
          ["Formula — «=» dan boshlanadigan ifoda.", "Ko‘paytirish — *, «:» — oraliq belgisi."]),
    ],
    "6.2.1.04": [
        M(0, "Formula bir katakdan boshqasiga nusxalandi. Holatni yangi formula bilan moslashtiring.",
          [(f"{s} dagi {f} → {d}", r) for (f, s, d), r in zip(COPIES, RES)],
          ["Nisbiy havola siljish miqdoriga o‘zgaradi, $ bilan mahkamlangan qismi o‘zgarmaydi.", "Qator farqi va ustun farqini alohida hisoblang."]),
        KX(0, "Qaysi havolalar nusxalanganda qator raqami o‘zgarmaydi? Barcha to‘g‘ri javoblarni belgilang.",
           [("A$1", True), ("$A$1", True), ("B$7", True), ("$A1", False), ("A1", False)],
           ["$ raqam oldida — qator mahkamlangan.", "$A1 — faqat ustun mahkamlangan."]),
    ],
    "6.2.1.05": [
        M(0, "A1 = 10, A2 = 20, A3 bo‘sh, B1 = 5. Formulani natija bilan moslashtiring.", [
            ("=A1+A3", "10"), ("=A1*A3", "0"), ("=A2/B1", "4"), ("=A1/A3", "#ДЕЛ/0!"), ("=СУММ(A1:A3)", "30")],
            ["Bo‘sh katak arifmetikada 0 sifatida olinadi.", "0 ga bo‘lish — #ДЕЛ/0! xatosi."]),
        K(0, "Qaysilari Excel xato qiymatlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["#ДЕЛ/0!", "#ИМЯ?", "#ЗНАЧ!", "#НОЛЬ?", "#ОШИБКА!"], [0, 1, 2],
          ["#ДЕЛ/0! — nolga bo‘lish, #ИМЯ? — noma’lum funksiya, #ЗНАЧ! — noto‘g‘ri tur.", "#НОЛЬ? va #ОШИБКА! — mavjud emas."]),
    ],
    "6.2.1.13": [
        M(0, "Ikki katakka boshlang‘ich qiymatlar kiritilib, avtoto‘ldirish bilan davom ettirildi. Boshlanishni 5-qiymat bilan moslashtiring.",
          [(f"{a}, {b}", str(a + 4 * (b - a))) for a, b in ((1, 3), (10, 7), (2, 6), (0, 5))],
          ["Ikki qiymat farqi — qadam: n-qiymat = a + (n − 1)·d.", "1, 3 → qadam 2 → 5-qiymat 1 + 4·2 = 9."]),
        K(0, "Avtoto‘ldirish markeri bilan qaysilar davom ettiriladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["hafta kunlari (Пн, Вт, …)", "oy nomlari", "sonli progressiya (2, 4, 6, …)", "tasodifiy so‘zlar", "rasm"], [0, 1, 2],
          ["Excel ro‘yxat va progressiyalarni taniydi.", "Tasodifiy so‘zlar shunchaki nusxalanadi."]),
    ],
    "6.2.1.06": [
        M(0, f"A1:A5 = {', '.join(map(str, A))}. Formulani natija bilan moslashtiring.", [(f, num(v)) for f, v in STAT],
          ["СУММ — yig‘indi, СРЗНАЧ — o‘rtacha, СЧЁТ — sonli kataklar soni.", f"Yig‘indi {sum(A)}, o‘rtacha {num(mean(A))}."]),
        K(0, "Qaysi funksiyalar statistik? Barcha to‘g‘ri javoblarni belgilang.",
          ["СРЗНАЧ", "МАКС", "СЧЁТ", "ЕСЛИ", "ПСТР"], [0, 1, 2],
          ["Statistik funksiyalar sonlar to‘plamini tavsiflaydi.", "ЕСЛИ — mantiqiy, ПСТР — matn funksiyasi."]),
    ],
    "6.2.1.07": [
        M(0, f"A1 = {X}, B1 = {Y}. Formulani natija bilan moslashtiring.", [(f, xl(v)) for f, v in LOG if f != "=НЕ(A1=3)"],
          ["И — hammasi rost bo‘lsa ИСТИНА, ИЛИ — kamida bittasi rost bo‘lsa.", "ЕСЛИ(shart; rost bo‘lsa; yolg‘on bo‘lsa)."]),
        KX(0, f"A1 = {X}, B1 = {Y}. Qaysi formulalar ИСТИНА qaytaradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(f, v is True) for f, v in [("=И(A1>2;B1<3)", X > 2 and Y < 3), ("=ИЛИ(A1=0;B1=2)", X == 0 or Y == 2), ("=НЕ(A1<B1)", not X < Y),
                                        ("=И(A1>2;B1>2)", X > 2 and Y > 2), ("=НЕ(A1=3)", not X == 3)]],
           ["Har shartni alohida hisoblab, keyin mantiqiy amalni qo‘llang.", "И(3>2; 2>2) — ЛОЖЬ, chunki 2 > 2 yolg‘on."]),
    ],
    "6.2.1.08": [
        M(0, f"A1:A6 = {', '.join(map(str, CND))}. Formulani natija bilan moslashtiring.", [(f, str(v)) for f, v in CF],
          ["СЧЁТЕСЛИ — shartga mos kataklar soni, СУММЕСЛИ — ularning yig‘indisi.", "5 dan katta: 8, 12, 7."]),
        KX(0, f"A1:A6 = {', '.join(map(str, CND))}. Qaysi formulalar 2 qaytaradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(f, v == 2) for f, v in [("=СЧЁТЕСЛИ(A1:A6;5)", CND.count(5)), ("=СЧЁТЕСЛИ(A1:A6;\">7\")", sum(x > 7 for x in CND)),
                                      ("=СЧЁТЕСЛИ(A1:A6;\"<5\")", sum(x < 5 for x in CND)), ("=СЧЁТЕСЛИ(A1:A6;\">=5\")", sum(x >= 5 for x in CND)),
                                      ("=СЧЁТЕСЛИ(A1:A6;\"<=7\")", sum(x <= 7 for x in CND))]],
           ["Har shartga mos sonlarni sanang.", "5 — ikki marta; > 7 — 8 va 12."]),
    ],
    "6.2.1.09": [
        M(0, "Formulani natija bilan moslashtiring.", [(f, num(v)) for f, v in MATH],
          ["ОКРУГЛ(x; n) — n xonagacha yaxlitlash; ЦЕЛОЕ — pastga butun qism.", "ЦЕЛОЕ(−3,7) = −4, ОСТАТ — qoldiq."]),
        K(0, "Qaysi formulalar to‘g‘ri yozilgan? Barcha to‘g‘ri javoblarni belgilang.",
          ["=КОРЕНЬ(A1)", "=СТЕПЕНЬ(A1;3)", "=ОКРУГЛ(A1;2)", "=КОРЕНЬ A1", "=СТЕПЕНЬ(A1 3)"], [0, 1, 2],
          ["Argumentlar qavs ichida, «;» bilan ajratiladi.", "Qavssiz yoki ajratuvchisiz yozuv — xato."]),
    ],
    "6.2.1.14": [
        M(0, f"A1 = {S}. Formulani natija bilan moslashtiring.", [(f, v) for f, v in TXT],
          ["ПСТР(matn; boshlanish; soni), ЛЕВСИМВ — chapdan, ПРАВСИМВ — o‘ngdan.", f"ДЛСТР — belgilar soni ({len(S)})."]),
        K(0, "Qaysi funksiyalar matn bilan ishlaydi? Barcha to‘g‘ri javoblarni belgilang.",
          ["СЦЕПИТЬ", "ДЛСТР", "ПСТР", "СРЗНАЧ", "ОКРУГЛ"], [0, 1, 2],
          ["Matn funksiyalari belgilar bilan ishlaydi.", "СРЗНАЧ va ОКРУГЛ — sonlar uchun."]),
    ],
    "6.2.1.10": [
        M(0, f"A1 = {G['A1']}, A2 = {G['A2']}, B1 = {G['B1']}, B2 = {G['B2']}. Formulani natija bilan moslashtiring.",
          [(f, str(v)) for f, v in MIX],
          ["Ichki funksiyalardan boshlab hisoblang.", "ABS(−4) = 4; МИН(−4; −1) = −4."]),
        KX(0, f"A1 = {G['A1']}, A2 = {G['A2']}, B1 = {G['B1']}, B2 = {G['B2']}. Qaysi formulalar 9 qaytaradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(f, v == 9) for f, v in [("=МАКС(ABS(A1)+B2;A2+B1)", MIX[0][1]), ("=ABS(A1)+B2", abs(G["A1"]) + G["B2"]),
                                      ("=B1-A2", G["B1"] - G["A2"]), ("=СУММ(A1:B2)", sum(G.values())), ("=B1+A2", G["B1"] + G["A2"])]],
           ["Har formulani hisoblang.", "B1 − A2 = 8 − (−1) = 9; B1 + A2 = 7."]),
    ],
    "6.2.1.11": [
        M(0, "Amalni bajarish usuli bilan moslashtiring.", [
            ("filtrni yoqish", "Ctrl+Shift+L"), ("o‘sish bo‘yicha saralash", "Данные → Сортировка от А до Я"),
            ("qiymatga qarab katakni bo‘yash", "Главная → Условное форматирование"), ("bir nechta ustun bo‘yicha saralash", "Данные → Сортировка (настраиваемая)")],
            ["Saralash va filtr — Данные lentasida.", "Shartli formatlash — Главная lentasida."]),
        K(0, "Filtr haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["shartga mos kelmagan qatorlar vaqtincha yashiriladi", "ma’lumotlar o‘chirilmaydi", "bir nechta ustunga birdaniga filtr qo‘yish mumkin",
           "filtr qatorlarni butunlay o‘chiradi", "filtr faqat sonli ustunlarda ishlaydi"], [0, 1, 2],
          ["Filtr — ko‘rsatishni cheklaydi, ma’lumotni o‘chirmaydi.", "Matnli ustunlarga ham filtr qo‘yiladi."]),
    ],
    "6.2.1.12": [
        M(0, f"B2 = {MARKS['B2']}, C2 = {MARKS['C2']}, D2 = {MARKS['D2']}. Formulani natija bilan moslashtiring.", [
            ("=СРЗНАЧ(B2:D2)", num(mean(MARKS.values()))), ("=ЕСЛИ(СРЗНАЧ(B2:D2)>=90;\"a’lo\";\"yaxshi\")", "a’lo" if mean(MARKS.values()) >= 90 else "yaxshi"),
            ("=МАКС(B2:D2)-МИН(B2:D2)", str(max(MARKS.values()) - min(MARKS.values()))), ("=СЧЁТЕСЛИ(B2:D2;\">86\")", str(sum(v > 86 for v in MARKS.values())))],
          ["O‘rtacha (95 + 88 + 85) / 3.", "ЕСЛИ shartni o‘rtacha bilan tekshiradi."]),
        K(0, "Jadvaldagi har bir o‘quvchining o‘rtacha balini topish uchun nima qilinadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["birinchi qatorga =СРЗНАЧ(B2:D2) yoziladi", "formula avtoto‘ldirish bilan pastga nusxalanadi", "nisbiy havolalar har qatorga moslashadi",
           "har qatorga formula qo‘lda qayta yoziladi", "$B$2:$D$2 mutlaq havola ishlatiladi"], [0, 1, 2],
          ["Nisbiy havola nusxalanganda qator raqami o‘zgaradi.", "Mutlaq havola bilan hamma qatorda bir xil natija chiqadi."]),
    ],
}

if __name__ == "__main__":
    add("6.2.1", QS)

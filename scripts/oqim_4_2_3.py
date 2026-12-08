"""4.2.3 «Ijrochilar: Robot, Toshbaqa (LOGO), Chizuvchi, Muharrir» dars oqimi: app/content/oqim/4.2.3.json.

Haqiqiy savollar asosan rasmli (labirint, LOGO shakli); 19523 (ichma-ich REPEAT, 2026-10) matn bilan beriladi, qolganlari
«Attestatsiyaga o'xshash savol». Toshbaqa yo'li, yuz, nuqtalar soni, Muharrir natijasi kod bilan hisoblanadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_4_2_3.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

t01 = bilim("Ijrochi va buyruqlar tizimi",
            "O‘quv ijrochilari: Robot (katakli maydonda yuradi, bo‘yaydi; shartlar — «yuqori bo‘sh», «chap devor»), Toshbaqa (LOGO: FD — oldinga, "
            "BK — orqaga, RT — o‘ngga burilish, LT — chapga, PU — qalamni ko‘tarish, PD — tushirish, REPEAT — takrorlash), Chizuvchi (Siljit(a, b) — "
            "vektor bo‘yicha), Muharrir (satrdagi bo‘lakni almashtirish). Har ijrochining o‘z buyruqlar tizimi (IBT) bor; IBT da yo‘q buyruqni "
            "bajarmaydi; devorga urilsa — «buzilish».",
            Q("LOGO da RT 90 nima qiladi?", ["toshbaqani o‘ngga 90° buradi", "90 qadam oldinga yuradi", "qalamni ko‘taradi", "90 marta takrorlaydi"], 0, "To‘g‘ri: RT — right turn."),
            ["FD/BK — masofa; RT/LT — burchak.", "PU — chizmasdan yurish; PD — chizish.", "Robot shartlari — devor/bo‘sh."],
            [SQ("LOGO da FD 50 nima qiladi?", "50 birlik oldinga yuradi", ["50° buriladi", "50 marta takrorlaydi", "qalamni ko‘taradi"], "FD — forward."),
             SQ("LOGO da PU buyrug‘idan keyin toshbaqa yursa nima bo‘ladi?", "iz qoldirmaydi", ["iz qoldiradi", "to‘xtaydi", "orqaga qaytadi"], "Pen up — qalam ko‘tarilgan."),
             SQ("LOGO da LT 45 nima qiladi?", "chapga 45° buriladi", ["o‘ngga 45° buriladi", "45 qadam yuradi", "45 marta takrorlaydi"], "LT — left turn."),
             SQ("Robot devorga duch kelsa nima bo‘ladi?", "buziladi (dastur bajarilmaydi)", ["devorni teshib o‘tadi", "orqaga qaytadi", "sakrab o‘tadi"], "Xatolik holati."),
             SQ("Chizuvchining Siljit(3, −2) buyrug‘i nima qiladi?", "x bo‘yicha +3, y bo‘yicha −2 ga siljiydi", ["3 ta chiziq chizadi", "3° buriladi", "−2 marta takrorlaydi"], "Vektor."),
             SQ("Muharrir ijrochisi nima bilan ishlaydi?", "belgilar satri (matn) bilan", ["rasm bilan", "tovush bilan", "katakli maydon bilan"], "Satr almashtirish."),
             SQ("LOGO da BK 30 nima qiladi?", "30 birlik orqaga yuradi", ["30° buriladi", "30 marta takrorlaydi", "qalamni tushiradi"], "BK — back."),
             SQ("Robotning «bo‘ya» buyrug‘i nima qiladi?", "turgan katakni bo‘yaydi", ["butun maydonni bo‘yaydi", "devorni bo‘yaydi", "qo‘shni katakka o‘tadi"], "Paint."),
             SQ("Toshbaqa boshlang‘ich holatda qayerga qaragan (odatda)?", "yuqoriga (shimolga)", ["pastga", "chapga", "o‘ngga"], "LOGO da boshlang‘ich yo‘nalish — yuqori.", "medium"),
             SQ("REPEAT 4 [FD 10 RT 90] buyrug‘idagi «4» nimani bildiradi?", "takrorlashlar soni", ["burchak", "masofa", "rang"], "REPEAT n — n marta."),
             SQ("LOGO da qalamni qayta tushirish buyrug‘i qaysi?", "PD (pen down)", ["PU (pen up)", "FD (forward)", "RT (right)"], "PD — chizish rejimi.")])

# ================= Robot =================
DIRS = {"YUQORIGA": (0, 1), "PASTGA": (0, -1), "CHAPGA": (-1, 0), "O‘NGGA": (1, 0)}


def robot(prog):
    x = y = 0
    seen = {(0, 0)}
    for cmd, n in prog:
        dx, dy = DIRS[cmd]
        for _ in range(n):
            x, y = x + dx, y + dy
            seen.add((x, y))
    return (x, y), seen


def ptxt(prog, rep=1):
    body = ", ".join(f"{c} {n}" if n > 1 else c for c, n in prog)
    return f"TAKRORLA {rep} [{body}]" if rep > 1 else body


def where(x, y):
    return f"{abs(x)} katak {'o‘ngda' if x >= 0 else 'chapda'}, {abs(y)} katak {'yuqorida' if y >= 0 else 'pastda'}"


def q_robot_pos(prog, rep=1, d="medium"):
    (x, y), _ = robot(prog * rep)
    right = where(x, y)
    wrong = [w for w in dict.fromkeys(where(*c) for c in [(y, x), (-x, -y), (x + 1, y), (x, y - 1), (-x, y), (x, -y), (x - 1, y + 1)]) if w != right][:3]
    return SQ(f"Robot katakli maydonda (devorsiz) {ptxt(prog, rep)} dasturini bajardi («YUQORIGA 3» — 3 katak). Boshlang‘ich katakka nisbatan qayerda to‘xtadi?",
              right, wrong, f"Gorizontal siljishlar yig‘indisi: {x}, vertikal: {y}.", d)


def q_robot_cells(prog, rep=1, d="medium"):
    _, seen = robot(prog * rep)
    return O(f"Robot har bir o‘tgan katagini (boshlang‘ich ham) bo‘yaydi. Dastur: {ptxt(prog, rep)}. Nechta turli katak bo‘yaladi?", len(seen),
             ["Robot yo‘lini chizib, takrorlangan kataklarni bir marta sanaymiz.", f"Turli kataklar: {len(seen)}."], d)


def q_robot_back(prog, d="hard"):
    (x, y), _ = robot(prog)
    return O(f"Robot {ptxt(prog)} dasturini bajardi. Boshlang‘ich katakka qaytish uchun eng kamida nechta bir katakli qadam kerak?", abs(x) + abs(y),
             [f"Siljish: x = {x}, y = {y}.", f"Qadamlar: |{x}| + |{y}| = {abs(x) + abs(y)}."], d)


t02 = tur("Robot ijrochisi", "hisob", [
    T("Siljishlarni qo‘shing",
      "Robot buyruqlari: YUQORIGA, PASTGA, CHAPGA, O‘NGGA (bitta katak), shartlar: «yuqori bo‘sh» va h.k. Devorsiz maydonda yakuniy joy — "
      "gorizontal siljishlar yig‘indisi (o‘ng +, chap −) va vertikal siljishlar yig‘indisi (yuqori +, past −). TAKRORLA n [ … ] — tana "
      "siljishi n ga ko‘paytiriladi. Labirint masalalarida har katakdan dasturni ijro etib, devorga urilmasdan boshlang‘ich katakka qaytishini "
      "tekshiring. Testda tez yo‘l: avval bir martalik tana siljishini toping."),
    Q("O‘NGGA 3, YUQORIGA 2, CHAPGA 1. Robot qayerda?", ["2 o‘ngda, 2 yuqorida", "3 o‘ngda, 2 yuqorida", "1 chapda, 2 yuqorida", "4 o‘ngda, 2 yuqorida"], 0,
      "To‘g‘ri: x = 3 − 1 = 2, y = 2."),
], [M("Vektor yig‘indisi", ["O‘ng/chap siljishlarni qo‘shing (x).", "Yuqori/past siljishlarni qo‘shing (y).", "TAKRORLA — tanani n ga ko‘paytiring."])],
    [q_robot_pos([("O‘NGGA", 3), ("YUQORIGA", 2), ("CHAPGA", 5)], d="easy"), q_robot_pos([("YUQORIGA", 2), ("O‘NGGA", 1)], 4),
     q_robot_pos([("PASTGA", 3), ("CHAPGA", 2), ("YUQORIGA", 1)], 3, "hard"), q_robot_cells([("O‘NGGA", 3), ("YUQORIGA", 2), ("CHAPGA", 3), ("PASTGA", 2)], d="medium"),
     q_robot_cells([("O‘NGGA", 1), ("YUQORIGA", 1)], 4, "medium"), q_robot_back([("O‘NGGA", 5), ("YUQORIGA", 3), ("CHAPGA", 2), ("PASTGA", 7)]),
     q_robot_back([("YUQORIGA", 4), ("O‘NGGA", 4), ("PASTGA", 1)], "medium"), q_robot_cells([("O‘NGGA", 4), ("CHAPGA", 2), ("YUQORIGA", 3)], d="easy"),
     SQ("«<Yuqori tomon bo‘sh> YUQORIGA» qanday bajariladi?", "yuqori bo‘sh ekan robot yuqoriga yuradi, devorga yetganda keyingi buyruqqa o‘tadi",
        ["robot bir marta yuqoriga yuradi", "robot devorni buzadi", "robot pastga qaytadi"], "Shartli takrorlash.", "medium"),
     q_robot_pos([("O‘NGGA", 2), ("PASTGA", 2), ("CHAPGA", 1)], 2, "medium"),
     q_robot_back([("CHAPGA", 3), ("PASTGA", 4), ("O‘NGGA", 6), ("YUQORIGA", 1)], "medium")])

# ================= Toshbaqa =================


def turtle(cmds):
    x = y = 0.0
    h = 90.0
    pen, segs, length = True, [], 0.0
    for c, v in cmds:
        if c in ("FD", "BK"):
            s = v if c == "FD" else -v
            nx, ny = x + s * math.cos(math.radians(h)), y + s * math.sin(math.radians(h))
            if pen:
                segs.append(((x, y), (nx, ny)))
                length += abs(v)
            x, y = nx, ny
        elif c == "RT":
            h -= v
        elif c == "LT":
            h += v
        elif c == "PU":
            pen = False
        elif c == "PD":
            pen = True
    return (round(x, 6), round(y, 6)), h % 360, length


def rep(n, body):
    return body * n


def ltxt(cmds):
    return " ".join(f"{c} {v}" if v is not None else c for c, v in cmds)


def q_dist(cmds, shown, d="medium"):
    (x, y), _, _ = turtle(cmds)
    dist = round(math.hypot(x, y), 6)
    ans = int(dist) if dist == int(dist) else str(round(dist, 2)).replace(".", ",")
    return O(f"Toshbaqa (boshida yuqoriga qaragan) {shown} buyruqlarini bajardi. Boshlang‘ich nuqtadan qanday masofada to‘xtadi?", ans,
             [f"Yakuniy nuqta: ({x:g}; {y:g}).", f"Masofa: √({x:g}² + {y:g}²) = {ans}."], d)


def q_len(cmds, shown, d="medium"):
    _, _, L = turtle(cmds)
    return O(f"Toshbaqa {shown} buyruqlarini bajardi. Chizilgan chiziqlar uzunliklari yig‘indisi?", int(L), ["Qalam tushirilgan holatdagi FD/BK masofalarini qo‘shamiz.", f"Jami: {int(L)}."], d)


def q_heading(cmds, shown, d="easy"):
    _, h, _ = turtle(cmds)
    turn = (90 - h) % 360
    return O(f"Toshbaqa {shown} buyruqlarini bajardi. Boshlang‘ich yo‘nalishdan o‘ngga necha gradusga burilgan (0 dan 359 gacha)?", int(round(turn)),
             ["RT ni qo‘shamiz, LT ni ayiramiz, 360 ga bo‘lib qoldiqni olamiz.", f"Javob: {int(round(turn))}°."], d)


t03 = tur("Toshbaqa (LOGO): asosiy buyruqlar", "hisob", [
    T("Yo‘nalishni kuzating",
      "Toshbaqa boshida yuqoriga qaragan. FD a — qaragan tomonga a birlik, BK a — teskari tomonga; RT k — o‘ngga k°, LT k — chapga. "
      "To‘g‘ri burchakli yo‘llarda yakuniy nuqta — gorizontal va vertikal siljishlar; masofa — Pifagor: √(x² + y²). Burilishlar yig‘indisi: "
      "RT +, LT −, 360 ga qoldiq. PU dan keyingi yurish chizilmaydi. Testda tez yo‘l: har FD dan oldin yo‘nalishni (yuqori/o‘ng/past/chap) yozib boring."),
    Q("FD 30 RT 90 FD 40. Boshlang‘ich nuqtadan masofa?", ["50", "70", "10", "35"], 0, "To‘g‘ri: √(30² + 40²) = 50."),
], [M("Yo‘nalishlar jadvali", ["Har buyruqdan keyingi yo‘nalishni yozing.", "FD/BK larni x va y siljishlarga ajrating.", "Masofa — Pifagor; uzunlik — qalam tushgan yo‘llar yig‘indisi."])],
    [q_dist([("FD", 30), ("RT", 90), ("FD", 40)], "FD 30 RT 90 FD 40", "easy"), q_dist([("FD", 60), ("RT", 90), ("FD", 80)], "FD 60 RT 90 FD 80"),
     q_dist([("FD", 50), ("RT", 90), ("FD", 24), ("RT", 90), ("FD", 18)], "FD 50 RT 90 FD 24 RT 90 FD 18", "medium"),
     q_dist([("FD", 10), ("LT", 90), ("FD", 10), ("LT", 90), ("FD", 10)], "FD 10 LT 90 FD 10 LT 90 FD 10", "easy"),
     q_len([("FD", 40), ("PU", None), ("FD", 20), ("PD", None), ("RT", 90), ("FD", 30)], "FD 40 PU FD 20 PD RT 90 FD 30", "medium"),
     q_heading([("RT", 90), ("RT", 45), ("LT", 30), ("RT", 120)], "RT 90 RT 45 LT 30 RT 120"), q_heading([("LT", 90), ("LT", 90), ("RT", 45)], "LT 90 LT 90 RT 45", "medium"),
     q_dist([("FD", 70), ("BK", 30), ("RT", 90), ("FD", 30)], "FD 70 BK 30 RT 90 FD 30", "medium"),
     q_len([("FD", 25), ("RT", 90), ("BK", 25), ("PU", None), ("LT", 90), ("FD", 50)], "FD 25 RT 90 BK 25 PU LT 90 FD 50", "hard"),
     q_dist([("RT", 90), ("FD", 5), ("LT", 90), ("FD", 12)], "RT 90 FD 5 LT 90 FD 12", "medium"),
     q_heading([("RT", 200), ("RT", 250)], "RT 200 RT 250", "medium")])


def q_poly(n, a, d="medium"):
    return O(f"REPEAT {n} [FD {a} RT {360 // n}] buyrug‘i qanday shakl chizadi? Uning perimetrini toping.", n * a,
             [f"{n} marta {360 // n}° burilish — jami 360°: muntazam {n}-burchak.", f"Perimetr: {n} · {a} = {n * a}."], d)


def q_sides(k, d="medium"):
    n = 360 // math.gcd(360, k)
    return O(f"REPEAT 20 [FD 50 RT {k}] buyrug‘ida toshbaqa birinchi marta boshlang‘ich nuqtaga necha tomondan keyin qaytadi (chizilgan shakl necha tomonli)?", n,
             [f"Har tomondan keyin {k}° burilish; jami burilish 360° ga karrali bo‘lganda qaytadi.", f"n = 360 / EKUB(360, {k}) = {n}."], d)


t04 = tur("LOGO: REPEAT va muntazam ko‘pburchaklar", "hisob", [
    T("360 / n",
      "Muntazam n-burchak: REPEAT n [FD a RT 360/n]. Tashqi burilish burchagi 360/n (uchburchak 120°, kvadrat 90°, oltiburchak 60°); ichki burchak "
      "180 − 360/n. Perimetr n · a. Agar burilish k° bo‘lsa va 360 ga bo‘linmasa, toshbaqa n = 360/EKUB(360, k) tomondan keyin qaytadi "
      "(masalan, 144° — besh qirrali yulduz). Testda tez yo‘l: REPEAT soni × burilish = 360 bo‘lsa — yopiq muntazam ko‘pburchak."),
    Q("Oltiburchak chizish uchun burilish burchagi?", ["60", "120", "90", "45"], 0, "To‘g‘ri: 360 / 6 = 60."),
], [M("Formulalar", ["Tashqi burchak = 360 / n.", "Ichki burchak = 180 − 360 / n.", "Perimetr = n · a."])],
    [q_poly(3, 50, "easy"), q_poly(6, 30), q_poly(8, 25), q_poly(5, 40), q_sides(144, "hard"), q_sides(72, "medium"), q_sides(40, "medium"),
     O("Muntazam to‘qqizburchak chizish uchun RT burchagi?", 40, ["360 / 9 = 40."], "easy"),
     O("Muntazam o‘nburchakning ichki burchagi necha gradus?", 144, ["Tashqi: 360 / 10 = 36.", "Ichki: 180 − 36 = 144."], "medium"),
     SQ("REPEAT 3 [FD 40 RT 90 FD 40 RT 90] qanday shakl chizadi?", "kvadrat (ustma-ust chiziladi)", ["uchburchak", "oltiburchak", "to‘g‘ri chiziq"],
        "Har takror 180° buriladi: 2 takror — kvadrat; 3-si birinchi yarmini qayta chizadi.", "hard"),
     O("REPEAT 12 [FD 10 RT 30] chizgan shakl perimetri?", 120, ["12 · 10 = 120 (muntazam 12-burchak)."], "easy")])


def nested_len(outer, inner, a):
    return outer * inner * a


t05 = tur("Ichma-ich REPEAT va shakldan buyruqni topish", "hisob", [
    T("Ichki shakl × burish",
      "REPEAT m [REPEAT n [FD a RT 360/n] RT k] — n-burchak m marta chiziladi, har safar k° burilib (gul naqsh). m · k = 360 bo‘lsa naqsh "
      "to‘liq aylana bo‘ylab tekis taqsimlanadi. Chizilgan kesmalar soni m · n, yo‘l uzunligi m · n · a. Shakldan buyruq topish: ichki "
      "ko‘pburchakni (necha tomon, burchak 360/n) va nusxalar sonini (m = 360/k) aniqlang. Testda tez yo‘l: tashqi burish × tashqi REPEAT = 360 ni tekshiring."),
    Q("REPEAT 6 [REPEAT 3 [FD 20 RT 120] RT 60] da nechta uchburchak?", ["6", "3", "18", "2"], 0, "To‘g‘ri: tashqi REPEAT 6 — 6 ta uchburchak."),
], [M("Ikki daraja", ["Ichki REPEAT — qaysi ko‘pburchak (n va 360/n).", "Tashqi REPEAT — nechta nusxa, burish k.", "m · k = 360 — to‘liq gul."])],
    [O("REPEAT 8 [REPEAT 4 [FD 50 LT 90] RT 45] chizganda toshbaqa jami qancha masofa yuradi?", nested_len(8, 4, 50), ["8 · 4 · 50 = 1600."], "medium"),
     O("REPEAT 5 [REPEAT 3 [FD 30 RT 120] RT 72] da nechta kesma chiziladi (ustma-ust tushganini alohida sanang)?", 15, ["5 · 3 = 15."], "easy"),
     O("REPEAT m [REPEAT 6 [FD 10 RT 60] RT 30] gul naqsh to‘liq aylanasi uchun m qanday?", 12, ["m · 30 = 360.", "m = 12."], "medium"),
     O("REPEAT 10 [REPEAT 4 [FD 20 RT 90] RT k] naqsh to‘liq aylana bo‘ylab tekis taqsimlanishi uchun k necha gradus?", 36, ["10 · k = 360.", "k = 36."], "medium"),
     SQ("8 ta kvadratdan iborat gul (har kvadrat oldingisidan 45° burilgan, tomoni 50) qaysi buyruq bilan chiziladi?", "REPEAT 8 [REPEAT 4 [FD 50 LT 90] RT 45]",
        ["REPEAT 8 [REPEAT 4 [FD 50 LT 45] RT 90]", "REPEAT 4 [REPEAT 8 [FD 50 LT 90] RT 45]", "REPEAT 8 [REPEAT 4 [FD 50 LT 90]] RT 45"],
        "Ichki — kvadrat (4 × 90°), tashqi — 8 × 45° = 360°.", "medium"),
     SQ("6 ta muntazam uchburchakdan iborat naqsh (har biri 60° burilgan) qaysi buyruq?", "REPEAT 6 [REPEAT 3 [FD 40 RT 120] RT 60]",
        ["REPEAT 6 [REPEAT 3 [FD 40 RT 60] RT 120]", "REPEAT 3 [REPEAT 6 [FD 40 RT 120] RT 60]", "REPEAT 6 [REPEAT 3 [FD 40 RT 120]] RT 60"], "Ichki — uchburchak (120°), tashqi 6 × 60°.", "medium"),
     O("REPEAT 4 [REPEAT 5 [FD 10 RT 72] RT 90] chizganda toshbaqa jami necha gradus o‘ngga buriladi?", 4 * (5 * 72 + 90), ["Ichki: 5 · 72 = 360; tashqi burish 90.", "4 · (360 + 90) = 1800."], "hard"),
     O("REPEAT 3 [REPEAT 4 [FD 15 RT 90] RT 120] da nechta kvadrat chiziladi?", 3, ["Tashqi REPEAT 3."], "easy"),
     O("REPEAT 12 [REPEAT 2 [FD 40 RT 90 FD 20 RT 90] RT 30] chizganda yo‘l uzunligi?", 12 * 2 * 60, ["Ichki: 2 · (40 + 20) = 120.", "12 · 120 = 1440."], "medium"),
     SQ("REPEAT 36 [REPEAT 4 [FD 30 RT 90] RT 10] qanday naqsh hosil qiladi?", "36 ta kvadratdan iborat aylana naqsh", ["bitta katta kvadrat", "36 burchakli ko‘pburchak", "to‘g‘ri chiziq"],
        "36 · 10 = 360 — kvadratlar aylana bo‘ylab.", "medium"),
     O("REPEAT 9 [REPEAT 3 [FD 25 RT 120] RT 40] da nechta uchburchak chiziladi?", 9, ["Tashqi REPEAT 9 (9 · 40 = 360)."], "easy")])


def rect_points(a, b):
    return (a - 1) * (b - 1)


t06 = tur("Toshbaqa: perimetr, yuz va nuqtalar soni", "hisob", [
    T("To‘rtburchak: a · b va (a − 1)(b − 1)",
      "REPEAT 2 [FD a RT 90 FD b RT 90] — a × b to‘g‘ri to‘rtburchak: perimetr 2(a + b), yuz a · b. Butun koordinatali nuqtalar: chiziq ustida "
      "2(a + b), ichida (chegarasiz) (a − 1)(b − 1), chegarasi bilan (a + 1)(b + 1). Kvadrat uchun a = b. Testda tez yo‘l: avval shakl "
      "o‘lchamlarini buyruqdan o‘qing, keyin formulani qo‘llang."),
    Q("REPEAT 2 [FD 4 RT 90 FD 3 RT 90]: ichidagi butun nuqtalar (chegarasiz)?", ["6", "12", "20", "14"], 0, "To‘g‘ri: (4 − 1)(3 − 1) = 6."),
], [M("Formulalar", ["O‘lchamlar: a va b.", "Yuz a · b, perimetr 2(a + b).", "Ichki nuqtalar (a − 1)(b − 1); chegara bilan (a + 1)(b + 1)."])],
    [O("REPEAT 2 [FD 12 RT 90 FD 7 RT 90] chizgan shakl yuzi?", 84, ["12 · 7 = 84."], "easy"),
     O("REPEAT 4 [FD 9 RT 90] chizgan kvadrat ichidagi butun koordinatali nuqtalar soni (chegaradagilar hisobga olinmaydi)?", rect_points(9, 9), ["(9 − 1)² = 64."], "medium"),
     O("REPEAT 2 [FD 10 RT 90 FD 6 RT 90] chizgan shakl ichida va chegarasida jami nechta butun nuqta?", 11 * 7, ["(10 + 1)(6 + 1) = 77."], "medium"),
     O("REPEAT 2 [FD 15 RT 90 FD 8 RT 90] perimetri?", 46, ["2 · (15 + 8) = 46."], "easy"),
     O("REPEAT 2 [FD 20 RT 90 FD 5 RT 90] ichidagi butun nuqtalar (chegarasiz)?", rect_points(20, 5), ["19 · 4 = 76."], "medium"),
     O("REPEAT 4 [FD 6 RT 90] chizgan kvadrat chegarasidagi butun nuqtalar soni?", 24, ["Perimetr bo‘ylab: 4 · 6 = 24."], "medium"),
     O("Toshbaqa REPEAT 2 [FD 8 RT 90 FD 3 RT 90] ni chizdi, keyin REPEAT 2 [FD 3 RT 90 FD 8 RT 90] ni ham shu nuqtadan. Ikkala shakl birlashmasining yuzi?", 8 * 3 + 3 * 8 - 3 * 3,
       ["Birinchisi yuqoriga 8, o‘ngga 3; ikkinchisi yuqoriga 3, o‘ngga 8.", "Kesishma 3 × 3: 24 + 24 − 9 = 39."], "hard"),
     O("Kvadrat yuzi 49. U REPEAT 4 [FD a RT 90] bilan chizilgan. a = ?", 7, ["a² = 49.", "a = 7."], "easy"),
     O("REPEAT 2 [FD 5 RT 90 FD 5 RT 90] REPEAT 2 [FD 10 RT 90 FD 10 RT 90] (ikkalasi bir nuqtadan). Katta kvadratning kichigidan tashqaridagi qismi yuzi?", 100 - 25,
       ["Kichik kvadrat katta kvadrat ichida (bir burchakdan).", "100 − 25 = 75."], "medium"),
     O("REPEAT 2 [FD 7 RT 90 FD 4 RT 90] ichidagi (chegarasiz) butun nuqtalar?", rect_points(7, 4), ["6 · 3 = 18."], "easy"),
     O("REPEAT 3 [FD 30 RT 120] chizgan uchburchak perimetri?", 90, ["3 · 30 = 90."], "easy")])

# ================= Chizuvchi va Muharrir =================


def editor(s, rules, maxit=10000):
    """Muharrir: «topildi(v)» ekan, birinchi qoida bo'yicha birinchi uchragan joyni almashtir."""
    for _ in range(maxit):
        for v, w in rules:
            if v in s:
                s = s.replace(v, w, 1)
                break
        else:
            return s
    raise AssertionError("cheksiz")


def rtxt(rules):
    return "; ".join(f"agar topildi({v}) bo‘lsa almashtir({v}, {w})" for v, w in rules)


def q_editor(s, rules, ask="len", d="hard"):
    r = editor(s, rules)
    if ask == "len":
        return O(f"Muharrir ijrochisi «{s}» satriga dasturni qo‘llaydi: toki shartlardan biri bajarilar ekan — {rtxt(rules)} (har aylanishda birinchi mos qoida, birinchi uchragan joy). "
                 "Natijada satr uzunligi qancha?", len(r), [f"Almashtirishlarni ketma-ket bajaramiz.", f"Natija: «{r}», uzunligi {len(r)}."], d)
    if ask == "count1":
        return O(f"Muharrir «{s}» satriga dasturni qo‘llaydi: toki shartlardan biri bajarilar ekan — {rtxt(rules)}. Natijadagi «1» lar soni?", r.count("1"),
                 [f"Natija: «{r}».", f"«1» lar: {r.count('1')}."], d)
    return O(f"Muharrir «{s}» satriga dasturni qo‘llaydi: toki shartlardan biri bajarilar ekan — {rtxt(rules)}. Natija satrini yozing.", r,
             [f"Ketma-ket almashtirishlar natijasi: «{r}»."], d, hint="Satrni kiriting")


def q_draw(moves, rep=1, pre=(), d="medium"):
    x = sum(a for a, _ in pre) + rep * sum(a for a, _ in moves)
    y = sum(b for _, b in pre) + rep * sum(b for _, b in moves)
    body = " ".join(f"Siljit({a}, {b})" for a, b in moves)
    prog = (" ".join(f"Siljit({a}, {b})" for a, b in pre) + " " if pre else "") + (f"Takrorla {rep} [{body}]" if rep > 1 else body)
    return O(f"Chizuvchi (0, 0) nuqtadan {prog} dasturini bajardi. Oxirgi nuqtaning x va y koordinatalari yig‘indisi?", x + y,
             [f"x = {x}, y = {y}.", f"x + y = {x + y}."], d)


t07 = tur("Chizuvchi va Muharrir ijrochilari", "hisob", [
    T("Vektorlar va satr almashtirish",
      "Chizuvchi: Siljit(a, b) — nuqtani (x, y) dan (x + a, y + b) ga ko‘chiradi; Takrorla n [ … ] — tana siljishi n marta qo‘shiladi; "
      "oxirgi nuqta — barcha siljishlar yig‘indisi. Muharrir: almashtir(v, w) — satrdagi birinchi v ni w bilan almashtiradi; topildi(v) — v "
      "satrda bormi. «Toki … ekan» siklida qoidalar har safar yuqoridan tekshiriladi. Testda tez yo‘l: Muharrirda satr uzunligi yoki belgilar "
      "soni har almashtirishda qanday o‘zgarishini hisoblang — hammasini yozib chiqish shart emas."),
    Q("Siljit(2, 3) Siljit(−1, 4). Oxirgi nuqta?", ["(1, 7)", "(3, 7)", "(1, −1)", "(2, 3)"], 0, "To‘g‘ri: (2 − 1, 3 + 4)."),
], [M("Chizuvchi", ["Tana siljishlarini qo‘shing.", "Takrorlar soniga ko‘paytiring.", "Tashqi buyruqlarni qo‘shing."]),
    M("Muharrir", ["Har aylanishda birinchi mos qoidani toping.", "Birinchi uchragan joyni almashtiring.", "Hech qoida mos kelmaguncha davom eting."])],
    [q_draw([(3, -1), (-1, 2)], 5), q_draw([(2, 2), (-3, 1)], 4, pre=((1, 1),)), q_draw([(1, -2)], 7, pre=((-3, 5),), d="easy"),
     q_draw([(4, 1), (-2, -3), (1, 1)], 3, d="medium"),
     q_editor("1" * 20, [("111", "2"), ("22", "1")], "len"), q_editor("1" * 15, [("11", "2"), ("222", "1")], "res", "medium"),
     q_editor("2" * 10 + "1" * 5, [("21", "12"), ("11", "2")], "len"), q_editor("1" * 30, [("111", "22"), ("222", "1")], "count1"),
     q_editor("12" * 5, [("12", "21"), ("211", "1")], "len", "medium"),
     O("Chizuvchi Takrorla n [Siljit(3, 2) Siljit(−1, −1)] ni bajarib (0, 0) dan (10, 5) ga keldi. n = ?", 5, ["Bir takror: (2, 1).", "n · 2 = 10 → n = 5."], "medium"),
     q_editor("3" * 12, [("33", "4"), ("44", "3")], "res", "medium")])

ATT = {
    "4.2.3.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Toshbaqa ijrochisida chapga burilish buyrug‘i qaysi?", "LT (left turn)", ["RT (right turn)", "FD (forward)", "PU (pen up)"], "LT — chapga, RT — o‘ngga.", "easy")),
    # 19493 / 18369 (Attestatsiya 2024-10, 2026-04) — labirint rasmli; devorsiz maydon varianti
    "4.2.3.02": A("Attestatsiyaga o‘xshash savol", 0, q_robot_pos([("PASTGA", 2), ("CHAPGA", 3), ("YUQORIGA", 4), ("O‘NGGA", 1)], d="medium")),
    "4.2.3.03": A("Attestatsiyaga o‘xshash savol", 0, q_dist([("FD", 90), ("RT", 90), ("FD", 120)], "FD 90 RT 90 FD 120", "easy")),
    # 18367 (Attestatsiya 2026-04) — rasmli; matnli muntazam ko'pburchak varianti
    "4.2.3.04": A("Attestatsiyaga o‘xshash savol", 0, q_poly(4, 40, "easy")),
    # 19523 (Attestatsiya 2026-10)
    "4.2.3.05": A("Attestatsiya, 2026-oktabr", 0, SQ("LOGO. Shakl: 8 ta kvadrat (tomoni 50), har biri oldingisidan 45° burilgan holda bir nuqta atrofida joylashgan. Shaklni hosil qiladigan buyruqni aniqlang.",
                                                     "REPEAT 8 [REPEAT 4 [FD 50 LEFT 90] RIGHT 45]", ["REPEAT 8 [REPEAT 4 [FD 50 LEFT 45] RIGHT 90]",
                                                                                                    "REPEAT 4 [REPEAT 8 [FD 50 LEFT 90] RIGHT 45]",
                                                                                                    "REPEAT 8 [REPEAT 4 [FD 50 LEFT 90]] RIGHT 45"],
                                                     "Ichki — kvadrat (4 × 90°); tashqi — 8 nusxa, 8 × 45° = 360°.", "medium")),
    "4.2.3.06": A("Attestatsiyaga o‘xshash savol", 0, O("REPEAT 2 [FD 8 RT 90 FD 5 RT 90] chizgan shakl ichidagi (chegarasiz) butun koordinatali nuqtalar soni?", rect_points(8, 5),
                                                        ["(8 − 1)(5 − 1) = 28."], "medium")),
    "4.2.3.07": A("Attestatsiyaga o‘xshash savol", 0, q_draw([(2, -1), (-1, 3)], 6, d="medium")),
}

if __name__ == "__main__":
    yoz("4.2.3", [(f"4.2.3.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07], 1)], ATT)

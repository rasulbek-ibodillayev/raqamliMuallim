"""4.2.3 Ijrochilar (Robot, LOGO toshbaqasi, Chizuvchi) — moslashtirish va ko'p javobli savollar (natijalar hisoblanadi)."""
import math

from savol_xil_yordam import K, KX, M, add

DIRS = {"YUQORIGA": (0, 1), "PASTGA": (0, -1), "O‘NGGA": (1, 0), "CHAPGA": (-1, 0)}


def robot(prog):
    x = y = 0
    for cmd, n in prog:
        dx, dy = DIRS[cmd]
        x, y = x + dx * n, y + dy * n
    return x, y


def where(p):
    x, y = p
    parts = []
    if x:
        parts.append(f"{abs(x)} katak {'o‘ngda' if x > 0 else 'chapda'}")
    if y:
        parts.append(f"{abs(y)} katak {'yuqorida' if y > 0 else 'pastda'}")
    return ", ".join(parts) or "boshlang‘ich katakda"


def ptxt(prog):
    return ", ".join(f"{c} {n}" for c, n in prog)


ROB = [[("O‘NGGA", 3), ("YUQORIGA", 2), ("CHAPGA", 5)], [("YUQORIGA", 4), ("PASTGA", 1), ("O‘NGGA", 2)],
       [("PASTGA", 3), ("CHAPGA", 1), ("YUQORIGA", 3)], [("O‘NGGA", 2), ("CHAPGA", 2), ("YUQORIGA", 1), ("PASTGA", 1)]]
assert len({where(robot(p)) for p in ROB}) == len(ROB)


def turtle(cmds):
    """Toshbaqa boshida yuqoriga qaragan; FD n, RT a, LT a. Natija — (x, y)."""
    x = y = 0.0
    h = 90.0
    for c, v in cmds:
        if c == "FD":
            x, y = x + v * math.cos(math.radians(h)), y + v * math.sin(math.radians(h))
        elif c == "RT":
            h -= v
        else:
            h += v
    return round(x, 6), round(y, 6)


def ttxt(cmds):
    return " ".join(f"{c} {v}" for c, v in cmds)


TUR = [[("FD", 30), ("RT", 90), ("FD", 40)], [("FD", 60), ("RT", 90), ("FD", 80)], [("FD", 5), ("RT", 90), ("FD", 12)],
       [("FD", 8), ("LT", 90), ("FD", 6)]]
DST = [math.hypot(*turtle(c)) for c in TUR]
assert len({round(d, 6) for d in DST}) == len(DST) and all(d == int(d) for d in DST)

POLY = [(3, 120, "muntazam uchburchak"), (4, 90, "kvadrat"), (5, 72, "muntazam beshburchak"), (6, 60, "muntazam oltiburchak"),
        (8, 45, "muntazam sakkizburchak")]


def drawer(start, prog):
    x, y = start
    for dx, dy in prog:
        x, y = x + dx, y + dy
    return x, y


QS = {
    "4.2.3.01": [
        M(0, "LOGO buyrug‘ini vazifasi bilan moslashtiring.", [
            ("FD 50", "50 birlik oldinga yuradi"), ("BK 50", "50 birlik orqaga yuradi"), ("RT 90", "90° o‘ngga buriladi"),
            ("LT 45", "45° chapga buriladi"), ("PU", "patni ko‘taradi (iz qoldirmaydi)"), ("PD", "patni tushiradi (iz qoldiradi)")],
            ["FD — forward, BK — back, RT — right, LT — left.", "PU — pen up, PD — pen down."], difficulty="easy"),
        K(0, "Qaysi buyruqlar toshbaqani siljitadi (joyini o‘zgartiradi)? Barcha to‘g‘ri javoblarni belgilang.",
          ["FD 30", "BK 20", "REPEAT 2 [FD 10]", "RT 90", "PU"], [0, 1, 2],
          ["Burilish va pat buyruqlari joyni o‘zgartirmaydi.", "FD va BK — siljish."]),
    ],
    "4.2.3.02": [
        M(0, "Robot katakli maydonda (devorsiz) dasturni bajardi («YUQORIGA 3» — 3 katak). Dasturni oxirgi joy bilan moslashtiring.",
          [(ptxt(p), where(robot(p))) for p in ROB],
          ["Gorizontal va vertikal siljishlarni alohida qo‘shing.", "O‘ng — plus, chap — minus; yuqori — plus, past — minus."]),
        KX(0, "Robot boshlang‘ich katakka qaytadigan dasturlarni belgilang. Barcha to‘g‘ri javoblarni belgilang.",
           [(ptxt(p), robot(p) == (0, 0)) for p in
            [[("O‘NGGA", 2), ("CHAPGA", 2)], [("YUQORIGA", 3), ("O‘NGGA", 1), ("PASTGA", 3), ("CHAPGA", 1)],
             [("CHAPGA", 4), ("O‘NGGA", 4), ("YUQORIGA", 1), ("PASTGA", 1)], [("O‘NGGA", 3), ("CHAPGA", 2)],
             [("YUQORIGA", 2), ("PASTGA", 3)]]],
           ["Yuqori = past va o‘ng = chap bo‘lsa, robot joyiga qaytadi.", "Har yo‘nalish bo‘yicha yig‘indini tekshiring."]),
    ],
    "4.2.3.03": [
        M(0, "Toshbaqa (boshida yuqoriga qaragan) buyruqlarni bajardi. Buyruqlarni boshlang‘ich nuqtagacha masofa bilan moslashtiring.",
          [(ttxt(c), str(int(d))) for c, d in zip(TUR, DST)],
          ["Toshbaqa to‘g‘ri burchak bo‘ylab yurdi — masofa gipotenuza.", "√(30² + 40²) = 50."]),
        KX(0, "Toshbaqa (boshida yuqoriga qaragan) FD 30 RT 90 FD 40 buyruqlarini bajardi. Qaysi tasdiqlar to‘g‘ri? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [("toshbaqa o‘ngga qarab turibdi", True), ("boshlang‘ich nuqtadan masofa 50", True), ("toshbaqa 70 birlik yo‘l bosdi", True),
            ("toshbaqa yuqoriga qarab turibdi", False), ("boshlang‘ich nuqtadan masofa 70", False)],
           ["RT 90 dan keyin toshbaqa o‘ngga qaraydi.", "Yo‘l — 30 + 40 = 70, masofa — 50."]),
    ],
    "4.2.3.04": [
        M(0, "REPEAT n [FD 50 RT a] buyrug‘idagi n va a ni chiziladigan shakl bilan moslashtiring.",
          [(f"REPEAT {n} [FD 50 RT {a}]", name) for n, a, name in POLY],
          ["Muntazam n-burchak uchun burilish burchagi 360 / n.", "n · a = 360 bo‘lishi kerak."]),
        KX(0, "Qaysi buyruqlar yopiq muntazam ko‘pburchak chizadi? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"REPEAT {n} [FD 40 RT {a}]", n * a == 360) for n, a in ((5, 72), (9, 40), (10, 36), (6, 50), (4, 80))],
           ["Burilishlar yig‘indisi 360° bo‘lsa, toshbaqa boshlang‘ich holatga qaytadi.", "n · a = 360 ni tekshiring."]),
    ],
    "4.2.3.05": [
        M(0, "Naqshni uni chizadigan buyruq bilan moslashtiring.", [
            ("8 ta kvadrat (har biri 45° burilgan)", "REPEAT 8 [REPEAT 4 [FD 50 RT 90] RT 45]"),
            ("6 ta muntazam uchburchak (har biri 60° burilgan)", "REPEAT 6 [REPEAT 3 [FD 40 RT 120] RT 60]"),
            ("12 ta kvadrat (har biri 30° burilgan)", "REPEAT 12 [REPEAT 4 [FD 30 RT 90] RT 30]"),
            ("5 ta muntazam oltiburchak (har biri 72° burilgan)", "REPEAT 5 [REPEAT 6 [FD 20 RT 60] RT 72]")],
            ["Ichki REPEAT — bitta shakl, tashqi REPEAT — shakllar soni.", "Tashqi burilish = 360 / shakllar soni."]),
        KX(0, "REPEAT 8 [REPEAT 4 [FD 50 RT 90] RT 45] haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("8 ta kvadrat chiziladi", True), ("FD 50 jami 32 marta bajariladi", 8 * 4 == 32), ("toshbaqa jami 360° + 8·360° buriladi", True),
            ("kvadrat tomoni 45", False), ("FD 50 jami 12 marta bajariladi", False)],
           ["Ichki sikl 4 marta, tashqi 8 marta — jami 32 ta FD.", "Har kvadratda 360°, yana 8 · 45° = 360°."]),
    ],
    "4.2.3.06": [
        M(0, "Shaklni uning yuzi bilan moslashtiring.", [
            ("REPEAT 2 [FD 12 RT 90 FD 7 RT 90]", str(12 * 7)), ("REPEAT 4 [FD 9 RT 90]", str(9 * 9)),
            ("REPEAT 2 [FD 5 RT 90 FD 20 RT 90]", str(5 * 20)), ("REPEAT 4 [FD 6 RT 90]", str(6 * 6))],
            ["REPEAT 2 [FD a RT 90 FD b RT 90] — a × b to‘g‘ri to‘rtburchak.", "Kvadrat yuzi — tomon kvadrati."]),
        KX(0, "REPEAT 2 [FD 12 RT 90 FD 7 RT 90] shakli haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("perimetri 38", 2 * (12 + 7) == 38), ("yuzi 84", 12 * 7 == 84), ("ichidagi butun nuqtalar soni 66", (12 - 1) * (7 - 1) == 66),
            ("perimetri 19", False), ("bu kvadrat", False)],
           ["P = 2(a + b), S = a · b.", "Ichki nuqtalar: (a − 1)(b − 1)."]),
    ],
    "4.2.3.07": [
        M(0, "Chizuvchi (0, 0) nuqtadan dasturni bajardi. Dasturni oxirgi nuqta bilan moslashtiring.",
          [(t, str(drawer((0, 0), p))) for t, p in [
              ("Takrorla 3 [Siljit(2, 1)]", [(2, 1)] * 3), ("Takrorla 2 [Siljit(3, −1) Siljit(−1, 2)]", [(3, -1), (-1, 2)] * 2),
              ("Siljit(1, 1) Takrorla 2 [Siljit(−2, 3)]", [(1, 1)] + [(-2, 3)] * 2), ("Takrorla 4 [Siljit(1, −2)]", [(1, -2)] * 4)]],
          ["Har siljishni koordinatalarga qo‘shing.", "Takrorla n — siljish n marta: (n·dx, n·dy)."]),
        KX(0, "Chizuvchi (0, 0) dan qaysi dasturlarni bajarib (4, 2) nuqtaga keladi? Barcha to‘g‘ri javoblarni belgilang.",
           [(t, drawer((0, 0), p) == (4, 2)) for t, p in [
               ("Takrorla 2 [Siljit(2, 1)]", [(2, 1)] * 2), ("Siljit(4, 0) Siljit(0, 2)", [(4, 0), (0, 2)]),
               ("Takrorla 2 [Siljit(3, 2) Siljit(−1, −1)]", [(3, 2), (-1, -1)] * 2), ("Takrorla 4 [Siljit(1, 1)]", [(1, 1)] * 4),
               ("Siljit(2, 2) Siljit(2, 2)", [(2, 2)] * 2)]],
           ["Har dastur uchun x va y siljishlarni yig‘ing.", "Natija aynan (4, 2) bo‘lishi kerak."]),
    ],
}

if __name__ == "__main__":
    add("4.2.3", QS)

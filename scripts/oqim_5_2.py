"""5.2 «Scratch» dars oqimi: app/content/oqim/5.2.json.

Haqiqiy savollar (08.12 tahlili: 28 ta) asosan rasmli skriptlar; skriptlar data.scratch (pleyerda Scratch bloklari bo'lib
chiziladi) bilan beriladi. Spraytning harakati, o'zgaruvchilar va qalam chizig'i kod bilan hisoblanadi. Manbadagi kalit
xatosi: 17973 (go to 0;100 → 100;100 → 0;0 → 100;0) — chizilgan shakl Z (manbada N).
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_2.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, SQ, T, TB, bilim, tur, yoz  # noqa: E402


def lines_of(ops, ind=0):
    p, out = "  " * ind, []
    for op in ops:
        k = op[0]
        if k == "goto":
            out.append(f"{p}harakat: x: [{op[1]}] y: [{op[2]}] ga o‘t")
        elif k == "dir":
            out.append(f"{p}harakat: [{op[1]}] yo‘nalishga buril")
        elif k == "move":
            out.append(f"{p}harakat: [{op[1]}] qadam yur")
        elif k == "turn":
            out.append(f"{p}harakat: {'o‘ngga' if op[1] > 0 else 'chapga'} [{abs(op[1])}] gradus buril")
        elif k == "chx":
            out.append(f"{p}harakat: x ni [{op[1]}] ga o‘zgartir")
        elif k == "chy":
            out.append(f"{p}harakat: y ni [{op[1]}] ga o‘zgartir")
        elif k == "pd":
            out.append(f"{p}qalam: qalamni tushir")
        elif k == "pu":
            out.append(f"{p}qalam: qalamni ko‘tar")
        elif k == "repeat":
            out.append(f"{p}boshqaruv: [{op[1]}] marta takrorla")
            out += lines_of(op[2], ind + 1)
    return out


def run(ops, st=None):
    st = st or {"x": 0.0, "y": 0.0, "d": 90.0, "pen": False, "path": []}
    for op in ops:
        k = op[0]
        if k == "goto":
            if st["pen"]:
                st["path"].append(((st["x"], st["y"]), (op[1], op[2])))
            st["x"], st["y"] = float(op[1]), float(op[2])
        elif k == "dir":
            st["d"] = float(op[1])
        elif k == "move":
            nx = st["x"] + op[1] * math.sin(math.radians(st["d"]))
            ny = st["y"] + op[1] * math.cos(math.radians(st["d"]))
            if st["pen"]:
                st["path"].append(((st["x"], st["y"]), (nx, ny)))
            st["x"], st["y"] = nx, ny
        elif k == "turn":
            st["d"] = (st["d"] + op[1]) % 360
        elif k == "chx":
            st["x"] += op[1]
        elif k == "chy":
            st["y"] += op[1]
        elif k == "pd":
            st["pen"] = True
        elif k == "pu":
            st["pen"] = False
        elif k == "repeat":
            for _ in range(op[1]):
                run(op[2], st)
    return st


def scr(q, ops, head="voqea: bayroq bosilganda", extra=()):
    q["data"] = {**q["data"], "scratch": "\n".join([head, *lines_of(ops), *extra])}
    return q


def xy(st):
    return round(st["x"]), round(st["y"])


def q_pos(ops, start="x = 0, y = 0, yo‘nalish 90° (o‘ngga)", d="medium"):
    st = run([("goto", 0, 0), ("dir", 90)] + ops)
    x, y = xy(st)
    right = f"x = {x}, y = {y}"
    wrong = [w for w in dict.fromkeys([f"x = {y}, y = {x}", f"x = {-x}, y = {y}", f"x = {x}, y = {-y}", f"x = {x + 25}, y = {y}", f"x = {-x}, y = {-y}"]) if w != right][:3]
    return scr(SQ(f"Sprayt boshida {start}. Skript bajarilgach sprayt qaysi nuqtada bo‘ladi?", right, wrong,
                  "Yo‘nalish: 90 — o‘ng, 180 — past, −90 (270) — chap, 0 — yuqori; har «qadam yur» shu yo‘nalishda. Harakatlarni ketma-ket qo‘shamiz.", d),
               [("goto", 0, 0), ("dir", 90)] + ops)


def q_var(lines, value, steps, d="medium", ask="Skript tugagach sprayt qaysi sonni aytadi?"):
    q = O(ask, value, steps, d)
    q["data"] = {**q["data"], "scratch": "\n".join(["voqea: bayroq bosilganda", *lines])}
    return q


t01 = bilim("Scratch muhiti",
            "Scratch — bloklar bilan dasturlash muhiti (MIT). Sahna o‘lchami 480 × 360: x −240 dan 240 gacha, y −180 dan 180 gacha, markaz (0; 0). "
            "Sprayt — sahnadagi qahramon; uning kostyumlari (ko‘rinishlari) va skriptlari bor; sahna fonlari ham almashadi. Blok kategoriyalari: "
            "Harakat, Ko‘rinish, Ovoz, Hodisalar (Voqealar), Boshqaruv, Sensorlar, Amallar, O‘zgaruvchilar, Mening bloklarim, kengaytmalar (Qalam). "
            "Loyiha fayli — .sb3. Yo‘nalish: 90 — o‘ngga, 0 — yuqoriga, 180 — pastga, −90 — chapga.",
            Q("Scratch loyihasi fayl kengaytmasi qaysi?", [".sb3", ".py", ".exe", ".docx"], 0, "To‘g‘ri: Scratch 3 — .sb3."),
            ["Sahna: x ∈ [−240; 240], y ∈ [−180; 180].", "Yo‘nalish: 90 — o‘ng, 0 — yuqori.", "Kategoriya ranglari: harakat — ko‘k, boshqaruv — sariq-to‘q, o‘zgaruvchi — to‘q sariq."],
            [SQ("Scratch sahnasining markazi qaysi koordinata?", "x = 0, y = 0", ["x = 240, y = 180", "x = −240, y = −180", "x = 100, y = 100"], "Markaz — (0; 0)."),
             O("Scratch sahnasida x koordinatasining eng katta qiymati nechaga teng?", 240, ["Sahna kengligi 480: x −240 dan 240 gacha."], "easy"),
             SQ("Sprayt nima?", "sahnadagi dasturlanadigan qahramon (obyekt)", ["fon rasmi", "ovoz fayli", "blok kategoriyasi"], "Sprite."),
             SQ("Spraytning tashqi ko‘rinishlari qanday ataladi?", "kostyumlar", ["fonlar", "skriptlar", "o‘zgaruvchilar"], "Costumes."),
             SQ("Qaysi kategoriyada «takrorla», «agar … bo‘lsa» bloklari bor?", "Boshqaruv", ["Harakat", "Ko‘rinish", "Ovoz"], "Control."),
             SQ("Yo‘nalish 180° bo‘lsa sprayt qayerga qaragan?", "pastga", ["yuqoriga", "o‘ngga", "chapga"], "0 — yuqori, 90 — o‘ng, 180 — past."),
             SQ("Qalam bloklari Scratch 3 da qayerda?", "kengaytmalar (Extensions) bo‘limida", ["Harakat kategoriyasida", "Ovoz kategoriyasida", "Sensorlarda"], "Pen — kengaytma.", "medium"),
             SQ("«Yashil bayroq bosilganda» bloki qaysi kategoriyada?", "Hodisalar (Voqealar)", ["Boshqaruv", "Sensorlar", "Amallar"], "Events."),
             SQ("Scratch kim tomonidan yaratilgan?", "MIT Media Lab", ["Microsoft", "Google", "Apple"], "Massachusets texnologiya instituti."),
             O("Scratch sahnasining balandligi necha piksel?", 360, ["y −180 dan 180 gacha: 360."], "easy"),
             SQ("Sahna orqa fonlari qanday ataladi?", "fonlar (backdrops)", ["kostyumlar", "spraytlar", "bloklar"], "Backdrop.")])

t02 = tur("Harakat va ko‘rinish bloklari", "hisob", [
    T("Yo‘nalish va qadamlar",
      "«[n] qadam yur» — sprayt qaragan yo‘nalishda n piksel; «o‘ngga [k] gradus buril» — soat strelkasi bo‘yicha (yo‘nalish + k), «chapga» — "
      "teskari. Yo‘nalish: 90 — o‘ng (x ortadi), 180 — past (y kamayadi), −90/270 — chap, 0 — yuqori. «x ni [a] ga o‘zgartir» — x := x + a "
      "(yo‘nalishga bog‘liq emas); «x: [..] y: [..] ga o‘t» — aniq nuqtaga. Testda tez yo‘l: har harakatdan keyin (x; y) ni yozib boring, "
      "takrorlashda bir martalik siljishni topib ko‘paytiring."),
    Q("Yo‘nalish 90, x = 0. «[30] qadam yur» dan keyin x = ?", ["30", "−30", "0", "90"], 0, "To‘g‘ri: o‘ngga 30."),
], [M("Koordinatalar jadvali", ["Boshlang‘ich (x; y) va yo‘nalishni yozing.", "Har blokdan keyin yangi qiymatlarni yozing.", "Takrorlashda bir martalik siljishni ko‘paytiring."])],
    [q_pos([("move", 40), ("turn", 90), ("move", 30)], d="easy"),
     q_pos([("chx", 30), ("chy", -20), ("move", 10)]), q_pos([("turn", -90), ("move", 50), ("turn", -90), ("move", 20)]),
     q_pos([("repeat", 4, [("move", 10), ("chy", 5)])]), q_pos([("repeat", 2, [("move", 60), ("turn", 180)]), ("move", 15)], d="medium"),
     q_pos([("turn", 90), ("move", 40), ("chx", -15)]), q_pos([("repeat", 5, [("chx", -6), ("chy", -4)])], d="easy"),
     SQ("«x ni [10] ga o‘zgartir» bloki yo‘nalishga bog‘liqmi?", "yo‘q, x doim 10 ga ortadi", ["ha, yo‘nalish bo‘yicha 10 qadam", "faqat yo‘nalish 90 bo‘lsa", "faqat qalam tushirilgan bo‘lsa"],
        "x ni o‘zgartirish — koordinatani to‘g‘ridan-to‘g‘ri o‘zgartiradi.", "medium"),
     SQ("«[2] soniya ichida x: [100] y: [0] ga sirpan» bloki nima qiladi?", "spraytni 2 soniyada (100; 0) nuqtaga silliq olib boradi",
        ["2 marta 100 qadam yuradi", "100 soniya kutadi", "spraytni yashiradi"], "Glide — sirpanish.", "easy"),
     q_pos([("repeat", 4, [("move", 30), ("turn", 90)])], d="medium")])

t03 = tur("Hodisalar, sikl va shart", "hisob", [
    T("Takrorlash va agar",
      "Skript hodisa bilan boshlanadi: «bayroq bosilganda», «[bo‘shliq] tugmasi bosilganda», «sprayt bosilganda». Boshqaruv: «[n] marta "
      "takrorla» — n marta; «doimo» — to‘xtovsiz; «… gacha takrorla» — shart rost bo‘lguncha; «agar <shart> bo‘lsa … aks holda …». «Doimo» "
      "ichida «agar» — har lahzada tekshiradi. Testda tez yo‘l: takrorlashlar sonini aniq sanang, «gacha takrorla» da shart tekshiruvi aylanish oldidan."),
    Q("«[5] marta takrorla» ichida «x ni [2] ga o‘zgartir»; x = 0 edi. x = ?", ["10", "7", "5", "2"], 0, "To‘g‘ri: 5 · 2 = 10."),
], [M("Aylanishlar", ["Takrorlash turini aniqlang (n marta, gacha, doimo).", "Har aylanishda o‘zgarishni yozing.", "Shartni har aylanish oldidan tekshiring."])],
    [q_var(["o‘zgaruvchi: [a] ni [21] ga o‘rnat", "o‘zgaruvchi: [b] ni [26] ga o‘rnat", "boshqaruv: agar <(b) - (a) > 4> bo‘lsa", "  ko‘rinish: (b) - (a) de", "boshqaruv: aks holda",
            "  ko‘rinish: [0] de"], 5, ["b − a = 5 > 4 — rost.", "Aytadi: 5."], "easy"),
     q_var(["o‘zgaruvchi: [n] ni [1] ga o‘rnat", "boshqaruv: <(n) > 50> gacha takrorla", "  o‘zgaruvchi: [n] ni (n) * [3] ga o‘rnat", "ko‘rinish: (n) de"], 81,
           ["1 → 3 → 9 → 27 → 81.", "81 > 50 — to‘xtaydi."], "medium"),
     q_var(["o‘zgaruvchi: [s] ni [0] ga o‘rnat", "o‘zgaruvchi: [i] ni [1] ga o‘rnat", "boshqaruv: [4] marta takrorla", "  o‘zgaruvchi: [s] ni (i) ga o‘zgartir",
            "  o‘zgaruvchi: [i] ni [2] ga o‘zgartir", "ko‘rinish: (s) de"], 1 + 3 + 5 + 7, ["i: 1, 3, 5, 7.", "s = 16."], "medium"),
     q_var(["o‘zgaruvchi: [a] ni [15] ga o‘rnat", "o‘zgaruvchi: [b] ni [10] ga o‘rnat", "boshqaruv: <(a) = (b)> gacha takrorla", "  boshqaruv: agar <(a) > (b)> bo‘lsa",
            "    o‘zgaruvchi: [a] ni (a) - (b) ga o‘rnat", "  boshqaruv: aks holda", "    o‘zgaruvchi: [b] ni (b) - (a) ga o‘rnat", "ko‘rinish: (a) de"], 5,
           ["Ayirishli Yevklid: (15, 10) → (5, 10) → (5, 5).", "a = 5."], "hard"),
     q_var(["o‘zgaruvchi: [x] ni [7] ga o‘rnat", "boshqaruv: agar <(x) mod [2] = 0> bo‘lsa", "  o‘zgaruvchi: [x] ni (x) / [2] ga o‘rnat", "boshqaruv: aks holda",
            "  o‘zgaruvchi: [x] ni (x) * [3] + [1] ga o‘rnat", "ko‘rinish: (x) de"], 22, ["7 toq — aks holda: 3 · 7 + 1 = 22."], "easy"),
     q_var(["o‘zgaruvchi: [k] ni [0] ga o‘rnat", "boshqaruv: [3] marta takrorla", "  boshqaruv: [4] marta takrorla", "    o‘zgaruvchi: [k] ni [1] ga o‘zgartir", "ko‘rinish: (k) de"], 12,
           ["Ichki 4, tashqi 3: 3 · 4 = 12."], "easy"),
     q_var(["o‘zgaruvchi: [x] ni [100] ga o‘rnat", "boshqaruv: <(x) < 10> gacha takrorla", "  o‘zgaruvchi: [x] ni (x) / [2] ga o‘rnat", "ko‘rinish: (x) de"], "6,25",
           ["100 → 50 → 25 → 12,5 → 6,25.", "6,25 < 10 — to‘xtaydi."], "medium"),
     SQ("«doimo» bloki ichidagi «agar» bloki qachon tekshiriladi?", "har bir aylanishda (to‘xtovsiz)", ["faqat bir marta", "faqat bayroq bosilganda", "hech qachon"], "Forever + if.", "easy"),
     SQ("«[bo‘shliq] tugmasi bosilganda» bloki qaysi kategoriyada?", "Hodisalar", ["Sensorlar", "Boshqaruv", "Harakat"], "Events."),
     q_var(["o‘zgaruvchi: [a] ni [3] ga o‘rnat", "boshqaruv: [3] marta takrorla", "  o‘zgaruvchi: [a] ni (a) * (a) ga o‘rnat", "ko‘rinish: (a) de"], 3 ** 8,
           ["3 → 9 → 81 → 6561.", "a = 6561."], "hard"),
     q_var(["o‘zgaruvchi: [t] ni [0] ga o‘rnat", "boshqaruv: <(t) > [20]> gacha takrorla", "  o‘zgaruvchi: [t] ni [6] ga o‘zgartir", "ko‘rinish: (t) de"], 24,
           ["0 → 6 → 12 → 18 → 24.", "24 > 20 — to‘xtaydi."], "medium")])

t04 = tur("O‘zgaruvchilar va hisoblash", "hisob", [
    T("O‘rnat va o‘zgartir",
      "«[x] ni [5] ga o‘rnat» — x := 5; «[x] ni [2] ga o‘zgartir» — x := x + 2 (manfiy son — kamaytirish). Amallar bloklari: + − * /, mod "
      "(qoldiq), round (yaxlitlash), «[funksiya] of» (abs, sqrt, …), «birlashtir» (satrlarni ulash), «[harf] (n) of [matn]», «uzunligi». "
      "Raqamlar yig‘indisi: (n mod 10) ni qo‘shib, n ni (n / 10) ning butun qismiga almashtirish. Testda tez yo‘l: o‘zgaruvchilar jadvalini yuriting."),
    Q("x = 10; «[x] ni [-3] ga o‘zgartir». x = ?", ["7", "−3", "13", "30"], 0, "To‘g‘ri: 10 + (−3) = 7."),
], [M("Jadval", ["O‘rnat — yangi qiymat, o‘zgartir — qo‘shish.", "Amal bloklarini ichkaridan tashqariga hisoblang.", "Oxirgi «de» blokidagi qiymat — javob."])],
    [q_var(["o‘zgaruvchi: [a] ni [451] ga o‘rnat", "o‘zgaruvchi: [s] ni [0] ga o‘rnat", "boshqaruv: <(a) = [0]> gacha takrorla", "  o‘zgaruvchi: [s] ni ((a) mod [10]) ga o‘zgartir",
            "  o‘zgaruvchi: [a] ni ([floor] of ((a) / [10])) ga o‘rnat", "ko‘rinish: (s) de"], 4 + 5 + 1, ["Raqamlar yig‘indisi: 4 + 5 + 1 = 10."], "medium"),
     q_var(["o‘zgaruvchi: [x] ni [8] ga o‘rnat", "o‘zgaruvchi: [x] ni [-3] ga o‘zgartir", "o‘zgaruvchi: [x] ni (x) * [4] ga o‘rnat", "ko‘rinish: (x) de"], 20, ["8 − 3 = 5; 5 · 4 = 20."], "easy"),
     q_var(["o‘zgaruvchi: [p] ni [1] ga o‘rnat", "o‘zgaruvchi: [i] ni [1] ga o‘rnat", "boshqaruv: [5] marta takrorla", "  o‘zgaruvchi: [p] ni (p) * (i) ga o‘rnat",
            "  o‘zgaruvchi: [i] ni [1] ga o‘zgartir", "ko‘rinish: (p) de"], 120, ["5! = 120."], "medium"),
     q_var(["o‘zgaruvchi: [a] ni [17] ga o‘rnat", "ko‘rinish: ((a) mod [5]) de"], 2, ["17 = 3 · 5 + 2."], "easy"),
     q_var(["o‘zgaruvchi: [n] ni [2026] ga o‘rnat", "o‘zgaruvchi: [k] ni [0] ga o‘rnat", "boshqaruv: <(n) = [0]> gacha takrorla", "  o‘zgaruvchi: [k] ni [1] ga o‘zgartir",
            "  o‘zgaruvchi: [n] ni ([floor] of ((n) / [10])) ga o‘rnat", "ko‘rinish: (k) de"], 4, ["Raqamlar soni: 2026 → 202 → 20 → 2 → 0.", "k = 4."], "medium"),
     q_var(["o‘zgaruvchi: [a] ni [5] ga o‘rnat", "o‘zgaruvchi: [b] ni [9] ga o‘rnat", "o‘zgaruvchi: [a] ni (a) + (b) ga o‘rnat", "o‘zgaruvchi: [b] ni (a) - (b) ga o‘rnat",
            "o‘zgaruvchi: [a] ni (a) - (b) ga o‘rnat", "ko‘rinish: (a) de"], 9, ["a = 14, b = 5, a = 9 — almashtirish.", "a = 9."], "medium"),
     q_var(["ko‘rinish: ([sqrt] of [81]) de"], 9, ["√81 = 9."], "easy"),
     q_var(["o‘zgaruvchi: [m] ni [0] ga o‘rnat", "boshqaruv: [6] marta takrorla", "  o‘zgaruvchi: [m] ni [5] ga o‘zgartir", "  o‘zgaruvchi: [m] ni [-2] ga o‘zgartir", "ko‘rinish: (m) de"], 18,
           ["Har aylanishda +3: 6 · 3 = 18."], "easy"),
     q_var(["ko‘rinish: ([uzunligi] [informatika]) de"], 11, ["«informatika» — 11 harf."], "easy", ask="Sprayt qaysi sonni aytadi?"),
     SQ("«[x] ni [5] ga o‘zgartir» bloki nima qiladi?", "x ning qiymatiga 5 qo‘shadi", ["x ga 5 yozadi", "x ni 5 marta takrorlaydi", "x ni 5 ga ko‘paytiradi"], "Change by — qo‘shish.", "easy"),
     q_var(["o‘zgaruvchi: [x] ni [3] ga o‘rnat", "boshqaruv: [4] marta takrorla", "  o‘zgaruvchi: [x] ni (x) * [2] ga o‘rnat", "ko‘rinish: (x) de"], 48, ["3 · 2⁴ = 48."], "easy")])


def shape_q(points, right, wrong, d="medium"):
    ops = [("pu",), ("goto", *points[0]), ("pd",)] + [("goto", *p) for p in points[1:]] + [("pu",)]
    q = SQ("Skript ishga tushirilgach sprayt (qalam bilan) qanday shakl chizadi?", right, wrong,
           "Qalam tushirilgandan keyingi nuqtalarni ketma-ket tutashtiramiz: " + " → ".join(f"({x}; {y})" for x, y in points) + ".", d)
    q["data"] = {**q["data"], "scratch": "\n".join(["voqea: bayroq bosilganda", "ko‘rinish: yashir", *lines_of(ops)])}
    return q


def q_pen_len(ops, d="medium"):
    st = run([("goto", 0, 0), ("dir", 90)] + ops)
    L = sum(math.dist(a, b) for a, b in st["path"])
    return scr(O("Sprayt (0; 0) dan, yo‘nalish 90. Qalam bilan chizilgan chiziqlar uzunliklari yig‘indisi?", round(L), ["Faqat qalam tushirilgan holatdagi yo‘llarni qo‘shamiz.",
                                                                                                                      f"Jami: {round(L)}."], d), [("goto", 0, 0), ("dir", 90)] + ops)


t05 = tur("Qalam bilan chizish", "hisob", [
    T("Qalam tushgan yo‘l — chiziq",
      "Qalam kengaytmasi: «qalamni tushir» — keyingi harakatlar chiziq qoldiradi, «qalamni ko‘tar» — qoldirmaydi, «hammasini o‘chir», "
      "qalam rangi va qalinligi. «x: .. y: .. ga o‘t» bilan nuqtalar tutashtirilsa — siniq chiziq: shaklni aniqlash uchun nuqtalarni "
      "qog‘ozga belgilab, tartib bilan tutashtiring. «[n] marta takrorla [qadam yur, o‘ngga 360/n buril]» — muntazam n-burchak. Testda tez yo‘l: "
      "birinchi nuqta va oxirgi nuqtaga qarang — shakl yopiqmi yo ochiq (harf)."),
    Q("(0;100) → (100;100) → (0;0) → (100;0) qanday harf?", ["Z", "N", "I", "L"], 0, "To‘g‘ri: yuqori chiziq, diagonal, pastki chiziq — Z."),
], [M("Nuqtalarni tutashtirish", ["Qalam tushgandan keyingi nuqtalarni yozing.", "Ularni tartib bilan tutashtiring.", "Shaklni yoki uzunlikni aniqlang."])],
    [shape_q([(0, 0), (0, 100), (100, 0), (100, 100)], "N shaklida", ["Z shaklida", "M shaklida", "kvadrat"]),
     shape_q([(0, 100), (0, 0), (100, 0)], "L shaklida", ["Z shaklida", "N shaklida", "uchburchak"], "easy"),
     shape_q([(0, 0), (100, 0), (50, 80), (0, 0)], "uchburchak", ["kvadrat", "Z shaklida", "to‘g‘ri chiziq"], "easy"),
     shape_q([(0, 0), (50, 100), (100, 0)], "Λ (teskari V) shaklida", ["V shaklida", "N shaklida", "uchburchak"], "medium"),
     q_pen_len([("pd",), ("repeat", 4, [("move", 50), ("turn", 90)])], "easy"), q_pen_len([("pd",), ("move", 30), ("pu",), ("move", 20), ("pd",), ("turn", 90), ("move", 40)]),
     q_pen_len([("pd",), ("repeat", 3, [("move", 60), ("turn", 120)])], "easy"),
     SQ("«[6] marta takrorla [[40] qadam yur, o‘ngga [60] gradus buril]» qalam bilan nima chizadi?", "muntazam oltiburchak", ["kvadrat", "uchburchak", "aylana"], "6 · 60 = 360.", "easy"),
     SQ("Skriptda «yashir» bloki bo‘lsa, qalam chizig‘i ko‘rinadimi?", "ha, faqat sprayt yashirinadi, chiziq qoladi", ["yo‘q, hech narsa ko‘rinmaydi", "faqat sprayt ko‘rinadi", "chiziq o‘chadi"],
        "Hide — faqat sprayt.", "medium"),
     q_pen_len([("pd",), ("repeat", 2, [("move", 80), ("turn", 90), ("move", 30), ("turn", 90)])], "medium")])

t06 = tur("O‘z bloklari va parametrlar", "hisob", [
    T("Blok yaratish",
      "«Mening bloklarim» da yangi blok yaratiladi: nomi va parametrlari (son/matn). Masalan, «ko‘pburchak (n) (a)»: «(n) marta takrorla [(a) qadam "
      "yur, o‘ngga (360 / n) gradus buril]». Chaqiruvda parametrga qiymat beriladi: «ko‘pburchak [5] [40]». Bitta blok bir necha marta "
      "har xil qiymat bilan chaqirilishi mumkin — kod takrorlanmaydi. Testda tez yo‘l: blok ta’rifiga chaqiruvdagi qiymatlarni qo‘yib hisoblang."),
    Q("«kvadrat (a)»: 4 marta [(a) qadam, 90° buril]. «kvadrat [25]» perimetri?", ["100", "25", "50", "4"], 0, "To‘g‘ri: 4 · 25."),
], [M("Qiymat qo‘yish", ["Blok ta’rifini o‘qing.", "Parametrlarni chaqiruvdagi qiymatlar bilan almashtiring.", "Natijani hisoblang."])],
    [O("«ko‘pburchak (n) (a)»: (n) marta [(a) qadam yur, o‘ngga (360 / n) buril]. «ko‘pburchak [6] [30]» chizgan shakl perimetri?", 180, ["6 · 30 = 180."], "easy"),
     O("«ko‘pburchak [8] [15]» chaqirilganda har burilish necha gradus?", 45, ["360 / 8 = 45."], "easy"),
     O("«qadamlar (k)»: (k) marta [[10] qadam yur]. Skriptda «qadamlar [3]», «qadamlar [5]» chaqirildi (yo‘nalish o‘zgarmaydi). Jami necha qadam?", 80, ["(3 + 5) · 10 = 80."], "easy"),
     O("«yig‘ (a) (b)»: [natija] ni (a) + (b) · 2 ga o‘rnat. «yig‘ [5] [7]» dan keyin natija = ?", 19, ["5 + 7 · 2 = 19."], "medium"),
     O("«zina (n)»: (n) marta [x ni [10] ga o‘zgartir, y ni [10] ga o‘zgartir]. Sprayt (0; 0) da, «zina [4]» chaqirildi. x + y = ?", 80, ["x = 40, y = 40.", "x + y = 80."], "medium"),
     SQ("O‘z bloklarini yaratishdan asosiy foyda?", "bir xil kod qayta-qayta yozilmaydi, parametr bilan moslashadi", ["dastur sekinlashadi", "sprayt yashirinadi", "fon almashadi"], "Qayta ishlatish.", "easy"),
     O("«kvadrat (a)» bloki [4] marta [(a) qadam yur, 90° buril]. Skriptda: [3] marta takrorla [kvadrat [20], o‘ngga [120] buril]. Jami necha qadam yuriladi?", 3 * 4 * 20,
       ["Har kvadrat — 80 qadam.", "3 · 80 = 240."], "medium"),
     O("«o‘rta (a) (b)» bloki «((a) + (b)) / [2] de». «o‘rta [7] [13]» nimani aytadi?", 10, ["(7 + 13) / 2 = 10."], "easy"),
     SQ("O‘z bloklari qaysi bo‘limda yaratiladi?", "Mening bloklarim", ["Harakat", "Hodisalar", "Ko‘rinish"], "My Blocks."),
     O("«yulduz (a)»: [5] marta [(a) qadam yur, o‘ngga [144] buril]. «yulduz [50]» chizgan chiziqlar uzunligi?", 250, ["5 · 50 = 250."], "medium"),
     O("«daraja (a) (n)»: [p] ni [1] ga o‘rnat, (n) marta [p ni (p) * (a) ga o‘rnat]. «daraja [2] [10]» dan keyin p = ?", 1024, ["2¹⁰ = 1024."], "medium")])

t07 = tur("Ichma-ich sikl va shaklni aniqlash", "hisob", [
    T("Tashqi × ichki",
      "Ichma-ich takrorlashda ichki blok tashqi takrorlar soniga ko‘paytirib bajariladi: tashqi m, ichki n — ichki tana m · n marta. Chizmada: "
      "ichki sikl — bitta ko‘pburchak (n marta, 360/n burilish), tashqi — nusxalar soni (m marta, har safar k burilish). Testda tez yo‘l: "
      "«ichki tana necha marta bajariladi» — ko‘paytiring; shakl — ichki ko‘pburchak va m · k = 360 ga qarang."),
    Q("Tashqi [3], ichki [5] marta takrorla. Ichki blok necha marta bajariladi?", ["15", "8", "5", "3"], 0, "To‘g‘ri: 3 · 5 = 15."),
], [M("Ko‘paytirish", ["Tashqi va ichki takrorlar sonini aniqlang.", "Ichki tana m · n marta.", "Chizmada: ichki — shakl, tashqi — nusxalar."])],
    [q_var(["o‘zgaruvchi: [c] ni [0] ga o‘rnat", "boshqaruv: [5] marta takrorla", "  boshqaruv: [3] marta takrorla", "    o‘zgaruvchi: [c] ni [2] ga o‘zgartir", "ko‘rinish: (c) de"], 30,
           ["5 · 3 · 2 = 30."], "easy"),
     q_var(["o‘zgaruvchi: [c] ni [0] ga o‘rnat", "boshqaruv: [4] marta takrorla", "  o‘zgaruvchi: [c] ni [1] ga o‘zgartir", "  boshqaruv: [3] marta takrorla",
            "    o‘zgaruvchi: [c] ni [10] ga o‘zgartir", "ko‘rinish: (c) de"], 4 * (1 + 30), ["Har tashqi aylanish: 1 + 3 · 10 = 31.", "4 · 31 = 124."], "medium"),
     q_pen_len([("pd",), ("repeat", 6, [("repeat", 4, [("move", 20), ("turn", 90)]), ("turn", 60)])], "medium"),
     SQ("[8] marta takrorla [[4] marta takrorla [[50] qadam yur, chapga [90] buril], o‘ngga [45] buril] qanday shakl?", "8 ta kvadratdan iborat gul (aylana naqsh)",
        ["bitta katta sakkizburchak", "4 ta uchburchak", "to‘g‘ri chiziq"], "Ichki — kvadrat; 8 · 45 = 360.", "medium"),
     SQ("[5] marta takrorla [[3] marta takrorla [[40] qadam, o‘ngga [120] buril], o‘ngga [72] buril] da nechta uchburchak?", "5 ta", ["3 ta", "15 ta", "8 ta"], "Tashqi — 5.", "easy"),
     q_var(["o‘zgaruvchi: [s] ni [0] ga o‘rnat", "o‘zgaruvchi: [i] ni [1] ga o‘rnat", "boshqaruv: [3] marta takrorla", "  o‘zgaruvchi: [j] ni [1] ga o‘rnat", "  boshqaruv: [3] marta takrorla",
            "    o‘zgaruvchi: [s] ni (i) * (j) ga o‘zgartir", "    o‘zgaruvchi: [j] ni [1] ga o‘zgartir", "  o‘zgaruvchi: [i] ni [1] ga o‘zgartir", "ko‘rinish: (s) de"],
           sum(i * j for i in range(1, 4) for j in range(1, 4)), ["Σ i · j (i, j = 1..3) = (1 + 2 + 3)² = 36."], "hard"),
     O("Tashqi [10] marta takrorla ichida [4] marta takrorla [[15] qadam yur, o‘ngga [90] buril] va o‘ngga [36] buril. Jami necha qadam?", 10 * 4 * 15, ["10 · 4 · 15 = 600."], "easy"),
     O("[m] marta takrorla [[6] marta takrorla [[10] qadam, o‘ngga [60] buril], o‘ngga [20] buril] to‘liq gul hosil qilishi uchun m = ?", 18, ["m · 20 = 360 → m = 18."], "medium"),
     q_var(["o‘zgaruvchi: [k] ni [0] ga o‘rnat", "boshqaruv: [4] marta takrorla", "  boshqaruv: [4] marta takrorla", "    boshqaruv: [4] marta takrorla",
            "      o‘zgaruvchi: [k] ni [1] ga o‘zgartir", "ko‘rinish: (k) de"], 64, ["4 · 4 · 4 = 64."], "easy"),
     q_pen_len([("pd",), ("repeat", 3, [("repeat", 3, [("move", 30), ("turn", 120)]), ("turn", 120)])], "medium"),
     O("Tashqi takrorla [3], ichki «… gacha takrorla» har safar 5 marta bajariladi. Ichki tana jami necha marta bajariladi?", 15, ["3 · 5 = 15."], "easy")])

t08 = bilim("Xabarlar va klonlar",
            "Xabarlar spraytlar orasida aloqa uchun: «[xabar1] yuborish» — barcha spraytlarga signal; «[xabar1] ni qabul qilganda» — skript "
            "ishga tushadi; «… yuborish va kutish» — qabul qiluvchilar tugaguncha kutadi. Klonlar: «[o‘zim] nusxasini yarat» — sprayt nusxasi; "
            "«men nusxa sifatida boshlanganda» — klon skripti; «bu nusxani o‘chir». Klon asl spraytning o‘zgaruvchilari va joyini nusxalaydi. "
            "Testda: aloqa — xabar, ko‘paytirish — klon.",
            Q("Spraytlar bir-biriga signal berish uchun nima ishlatadi?", ["xabar yuborish", "klon yaratish", "qalam", "kostyum almashtirish"], 0, "To‘g‘ri: broadcast."),
            ["Signal — xabar; nusxa — klon.", "«yuborish va kutish» — qabul qiluvchilar tugashini kutadi.", "Klon skripti — «men nusxa sifatida boshlanganda»."],
            [SQ("«[o‘zim] nusxasini yarat» bloki nima qiladi?", "spraytning klonini yaratadi", ["xabar yuboradi", "spraytni o‘chiradi", "fonni almashtiradi"], "Clone."),
             SQ("Klon ishga tushganda qaysi hodisa bloki ishlaydi?", "«men nusxa sifatida boshlanganda»", ["«bayroq bosilganda»", "«sprayt bosilganda»", "«xabar qabul qilganda»"], "When I start as a clone."),
             SQ("«xabar yuborish va kutish» oddiy «yuborish» dan nimasi bilan farq qiladi?", "qabul qilgan skriptlar tugaguncha kutadi", ["xabarni ikki marta yuboradi", "faqat bitta spraytga yuboradi",
                                                                                                                     "hech qanday farqi yo‘q"], "Broadcast and wait.", "medium"),
             SQ("Klonni o‘chirish bloki qaysi?", "«bu nusxani o‘chir»", ["«yashir»", "«hammasini o‘chir»", "«to‘xtat»"], "Delete this clone."),
             SQ("Xabar kimga yetib boradi?", "barcha spraytlar va sahnaga", ["faqat yuborgan spraytga", "faqat sahnaga", "hech kimga"], "Broadcast — hammaga."),
             O("Asl sprayt «[3] marta takrorla [o‘zim nusxasini yarat]» ni bajardi (klonlar yangi klon yaratmaydi). Sahnada jami nechta sprayt (asl + klonlar)?", 4,
               ["3 ta klon + 1 asl.", "Jami 4."], "easy"),
             SQ("Klon nimalarni asldan meros oladi?", "joylashuvi, yo‘nalishi, kostyumi va o‘zgaruvchilari", ["hech narsani", "faqat nomini", "faqat ovozini"], "Nusxa holati.", "medium"),
             SQ("Qaysi vaziyatda klonlar qulay?", "ko‘p bir xil obyektlar (masalan, yog‘ayotgan qor) kerak bo‘lsa", ["bitta sprayt harakati", "fonni almashtirish", "ovoz yozish"], "Ko‘p nusxa."),
             SQ("«xabar1 ni qabul qilganda» bloki qaysi kategoriyada?", "Hodisalar", ["Boshqaruv", "Ko‘rinish", "Sensorlar"], "Events."),
             O("Bayroq bosilganda asl sprayt 2 ta klon yaratadi; har klon «men nusxa sifatida boshlanganda» da yana 1 ta klon yaratadi (yangi klonlar ham shunday qiladi, lekin jami 1 bosqich). "
               "Agar faqat ikkinchi avlodgacha (asl → klon → klon) bo‘lsa, jami nechta klon?", 4, ["1-avlod: 2 ta.", "2-avlod: har biridan 1 — 2 ta.", "Jami 4 klon."], "hard"),
             SQ("Klonlar sonining cheklovi bormi (Scratch 3)?", "ha, bir vaqtda 300 tagacha", ["yo‘q, cheksiz", "faqat 1 ta", "faqat 10 ta"], "300 ta klon chegarasi.", "hard")])

ATT = {
    # 713 (Attestatsiya 2022)
    "5.2.01": A("Attestatsiya, 2022", 0, SQ("Scratch dasturi loyiha fayli kengaytmasi qaysi?", "«.sb3» kengaytmasi", ["«.py» kengaytmasi", "«.exe» kengaytmasi", "«.pptx» kengaytmasi"],
                                            "Scratch 3 loyihasi — .sb3.", "easy")),
    # 18079 (Attestatsiya savollari to'plami)
    "5.2.02": A("Attestatsiya savollari to‘plami", 0, q_pos([("repeat", 3, [("move", 25), ("turn", 90), ("move", 50)])], d="hard")),
    # 18299 (Attestatsiya 2026) — rasmli skript matn bilan
    "5.2.03": A("Attestatsiyaga o‘xshash savol", 0, q_var(["o‘zgaruvchi: [a] ni [21] ga o‘rnat", "o‘zgaruvchi: [b] ni [26] ga o‘rnat", "boshqaruv: agar <(a) > (b)> bo‘lsa",
                                                           "  ko‘rinish: (a) - (b) de", "boshqaruv: aks holda", "  ko‘rinish: (b) - (a) de"], 5, ["21 > 26 — yolg‘on: aks holda.", "26 − 21 = 5."], "easy")),
    # 19520 (Attestatsiya 2026-10) — rasmli; raqamlar ko'paytmasi varianti
    "5.2.04": A("Attestatsiyaga o‘xshash savol", 0, q_var(["o‘zgaruvchi: [a] ni [451] ga o‘rnat", "o‘zgaruvchi: [p] ni [1] ga o‘rnat", "boshqaruv: <(a) = [0]> gacha takrorla",
                                                           "  o‘zgaruvchi: [p] ni (p) * ((a) mod [10]) ga o‘rnat", "  o‘zgaruvchi: [a] ni ([floor] of ((a) / [10])) ga o‘rnat",
                                                           "ko‘rinish: (p) de"], 4 * 5 * 1, ["Raqamlar ko‘paytmasi: 4 · 5 · 1 = 20."], "medium")),
    # 17973 (Attestatsiya 2024-04) — manba kaliti N, to'g'risi Z
    "5.2.05": A("Attestatsiya, 2024-aprel", 0, shape_q([(0, 100), (100, 100), (0, 0), (100, 0)], "Z shaklida", ["N shaklida", "I shaklida", "hech qanday ko‘rinishda shakl chizmaydi"])),
    "5.2.06": A("Attestatsiyaga o‘xshash savol", 0, O("«ko‘pburchak (n) (a)»: (n) marta [(a) qadam yur, o‘ngga (360 / n) buril]. «ko‘pburchak [5] [40]» chizgan shakl perimetri?", 200,
                                                      ["5 · 40 = 200."], "easy")),
    # 19523 (Attestatsiya 2026-10) shakli
    "5.2.07": A("Attestatsiyaga o‘xshash savol", 0, q_var(["o‘zgaruvchi: [c] ni [0] ga o‘rnat", "boshqaruv: [6] marta takrorla", "  boshqaruv: [4] marta takrorla",
                                                           "    o‘zgaruvchi: [c] ni [5] ga o‘zgartir", "ko‘rinish: (c) de"], 120, ["6 · 4 · 5 = 120."], "easy")),
    "5.2.08": A("Attestatsiyaga o‘xshash savol", 0, SQ("Bir spraytdan boshqa spraytning skriptini ishga tushirish uchun qaysi blok ishlatiladi?", "«[xabar] yuborish»",
                                                       ["«nusxasini yarat»", "«yashir»", "«qalamni tushir»"], "Broadcast.", "easy")),
}

if __name__ == "__main__":
    yoz("5.2", [(f"5.2.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07, t08], 1)], ATT)

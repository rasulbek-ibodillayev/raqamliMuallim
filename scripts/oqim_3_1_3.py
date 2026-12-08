"""3.1.3 «Mantiqiy sxemalar» dars oqimi: app/content/oqim/3.1.3.json.

Haqiqiy savollar (19486 — sxema nechta holatda yolg'on, 18117 — sxema formulasi) rasmli; matn bilan tasvirlangan sxemalar
— «Attestatsiyaga o'xshash savol». Sxema daraxt ko'rinishida beriladi, qiymat va formula kod bilan hisoblanadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_3_1_3.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

NAME = {"AND": "VA", "OR": "YOKI", "NOT": "EMAS", "XOR": "XOR (istisno yoki)", "NAND": "VA-EMAS", "NOR": "YOKI-EMAS"}
SYM = {"AND": "∧", "OR": "∨", "XOR": "⊕"}


def val(c, env):
    if isinstance(c, str):
        return env[c]
    op, *args = c
    v = [val(a, env) for a in args]
    return {"AND": lambda: v[0] & v[1], "OR": lambda: v[0] | v[1], "NOT": lambda: 1 - v[0], "XOR": lambda: v[0] ^ v[1],
            "NAND": lambda: 1 - (v[0] & v[1]), "NOR": lambda: 1 - (v[0] | v[1])}[op]()


def disp(c, top=True):
    if isinstance(c, str):
        return c
    op, *args = c
    if op == "NOT":
        inner = disp(args[0], False)
        return f"¬{inner}" if isinstance(args[0], str) or inner.startswith("(") else f"¬({inner})"
    if op in ("NAND", "NOR"):
        return f"¬({disp(args[0], False)} {SYM['AND' if op == 'NAND' else 'OR']} {disp(args[1], False)})"
    s = f"{disp(args[0], False)} {SYM[op]} {disp(args[1], False)}"
    return s if top else f"({s})"


def describe(c):
    """Sxemani elementlar ro'yxati sifatida: 1-element: VA (A, B); 2-element: EMAS (1-element) …"""
    parts, ids = [], {}

    def walk(x):
        if isinstance(x, str):
            return x
        ins = [walk(a) for a in x[1:]]
        key = id(x)
        if key not in ids:
            ids[key] = len(parts) + 1
            parts.append(f"{ids[key]}-element {NAME[x[0]]} ({', '.join(ins)})")
        return f"{ids[key]}-element"
    walk(c)
    return "; ".join(parts) + f". Sxema chiqishi — {len(parts)}-element"


def inputs(c):
    if isinstance(c, str):
        return {c}
    return set().union(*(inputs(a) for a in c[1:]))


def gates(c):
    return 0 if isinstance(c, str) else 1 + sum(gates(a) for a in c[1:])


def column(c):
    names = sorted(inputs(c))
    return names, "".join(str(val(c, dict(zip(names, r)))) for r in itertools.product([0, 1], repeat=len(names)))


def q_out(c, env, d="medium"):
    v = val(c, env)
    return O(f"Sxema: {describe(c)}. Kirishlar: {', '.join(f'{k} = {x}' for k, x in env.items())}. Sxema chiqishida qanday qiymat hosil bo‘ladi?", v,
             [f"Formula: {disp(c)}.", f"Qiymatlarni qo‘yib, elementlarni tartib bilan hisoblaymiz: natija {v}."], d, hint="0 yoki 1")


def q_zero(c, what=0, d="medium"):
    names, col = column(c)
    n = col.count(str(what))
    return O(f"Sxema: {describe(c)}. Kirishlarning ({', '.join(names)}) nechta holatida chiqish {'«Yolg‘on» (0)' if what == 0 else '«Rost» (1)'} bo‘ladi?", n,
             [f"Formula: {disp(c)}.", f"Jadval ustuni ({''.join(names)} = 00…): {col}.", f"{what} lar soni: {n}."], d)


def q_formula(c, wrong, d="medium"):
    right = disp(c)
    return SQ(f"Sxema: {describe(c)}. Sxemaning formulasi qaysi?", right, [disp(w) for w in wrong],
              "Kirishlardan chiqishga qarab har elementni formulaga aylantiramiz.", d)


AND = lambda a, b: ("AND", a, b)  # noqa: E731
OR = lambda a, b: ("OR", a, b)  # noqa: E731
NOT = lambda a: ("NOT", a)  # noqa: E731
XOR = lambda a, b: ("XOR", a, b)  # noqa: E731
NAND = lambda a, b: ("NAND", a, b)  # noqa: E731
NOR = lambda a, b: ("NOR", a, b)  # noqa: E731

# ================= 3.1.3.01 — ventillar =================
t01 = bilim("Mantiqiy elementlar (ventillar)",
            "Mantiqiy element — bitta mantiqiy amalni bajaruvchi sxema qismi. VA (AND, kon’yunktor) — chiqish 1, faqat barcha kirishlar 1 "
            "bo‘lsa; YOKI (OR, diz’yunktor) — kamida bitta kirish 1 bo‘lsa; EMAS (NOT, invertor) — bitta kirish, qiymatni teskari qiladi; "
            "VA-EMAS (NAND) = ¬(A ∧ B), YOKI-EMAS (NOR) = ¬(A ∨ B); XOR — kirishlar har xil bo‘lsa 1. Sxemalarda: VA — «&», YOKI — «1», "
            "EMAS — kichik doiracha (inversiya). NAND va NOR dan istalgan sxemani yig‘ish mumkin.",
            Q("Qaysi elementning bitta kirishi bor?", ["EMAS (invertor)", "VA", "YOKI", "XOR"], 0, "To‘g‘ri: inkor bitta qiymatni teskari qiladi."),
            ["Element nomini amalga o‘giring: VA — ∧, YOKI — ∨, EMAS — ¬.", "Belgi: & — VA, 1 (≥1) — YOKI, doiracha — inversiya.", "VA-EMAS = ¬(∧), YOKI-EMAS = ¬(∨)."],
            [SQ("VA elementining chiqishi qachon 1 bo‘ladi?", "barcha kirishlar 1 bo‘lganda", ["kamida bitta kirish 1 bo‘lganda", "kirishlar har xil bo‘lganda", "hech qachon"], "Kon’yunksiya."),
             SQ("YOKI elementining chiqishi qachon 0 bo‘ladi?", "barcha kirishlar 0 bo‘lganda", ["barcha kirishlar 1 bo‘lganda", "bitta kirish 1 bo‘lganda", "hech qachon"], "Diz’yunksiya."),
             SQ("Invertor qaysi amalni bajaradi?", "inkor (EMAS)", ["kon’yunksiya", "diz’yunksiya", "ekvivalentlik"], "Invertor — NOT."),
             SQ("Sxemada «&» belgisi qaysi elementni bildiradi?", "VA (kon’yunktor)", ["YOKI (diz’yunktor)", "EMAS (invertor)", "XOR"], "& — AND.", "medium"),
             SQ("VA-EMAS (NAND) elementi qaysi formula bilan ifodalanadi?", "¬(A ∧ B)", ["¬A ∧ B", "¬(A ∨ B)", "A ∨ ¬B"], "Avval VA, keyin inkor.", "medium"),
             SQ("YOKI-EMAS (NOR) elementi qaysi formula bilan ifodalanadi?", "¬(A ∨ B)", ["¬A ∨ B", "¬(A ∧ B)", "A ∧ ¬B"], "Avval YOKI, keyin inkor.", "medium"),
             O("NAND elementiga A = 1, B = 1 berildi. Chiqish?", 0, ["A ∧ B = 1.", "¬1 = 0."], "easy", hint="0 yoki 1"),
             O("NOR elementiga A = 0, B = 0 berildi. Chiqish?", 1, ["A ∨ B = 0.", "¬0 = 1."], "easy", hint="0 yoki 1"),
             O("XOR elementiga A = 1, B = 1 berildi. Chiqish?", 0, ["Kirishlar bir xil.", "XOR = 0."], "easy", hint="0 yoki 1"),
             SQ("Qaysi elementlardan har qanday mantiqiy sxemani yig‘ish mumkin?", "faqat VA-EMAS (NAND) elementlaridan", ["faqat VA elementlaridan", "faqat YOKI elementlaridan",
                                                                                                             "faqat XOR elementlaridan"], "NAND (va NOR) — universal.", "hard"),
             SQ("Sxemadagi kichik doiracha nimani bildiradi?", "inversiya (inkor)", ["kirish", "yerga ulanish", "kuchaytirish"], "Doiracha — chiqishdagi inkor.", "medium")])

# ================= 3.1.3.02 — sxema natijasi =================
C1, C2, C3, C4 = OR(AND("A", "B"), NOT("A")), NOT(OR("A", "B")), AND(OR("A", "B"), NOT(AND("A", "B"))), OR(NOT("A"), AND("B", "C"))
C5, C6, C7 = AND(NOT(AND("A", "B")), OR("B", "C")), XOR(OR("A", "B"), "C"), NOR(AND("A", NOT("B")), "C")

t02 = tur("Sxema natijasini hisoblash", "hisob", [
    T("Kirishdan chiqishga",
      "Sxema qiymatini topish: kirish qiymatlarini yozing va elementlarni kirishga yaqinidan boshlab birma-bir hisoblang — har element "
      "chiqishi keyingisiga kirish bo‘ladi. «Nechta holatda 0 (1)» savolida 2^n ta kirish holatini sanab chiqing yoki formulani yozib "
      "rostlik jadvalini tuzing. Testda tez yo‘l: oxirgi element VA bo‘lsa — chiqish 1 uchun uning ikkala kirishi 1 bo‘lishi kerak; YOKI "
      "bo‘lsa — chiqish 0 uchun ikkala kirishi 0."),
    Q("A = 1, B = 0: 1-element VA (A, B); 2-element EMAS (1-element). Chiqish?", ["1", "0", "2", "aniqlab bo‘lmaydi"], 0, "To‘g‘ri: 1 ∧ 0 = 0, ¬0 = 1."),
], [M("Elementma-element", ["Kirish qiymatlarini yozing.", "Elementlarni raqami tartibida hisoblang.", "Oxirgi element chiqishi — javob."]),
    M("Oxirgi elementdan", ["Oxirgi element turini aniqlang.", "Kerakli chiqish uchun uning kirishlari qanday bo‘lishi kerakligini yozing.", "Holatlarni sanang."])],
    [q_out(C1, {"A": 1, "B": 0}, "easy"), q_out(C3, {"A": 1, "B": 1}), q_out(C4, {"A": 1, "B": 1, "C": 0}), q_out(C5, {"A": 1, "B": 1, "C": 1}, "hard"),
     q_zero(C1), q_zero(C2, 1, "easy"), q_zero(C3), q_zero(C4, 0, "hard"), q_zero(C6, 1, "hard"), q_out(C7, {"A": 1, "B": 0, "C": 0}),
     q_zero(C5, 0, "hard")])

# ================= 3.1.3.03 — sxemadan ifoda =================
t03 = tur("Sxemadan ifoda yozish", "hisob", [
    T("Har elementni formulaga aylantiring",
      "Sxema formulasi kirishlardan chiqishga qarab yig‘iladi: VA (A, B) → A ∧ B; EMAS (…) → ¬(…); YOKI (x, y) → x ∨ y. Ichki element "
      "formulasi qavs ichida tashqisiga qo‘yiladi. Tekshirish: topilgan formulani bir-ikki kirish holatida sxema bilan solishtiring. "
      "Testda tez yo‘l: variantlardan oxirgi element turiga mos kelmaganlarini (masalan, oxirgi element EMAS bo‘lsa, ¬( … ) bilan "
      "boshlanmaganlarini) darhol tashlang."),
    Q("1-element YOKI (A, B); 2-element EMAS (1-element). Formula?", ["¬(A ∨ B)", "¬A ∨ B", "¬A ∧ ¬B ∧ A", "A ∨ ¬B"], 0, "To‘g‘ri: YOKI ning inkori."),
], [M("Ichkaridan tashqariga", ["Kirishga yaqin elementlar formulasini yozing.", "Ularni keyingi element formulasiga qavs bilan qo‘ying.", "Oxirgi element — formulaning tashqi amali."])],
    [q_formula(C1, [OR(AND("A", "B"), "A"), AND(OR("A", "B"), NOT("A")), NOT(OR(AND("A", "B"), "A"))], "easy"),
     q_formula(C2, [OR(NOT("A"), "B"), AND(NOT("A"), "B"), OR("A", NOT("B"))], "easy"),
     q_formula(C3, [OR(AND("A", "B"), NOT(OR("A", "B"))), AND(OR("A", "B"), AND("A", "B")), NOT(AND(OR("A", "B"), "B"))]),
     q_formula(C4, [AND(NOT("A"), OR("B", "C")), OR("A", AND("B", "C")), NOT(OR("A", AND("B", "C")))]),
     q_formula(C5, [AND(AND("A", "B"), OR("B", "C")), OR(NOT(AND("A", "B")), AND("B", "C")), NOT(AND(AND("A", "B"), OR("B", "C")))], "hard"),
     q_formula(C6, [XOR(AND("A", "B"), "C"), OR(XOR("A", "B"), "C"), AND(OR("A", "B"), "C")]),
     q_formula(C7, [OR(AND("A", NOT("B")), "C"), NOR(AND("A", "B"), "C"), AND(NOT(AND("A", NOT("B"))), "C")], "hard"),
     q_formula(AND(NOT("A"), NOT("B")), [NOT(AND("A", "B")), OR(NOT("A"), NOT("B")), NOT(OR(NOT("A"), "B"))], "easy"),
     q_formula(OR(AND("A", NOT("C")), AND("B", "C")), [AND(OR("A", NOT("C")), OR("B", "C")), OR(AND("A", "C"), AND("B", NOT("C"))), OR(AND("A", NOT("C")), "B")], "hard"),
     SQ("Sxemaning oxirgi elementi EMAS bo‘lsa, formula qanday ko‘rinishda bo‘ladi?", "¬( … ) — butun ifodaning inkori", ["… ∧ … — kon’yunksiya", "… ∨ … — diz’yunksiya",
                                                                                                                          "… → … — implikatsiya"], "Oxirgi element — tashqi amal.", "easy"),
     q_formula(NOT(AND(OR("A", "B"), "C")), [AND(NOT(OR("A", "B")), "C"), OR(NOT(OR("A", "B")), "C"), NOT(OR(AND("A", "B"), "C"))], "medium")])

# ================= 3.1.3.04 — ifodadan sxema =================


def q_gates(c, d="medium"):
    n = gates(c)
    return O(f"{disp(c)} ifodasi uchun sxema yig‘ilmoqda (har amal — alohida element, inkor ham). Nechta mantiqiy element kerak?", n,
             ["Har ∧, ∨, ⊕ va ¬ — bitta element.", f"Amallarni sanaymiz: {n}."], d)


def q_last(c, d="easy"):
    long = {"AND": "VA (kon’yunktor)", "OR": "YOKI (diz’yunktor)", "NOT": "EMAS (invertor)", "XOR": "XOR (istisno yoki)"}
    right = long[c[0]]
    wrong = [v for k, v in long.items() if k != c[0]][:3]
    return SQ(f"{disp(c)} ifodasining sxemasida chiqishga eng yaqin (oxirgi) element qaysi?", right, wrong,
              "Oxirgi element — formulada eng oxirida bajariladigan amal (qavs tashqarisidagi).", d)


t04 = tur("Ifodadan sxema qurish", "hisob", [
    T("Bajarilish tartibi — elementlar tartibi",
      "Ifodadan sxema qurishda har amal alohida element bo‘ladi: ¬ — invertor, ∧ — VA, ∨ — YOKI. Elementlar amallarning bajarilish "
      "tartibida joylashadi: qavs ichidagilari kirishga yaqin, eng oxirgi bajariladigani (qavs tashqarisidagi) — chiqishda. Elementlar "
      "soni = amallar soni (har inkor ham alohida). Testda tez yo‘l: ifodani ustuvorlik bo‘yicha qavslab chiqing — eng tashqi amal "
      "oxirgi element."),
    Q("¬A ∨ B ifodasida nechta element kerak?", ["2", "1", "3", "4"], 0, "To‘g‘ri: invertor (¬A) va YOKI."),
], [M("Amallarni sanash", ["Ifodani to‘liq qavslang.", "Har amalni (inkor ham) bir element deb sanang.", "Eng tashqi amal — oxirgi element."])],
    [q_gates(C1, "easy"), q_gates(C3), q_gates(C5), q_gates(NOT(OR(AND("A", NOT("B")), "C")), "hard"), q_last(C1), q_last(C2), q_last(C3, "medium"), q_last(C6),
     q_gates(OR(AND(NOT("A"), "B"), AND("A", NOT("B"))), "medium"),
     O("Faqat 2 kirishli VA-EMAS elementlaridan invertor (¬A) yasash uchun nechta element kerak?", 1, ["NAND ning ikkala kirishiga A beriladi: ¬(A ∧ A) = ¬A.", "Javob: 1."], "hard"),
     q_last(AND(NOT("A"), OR("B", "C")), "easy")])

# ================= 3.1.3.05 — summator =================
t05 = tur("Yarim summator va summator", "hisob", [
    T("Ikki bitni qo‘shish",
      "Yarim summator ikki bitni (A, B) qo‘shadi: yig‘indi S = A ⊕ B, ko‘chirish (keyingi xonaga o‘tadigan) P = A ∧ B. To‘liq summator "
      "uchinchi kirish — oldingi xonadan ko‘chirish C bilan ishlaydi: S = A ⊕ B ⊕ C (1 lar soni toq bo‘lsa 1), P = 1, agar kamida ikkita "
      "kirish 1 bo‘lsa. Ko‘p xonali sonlar xonama-xona summatorlar zanjirida qo‘shiladi. Testda tez yo‘l: S — 1 lar soni juft-toqligi, "
      "P — 1 lar soni ≥ 2 mi."),
    TB("Yarim summator", ["A", "B", "S", "P"], [["0", "0", "0", "0"], ["0", "1", "1", "0"], ["1", "0", "1", "0"], ["1", "1", "0", "1"]]),
    Q("Yarim summator: A = 1, B = 1. S va P?", ["S = 0, P = 1", "S = 1, P = 0", "S = 1, P = 1", "S = 0, P = 0"], 0, "To‘g‘ri: 1 + 1 = 10₂."),
], [M("Sanash", ["Kirishlardagi 1 larni sanang.", "S = soni toq bo‘lsa 1.", "P = soni 2 yoki 3 bo‘lsa 1."])],
    [O("To‘liq summator: A = 1, B = 1, C = 1. Yig‘indi S nechaga teng?", 1, ["1 lar soni 3 — toq.", "S = 1."], "medium", hint="0 yoki 1"),
     O("To‘liq summator: A = 1, B = 0, C = 1. Ko‘chirish P nechaga teng?", 1, ["1 lar soni 2.", "P = 1."], "medium", hint="0 yoki 1"),
     O("Yarim summator: A = 0, B = 1. Ko‘chirish P nechaga teng?", 0, ["P = A ∧ B = 0."], "easy", hint="0 yoki 1"),
     SQ("Yarim summatorda yig‘indi S qaysi amal bilan hisoblanadi?", "A ⊕ B (XOR)", ["A ∧ B", "A ∨ B", "¬A"], "Yig‘indi — XOR, ko‘chirish — VA.", "easy"),
     SQ("Yarim summatorda ko‘chirish P qaysi amal bilan hisoblanadi?", "A ∧ B (VA)", ["A ⊕ B", "A ∨ B", "¬(A ∧ B)"], "1 + 1 bo‘lgandagina ko‘chirish bor.", "easy"),
     O("To‘liq summator 8 ta kirish holatidan nechtasida ko‘chirish P = 1 bo‘ladi?", sum(1 for r in itertools.product([0, 1], repeat=3) if sum(r) >= 2),
       ["P = 1 — kamida ikkita kirish 1.", "011, 101, 110, 111 — 4 ta."], "medium"),
     O("To‘liq summator 8 ta kirish holatidan nechtasida yig‘indi S = 1 bo‘ladi?", sum(1 for r in itertools.product([0, 1], repeat=3) if sum(r) % 2),
       ["S = 1 — 1 lar soni toq.", "001, 010, 100, 111 — 4 ta."], "medium"),
     O("Ikki 4 xonali ikkilik sonni qo‘shish uchun nechta to‘liq summator kerak (eng kichik xona uchun ham to‘liq summator ishlatilsa)?", 4,
       ["Har xona — bitta summator.", "4 xona — 4 ta."], "easy"),
     O("1011₂ + 0110₂ qo‘shilganda eng kichik xonadan keyingi (2-xonaga o‘tadigan) ko‘chirish nechaga teng?", (1 & 0), ["Eng kichik xonalar: 1 + 0 = 1, ko‘chirish 0."], "medium", hint="0 yoki 1"),
     O("1011₂ + 0110₂ yig‘indisini ikkilikda yozing.", bin(0b1011 + 0b0110)[2:], ["11 + 6 = 17.", "17 = 10001₂."], "medium", hint="Ikkilik sonni kiriting"),
     SQ("Summator qaysi qurilmaning asosiy qismi?", "protsessorning arifmetik-mantiqiy qurilmasi", ["monitor", "klaviatura", "qattiq disk"], "Qo‘shish — AMQ.", "easy")])

# ================= dars boshidagi attestatsiya savollari =================
ATT = {
    "3.1.3.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Qaysi mantiqiy element kirishlar har xil bo‘lgandagina 1 beradi?", "XOR (istisno yoki)", ["VA", "YOKI", "VA-EMAS"],
                                                         "XOR — farq detektori.", "easy")),
    # 19486 (Attestatsiya 2024-10) — rasmli sxemaning matnli shakli
    "3.1.3.02": A("Attestatsiyaga o‘xshash savol", 0, q_zero(OR(NOT("A"), AND("A", "B")), 0)),
    # 18117 (Attestatsiya 2022-03) — rasmli sxemaning matnli shakli
    "3.1.3.03": A("Attestatsiyaga o‘xshash savol", 0, q_formula(AND(OR("A", "B"), NOT("C")), [OR(AND("A", "B"), NOT("C")), AND(OR("A", "B"), "C"),
                                                                                           NOT(AND(OR("A", "B"), "C"))])),
    "3.1.3.04": A("Attestatsiyaga o‘xshash savol", 0, q_gates(OR(AND("A", NOT("B")), NOT("C")))),
    "3.1.3.05": A("Attestatsiyaga o‘xshash savol", 0, O("Yarim summatorga A = 1, B = 1 berildi. Yig‘indi S nechaga teng?", 0,
                                                        ["S = A ⊕ B = 1 ⊕ 1 = 0.", "Ko‘chirish P = 1 (1 + 1 = 10₂)."], "easy", hint="0 yoki 1")),
}

if __name__ == "__main__":
    yoz("3.1.3", [(f"3.1.3.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05], 1)], ATT)

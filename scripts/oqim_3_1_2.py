"""3.1.2 «Rostlik jadvallari» dars oqimi: app/content/oqim/3.1.2.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 24 savol — «jadvalga mos ifoda» 13, sonli shart 6, jadval tuzish 2).
Javoblar rostlik jadvallarini to'liq hisoblash bilan topiladi; variantlardan aynan bittasi mos kelishi kod bilan tekshiriladi.
Manbadagi 18223/18245 («jadvaldagi sonlar yig'indisi») shartlari noaniq — ishlatilmadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_3_1_2.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, tur, yoz  # noqa: E402
from oqim_3_1_1 import ev, imp, q_equiv, q_tt, table  # noqa: E402,F401

# ================= 3.1.2.01 — jadval tuzish =================


def q_rows(n, d="easy"):
    return O(f"{n} ta o‘zgaruvchili mantiqiy ifodaning rostlik jadvalida nechta qator (o‘zgaruvchilar to‘plami) bor?", 2 ** n,
             [f"Har o‘zgaruvchi 2 qiymat oladi: 2^{n}.", f"Javob: {2 ** n}."], d)


def q_count_true(disp, py, names, d="medium"):
    t = table(py, names)
    return O(f"{disp} ifodasining rostlik jadvalida nechta qatorda natija 1 (rost)?", t.count("1"),
             [f"{len(names)} o‘zgaruvchi — {2 ** len(names)} qator.", f"Ustun: {t}.", f"Rost qatorlar: {t.count('1')}."], d)


t01 = tur("Rostlik jadvalini tuzish", "hisob", [
    T("Qatorlar va ustunlar",
      "n ta o‘zgaruvchi bo‘lsa jadvalda 2^n qator: ikki o‘zgaruvchi — 4, uchta — 8. Qatorlar ikkilik sanoq tartibida yoziladi: 000, 001, "
      "010 … 111. Murakkab ifoda uchun oraliq ustunlar qo‘shiladi (¬A, A ∧ B …), oxirgisi — natija. Sonli shartda (X > 1) ∧ (X < 3) "
      "har shart alohida rost-yolg‘on bo‘ladi, natija — ular ustidagi amal. Testda tez yo‘l: natija 1 bo‘ladigan qatorlarni sanash "
      "uchun avval natijani 0 qiladigan sodda holatni toping."),
    Q("3 ta o‘zgaruvchili ifoda jadvalida nechta qator?", ["8", "6", "3", "9"], 0, "To‘g‘ri: 2³ = 8."),
], [M("Jadval tuzish", ["Qatorlar soni — 2^n, tartibi — ikkilikda sanash.", "Oraliq ustunlarni ustuvorlik tartibida to‘ldiring.", "Natija ustunini yozing."])],
    [q_rows(2), q_rows(4), q_rows(5, "medium"),
     q_count_true("A ∧ B ∨ C", "(A and B) or C", "ABC"), q_count_true("A → B", "imp(A, B)", "AB", "easy"), q_count_true("¬A ∧ (B ∨ C)", "(not A) and (B or C)", "ABC"),
     q_count_true("(A ∨ B) ∧ (C ∨ D)", "(A or B) and (C or D)", "ABCD", "hard"), q_tt("(A ∨ B) ∧ ¬C", "(A or B) and not C", "ABC", "hard"),
     O("(X > 1) ∧ (X < 5) rost bo‘ladigan nechta butun X bor?", 3, ["X > 1 va X < 5: X = 2, 3, 4.", "Javob: 3."], "easy"),
     O("«N juft» ∧ «N 3 ga bo‘linadi» = ROST. 1 dan 30 gacha nechta shunday N bor?", sum(1 for n in range(1, 31) if n % 6 == 0), ["Ikkala shart: N 6 ga bo‘linadi.", "6, 12, 18, 24, 30 — 5 ta."], "medium"),
     q_count_true("A ⊕ B ⊕ C", "(A != B) != C", "ABC", "hard")])

# ================= 3.1.2.02 / 04 — jadvalga mos ifoda =================

DISP = {"∩": "∧", "∪": "∨"}


def show_table(rows, names, res="X"):
    return "; ".join(" ".join(f"{n}={v}" for n, v in zip(names, r[:-1])) + f" → {res}={r[-1]}" for r in rows)


def q_match(rows, names, opts, d="hard", res="X", auto=True):
    """rows: [(qiymatlar..., natija)]; opts: [(ko'rinish, python)] — aynan bittasi barcha qatorlarga mos."""
    ok = [o for o in opts if all(int(ev(o[1], **dict(zip(names, r[:-1])))) == r[-1] for r in rows)]
    if len(ok) > 1 and auto and opts[0] in ok:            # o'zimiz tuzgan qatorlar noaniq — to'g'ri javob (1-variant) uchun boshqa qatorlar
        rows = rand_rows(opts[0][1], names, [r[:-1] for r in rows], opts)
        ok = [o for o in opts if all(int(ev(o[1], **dict(zip(names, r[:-1])))) == r[-1] for r in rows)]
    assert len(ok) == 1, ok
    st = []
    for disp, py in opts:
        got = "".join(str(int(ev(py, **dict(zip(names, r[:-1]))))) for r in rows)
        st.append(f"{disp}: {got}")
    need = "".join(str(r[-1]) for r in rows)
    return SQ(f"{res} mulohaza uchun rostlik jadvali bo‘lagi: {show_table(rows, names, res)}. Quyidagi ifodalardan qaysi biri {res} ga mos?",
              ok[0][0], [o[0] for o in opts if o is not ok[0]],
              f"Har variantni jadval qatorlariga qo‘yamiz (kerak: {need}): " + "; ".join(st) + ".", d)


def rand_rows(py, names, picks, opts=None, n=4, seed=1):
    """picks bo'yicha qatorlar; opts berilsa va variantlardan bittadan ko'pi mos kelsa — barcha to'plamlardan (aralashtirilgan,
    seed bilan) shunday n qator tanlanadiki, faqat py mos keladi va natijada 0 ham, 1 ham bor."""
    rows = [tuple(r) + (int(ev(py, **dict(zip(names, r)))),) for r in picks]
    if opts is None or sum(all(int(ev(o[1], **dict(zip(names, r[:-1])))) == r[-1] for r in rows) for o in opts) == 1:
        return rows
    import random
    allr = list(itertools.product([0, 1], repeat=len(names)))
    rnd = random.Random(seed)
    for _ in range(5000):
        cand = [tuple(r) + (int(ev(py, **dict(zip(names, r)))),) for r in rnd.sample(allr, n)]
        if len({r[-1] for r in cand}) == 2 and sum(all(int(ev(o[1], **dict(zip(names, r[:-1])))) == r[-1] for r in cand) for o in opts) == 1:
            return cand
    raise AssertionError("qator topilmadi")


ABCDEF = "ABCDEF"
SIX = [("(A ∧ B) ∨ (C ∧ D) ∨ (E ∧ F)", "(A and B) or (C and D) or (E and F)"), ("(A ∨ D) ∧ (B ∨ E) ∧ (C ∨ F)", "(A or D) and (B or E) and (C or F)"),
       ("(B ∧ C) ∨ (A ∧ F) ∨ (D ∨ E)", "(B and C) or (A and F) or (D or E)"), ("(B ∧ E) ∨ ¬(A ∨ D) ∨ (C ∧ F)", "(B and E) or (not (A or D)) or (C and F)")]

t02 = tur("Murakkab ifodani jadval qatorlarida hisoblash", "hisob", [
    T("Qatorma-qator qo‘yib chiqing",
      "Ko‘p o‘zgaruvchili (A … F) ifodaning qiymatini bir qatorda topish uchun qiymatlarni qo‘yib, qavslardan boshlab hisoblang. "
      "Qisqa yo‘llar: ∨ zanjirida bitta rost qavs — natija 1; ∧ zanjirida bitta yolg‘on qavs — natija 0. «Jadvalga mos ifoda» savolida "
      "har variantni hamma berilgan qatorlarga qo‘yasiz — birinchi mos kelmagan qatorda variant tashlanadi. Testda tez yo‘l: natijasi "
      "boshqalaridan farq qiladigan qatordan boshlang."),
    Q("A=1, B=1, C=0, D=0, E=0, F=0. (A ∧ B) ∨ (C ∧ D) ∨ (E ∧ F) = ?", ["1", "0", "aniqlab bo‘lmaydi", "2"], 0, "To‘g‘ri: A ∧ B = 1 — ∨ zanjiri 1."),
], [M("Variantni chiqarish", ["Eng «g‘alati» qatorni tanlang.", "Har variantni shu qatorda hisoblang; mos kelmaganini tashlang.", "Qolganini boshqa qatorlarda tekshiring."])],
    [q_match(rand_rows(SIX[1][1], ABCDEF, [(1, 0, 1, 0, 1, 0), (0, 1, 0, 1, 1, 1), (0, 0, 1, 0, 1, 1), (1, 1, 0, 0, 0, 1)], SIX), ABCDEF, SIX),
     q_match(rand_rows(SIX[3][1], ABCDEF, [(0, 1, 1, 0, 1, 0), (1, 0, 0, 1, 0, 1), (1, 1, 0, 0, 0, 1), (0, 0, 1, 1, 1, 0)], SIX), ABCDEF, SIX),
     q_match(rand_rows("(not A) and (not B) and C and (not D)", "ABCD", [(0, 0, 1, 0), (0, 0, 1, 1), (1, 0, 1, 0)]), "ABCD",
             [("¬A ∧ ¬B ∧ C ∧ ¬D", "(not A) and (not B) and C and (not D)"), ("A ∧ B ∧ ¬C ∧ ¬D", "A and B and (not C) and (not D)"),
              ("A ∨ B ∨ ¬C ∨ ¬D", "A or B or (not C) or (not D)"), ("¬A ∨ B ∧ ¬C ∧ ¬D", "(not A) or (B and (not C) and (not D))")], "medium", "F"),
     O("A=1, B=0, C=1, D=0, E=1, F=0. (A ∨ D) ∧ (B ∨ E) ∧ (C ∨ F) qiymatini yozing.", int(ev(SIX[1][1], A=1, B=0, C=1, D=0, E=1, F=0)),
       ["A ∨ D = 1, B ∨ E = 1, C ∨ F = 1.", "1 ∧ 1 ∧ 1 = 1."], "easy", hint="0 yoki 1"),
     O("A=0, B=1, C=0, D=0, E=1, F=1. (B ∧ E) → (A ∨ C) qiymatini yozing.", int(ev("imp(B and E, A or C)", A=0, B=1, C=0, D=0, E=1, F=1)),
       ["B ∧ E = 1, A ∨ C = 0.", "1 → 0 = 0."], "medium", hint="0 yoki 1"),
     O("A=1, B=1, C=0, D=1. ¬(A ∧ B) ∨ (C ↔ D) qiymatini yozing.", int(ev("(not (A and B)) or (C == D)", A=1, B=1, C=0, D=1)),
       ["¬(1 ∧ 1) = 0.", "C ↔ D: 0 ↔ 1 = 0.", "0 ∨ 0 = 0."], "medium", hint="0 yoki 1"),
     q_match(rand_rows("A or B or (not C) or (not D)", "ABCD", [(0, 0, 1, 0), (0, 0, 1, 1), (1, 0, 1, 0), (1, 0, 1, 1)]), "ABCD",
             [("A ∨ B ∨ ¬C ∨ ¬D", "A or B or (not C) or (not D)"), ("¬A ∧ ¬B ∧ C ∧ ¬D", "(not A) and (not B) and C and (not D)"),
              ("A ∧ B ∧ ¬C ∧ ¬D", "A and B and (not C) and (not D)"), ("¬A ∨ B ∧ ¬C ∧ ¬D", "(not A) or (B and (not C) and (not D))")], "medium", "F"),
     O("K=0, L=1, M=1, N=1, O=0, P=0. (K ∧ L) ∨ (M ∧ N) ∨ (O ∧ P) qiymatini yozing.", 1, ["M ∧ N = 1.", "∨ zanjirida bitta 1 — natija 1."], "easy", hint="0 yoki 1"),
     O("A=1, B=0, C=1. (A → B) ∨ (B → C) ∧ ¬A qiymatini yozing.", int(ev("imp(A, B) or (imp(B, C) and not A)", A=1, B=0, C=1)),
       ["A → B = 0; B → C = 1; ¬A = 0; 1 ∧ 0 = 0.", "0 ∨ 0 = 0."], "hard", hint="0 yoki 1"),
     O("A=0, B=0, C=1, D=1, E=0, F=1. (B ∧ E) ∨ ¬(A ∨ D) ∨ (C ∧ F) qiymatini yozing.", int(ev(SIX[3][1], A=0, B=0, C=1, D=1, E=0, F=1)),
       ["B ∧ E = 0, ¬(A ∨ D) = 0, C ∧ F = 1.", "Natija 1."], "medium", hint="0 yoki 1")])

# ================= 3.1.2.03 — teng kuchlilik =================
t03 = tur("Teng kuchli ifodalarni jadval bilan tekshirish", "hisob", [
    T("Ustunlar bir xil bo‘lsa — teng kuchli",
      "Ikki ifoda teng kuchli (≡), agar o‘zgaruvchilarning barcha qiymatlarida natijalari bir xil bo‘lsa. Tekshirish: ikkala ifodaning "
      "rostlik jadvalini tuzing va natija ustunlarini solishtiring. Bitta qatorda farq bo‘lsa — teng kuchli emas (shu qator — qarshi "
      "misol). Testda tez yo‘l: avval ikki-uch «oson» qatorni (hammasi 0, hammasi 1) tekshiring — farq ko‘pincha shu yerda chiqadi."),
    Q("A ∧ B va B ∧ A teng kuchlimi?", ["ha", "yo‘q", "faqat A = 1 da", "faqat B = 0 da"], 0, "To‘g‘ri: kon’yunksiya o‘rin almashtirish qonuniga bo‘ysunadi."),
], [M("Ustun solishtirish", ["Ikkala ifoda uchun 00, 01, 10, 11 qatorlarini hisoblang.", "Ustunlarni solishtiring.", "Bir xil — teng kuchli; farqli qator — qarshi misol."])],
    [q_equiv("A ∨ (B ∧ C)", "A or (B and C)", [("(A ∨ B) ∧ (A ∨ C)", "(A or B) and (A or C)"), ("(A ∧ B) ∨ C", "(A and B) or C"), ("A ∧ (B ∨ C)", "A and (B or C)"),
                                               ("A ∨ B ∨ C", "A or B or C")], "ABC", "hard"),
     q_equiv("¬A ∨ ¬B", "(not A) or (not B)", [("¬(A ∧ B)", "not (A and B)"), ("¬(A ∨ B)", "not (A or B)"), ("A ∧ B", "A and B"), ("¬A ∧ ¬B", "(not A) and (not B)")], d="easy"),
     q_equiv("A ↔ B", "A == B", [("(A ∧ B) ∨ (¬A ∧ ¬B)", "(A and B) or ((not A) and (not B))"), ("A ⊕ B", "A != B"), ("A → B", "imp(A, B)"), ("A ∧ B", "A and B")]),
     q_equiv("A ⊕ B", "A != B", [("(A ∧ ¬B) ∨ (¬A ∧ B)", "(A and not B) or ((not A) and B)"), ("A ↔ B", "A == B"), ("A ∨ B", "A or B"), ("¬A ∨ ¬B", "(not A) or (not B)")], d="medium"),
     SQ("(A ∨ B) va (A ⊕ B) qaysi qatorda farq qiladi?", "A = 1, B = 1", ["A = 0, B = 0", "A = 0, B = 1", "A = 1, B = 0"], "1 ∨ 1 = 1, 1 ⊕ 1 = 0.", "medium"),
     SQ("A → B va B → A teng kuchlimi?", "yo‘q, A = 1, B = 0 da farq qiladi", ["ha, har doim teng", "yo‘q, A = 0, B = 0 da farq qiladi", "ha, faqat A = B da"],
        "1 → 0 = 0, lekin 0 → 1 = 1.", "medium"),
     q_equiv("¬(A → B)", "not imp(A, B)", [("A ∧ ¬B", "A and not B"), ("¬A → ¬B", "imp(not A, not B)"), ("¬A ∨ B", "(not A) or B"), ("A ∨ ¬B", "A or not B")], d="hard"),
     q_equiv("A → (B → C)", "imp(A, imp(B, C))", [("(A ∧ B) → C", "imp(A and B, C)"), ("(A → B) → C", "imp(imp(A, B), C)"), ("A ∧ B ∧ C", "A and B and C"),
                                                  ("A ∨ B ∨ C", "A or B or C")], "ABC", "hard"),
     O("A ∧ B va A ∨ B ifodalari 4 qatordan nechtasida bir xil qiymat oladi?", sum(ev("A and B", A=a, B=b) == ev("A or B", A=a, B=b) for a in (0, 1) for b in (0, 1)),
       ["Ustunlar: A ∧ B → 0001, A ∨ B → 0111.", "Bir xil: 00 va 11 qatorlari — 2 ta."], "medium"),
     O("¬A ∨ B va A → B ifodalari nechta qatorda farq qiladi?", 0, ["Ikkalasining ustuni — 1101.", "Farq yo‘q: 0."], "easy"),
     q_equiv("A ∧ (B ∨ ¬B)", "A and (B or not B)", [("A", "A"), ("B", "B"), ("1", "True"), ("A ∧ B", "A and B")], d="easy")])

# ================= 3.1.2.04 — jadvaldan ifoda =================
t04 = tur("Jadval bo‘lagidan ifodani aniqlash", "hisob", [
    T("Variantlarni qatorlarga qo‘ying",
      "Bunday savolda jadvalning bir necha qatori beriladi va 4 ta ifodadan mosini tanlash kerak. Har variantni har qatorga qo‘yib "
      "hisoblang — natija jadvaldagi X bilan bir xil chiqishi shart. Bir qatorda farq chiqdi — variant tashlanadi. Tez yo‘llar: "
      "X = 1 bo‘lgan qatorda ∧-zanjirli variantning hamma qavslari 1 bo‘lishi kerak; X = 0 bo‘lgan qatorda ∨-zanjirli variantning "
      "hamma qavslari 0 bo‘lishi kerak. 4 ta variant uchun odatda 2 ta qator yetadi."),
    Q("X = 0 bo‘lgan qatorda (A ∨ B) ∨ C variantining qavslari qanday bo‘lishi kerak?", ["hammasi 0", "hammasi 1", "kamida bittasi 1", "aniqlab bo‘lmaydi"], 0,
      "To‘g‘ri: diz’yunksiya 0 — barcha qismlari 0."),
], [M("Chiqarib tashlash", ["X = 0 qatorda ∨-zanjirli variantni, X = 1 qatorda ∧-zanjirli variantni tekshiring.", "Mos kelmaganini o‘chiring.", "Qolganini qolgan qatorlarda tasdiqlang."])],
    [q_match(rand_rows(SIX[0][1], ABCDEF, [(0, 0, 1, 1, 0, 1), (1, 1, 0, 0, 1, 0), (0, 1, 1, 1, 0, 0), (1, 0, 0, 0, 1, 1)], SIX), ABCDEF, SIX),
     q_match(rand_rows(SIX[2][1], ABCDEF, [(0, 1, 1, 0, 0, 1), (1, 0, 1, 0, 0, 1), (0, 1, 0, 0, 0, 0), (1, 0, 1, 0, 1, 0)], SIX), ABCDEF, SIX),
     q_match(rand_rows("(not A) and (not B) and (not C)", "ABC", [(1, 0, 0), (0, 0, 0), (1, 1, 1)]), "ABC",
             [("¬A ∧ ¬B ∧ ¬C", "(not A) and (not B) and (not C)"), ("¬A ∨ ¬B ∨ C", "(not A) or (not B) or C"), ("A ∨ B ∧ ¬C", "A or (B and not C)"),
              ("A ∧ B ∧ C", "A and B and C")], "medium", "x"),
     q_match(rand_rows("(not (A or B)) == (C and E)", ABCDEF, [(0, 1, 1, 0, 0, 1), (1, 0, 1, 0, 0, 1), (0, 0, 1, 0, 1, 0), (0, 0, 0, 1, 1, 0)]), ABCDEF,
             [("¬(A ∨ B) ↔ (C ∧ E)", "(not (A or B)) == (C and E)"), ("(B ∨ F) ↔ (A ∨ D)", "(B or F) == (A or D)"), ("(A ∧ C) → ¬(B ∧ F)", "imp(A and C, not (B and F))"),
              ("(B ∧ E) → (C ∧ D)", "imp(B and E, C and D)")]),
     q_match(rand_rows("(A or B) and not C", "ABC", [(1, 0, 0), (0, 0, 0), (1, 1, 1), (0, 1, 0)]), "ABC",
             [("(A ∨ B) ∧ ¬C", "(A or B) and not C"), ("A ∨ B ∨ C", "A or B or C"), ("A ∧ ¬C", "A and not C"), ("¬C", "not C")], "medium", "F"),
     q_match(rand_rows("imp(A, B) and C", "ABC", [(1, 0, 1), (0, 0, 1), (1, 1, 1), (1, 1, 0)]), "ABC",
             [("(A → B) ∧ C", "imp(A, B) and C"), ("A → (B ∧ C)", "imp(A, B and C)"), ("(A ∧ B) ∨ C", "(A and B) or C"), ("B ∧ C", "B and C")], "hard", "F"),
     q_match(rand_rows("A != B", "AB", [(0, 0), (0, 1), (1, 1)]), "AB",
             [("A ⊕ B", "A != B"), ("A ∨ B", "A or B"), ("A → B", "imp(A, B)"), ("¬A ∧ B", "(not A) and B")], "medium", "F"),
     q_match(rand_rows("(A or D) and (B or E) and (C or F)", ABCDEF, [(0, 0, 1, 1, 0, 1), (1, 1, 0, 0, 1, 0), (0, 1, 1, 1, 0, 0), (1, 0, 0, 0, 1, 1)]), ABCDEF,
             [("(A ∨ D) ∧ (B ∨ E) ∧ (C ∨ F)", SIX[1][1]), ("(A ∧ B) ∨ (C ∧ D) ∨ (E ∧ F)", SIX[0][1]), ("(B ∧ C) ∨ (A ∧ F) ∨ (D ∧ E)", "(B and C) or (A and F) or (D and E)"),
              ("(A ∨ B) ∧ (C ∨ D) ∧ (E ∨ F)", "(A or B) and (C or D) and (E or F)")]),
     q_match(rand_rows("(not A) or (not B) or C", "ABC", [(1, 0, 1), (1, 1, 0), (0, 0, 1)]), "ABC",
             [("¬A ∨ ¬B ∨ C", "(not A) or (not B) or C"), ("¬A ∧ ¬B ∧ ¬C", "(not A) and (not B) and (not C)"), ("A ∧ B ∧ C", "A and B and C"), ("A ∨ B ∧ ¬C", "A or (B and not C)")],
             "medium", "x"),
     q_match(rand_rows("imp(A or B, C)", "ABC", [(1, 0, 0), (0, 0, 0), (0, 1, 1), (1, 1, 0)]), "ABC",
             [("(A ∨ B) → C", "imp(A or B, C)"), ("A ∨ (B → C)", "A or imp(B, C)"), ("(A ∧ B) → C", "imp(A and B, C)"), ("A → (B ∨ C)", "imp(A, B or C)")], "hard", "F")])

# ================= 3.1.2.05 — rost to'plamlar soni =================
t05 = tur("Ifoda rost bo‘ladigan to‘plamlar soni", "hisob", [
    T("Yolg‘on holatlarni sanash oson",
      "«Nechta to‘plamda rost» — jadvalning natija 1 bo‘lgan qatorlari soni. Ko‘pincha teskarisini sanash osonroq: rost = 2^n − yolg‘on. "
      "∨-zanjir faqat hamma qism 0 bo‘lganda yolg‘on (bitta qator ko‘pincha); ∧-zanjir faqat hamma qism 1 bo‘lganda rost; implikatsiya "
      "faqat «1 → 0» da yolg‘on. Testda tez yo‘l: «faqat bitta holatda yolg‘on» bo‘lgan ifodalar uchun javob 2^n − 1."),
    Q("A ∨ B ∨ C nechta to‘plamda rost?", ["7", "1", "3", "8"], 0, "To‘g‘ri: faqat 000 da yolg‘on: 8 − 1 = 7."),
], [M("Teskari sanash", ["Ifoda qachon yolg‘on bo‘lishini toping.", "Yolg‘on qatorlarni sanang.", "2^n dan ayiring."])],
    [q_count_true("A ∨ B ∨ C", "A or B or C", "ABC", "easy"), q_count_true("A ∧ ¬B ∨ ¬C", "(A and not B) or not C", "ABC"),
     q_count_true("(A → B) ∧ (B → C)", "imp(A, B) and imp(B, C)", "ABC", "hard"), q_count_true("¬A ∧ ¬B ∧ C", "(not A) and (not B) and C", "ABC", "easy"),
     q_count_true("(A ∨ B) → C", "imp(A or B, C)", "ABC"), q_count_true("A ↔ B ↔ C", "(A == B) == C", "ABC", "hard"),
     q_count_true("(A ∧ B) ∨ (C ∧ D)", "(A and B) or (C and D)", "ABCD", "hard"), q_count_true("A → (B ∨ C)", "imp(A, B or C)", "ABC"),
     q_count_true("¬(A ∧ B ∧ C ∧ D)", "not (A and B and C and D)", "ABCD", "medium"),
     O("(X ≥ 6) ∧ ¬(X > 12) rost bo‘ladigan eng kichik butun X?", 6, ["X ≥ 6 va X ≤ 12.", "Eng kichigi — 6."], "easy"),
     q_count_true("(A ⊕ B) ∧ C", "(A != B) and C", "ABC", "medium")])

# ================= 3.1.2.06 — ustunlarni moslash =================


def q_cols(disp, py, names, perm, picks, d="hard"):
    """Jadval ustunlari aralash (perm — ustunlarning haqiqiy o'zgaruvchilari); qaysi ustun qaysi o'zgaruvchi — yagona javob."""
    def perms_for(rows):
        return ["".join(p) for p in itertools.permutations(names)
                if all(int(ev(py, **dict(zip(p, r[:-1])))) == r[-1] for r in rows)]
    rows_full = full(py, perm, picks)
    found = perms_for(rows_full)
    if len(found) > 1:                                   # noaniq — boshqa qatorlar (seed bilan)
        import random
        rnd, allr = random.Random(7), list(itertools.product([0, 1], repeat=len(names)))
        for _ in range(5000):
            rows_full = full(py, perm, rnd.sample(allr, len(picks)))
            if len({r[-1] for r in rows_full}) == 2 and perms_for(rows_full) == [perm]:
                break
        found = perms_for(rows_full)
    assert found == [perm], found
    shown = "; ".join(" ".join(map(str, r[:-1])) + f" → F={r[-1]}" for r in rows_full)
    return O(f"F({', '.join(names)}) = {disp} ifodasi uchun jadval bo‘lagi berilgan, ustunlar o‘zgaruvchilarga aralash tartibda mos: {shown}. "
             f"1-, 2-, 3-ustunlar qaysi o‘zgaruvchilarga mos? Harflarni ustunlar tartibida yozing.", found[0],
             ["Har bir tartibni (6 ta) qatorlarga qo‘yib tekshiramiz.", f"Barcha qatorlarga faqat {found[0]} tartibi mos keladi."], d,
             hint=f"Masalan, {''.join(names)}")


def full(py, perm, picks):
    out = []
    for r in picks:
        env = dict(zip(perm, r))
        out.append(tuple(r) + (int(ev(py, **env)),))
    return out


t06 = tur("Jadval bo‘lagi va o‘zgaruvchilarni moslash", "hisob", [
    T("Ustunni o‘zgaruvchiga bog‘lang",
      "Ustunlar nomsiz berilsa, qaysi ustun qaysi o‘zgaruvchi ekanini topish kerak. Ifodaning tuzilishidan foydalaning: masalan, "
      "F = (x → y) ∧ z da F = 1 bo‘lsa z = 1 — demak F = 1 qatorlarda doim 1 turgan ustun z. Keyin «1 → 0» bo‘lmasligi kerak: x = 1 "
      "bo‘lgan qatorda y ham 1. 3 o‘zgaruvchida 6 ta tartib bor — qolganini sinab ko‘rish mumkin. Testda tez yo‘l: avval ma’nosi aniq "
      "o‘zgaruvchini (∧ bilan bog‘langan) toping."),
    Q("F = x ∧ y ∧ ¬z, F = 1 bo‘lgan qatorda z qanday?", ["0", "1", "istalgan", "aniqlab bo‘lmaydi"], 0, "To‘g‘ri: ¬z = 1 bo‘lishi kerak."),
], [M("Mantiqiy kalit", ["F = 1 yoki F = 0 qatorlardan ma’nosi aniq o‘zgaruvchini toping.", "Qolganlarini implikatsiya/kon’yunksiya qoidasi bilan bog‘lang.", "Topilgan tartibni barcha qatorlarda tekshiring."])],
    [q_cols("(x → y) ∧ z", "imp(x, y) and z", "xyz", "zxy", [(1, 0, 0), (1, 1, 1), (1, 0, 1), (0, 1, 1)]),
     q_cols("(x ∧ ¬y) ∨ z", "(x and not y) or z", "xyz", "yzx", [(0, 0, 1), (1, 0, 1), (0, 1, 0), (1, 0, 0)]),
     q_cols("(x → y) ∧ ¬z", "imp(x, y) and not z", "xyz", "yzx", [(0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 1, 0)], "medium"),
     q_cols("(x ∨ ¬y) ∧ ¬z", "(x or not y) and not z", "xyz", "zyx", [(0, 1, 0), (0, 0, 1), (1, 1, 1), (0, 0, 0)]),
     q_cols("(x → y) ↔ z", "imp(x, y) == z", "xyz", "xzy", [(1, 1, 0), (0, 1, 0), (1, 1, 1), (1, 0, 1)]),
     q_cols("x ∧ (¬y ∨ z)", "x and (not y or z)", "xyz", "yxz", [(1, 1, 0), (0, 1, 1), (1, 1, 1), (0, 0, 1)]),
     q_cols("(x ∨ ¬y) → z", "imp(x or not y, z)", "xyz", "zyx", [(0, 1, 1), (1, 1, 1), (0, 0, 1), (0, 1, 0)]),
     q_cols("¬x ∧ (y → z)", "(not x) and imp(y, z)", "xyz", "yxz", [(1, 0, 0), (0, 0, 1), (1, 1, 0), (0, 0, 0)]),
     q_cols("x ⊕ (y → z)", "x != imp(y, z)", "xyz", "zxy", [(1, 0, 1), (1, 1, 1), (0, 1, 0), (0, 0, 1)]),
     q_cols("(x ∧ ¬y) ↔ z", "(x and not y) == z", "xyz", "xzy", [(1, 1, 1), (1, 1, 0), (0, 1, 1), (1, 0, 0)], "medium"),
     O("3 ta o‘zgaruvchi ustunlarini nechta usulda tartiblash mumkin?", 6, ["3! = 3 · 2 · 1 = 6."], "easy")])

# ================= dars boshidagi attestatsiya savollari =================
ATT = {
    # 18296 (Attestatsiya 2026)
    "3.1.2.01": A("Attestatsiya, 2026", 0, O("(X > 1) ∧ (X < 3) ifodaning qiymati ROST bo‘lishi uchun X o‘rniga qo‘yish mumkin bo‘lgan butun sonni aniqlang.", 2,
                                             ["X > 1 va X < 3.", "Yagona butun son — 2."], "easy")),
    # 18295 (Attestatsiya 2026)
    "3.1.2.02": A("Attestatsiya, 2026", 0, q_match([(0, 0, 1, 1, 0, 1, 0), (1, 1, 0, 0, 1, 0, 0), (0, 1, 1, 1, 0, 0, 1), (1, 0, 0, 0, 1, 1, 1)], ABCDEF, SIX)),
    "3.1.2.03": A("Attestatsiyaga o‘xshash savol", 0, q_equiv("¬(A ∧ ¬B)", "not (A and not B)", [("A → B", "imp(A, B)"), ("B → A", "imp(B, A)"), ("A ∧ B", "A and B"),
                                                                                                ("¬A ∧ B", "(not A) and B")], d="medium")),
    # 19522 (Attestatsiya 2026-10)
    "3.1.2.04": A("Attestatsiya, 2026-oktabr", 0, q_match([(0, 1, 0, 1, 0, 1, 0), (1, 0, 1, 0, 1, 0, 0), (0, 0, 0, 1, 1, 1, 1), (1, 1, 1, 0, 0, 0, 1)], ABCDEF,
                                                          [("(A ∨ B) ∧ (B ∨ E) ∧ (C ∨ F)", "(A or B) and (B or E) and (C or F)"),
                                                           ("(B ∧ E) ∨ (A ∧ D) ∨ (C ∧ F)", "(B and E) or (A and D) or (C and F)"),
                                                           ("(B ∧ C) ∨ (A ∧ F) ∨ (D ∧ F)", "(B and C) or (A and F) or (D and F)"),
                                                           ("(A ∧ B) ∨ (C ∧ D) ∨ (E ∧ F)", "(A and B) or (C and D) or (E and F)")])),
    "3.1.2.05": A("Attestatsiyaga o‘xshash savol", 0, q_count_true("¬A ∨ B ∧ C", "(not A) or (B and C)", "ABC")),
    "3.1.2.06": A("Attestatsiyaga o‘xshash savol", 0, q_cols("(x ∧ ¬y) ∨ ¬z", "(x and not y) or not z", "xyz", "zxy", [(1, 0, 1), (1, 1, 0), (1, 1, 1), (0, 1, 0)])),
}

if __name__ == "__main__":
    yoz("3.1.2", [(f"3.1.2.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06], 1)], ATT)

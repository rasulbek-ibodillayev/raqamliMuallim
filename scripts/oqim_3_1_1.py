"""3.1.1 «Mantiq algebrasi» dars oqimi: app/content/oqim/3.1.1.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 37 savol — «faqat bittasi rost» masalalari 9, ifoda qiymati 8,
sonli shartlar 6, amallar nomlari 5). Javoblar to'liq sanab chiqish (rostlik jadvallari, X qiymatlari) bilan hisoblanadi.
Manbadagi kalit xatolari: 18735 (X·(X+1) < 72 ∧ X² < 65, eng katta X) — to'g'risi 7 (manbada 8); 19490 (4-ifoda) — to'g'risi
«4 – noto'g'ri»; 19466 (qarindoshlik) — hech bir variant «amma» bermaydi, ishlatilmadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_3_1_1.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, SQ, T, TB, bilim, tur, yoz  # noqa: E402


def imp(a, b):
    return (not a) or b


ENV = {"imp": imp}


def ev(py, **v):
    return bool(eval(py, ENV, dict(v)))  # faqat shu skriptdagi ifodalar


def table(py, names="AB"):
    return "".join(str(int(ev(py, **dict(zip(names, bits))))) for bits in itertools.product([0, 1], repeat=len(names)))


RV = {True: "rost", False: "yolg‘on"}

# ================= 3.1.1.01 — «faqat bittasi rost» =================
NAMES = ["Ali", "Vali", "Soli"]


def solve_scores(claims, k_true, extra=lambda s: True, vals=(3, 4, 5)):
    out = []
    for p in itertools.permutations(vals):
        s = dict(zip(NAMES, p))
        if extra(s) and sum(c[1](s) for c in claims) == k_true:
            out.append(s)
    return out


def q_scores(claims, k_true, extra_txt, extra, d="medium", vals=(3, 4, 5)):
    sol = solve_scores(claims, k_true, extra, vals)
    assert len(sol) == 1, sol
    s = sol[0]
    right = ", ".join(f"{n} – {s[n]}" for n in NAMES)
    wrong = [", ".join(f"{n} – {p[i]}" for i, n in enumerate(NAMES)) for p in itertools.permutations(vals) if dict(zip(NAMES, p)) != s]
    kind = {1: "faqat bittasi rost", len(claims) - 1: "faqat bittasi yolg‘on", 0: "hammasi yolg‘on"}[k_true]
    return SQ(f"Ali, Vali va Soli imtihonda {', '.join(map(str, vals))} dan har xil ball olishdi. Mulohazalardan {kind}: "
              + "; ".join(f"«{c[0]}»" for c in claims) + f". {extra_txt} Har kim necha ball olgan?", right, wrong[:3],
              f"Barcha {len(list(itertools.permutations(vals)))} taqsimotni tekshiramiz: shartga faqat {right} mos keladi.", d)


def q_xalil(claims, k_true, d="medium", grades=(2, 3, 4, 5)):
    ok = [g for g in grades if sum(f(g) for _, f in claims) == k_true]
    assert len(ok) == 1, ok
    kind = {1: "faqat bittasi rost", len(claims) - 1: "faqat bittasi yolg‘on"}[k_true]
    return O("Xalilning bahosi haqida: " + "; ".join(f"{n}: «{t}»" for n, (t, _) in zip(NAMES, claims)) + f". Mulohazalardan {kind}. Xalil qanday baho olgan?",
             ok[0], [f"Har bir mumkin bahoni ({', '.join(map(str, grades))}) sinaymiz va rost mulohazalarni sanaymiz.",
                     "; ".join(f"{g} → {sum(f(g) for _, f in claims)} ta rost" for g in grades) + ".", f"Shartga mos: {ok[0]}."], d)


t01 = tur("«Faqat bittasi rost» masalalari", "hisob", [
    T("Hamma variantni sinab ko‘ring",
      "Mulohaza — rost yoki yolg‘onligi aniq bo‘lgan gap. «Faqat bittasi rost (yolg‘on)» masalasida eng ishonchli yo‘l — barcha "
      "mumkin bo‘lgan holatlarni (3 kishi va 3 ball — 6 ta taqsimot; baho — 2, 3, 4, 5) birma-bir tekshirish: har holatda nechta "
      "mulohaza rost ekanini sanang. Qo‘shimcha shart (masalan, «Soli 3 ball olmagan») avval ortiqcha holatlarni kesadi. Testda tez "
      "yo‘l: javob variantlarini o‘zini tekshiring — sanoq shartni qanoatlantirgani javob."),
    TB("Tekshirish jadvali (namuna)", ["Ali", "Vali", "Soli", "rost mulohazalar"], [["3", "4", "5", "…"], ["4", "3", "5", "…"], ["5", "4", "3", "…"]]),
    Q("«Faqat bittasi yolg‘on» bo‘lsa, 3 ta mulohazadan nechtasi rost?", ["2", "1", "0", "3"], 0, "To‘g‘ri: 3 − 1 = 2."),
], [M("Jadval bilan", ["Qo‘shimcha shartga zid holatlarni o‘chiring.", "Qolgan har holatda rost mulohazalarni sanang.", "Sanoq shartga teng holat — javob."]),
    M("Variantdan", ["Javob variantini oling.", "Mulohazalarni shu variant uchun tekshiring.", "Shart bajarilsa — to‘g‘ri."])],
    [q_scores([("Ali 5 ball olmagan", lambda s: s["Ali"] != 5), ("Vali 4 ball olmagan", lambda s: s["Vali"] != 4), ("Soli 4 ball olgan", lambda s: s["Soli"] == 4)],
              0, "Ali 4 ball olmagani ma’lum.", lambda s: s["Ali"] != 4),
     q_scores([("Ali 4 ball olgan", lambda s: s["Ali"] == 4), ("Vali 3 ball olmagan", lambda s: s["Vali"] != 3), ("Soli 5 ball olgan", lambda s: s["Soli"] == 5)],
              1, "Vali 5 ball olmagani ma’lum.", lambda s: s["Vali"] != 5, "hard"),
     q_xalil([("3 dan past baho olmadi", lambda g: g >= 3), ("4 dan past baho oldi", lambda g: g < 4), ("5 dan past baho oldi", lambda g: g < 5)], 2, grades=(3, 4, 5)),
     q_xalil([("2 dan yuqori baho oldi", lambda g: g > 2), ("3 dan yuqori baho oldi", lambda g: g > 3), ("4 dan yuqori baho oldi", lambda g: g > 4)], 1, "easy"),
     q_xalil([("5 olmadi", lambda g: g != 5), ("3 oldi", lambda g: g == 3), ("4 dan past oldi", lambda g: g < 4)], 1, "hard"),
     q_scores([("Ali 3 ball olmagan", lambda s: s["Ali"] != 3), ("Vali 3 ball olgan", lambda s: s["Vali"] == 3), ("Soli 5 ball olmagan", lambda s: s["Soli"] != 5)],
              2, "Soli 3 ball olmagani ma’lum.", lambda s: s["Soli"] != 3),
     q_xalil([("4 oldi", lambda g: g == 4), ("2 oldi", lambda g: g == 2), ("3 dan yuqori oldi", lambda g: g > 3)], 2, "medium"),
     SQ("Qaysi gap mulohaza emas?", "«Soat necha bo‘ldi?»", ["«Toshkent — O‘zbekiston poytaxti»", "«5 > 8»", "«Har bir kvadrat — to‘g‘ri to‘rtburchak»"],
        "So‘roq gap rost ham, yolg‘on ham emas — mulohaza emas.", "easy"),
     SQ("«2 · 2 = 5» mulohazasining qiymati qanday?", "yolg‘on", ["rost", "aniqlab bo‘lmaydi", "mulohaza emas"], "Mulohaza, lekin noto‘g‘ri — yolg‘on.", "easy"),
     q_scores([("Ali 4 ball olgan", lambda s: s["Ali"] == 4), ("Vali 4 ball olgan", lambda s: s["Vali"] == 4), ("Soli 3 ball olmagan", lambda s: s["Soli"] != 3)],
              2, "Ali 3 ball olmagani ma’lum.", lambda s: s["Ali"] != 3)])

# ================= 3.1.1.02 — inkor, kon'yunksiya, diz'yunksiya =================


def q_tt(disp, py, names="AB", d="medium"):
    t = table(py, names)
    rows = list(itertools.product([0, 1], repeat=len(names)))
    order = ", ".join("".join(map(str, r)) for r in rows)
    return O(f"{disp} ifodasining rostlik jadvali ustunini yozing ({names} = {order} tartibida, 0 va 1 lar ketma-ket).", t,
             [f"Har qator uchun hisoblaymiz: " + "; ".join(f"{''.join(map(str, r))} → {c}" for r, c in zip(rows, t)) + ".", f"Ustun: {t}."], d,
             hint="Masalan, 0110")


def q_val(disp, py, vals, d="easy"):
    v = ev(py, **vals)
    return SQ(f"{', '.join(f'{k} = {int(x)}' for k, x in vals.items())} bo‘lsa, {disp} ifodaning qiymati qanday?", RV[v] + f" ({int(v)})",
              [RV[not v] + f" ({int(not v)})", "aniqlab bo‘lmaydi", "ifoda noto‘g‘ri yozilgan"], f"Amallarni tartib bilan bajaramiz: natija {int(v)}.", d)


t02 = tur("Inkor, kon’yunksiya, diz’yunksiya", "hisob", [
    T("Uch asosiy amal",
      "Inkor (¬A, NOT, inversiya) — qiymatni teskarisiga o‘giradi. Kon’yunksiya (A ∧ B, AND, mantiqiy ko‘paytirish) — ikkalasi rost "
      "bo‘lsagina rost. Diz’yunksiya (A ∨ B, OR, mantiqiy qo‘shish) — kamida bittasi rost bo‘lsa rost. Rostlik jadvali 00, 01, 10, 11 "
      "tartibida yoziladi: A ∧ B → 0001, A ∨ B → 0111. Testda tez yo‘l: ∧ uchun bitta 0 yetadi — natija 0; ∨ uchun bitta 1 yetadi — natija 1."),
    TB("Rostlik jadvali", ["A", "B", "¬A", "A ∧ B", "A ∨ B"], [["0", "0", "1", "0", "0"], ["0", "1", "1", "0", "1"], ["1", "0", "0", "0", "1"], ["1", "1", "0", "1", "1"]]),
    Q("A = 1, B = 0. A ∧ B = ?", ["0", "1", "2", "aniqlab bo‘lmaydi"], 0, "To‘g‘ri: kon’yunksiyada bitta 0 — natija 0."),
], [M("Qisqa qoidalar", ["∧: bitta 0 → 0.", "∨: bitta 1 → 1.", "¬: teskarisi."])],
    [q_tt("A ∨ B", "A or B"), q_tt("¬A ∧ B", "(not A) and B"), q_tt("¬(A ∨ B)", "not (A or B)", d="hard"), q_tt("A ∨ ¬B", "A or not B"),
     q_val("¬A ∨ B", "(not A) or B", {"A": 1, "B": 0}), q_val("A ∧ ¬B", "A and not B", {"A": 1, "B": 0}), q_val("¬(A ∧ B)", "not (A and B)", {"A": 1, "B": 1}, "medium"),
     SQ("Mantiqiy ko‘paytirish va mantiqiy inkor amallarining boshqa nomlari qaysi?", "kon’yunksiya va inversiya", ["diz’yunksiya va implikatsiya", "kon’yunksiya va diz’yunksiya",
                                                                                                                 "ekvivalentlik va inversiya"], "∧ — kon’yunksiya, ¬ — inversiya.", "easy"),
     SQ("Diz’yunksiya qaysi amal?", "mantiqiy qo‘shish (YOKI, OR)", ["mantiqiy ko‘paytirish (VA)", "inkor (EMAS)", "implikatsiya"], "∨ — OR.", "easy"),
     q_tt("¬A ∨ ¬B", "(not A) or (not B)", d="medium"),
     SQ("Python da &, |, ~, ^ belgilari qanday amallar?", "bitli amallar", ["taqqoslash amallari", "arifmetik amallar", "satr amallari"],
        "and/or/not — mantiqiy, & | ~ ^ — bitli.", "medium")])

# ================= 3.1.1.03 — implikatsiya, ekvivalentlik, XOR =================
t03 = tur("Implikatsiya, ekvivalentlik, XOR", "hisob", [
    T("Qachon yolg‘on?",
      "Implikatsiya (A → B, «agar A bo‘lsa, B») faqat bitta holatda yolg‘on: A = 1, B = 0 (rostdan yolg‘on kelib chiqmaydi); "
      "jadvali 1101. A → B = ¬A ∨ B. Ekvivalentlik (A ↔ B, A ≡ B) — qiymatlar teng bo‘lsa rost: 1001. Istisno yoki (A ⊕ B, XOR) — "
      "qiymatlar har xil bo‘lsa rost: 0110; A ⊕ B = ¬(A ↔ B). Testda tez yo‘l: implikatsiyada faqat «1 → 0» holatini qidiring."),
    TB("Rostlik jadvali", ["A", "B", "A → B", "A ↔ B", "A ⊕ B"], [["0", "0", "1", "1", "0"], ["0", "1", "1", "0", "1"], ["1", "0", "0", "0", "1"], ["1", "1", "1", "1", "0"]]),
    Q("A → B qachon yolg‘on?", ["A = 1, B = 0", "A = 0, B = 1", "A = 0, B = 0", "A = 1, B = 1"], 0, "To‘g‘ri: rostdan yolg‘on kelib chiqmaydi."),
], [M("Yolg‘on holatni izlash", ["→: faqat 1 → 0 yolg‘on.", "↔: teng bo‘lsa 1.", "⊕: har xil bo‘lsa 1."])],
    [q_tt("A → B", "imp(A, B)", d="easy"), q_tt("A ↔ B", "A == B", d="easy"), q_tt("B → A", "imp(B, A)"), q_tt("¬A → B", "imp(not A, B)"),
     q_tt("A ⊕ B", "A != B", d="easy"), q_tt("(A → B) ∧ A", "imp(A, B) and A", d="hard"), q_val("A → ¬B", "imp(A, not B)", {"A": 1, "B": 1}, "medium"),
     q_val("(A ↔ B) ∨ A", "(A == B) or A", {"A": 0, "B": 1}, "medium"),
     SQ("A → B ga teng kuchli ifoda qaysi?", "¬A ∨ B", ["A ∨ ¬B", "¬A ∧ B", "A ∧ ¬B"], "Implikatsiya — ¬A ∨ B.", "medium"),
     SQ("A ⊕ B (istisno yoki) qachon rost?", "A va B har xil bo‘lsa", ["A va B teng bo‘lsa", "ikkalasi 1 bo‘lsa", "ikkalasi 0 bo‘lsa"], "XOR — farq.", "easy"),
     q_tt("A → (B → A)", "imp(A, imp(B, A))", d="hard")])

# ================= 3.1.1.04 — ustuvorlik va qiymat =================


def q_given(cond_txt, env, items, d="medium"):
    """items: [(ko'rinish, python, da'vo qiymati)] — har birining to'g'riligini aniqlash."""
    marks = [("to‘g‘ri" if int(ev(py, **env)) == claim else "noto‘g‘ri") for _, py, claim in items]
    right = "; ".join(f"{i + 1} – {m}" for i, m in enumerate(marks))
    wrong = []
    for combo in itertools.product(["to‘g‘ri", "noto‘g‘ri"], repeat=len(items)):
        t = "; ".join(f"{i + 1} – {m}" for i, m in enumerate(combo))
        if t != right:
            wrong.append(t)
    return SQ(f"Agar {cond_txt} bo‘lsa, ifodalarning to‘g‘ri yoki noto‘g‘riligini aniqlang: " + "; ".join(f"{i + 1}) {disp} = {claim}" for i, (disp, _, claim) in enumerate(items)) + ".",
              right, wrong[:3], f"Shartdan: {', '.join(f'{k} = {v}' for k, v in env.items())}. Har ifodani hisoblaymiz: "
              + ", ".join(f"{i + 1}) {int(ev(py, **env))}" for i, (_, py, _) in enumerate(items)) + ".", d)


t04 = tur("Amallar ustuvorligi va ifoda qiymati", "hisob", [
    T("Tartib: qavs, ¬, ∧, ∨, →, ↔",
      "Ifoda qiymatini hisoblashda tartib: avval qavslar, keyin inkor (¬), kon’yunksiya (∧), diz’yunksiya (∨), implikatsiya (→), "
      "ekvivalentlik (↔). «a ∧ b = 1» — demak a = 1 va b = 1; «¬a ∨ c = 0» — demak ¬a = 0 va c = 0, ya’ni a = 1, c = 0. Avval shartdan "
      "o‘zgaruvchilar qiymatini toping, keyin ifodaga qo‘ying. Testda tez yo‘l: ∧ zanjirida bitta 0 — butun zanjir 0."),
    Q("A = 1, B = 0, C = 1. A ∨ B ∧ C = ?", ["1", "0", "aniqlab bo‘lmaydi", "2"], 0, "To‘g‘ri: avval B ∧ C = 0, keyin A ∨ 0 = 1."),
], [M("Ikki qadam", ["Shartdan o‘zgaruvchilarni aniqlang (∧ = 1 → hammasi 1; ∨ = 0 → hammasi 0).", "Ifodani ustuvorlik bo‘yicha hisoblang."])],
    [q_given("a ∧ b = 1 va ¬a ∨ c = 0", {"a": 1, "b": 1, "c": 0},
             [("¬(a ∧ b) ∨ c", "(not (a and b)) or c", 1), ("(a ∧ c) ∧ (b ∨ c)", "(a and c) and (b or c)", 0), ("¬((a ∧ b) ∧ c) ∨ c", "(not ((a and b) and c)) or c", 0),
              ("(b ∨ ¬c) ∧ (¬a ∨ c)", "(b or not c) and ((not a) or c)", 1)], "hard"),
     q_given("a ∨ b = 0 va c → a = 1", {"a": 0, "b": 0, "c": 0}, [("a ∨ ¬c", "a or not c", 1), ("b ↔ c", "b == c", 0)]),
     q_given("a ∧ ¬b = 1 va b ∨ c = 1", {"a": 1, "b": 0, "c": 1}, [("a → b", "imp(a, b)", 0), ("(a ∧ c) ∨ b", "(a and c) or b", 1), ("¬c ∨ b", "(not c) or b", 1)]),
     O("A = rost, B = yolg‘on, C = rost, D = yolg‘on. (A ∧ B ∨ C ∧ D) ∧ (A ∨ B) qiymatini 0 yoki 1 bilan yozing.", int(ev("((A and B) or (C and D)) and (A or B)", A=1, B=0, C=1, D=0)),
       ["A ∧ B = 0, C ∧ D = 0 → 0 ∨ 0 = 0.", "0 ∧ (A ∨ B) = 0."], "medium", hint="0 yoki 1"),
     O("A = yolg‘on, B = rost. (B ∧ ¬B) ∧ A qiymatini 0 yoki 1 bilan yozing.", 0, ["B ∧ ¬B = 0 (har doim).", "0 ∧ A = 0."], "easy", hint="0 yoki 1"),
     SQ("A = yolg‘on, B = rost. Qaysi ifodalar bir xil qiymatga ega? 1) (B ∧ ¬B) ∧ A 2) ¬(A ∨ B ∧ A) 3) (¬A ∧ B) ∨ (A ∧ B)",
        "2, 3", ["1, 2", "1, 2, 3", "1, 3"], "1) 0; 2) B ∧ A = 0, A ∨ 0 = 0, ¬0 = 1; 3) 1 ∨ 0 = 1 — 2 va 3 teng (1).", "hard"),
     O("A = 1, B = 1, C = 0. ¬A ∨ B ∧ ¬C qiymatini yozing.", int(ev("(not A) or (B and not C)", A=1, B=1, C=0)), ["¬A = 0, ¬C = 1, B ∧ 1 = 1.", "0 ∨ 1 = 1."], "easy", hint="0 yoki 1"),
     O("A = 0, B = 1, C = 1. A ∨ B → C ∧ A qiymatini yozing.", int(ev("imp(A or B, C and A)", A=0, B=1, C=1)),
       ["Avval ∧ va ∨: A ∨ B = 1, C ∧ A = 0.", "1 → 0 = 0."], "hard", hint="0 yoki 1"),
     SQ("Qaysi amal birinchi bajariladi (qavssiz)?", "inkor (¬)", ["diz’yunksiya (∨)", "implikatsiya (→)", "ekvivalentlik (↔)"], "Tartib: ¬, ∧, ∨, →, ↔.", "easy"),
     O("A = 1, B = 0. ¬(A → B) ∨ B qiymatini yozing.", int(ev("(not imp(A, B)) or B", A=1, B=0)), ["A → B = 1 → 0 = 0.", "¬0 = 1; 1 ∨ 0 = 1."], "medium", hint="0 yoki 1"),
     q_given("a ∧ b ∧ c = 1", {"a": 1, "b": 1, "c": 1}, [("a → ¬b", "imp(a, not b)", 0), ("¬a ∨ ¬c", "(not a) or (not c)", 1)], "easy")])

# ================= 3.1.1.05 — sonli shartli ifodalar =================


def xs(f, lo=-100, hi=100):
    return [x for x in range(lo, hi + 1) if f(x)]


def q_num(disp, f, what, d="medium", lo=-100, hi=100):
    ok = xs(f, lo, hi)
    if what == "max":
        ans, word = max(ok), "eng katta"
    elif what == "min":
        ans, word = min(ok), "eng kichik"
    else:
        ans, word = len(ok), None
    if word:
        return O(f"{disp} mulohaza rost bo‘ladigan X ning {word} butun qiymatini toping.", ans,
                 ["Har bir shartni alohida yechib, umumiy oraliqni topamiz.", f"Rost bo‘ladigan X lar: {ok[0]} … {ok[-1]}" if len(ok) > 6 else f"Rost: {ok}.",
                  f"{word.capitalize()}: {ans}."], d)
    return O(f"{disp} mulohaza X ning [{lo}; {hi}] oraliqdagi nechta butun qiymatida rost?", ans,
             ["Har shartni alohida yechamiz va kesishmasini olamiz.", f"Mos X lar: {ok}." if len(ok) <= 12 else f"Mos X lar: {ok[0]} … {ok[-1]}.", f"Jami: {ans}."], d)


t05 = tur("Sonli shartli mantiqiy ifodalar", "hisob", [
    T("Har shartni alohida yeching",
      "X qatnashgan mantiqiy ifoda (X > 5) ∧ (X < 12) kabi yoziladi. ∧ — ikkala shartning kesishmasi, ∨ — birlashmasi, ¬(X > 5) — "
      "X ≤ 5. Avval har shartni oddiy tengsizlik sifatida yeching, keyin oraliqlarni birlashtiring. «Eng katta X» — umumiy oraliqning "
      "o‘ng chegarasi (qat’iy tengsizlikda chegara kirmaydi). Testda tez yo‘l: variantlardagi sonlarni ifodaga qo‘yib tekshiring — "
      "eng katta mos kelgani javob."),
    Q("(X > 3) ∧ (X < 7) rost bo‘ladigan eng katta butun X?", ["6", "7", "3", "4"], 0, "To‘g‘ri: 7 kirmaydi (qat’iy), javob 6."),
], [M("Oraliqlar", ["Har shartni tengsizlik sifatida yeching.", "¬ ni teskari tengsizlikka aylantiring.", "∧ — kesishma, ∨ — birlashma; chegaralarni tekshiring."]),
    M("Variant qo‘yish", ["Variantlarni kattadan kichikka tartiblang.", "Har birini ifodaga qo‘ying.", "Birinchi rost bo‘lgani — eng katta."])],
    [q_num("(X · (X + 1) < 90) ∧ (X · X < 70)", lambda x: x * (x + 1) < 90 and x * x < 70, "max"),
     q_num("¬(X < 6) ∧ (X < 15)", lambda x: not x < 6 and x < 15, "min", "easy"),
     q_num("(X > 10) ∨ ¬(X > 3)", lambda x: x > 10 or not x > 3, "count", "medium", 0, 20),
     q_num("¬((X > 8) ∨ (X < 2))", lambda x: not (x > 8 or x < 2), "count", "medium", 0, 20),
     q_num("(X · X < 50) ∧ ¬(X < 0)", lambda x: x * x < 50 and not x < 0, "max", "easy"),
     q_num("(X > 4) → (X > 9)", lambda x: imp(x > 4, x > 9), "count", "hard", 1, 15),
     q_num("(X mod 2 = 0) ∧ (X > 7) ∧ (X < 20)", lambda x: x % 2 == 0 and 7 < x < 20, "count", "medium", 0, 30),
     q_num("¬(X ≥ 25) ∧ (X mod 5 = 0)", lambda x: not x >= 25 and x % 5 == 0, "max", "medium"),
     q_num("((X < 5) → (X < 3)) ∧ (X ≥ 0)", lambda x: imp(x < 5, x < 3) and x >= 0, "count", "hard", 0, 10),
     q_num("(X · X > 30) ∧ (X < 0)", lambda x: x * x > 30 and x < 0, "max", "medium"),
     q_num("(X + 3 > 2 · X) ∧ (X > 0)", lambda x: x + 3 > 2 * x and x > 0, "max", "easy")])

# ================= 3.1.1.06–07 — qonunlar va soddalashtirish =================


def q_equiv(disp, py, cands, names="AB", d="medium"):
    t = table(py, names)
    ok = [c for c in cands if table(c[1], names) == t]
    assert len(ok) == 1, (disp, ok)
    return SQ(f"Quyidagi ifodalardan qaysi biri {disp} ga teng kuchli?", ok[0][0], [c[0] for c in cands if c is not ok[0]],
              f"Rostlik jadvallarini solishtiramiz: {disp} → {t}; " + ", ".join(f"{c[0]} → {table(c[1], names)}" for c in cands) + ".", d)


t06 = tur("Mantiq qonunlari", "hisob", [
    T("Asosiy qonunlar",
      "De Morgan: ¬(A ∧ B) = ¬A ∨ ¬B, ¬(A ∨ B) = ¬A ∧ ¬B. Ikki karra inkor: ¬¬A = A. Yutish: A ∨ A ∧ B = A, A ∧ (A ∨ B) = A. "
      "Taqsimot: A ∧ (B ∨ C) = A ∧ B ∨ A ∧ C. Uchinchisi istisno: A ∨ ¬A = 1; qarama-qarshilik: A ∧ ¬A = 0. Implikatsiya: A → B = ¬A ∨ B. "
      "Testda tez yo‘l: ikkala ifodaning rostlik jadvalini (4 qator) tuzib solishtiring — bir xil bo‘lsa teng kuchli."),
    Q("¬(A ∨ B) ga teng kuchli ifoda?", ["¬A ∧ ¬B", "¬A ∨ ¬B", "A ∧ B", "¬A ∨ B"], 0, "To‘g‘ri: De Morgan — ∨ ostidagi inkor ∧ ga aylanadi."),
], [M("Jadval bilan", ["Har ifodaning 00, 01, 10, 11 dagi qiymatini toping.", "Ustunlar bir xil — teng kuchli."]),
    M("Qonun bilan", ["Inkorni qavs ichiga kiriting (De Morgan).", "Ikki karra inkorni olib tashlang.", "Yutish qonunini qo‘llang."])],
    [q_equiv("¬(A ∧ B)", "not (A and B)", [("¬A ∨ ¬B", "(not A) or (not B)"), ("¬A ∧ ¬B", "(not A) and (not B)"), ("A ∨ B", "A or B"), ("¬A ∧ B", "(not A) and B")], d="easy"),
     q_equiv("A ∨ A ∧ B", "A or (A and B)", [("A", "A"), ("B", "B"), ("A ∧ B", "A and B"), ("A ∨ B", "A or B")]),
     q_equiv("A → B", "imp(A, B)", [("¬A ∨ B", "(not A) or B"), ("A ∨ ¬B", "A or not B"), ("¬A ∧ B", "(not A) and B"), ("A ∧ ¬B", "A and not B")], d="easy"),
     q_equiv("¬(¬A ∨ B)", "not ((not A) or B)", [("A ∧ ¬B", "A and not B"), ("¬A ∧ B", "(not A) and B"), ("A ∨ ¬B", "A or not B"), ("¬A ∨ ¬B", "(not A) or not B")], d="hard"),
     q_equiv("A ∧ (A ∨ B)", "A and (A or B)", [("A", "A"), ("A ∨ B", "A or B"), ("A ∧ B", "A and B"), ("B", "B")]),
     q_equiv("¬¬A ∧ B", "(not not A) and B", [("A ∧ B", "A and B"), ("¬A ∧ B", "(not A) and B"), ("A ∨ B", "A or B"), ("¬A ∨ ¬B", "(not A) or not B")], d="easy"),
     O("A ∨ ¬A ifodasi A ning har qanday qiymatida nimaga teng (0 yoki 1)?", 1, ["Uchinchisi istisno qonuni: A ∨ ¬A = 1."], "easy", hint="0 yoki 1"),
     O("A ∧ ¬A ifodasi har doim nimaga teng (0 yoki 1)?", 0, ["Qarama-qarshilik qonuni: A ∧ ¬A = 0."], "easy", hint="0 yoki 1"),
     q_equiv("A ∧ (B ∨ C)", "A and (B or C)", [("A ∧ B ∨ A ∧ C", "(A and B) or (A and C)"), ("A ∧ B ∨ C", "(A and B) or C"), ("A ∨ B ∧ C", "A or (B and C)"),
                                              ("(A ∨ B) ∧ C", "(A or B) and C")], "ABC", "medium"),
     q_equiv("¬(A → B)", "not imp(A, B)", [("A ∧ ¬B", "A and not B"), ("¬A ∨ B", "(not A) or B"), ("¬A ∧ ¬B", "(not A) and not B"), ("A ∨ B", "A or B")], d="hard"),
     SQ("De Morgan qonuni qaysi?", "¬(A ∧ B) = ¬A ∨ ¬B", ["¬(A ∧ B) = ¬A ∧ ¬B", "A ∨ A = 1", "A → B = A ∨ B"], "Inkor ichkariga kirganda ∧ ↔ ∨ almashadi.", "easy")])

t07 = tur("Ifodalarni soddalashtirish", "hisob", [
    T("Qisqartirib boring",
      "Soddalashtirish — ifodani teng kuchli, lekin qisqaroq ko‘rinishga keltirish. Tartib: implikatsiyani ¬A ∨ B ga almashtiring; "
      "De Morgan bilan inkorni o‘zgaruvchilar oldiga tushiring; ¬¬A = A; A ∨ ¬A = 1, A ∧ ¬A = 0; A ∨ 1 = 1, A ∧ 0 = 0, A ∨ 0 = A, "
      "A ∧ 1 = A; yutish: A ∨ A ∧ B = A. Testda tez yo‘l: o‘zgaruvchilarga 0/1 qo‘yib variantlarni sinang — mos kelmaydiganini tashlang."),
    Q("A ∨ 1 = ?", ["1", "A", "0", "¬A"], 0, "To‘g‘ri: bitta 1 bo‘lsa diz’yunksiya 1."),
], [M("Qoidalar zanjiri", ["→ ni ¬A ∨ B ga almashtiring.", "Inkorlarni De Morgan bilan ichkariga kiriting.", "1 va 0 qoidalari va yutish bilan qisqartiring."])],
    [q_equiv("(A ∨ B) ∧ (A ∨ ¬B)", "(A or B) and (A or not B)", [("A", "A"), ("B", "B"), ("1", "True"), ("A ∧ B", "A and B")], d="hard"),
     q_equiv("A ∧ B ∨ A ∧ ¬B", "(A and B) or (A and not B)", [("A", "A"), ("B", "B"), ("0", "False"), ("A ∨ B", "A or B")]),
     q_equiv("¬(¬A ∧ ¬B)", "not ((not A) and (not B))", [("A ∨ B", "A or B"), ("A ∧ B", "A and B"), ("¬A ∨ ¬B", "(not A) or not B"), ("¬A", "not A")], d="easy"),
     q_equiv("(A → B) ∧ (B → A)", "imp(A, B) and imp(B, A)", [("A ↔ B", "A == B"), ("A ⊕ B", "A != B"), ("A ∧ B", "A and B"), ("1", "True")]),
     q_equiv("A ∨ ¬A ∧ B", "A or ((not A) and B)", [("A ∨ B", "A or B"), ("A ∧ B", "A and B"), ("B", "B"), ("A", "A")]),
     q_equiv("¬A → A", "imp(not A, A)", [("A", "A"), ("¬A", "not A"), ("1", "True"), ("0", "False")], d="medium"),
     q_equiv("(A ∧ B) → A", "imp(A and B, A)", [("1", "True"), ("A", "A"), ("B", "B"), ("0", "False")], d="medium"),
     q_equiv("¬(A ∨ ¬B) ∨ A", "(not (A or not B)) or A", [("A ∨ B", "A or B"), ("A ∧ B", "A and B"), ("¬A ∨ B", "(not A) or B"), ("A", "A")], d="hard"),
     q_equiv("A ∧ (¬A ∨ B)", "A and ((not A) or B)", [("A ∧ B", "A and B"), ("A ∨ B", "A or B"), ("B", "B"), ("0", "False")]),
     q_equiv("(A ∨ B) ∧ ¬A", "(A or B) and not A", [("¬A ∧ B", "(not A) and B"), ("A ∧ ¬B", "A and not B"), ("B", "B"), ("¬A", "not A")]),
     q_equiv("A ⊕ 1", "A != True", [("¬A", "not A"), ("A", "A"), ("1", "True"), ("0", "False")], "A", "medium")])

# ================= 3.1.1.08 — Eyler–Venn =================


def q_venn(a, b, both, ask, d="medium", na="Futbol", nb="Shaxmat"):
    union = a + b - both
    data = {"A": a, "B": b, "AB": both, "U": union}
    shown = {"A": f"«{na}» — {a}", "B": f"«{nb}» — {b}", "AB": f"«{na} & {nb}» — {both}", "U": f"«{na} | {nb}» — {union}"}
    given = [k for k in ("A", "B", "AB", "U") if k != ask]
    q = {"A": f"«{na}»", "B": f"«{nb}»", "AB": f"«{na} & {nb}»", "U": f"«{na} | {nb}»"}[ask]
    return O(f"Qidiruv tizimida so‘rovlar natijalari (sahifalar soni): {'; '.join(shown[k] for k in given)}. {q} so‘roviga nechta sahifa topiladi? "
             "(& — VA, | — YOKI)", data[ask],
             ["Formula: |A ∪ B| = |A| + |B| − |A ∩ B|.", f"{union} = {a} + {b} − {both}.", f"Javob: {data[ask]}."], d)


t08 = tur("Eyler–Venn diagrammalari va so‘rovlar", "hisob", [
    T("Birlashma = A + B − kesishma",
      "Ikki to‘plam: |A ∪ B| = |A| + |B| − |A ∩ B|. Qidiruv tizimida «A & B» (VA) — kesishma (kamroq sahifa), «A | B» (YOKI) — "
      "birlashma (ko‘proq sahifa). Uch kattalik ma’lum bo‘lsa, to‘rtinchisi formuladan topiladi. Faqat A (B siz): |A| − |A ∩ B|. "
      "Testda tez yo‘l: «&» natijasi eng kichik, «|» natijasi eng katta bo‘lishi kerak — variantlarni shu bilan tekshiring."),
    TB("Misol", ["So‘rov", "Sahifalar"], [["Futbol", "300"], ["Shaxmat", "200"], ["Futbol & Shaxmat", "50"], ["Futbol | Shaxmat", "450"]]),
    Q("A = 30, B = 20, A ∩ B = 5. A ∪ B = ?", ["45", "50", "55", "25"], 0, "To‘g‘ri: 30 + 20 − 5 = 45."),
], [M("Formula", ["|A ∪ B| = |A| + |B| − |A ∩ B| ni yozing.", "Ma’lum uchtasini qo‘ying.", "Noma’lumini toping."])],
    [q_venn(300, 200, 50, "U", "easy"), q_venn(450, 380, 120, "AB"), q_venn(780, 650, 230, "B", "medium", "Kitob", "Kutubxona"),
     q_venn(5200, 3100, 1500, "A", "hard", "Python", "Java"), q_venn(1200, 900, 400, "U", "easy", "Matematika", "Fizika"),
     q_venn(640, 520, 160, "AB", "medium", "Olma", "Nok"),
     O("Sinfdagi 30 o‘quvchidan 18 tasi futbolni, 15 tasi shaxmatni yaxshi ko‘radi, 6 tasi hech birini. Nechtasi ikkalasini yaxshi ko‘radi?", 9,
       ["Kamida bittasini: 30 − 6 = 24.", "Ikkalasi: 18 + 15 − 24 = 9."], "hard"),
     O("«Ingliz» — 260, «Ingliz & Nemis» — 40, «Ingliz | Nemis» — 350. Faqat «Nemis» (Inglizsiz) so‘roviga nechta sahifa mos?", 90,
       ["Nemis: 350 − 260 + 40 = 130.", "Faqat Nemis: 130 − 40 = 90."], "hard"),
     SQ("Qaysi so‘rov eng kam sahifa topadi?", "Futbol & Shaxmat & Tennis", ["Futbol | Shaxmat", "Futbol", "Futbol | Shaxmat | Tennis"], "& qo‘shilgan sari natija kamayadi.", "easy"),
     SQ("Qaysi so‘rov eng ko‘p sahifa topadi?", "Futbol | Shaxmat | Tennis", ["Futbol & Shaxmat", "Futbol & Tennis", "Shaxmat"], "| qo‘shilgan sari natija ortadi.", "easy"),
     q_venn(820, 610, 300, "U", "medium", "Rasm", "Video")])

# ================= 3.1.1.09 — parametrli masalalar =================


def q_param_div(a, b, options, d="medium"):
    f = lambda x: not imp(x % a == 0, x % b == 0)  # noqa: E731
    ok = [x for x in options if f(x)]
    assert len(ok) == 1, ok
    return SQ(f"¬((X {a} ga karrali) → (X {b} ga karrali)) ifoda rost bo‘lishi uchun X quyidagilardan qaysi biri bo‘lishi mumkin?", str(ok[0]),
              [str(x) for x in options if x != ok[0]],
              f"¬(P → Q) = P ∧ ¬Q: X {a} ga karrali va {b} ga karrali emas.", d)


def q_amin(disp, f, rng=range(0, 200), xs_=range(1, 200), d="hard", word="eng kichik"):
    good = [a for a in rng if all(f(x, a) for x in xs_)]
    ans = min(good) if word == "eng kichik" else max(good)
    return O(f"{disp} ifoda istalgan natural X uchun rost bo‘ladigan A ning {word} natural qiymatini toping.", ans,
             ["Ifoda yolg‘on bo‘ladigan X larni toping — ular A ga shart qo‘yadi.", f"Barcha X lar uchun shart bajariladigan A lar ichida {word}: {ans}."], d)


t09 = tur("Parametrli mantiqiy masalalar", "hisob", [
    T("Yolg‘on bo‘ladigan holatni yoping",
      "Parametr A bo‘lgan masalada ifoda barcha X uchun rost bo‘lishi kerak. Usul: ifoda qachon yolg‘on bo‘lishi mumkinligini toping "
      "(implikatsiya — faqat «1 → 0» da) va A ni shunday tanlangki, bu holat yuz bermasin. ¬(P → Q) = P ∧ ¬Q. Karralilik: «X 3 ga "
      "karrali» — X mod 3 = 0. Testda tez yo‘l: variantdagi A ni qo‘yib, ifodani yolg‘on qiladigan X bor-yo‘qligini tekshiring."),
    Q("¬(P → Q) ga teng kuchli ifoda?", ["P ∧ ¬Q", "¬P ∨ Q", "¬P ∧ Q", "P ∨ Q"], 0, "To‘g‘ri: implikatsiya inkori — P rost, Q yolg‘on."),
], [M("Yolg‘on holat", ["→ ni ¬P ∨ Q ko‘rinishiga keltiring.", "Ifodani yolg‘on qiluvchi X lar oralig‘ini toping.", "Shu oraliqni A bilan yoping."]),
    M("Variant qo‘yish", ["Variantlardagi A ni qo‘ying.", "X ning bir necha qiymatida tekshiring.", "Hech qachon yolg‘on bo‘lmasa — mos."])],
    [q_param_div(6, 4, [18, 12, 24, 36]), q_param_div(2, 5, [15, 10, 20, 8]), q_param_div(4, 6, [12, 24, 20, 18], "hard"),
     q_amin("(X < A) ∨ (X > 15) ∨ (X < 5)", lambda x, a: x < a or x > 15 or x < 5, word="eng kichik"),
     q_amin("(X > 10) → (X > A)", lambda x, a: imp(x > 10, x > a), word="eng katta", d="medium"),
     q_amin("(X ≥ A) ∨ (X < 20) ∨ (X > 30)", lambda x, a: x >= a or x < 20 or x > 30, word="eng katta", d="hard"),
     q_amin("(X mod 6 = 0) → (X mod A = 0)", lambda x, a: imp(x % 6 == 0, x % a == 0), range(1, 60), d="hard", word="eng katta"),
     q_amin("(X > A) ∨ (X ≤ 8)", lambda x, a: x > a or x <= 8, word="eng katta", d="medium"),
     SQ("«X 6 ga karrali» mulohazasi qaysi X da rost?", "X = 18", ["X = 16", "X = 20", "X = 9"], "18 = 6 · 3.", "easy"),
     q_param_div(5, 3, [25, 15, 30, 9], "medium"),
     SQ("(X > 5) → (X > A) ifoda barcha X uchun rost bo‘lishi uchun A haqida nima deyish mumkin?", "A ≤ 5", ["A ≥ 6", "A = 10", "A > 5"],
        "X > 5 bo‘lgan har X uchun X > A bo‘lishi kerak: X = 6 da 6 > A → A ≤ 5.", "medium")])

# ================= dars boshidagi attestatsiya savollari =================
ATT = {
    # 18241 (Attestatsiya 2022-10)
    "3.1.1.01": A("Attestatsiya, 2022-oktabr", 0, q_scores([("Ali 3 ball olgan", lambda s: s["Ali"] == 3), ("Vali 5 ball olgan", lambda s: s["Vali"] == 5),
                                                            ("Soli 4 ball olmagan", lambda s: s["Soli"] != 4)], 1, "Agar Soli 3 ball olmagani ma’lum bo‘lsa.",
                                                           lambda s: s["Soli"] != 3)),
    # 19526 (Attestatsiya 2026-10) — rasmdagi jadval matn shaklida
    "3.1.1.02": A("Attestatsiyaga o‘xshash savol", 0, q_tt("A ∧ B", "A and B", d="easy")),
    "3.1.1.03": A("Attestatsiyaga o‘xshash savol", 0, q_tt("A → ¬B", "imp(A, not B)")),
    # 18350 (Attestatsiya 2026-04)
    "3.1.1.04": A("Attestatsiya, 2026-aprel", 0, q_given("a ∧ b = 1 va ¬a ∨ c = 0", {"a": 1, "b": 1, "c": 0},
                                                         [("¬(a ∧ b) ∨ c", "(not (a and b)) or c", 1), ("(a ∧ c) ∧ (b ∨ c)", "(a and c) and (b or c)", 0)])),
    # 18735 (Attestatsiya 2022) — manba kaliti 8, to'g'risi 7
    "3.1.1.05": A("Attestatsiya, 2022", 0, q_num("(X · (X + 1) < 72) ∧ (X · X < 65)", lambda x: x * (x + 1) < 72 and x * x < 65, "max")),
    "3.1.1.06": A("Attestatsiyaga o‘xshash savol", 0, q_equiv("¬(A ∨ ¬B)", "not (A or not B)", [("¬A ∧ B", "(not A) and B"), ("¬A ∨ B", "(not A) or B"),
                                                                                                ("A ∧ ¬B", "A and not B"), ("A ∨ B", "A or B")])),
    "3.1.1.07": A("Attestatsiyaga o‘xshash savol", 0, q_equiv("A ∨ A ∧ ¬B", "A or (A and not B)", [("A", "A"), ("¬B", "not B"), ("A ∧ ¬B", "A and not B"), ("A ∨ ¬B", "A or not B")])),
    "3.1.1.08": A("Attestatsiyaga o‘xshash savol", 0, q_venn(560, 420, 180, "U", "medium", "Informatika", "Matematika")),
    # 133 (Attestatsiya 2022)
    "3.1.1.09": A("Attestatsiya, 2022", 0, q_param_div(3, 7, [12, 21, 14, 17])),
}

if __name__ == "__main__":
    yoz("3.1.1", [(f"3.1.1.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07, t08, t09], 1)], ATT)

"""1.2.1a «Sanoq sistemalari» dars oqimi kontentini yozadi: app/content/oqim/1.2.1a.json.

Javoblar va yechim qadamlari kod bilan hisoblanadi (qo'lda hisob xatosi bo'lmasin). Turlar haqiqiy attestatsiya
savollaridan (raqamli_ai, 06.12 tahlili: 45 savol — 09 aralash ifoda 17, 07 o'n oltilik 13, 03–04 ikkilik 9, 05
sakkizlik 4). Ketma-ket yozish, baholar o'rtachasi, taqqoslash, kasr — 1.2.1b da.
Ishga tushirish: .venv/Scripts/python scripts/oqim_1_2_1a.py
"""
import json
from pathlib import Path

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
DIG = "0123456789ABCDEF"


def sub(b):
    return str(b).translate(SUB)


def sup(k):
    return str(k).translate(SUP)


def w(s, b):
    """Son yozuvi asos bilan: 101₂."""
    return f"{s}{sub(b)}"


def to_base(n, b):
    if n == 0:
        return "0"
    out = ""
    while n:
        out = DIG[n % b] + out
        n //= b
    return out


def expand_steps(s, b):
    """Yoyilgan shakl: 1·2⁴ + 0·2³ + … = N (nol hadlar tashlab yoziladi)."""
    n = int(s, b)
    k = len(s) - 1
    terms = [f"{int(c, 16)}·{b}{sup(k - i)}" for i, c in enumerate(s) if c != "0"]
    vals = [str(int(c, 16) * b ** (k - i)) for i, c in enumerate(s) if c != "0"]
    st = [f"Xonalarni o‘ngdan 0 dan raqamlaymiz va yoyamiz: {w(s, b)} = {' + '.join(terms)}."]
    if len(vals) > 1:
        st.append(f"= {' + '.join(vals)} = {n}.")
    else:
        st.append(f"= {n}.")
    return st, n


def divide_steps(n, b):
    """O'nlikdan b asosga — ketma-ket bo'lish."""
    st, m = [], n
    while m:
        q, r = divmod(m, b)
        st.append(f"{m} : {b} = {q}, qoldiq {DIG[r]}")
        m = q
    res = to_base(n, b)
    # Har bo'lish — alohida qadam: yarim yechilgan masalada faqat birinchi bo'lishlar ko'rinadi
    return [x + "." for x in st] + [f"Qoldiqlarni pastdan yuqoriga o‘qiymiz: {w(res, b)}."], res


def powers_steps(n):
    """O'nlikdan ikkilikka — 2 ning darajalari yig'indisi."""
    parts, m = [], n
    while m:
        p = m.bit_length() - 1
        parts.append(p)
        m -= 1 << p
    res = bin(n)[2:]
    return [f"{n} ni 2 ning darajalariga ajratamiz: {n} = {' + '.join(str(1 << p) for p in parts)}.",
            f"Bu darajalar: {', '.join('2' + sup(p) for p in parts)} — shu xonalarga 1, qolganiga 0.",
            f"Javob: {w(res, 2)}."], res


def group_steps(s, b, size):
    """8/16 → 2: har raqam triada/tetradaga."""
    pieces = [f"{c} → {bin(int(c, 16))[2:].zfill(size)}" for c in s]
    res = bin(int(s, b))[2:]
    # Har raqam — alohida qadam (yarim yechilgan masalada qolgan raqamlarni o'quvchi o'zi almashtiradi)
    return ([f"Har raqamni {size} xonali ikkilik guruhga almashtiramiz: {pieces[0]}."] + [f"{p}." for p in pieces[1:]]
            + [f"Guruhlarni yonma-yon yozamiz, boshidagi nollarni tashlaymiz: {w(res, 2)}."]), res


def ungroup_steps(s2, b, size):
    """2 → 8/16: o'ngdan guruhlash."""
    pad = (-len(s2)) % size
    t = "0" * pad + s2
    groups = [t[i:i + size] for i in range(0, len(t), size)]
    res = to_base(int(s2, 2), b)
    return [f"O‘ngdan {size} tadan guruhlaymiz (chapga kerakli nollar qo‘shiladi): {' '.join(groups)}.",
            f"Har guruhni raqamga almashtiramiz: {', '.join(g + '→' + DIG[int(g, 2)] for g in groups)}.",
            f"Javob: {w(res, b)}."], res


def O(text, value, steps, d="medium", hint="Faqat sonni kiriting"):
    return {"type": "open", "difficulty": d, "text": text, "data": {"hint": hint}, "answer": {"value": str(value)}, "qadamlar": steps}


def S(text, options, key, steps, d="medium"):
    return {"type": "single", "difficulty": d, "text": text, "data": {"options": options}, "answer": {"keys": [key]}, "qadamlar": steps}


def T(title, body):
    return {"kind": "text", "data": {"title": title, "body": body}}


def TB(title, head, rows):
    return {"kind": "table", "data": {"title": title, "head": head, "rows": rows}}


def Q(question, options, answer, why):
    ws = [""] * len(options)
    ws[answer] = why
    return {"kind": "quiz", "data": {"type": "choice", "title": "Aqliy hujum", "question": question, "options": options,
                                     "answer": answer, "why": ws, "idk": True}}


# ---------------- savol yasovchilar ----------------

def q_to_dec(s, b, d="medium"):
    st, n = expand_steps(s, b)
    return O(f"{w(s, b)} sonini o‘nlik sanoq sistemasiga o‘tkazing.", n, st + [f"Javob: {n}."], d)


def q_dec_to(n, b, d="medium", method="divide"):
    st, res = (powers_steps(n) if method == "powers" else divide_steps(n, b))
    hint = "Faqat sonni kiriting" if res.isdigit() else "Raqam va harflarni kiriting (masalan, 2F)"
    q = O(f"{n} sonini {b} lik sanoq sistemasiga o‘tkazing.", res, st, d, hint)
    return q


def q_group(s, b, size, d="medium"):
    st, res = group_steps(s, b, size)
    return O(f"{w(s, b)} sonini ikkilik sanoq sistemasiga o‘tkazing.", res, st, d)


def q_ungroup(s2, b, size, d="medium"):
    st, res = ungroup_steps(s2, b, size)
    hint = "Faqat sonni kiriting" if res.isdigit() else "Raqam va harflarni kiriting (masalan, 2F)"
    return O(f"{w(s2, 2)} sonini {b} lik sanoq sistemasiga o‘tkazing.", res, st, d, hint)


def q_hex_oct(s, d="hard"):
    s2 = bin(int(s, 16))[2:]
    pieces = ", ".join(f"{c} → {bin(int(c, 16))[2:].zfill(4)}" for c in s)
    st2, res = ungroup_steps(s2, 8, 3)
    return O(f"{w(s, 16)} sonini 8 lik sanoq sistemasiga o‘tkazing.", res,
             [f"Avval ikkilikka (tetradalar): {pieces}.", f"Ikkilikda: {w(s2, 2)}.", st2[0], st2[1], st2[2]], d)


def q_expr(parts, ops, target=10, d="hard"):
    """parts: [(yozuv, asos)], ops: ['+', '-', '*'] — chapdan o'ngga (ko'paytirish oldin)."""
    vals = [int(s, b) for s, b in parts]
    shown = " ".join(x for pair in zip([w(s, b) for s, b in parts], ops + [""]) for x in pair if x)
    expr = " ".join(x for pair in zip([str(v) for v in vals], ops + [""]) for x in pair if x).replace("*", "·")
    res_dec = eval(expr.replace("·", "*"))     # faqat shu skriptdagi sonlar
    expr = expr.replace(" - ", " − ")
    steps = ["Har bir sonni o‘nlikka o‘tkazamiz: " + ", ".join(f"{w(s, b)} = {v}" for (s, b), v in zip(parts, vals)) + ".",
             f"Hisoblaymiz: {expr} = {res_dec}."]
    shown = shown.replace("*", "·").replace(" - ", " − ")
    if target == 10:
        return O(f"Hisoblang va javobni o‘nlik sanoq sistemasida yozing: {shown} = ?", res_dec, steps + [f"Javob: {res_dec}."], d)
    st, res = divide_steps(res_dec, target)
    hint = "Faqat sonni kiriting" if res.isdigit() else "Raqam va harflarni kiriting (masalan, 2F)"
    return O(f"Hisoblang va javobni {target} lik sanoq sistemasida yozing: {shown} = ?", res, steps + st, d, hint)


def q_bin_op(a, b, op, d="medium"):
    x, y = int(a, 2), int(b, 2)
    r = {"+": x + y, "-": x - y, "*": x * y}[op]
    sym = {"+": "+", "-": "−", "*": "·"}[op]
    res = bin(r)[2:]
    return O(f"Ikkilik sanoq sistemasida hisoblang: {w(a, 2)} {sym} {w(b, 2)} = ?₂", res,
             [f"Testda tez yo‘l — o‘nlik orqali: {w(a, 2)} = {x}, {w(b, 2)} = {y}.", f"{x} {sym} {y} = {r}.",
              f"{r} ni ikkilikka qaytaramiz: {w(res, 2)}."], d)


def q_base_op(a, b, op, base, d="medium"):
    x, y = int(a, base), int(b, base)
    r = {"+": x + y, "-": x - y, "*": x * y}[op]
    sym = {"+": "+", "-": "−", "*": "·"}[op]
    res = to_base(r, base)
    hint = "Faqat sonni kiriting" if res.isdigit() else "Raqam va harflarni kiriting (masalan, 2F)"
    return O(f"{base} lik sanoq sistemasida hisoblang: {w(a, base)} {sym} {w(b, base)} = ?{sub(base)}", res,
             [f"O‘nlikka o‘tkazamiz: {w(a, base)} = {x}, {w(b, base)} = {y}.", f"{x} {sym} {y} = {r}.",
              f"{r} ni {base} likka qaytaramiz: {w(res, base)}."], d, hint)


def single_from(q, wrong):
    """Ochiq savolni variantli qilish (javob 3 belgidan uzun va son emas — masalan, 81FF)."""
    opts = [q["answer"]["value"]] + wrong
    return {**{k: v for k, v in q.items() if k not in ("data", "answer", "type")}, "type": "single",
            "data": {"options": opts}, "answer": {"keys": [0]}}


def check_hex(q):
    """Javobi 3 belgidan uzun va harfli bo'lsa — variantli qilish (06.12 qoidasi)."""
    v = q["answer"]["value"]
    if not v.isdigit() and len(v) > 3:
        n = int(v, 16)
        wrong = [to_base(n + 16, 16), to_base(n - 1, 16), v[::-1] if v[::-1] != v else to_base(n + 1, 16)]
        q = single_from(q, wrong)
    return q


# ---------------- turlar ----------------

t01 = {
    "nom": "Asos va raqamlar: son qaysi sistemada yozilishi mumkin",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Sanoq sistemasining asosi q — unda ishlatiladigan raqamlar soni: 0 dan q − 1 gacha. Ikkilikda 0, 1; sakkizlikda 0–7; "
          "o‘n oltilikda 0–9 va A=10, B=11, C=12, D=13, E=14, F=15. Sonni yozish mumkin bo‘lgan eng kichik asos = sondagi eng katta "
          "raqam + 1. Pozitsion sistemada raqamning qiymati turgan o‘rniga bog‘liq (o‘nlik), rim raqamlari — pozitsion emas."),
        Q("14362 sonini yozish mumkin bo‘lgan eng kichik asos qaysi?", ["7", "6", "5", "10"], 0,
          "To‘g‘ri: eng katta raqam 6, demak asos kamida 6 + 1 = 7."),
    ],
    "usullar": [{"nom": "Eng katta raqam + 1", "qadamlar": [
        "Sondagi eng katta raqamni toping (harf bo‘lsa — uning qiymatini: A=10 … F=15).",
        "Asos undan katta bo‘lishi shart: eng kichik asos = eng katta raqam + 1.",
        "«Bunday yozuv bo‘lishi mumkinmi?» — raqamlardan biri asosga teng yoki katta bo‘lsa, yo‘q."]}],
    "savollar": [
        O("14362 sonini yozish mumkin bo‘lgan eng kichik sanoq sistemasi asosini toping.", "7",
          ["Eng katta raqam — 6.", "Eng kichik asos: 6 + 1 = 7."], "easy"),
        O("2A7 sonini yozish mumkin bo‘lgan eng kichik asosni toping.", "11",
          ["Eng katta raqam — A, ya’ni 10.", "Eng kichik asos: 10 + 1 = 11."]),
        O("Sakkizlik sanoq sistemasidagi eng katta raqamni yozing.", "7", ["Asos 8 — raqamlar 0 dan 7 gacha.", "Javob: 7."], "easy"),
        O("O‘n oltilik sanoq sistemasidagi F raqami o‘nlikda nechaga teng?", "15", ["A=10, B=11, C=12, D=13, E=14, F=15.", "Javob: 15."], "easy"),
        S("Quyidagi yozuvlardan qaysi biri sakkizlik sanoq sistemasida bo‘lishi mumkin emas?", ["1782", "1777", "7000", "1234"], 0,
          ["Sakkizlikda faqat 0–7 raqamlari bor.", "1782 da 8 raqami bor — bo‘lishi mumkin emas."], "easy"),
        S("Quyidagilardan qaysi biri pozitsion bo‘lmagan sanoq sistemasi?", ["rim sanoq sistemasi", "o‘nlik sanoq sistemasi", "ikkilik sanoq sistemasi", "o‘n oltilik sanoq sistemasi"], 0,
          ["Rim raqamlarida belgining qiymati o‘rniga bog‘liq emas (X har joyda 10).", "Javob: rim sanoq sistemasi."], "easy"),
        O("5 lik sanoq sistemasida nechta raqam ishlatiladi?", "5", ["Asos — raqamlar soni: 0, 1, 2, 3, 4.", "Javob: 5."], "easy"),
    ],
}

t02 = {
    "nom": "Istalgan asosdan o‘nlikka: yoyilgan shakl",
    "tur": "hisob",
    "generator": "bin_dec_open",
    "nazariya": [
        T("Yoyilgan shakl",
          "Xonalarni o‘ngdan chapga 0, 1, 2, … deb raqamlang. Har raqamni asosning shu xona darajasiga ko‘paytirib qo‘shing: "
          "1011₂ = 1·2³ + 0·2² + 1·2¹ + 1·2⁰ = 8 + 2 + 1 = 11. Bu usul har qanday asosda ishlaydi va boshqa hamma masalalarning "
          "birinchi qadami."),
        TB("Darajalar", ["Daraja", "0", "1", "2", "3", "4"], [["2 ning", "1", "2", "4", "8", "16"], ["8 ning", "1", "8", "64", "512", "4096"],
                                                              ["16 ning", "1", "16", "256", "4096", "65536"]]),
        Q("213₈ da 2 raqami qaysi darajaga ko‘paytiriladi?", ["8²", "8¹", "8³", "8⁰"], 0,
          "To‘g‘ri: o‘ngdan 0, 1, 2 — chapdagi 2 raqami 2-xonada, ya’ni 8²."),
    ],
    "usullar": [{"nom": "Yoyilgan shakl", "qadamlar": [
        "Xonalarni o‘ngdan 0 dan boshlab raqamlang.", "Har raqamni asos darajasiga ko‘paytiring (nol raqamlarni tashlab keting).",
        "Hammasini qo‘shing."]},
        {"nom": "Testda tez yo‘l (ikkilik)", "qadamlar": [
            "1 turgan xonalar ostiga 2 ning darajalarini yozing: …, 16, 8, 4, 2, 1.", "Faqat 1 lar ostidagilarni qo‘shing."]}],
    "savollar": [q_to_dec("1011", 2, "easy"), q_to_dec("213", 8), q_to_dec("2A", 16), q_to_dec("1201", 3), q_to_dec("110101", 2),
                 q_to_dec("312", 4), q_to_dec("3F2", 16, "hard")],
}

t03 = {
    "nom": "O‘nlikdan ikkilikka va ikkilikdan o‘nlikka",
    "tur": "hisob",
    "generator": "dec_bin",
    "nazariya": [
        T("Ikki usul",
          "O‘nlikdan ikkilikka: 1) ketma-ket 2 ga bo‘lib, qoldiqlarni pastdan yuqoriga o‘qish; 2) tezroq — sonni 2 ning darajalari "
          "yig‘indisiga ajratish: 45 = 32 + 8 + 4 + 1, demak 101101₂. Ikkilikdan o‘nlikka — 1 lar ostidagi darajalarni qo‘shish. "
          "Testda: juft son ikkilikda 0 bilan, toq son 1 bilan tugaydi — variantlarning yarmi darhol tushadi."),
        TB("2 ning darajalari", ["2⁰", "2¹", "2²", "2³", "2⁴", "2⁵", "2⁶", "2⁷", "2⁸", "2⁹", "2¹⁰"],
           [["1", "2", "4", "8", "16", "32", "64", "128", "256", "512", "1024"]]),
        Q("Toq son ikkilikda qaysi raqam bilan tugaydi?", ["1", "0", "istalgan", "10"], 0,
          "To‘g‘ri: toq sonda 2⁰ = 1 albatta bor, shuning uchun oxirgi raqam 1."),
    ],
    "usullar": [{"nom": "2 ning darajalari", "qadamlar": [
        "Sondan katta bo‘lmagan eng katta 2 darajasini ayiring.", "Qoldiq bilan takrorlang, 0 qolguncha.",
        "Ayirilgan darajalar xonasiga 1, qolganlariga 0 yozing."]},
        {"nom": "Ketma-ket bo‘lish", "qadamlar": ["Sonni 2 ga bo‘lib, qoldiqni yozing.", "Bo‘linmani yana 2 ga bo‘ling, 0 qolguncha.",
                                                  "Qoldiqlarni pastdan yuqoriga o‘qing."]}],
    "savollar": [q_dec_to(45, 2, "easy", "powers"), q_dec_to(100, 2, "medium", "powers"), q_dec_to(151, 2, "medium", "divide"),
                 q_dec_to(77, 2, "medium", "powers"), q_dec_to(200, 2, "medium", "divide"), q_to_dec("1010000", 2, "easy"),
                 q_to_dec("11111111", 2), q_dec_to(1000, 2, "hard", "powers"),
                 O("Bog‘ yo‘lagi 12 × 40 m. Bitta qop shag‘al 110010₂ m² ga yetadi. Yo‘lakka kamida necha qop shag‘al kerak?", "10",
                   ["110010₂ = 32 + 16 + 2 = 50 m².", "Yo‘lak yuzasi: 12 · 40 = 480 m².", "480 : 50 = 9,6 — butun qop kerak: 10."], "hard"),
                 O("1010101₂ va 85₁₀ — bir xil sonmi? Bir xil bo‘lsa 1, aks holda 0 yozing.", "1",
                   ["1010101₂ ni yoyamiz: 64 + 16 + 4 + 1 = 85.", "Teng — javob 1.", "Tez tekshiruv: 85 toq, ikkilik yozuv ham 1 bilan tugaydi."], "easy")],
}

t04 = {
    "nom": "Ikkilikda qo‘shish, ayirish va ko‘paytirish",
    "tur": "hisob",
    "generator": "bin_add",
    "nazariya": [
        T("Ikki yo‘l",
          "Ustunda: 0 + 0 = 0, 0 + 1 = 1, 1 + 1 = 10 (0 yoziladi, 1 keyingi xonaga), 1 + 1 + 1 = 11. Ayirishda 0 − 1 bo‘lsa, "
          "chapdagi xonadan 1 olinadi va u 2 ga teng. Testda tez yo‘l: sonlarni o‘nlikka o‘tkazing, hisoblang, natijani ikkilikka "
          "qaytaring — xato qilish ehtimoli kamroq."),
        Q("Ikkilikda 1 + 1 nechaga teng?", ["10", "2", "11", "0"], 0, "To‘g‘ri: ikkilikda 2 raqami yo‘q, 1 + 1 = 10₂."),
    ],
    "usullar": [{"nom": "O‘nlik orqali", "qadamlar": ["Ikkala sonni o‘nlikka o‘tkazing.", "Amalni o‘nlikda bajaring.", "Natijani ikkilikka qaytaring."]},
                {"nom": "Ustunda", "qadamlar": ["Sonlarni o‘ng chetidan tekislab yozing.", "1 + 1 = 10: 0 yozib, 1 ni keyingi xonaga o‘tkazing.",
                                                "Ayirishda 0 − 1 bo‘lsa — chapdan 1 oling (u 2 ga teng)."]}],
    "savollar": [q_bin_op("1011", "110", "+", "easy"), q_bin_op("101011", "10101", "-"), q_bin_op("101011", "10", "*"),
                 q_bin_op("1111", "1", "+", "easy"), q_bin_op("11001", "111", "-"), q_bin_op("1001", "101", "*"),
                 O("Xona poli 1001₂ × 101₂ o‘lchamda. Tomoni 11₂ bo‘lgan kvadrat qismiga bo‘yoq yetmadi. Bo‘yalgan yuzani ikkilikda toping.", "100100",
                   ["O‘nlikka: 1001₂ = 9, 101₂ = 5, 11₂ = 3.", "Bo‘yalgan yuza: 9 · 5 − 3 · 3 = 45 − 9 = 36.", "36 = 32 + 4 → 100100₂."], "hard"),
                 q_bin_op("110110", "1011", "+")],
}

t05 = {
    "nom": "Sakkizlik va ikkilik: triadalar",
    "tur": "hisob",
    "nazariya": [
        T("Uchtadan guruh",
          "8 = 2³, shuning uchun sakkizlikning har bir raqami aynan 3 ta ikkilik raqamga (triadaga) to‘g‘ri keladi. 8 → 2: har raqamni "
          "3 xonali guruhga yozing (5 → 101, 0 → 000). 2 → 8: o‘ngdan 3 tadan guruhlang, chap guruhga nollar qo‘shing, har guruhni "
          "raqamga almashtiring. O‘nlik orqali o‘tish shart emas."),
        TB("Triadalar", ["0", "1", "2", "3", "4", "5", "6", "7"], [["000", "001", "010", "011", "100", "101", "110", "111"]]),
        Q("Sakkizlikdagi 6 raqami qaysi triadaga almashadi?", ["110", "101", "011", "111"], 0, "To‘g‘ri: 6 = 4 + 2 → 110."),
    ],
    "usullar": [{"nom": "Triadalar", "qadamlar": ["8 → 2: har raqam o‘rniga 3 xonali guruh.", "2 → 8: o‘ngdan 3 tadan guruhlab, har guruhni raqamga.",
                                                  "Boshidagi ortiqcha nollarni tashlang."]}],
    "savollar": [q_group("6042", 8, 3), q_group("17", 8, 3, "easy"), q_group("725", 8, 3), q_ungroup("101110", 8, 3, "easy"),
                 q_ungroup("1101011", 8, 3), q_ungroup("10000001", 8, 3), q_group("1234", 8, 3), q_ungroup("111000111", 8, 3, "hard")],
}

t06 = {
    "nom": "Sakkizlikda amallar",
    "tur": "hisob",
    "nazariya": [
        T("O‘nlik orqali",
          "Sakkizlikda 7 + 1 = 10₈. Ustunda qo‘shganda yig‘indi 8 yoki undan katta bo‘lsa, 8 ni ayirib, keyingi xonaga 1 o‘tkaziladi. "
          "Testda tezroq: sonlarni o‘nlikka o‘tkazing, hisoblang, natijani ketma-ket 8 ga bo‘lib qaytaring."),
        Q("Sakkizlikda 7 + 1 nechaga teng?", ["10", "8", "11", "0"], 0, "To‘g‘ri: 8 raqami yo‘q, 7 + 1 = 10₈."),
    ],
    "usullar": [{"nom": "O‘nlik orqali", "qadamlar": ["Ikkala sonni o‘nlikka o‘tkazing.", "Amalni bajaring.", "Natijani 8 ga ketma-ket bo‘lib qaytaring."]}],
    "savollar": [q_base_op("17", "5", "+", 8, "easy"), q_base_op("256", "37", "+", 8), q_base_op("100", "1", "-", 8, "easy"),
                 q_base_op("63", "25", "-", 8), q_base_op("12", "7", "*", 8), q_base_op("777", "1", "+", 8)],
}

t07a = {
    "nom": "O‘n oltilik va ikkilik: tetradalar (16 → 8 ham)",
    "tur": "hisob",
    "generator": "hex_bin",
    "nazariya": [
        T("To‘rttadan guruh",
          "16 = 2⁴, shuning uchun o‘n oltilikning har raqami 4 ta ikkilik raqamga (tetradaga) mos: A → 1010, F → 1111. 2 → 16: o‘ngdan "
          "4 tadan guruhlang. 16 → 8 to‘g‘ridan-to‘g‘ri bo‘lmaydi: avval tetradalar bilan ikkilikka, keyin o‘ngdan 3 tadan guruhlab "
          "sakkizlikka."),
        TB("Tetradalar (harflar)", ["A", "B", "C", "D", "E", "F"], [["1010", "1011", "1100", "1101", "1110", "1111"]]),
        Q("16 likdan 8 likka qanday o‘tiladi?", ["ikkilik orqali: tetradalar, keyin triadalar", "har raqamni 2 ga bo‘lib", "o‘nlikni chetlab bo‘lmaydi", "raqamlar o‘zgarmaydi"], 0,
          "To‘g‘ri: 16 = 2⁴, 8 = 2³ — ikkalasi ham ikkilik bilan guruhlanadi."),
    ],
    "usullar": [{"nom": "Tetradalar", "qadamlar": ["16 → 2: har raqam o‘rniga 4 xonali guruh.", "2 → 16: o‘ngdan 4 tadan guruhlang, guruhni raqamga.",
                                                   "16 → 8: 16 → 2, keyin o‘ngdan 3 tadan guruhlab 2 → 8."]}],
    "savollar": [q_group("FA4", 16, 4), q_group("2B", 16, 4, "easy"), q_ungroup("11010110", 16, 4, "easy"), q_ungroup("101111", 16, 4),
                 q_hex_oct("FA4"), q_hex_oct("1C"), q_group("D03", 16, 4), q_ungroup("1111101", 16, 4),
                 check_hex(q_ungroup("1000000111111111", 16, 4, "hard"))],
}

t07b = {
    "nom": "O‘n oltilik va o‘nlik",
    "tur": "hisob",
    "generator": "hex_dec_open",
    "nazariya": [
        T("Harflarni songa aylantiring",
          "16 → 10: yoyilgan shakl, harflar o‘rniga qiymati: 7E6₁₆ = 7·256 + 14·16 + 6 = 2022. 10 → 16: ketma-ket 16 ga bo‘lib, "
          "qoldiqlarni pastdan yuqoriga o‘qing; 10–15 qoldiq harf bilan yoziladi. Testda tez yo‘l: katta son bo‘lsa avval ikkilikka "
          "(2 ning darajalari), keyin tetradalar."),
        Q("16 ga bo‘lganda qoldiq 12 chiqdi. U qanday yoziladi?", ["C", "12", "B", "D"], 0, "To‘g‘ri: A=10, B=11, C=12."),
    ],
    "usullar": [{"nom": "Yoyilgan shakl va bo‘lish", "qadamlar": ["16 → 10: raqamlarni 1, 16, 256, 4096 ga ko‘paytirib qo‘shing.",
                                                                  "10 → 16: 16 ga ketma-ket bo‘ling, qoldiqlarni pastdan o‘qing (10–15 → A–F)."]}],
    "savollar": [q_to_dec("5D4", 16), q_to_dec("FF", 16, "easy"), q_to_dec("1A3", 16), q_dec_to(255, 16, "easy"), q_dec_to(2022, 16),
                 q_dec_to(500, 16), q_to_dec("ABC", 16, "hard"), q_dec_to(4095, 16, "hard")],
}

t08 = {
    "nom": "O‘n oltilikda amallar",
    "tur": "hisob",
    "nazariya": [
        T("O‘nlik orqali",
          "O‘n oltilikda F + 1 = 10₁₆, 9 + 1 = A. Ustunda yig‘indi 16 yoki undan katta bo‘lsa, 16 ni ayirib, 1 ni keyingi xonaga "
          "o‘tkazing. Testda tezroq: sonlarni o‘nlikka o‘tkazing, hisoblang va 16 ga ketma-ket bo‘lib qaytaring."),
        Q("O‘n oltilikda 9 + 1 nechaga teng?", ["A", "10", "9", "F"], 0, "To‘g‘ri: 10 qiymati o‘n oltilikda A raqami."),
    ],
    "usullar": [{"nom": "O‘nlik orqali", "qadamlar": ["Ikkala sonni o‘nlikka o‘tkazing.", "Amalni bajaring.", "Natijani 16 ga ketma-ket bo‘lib qaytaring."]}],
    "savollar": [q_base_op("1F", "1", "+", 16, "easy"), q_base_op("A5", "1B", "+", 16), q_base_op("100", "1", "-", 16, "easy"),
                 q_base_op("FF", "F", "-", 16), q_base_op("12", "A", "*", 16), q_base_op("3C", "2E", "+", 16)],
}

t09a = {
    "nom": "Har xil asosli sonlar bilan ifodani hisoblash",
    "tur": "hisob",
    "nazariya": [
        T("Hammasini o‘nlikka",
          "Attestatsiyada eng ko‘p keladigan masala: 11₁₆ − 111₈ + 1110111₂ = ?₁₀. Yo‘l bitta: har bir sonni alohida o‘nlikka "
          "o‘tkazing, amallarni odatdagi tartibda bajaring (avval ko‘paytirish), javob boshqa asosda so‘ralsa — natijani o‘sha asosga "
          "o‘tkazing. «Tenglik to‘g‘rimi?» savoli ham shunday tekshiriladi."),
        Q("2A₁₆ + 10₂ ni hisoblashning birinchi qadami nima?", ["har bir sonni o‘nlikka o‘tkazish", "raqamlarni ustunda qo‘shish", "2A ni ikkilikka yozish", "javobni 16 likka o‘tkazish"], 0,
          "To‘g‘ri: asoslar har xil — avval hammasini bitta (o‘nlik) sistemaga keltiramiz."),
    ],
    "usullar": [{"nom": "O‘nlikka keltirish", "qadamlar": ["Har bir sonni o‘nlikka o‘tkazing (yoyilgan shakl).", "Ifodani hisoblang: avval ko‘paytirish, keyin qo‘shish va ayirish.",
                                                           "Javob boshqa asosda so‘ralsa — natijani ketma-ket bo‘lish bilan o‘tkazing."]}],
    "savollar": [q_expr([("11", 16), ("111", 8), ("1110111", 2)], ["-", "+"]),
                 q_expr([("213", 8), ("1001111", 2), ("9", 16), ("21C", 16)], ["+", "*", "-"]),
                 q_expr([("8B", 16), ("25", 8)], ["+"], 10, "medium"),
                 q_expr([("1001111", 2), ("100", 2), ("200", 8)], ["*", "+"], 16),
                 q_expr([("FBB", 16), ("457", 8)], ["+"]),
                 q_expr([("256", 8), ("11101001", 2), ("B3", 16)], ["+", "+"], 10, "medium"),
                 S("Tenglik to‘g‘rimi? 1110110₂ + 221₈ − B5₁₆ = 82₁₀", ["Ha", "Yo‘q"], 0 if 0b1110110 + 0o221 - 0xB5 == 82 else 1,
                   ["O‘nlikka: 1110110₂ = 118, 221₈ = 145, B5₁₆ = 181.", f"118 + 145 − 181 = {118 + 145 - 181}.",
                    "Javob: " + ("Ha." if 118 + 145 - 181 == 82 else "Yo‘q.")]),
                 q_expr([("101011", 2), ("10", 2)], ["*"], 16, "medium"),
                 q_expr([("777", 8), ("FF", 16)], ["-"]),
                 q_expr([("1A", 16), ("12", 8), ("101", 2)], ["*", "-"], 10, "hard")],
}

t09b = {
    "nom": "O‘nlikdan istalgan asosga (3, 4, 5 …)",
    "tur": "hisob",
    "generator": "dec_hex",
    "nazariya": [
        T("Ketma-ket bo‘lish",
          "Har qanday asosga o‘tish bir xil: sonni asosga ketma-ket bo‘lasiz, qoldiqlarni pastdan yuqoriga o‘qiysiz. 11₃ ga "
          "o‘tkazish: 4 : 3 = 1, qoldiq 1; 1 : 3 = 0, qoldiq 1 → 11₃. Bir asosdan boshqasiga (masalan, 5 → 3) — o‘nlik orqali. "
          "Tekshirish: javobni yoyilgan shakl bilan qaytaring."),
        Q("Sonni 3 likka o‘tkazishda qoldiq qanday bo‘lishi mumkin?", ["0, 1 yoki 2", "0 yoki 1", "0 dan 3 gacha", "istalgan raqam"], 0,
          "To‘g‘ri: 3 ga bo‘lganda qoldiq 3 dan kichik."),
    ],
    "usullar": [{"nom": "Ketma-ket bo‘lish", "qadamlar": ["Sonni asosga bo‘lib, qoldiqni yozing.", "Bo‘linmani yana bo‘ling, 0 qolguncha.",
                                                          "Qoldiqlarni pastdan yuqoriga o‘qing.", "Ikki o‘nlik bo‘lmagan asos orasida — avval o‘nlikka."]}],
    "savollar": [q_dec_to(4, 3, "easy"), q_dec_to(25, 3), q_dec_to(100, 4), q_dec_to(77, 5), q_dec_to(50, 6),
                 O("2012₃ sonini 5 lik sanoq sistemasiga o‘tkazing.", to_base(int("2012", 3), 5),
                   expand_steps("2012", 3)[0] + divide_steps(int("2012", 3), 5)[0], "hard"),
                 q_dec_to(1000, 8), q_dec_to(64, 4, "easy")],
}

def A(manba, tur, q):
    """Dars boshidagi attestatsiya savoli (08.12): haqiqiy savol, manba va qaysi turga tegishli."""
    return {"manba": manba, "tur": tur, **q}


_x = int("666", 7)
ATT = {
    # 19488 (Attestatsiya 2024-10)
    "1.2.1a.01": A("Attestatsiya, 2024-oktabr", 0, O(
        "Ushbu 14362 sonini yozish uchun kerak bo‘ladigan eng kichik asosli sanoq sistemada berilgan eng katta uch xonali son x bo‘lsin. "
        "x sonining 2 lik sanoq sistemasidagi ko‘rinishi necha xonali son bo‘ladi?", str(len(bin(_x)) - 2),
        ["Eng katta raqam 6 — eng kichik asos 7.", f"7 likdagi eng katta uch xonali son: 666₇ = 6·49 + 6·7 + 6 = {_x}.",
         f"{_x} = {bin(_x)[2:]}₂ — {len(bin(_x)) - 2} xonali (2⁸ = 256 ≤ {_x} < 512 = 2⁹)."], "hard")),
    # 18058 (attestatsiya savollari, sanasi noma'lum) — variantlar manbadagidek
    "1.2.1a.02": A("Attestatsiya savollari", 0, S(
        "Har qanday asosli sanoq sistemasidagi sonlarni asos darajalari bo‘yicha «yoyish» natijasida qaysi asosli sanoq sistemasidagi son hosil bo‘ladi?",
        ["Qaysi asosli sanoq sistemasidagi son berilgan bo‘lsa, shu asosli sanoq sistemasidagi son hosil bo‘ladi", "O‘n asosli sanoq sistemasidagi son hosil bo‘ladi",
         "Ikki asosli sanoq sistemasidagi son hosil bo‘ladi", "To‘g‘ri javob ko‘rsatilmagan"], 1,
        ["Yoyilgan shaklda har raqam asos darajasiga ko‘paytirilib, o‘nlikda qo‘shiladi.", "Natija — o‘nlik son.", "Javob: o‘n asosli sanoq sistemasidagi son."], "easy")),
    # 18348 (Attestatsiya 2026-04)
    "1.2.1a.03": A("Attestatsiya, 2026-aprel", 0, O(
        "Abbos sport zalining 18 × 50 metr o‘lchamdagi polini bo‘yashga qaror qildi. Abbosda 6 ta idishda bo‘yoq bor va har bir idishdagi bo‘yoq "
        "1010000₂ kvadrat metr joyni bo‘yash uchun yetadi. Polni to‘liq bo‘yash uchun Abbosga yana nechta idishda bo‘yoq kelishi kerak?", "6",
        ["1010000₂ = 64 + 16 = 80 m² — bitta idish.", "Pol: 18 · 50 = 900 m²; 6 idish: 6 · 80 = 480 m².", "Qolgani: 900 − 480 = 420 m²; 420 : 80 = 5,25 — butun idish: 6."], "hard")),
    # 18288 (Attestatsiya 2026)
    "1.2.1a.04": A("Attestatsiya, 2026", 0, O(
        "O‘ktam sinfdagi o‘quvchilar sonini 2 lik sanoq sistemasida hisoblamoqchi bo‘ldi. U qiz bolalar soni 10011 ta ekanligini aniqladi. Agar sinfdagi "
        "barcha o‘quvchilar soniga ustozi Mansurni ham qo‘shsa, faqat 1 raqamlaridan iborat son hosil bo‘ladi. Sinfda nechta o‘g‘il bola ta’lim oladi? "
        "Javobni ikkilik sanoq sistemasida yozing.", "1011",
        ["Qizlar: 10011₂ = 19. O‘quvchilar + 1 faqat birlardan iborat va 19 + 1 dan katta: eng yaqini 11111₂ = 31.", "O‘quvchilar: 31 − 1 = 30.",
         "O‘g‘il bolalar: 30 − 19 = 11 = 1011₂."], "hard")),
    # 18252 (Attestatsiya 2022-10)
    "1.2.1a.05": A("Attestatsiya, 2022-oktabr", 0, O("Hisoblang: 5050₈ = ?₂", "101000101000",
        ["Har raqam — triada: 5 → 101, 0 → 000, 5 → 101, 0 → 000.", "Yonma-yon: 101000101000₂."])),
    "1.2.1a.06": A("Attestatsiyaga o‘xshash savol", 0, q_base_op("345", "27", "+", 8)),
    # 18251 (Attestatsiya 2022-10)
    "1.2.1a.07": A("Attestatsiya, 2022-oktabr", 1, O("Hisoblang: 7E6₁₆ = ?₁₀", "2022",
        ["7E6₁₆ = 7·16² + 14·16 + 6 (E = 14).", "= 1792 + 224 + 6 = 2022."])),
    # 636 (Attestatsiya 2022) — javob 4 belgili harfli son, shuning uchun variantli
    "1.2.1a.08": A("Attestatsiya, 2022", 0, S("Amalni bajaring: D035₁₆ − BCD₁₆ = ?₁₆", ["C468", "C568", "B468", "C46A"], 0,
        [f"O‘nlikka: D035₁₆ = {0xD035}, BCD₁₆ = {0xBCD}.", f"{0xD035} − {0xBCD} = {0xD035 - 0xBCD}.", f"{0xD035 - 0xBCD} = {to_base(0xD035 - 0xBCD, 16)}₁₆."])),
    # 19514 (Attestatsiya 2026-10)
    "1.2.1a.09": A("Attestatsiya, 2026-oktabr", 0, O(
        "Berilgan sonlardan nechtasi 8B₁₆ + 25₈ sonidan kichik? 1) 10110110₂  2) 10011100₂  3) 10101010₂  4) 10011010₂", "2",
        ["8B₁₆ + 25₈ = 139 + 21 = 160.", "Sonlar: 10110110₂ = 182, 10011100₂ = 156, 10101010₂ = 170, 10011010₂ = 154.", "160 dan kichigi: 156 va 154 — 2 ta."], "hard")),
}
assert 0xD035 - 0xBCD == int("C468", 16) and int("1011", 2) == 31 - 1 - 19

doc = {
    "mavzu": "1.2.1a",
    "_izoh": "Dars oqimi kontenti (06.12 qoidalari): turlar attestatsiya savollaridan, hajm dolzarblikka mos; javoblar "
             "scripts/oqim_1_2_1a.py da hisoblangan. Son yoki ≤ 3 belgili javob — ochiq. Claude yozgan, foydalanuvchi tasdiqlaydi.",
    "darslar": [
        {"kod": "1.2.1a.01", "turlar": [t01]},
        {"kod": "1.2.1a.02", "turlar": [t02]},
        {"kod": "1.2.1a.03", "turlar": [t03]},
        {"kod": "1.2.1a.04", "turlar": [t04]},
        {"kod": "1.2.1a.05", "turlar": [t05]},
        {"kod": "1.2.1a.06", "turlar": [t06]},
        {"kod": "1.2.1a.07", "turlar": [t07a, t07b]},
        {"kod": "1.2.1a.08", "turlar": [t08]},
        {"kod": "1.2.1a.09", "turlar": [t09a, t09b]},
    ],
}

# ---------------- Attestatsiya savoli turidan qo'shimcha savollar (08.12: dars testi kamida 3 savol) ----------------

def q_min_base(num, digits):
    base = max(int(c, 16) for c in num) + 1
    x = int(str(base - 1) * digits, base)
    bits = len(bin(x)) - 2
    return O(f"{num} sonini yozish uchun kerak bo‘ladigan eng kichik asosli sanoq sistemasidagi eng katta {digits} xonali son x bo‘lsin. "
             f"x sonining 2 lik sanoq sistemasidagi ko‘rinishi necha xonali?", str(bits),
             [f"Eng katta raqam {base - 1} — eng kichik asos {base}.", f"{base} likdagi eng katta {digits} xonali son: {str(base - 1) * digits}{sub(base)} = {x}.",
              f"{x} = {bin(x)[2:]}₂ — {bits} xonali."], "hard")


def q_paint(a, b, have, per2):
    per = int(per2, 2)
    area = a * b
    rest = max(0, area - have * per)
    need = -(-rest // per)
    return O(f"Xona poli {a} × {b} metr. {have} ta idishda bo‘yoq bor, har bir idish {per2}₂ kvadrat metrga yetadi. "
             f"Polni to‘liq bo‘yash uchun yana nechta idish bo‘yoq kerak?", str(need),
             [f"{per2}₂ = {per} m² — bitta idish.", f"Pol: {a} · {b} = {area} m²; bor bo‘yoq: {have} · {per} = {have * per} m².",
              f"Qolgani: {rest} m²; {rest} : {per} = {rest / per:g}".replace(".", ",") + f" — butun idish: {need}."], "hard")


def q_class(g2):
    g = int(g2, 2)
    ones = 1
    while ones < g + 2:
        ones = ones * 2 + 1
    boys = ones - 1 - g
    return O(f"Sinfdagi qizlar soni ikkilikda {g2} ta. Barcha o‘quvchilar soniga o‘qituvchini ham qo‘shsak, ikkilikda faqat 1 raqamlaridan "
             f"iborat eng kichik son hosil bo‘ladi. Sinfda nechta o‘g‘il bola bor? Javobni ikkilikda yozing.", bin(boys)[2:],
             [f"Qizlar: {g2}₂ = {g}. O‘quvchilar + 1 — faqat birlardan iborat va {g} + 1 dan katta: eng kichigi {bin(ones)[2:]}₂ = {ones}.",
              f"O‘quvchilar: {ones} − 1 = {ones - 1}.", f"O‘g‘il bolalar: {ones - 1} − {g} = {boys} = {bin(boys)[2:]}₂."], "hard")


def q_count_less(parts, nums2):
    total = sum(int(x, b) for x, b in parts)
    vals = [int(x, 2) for x in nums2]
    k = sum(v < total for v in vals)
    expr = " + ".join(w(x, b) for x, b in parts)
    return O(f"Berilgan sonlardan nechtasi {expr} sonidan kichik? " + "  ".join(f"{i + 1}) {x}₂" for i, x in enumerate(nums2)), str(k),
             [f"{expr} = " + " + ".join(str(int(x, b)) for x, b in parts) + f" = {total}.",
              "Sonlar: " + ", ".join(f"{x}₂ = {v}" for x, v in zip(nums2, vals)) + ".", f"{total} dan kichigi — {k} ta."], "hard")


def q_eq(s, b, target):
    if target == 10:
        st, n = expand_steps(s, b)
        return O(f"Hisoblang: {w(s, b)} = ?₁₀", str(n), st)
    q = q_group(s, b, 3 if b == 8 else 4)
    q["text"] = f"Hisoblang: {w(s, b)} = ?₂"
    return q


EXTRA = {
    "1.2.1a.01": [q_min_base("2531", 3), q_min_base("3012", 3), q_min_base("7046", 2), q_min_base("4213", 3)],
    "1.2.1a.02": [q_to_dec("10110", 2, "easy"), q_to_dec("123", 4), q_to_dec("405", 6), q_to_dec("B7", 16)],
    "1.2.1a.03": [q_paint(12, 40, 3, "110010"), q_paint(20, 25, 2, "1000000"), q_paint(15, 30, 4, "101101"), q_paint(16, 50, 5, "1010000")],
    "1.2.1a.04": [q_class("1010"), q_class("10110"), q_class("1100"), q_class("10001")],
    "1.2.1a.05": [q_eq("3741", 8, 2), q_eq("6206", 8, 2), q_eq("1077", 8, 2), q_eq("5432", 8, 2)],
    "1.2.1a.06": [q_base_op("456", "321", "+", 8), q_base_op("700", "15", "-", 8), q_base_op("47", "6", "*", 8), q_base_op("1234", "567", "+", 8)],
    "1.2.1a.07": [q_eq("3E8", 16, 10), q_eq("A0B", 16, 10), q_eq("FACE", 16, 10), q_eq("1C9", 16, 10)],
    "1.2.1a.08": [check_hex(q_base_op("E2A1", "9F", "-", 16)), check_hex(q_base_op("B00", "1F", "-", 16)),
                  check_hex(q_base_op("4C7", "B9", "+", 16)), check_hex(q_base_op("FF0", "123", "+", 16))],
    "1.2.1a.09": [q_count_less([("6A", 16), ("17", 8)], ["1111111", "1110010", "1101000", "10000001"]),
                  q_count_less([("3F", 16), ("100", 8)], ["1111110", "1111101", "1110111", "10000011"]),
                  q_count_less([("A0", 16), ("12", 8)], ["10101010", "10011111", "10101011", "10110000"]),
                  q_count_less([("2D", 16), ("55", 8)], ["1011100", "1001000", "1010001", "1101001"])],
}

for _lesson in doc["darslar"]:
    _lesson["attestatsiya"] = ATT[_lesson["kod"]]
    _lesson["turlar"][_lesson["attestatsiya"]["tur"]]["savollar"] += EXTRA[_lesson["kod"]]

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "app" / "content" / "oqim" / "1.2.1a.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out.name, "turlar:", sum(len(d["turlar"]) for d in doc["darslar"]),
          "savollar:", sum(len(t["savollar"]) for d in doc["darslar"] for t in d["turlar"]))

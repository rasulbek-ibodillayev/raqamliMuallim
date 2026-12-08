"""1.2.1b «Sanoq sistemalari: murakkab masalalar va kompyuter arifmetikasi» dars oqimi: app/content/oqim/1.2.1b.json.

Javoblar va yechim qadamlari kod bilan hisoblanadi. Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 45 savol —
02 oraliq/ketma-ket yozish/so'z masalalari 17, 06 bitli amallar 10, 01 taqqoslash 5, 07 manfiy sonlar 5). Manbadagi
ba'zi kalitlar xato (17967 «yig'indisi eng kichik» — to'g'risi 3 va 4; 18106 −7|5 = −3) — kontentda hisoblangan javob.
Ishga tushirish: .venv/Scripts/python scripts/oqim_1_2_1b.py
"""
import itertools
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_1_2_1a import DIG, O, Q, S, T, TB, expand_steps, sub, to_base, w  # noqa: E402


def A(manba, tur, q):
    return {"manba": manba, "tur": tur, **q}


def num(s, b):
    return int(s.replace(",", "."), b) if "," not in s else frac_val(s, b)


def frac_val(s, b):
    whole, _, part = s.partition(",")
    v = int(whole, b) if whole else 0
    return v + sum(int(c, 16) / b ** (k + 1) for k, c in enumerate(part))


def fmt(x):
    s = f"{x:g}"
    return s.replace(".", ",")


# ================= 01 — taqqoslash =================

def q_order(items, asc=True, d="medium"):
    vals = [int(s, b) for s, b in items]
    order = sorted(range(len(items)), key=lambda i: vals[i], reverse=not asc)
    right = ", ".join(str(i + 1) for i in order)
    perms = [", ".join(str(i + 1) for i in p) for p in itertools.permutations(range(len(items)))]
    wrong = [p for p in perms if p != right]
    opts = [right] + [wrong[0], wrong[2], wrong[4]]
    listing = "  ".join(f"{i + 1}) {w(s, b)}" for i, (s, b) in enumerate(items))
    return S(f"Sonlarni {'o‘sish' if asc else 'kamayish'} tartibida joylashtiring: {listing}", opts, 0,
             ["Hammasini o‘nlikka o‘tkazamiz: " + ", ".join(f"{w(s, b)} = {v}" for (s, b), v in zip(items, vals)) + ".",
              f"{'O‘sish' if asc else 'Kamayish'} tartibi: {right}."], d)


def q_extreme(items, biggest=True):
    vals = [int(s, b) for s, b in items]
    k = max(range(len(items)), key=lambda i: vals[i]) if biggest else min(range(len(items)), key=lambda i: vals[i])
    listing = "  ".join(f"{i + 1}) {w(s, b)}" for i, (s, b) in enumerate(items))
    return O(f"Qaysi son eng {'katta' if biggest else 'kichik'}? Tartib raqamini yozing: {listing}", str(k + 1),
             ["O‘nlikka: " + ", ".join(f"{w(s, b)} = {v}" for (s, b), v in zip(items, vals)) + ".",
              f"Eng {'kattasi' if biggest else 'kichigi'} — {vals[k]}, ya’ni {k + 1}-son."], "easy")


def q_pair_min(items):
    vals = [int(s, b) for s, b in items]
    pair = sorted(sorted(range(4), key=lambda i: vals[i])[:2])
    right = f"{pair[0] + 1} va {pair[1] + 1}"
    allp = [f"{a + 1} va {b + 1}" for a, b in itertools.combinations(range(4), 2) if f"{a + 1} va {b + 1}" != right]
    listing = "  ".join(f"{i + 1}) {w(s, b)}" for i, (s, b) in enumerate(items))
    return S(f"Ushbu sonlardan yig‘indisi eng kichik bo‘ladigan ikkitasini ko‘rsating: {listing}", [right] + allp[:3], 0,
             ["O‘nlikka: " + ", ".join(f"{w(s, b)} = {v}" for (s, b), v in zip(items, vals)) + ".",
              f"Yig‘indi eng kichik — eng kichik ikki son: {right}."], "medium")


def q_count_greater(items, ref):
    vals = [int(s, b) for s, b in items]
    r = int(ref[0], ref[1])
    k = sum(v > r for v in vals)
    listing = "  ".join(f"{w(s, b)}" for s, b in items)
    return O(f"Berilgan sonlardan nechtasi {w(*ref)} dan katta? {listing}", str(k),
             [f"{w(*ref)} = {r}.", "Sonlar: " + ", ".join(str(v) for v in vals) + ".", f"{r} dan kattasi — {k} ta."])


t01 = {
    "nom": "Turli asosdagi sonlarni taqqoslash va tartiblash",
    "tur": "hisob",
    "nazariya": [
        T("Bitta asosga keltiring",
          "Asoslari har xil sonlarni raqamiga qarab taqqoslab bo‘lmaydi: 100₂ = 4, 100₁₆ = 256. Yo‘l bitta — hammasini o‘nlikka "
          "o‘tkazing, keyin taqqoslang. Testda tez yo‘l: ikkilik va 16 lik sonlarni avval bir-biriga (tetrada bilan), 8 likni "
          "ikkilikka (triada bilan) keltirsangiz, hisob qisqaradi."),
        Q("Qaysi biri katta: 100₂ yoki 100₁₆?", ["100₁₆", "100₂", "teng", "aniqlab bo‘lmaydi"], 0, "To‘g‘ri: 100₂ = 4, 100₁₆ = 256."),
    ],
    "usullar": [{"nom": "O‘nlikka keltirish", "qadamlar": ["Har bir sonni o‘nlikka o‘tkazing (yoyilgan shakl).", "O‘nlik qiymatlarni taqqoslang yoki tartiblang.",
                                                           "Javobni sonlarning tartib raqamlari bilan yozing."]}],
    "savollar": [q_order([("10010110", 2), ("9A", 16), ("227", 8)]), q_order([("75", 8), ("100011", 2), ("38", 16)], asc=False),
                 q_extreme([("11001", 2), ("31", 8), ("1A", 16)]), q_extreme([("777", 8), ("1FF", 16), ("111111111", 2)], biggest=False),
                 q_pair_min([("11100001", 2), ("334", 8), ("215", 10), ("CD", 16)]),
                 q_pair_min([("1100100", 2), ("145", 8), ("98", 10), ("63", 16)]),
                 q_count_greater([("1111", 2), ("21", 8), ("11", 16), ("16", 10)], ("10000", 2)),
                 q_count_greater([("200", 8), ("7F", 16), ("10000001", 2), ("130", 10)], ("80", 16)),
                 q_order([("1110", 2), ("17", 8), ("D", 16)]),
                 q_extreme([("ABC", 16), ("5274", 8), ("2748", 10)])],
}

# ================= 02 — oraliq, ketma-ket yozish, so'z masalalari =================

def smallest_with(base, digits, d):
    lo, hi = base ** (digits - 1), base ** digits
    return next(n for n in range(lo, hi) if DIG[d] in to_base(n, base))


def q_range(a, b, d="hard"):
    """a, b: (asos, xonalar, raqam)."""
    x, y = smallest_with(*a), smallest_with(*b)
    lo, hi = min(x, y), max(x, y)
    da, db = DIG[a[2]], DIG[b[2]]
    return O(f"A — {a[0]} likdagi {da} raqami qatnashgan eng kichik {a[1]} xonali son, B — {b[0]} likdagi {db} raqami qatnashgan eng "
             f"kichik {b[1]} xonali son. A va B orasida (ikkalasi ham kiradi) nechta natural son bor?", str(hi - lo + 1),
             [f"A: eng kichik {a[1]} xonali son 1 bilan boshlanadi, {da} ni oxirgi xonaga qo‘yamiz: {w(to_base(x, a[0]), a[0])} = {x}.",
              f"B: xuddi shunday {w(to_base(y, b[0]), b[0])} = {y}.", f"Sonlar soni: {hi} − {lo} + 1 = {hi - lo + 1}."], d)


def q_min_with(base, digits, d):
    n = smallest_with(base, digits, d)
    return O(f"{base} likdagi {DIG[d]} raqami qatnashgan eng kichik {digits} xonali sonni o‘nlikda toping.", str(n),
             [f"Eng kichik {digits} xonali son 1 bilan boshlanadi, qolganlari 0; {DIG[d]} ni eng kichik (oxirgi) xonaga qo‘yamiz.",
              f"{w(to_base(n, base), base)} = {n}."], "medium")


def written(base, start, ndigits):
    """start dan boshlab ketma-ket yozilganda kamida ndigits ta raqam: (oxirgi son, sonlar soni, raqamlar soni) —
    raqamlar soni oxirgi son to'liq yozilgandagisi (savol matnida shu son ishlatiladi)."""
    s, n, cnt = "", start, 0
    while len(s) < ndigits:
        s += to_base(n, base)
        n += 1
        cnt += 1
    return to_base(n - 1, base), cnt, len(s)


def q_written_last(base, start, ndigits):
    last, cnt, ndigits = written(base, start, ndigits)
    lens = {}
    n = start
    while n <= int(last, base):
        k = len(to_base(n, base))
        lens[k] = lens.get(k, 0) + 1
        n += 1
    st = " + ".join(f"{c} ta {k} xonali ({c * k} raqam)" for k, c in sorted(lens.items()))
    return O(f"Ali {base} lik sanoq sistemasida {to_base(start, base)} dan boshlab sonlarni ketma-ket, bo‘sh joysiz yozdi. Jami {ndigits} ta raqam "
             f"yozilgan bo‘lsa, oxirgi yozilgan sonni toping ({base} likda).", last,
             [f"Sonlarni xonalar soni bo‘yicha guruhlaymiz: {st}.", f"Jami {ndigits} ta raqam — oxirgi son {w(last, base)}."], "hard")


def q_written_count(base, start, ndigits):
    last, cnt, ndigits = written(base, start, ndigits)
    return O(f"Soli {base} lik sanoq sistemasida {to_base(start, base)} dan boshlab sonlarni ketma-ket, bo‘sh joysiz yozdi. Jami {ndigits} ta raqam "
             f"yozilgan bo‘lsa, Soli nechta son yozgan?", str(cnt),
             [f"Ketma-ket yozamiz va raqamlarni sanaymiz: oxirgi son {w(last, base)}.",
              f"{to_base(start, base)} dan {last} gacha — {cnt} ta son."], "hard")


def q_apples(a8, b2):
    a, b = int(a8, 8), int(b2, 2)
    x = a - 2 * b
    return O(f"Alisherda {a8}₈ dona olma, Mansurda esa bir qancha olma bor edi. Mansur Alisherdan {b2}₂ dona olma oldi va ulardagi olmalar soni "
             f"tenglashdi. Avvalida Mansurda nechta olma bo‘lgan (o‘nlikda)?", str(x),
             [f"{a8}₈ = {a}, {b2}₂ = {b}.", f"Alisherda qoldi: {a} − {b} = {a - b}; Mansurda ham {a - b}.", f"Avval Mansurda: {a - b} − {b} = {x}."], "hard")


def q_olymp(boys7, base=7, digit=2, extra=2):
    boys = int(boys7, base)
    k, total = 1, 0
    while True:
        v = int(str(digit) * k, base)
        if v - extra > boys:
            total = v - extra
            break
        k += 1
    girls = total - boys
    return O(f"Olimpiada qatnashchilarini {base} lik sanoq sistemasida sanashdi: o‘g‘il bolalar {boys7}₍{base}₎ ta. Qatnashchilarga hakamlar raisi va "
             f"yordamchisini qo‘shsa, faqat {digit} raqamlaridan iborat eng kichik son hosil bo‘ladi. Nechta qiz bola qatnashmoqda (o‘nlikda)?",
             str(girls), [f"O‘g‘il bolalar: {boys7}₍{base}₎ = {boys}.",
                          f"Qatnashchilar + {extra} — {digit} lardan iborat va {boys + extra} dan katta: {str(digit) * k}₍{base}₎ = {total + extra}.",
                          f"Qatnashchilar: {total}; qizlar: {total} − {boys} = {girls}."], "hard")


def q_board(a, b, t1, t2):
    (sa, ba), (sb, bb) = a, b
    (s1, b1), (s2, b2) = t1, t2
    A_, B_, x, y = int(sa, ba), int(sb, bb), int(s1, b1), int(s2, b2)
    best = max((A_ // x) * (B_ // y), (A_ // y) * (B_ // x))
    return O(f"Doskaning eni {w(sa, ba)}, bo‘yi {w(sb, bb)}. Doskaga ustma-ust tushmaydigan qilib tomonlari {w(s1, b1)} va {w(s2, b2)} bo‘lgan "
             f"to‘rtburchaklardan ko‘pi bilan nechtasini chizish mumkin?", str(best),
             [f"O‘nlikka: doska {A_} × {B_}, to‘rtburchak {x} × {y}.",
              f"Ikki joylashuv: ({A_} : {x}) · ({B_} : {y}) = {(A_ // x) * (B_ // y)}, ({A_} : {y}) · ({B_} : {x}) = {(A_ // y) * (B_ // x)}.",
              f"Ko‘pi bilan {best} ta."], "hard")


t02a = {
    "nom": "Shartli eng kichik son va oraliqdagi sonlar soni",
    "tur": "hisob",
    "nazariya": [
        T("Ikki qadam",
          "«b likdagi d raqami qatnashgan eng kichik k xonali son»: eng kichik k xonali son 100…0 (birinchi raqam 1, qolgani 0), d raqamini "
          "eng kichik qiymatli — oxirgi xonaga qo‘yamiz: 10…0d. Masalan, 8 likda 5 qatnashgan eng kichik 3 xonali — 105₈ = 69. "
          "Oraliqdagi sonlar soni (ikkala chegara ham kirsa): katta − kichik + 1."),
        Q("16 likdagi C raqami qatnashgan eng kichik 3 xonali son qaysi?", ["10C₁₆", "C00₁₆", "1C0₁₆", "100₁₆"], 0,
          "To‘g‘ri: C eng oxirgi xonada — son eng kichik bo‘ladi."),
    ],
    "usullar": [{"nom": "Chegaralar, keyin «+1»", "qadamlar": ["Har chegarani alohida toping: 1, keyin nollar, shart raqami oxirida.",
                                                               "O‘nlikka o‘tkazing.", "Soni: katta − kichik + 1 (chegaralar kirsa)."]}],
    "savollar": [q_range((8, 3, 6), (16, 3, 13)), q_range((8, 4, 7), (16, 4, 11)), q_min_with(8, 3, 5), q_min_with(16, 3, 12),
                 q_range((2, 6, 1), (8, 3, 6), "medium"), q_range((4, 3, 3), (16, 2, 15), "medium"), q_min_with(5, 3, 4),
                 q_range((9, 3, 8), (16, 3, 10)), q_min_with(7, 4, 6), q_range((3, 4, 2), (8, 3, 7))],
}

t02b = {
    "nom": "Ketma-ket yozilgan raqamlar",
    "tur": "hisob",
    "nazariya": [
        T("Xonalar bo‘yicha guruhlang",
          "Sonlar ketma-ket, bo‘sh joysiz yozilsa, raqamlar sonini xonalar bo‘yicha sanaymiz: masalan, 8 likda 1–7 — 7 ta bir xonali "
          "(7 raqam), 10₈–77₈ — 56 ta ikki xonali (112 raqam). Qancha raqam qolganini xona soniga bo‘lib, oxirgi sonni topamiz. "
          "Javob o‘sha sanoq sistemasida yoziladi."),
        Q("8 likda 1 dan 7 gacha nechta raqam yoziladi?", ["7", "8", "6", "10"], 0, "To‘g‘ri: 1, 2, …, 7 — 7 ta bir xonali son."),
    ],
    "usullar": [{"nom": "Guruhlab sanash", "qadamlar": ["Bir xonali, ikki xonali, … sonlar nechta ekanini va ular necha raqam olishini yozing.",
                                                        "Qolgan raqamlarni xona soniga bo‘lib, nechta son sig‘ishini toping.",
                                                        "Oxirgi sonni o‘sha sanoq sistemasida yozing."]},
                {"nom": "Testda tez yo‘l", "qadamlar": ["Son kichik bo‘lsa — shunchaki ketma-ket yozib, raqamlarni sanang.",
                                                         "Variantdagi sonni tekshiring: shu songacha nechta raqam yoziladi?"]}],
    "savollar": [q_written_last(8, 1, 25), q_written_last(2, 0, 46), q_written_count(2, 2, 58), q_written_last(2, 7, 55),
                 q_written_last(8, 7, 27), q_written_count(8, 1, 25), q_written_last(3, 1, 30), q_written_last(8, 5, 39),
                 q_written_count(2, 1, 33)],
}

t02c = {
    "nom": "Har xil asosdagi sonlar bilan so‘z masalalari",
    "tur": "hisob",
    "nazariya": [
        T("Avval o‘nlikka, keyin oddiy masala",
          "Masaladagi hamma sonlarni o‘nlikka o‘tkazing — keyin u oddiy arifmetik masala bo‘ladi. «Faqat 2 raqamlaridan iborat son» "
          "kabi shartda shunday sonlarni ketma-ket yozib, shartga mos eng kichigini oling: 7 likda 2₇ = 2, 22₇ = 16, 222₇ = 114."),
        Q("Masala yechishning birinchi qadami nima?", ["sonlarni o‘nlikka o‘tkazish", "javobni 7 likka yozish", "raqamlarni qo‘shish", "variantlarni tanlash"], 0,
          "To‘g‘ri: o‘nlikda masala oddiy arifmetikaga aylanadi."),
    ],
    "usullar": [{"nom": "O‘nlikka o‘tkazib yechish", "qadamlar": ["Har sonni o‘nlikka o‘tkazing.", "Masalani odatdagidek yeching.",
                                                                  "Javob qaysi sistemada so‘ralganini tekshiring."]}],
    "savollar": [q_apples("263", "111010"), q_olymp("121"), q_board(("12", 4), ("15", 7), ("10", 2), ("4", 10)),
                 q_apples("312", "101101"), q_olymp("34", 5, 3, 1), q_board(("20", 8), ("101", 3), ("11", 2), ("5", 10)),
                 q_apples("177", "100100"), q_olymp("66", 7, 2, 2), q_board(("1100", 2), ("22", 5), ("3", 10), ("10", 4))],
}

# ================= 03 — kasr sonlar =================

def q_frac_to_dec(s, b):
    v = frac_val(s, b)
    whole, part = s.split(",")
    terms = [f"{int(c, 16)}·{b}⁻{k + 1}" for k, c in enumerate(part) if c != "0"]
    return O(f"{w(s, b)} sonini o‘nlik sanoq sistemasiga o‘tkazing.", fmt(v),
             [f"Butun qismi: {w(whole, b)} = {int(whole, b)}.", f"Kasr qismi: {' + '.join(terms)} = {fmt(v - int(whole, b))}.", f"Javob: {fmt(v)}."])


def q_dec_frac_to_bin(x):
    whole, frac = int(x), x - int(x)
    steps, bits, f = [], "", frac
    while f and len(bits) < 8:
        prod = f * 2
        bit = int(prod)
        steps.append(f"{fmt(f)} · 2 = {fmt(prod)} → {bit}")
        bits += str(bit)
        f = prod - bit
    res = f"{bin(whole)[2:]},{bits}"
    return O(f"{fmt(x)} sonini ikkilik sanoq sistemasiga o‘tkazing.", res,
             [f"Butun qismi: {whole} = {bin(whole)[2:]}₂.", f"Kasr qismini 2 ga ketma-ket ko‘paytiramiz, butun qismlarini yozamiz: {'; '.join(steps)}.",
              f"Javob: {res}₂."])


def q_frac_bin_to(s2, b, size):
    whole, part = s2.split(",")
    wp = "0" * ((-len(whole)) % size) + whole
    pp = part + "0" * ((-len(part)) % size)
    wg = [wp[i:i + size] for i in range(0, len(wp), size)]
    pg = [pp[i:i + size] for i in range(0, len(pp), size)]
    res = "".join(DIG[int(g, 2)] for g in wg).lstrip("0") or "0"
    res += "," + "".join(DIG[int(g, 2)] for g in pg)
    return O(f"{w(s2, 2)} sonini {b} lik sanoq sistemasiga o‘tkazing.", res,
             [f"Verguldan chapga (butun qism) {size} tadan guruhlaymiz: {' '.join(wg)}.",
              f"Verguldan o‘ngga (kasr qism) {size} tadan, oxiriga nol qo‘shib: {' '.join(pg)}.", f"Har guruh — raqam: {res}{sub(b)}."], "hard")


def q_frac_sub(a, b):
    x, y = frac_val(a, 2), frac_val(b, 2)
    r = x - y
    whole = int(r)
    frac = r - whole
    bits = ""
    while frac and len(bits) < 8:
        frac *= 2
        bits += str(int(frac))
        frac -= int(frac)
    res = bin(whole)[2:] + ("," + bits if bits else "")
    return O(f"Ikkilikda hisoblang: {a}₂ − {b}₂", res,
             [f"O‘nlikka: {a}₂ = {fmt(x)}, {b}₂ = {fmt(y)}.", f"{fmt(x)} − {fmt(y)} = {fmt(r)}.", f"Ikkilikka qaytaramiz: {res}₂."], "hard")


t03 = {
    "nom": "Kasr sonlarni o‘tkazish",
    "tur": "hisob",
    "nazariya": [
        T("Butun va kasr qism alohida",
          "Butun qism odatdagidek o‘tkaziladi. Kasr qism → o‘nlik: verguldan keyingi raqamlar asosning manfiy darajalariga ko‘paytiriladi "
          "(0,1₂ = ½, 0,01₂ = ¼). O‘nlik kasr → ikkilik: kasrni 2 ga ketma-ket ko‘paytirib, butun qismlarini yuqoridan pastga yozamiz. "
          "2 → 8/16: verguldan ikki tomonga 3 tadan (4 tadan) guruhlanadi."),
        Q("0,1₂ o‘nlikda nechaga teng?", ["0,5", "0,1", "0,2", "1"], 0, "To‘g‘ri: 1·2⁻¹ = 0,5."),
    ],
    "usullar": [{"nom": "Qismlarga ajratish", "qadamlar": ["Butun va kasr qismni ajrating.", "Butun qismni odatdagidek o‘tkazing.",
                                                           "Kasr qism: o‘nlikka — manfiy darajalar; ikkilikka — 2 ga ko‘paytirish."]}],
    "savollar": [q_frac_to_dec("101,11", 2), q_frac_to_dec("11,101", 2), q_frac_to_dec("7,4", 8), q_dec_frac_to_bin(5.625),
                 q_dec_frac_to_bin(10.75), q_frac_bin_to("1011,1", 8, 3), q_frac_bin_to("11010,011", 8, 3), q_frac_sub("1100,1", "101,11"),
                 q_frac_sub("10000", "0,1"), q_frac_to_dec("A,8", 16)],
}

# ================= 04 — noma'lum asos =================

def find_base(a, b, c, op="+"):
    for base in range(2, 17):
        try:
            x, y, z = int(a, base), int(b, base), int(c, base)
        except ValueError:
            continue
        if (x + y if op == "+" else x * y) == z:
            return base
    return None


def q_which_base(a, b, c, op="+"):
    base = find_base(a, b, c, op)
    assert base, (a, b, c)
    mx = max(int(ch, 16) for ch in a + b + c)
    sym = "+" if op == "+" else "·"
    return O(f"{a} {sym} {b} = {c} tenglik qaysi sanoq sistemasida to‘g‘ri?", str(base),
             [f"Eng katta raqam {mx} — asos kamida {mx + 1}.",
              f"Asoslarni sinab ko‘ramiz: {base} likda {a} = {int(a, base)}, {b} = {int(b, base)}, {c} = {int(c, base)}.",
              f"{int(a, base)} {sym} {int(b, base)} = {int(c, base)} — javob: {base}."], "hard")


def q_base_of(s, n):
    base = next(b for b in range(2, 37) if all(int(c, 16) < b for c in s) and int(s, b) == n)
    return O(f"Qaysi sanoq sistemasida {s} yozuvi o‘nlikdagi {n} soniga teng?", str(base),
             [f"Asos b bo‘lsin: {s} ning yoyilgan shakli b bo‘yicha ifoda.", f"b = {base} da {s}{sub(base)} = {n}.", f"Javob: {base}."], "hard")


def q_last_digit(n, b):
    return O(f"{n} sonining {b} lik sanoq sistemasidagi oxirgi raqamini toping.", DIG[n % b],
             [f"Oxirgi raqam — {b} ga bo‘lgandagi qoldiq.", f"{n} : {b} — qoldiq {n % b}.", f"Javob: {DIG[n % b]}."], "medium")


t04 = {
    "nom": "Noma’lum asosni topish",
    "tur": "hisob",
    "nazariya": [
        T("Eng katta raqamdan boshlang",
          "Asos sondagi eng katta raqamdan katta bo‘ladi — bu sinashni qisqartiradi. «245 + 164 = 420 qaysi asosda?»: eng katta raqam 6, "
          "asos ≥ 7; oxirgi xona: 5 + 4 = 9 = 1·b + 0 bo‘lishi kerak, demak b = 9. Sonning oxirgi raqami — asosga bo‘lgandagi qoldiq."),
        Q("245 + 164 = 420 tenglikda asos kamida nechaga teng?", ["7", "6", "5", "10"], 0, "To‘g‘ri: eng katta raqam 6, asos undan katta."),
    ],
    "usullar": [{"nom": "Oxirgi xonadan tekshirish", "qadamlar": ["Eng katta raqam + 1 — asosning quyi chegarasi.",
                                                                  "Oxirgi xonalarni qo‘shing: natija oxirgi raqamdan qancha ortiq bo‘lsa — shu asos.",
                                                                  "Topilgan asosda butun tenglikni tekshiring."]},
                {"nom": "Testda tez yo‘l", "qadamlar": ["Variantdagi asoslarni navbat bilan qo‘yib, o‘nlikda tekshiring."]}],
    "savollar": [q_which_base("54", "43", "107"), q_which_base("36", "25", "63"), q_which_base("13", "4", "52", "*"), q_base_of("101", 26),
                 q_base_of("24", 18), q_last_digit(323, 4), q_which_base("57", "36", "115"), q_base_of("1000", 343), q_last_digit(1000, 7),
                 q_base_of("121", 49), q_which_base("25", "16", "42"), q_last_digit(500, 9)],
}

# ================= 05 — yozuv xossalari =================

def q_pow_last(a, k, b):
    r = pow(a, k, b)
    return O(f"{a}^{k} sonining {b} lik sanoq sistemasidagi oxirgi raqamini toping.", DIG[r],
             [f"Oxirgi raqam — {b} ga bo‘lgandagi qoldiq.", f"Qoldiqlar davriy takrorlanadi: {a}^1, {a}^2, … ni {b} ga bo‘lib ko‘ring.",
              f"{a}^{k} : {b} — qoldiq {r}. Javob: {DIG[r]}."], "hard")


def q_ndigits(n, b):
    s = to_base(n, b)
    return O(f"{n} sonining {b} lik yozuvi necha xonali?", str(len(s)),
             [f"{b} ning darajalari: {b}^{len(s) - 1} = {b ** (len(s) - 1)} ≤ {n} < {b ** len(s)} = {b}^{len(s)}.", f"Demak {len(s)} xonali ({w(s, b)})."])


def q_zero_hex(ndig, zeros):
    best = max(n for n in range(16 ** (ndig - 1), 16 ** ndig) if bin(n)[2:].count("0") == zeros)
    h = to_base(best, 16)
    wrong = [to_base(best - 1, 16), to_base(best + 0x100, 16) if best + 0x100 < 16 ** ndig else to_base(best - 2, 16), h[::-1]]
    return S(f"Ikkilik yozuvida aynan {zeros} ta nol qatnashgan eng katta {ndig} xonali 16 lik sonni ko‘rsating.", [h] + wrong, 0,
             [f"{ndig} xonali 16 lik son ikkilikda {4 * ndig} xonagacha; eng katta bo‘lishi uchun birlar chapda, {zeros} ta nol eng o‘ngda: "
              f"{bin(best)[2:]}₂.", f"Tetradalarga bo‘lamiz: {h}₁₆."], "hard")


t05 = {
    "nom": "Sanoq sistemasidagi yozuv xossalari",
    "tur": "hisob",
    "nazariya": [
        T("Qoldiq va darajalar",
          "Sonning b likdagi oxirgi raqami — uni b ga bo‘lgandagi qoldiq. Darajaning oxirgi raqami qoldiqlar davri bilan topiladi: 7 ni "
          "8 ga bo‘lsak qoldiq 7, 7² = 49 → 1, 7³ → 7, … toq darajada 7, juftda 1. b likda k xonali sonlar: b^(k−1) dan b^k − 1 gacha."),
        Q("27 ning 8 likdagi oxirgi raqami?", ["3", "7", "2", "1"], 0, "To‘g‘ri: 27 = 3·8 + 3."),
    ],
    "usullar": [{"nom": "Qoldiq bilan", "qadamlar": ["Oxirgi raqam so‘ralsa — asosga bo‘lgandagi qoldiqni toping.",
                                                     "Daraja bo‘lsa — kichik darajalarda qoldiqlar davrini toping.", "Xonalar soni — asos darajalari bilan."]}],
    "savollar": [q_pow_last(7, 30, 8), q_pow_last(3, 10, 4), q_pow_last(2, 15, 3), q_ndigits(1000, 2), q_ndigits(500, 8), q_zero_hex(4, 6),
                 q_pow_last(5, 20, 6), q_ndigits(4096, 16), q_last_digit(2025, 16),
                 q_pow_last(9, 11, 5), q_ndigits(255, 2), q_ndigits(100, 3)],
}

# ================= 06–07 — bitli amallar =================

def q_bit(expr, d="medium", why=None):
    val = eval(expr)                                    # faqat shu skriptdagi ifodalar
    return O(f"Python: print({expr}) natijasini toping.", str(val), why or [f"Amalni ikkilikda bajaramiz.", f"Natija: {val}."], d,
             hint="Butun sonni kiriting (manfiy bo‘lishi mumkin)")


def bits_steps(a, b, op):
    n = max(a.bit_length(), b.bit_length(), 1)
    sa, sb = bin(a)[2:].zfill(n), bin(b)[2:].zfill(n)
    r = {"&": a & b, "|": a | b, "^": a ^ b}[op]
    name = {"&": "ikkalasida 1 bo‘lsa 1", "|": "kamida bittasida 1 bo‘lsa 1", "^": "faqat bittasida 1 bo‘lsa 1"}[op]
    return [f"{a} = {sa}₂, {b} = {sb}₂.", f"«{op}» — har xonada {name}: {bin(r)[2:].zfill(n)}₂.", f"Natija: {r}."]


def q_bitpos(a, b, op, d="medium"):
    return q_bit(f"{a} {op} {b}", d, bits_steps(a, b, op))


def neg_steps(expr):
    val = eval(expr)
    return [f"Manfiy son qo‘shimcha kodda: −x = ~(x − 1), ya’ni x − 1 ning hamma bitlari teskari.", f"Amalni bitlar bo‘yicha bajaramiz.",
            f"Natija: {val}."]


t06 = {
    "nom": "Bitli amallar: &, |, ^, ~, <<, >>",
    "tur": "hisob",
    "nazariya": [
        T("Har xonada alohida",
          "Bitli amallar sonning ikkilik yozuvi ustida xonama-xona bajariladi: & (va) — ikkalasi 1 bo‘lsa 1; | (yoki) — kamida bittasi 1; "
          "^ (istisno yoki) — faqat bittasi 1; << k — k ta xonaga chapga surish (2^k ga ko‘paytirish); >> k — o‘ngga (2^k ga butun bo‘lish). "
          "~x = −x − 1."),
        TB("Misol: 6 va 11", ["Amal", "Ikkilikda", "Natija"], [["6", "0110", "6"], ["11", "1011", "11"], ["6 & 11", "0010", "2"],
                                                                ["6 | 11", "1111", "15"], ["6 ^ 11", "1101", "13"]]),
        Q("5 << 2 nechaga teng?", ["20", "10", "7", "1"], 0, "To‘g‘ri: 2 xonaga chapga — 2² = 4 ga ko‘paytirish: 5 · 4 = 20."),
    ],
    "usullar": [{"nom": "Ustma-ust yozish", "qadamlar": ["Ikkala sonni bir xil uzunlikda ikkilikda yozing.", "Har xonada amal qoidasini qo‘llang.",
                                                         "Natijani o‘nlikka qaytaring."]},
                {"nom": "Surish amallari", "qadamlar": ["x << k = x · 2^k.", "x >> k = x : 2^k (butun qismi)."]}],
    "savollar": [q_bitpos(6, 9, "|", "easy"), q_bitpos(12, 10, "&"), q_bitpos(9, 5, "^"), q_bit("5 << 3", "easy", ["5 · 2³ = 40.", "Natija: 40."]),
                 q_bit("100 >> 2", "easy", ["100 : 2² = 25.", "Natija: 25."]), q_bit("~14", "medium", ["~x = −x − 1.", "~14 = −15."]),
                 q_bitpos(25, 19, "&"), q_bitpos(40, 7, "|"), q_bitpos(15, 15, "^", "easy"),
                 S("Python’dagi ~ belgisi qaysi amal?", ["bitli inkor (NOT)", "bitli yoki (OR)", "bitli va (AND)", "istisno yoki (XOR)"], 0,
                   ["~ — bitli inkor: ~x = −x − 1.", "Javob: bitli inkor."], "easy")],
}

t07 = {
    "nom": "Manfiy sonlar: qo‘shimcha kod va bitli amallar",
    "tur": "hisob",
    "nazariya": [
        T("Qo‘shimcha kod",
          "Kompyuter manfiy sonni qo‘shimcha kodda saqlaydi: −x ning bitlari = (x − 1) ning bitlari teskari. Masalan, −12: 11 = …0001011, "
          "teskari — …1110100. Bitli amaldan keyin natija boshi 1 bo‘lsa — manfiy: qiymati −(teskari bitlar + 1). Qisqa qoidalar: "
          "~x = −x − 1, ~(−x) = x − 1, x & (−x) — x ning eng kichik 1-biti."),
        Q("~(−14) nechaga teng?", ["13", "14", "−13", "15"], 0, "To‘g‘ri: ~(−x) = x − 1 = 13."),
    ],
    "usullar": [{"nom": "Yetarli xonada yozish", "qadamlar": ["Musbat sonni ikkilikda, manfiysini qo‘shimcha kodda (8 xonada) yozing.",
                                                              "Bitlar ustida amalni bajaring.", "Boshi 1 bo‘lsa — natija manfiy: teskarisi + 1 ning minusi."]},
                {"nom": "Tez formulalar", "qadamlar": ["~x = −x − 1.", "−x = ~x + 1.", "Kichik sonlarda 16 yoki 64 ni qo‘shib hisoblash: −9 & 8 → (16 − 9) & 8."]}],
    "savollar": [q_bit("-10 & 6", "medium", neg_steps("-10 & 6")), q_bit("-3 & 2", "medium", neg_steps("-3 & 2")),
                 q_bit("-7 & 5", "medium", neg_steps("-7 & 5")), q_bit("34 & -17", "hard", neg_steps("34 & -17")),
                 q_bit("~(-14)", "easy", ["~(−x) = x − 1.", "~(−14) = 13."]), q_bit("-7 | 5", "hard", neg_steps("-7 | 5")),
                 q_bit("13 | -4", "hard", neg_steps("13 | -4")), q_bit("~-18", "easy", ["~(−x) = x − 1.", "~(−18) = 17."]),
                 q_bit("-12 & -14", "hard", neg_steps("-12 & -14")), q_bit("-1 ^ 7", "medium", neg_steps("-1 ^ 7"))],
}

# ================= 08 — haqiqiy sonlar =================

t08 = {
    "nom": "Haqiqiy sonlar kompyuterda: suzuvchi nuqta",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Haqiqiy son suzuvchi nuqtali shaklda saqlanadi: son = mantissa · asos^tartib. Normallashgan shaklda mantissa 0,1 ≤ m < 1 "
          "(o‘nlikda) yoki 1 ≤ m < 2 (ikkilikda): 125,6 = 0,1256 · 10³. Ko‘p o‘nlik kasrlar (masalan, 0,1) ikkilikda cheksiz kasr — "
          "kompyuterda taxminiy saqlanadi, shuning uchun 0,1 + 0,2 aniq 0,3 chiqmaydi."),
        Q("125,6 ning normallashgan shaklida tartib nechaga teng?", ["3", "2", "1", "4"], 0, "To‘g‘ri: 125,6 = 0,1256 · 10³."),
    ],
    "usullar": [{"nom": "Vergulni suring", "qadamlar": ["Vergulni birinchi qiymatli raqam oldiga suring (mantissa 0,1 dan 1 gacha).",
                                                        "Nechta xonaga surilgan bo‘lsa — shu tartib (chapga — musbat).",
                                                        "«Aniq saqlanmaydi» — ikkilikda cheksiz bo‘ladigan kasrlar (0,1; 0,2; 0,3)."]}],
    "savollar": [
        S("Haqiqiy son kompyuterda qanday shaklda saqlanadi?", ["suzuvchi nuqtali (mantissa va tartib)", "faqat butun son ko‘rinishida",
                                                                "matn ko‘rinishida", "rim raqamlarida"], 0,
          ["Haqiqiy son — mantissa · asos^tartib.", "Javob: suzuvchi nuqtali shakl."], "easy"),
        O("0,00345 sonining normallashgan shakli 0,345 · 10^k. k ni toping.", "-2", ["Vergulni 2 xona o‘ngga surdik: 0,00345 = 0,345 · 10⁻².", "k = −2."]),
        O("4567,8 = 0,45678 · 10^k. k ni toping.", "4", ["Vergul 4 xona chapga surildi.", "k = 4."], "easy"),
        S("Quyidagi o‘nlik kasrlardan qaysi biri ikkilikda aniq (chekli) ifodalanadi?", ["0,5", "0,1", "0,2", "0,3"], 0,
          ["Chekli bo‘ladi — maxraji 2 ning darajasi bo‘lgan kasr: 0,5 = ½.", "0,1; 0,2; 0,3 — cheksiz davriy."], "medium"),
        S("Python’da 0.1 + 0.2 == 0.3 ifodasi nima qaytaradi?", ["False", "True", "xato beradi", "0.3"], 0,
          ["0,1 va 0,2 ikkilikda taxminiy saqlanadi — yig‘indi 0.30000000000000004.", "Javob: False."], "medium"),
        S("Normallashgan shaklda mantissa qanday oraliqda bo‘ladi (o‘nlikda)?", ["0,1 ≤ m < 1", "1 ≤ m < 10", "0 ≤ m < 0,1", "istalgan"], 0,
          ["Birinchi qiymatli raqam verguldan keyin turadi.", "Javob: 0,1 ≤ m < 1."], "easy"),
        O("125,6 = 0,1256 · 10^k. k ni toping.", "3", ["Vergul 3 xona chapga surildi.", "k = 3."], "easy"),
        S("Suzuvchi nuqtali sonning qaysi qismi aniqlikni belgilaydi?", ["mantissa", "tartib", "ishora", "asos"], 0,
          ["Mantissa — sonning raqamlari, xonasi ko‘p bo‘lsa aniqroq.", "Tartib — kattaligi (oraliq)."], "medium"),
        O("0,000072 = 0,72 · 10^k. k ni toping.", "-4", ["Vergul 4 xona o‘ngga surildi.", "k = −4."]),
        S("Qaysi biri suzuvchi nuqtali son (Python’da float)?", ["3.0", "3", "\"3\"", "True"], 0,
          ["Nuqtali yozuv — float.", "3 — int, \"3\" — matn, True — mantiqiy."], "easy"),
    ],
}

# ================= dars boshidagi attestatsiya savollari =================

def range_2026():
    x, y = smallest_with(8, 3, 5), smallest_with(16, 3, 12)
    return O("8 likdagi 3 xonali eng kichik son berilgan va unda albatta 5 raqami qatnashgan. 16 likdagi eng kichik 3 xonali son berilgan va "
             "unda aniq C raqami qatnashgan. Ularning (chegarali bilan birga) orasida nechta natural son bor?",
             str(y - x + 1),
             [f"8 likda: 105₈ = {x}.", f"16 likda: 10C₁₆ = {y}.", f"{y} − {x} + 1 = {y - x + 1}."], "hard")


ATT = {
    # 18290 (Attestatsiya 2026)
    "1.2.1b.01": A("Attestatsiya, 2026", 0, S("Quyida berilgan sonlarni o‘sish tartibida joylashtiring: 1) 10011100₂  2) 9F₁₆  3) 222₈",
                                              ["3, 1, 2", "3, 2, 1", "1, 2, 3", "2, 3, 1"], 0,
                                              ["O‘nlikka: 10011100₂ = 156, 9F₁₆ = 159, 222₈ = 146.", "O‘sish tartibi: 146, 156, 159 — 3, 1, 2."])),
    # 19516 (Attestatsiya 2026-10) — javob variant ko'rinishida (manbada 4 variant), son bo'lgani uchun ochiq
    "1.2.1b.02": A("Attestatsiya, 2026-oktabr", 0, range_2026()),
    # 18881 (Attestatsiya 2022)
    "1.2.1b.03": A("Attestatsiya, 2022", 0, O("Ayirishni bajaring (ikkilikda): 101011₂ − 10101,1₂", "10101,1",
                                              ["O‘nlikka: 101011₂ = 43, 10101,1₂ = 21,5.", "43 − 21,5 = 21,5.", "Ikkilikka: 21 = 10101₂, 0,5 = 0,1₂ → 10101,1₂."])),
    # 18268 (Attestatsiya 2022-10)
    "1.2.1b.04": A("Attestatsiya, 2022-oktabr", 0, O("245 + 164 = 420 ifoda qaysi sanoq sistemasida bajarilgan?", "9",
                                                     ["Eng katta raqam 6 — asos kamida 7.", "Oxirgi xona: 5 + 4 = 9, natijada 0 — demak 9 = 1·b + 0, b = 9.",
                                                      "Tekshiruv: 245₉ = 203, 164₉ = 139, 420₉ = 342 = 203 + 139."], "hard")),
    # 18911 (Attestatsiya 2022)
    "1.2.1b.05": A("Attestatsiya, 2022", 0, O("7^27 soni 8 lik sanoq sistemasida qanday raqam bilan tugaydi?", "7",
                                              ["Oxirgi raqam — 8 ga bo‘lgandagi qoldiq.", "7 → 7, 7² = 49 → 1, 7³ → 7 …: toq darajada qoldiq 7.",
                                               "27 — toq, javob: 7."], "hard")),
    # 18099 (Attestatsiya 2022-03)
    "1.2.1b.06": A("Attestatsiya, 2022-mart", 0, O("print(6 | 11) = ?", "15", bits_steps(6, 11, "|"), "medium", hint="Butun sonni kiriting")),
    # 18102 (Attestatsiya 2022-03)
    "1.2.1b.07": A("Attestatsiya, 2022-mart", 0, O("print(-9 & 8) = ?", str(-9 & 8),
                                                   ["−9 qo‘shimcha kodda: 8 = 1000₂, teskari — …0111.", "…0111 & 1000 = 0000.", f"Natija: {-9 & 8}."],
                                                   "medium", hint="Butun sonni kiriting (manfiy bo‘lishi mumkin)")),
    "1.2.1b.08": A("Attestatsiyaga o‘xshash savol", 0, S("Haqiqiy sonning normallashgan shaklida «tartib» nimani bildiradi?",
                                                          ["asos qaysi darajaga ko‘tarilishini", "sonning ishorasini", "raqamlar sonini", "asosni"], 0,
                                                          ["son = mantissa · asos^tartib.", "Tartib — asosning darajasi."])),
}

doc = {
    "mavzu": "1.2.1b",
    "_izoh": "Dars oqimi kontenti (06.12–08.12 qoidalari): turlar attestatsiya savollaridan, har dars attestatsiya savoli bilan "
             "boshlanadi; javoblar scripts/oqim_1_2_1b.py da hisoblangan. Claude yozgan, foydalanuvchi tasdiqlaydi.",
    "darslar": [
        {"kod": "1.2.1b.01", "turlar": [t01]},
        {"kod": "1.2.1b.02", "turlar": [t02a, t02b, t02c]},
        {"kod": "1.2.1b.03", "turlar": [t03]},
        {"kod": "1.2.1b.04", "turlar": [t04]},
        {"kod": "1.2.1b.05", "turlar": [t05]},
        {"kod": "1.2.1b.06", "turlar": [t06]},
        {"kod": "1.2.1b.07", "turlar": [t07]},
        {"kod": "1.2.1b.08", "turlar": [t08]},
    ],
}
for _lesson in doc["darslar"]:
    _lesson["attestatsiya"] = ATT[_lesson["kod"]]

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "app" / "content" / "oqim" / "1.2.1b.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out.name, "turlar:", sum(len(d["turlar"]) for d in doc["darslar"]),
          "savollar:", sum(len(t["savollar"]) for d in doc["darslar"] for t in d["turlar"]))

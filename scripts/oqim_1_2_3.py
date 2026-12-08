"""1.2.3 «Kodlash va kombinatorika» dars oqimi: app/content/oqim/1.2.3.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 12 savol — notekis kodni dekodlash 3, kombinatorika 3, ASCII 1,
minimal bit 1, XOR 1). Fano sharti va eng qisqa kod darslarida haqiqiy savol yo'q — «Attestatsiyaga o'xshash savol».
Javoblar (dekodlash, sanash) kod bilan, sanashlar to'liq sanab chiqish (itertools) bilan tekshirilgan.
Ishga tushirish: .venv/Scripts/python scripts/oqim_1_2_3.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, T, TB, tur, yoz  # noqa: E402


def bits_of(n):
    return (n - 1).bit_length()


# ================= 1.2.3.01 — tekis kod, ASCII =================

def b8(ch):
    return format(ord(ch), "08b")


def q_ascii_dec(ch, d="easy"):
    return O(f"ASCII jadvalida «{ch}» belgisining o‘nlik kodi nechaga teng?", ord(ch),
             [f"Tayanch kodlar: «A» — 65, «a» — 97, «0» — 48.", f"«{ch}» — {ord(ch)}."], d)


def q_ascii_shift(base, ch):
    return O(f"ASCII da «{base}» ning kodi {ord(base)}. «{ch}» ning kodi nechaga teng?", ord(ch),
             [f"Harflar alifbo tartibida ketma-ket kodlangan: «{ch}» «{base}» dan {ord(ch) - ord(base)} ta keyin.",
              f"{ord(base)} + {ord(ch) - ord(base)} = {ord(ch)}."], "easy")


def q_ascii_bin(ch):
    right = b8(ch)
    wrong = [format(ord(ch) + 1, "08b"), format(ord(ch) ^ 0b100000, "08b"), format(ord(ch) - 2, "08b")]
    return S(f"Quyidagi kodlardan qaysi biri ASCII da «{ch}» belgisining ikkilik kodi?", [right] + wrong, 0,
             [f"«{ch}» — {ord(ch)}.", f"{ord(ch)} = {right}₂ (8 bit)."], "medium")


def q_ascii_word(word):
    code = " ".join(b8(c) for c in word)
    st = [f"Har baytni o‘nlikka: {', '.join(str(ord(c)) for c in word)}.", f"Belgilar: {', '.join(word)} → «{word}»."]
    if len(word) <= 3:
        return O(f"ASCII kodlari ketma-ketligi qaysi so‘zni bildiradi: {code}?", word, st, "medium", hint="So‘zni katta harflar bilan kiriting")
    wrong = [word[::-1], word[1:] + word[0], word.lower()[:1].upper() + "".join(chr(ord(c) + 1) for c in word[1:])]
    return S(f"ASCII kodlari ketma-ketligi qaysi so‘zni bildiradi: {code}?", [word] + wrong, 0, st, "medium")


t01 = tur("Tekis kod: ASCII jadvali", "hisob", [
    T("Har belgiga bir xil uzunlikdagi kod",
      "Tekis (bir tekis) kodda barcha belgilar kodi bir xil uzunlikda: ASCII da har belgi 8 bit (1 bayt). Notekis kodda — har xil "
      "uzunlikda (ko‘p uchraydigan belgiga qisqa kod). ASCII da harflar alifbo tartibida ketma-ket: «A» — 65, «B» — 66 …, kichik "
      "«a» — 97 (katta harfdan 32 ta keyin), «0» — 48. Testda tez yo‘l: tayanch kodni yod biling va farqni qo‘shing; ikkilikda "
      "katta va kichik harf faqat bitta bit (32) bilan farq qiladi."),
    TB("Tayanch kodlar", ["Belgi", "O‘nlik", "Ikkilik"], [["A", "65", "01000001"], ["a", "97", "01100001"], ["0", "48", "00110000"], ["bo‘shliq", "32", "00100000"]]),
    Q("ASCII da «C» ning kodi nechaga teng?", ["67", "66", "99", "35"], 0, "To‘g‘ri: A = 65, C — ikkita keyin: 67."),
], [M("Tayanch + farq", ["Eng yaqin tayanch kodni oling (A = 65, a = 97, 0 = 48).", "Alifbodagi farqni qo‘shing.", "Ikkilik so‘ralsa — 8 xonada yozing."])],
    [q_ascii_dec("D"), q_ascii_dec("z", "medium"), q_ascii_shift("a", "f"), q_ascii_shift("A", "K"), q_ascii_bin("K"), q_ascii_bin("e"),
     q_ascii_word("CAT"), q_ascii_word("Python"), q_ascii_dec("5"),
     S("Tekis kodning belgisi qaysi?", ["barcha belgilar kodi bir xil uzunlikda", "ko‘p uchraydigan belgiga qisqa kod", "kod faqat 0 lardan iborat",
                                        "kodlar uzunligi 1 bit"], 0, ["Tekis — bir xil uzunlik (ASCII — 8 bit).", "Har xil uzunlik — notekis kod."], "easy")])

# ================= 1.2.3.02 — dekodlash =================


def parses(msg, codes):
    """msg ni kodlar bo'yicha barcha bo'lishlar (harflar ro'yxati)."""
    if not msg:
        return [""]
    out = []
    for ch, c in codes.items():
        if msg.startswith(c):
            out += [ch + rest for rest in parses(msg[len(c):], codes)]
    return out


def table(codes):
    return ", ".join(f"{k} — {v}" for k, v in codes.items())


def split_steps(msg, codes):
    word = parses(msg, codes)
    assert len(word) == 1, (msg, word)
    word, parts, pos = word[0], [], 0
    for ch in word:
        parts.append(codes[ch])
    return word, " | ".join(parts)


def q_which(codes, msgs, d="hard"):
    ok = [i for i, m in enumerate(msgs) if parses(m, codes)]
    assert len(ok) == 1, ok
    k = ok[0]
    word, cut = split_steps(msgs[k], codes)
    listing = "  ".join(f"{i + 1}) {m}" for i, m in enumerate(msgs))
    opts = [f"{k + 1}-xabar"] + [f"{i + 1}-xabar" for i in range(len(msgs)) if i != k]
    bad = [i for i in range(len(msgs)) if i != k]
    return S(f"Harflar kodlari: {table(codes)}. Quyidagi xabarlardan faqat bittasi to‘g‘ri kodlangan (oxirigacha ochiladi). Qaysi biri? {listing}",
             opts, 0, ["Har xabarni chapdan o‘qiymiz: kod jadvalidagi qaysi kod bilan boshlansa, shuni ajratamiz.",
                       f"{k + 1}-xabar: {cut} → {word}.", f"Qolganlari ({', '.join(str(i + 1) for i in bad)}) oxirida ortiqcha bitlar qoladi."], d)


def q_decode(codes, word, d="medium"):
    msg = "".join(codes[c] for c in word)
    w, cut = split_steps(msg, codes)
    st = [f"Chapdan ajratamiz: {cut}.", f"Harflar: {w}."]
    if len(word) <= 3:
        return O(f"Harflar kodlari: {table(codes)}. {msg} xabarini dekodlang.", word, st, d, hint="Harflarni ketma-ket kiriting")
    letters = list(codes)
    wrong = [word[::-1], word[:2] + word[2:][::-1], "".join(letters[(letters.index(c) + 1) % len(letters)] for c in word)]
    wrong = [x for x in dict.fromkeys(wrong) if x != word][:3]
    return S(f"Harflar kodlari: {table(codes)}. {msg} xabarini dekodlang.", [word] + wrong, 0, st, d)


def q_len(codes, word):
    n = sum(len(codes[c]) for c in word)
    return O(f"Harflar kodlari: {table(codes)}. «{word}» so‘zining kodi necha bitdan iborat?", n,
             [" + ".join(f"{c}:{len(codes[c])}" for c in word) + ".", f"Jami: {n} bit."], "easy")


C1 = {"A": "00", "B": "11", "C": "10", "D": "010", "E": "0110"}
C2 = {"A": "0", "B": "10", "C": "110", "D": "111"}
C3 = {"A": "01", "B": "10", "C": "000", "D": "001", "E": "11"}

t02 = tur("Notekis kodni dekodlash", "hisob", [
    T("Chapdan, bitta-bitta",
      "Kodlar har xil uzunlikda bo‘lsa, xabar chapdan o‘qiladi: boshlanishi jadvaldagi qaysi kodga mos kelsa, shu harf ajratiladi va "
      "qolgan qismdan davom etiladi. Fano sharti bajarilgan (birorta kod boshqasining boshi emas) jadvalda har qadamda faqat bitta "
      "mos kod bor — xabar bir qiymatli ochiladi. Testda tez yo‘l: «qaysi xabar to‘g‘ri kodlangan» savolida har xabarni oxirigacha "
      "o‘qing — noto‘g‘risida oxirida hech bir kodga mos kelmaydigan bitlar qoladi."),
    Q("A — 0, B — 10, C — 11. 10011 qaysi so‘z?", ["BAC", "ABC", "BCA", "CAB"], 0, "To‘g‘ri: 10 | 0 | 11 → B A C."),
], [M("Ajratib o‘qish", ["Xabar boshini jadvaldagi kodlar bilan solishtiring.", "Mos kodni ajrating, harfini yozing.", "Qolgan qism bilan takrorlang; ortiqcha bit qolsa — xabar xato."])],
    [q_which(C1, ["00010100001", "01011000110", "01100001001", "00100110110"]),
     q_decode(C2, "BAD"), q_decode(C2, "CABDA"), q_decode(C3, "BEAD"), q_decode(C1, "DEC"),
     q_len(C1, "BADE"), q_len(C3, "DECADA"),
     q_which(C2, ["110011", "110010", "111101", "011011"]),
     q_which(C3, ["1100100", "1000111", "01100011", "0110110"], "medium")])

# ================= 1.2.3.03 — Fano sharti =================


def prefix_free(codes):
    cs = list(codes)
    return all(not b.startswith(a) for a, b in itertools.permutations(cs, 2))


def q_fano_set(sets, d="medium", lead=""):
    ok = [i for i, s in enumerate(sets) if prefix_free(s)]
    assert len(ok) == 1, ok
    right = ", ".join(sets[ok[0]])
    opts = [right] + [", ".join(s) for i, s in enumerate(sets) if i != ok[0]]
    why = []
    for i, s in enumerate(sets):
        if i != ok[0]:
            a, b = next((a, b) for a, b in itertools.permutations(s, 2) if b.startswith(a))
            why.append(f"{a} — {b} ning boshi")
    return S(lead + "Qaysi kodlar to‘plami Fano shartini qanoatlantiradi (birorta kod boshqasining boshi emas)?", opts, 0,
             ["Har to‘plamda qisqa kodlarni uzunlarining boshi bilan solishtiramiz.", "Noto‘g‘rilarida: " + "; ".join(why) + ".", f"Mos to‘plam: {right}."], d)


def q_fano_add(codes, letter, cands, d="medium"):
    ok = [c for c in cands if prefix_free(list(codes.values()) + [c])]
    assert len(ok) == 1, ok
    return S(f"Harflar kodlari: {table(codes)}. {letter} harfi uchun quyidagi kodlardan qaysi birini tanlasa Fano sharti saqlanadi?", ok + [c for c in cands if c not in ok], 0,
             ["Yangi kod mavjud kodlardan biri bilan boshlanmasligi va o‘zi ularning boshi bo‘lmasligi kerak.", f"Mos keladi: {ok[0]}."], d)


t03 = tur("Fano sharti: prefiks kodlar", "hisob", [
    T("Birorta kod boshqasining boshi emas",
      "Fano sharti: hech bir kod boshqa kodning boshlanishi (prefiksi) bo‘lmasligi kerak. Shunda notekis kod bilan yozilgan "
      "xabar ajratuvchisiz ham bir qiymatli o‘qiladi. Masalan, 0, 10, 110, 111 — shart bajariladi; 0, 01, 11 — bajarilmaydi "
      "(0 — 01 ning boshi). Testda tez yo‘l: kodlarni daraxtda tasavvur qiling — har kod barg bo‘lishi, ya’ni undan keyin "
      "davom etuvchi boshqa kod bo‘lmasligi kerak."),
    Q("0, 10, 101 to‘plami Fano shartini qanoatlantiradimi?", ["yo‘q, 10 — 101 ning boshi", "ha", "yo‘q, 0 — 10 ning boshi", "yo‘q, kodlar soni toq"], 0,
      "To‘g‘ri: 101 kodi 10 bilan boshlanadi."),
], [M("Juftlab tekshirish", ["Kodlarni uzunligi bo‘yicha tartiblang.", "Har qisqa kod uzunroqlarning boshida turmaganini tekshiring.", "Birorta mos tushsa — shart buzilgan."])],
    [q_fano_set([["0", "10", "110", "111"], ["0", "01", "11"], ["1", "00", "10"], ["00", "01", "010"]]),
     q_fano_set(lead="Harflar uchun to‘rtta kodlar to‘plami taklif qilindi. ", sets=[["00", "01", "10", "110"], ["0", "1", "10"], ["11", "110", "00"], ["01", "10", "011"]]),
     q_fano_set(lead="Notekis kod tanlanmoqda. ", sets=[["10", "11", "000", "001"], ["1", "11", "00"], ["0", "100", "10"], ["01", "011", "1"]], d="easy"),
     q_fano_add({"A": "0", "B": "10", "C": "110"}, "D", ["111", "1", "11", "01"]),
     q_fano_add({"A": "00", "B": "01", "C": "10"}, "D", ["11", "0", "001", "1"]),
     q_fano_add({"A": "1", "B": "01", "C": "000"}, "D", ["001", "0", "10", "011"], "hard"),
     O("Kodlar 00, 01 va 10 tanlangan. Fano sharti saqlanib, yana nechta ikki bitli kod qo‘shish mumkin?", 1,
       ["Ikki bitli kodlar: 00, 01, 10, 11.", "Bo‘sh qolgan — faqat 11."], "easy"),
     S("Fano sharti bajarilgan kod qanday afzallik beradi?", ["xabar ajratuvchisiz bir qiymatli dekodlanadi", "kodlar bir xil uzunlikda bo‘ladi",
                                                            "xatolar tuzatiladi", "kod uzunligi doim 8 bit"], 0,
       ["Prefiks kod — o‘qishda har qadamda yagona tanlov.", "Javob: bir qiymatli dekodlash."], "easy")])

# ================= 1.2.3.04 — eng qisqa kod =================

ALL = [format(n, f"0{k}b") for k in range(1, 7) for n in range(2 ** k)]


def shortest(codes, extra=1):
    """Fano saqlanadigan extra ta yangi kod: uzunliklar yig'indisi eng kichik."""
    best = None
    for combo in itertools.combinations([c for c in ALL if len(c) <= 5], extra):
        if prefix_free(list(codes.values()) + list(combo)):
            s = sum(map(len, combo))
            if best is None or s < best[0]:
                best = (s, combo)
    return best


def q_short(codes, letters, d="hard"):
    s, combo = shortest(codes, len(letters))
    what = f"{letters[0]} harfi kodining eng kichik uzunligi" if len(letters) == 1 else f"{' va '.join(letters)} harflari kodlari uzunliklari yig‘indisining eng kichik qiymati"
    return O(f"Harflar kodlari: {table(codes)}. Fano sharti saqlanishi uchun {what} nechaga teng?", s,
             ["Mavjud kodlar bilan boshlanmaydigan va ularning boshi bo‘lmaydigan eng qisqa bo‘sh shoxlarni izlaymiz.",
              f"Mos kodlar: {', '.join(combo)}.", f"Javob: {s}."], d)


t04 = tur("Fano sharti bilan eng qisqa kod", "hisob", [
    T("Bo‘sh shoxni toping",
      "Kodlarni ikkilik daraxtda tasvirlang: chapga 0, o‘ngga 1; har kod — barg. Yangi harfga kod tanlash uchun daraxtdagi bo‘sh "
      "(hech bir kod band qilmagan va ostida kod yo‘q) eng yuqori tugunni toping — uning chuqurligi eng qisqa kod uzunligi. "
      "Ikki harf kerak bo‘lsa, bitta bo‘sh tugunni ikkiga (…0 va …1) bo‘lish mumkin. Testda tez yo‘l: avval 1, 2, 3 bitli "
      "kodlarni ketma-ket sinab ko‘ring — mos kelgan birinchisi javob."),
    Q("A — 0, B — 10. C uchun eng qisqa kod uzunligi?", ["2", "1", "3", "4"], 0, "To‘g‘ri: 11 — bo‘sh, uzunligi 2."),
], [M("Daraxt", ["Mavjud kodlarni daraxtga joylang.", "Bo‘sh tugunlarni yuqoridan pastga qarab toping.", "Bir nechta harf kerak bo‘lsa — bo‘sh tugunlarni bo‘lib taqsimlang."])],
    [q_short({"A": "0", "B": "10"}, "C", "easy"), q_short({"A": "00", "B": "01", "C": "100"}, "D", "medium"),
     q_short({"A": "1", "B": "01", "C": "001"}, "D", "medium"), q_short({"A": "0", "B": "10", "C": "110"}, "DE"),
     q_short({"A": "00", "B": "10", "C": "11"}, "DE"), q_short({"A": "01", "B": "10", "C": "000"}, "DE"),
     q_short({"A": "1", "B": "000", "C": "001", "D": "010"}, "E", "medium"),
     q_short({"A": "11", "B": "10", "C": "011"}, "DE")])

# ================= 1.2.3.05 — minimal bitlar =================


def letters_of(word):
    return sorted(set(word))


def q_word_bits(word, d="medium"):
    ls = letters_of(word)
    i = bits_of(len(ls))
    return O(f"«{word}» so‘zi harflari eng kam bitli tekis kod bilan kodlandi (faqat shu so‘zdagi harflar). So‘z kodi necha bitdan iborat?",
             len(word) * i, [f"Turli harflar: {', '.join(ls)} — {len(ls)} ta.", f"{len(ls)} ≤ 2^{i} → i = {i} bit.", f"{len(word)} · {i} = {len(word) * i} bit."], d)


def q_letter_code(word, letter, d="hard"):
    ls = letters_of(word)
    i = bits_of(len(ls))
    k = ls.index(letter)
    code = format(k, f"0{i}b")
    assert code[0] == "1", code
    return O(f"«{word}» so‘zi harflari eng kam bitli tekis kod bilan kodlandi; kodlar o‘sish tartibi lotin alifbosi tartibiga mos "
             f"(birinchi harf — 0). {letter} harfining kodini toping.", code,
             [f"Turli harflar alifbo tartibida: {', '.join(ls)} — {len(ls)} ta, i = {i} bit.", f"{letter} — {k}-o‘rinda (0 dan sanaganda).",
              f"{k} = {code}₂ ({i} xonada)."], d, hint="Kodni kiriting (masalan, 101)")


t05 = tur("Tekis kod uchun minimal bitlar", "hisob", [
    T("Turli belgilarni sanang",
      "Faqat berilgan belgilarni kodlash kerak bo‘lsa, alifbo — shu turli belgilar. Ularning soni N bo‘lsa, minimal tekis kod "
      "uzunligi i: N ≤ 2^i. Xabar kodi = belgilar soni · i. Kodlar alifbo tartibida berilsa: harflarni tartiblang, birinchisi "
      "0 (000…), keyingisi 1 … — harfning o‘rni ikkilikda, i xonaga to‘ldirib. Testda tez yo‘l: takrorlangan harflarni bir marta sanang."),
    Q("«ANANAS» so‘zida nechta turli harf bor?", ["3", "6", "4", "2"], 0, "To‘g‘ri: A, N, S — 3 ta."),
], [M("Uch qadam", ["Turli belgilarni yozib chiqing (takrorlarsiz).", "N ≤ 2^i bo‘yicha i ni toping.", "Kod so‘ralsa — tartibdagi o‘rnini i xonali ikkilikda yozing."])],
    [q_word_bits("MATEMATIKA"), q_word_bits("ALGORITM", "easy"), q_word_bits("KOMPYUTER"), q_word_bits("ANANAS", "easy"),
     q_letter_code("ALGORITM", "O"), q_letter_code("MATEMATIKA", "T"), q_letter_code("KOMPYUTER", "Y"),
     O("32 ta turli belgidan iborat xabar tekis kod bilan kodlandi. Bitta belgi kodi necha bit?", 5, ["32 = 2⁵.", "i = 5."], "easy")])

# ================= 1.2.3.06 — ko'paytirish qoidasi =================


def q_pow(text, m, n, d="easy", note=None):
    return O(text, m ** n, [note or f"Har o‘ringa {m} ta tanlov, o‘rinlar {n} ta.", f"N = {m}^{n} = {m ** n}."], d)


t06 = tur("Ko‘paytirish qoidasi: N = m^n", "hisob", [
    T("Har o‘rin — mustaqil tanlov",
      "Agar kodning har bir o‘rniga m ta belgidan istalgani qo‘yilsa va o‘rinlar n ta bo‘lsa, turli kodlar soni N = m^n (ikkilikda "
      "n bitli kodlar — 2^n). O‘rinlar har xil to‘plamdan tanlansa — tanlovlar ko‘paytiriladi: 2 harf (26 tadan) va 3 raqam — "
      "26 · 26 · 10 · 10 · 10. Testda tez yo‘l: «nechta turli kod / signal / so‘z» — har o‘rindagi tanlovlarni yozib ko‘paytiring."),
    Q("Nuqta va tiredan 3 uzunlikdagi nechta signal tuzish mumkin?", ["8", "6", "9", "3"], 0, "To‘g‘ri: 2³ = 8."),
], [M("O‘rinlarni ko‘paytirish", ["O‘rinlar sonini aniqlang.", "Har o‘rindagi tanlovlar sonini yozing.", "Ko‘paytiring (bir xil bo‘lsa — daraja)."])],
    [q_pow("Nuqta va tiredan foydalanib 5 uzunlikdagi nechta turli signal tuzish mumkin?", 2, 5),
     q_pow("3 xil rangli chiroq ketma-ket 4 marta yonadi. Nechta turli ketma-ketlik bo‘ladi?", 3, 4),
     q_pow("Svetoforda 3 ta chiroq, har biri yonadi yoki o‘chadi. Nechta turli holat bo‘lishi mumkin?", 2, 3),
     q_pow("Raqamli qulf kodi 4 ta raqamdan (0–9) iborat. Nechta turli kod bor?", 10, 4),
     q_pow("A, B, C, D, E harflaridan 3 harfli nechta «so‘z» tuzish mumkin (harflar takrorlanishi mumkin)?", 5, 3),
     q_pow("Necha xil 8 bitli ikkilik kod mavjud?", 2, 8),
     O("Avtomobil raqami: 2 ta lotin harfi (26 ta) va 3 ta raqam (0–9). Nechta turli raqam tuzish mumkin?", 26 * 26 * 1000,
       ["Harflar: 26 · 26 = 676.", "Raqamlar: 10 · 10 · 10 = 1000.", f"676 · 1000 = {26 * 26 * 1000}."], "medium"),
     O("Kamida 100 ta turli buyumni ikkilik kod bilan belgilash uchun kod eng kamida necha bitli bo‘lishi kerak?", 7,
       ["2⁶ = 64 < 100 ≤ 128 = 2⁷.", "Javob: 7 bit."], "medium")])

# ================= 1.2.3.07 — shartli so'zlar =================


def count(alpha, n, cond, repeat=True):
    gen = itertools.product(alpha, repeat=n) if repeat else itertools.permutations(alpha, n)
    return sum(1 for w in gen if cond(w))


def q_cond(text, alpha, n, cond, steps, repeat=True, d="medium"):
    return O(text, count(alpha, n, cond, repeat), steps, d)


T7 = lambda w: True  # noqa: E731
n_dig = count("0123456789", 3, lambda w: w[0] != "0", repeat=False)
n_a = count("ABCD", 5, lambda w: "A" in w)
n_adj = count("ABC", 5, lambda w: all(a != b for a, b in zip(w, w[1:])))
n_even = count("12345", 4, lambda w: int(w[-1]) % 2 == 0)
n_kod = count("KOD", 4, lambda w: w.count("K") == 1)

t07 = tur("Shartli so‘zlar soni", "hisob", [
    T("Avval cheklangan o‘rin",
      "Takrorlanmasa: birinchi o‘ringa n ta, ikkinchisiga n − 1 ta … tanlov (A, B, C, D, E dan 3 harfli — 5 · 4 · 3 = 60). Cheklov "
      "bo‘lsa (son 0 bilan boshlanmaydi, oxiri juft) — avval cheklangan o‘rinni to‘ldiring. «Kamida bitta A» — hammasidan A siz "
      "so‘zlarni ayiring: 4⁵ − 3⁵. «Qo‘shni harflar har xil» — birinchisi m, keyingilari m − 1 tadan. Testda tez yo‘l: o‘rinlar "
      "ostiga tanlovlar sonini yozib ko‘paytiring."),
    Q("A, B, C, D, E harflaridan harflari takrorlanmaydigan 3 harfli nechta so‘z bor?", ["60", "125", "10", "15"], 0, "To‘g‘ri: 5 · 4 · 3 = 60."),
], [M("O‘rinlar jadvali", ["Cheklangan o‘rindan boshlang.", "Har o‘rin ostiga tanlovlar sonini yozing.", "Ko‘paytiring."]),
    M("Teskari sanash", ["«Kamida bitta» — barcha so‘zlar sonini toping.", "Shartga zid so‘zlarni ayiring."])],
    [q_cond("A, B, C, D, E harflaridan harflari takrorlanmaydigan 3 harfli nechta so‘z tuzish mumkin?", "ABCDE", 3, T7,
            ["Takrorlanmaydi: 5 · 4 · 3.", "= 60."], repeat=False, d="easy"),
     O("Raqamlari takrorlanmaydigan nechta uch xonali son bor?", n_dig, ["Birinchi raqam 0 bo‘lmaydi: 9 tanlov.", "Keyin 9 va 8 tanlov.",
                                                                          f"9 · 9 · 8 = {n_dig}."], "medium"),
     O("A, B, C, D harflaridan tuzilgan 5 harfli so‘zlardan nechtasida A kamida bir marta uchraydi?", n_a,
       ["Barcha so‘zlar: 4⁵ = 1024.", "A siz: 3⁵ = 243.", f"1024 − 243 = {n_a}."], "hard"),
     O("A, B, C harflaridan 5 harfli so‘zlar tuziladi, yonma-yon turgan harflar bir xil emas. Nechta so‘z bor?", n_adj,
       ["Birinchi harf: 3 tanlov, har keyingisi oldingisidan farqli: 2 tanlov.", f"3 · 2⁴ = {n_adj}."], "medium"),
     O("1, 2, 3, 4, 5 raqamlaridan (takrorlanishi mumkin) nechta to‘rt xonali juft son tuzish mumkin?", n_even,
       ["Oxirgi raqam juft: 2 yoki 4 — 2 tanlov.", "Qolgan uch o‘rin: 5 tadan.", f"5³ · 2 = {n_even}."], "medium"),
     O("K, O, D harflaridan 4 harfli so‘zlar tuziladi, K harfi aynan bir marta uchraydi. Nechta so‘z bor?", n_kod,
       ["K ning o‘rni: 4 tanlov.", "Qolgan 3 o‘ringa O yoki D: 2³ = 8.", f"4 · 8 = {n_kod}."], "hard"),
     O("ALGORITM so‘zi harflaridan harflari takrorlanmaydigan 3 harfli nechta so‘z tuzish mumkin?", 8 * 7 * 6,
       ["ALGORITM da 8 ta turli harf.", "8 · 7 · 6 = 336."], "medium"),
     O("2, 4, 6 raqamlaridan raqamlari takrorlanmaydigan nechta uch xonali son tuzish mumkin?", 6, ["3 · 2 · 1 = 6."], "easy")])

# ================= 1.2.3.08 — uzunligi oraliqdagi kodlar =================


def q_range(text, m, a, b, d="medium"):
    s = sum(m ** k for k in range(a, b + 1))
    return O(text, s, [" + ".join(f"{m}^{k}" for k in range(a, b + 1)) + " = " + " + ".join(str(m ** k) for k in range(a, b + 1)) + ".",
                       f"Jami: {s}."], d)


t08 = tur("Uzunligi oraliqdagi kodlar soni", "hisob", [
    T("Har uzunlikni alohida sanab qo‘shing",
      "Uzunligi a dan b gacha bo‘lgan kodlar soni = m^a + m^(a+1) + … + m^b (m — belgilar soni). Ikki belgida (nuqta–tire, +/−) "
      "1 dan n gacha: 2 + 4 + … + 2^n = 2^(n+1) − 2. «Kamida K ta harfni kodlash uchun eng qisqa maksimal uzunlik» — yig‘indi K ga "
      "yetguncha qo‘shib boring. Testda tez yo‘l: 2 + 4 + 8 + 16 + 32 = 62 kabi yig‘indilarni yod biling."),
    Q("Nuqta va tiredan uzunligi 1 dan 3 gacha bo‘lgan nechta signal bor?", ["14", "8", "6", "15"], 0, "To‘g‘ri: 2 + 4 + 8 = 14."),
], [M("Yig‘indi", ["Har uzunlik uchun m^k ni hisoblang.", "Qo‘shing.", "Ikki belgida: 2^(b+1) − 2^a."])],
    [q_range("Morze alifbosida (nuqta va tire) uzunligi 1 dan 5 gacha bo‘lgan nechta turli kod bor?", 2, 1, 5),
     q_range("Nuqta va tiredan uzunligi 1 dan 4 gacha bo‘lgan nechta signal tuzish mumkin?", 2, 1, 4, "easy"),
     q_range("3 xil signaldan uzunligi 1 dan 3 gacha bo‘lgan nechta ketma-ketlik tuzish mumkin?", 3, 1, 3),
     q_range("Uzunligi 3 dan 5 gacha bo‘lgan nechta ikkilik kod mavjud?", 2, 3, 5),
     q_range("4 xil rangli bayroqcha bilan 1, 2 yoki 3 ta bayroqchadan iborat nechta signal berish mumkin?", 4, 1, 3),
     O("Kamida 30 ta harfni nuqta–tire kodlari bilan kodlash kerak (kod uzunligi 1 dan L gacha). L ning eng kichik qiymati?", 4,
       ["1 dan 3 gacha: 2 + 4 + 8 = 14 < 30.", "1 dan 4 gacha: 14 + 16 = 30 ≥ 30.", "L = 4."], "hard"),
     q_range("«+» va «−» belgilaridan uzunligi 2 dan 4 gacha bo‘lgan nechta kod tuzish mumkin?", 2, 2, 4, "easy")])

# ================= 1.2.3.09 — xatolarni aniqlovchi kodlar =================


def parity(s):
    return str(s.count("1") % 2)


def q_bad(words, d="medium"):
    shown = ", ".join(words)
    bad = [w for w in words if w.count("1") % 2]
    assert len(bad) == 1
    return S(f"Har bayt juftlik biti bilan uzatiladi (1 lar soni juft bo‘lishi kerak). Qabul qilingan baytlar: {shown}. Ulardan qaysi birida xato bor?",
             bad + [w for w in words if w not in bad], 0,
             ["Har baytda 1 lar sonini sanaymiz: " + ", ".join(f"{w} — {w.count('1')}" for w in words) + ".", f"Toq — {bad[0]}."], d)


t09 = tur("Juftlik biti va XOR", "bilim", [
    T("Eslab qolish kerak bo‘lganlar",
      "Juftlik biti — kod oxiriga qo‘shiladigan bit: 1 lar soni juft bo‘lsin deb tanlanadi (1011001 da to‘rtta 1 → juftlik biti 0). "
      "Qabul qilinganda 1 lar soni toq chiqsa — xato bor; bu usul bitta (toq sondagi) xatoni aniqlaydi, lekin tuzatmaydi. Tuzatish "
      "uchun qo‘shimcha bitlar kerak (Xemming kodi yoki har bitni 3 marta takrorlash — ko‘pchilik ovoz). XOR (istisno yoki) — "
      "bitlar har xil bo‘lsa 1: juftlik biti barcha bitlarning XOR i."),
    Q("1011001 ga juftlik biti qo‘shiladi (1 lar soni juft). U qanday?", ["0", "1", "2", "4"], 0, "To‘g‘ri: to‘rtta 1 — juft, qo‘shimcha bit 0."),
], [M("Sanash", ["1 lar sonini sanang.", "Juft bo‘lsa — juftlik biti 0, toq bo‘lsa — 1.", "Takrorlash kodida — har uchlikdagi ko‘pchilik."])],
    [O("1101 kodiga juftlik biti qo‘shiladi (1 lar soni juft bo‘lsin). Juftlik biti nechaga teng?", parity("1101"), ["1101 da uchta 1 — toq.", "Juftlik biti 1."], "easy"),
     q_bad(["11000011", "10101010", "01110011", "00111100"]), q_bad(["10010110", "11111111", "00000111", "01011010"]),
     O("Har bit 3 marta takrorlab uzatildi. Qabul qilindi: 110 001 111. Asl kod qanday (ko‘pchilik ovoz)?", "101",
       ["110 → 1, 001 → 0, 111 → 1.", "Asl kod: 101."], "medium", hint="Bitlarni kiriting"),
     O("0110 XOR 1100 natijasini yozing.", "1010", ["Bitlar har xil bo‘lsa 1: 0⊕1 = 1, 1⊕1 = 0, 1⊕0 = 1, 0⊕0 = 0.", "Natija: 1010."], "medium", hint="Bitlarni kiriting"),
     S("Juftlik biti qanday xatolarni aniqlaydi?", ["toq sondagi bitlar o‘zgarganini", "istalgan xatoni", "faqat ikki bitli xatoni", "xatoni aniqlab, tuzatadi"], 0,
       ["Bitta bit o‘zgarsa 1 lar soni toq bo‘ladi — aniqlanadi.", "Ikki bit o‘zgarsa juftlik saqlanadi — sezilmaydi."], "medium"),
     S("Xatoni tuzatuvchi kodda qo‘shimcha bitlar nima uchun kerak?", ["xato qaysi bitda ekanini aniqlash uchun", "xabarni qisqartirish uchun",
                                                                     "shifrlash uchun", "tezlikni oshirish uchun"], 0,
       ["Faqat aniqlash uchun 1 bit yetadi.", "Tuzatish uchun xato o‘rnini topish kerak — bitlar ko‘proq (Xemming kodi)."], "easy")])


# ================= qo'shimcha savollar (dars testi, takrorlash va mavzu testi uchun zaxira) =================
t02["savollar"] += [q_decode(C3, "ACE"), q_len(C2, "ABACAD")]
t03["savollar"] += [q_fano_add({"A": "01", "B": "10", "C": "000"}, "D", ["001", "0", "100", "011"], "medium"),
                    q_fano_set(lead="Beshta harf uchun kodlar tanlanmoqda. ", sets=[["0", "100", "101", "110", "111"], ["0", "10", "100", "11", "111"],
                                                                                     ["1", "01", "001", "0001", "000"], ["00", "01", "0", "11", "10"]])]
t04["savollar"] += [q_short({"A": "00", "B": "01", "C": "11"}, "D", "easy"), q_short({"A": "0", "B": "11"}, "CD", "medium")]
t05["savollar"] += [q_word_bits("INFORMATIKA"), q_letter_code("PROGRAMMA", "R")]
t06["savollar"] += [q_pow("4 xil nukleotiddan (A, C, G, T) 5 uzunlikdagi nechta zanjir tuzish mumkin?", 4, 5, "medium"),
                    O("Kod 3 ta lotin harfi (26 ta) va 1 ta raqamdan (0–9) iborat. Nechta turli kod bor?", 26 ** 3 * 10,
                      ["Harflar: 26³ = 17 576.", "Raqam: 10.", f"17 576 · 10 = {26 ** 3 * 10}."], "medium")]
t07["savollar"] += [O("A, B, C, D harflaridan harflari takrorlanmaydigan 4 harfli nechta so‘z tuzish mumkin?", 24, ["4 · 3 · 2 · 1 = 24."], "easy"),
                    O("0, 1, 2, 3 raqamlaridan raqamlari takrorlanmaydigan nechta uch xonali son tuzish mumkin?",
                      count("0123", 3, lambda w: w[0] != "0", repeat=False),
                      ["Birinchi raqam 0 bo‘lmaydi: 3 tanlov.", "Keyin 3 va 2 tanlov.", "3 · 3 · 2 = 18."], "medium")]
t08["savollar"] += [q_range("3 xil signaldan uzunligi 2 dan 4 gacha bo‘lgan nechta ketma-ketlik tuzish mumkin?", 3, 2, 4),
                    q_range("Ikkilik kodlar uzunligi 1 dan 6 gacha. Ular jami nechta?", 2, 1, 6, "easy"),
                    O("Kamida 100 ta turli signal kerak; nuqta va tire ishlatiladi, uzunligi 1 dan L gacha. L ning eng kichik qiymati?", 6,
                      ["1–5: 62 < 100.", "1–6: 62 + 64 = 126 ≥ 100.", "L = 6."], "hard")]
t09["savollar"] += [O("10110 kodiga juftlik biti qo‘shiladi (1 lar soni juft bo‘lsin). Juftlik biti nechaga teng?", parity("10110"), ["10110 da uchta 1 — toq.", "Juftlik biti 1."], "easy"),
                    O("1011 XOR 0110 natijasini yozing.", "1101", ["1⊕0 = 1, 0⊕1 = 1, 1⊕1 = 0, 1⊕0 = 1.", "Natija: 1101."], "medium", hint="Bitlarni kiriting"),
                    O("Har bit 3 marta takrorlab uzatildi. Qabul qilindi: 011 100 110 000. Asl kod qanday?", "1010",
                      ["011 → 1, 100 → 0, 110 → 1, 000 → 0.", "Asl kod: 1010."], "medium", hint="Bitlarni kiriting")]

# ================= dars boshidagi attestatsiya savollari =================

ATT = {
    # 18221 (Attestatsiya 2022-10)
    "1.2.3.01": A("Attestatsiya, 2022-oktabr", 0, S("«Lenovo» so‘zi ASCII jadvali yordamida kodlangan. Uning ikkilik kodini aniqlang.",
                                                    [" ".join(b8(c) for c in "Lenovo"),
                                                     " ".join(b8(c) for c in "lenovo"),
                                                     " ".join(b8(c) for c in "LENOVO"),
                                                     " ".join(format(ord(c) + 1, "08b") for c in "Lenovo")], 0,
                                                    ["ASCII: L = 76, e = 101, n = 110, o = 111, v = 118, o = 111.",
                                                     "Katta «L» va kichik harflar bitta bit (32) bilan farqlanadi — kodni shunga qarab ajrating."], "hard")),
    # 18287 (Attestatsiya 2026)
    "1.2.3.02": A("Attestatsiya, 2026", 0, q_which(C1, ["00110101100", "01011010001", "01101011001", "01100100111"])),
    "1.2.3.03": A("Attestatsiyaga o‘xshash savol", 0, q_fano_set(lead="Xabarni ajratuvchisiz uzatish kerak. ", sets=[["01", "10", "11", "000"], ["0", "01", "11"], ["1", "10", "00"], ["00", "001", "1"]])),
    "1.2.3.04": A("Attestatsiyaga o‘xshash savol", 0, q_short({"A": "0", "B": "100", "C": "101"}, "D", "medium")),
    # 569 (Attestatsiya 2022)
    "1.2.3.05": A("Attestatsiya, 2022", 0, q_letter_code("INFORMATIKA", "T")),
    # 19518 shakli (Attestatsiya 2026-10) — 6 xonali kodlar (oraliqli varianti 1.2.3.08 da)
    "1.2.3.06": A("Attestatsiyaga o‘xshash savol", 0, q_pow("«+» va «−» belgilaridan foydalanib 6 xonali nechta kod yozish mumkin?", 2, 6)),
    # 18873 (Attestatsiya 2022)
    "1.2.3.07": A("Attestatsiya, 2022", 0, q_cond("1, 2, 3 raqamlari yordamida raqamlari takrorlanmaydigan nechta 2 xonali son tuzish mumkin?",
                                                  "123", 2, T7, ["Birinchi raqam: 3 tanlov, ikkinchisi: 2.", "3 · 2 = 6."], repeat=False, d="easy")),
    # 19518 (Attestatsiya 2026-10)
    "1.2.3.08": A("Attestatsiya, 2026-oktabr", 0, q_range("«+» va «−» belgilaridan foydalanib kamida 2 ta, ko‘pi bilan 6 ta xonali jami nechta kod yozish mumkin?", 2, 2, 6)),
    # 630 (Attestatsiya 2022)
    "1.2.3.09": A("Attestatsiya, 2022", 0, O("Qaysi bitli amal ikki bitdan faqat bittasi 1 ga teng bo‘lsa natijani 1 ga o‘rnatadi?", "XOR",
                                             ["AND — ikkalasi 1; OR — kamida bittasi 1; XOR — faqat bittasi 1.", "Javob: XOR."], "easy",
                                             hint="Amal nomini lotincha kiriting (masalan, AND)")),
}

if __name__ == "__main__":
    yoz("1.2.3", [("1.2.3.01", [t01]), ("1.2.3.02", [t02]), ("1.2.3.03", [t03]), ("1.2.3.04", [t04]), ("1.2.3.05", [t05]),
                  ("1.2.3.06", [t06]), ("1.2.3.07", [t07]), ("1.2.3.08", [t08]), ("1.2.3.09", [t09])], ATT)

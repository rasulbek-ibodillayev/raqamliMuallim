"""1.2.2 «Axborot hajmi» dars oqimi: app/content/oqim/1.2.2.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 32 savol — rastr tasvir 11, uzatish 4, teskari matn 4, RGB/HEX 4,
tovush 3). 1.1 dan ko'chgan I = K·i va uzatish tezligi shu yerda. Manbadagi kalit xatolari: 530 (namlik, 80 o'lchov) —
to'g'risi 70 bayt (manbada 10); 643 (5 sahifa, 28 800 bit/s) — to'g'risi 5 s (manbada 8 s).
Ishga tushirish: .venv/Scripts/python scripts/oqim_1_2_2.py
"""
import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, T, TB, num, tur, yoz  # noqa: E402

UNIT = {"bit": 1, "bayt": 8, "Kbayt": 8 * 1024, "Mbayt": 8 * 1024 ** 2, "Gbayt": 8 * 1024 ** 3}


def bits_of(n):
    """N ta holat uchun minimal bit: 2^(i−1) < N ≤ 2^i."""
    return (n - 1).bit_length()


def conv(bits, unit):
    v = F(bits, UNIT[unit])
    assert v.denominator in (1, 2, 4), (bits, unit)
    return num(float(v)) if v.denominator != 1 else str(v.numerator)


def chain(bits, unit):
    """bitdan kerakli birlikka o'tkazish qadami."""
    if unit == "bit":
        return f"Javob: {bits} bit."
    b = F(bits, 8)
    s = f"{bits} bit : 8 = {num(float(b)) if b.denominator != 1 else b.numerator} bayt"
    if unit in ("Kbayt", "Mbayt"):
        s += f" : 1024 = {conv(bits, 'Kbayt')} Kbayt"
    if unit == "Mbayt":
        s += f" : 1024 = {conv(bits, 'Mbayt')} Mbayt"
    return s + "."


# ================= 1.2.2.01 — alifbo quvvati, birliklar =================

def q_weight(n, d="easy"):
    i = bits_of(n)
    return O(f"{n} ta belgidan iborat alifboning bitta belgisi eng kamida necha bit bilan kodlanadi?", i,
             [f"N = 2^i: 2^{i - 1} = {2 ** (i - 1)} < {n} ≤ 2^{i} = {2 ** i}." if 2 ** i != n else f"{n} = 2^{i}.", f"i = {i} bit."], d)


def q_power(i):
    return O(f"Alifbo belgisi {i} bit bilan kodlanadi. Alifboda ko‘pi bilan nechta belgi bo‘lishi mumkin?", 2 ** i,
             ["N = 2^i.", f"N = 2^{i} = {2 ** i}."], "easy")


t01a = tur("Alifbo quvvati va belgi vazni: N = 2^i", "hisob", [
    T("Bitta formula",
      "Alifbo quvvati N — undagi belgilar soni; belgi vazni i — bitta belgini kodlash uchun kerakli bitlar soni. Ular N = 2^i "
      "bilan bog‘langan. N ikkining darajasi bo‘lmasa, i — N dan kichik bo‘lmagan eng yaqin darajaning ko‘rsatkichi: 33 belgi uchun "
      "2⁵ = 32 yetmaydi, shuning uchun i = 6. Testda tez yo‘l: 2, 4, 8, 16, 32, 64, 128, 256 qatorini yod biling — N qaysi "
      "oraliqqa tushsa, o‘ng chegarasining darajasi javob."),
    TB("Yodda tuting", ["i (bit)", "1", "2", "3", "4", "5", "6", "7", "8"], [["N = 2^i", "2", "4", "8", "16", "32", "64", "128", "256"]]),
    Q("33 belgili alifboda belgi vazni necha bit?", ["6", "5", "33", "7"], 0, "To‘g‘ri: 32 < 33 ≤ 64 = 2⁶."),
], [M("Darajani topish", ["N ni ikkining darajalari qatoriga qo‘ying.", "N dan kichik bo‘lmagan eng yaqin 2^i ni toping.", "Javob — i."])],
    [q_weight(32), q_weight(26), q_weight(64), q_weight(100, "medium"), q_weight(10), q_weight(256), q_weight(33, "medium"),
     q_power(4), q_power(7),
     S("Alifbo quvvati 2 marta oshsa, belgi vazni qanday o‘zgaradi?", ["1 bitga ortadi", "2 marta ortadi", "o‘zgarmaydi", "1 bitga kamayadi"], 0,
       ["N = 2^i: N ni 2 ga ko‘paytirish — darajani 1 ga oshirish.", "Javob: 1 bitga ortadi."])])


def q_unit(x, a, b, d="easy"):
    bits = F(x) * UNIT[a]
    ans = bits / UNIT[b]
    assert ans.denominator == 1, (x, a, b)
    xs = num(float(x)) if isinstance(x, float) else str(x)
    big = UNIT[a] > UNIT[b]
    st = [f"{'Katta birlikdan kichigiga — ko‘paytiramiz' if big else 'Kichik birlikdan kattasiga — bo‘lamiz'} "
          f"(1 bayt = 8 bit, 1 Kbayt = 1024 bayt, 1 Mbayt = 1024 Kbayt).",
          f"{xs} {a} = {ans.numerator} {b}."]
    return O(f"{xs} {a} necha {b} bo‘ladi?", ans.numerator, st, d)


t01b = tur("Axborot birliklarini o‘tkazish", "hisob", [
    T("Zinapoya",
      "1 bayt = 8 bit, 1 Kbayt = 1024 bayt, 1 Mbayt = 1024 Kbayt, 1 Gbayt = 1024 Mbayt. Katta birlikdan kichigiga o‘tishda "
      "ko‘paytiriladi, aksincha bo‘linadi. 1024 = 2¹⁰ — shuning uchun hisobni ikkining darajalarida yuritish qulay: "
      "1 Kbayt = 2¹³ bit, 1 Mbayt = 2²³ bit. Testda tez yo‘l: javob variantlari 1000 va 1024 bilan farq qilsa, attestatsiyada "
      "1 Kbayt = 1024 bayt deb olinadi."),
    Q("16 384 bit necha Kbayt?", ["2", "16", "2048", "1"], 0, "To‘g‘ri: 16 384 : 8 = 2048 bayt, 2048 : 1024 = 2 Kbayt."),
], [M("Ikkining darajalari bilan", ["Sonni 2 ning darajasi ko‘rinishida yozing (8 = 2³, 1024 = 2¹⁰).", "Birliklar orasidagi darajalarni qo‘shing yoki ayiring.",
                                    "Natijani hisoblang."])],
    [q_unit(3, "Kbayt", "bit"), q_unit(2, "Mbayt", "Kbayt"), q_unit(16384, "bit", "Kbayt"), q_unit(0.5, "Kbayt", "bayt"),
     q_unit(1.5, "Mbayt", "Kbayt"), q_unit(40960, "bit", "Kbayt", "medium"), q_unit(4096, "bayt", "bit"), q_unit(2 ** 20, "bayt", "Mbayt", "medium"),
     S("Qaysi biri eng katta?", ["1 Kbayt", "1000 bayt", "8000 bit", "1024 bit"], 0,
       ["Baytga keltiramiz: 1 Kbayt = 1024 bayt, 8000 bit = 1000 bayt, 1024 bit = 128 bayt.", "Eng kattasi — 1 Kbayt."])])

# ================= 1.2.2.02 — matn hajmi =================


def q_book(p, l, c, code, unit, d="medium"):
    """code: bit soni (int) yoki ('N', alifbo quvvati)."""
    k = p * l * c
    i = bits_of(code[1]) if isinstance(code, tuple) else code
    cd = f"matn {code[1]} belgili alifboda yozilgan" if isinstance(code, tuple) else (
        "har belgi 1 bayt bilan kodlangan" if code == 8 else f"har belgi {code} bit bilan kodlangan")
    bits = k * i
    st = [f"Belgilar soni: K = {p} · {l} · {c} = {k}.",
          (f"Belgi vazni: {code[1]} ≤ 2^{i} → i = {i} bit." if isinstance(code, tuple) else f"Belgi vazni: i = {i} bit."),
          f"I = K · i = {k} · {i} = {bits} bit.", chain(bits, unit)]
    return O(f"Matn {p} sahifadan iborat, har sahifada {l} qator, har qatorda {c} ta belgi; {cd}. Matn hajmi necha {unit}?",
             conv(bits, unit), st, d)


def q_msg(text, i, unit="bit", d="easy", name=None):
    k = len(text)
    bits = k * i
    return O(f"«{text}» matni {name or f'{i} bitli kodlashda'} yozilgan (bo‘shliq va tinish belgilari ham belgi). Uning hajmi necha {unit}?",
             conv(bits, unit), [f"Belgilarni sanaymiz (bo‘shliq ham): K = {k}.", f"I = {k} · {i} = {bits} bit.", chain(bits, unit)], d)


t02 = tur("Matn hajmi: I = K · i", "hisob", [
    T("Belgilarni sanang, vaznga ko‘paytiring",
      "Matnning axborot hajmi I = K · i: K — belgilar soni (bo‘shliq va tinish belgilari ham), i — bitta belgi vazni. Kitobda "
      "K = sahifalar · qatorlar · qatordagi belgilar. Odatda: «1 bayt bilan kodlangan» (ASCII, KOI-8) — i = 8 bit; Unicode — "
      "i = 16 bit; «N belgili alifbo» — i ni N = 2^i dan toping. Testda tez yo‘l: sonlarni ikkining darajalariga ajrating "
      "(64 = 2⁶, 1024 = 2¹⁰) — Kbaytga o‘tkazishda darajalar qisqaradi."),
    Q("Unicode (16 bit) da yozilgan 100 belgili matn necha bayt?", ["200", "100", "1600", "800"], 0, "To‘g‘ri: 100 · 16 = 1600 bit = 200 bayt."),
], [M("Uch qadam", ["K ni toping (sahifa · qator · belgi).", "i ni aniqlang (1 bayt, Unicode yoki N = 2^i).", "I = K · i ni kerakli birlikka o‘tkazing."])],
    [q_book(400, 34, 60, 8, "bayt"), q_book(64, 40, 64, 8, "Kbayt"), q_book(10, 32, 64, 16, "Kbayt"), q_book(2, 40, 64, ("N", 32), "bayt"),
     q_book(16, 64, 32, ("N", 256), "Kbayt", "easy"), q_book(5, 30, 64, ("N", 64), "bayt", "hard"),
     q_msg("Informatika", 16, "bit", name="Unicode (16 bit) kodlashda"), q_msg("Men attestatsiyaga tayyorman!", 8, "bit", name="KOI-8 (8 bit) kodlashda"),
     O("Xabar 64 belgili alifboda yozilgan va 150 belgidan iborat. Xabar hajmi necha bit?", 900, ["64 = 2⁶ → i = 6 bit.", "I = 150 · 6 = 900 bit."], "easy"),
     S("Matn 8 bitli kodlashdan 16 bitli Unicode ga o‘tkazildi. Hajmi qanday o‘zgaradi?", ["2 marta ortadi", "2 marta kamayadi", "8 bitga ortadi", "o‘zgarmaydi"], 0,
       ["Belgilar soni o‘zgarmaydi, belgi vazni 8 dan 16 bitga — 2 marta.", "Hajm ham 2 marta ortadi."])])

# ================= 1.2.2.03 — teskari masalalar =================


def q_count(n, size, unit, d="medium"):
    i = bits_of(n)
    bits = F(size) * UNIT[unit]
    k = bits / i
    assert k.denominator == 1
    return O(f"{n} belgili alifboda yozilgan xabar hajmi {num(size)} {unit}. Xabarda nechta belgi bor?", k.numerator,
             [f"Belgi vazni: {n} ≤ 2^{i} → i = {i} bit.", f"Hajm bitda: {num(size)} {unit} = {bits.numerator} bit.",
              f"K = I : i = {bits.numerator} : {i} = {k.numerator}."], d)


def q_alphabet(k, size, unit, d="medium"):
    bits = F(size) * UNIT[unit]
    i = bits / k
    assert i.denominator == 1
    return O(f"{k} ta belgidan iborat xabar hajmi {num(size)} {unit}. Xabar yozilgan alifbo ko‘pi bilan nechta belgidan iborat?", 2 ** i.numerator,
             [f"Hajm bitda: {num(size)} {unit} = {bits.numerator} bit.", f"i = I : K = {bits.numerator} : {k} = {i.numerator} bit.",
              f"N = 2^{i.numerator} = {2 ** i.numerator}."], d)


t03 = tur("Teskari masala: belgilar soni yoki alifbo quvvati", "hisob", [
    T("Formulani teskari o‘qing",
      "I = K · i dan: belgilar soni K = I : i, belgi vazni i = I : K, alifbo quvvati N = 2^i. Avval hajmni bitga o‘tkazing "
      "(1 Kbayt = 8192 bit), keyin bo‘ling. «Vaqt» so‘ralsa: t = hajm : tezlik (birliklar bir xil bo‘lsin). Testda tez yo‘l: "
      "variantlarni tekshiring — to‘g‘ri javobni i ga ko‘paytirsangiz berilgan hajm chiqadi; ikkining darajasiga yaqin, lekin "
      "teng bo‘lmagan variant (4056 kabi) odatda tuzoq."),
    Q("1 Kbayt matnda 256 belgili alifbodan nechta belgi bor?", ["1024", "256", "8192", "128"], 0, "To‘g‘ri: i = 8 bit = 1 bayt, 1024 bayt — 1024 belgi."),
], [M("Bitga keltirib bo‘lish", ["Hajmni bitga o‘tkazing.", "Ma’lum kattalikka bo‘ling (i yoki K).", "Alifbo so‘ralsa — N = 2^i."])],
    [q_count(64, 1.5, "Kbayt"), q_alphabet(2048, 1.25, "Kbayt"), q_alphabet(262144, 0.25, "Mbayt", "hard"), q_count(16, 3, "Kbayt"),
     O("Unicode (16 bit) da yozilgan 2 Kbayt matnda nechta belgi bor?", 1024, ["2 Kbayt = 2048 bayt.", "Bir belgi 2 bayt: 2048 : 2 = 1024."], "easy"),
     O("Kitob 160 bet, har betda 48 qator, har qatorda 64 belgi (1 belgi — 1 bayt). O‘quvchi daqiqasiga 384 bayt o‘qisa, kitobni necha daqiqada o‘qib tugatadi?",
       160 * 48 * 64 // 384, [f"Hajm: 160 · 48 · 64 = {160 * 48 * 64} bayt.", f"Vaqt: {160 * 48 * 64} : 384 = {160 * 48 * 64 // 384} daqiqa."], "medium"),
     O("Xabar 8 bitli koddan 16 bitli Unicode ga o‘tkazilganda hajmi 480 bitga ortdi. Xabarda nechta belgi bor?", 60,
       ["Har belgi 16 − 8 = 8 bitga og‘irlashdi.", "K = 480 : 8 = 60."], "medium"),
     O("Bir sahifada 40 qator, har qatorda 64 belgi (1 belgi — 1 bayt). 1 Mbayt xotiraga nechta to‘liq sahifa sig‘adi?", 2 ** 20 // 2560,
       ["Bir sahifa: 40 · 64 = 2560 bayt.", f"1 Mbayt = 1 048 576 bayt; 1 048 576 : 2560 = 409,6.", "To‘liq sahifalar — 409."], "hard"),
     O("Maxfiy so‘z har belgi yarim baytda (4 bitda) kodlangan: 100110111000101110011100. So‘zda nechta juft bir xil belgi bor?", 2,
       ["4 bitdan ajratamiz: 1001 1011 1000 1011 1001 1100.", "1001 — 2 marta, 1011 — 2 marta, qolganlari bittadan.", "Juftlar: 2."], "medium")])

# ================= 1.2.2.04 — grafik axborotni kodlash =================

t04 = tur("Rang chuqurligi va palitra", "bilim", [
    T("Eslab qolish kerak bo‘lganlar",
      "Rastr tasvir — piksellar (nuqtalar) to‘plami; har piksel rangi ikkilik kod bilan yoziladi. Rang chuqurligi i — bitta "
      "piksel uchun bitlar soni; palitradagi ranglar soni N = 2^i (oq-qora — 1 bit, 256 rang — 8 bit, True Color — 24 bit). "
      "Vektor tasvir esa figuralar formulasi bilan saqlanadi — kattalashtirganda sifati buzilmaydi. Testda: «necha rang» so‘ralsa "
      "2^i, «necha bit» so‘ralsa ranglar sonidan katta yoki teng eng yaqin 2 ning darajasi."),
    Q("Tasvirda 5 xil rang bor. Rang chuqurligi eng kamida necha bit?", ["3", "5", "2", "8"], 0, "To‘g‘ri: 4 < 5 ≤ 8 = 2³."),
], [M("Ranglardan bitga", ["Ranglarni sanang (N).", "N ≤ 2^i bo‘ladigan eng kichik i ni toping.", "Rastr — piksel, vektor — formula."])],
    [O("256 rangli palitra uchun rang chuqurligi necha bit?", 8, ["256 = 2⁸.", "i = 8."], "easy"),
     O("Rang chuqurligi 24 bit. Palitrada nechta rang bor?", 2 ** 24, ["N = 2²⁴.", f"N = {2 ** 24}."], "medium"),
     O("Oq-qora (2 rangli) tasvirda bitta piksel necha bit egallaydi?", 1, ["2 = 2¹.", "i = 1 bit."], "easy"),
     O("Rang chuqurligi 4 bitdan 8 bitga oshirildi. Ranglar soni necha marta ortdi?", 16, ["2⁴ = 16 rang edi, 2⁸ = 256 bo‘ldi.", "256 : 16 = 16 marta."], "medium"),
     O("Tasvirda 12 xil rang ishlatilgan. Rang chuqurligi eng kamida necha bit?", 4, ["8 < 12 ≤ 16 = 2⁴.", "i = 4."], "easy"),
     S("Rastr tasvir nimadan iborat?", ["piksellar (nuqtalar) to‘plamidan", "geometrik figuralar formulalaridan", "matn belgilaridan", "tovush to‘lqinlaridan"], 0,
       ["Rastr — nuqtalar to‘ri, har nuqta o‘z rangiga ega.", "Formula bilan saqlanadigani — vektor tasvir."], "easy"),
     S("Kattalashtirilganda sifati yo‘qolmaydigan tasvir turi qaysi?", ["vektor tasvir", "rastr tasvir", "skaner qilingan rasm", "fotosurat (JPEG)"], 0,
       ["Vektor tasvir formula bilan chiziladi — istalgan o‘lchamda qayta hisoblanadi.", "Rastr kattalashtirilsa piksellar ko‘rinib qoladi."], "easy"),
     S("Qaysi qatordagi fayl formatlarining hammasi rastr tasvirga tegishli?", ["BMP, PNG, JPEG", "SVG, CDR, AI", "BMP, SVG, PNG", "CDR, JPEG, AI"], 0,
       ["BMP, PNG, JPEG, GIF — rastr.", "SVG, CDR, AI — vektor formatlar."], "medium")])

# ================= 1.2.2.05 — rastr tasvir hajmi =================


def q_raster(wd, ht, colors=None, bits=None, unit="Kbayt", d="medium"):
    i = bits if bits else bits_of(colors)
    v = wd * ht * i
    cd = f"har piksel {bits} bit bilan kodlanadi" if bits else f"palitrada {colors} xil rang"
    return O(f"Tasvir o‘lchami {wd} × {ht} piksel, {cd}. Siqilmagan tasvir hajmi necha {unit}?", conv(v, unit),
             [f"Piksellar: {wd} · {ht} = {wd * ht}.", (f"Rang chuqurligi: {colors} ≤ 2^{i} → i = {i} bit." if colors else f"i = {i} bit."),
              f"V = {wd * ht} · {i} = {v} bit.", chain(v, unit)], d)


t05a = tur("Tasvir hajmi: V = eni · bo‘yi · i", "hisob", [
    T("Piksellar soni × rang chuqurligi",
      "Siqilmagan rastr tasvir hajmi V = eni · bo‘yi · i: eni va bo‘yi — piksellarda, i — rang chuqurligi (N rang bo‘lsa "
      "N = 2^i dan). Natija bitda chiqadi: 8 ga bo‘lib baytga, yana 1024 ga bo‘lib Kbaytga o‘tkazing. Testda tez yo‘l: "
      "o‘lchamlarni 2 ning darajalariga yoyib hisoblang: 256 · 128 · 4 bit = 2⁸ · 2⁷ · 2² = 2¹⁷ bit = 2¹⁴ bayt = 16 Kbayt."),
    Q("128 × 128 piksel, 2 rangli tasvir necha Kbayt?", ["2", "16", "4", "32"], 0, "To‘g‘ri: 2⁷ · 2⁷ · 1 = 2¹⁴ bit = 2¹¹ bayt = 2 Kbayt."),
], [M("Darajalar bilan", ["Eni, bo‘yi va i ni 2 ning darajasiga keltiring.", "Darajalarni qo‘shing — hajm bitda.", "−3 (bayt), yana −10 (Kbayt)."]),
    M("To‘g‘ridan hisoblash", ["Piksellar sonini toping.", "i ga ko‘paytiring.", "8 ga, keyin 1024 ga bo‘ling."])],
    [q_raster(640, 480, 16), q_raster(512, 640, 8), q_raster(1024, 768, 256), q_raster(800, 600, bits=24, unit="bayt"),
     q_raster(128, 128, 2, unit="Kbayt", d="easy"), q_raster(64, 64, 65536), q_raster(256, 256, 256, d="easy"),
     S("360 × 480 o‘lchamli tasvir 65536 xil rang bilan ifodalangan. Uning hajmi 506 Kbayt degan da’vo to‘g‘rimi?",
       ["Yo‘q, 337,5 Kbayt", "Ha, 506 Kbayt", "Yo‘q, 675 Kbayt", "Yo‘q, 253 Kbayt"], 0,
       ["65536 = 2¹⁶ → i = 16 bit = 2 bayt.", "360 · 480 · 2 = 345 600 bayt = 337,5 Kbayt.", "Da’vo noto‘g‘ri."], "hard")])


def q_scan(wcm, hcm, dpi, colors=None, byt=None, inch=2.5, d="hard"):
    wi, hi = F(str(wcm)) / F(str(inch)), F(str(hcm)) / F(str(inch))
    pw, ph = wi * dpi, hi * dpi
    assert pw.denominator == 1 and ph.denominator == 1
    i = byt * 8 if byt else bits_of(colors)
    v = pw * ph * i
    assert v % 8 == 0
    cd = f"bitta nuqta {byt} bayt bilan kodlanadi" if byt else f"tasvirda {colors} xil rang"
    return O(f"O‘lchami {num(wcm)} × {num(hcm)} sm bo‘lgan tasvir {dpi} dpi aniqlikda skanerlandi (1 dyuym = {num(inch)} sm), {cd}. "
             "Hosil bo‘lgan fayl hajmi necha bayt?", (v // 8).numerator,
             [f"Dyuymda: {num(wcm)} : {num(inch)} = {num(float(wi))}, {num(hcm)} : {num(inch)} = {num(float(hi))}.",
              f"Piksellar: {num(float(wi))} · {dpi} = {pw.numerator}, {num(float(hi))} · {dpi} = {ph.numerator}.",
              f"i = {i} bit; V = {pw.numerator} · {ph.numerator} · {i} = {v.numerator} bit = {(v // 8).numerator} bayt."], d)


def q_scan_in(wi, hi, dpi, colors=None, bits=None, d="medium"):
    i = bits or bits_of(colors)
    v = wi * dpi * hi * dpi * i
    assert v % 8 == 0
    cd = f"har nuqta {bits} bit" if bits else f"{colors} xil rang"
    return O(f"{wi} × {hi} dyuymli rasm {dpi} dpi aniqlikda skanerlandi, {cd}. Fayl hajmi necha bayt?", v // 8,
             [f"Piksellar: {wi * dpi} × {hi * dpi} = {wi * dpi * hi * dpi}.", f"i = {i} bit.", f"V = {v} bit = {v // 8} bayt."], d)


t05b = tur("Skanerlash: santimetr va dpi dan hajmga", "hisob", [
    T("Avval piksellarni toping",
      "dpi (dots per inch) — bir dyuymdagi nuqtalar soni. Santimetrda berilgan o‘lchamni dyuymga o‘tkazing (masalada aytilgan "
      "nisbat bilan: 1 dyuym = 2,5 sm yoki 2,54 sm), dpi ga ko‘paytiring — eni va bo‘yidagi piksellar chiqadi. Keyin oddiy "
      "formula: V = eni · bo‘yi · i. Testda tez yo‘l: sm : 2,5 · dpi ni bir harakatda hisoblang (10 sm, 150 dpi → 4 · 150 = 600)."),
    Q("5 sm, 1 dyuym = 2,5 sm, 300 dpi — necha piksel?", ["600", "1500", "750", "120"], 0, "To‘g‘ri: 5 : 2,5 = 2 dyuym, 2 · 300 = 600."),
], [M("Uch qadam", ["sm → dyuym (masaladagi nisbat bilan).", "dyuym · dpi = piksellar.", "V = eni · bo‘yi · i, kerakli birlikka."])],
    [q_scan(10, 15, 150, colors=8), q_scan(25, 30, 300, byt=3), q_scan_in(2, 3, 600, bits=24), q_scan_in(4, 5, 100, colors=256, d="easy"),
     q_scan(10, 10, 200, colors=2), q_scan_in(3, 4, 300, colors=16),
     S("dpi nimani bildiradi?", ["bir dyuymdagi nuqtalar soni", "bir piksel uchun bitlar soni", "ranglar soni", "bir sekunddagi kadrlar soni"], 0,
       ["dpi — dots per inch: dyuymdagi nuqtalar.", "Bitlar soni — rang chuqurligi."], "easy")])


def q_max_colors(wd, ht, size, unit, d="hard"):
    bits = F(size) * UNIT[unit]
    i = bits // (wd * ht)
    return O(f"{wd} × {ht} o‘lchamli tasvir hajmi {num(size)} {unit} dan oshmaydi. Tasvirda ko‘pi bilan nechta rang ishlatish mumkin?", 2 ** i,
             [f"Hajm bitda: {num(size)} {unit} = {bits.numerator} bit.", f"Bir piksel: {bits.numerator} : {wd * ht} = {num(float(bits / (wd * ht)))} → i = {i} bit (butun qismi).",
              f"N = 2^{i} = {2 ** i}."], d)


t05c = tur("Teskari masala: ranglar soni yoki o‘lcham", "hisob", [
    T("Hajmdan rang chuqurligiga",
      "Hajm va o‘lcham berilsa: i = V : (eni · bo‘yi), ranglar soni N = 2^i. i kasr chiqsa, butun qismini oling (hajmdan "
      "oshmasligi kerak). Nisbat masalalarida formula kerak emas: hajm i ga to‘g‘ri proporsional — 16 rang (4 bit) dan 256 "
      "rang (8 bit) ga o‘tilsa hajm 2 marta ortadi. Testda tez yo‘l: hamma narsani 2 ning darajasida yozing va ayiring."),
    Q("256 × 256 tasvir hajmi 32 Kbayt. Necha rang?", ["16", "4", "32", "256"], 0, "To‘g‘ri: 2¹⁸ bit : 2¹⁶ piksel = 4 bit → 16 rang."),
], [M("Darajalar ayirmasi", ["Hajmni bitda 2^a ko‘rinishida yozing.", "Piksellar sonini 2^b ko‘rinishida yozing.", "i = a − b, N = 2^i."]),
    M("Nisbat", ["Hajm rang chuqurligiga proporsional.", "Yangi i : eski i — hajm necha marta o‘zgargani."])],
    [q_max_colors(1024, 600, 120, "Kbayt"), q_max_colors(640, 480, 300, "Kbayt", "medium"), q_max_colors(256, 256, 32, "Kbayt", "medium"),
     q_max_colors(64, 64, 3, "Kbayt"),
     O("512 × 512 tasvir palitrasi 16 rangdan 256 rangga o‘zgartirildi. Hajm necha marta ortadi?", 2, ["16 rang — 4 bit, 256 rang — 8 bit.", "8 : 4 = 2 marta."], "medium"),
     O("65536 rangli tasvir 16 rangli qilib saqlandi, hajmi 30 Kbayt ga kamaydi. Dastlabki hajm necha Kbayt edi?", 40,
       ["16 bit → 4 bit: hajmning 12/16 = 3/4 qismi ketdi.", "3/4 · V = 30 → V = 40 Kbayt."], "hard"),
     O("Har piksel 2 bayt, tasvir hajmi 128 Kbayt, eni 256 piksel. Bo‘yi necha piksel?", 256,
       ["Piksellar: 128 · 1024 : 2 = 65 536.", "Bo‘yi: 65 536 : 256 = 256."], "medium")])

# ================= 1.2.2.06 — RGB va HEX =================


def q_green(px, size_b, r, b, d="hard"):
    per = size_b * 8 // px
    return O(f"Piksel rangi uchta tashkil etuvchidan iborat: qizil, yashil, ko‘k. Qizilga {r} bit, ko‘kka {b} bit ajratilgan. "
             f"{px} pikselli tasvir {size_b} bayt egallasa, yashilga necha bit ajratilgan?", per - r - b,
             [f"Bir piksel: {size_b} · 8 : {px} = {per} bit.", f"Yashil: {per} − {r} − {b} = {per - r - b}."], d)


t06a = tur("Rang tashkil etuvchilari: RGB bitlari", "hisob", [
    T("Piksel = qizil + yashil + ko‘k",
      "Monitor rangni uch tashkil etuvchidan yig‘adi: R (qizil), G (yashil), B (ko‘k). Bir piksel bitlari = R, G, B bitlari "
      "yig‘indisi; ranglar soni = 2^(bitlar yig‘indisi). Masalan, 5 + 6 + 5 = 16 bit (High Color) — 65 536 rang; 8 + 8 + 8 = 24 bit "
      "— 16 777 216 rang. Testda tez yo‘l: tasvir hajmini (bitda) piksellar soniga bo‘lib, bir pikseldagi bitni toping, "
      "ma’lum tashkil etuvchilarni ayiring."),
    Q("R, G, B ga 8 bitdan ajratilgan. Bir piksel necha bayt?", ["3", "8", "24", "1"], 0, "To‘g‘ri: 24 bit = 3 bayt."),
], [M("Pikseldan tashkil etuvchiga", ["Bir piksel bitlari = hajm (bit) : piksellar.", "Ma’lum tashkil etuvchilarni ayiring.", "Ranglar soni — 2^(jami bit)."])],
    [q_green(64, 128, 6, 5), q_green(16, 48, 8, 8, "medium"),
     O("R, G va B ga 8 bitdan ajratilgan. Nechta turli rang hosil qilish mumkin?", 2 ** 24, ["8 + 8 + 8 = 24 bit.", f"2²⁴ = {2 ** 24}."], "medium"),
     O("Qizilga 5, yashilga 6, ko‘kka 5 bit ajratilgan. Nechta rang hosil bo‘ladi?", 65536, ["5 + 6 + 5 = 16 bit.", "2¹⁶ = 65 536."], "easy"),
     O("Qizilga 3, yashilga 3, ko‘kka 2 bit ajratilgan. Nechta rang hosil bo‘ladi?", 256, ["3 + 3 + 2 = 8 bit.", "2⁸ = 256."], "easy"),
     O("16 × 16 pikselli tasvirda har tashkil etuvchiga 4 bit ajratilgan. Tasvir hajmi necha bayt?", 384,
       ["Bir piksel: 3 · 4 = 12 bit.", "256 · 12 = 3072 bit = 384 bayt."], "medium"),
     O("Yashil tashkil etuvchiga 6 bit ajratilgan. Yashilning nechta darajasi (tusi) bo‘ladi?", 64, ["2⁶ = 64."], "easy"),
     O("8 × 8 pikselli tasvir 96 bayt egallaydi; R, G, B ga teng bit ajratilgan. Har biriga necha bit?", 4,
       ["Bir piksel: 96 · 8 : 64 = 12 bit.", "12 : 3 = 4 bit."], "medium")])


def q_hex(code, right, wrong):
    return S(f"HTML da {code} kodi qaysi rangni bildiradi?", [x + " rang" for x in [right] + wrong], 0,
             [f"#RRGGBB: {code[1:3]} — qizil, {code[3:5]} — yashil, {code[5:7]} — ko‘k (00 — yo‘q, FF — to‘liq).", f"Javob: {right}."], "easy")


t06b = tur("HEX rang kodlari (#RRGGBB)", "bilim", [
    T("Uch juft 16 lik raqam",
      "Veb-sahifada rang #RRGGBB ko‘rinishida yoziladi: har juft — qizil, yashil, ko‘k tashkil etuvchining 00 dan FF gacha "
      "(0–255) qiymati. #000000 — hammasi o‘chgan, qora; #FFFFFF — hammasi to‘liq, oq; #FF0000 qizil, #00FF00 yashil, "
      "#0000FF ko‘k; qizil + yashil = sariq (#FFFF00); uchala teng (#808080) — kulrang. Testda: qaysi juftlik FF ekaniga qarang."),
    Q("#00FF00 qaysi rang?", ["yashil", "qizil", "ko‘k", "oq"], 0, "To‘g‘ri: o‘rtadagi juftlik — yashil — FF."),
], [M("Juftliklarni o‘qing", ["Kodni RR, GG, BB ga ajrating.", "FF — to‘liq, 00 — yo‘q.", "Aralashma: R + G = sariq, R + B = binafsha, G + B = moviy."])],
    [q_hex("#000000", "qora", ["oq", "sariq", "yashil"]), q_hex("#FFFFFF", "oq", ["qora", "kulrang", "ko‘k"]),
     q_hex("#FF0000", "qizil", ["yashil", "ko‘k", "sariq"]), q_hex("#0000FF", "ko‘k", ["qizil", "yashil", "qora"]),
     q_hex("#FFFF00", "sariq", ["qizil", "ko‘k", "oq"]), q_hex("#808080", "kulrang", ["qora", "oq", "qizil"]),
     O("#12AB34 rangida yashil tashkil etuvchining o‘nlik qiymati nechaga teng?", 0xAB, ["Yashil — o‘rtadagi juftlik: AB.", f"AB₁₆ = 10 · 16 + 11 = {0xAB}."], "medium"),
     O("#RRGGBB yozuvida bitta rang necha bit bilan kodlanadi?", 24, ["6 ta 16 lik raqam, har biri 4 bit.", "6 · 4 = 24 bit."], "medium")])

# ================= 1.2.2.07 — tovush =================


def q_audio(f, i, t, k=1, unit="Kbayt", d="medium", tt=None):
    bits = f * i * t * k
    ch = "stereo (2 kanal)" if k == 2 else "mono"
    return O(f"Tovush {f} Hz chastotada, {i} bitli kod bilan, {ch} yozildi; davomiyligi {tt or f'{t} s'}. Fayl hajmi necha {unit}?", conv(bits, unit),
             [f"V = f · i · t · k = {f} · {i} · {t} · {k} = {bits} bit.", chain(bits, unit)], d)


t07 = tur("Tovush fayli hajmi: V = f · i · t · k", "hisob", [
    T("To‘rt ko‘paytuvchi",
      "Raqamli tovush hajmi V = f · i · t · k: f — diskretlash chastotasi (Hz, sekundiga o‘lchovlar soni), i — bitta o‘lchov "
      "kodining uzunligi (bit), t — davomiyligi (sekundda!), k — kanallar soni (mono 1, stereo 2). Daqiqani 60 ga ko‘paytirishni "
      "unutmang. Testda tez yo‘l: hajm har ko‘paytuvchiga to‘g‘ri proporsional — chastota 2 marta, kod 1,5 marta oshsa, hajm "
      "3 marta oshadi."),
    Q("Mono yozuv stereoga o‘tkazilsa, hajm qanday o‘zgaradi?", ["2 marta ortadi", "o‘zgarmaydi", "2 marta kamayadi", "4 marta ortadi"], 0,
      "To‘g‘ri: k = 1 dan 2 ga — hajm 2 marta."),
], [M("Hisob", ["Vaqtni sekundga o‘tkazing.", "f · i · t · k ni ko‘paytiring — bit.", "8 ga, keyin 1024 ga bo‘ling."]),
    M("Nisbat", ["O‘zgargan ko‘paytuvchilarning nisbatlarini ko‘paytiring.", "Hajm shuncha marta o‘zgaradi."])],
    [q_audio(8000, 16, 60, unit="bayt", tt="1 daqiqa", d="easy"), q_audio(16000, 8, 120, 2, tt="2 daqiqa"), q_audio(32000, 16, 4),
     q_audio(44100, 24, 10, unit="bayt"),
     O("48000 Hz, 16 bitli mono yozuv hajmi 5625 Kbayt. Yozuv necha sekund davom etgan?", 5625 * 8192 // (48000 * 16),
       ["Hajm bitda: 5625 · 8192 = 46 080 000 bit.", "Bir sekund: 48 000 · 16 = 768 000 bit.", f"t = 46 080 000 : 768 000 = {5625 * 8192 // (48000 * 16)} s."], "hard"),
     O("Chastota 2 marta, kod uzunligi 1,5 marta oshirildi. Fayl hajmi necha marta ortadi?", 3, ["Hajm f va i ga proporsional.", "2 · 1,5 = 3 marta."], "medium"),
     S("Diskretlash chastotasi nimani bildiradi?", ["bir sekunddagi o‘lchovlar sonini", "bitta o‘lchov bitlari sonini", "kanallar sonini", "ovoz balandligini"], 0,
       ["Chastota (Hz) — sekundiga necha marta o‘lchanadi.", "Bitlar soni — kod uzunligi (chuqurlik)."], "easy"),
     O("Stereo yozuv 32000 Hz, 16 bit, 30 s. Hajmi necha Kbayt?", conv(32000 * 16 * 30 * 2, "Kbayt"),
       [f"V = 32 000 · 16 · 30 · 2 = {32000 * 16 * 30 * 2} bit.", chain(32000 * 16 * 30 * 2, "Kbayt")], "medium")])

# ================= 1.2.2.08 — video =================

t08 = tur("Video: kadr, bitreyt va hajm", "bilim", [
    T("Eslab qolish kerak bo‘lganlar",
      "Video — ketma-ket ko‘rsatiladigan kadrlar (alohida tasvirlar). Kadr chastotasi (fps) — sekundiga kadrlar soni (odatda 25). "
      "Siqilmagan video hajmi = bitta kadr hajmi · fps · vaqt (+ tovush). Bitreyt — ijroning bir sekundiga to‘g‘ri keladigan bitlar "
      "soni: hajm = bitreyt · vaqt. Pleylist — audio yoki videofayllardan tuzilgan ijro ro‘yxati. Testda: «bir sekundda bitlar» — "
      "bitreyt, «alohida tasvir» — kadr, «ro‘yxat» — pleylist."),
    Q("Bitreyt 4 Mbit/s, video 10 s. Hajmi necha Mbit?", ["40", "4", "5", "400"], 0, "To‘g‘ri: 4 · 10 = 40 Mbit (= 5 Mbayt)."),
], [M("Atama va formula", ["Ta’rifdagi kalit so‘zni toping (sekund, tasvir, ro‘yxat).", "Hajm = bitreyt · vaqt yoki kadr · fps · vaqt."])],
    [O("Kadr chastotasi 25 kadr/s. 8 sekundli videoda nechta kadr bor?", 200, ["25 · 8 = 200."], "easy"),
     O("Bitreyt 4 Mbit/s, video 10 s davom etadi. Video hajmi necha Mbayt?", 5, ["4 · 10 = 40 Mbit.", "40 : 8 = 5 Mbayt."], "medium"),
     O("Bitta kadr 300 Kbayt, 25 kadr/s, video 4 s (siqilmagan, tovushsiz). Hajmi necha Kbayt?", 30000, ["300 · 25 · 4 = 30 000 Kbayt."], "medium"),
     S("Bitreyt nima?", ["ijroning bir sekundiga to‘g‘ri keladigan bitlar soni", "bir sekunddagi kadrlar soni", "videoning umumiy hajmi", "ekran o‘lchami"], 0,
       ["Bit + rate — bitlar tezligi.", "Kadrlar soni — fps."], "easy"),
     S("Pleylist nima?", ["audio yoki videofayllardan tuzilgan ijro ro‘yxati", "videodagi alohida tasvir", "bir sekunddagi bitlar soni", "video formati"], 0,
       ["Play + list — ijro ro‘yxati.", "Alohida tasvir — kadr."], "easy"),
     S("Kadr nima?", ["video ketma-ketligidagi alohida tasvir", "ijro ro‘yxati", "bir sekunddagi bitlar soni", "tovush yo‘lagi"], 0,
       ["Video kadrlardan tuziladi.", "Javob: alohida tasvir."], "easy"),
     S("fps nimani bildiradi?", ["sekundiga kadrlar soni", "sekundiga bitlar soni", "piksel o‘lchami", "fayl formati"], 0,
       ["frames per second — sekundiga kadrlar.", "Bitlar tezligi — bitreyt."], "easy")])

# ================= 1.2.2.09 — uzatish =================

t09 = tur("Uzatish: hajm = tezlik · vaqt", "hisob", [
    T("Birliklarni tenglang",
      "Uzatish masalalarida V = v · t: v — tezlik (bit/s), t — vaqt (s), V — hajm (bit). Vaqt t = V : v, tezlik v = V : t. "
      "Eng ko‘p xato — birliklar: hajm baytda yoki Kbaytda berilsa, avval bitga o‘tkazing (· 8, · 8192); daqiqani sekundga. "
      "Tezlik foizga kamaysa — yangi tezlik bilan hisoblang. Testda tez yo‘l: sonlarni 2 ning darajasiga ajrating "
      "(28 800 = 2⁷ · 225) — qisqarishlar ko‘rinadi."),
    Q("Tezlik 1024 bit/s. 1 Kbayt fayl necha sekundda uzatiladi?", ["8", "1", "1024", "128"], 0, "To‘g‘ri: 8192 bit : 1024 = 8 s."),
], [M("Formula", ["Hajmni bitga, vaqtni sekundga keltiring.", "Kerakli kattalikni V = v · t dan toping.", "Javobni so‘ralgan birlikka o‘tkazing."])],
    [O("Modem 28 800 bit/s tezlikda ishlaydi. Beshta sahifali matnni (1 sahifa — 3600 bayt) necha sekundda uzatadi?", 5 * 3600 * 8 // 28800,
       ["Hajm: 5 · 3600 = 18 000 bayt = 144 000 bit.", "t = 144 000 : 28 800 = 5 s."], "medium"),
     O("Modem 33 600 bit/s da ishlashi kerak edi, lekin tezligi 20% ga kamaydi. 2 Mbayt va 682 Kbayt hajmli fayllar necha sekundda yuklanadi?",
       (2 * 1024 + 682) * 8192 // (33600 * 8 // 10),
       ["Tezlik: 33 600 · 0,8 = 26 880 bit/s.", "Hajm: 2 · 1024 + 682 = 2730 Kbayt = 22 364 160 bit.", "t = 22 364 160 : 26 880 = 832 s."], "hard"),
     O("512 Kbayt fayl 32 768 bit/s tezlikda necha sekundda uzatiladi?", 512 * 8192 // 32768, ["512 Kbayt = 2²² bit.", "2²² : 2¹⁵ = 2⁷ = 128 s."], "medium"),
     O("Ulanish tezligi 128 Kbit/s (1 Kbit = 1024 bit). 1 daqiqada necha Kbayt uzatiladi?", 128 * 60 // 8,
       ["128 · 60 = 7680 Kbit.", "7680 : 8 = 960 Kbayt."], "medium"),
     O("375 Kbayt fayl 16 sekundda uzatildi. Tezlik necha bit/s?", 375 * 8192 // 16, ["375 · 8192 = 3 072 000 bit.", "3 072 000 : 16 = 192 000 bit/s."], "medium"),
     O("Tezlik 2¹⁶ bit/s. 40 Kbayt fayl necha sekundda uzatiladi?", 40 * 8192 // 65536, ["40 Kbayt = 327 680 bit.", "327 680 : 65 536 = 5 s."], "easy"),
     O("960 Mbayt axborotning 25% i 6 Mbayt/s, qolganining 1/4 qismi 18 Mbayt/s tezlikda yuborildi; qolgan qism shu ikki qism uchun ketgan "
       "vaqtga teng vaqtda yuborildi. Butun axborotni yuborishdagi o‘rtacha tezlik necha Mbayt/s?", "9,6",
       ["1-qism: 240 Mbayt : 6 = 40 s.", "2-qism: 720 : 4 = 180 Mbayt, 180 : 18 = 10 s.", "3-qism: 50 s; jami 100 s.", "960 : 100 = 9,6 Mbayt/s."], "hard"),
     S("Axborot uzatish tezligi qaysi birlikda o‘lchanadi?", ["bit/s", "Hz", "dpi", "bayt"], 0,
       ["Tezlik — vaqt birligida uzatilgan bitlar.", "Hz — chastota, dpi — aniqlik."], "easy")])

# ================= 1.2.2.10 — parol va identifikatorlar =================


def q_ids(desc, symbols, length, count, per_byte=True, d="medium"):
    i = bits_of(symbols)
    b = i * length
    one = -(-b // 8) if per_byte else None
    total = one * count if per_byte else b * count
    st = [f"Belgi vazni: {symbols} ≤ 2^{i} → i = {i} bit.", f"Bitta yozuv: {length} · {i} = {b} bit"
          + (f" → butun baytlarda {one} bayt." if per_byte else "."),
          f"{count} ta: {total} {'bayt' if per_byte else 'bit'}." if per_byte else f"{count} ta: {total} bit = {conv(total, 'bayt')} bayt."]
    unit = "bayt"
    ans = total if per_byte else conv(total, "bayt")
    return O(desc + f" Ma’lumotlar hajmi necha {unit}?", ans, st, d)


t10 = tur("Parol va o‘lchov natijalari hajmi", "hisob", [
    T("Belgi vazni, yozuv, jami",
      "Bunday masalada uch qadam: 1) bitta belgi yoki qiymat uchun minimal bit — mumkin bo‘lgan holatlar sonidan (0 dan 100 gacha "
      "— 101 holat → 7 bit; 26 harf + 10 raqam = 36 → 6 bit); 2) bitta yozuv hajmi — belgilar soniga ko‘paytiring; «butun baytlarda» "
      "deyilsa yuqoriga yaxlitlang (42 bit → 6 bayt); 3) yozuvlar soniga ko‘paytiring. Testda tez yo‘l: holatlarni chegaralari bilan "
      "sanang (b − a + 1)."),
    Q("1 dan 300 gacha butun son eng kamida necha bitda yoziladi?", ["9", "8", "300", "10"], 0, "To‘g‘ri: 256 < 300 ≤ 512 = 2⁹."),
], [M("Uch qadam", ["Holatlar sonini toping va minimal i ni aniqlang.", "Bitta yozuv: belgilar · i (kerak bo‘lsa butun baytga yaxlitlang).",
                    "Yozuvlar soniga ko‘paytiring."])],
    [q_ids("Parol 11 belgidan iborat, faqat 26 ta lotin bosh harfi ishlatiladi; har belgi minimal bit bilan, har parol butun baytlarda yoziladi. "
           "50 foydalanuvchi paroli saqlandi.", 26, 11, 50),
     q_ids("Avtomobil raqami 7 belgidan iborat: 10 raqam va 26 harf ishlatiladi; har belgi minimal bit bilan, har raqam butun baytlarda yoziladi. "
           "40 ta raqam saqlandi.", 36, 7, 40),
     q_ids("Sportchilar 1 dan 300 gacha raqamlangan; har raqam minimal bit bilan yoziladi. 200 sportchining raqami ketma-ket yozildi.", 300, 1, 200, False),
     q_ids("Harorat −50 dan 50 gacha butun son; har o‘lchov minimal bit bilan yoziladi. 120 marta o‘lchandi, natijalar ketma-ket yozildi.", 101, 1, 120, False),
     q_ids("Identifikator 15 belgidan iborat, 12 xil belgi ishlatiladi; har belgi minimal bit bilan, har identifikator butun baytlarda yoziladi. "
           "25 ta identifikator saqlandi.", 12, 15, 25),
     O("20 foydalanuvchi ma’lumoti 400 bayt egallaydi. Har biri: 10 belgili parol (64 belgili alifbo, minimal bit, butun baytlarda) va qo‘shimcha "
       "ma’lumot. Qo‘shimcha ma’lumotga har foydalanuvchiga necha bayt ajratilgan?", 12,
       ["Parol: 10 · 6 = 60 bit → 8 bayt.", "Bir foydalanuvchi: 400 : 20 = 20 bayt.", "Qo‘shimcha: 20 − 8 = 12 bayt."], "hard"),
     q_ids("Velosiped poygasida 754 ishtirokchi; har raqam minimal bit bilan yoziladi. 600 ishtirokchi marradan o‘tdi, ularning raqamlari "
           "ketma-ket yozildi.", 754, 1, 600, False)])


# ================= qo'shimcha savollar (dars testi, takrorlash va mavzu testi uchun zaxira) =================
t03["savollar"] += [q_count(128, 1.75, "Kbayt"), q_alphabet(4096, 3, "Kbayt", "hard")]
t04["savollar"] += [O("Palitrada 1000 xil rang bo‘lishi uchun rang chuqurligi eng kamida necha bit?", 10, ["512 < 1000 ≤ 1024 = 2¹⁰.", "i = 10."], "medium"),
                    S("Qaysi rang chuqurligi «True Color» deb ataladi?", ["24 bit", "8 bit", "1 bit", "4 bit"], 0,
                      ["True Color — har tashkil etuvchiga 8 bitdan: 24 bit.", "Javob: 24 bit."], "medium")]
t07["savollar"] += [q_audio(22050, 16, 10, 2, unit="bayt"),
                    O("Mono yozuv 8 bitli kod bilan 1 daqiqa davom etdi, hajmi 480 000 bayt. Diskretlash chastotasi necha Hz?", 8000,
                      ["Hajm bitda: 480 000 · 8 = 3 840 000 bit.", "f = 3 840 000 : (8 · 60) = 8000 Hz."], "hard")]
t08["savollar"] += [O("Video 30 kadr/s tezlikda 2 daqiqa davom etadi. Unda nechta kadr bor?", 3600, ["2 daqiqa = 120 s.", "30 · 120 = 3600 kadr."], "easy"),
                    O("Bitreyt 2 Mbit/s bo‘lgan 1 daqiqalik video hajmi necha Mbayt?", 15, ["2 · 60 = 120 Mbit.", "120 : 8 = 15 Mbayt."], "medium"),
                    S("Video hajmini kamaytirish uchun qaysi amal ishlatiladi?", ["siqish (kodek)", "kadr chastotasini oshirish", "o‘lchamni kattalashtirish",
                                                                                   "rang chuqurligini oshirish"], 0,
                      ["Kodek (H.264 va b.) videoni siqadi.", "Qolganlari hajmni oshiradi."], "easy")]
t09["savollar"] += [O("Tezlik 64 000 bit/s. 1 daqiqada necha Kbayt uzatiladi (1 Kbayt = 1000 bayt deb oling)?", 480, ["64 000 · 60 = 3 840 000 bit.",
                                                                                                                    "3 840 000 : 8 = 480 000 bayt = 480 Kbayt."], "medium"),
                    O("Fayl 2 marta tezroq kanal orqali uzatilsa, uzatish vaqti 40 s ga qisqardi. Eski kanalda necha sekund ketgan edi?", 80,
                      ["Tezlik 2 marta — vaqt 2 marta kam: t − t/2 = 40.", "t = 80 s."], "hard")]
t10["savollar"] += [q_ids("Talabalar guvohnomasi raqami 6 belgidan iborat: faqat 10 ta raqam ishlatiladi; har belgi minimal bit bilan, har raqam butun baytlarda yoziladi. "
                          "100 ta guvohnoma saqlandi.", 10, 6, 100),
                    q_ids("Lotereya natijasi 1 dan 49 gacha butun son; har natija minimal bit bilan yoziladi. 64 ta natija ketma-ket yozildi.", 49, 1, 64, False, "easy"),
                    q_ids("Parol 8 belgidan iborat: 52 ta harf (katta va kichik) va 10 raqam ishlatiladi; har belgi minimal bit bilan, har parol butun baytlarda yoziladi. "
                          "30 ta parol saqlandi.", 62, 8, 30, d="hard")]

# ================= dars boshidagi attestatsiya savollari =================

ATT = {
    # 694 (Attestatsiya 2022)
    "1.2.2.01": A("Attestatsiya, 2022", 1, O("8000 bit necha bayt bo‘ladi?", 1000, ["1 bayt = 8 bit.", "8000 : 8 = 1000 bayt."], "easy")),
    # 18289 (Attestatsiya 2026) — javob son, ochiq
    "1.2.2.02": A("Attestatsiya, 2026", 0, O("«Troya» novellasi 128 sahifadan iborat, har sahifada 48 qator, har qatorda 36 belgi (1 belgi — 1 bayt). "
                                             "Kitobdagi axborot hajmini toping (Kbayt).", 128 * 48 * 36 // 1024,
                                             [f"K = 128 · 48 · 36 = {128 * 48 * 36} belgi = {128 * 48 * 36} bayt.",
                                              f"{128 * 48 * 36} : 1024 = {128 * 48 * 36 // 1024} Kbayt."])),
    # 23753 (Attestatsiya 2026-10)
    "1.2.2.03": A("Attestatsiya, 2026-oktabr", 0, q_count(32, 2.5, "Kbayt")),
    # 18244 (Attestatsiya 2022-10) — manbada «r = 2 zarur: HA/YO‘Q»; javob son bo'lishi uchun so'rov shaklida
    "1.2.2.04": A("Attestatsiya, 2022-oktabr", 0, O("O‘zbekiston Respublikasi bayrog‘idagi ranglarni kodlash uchun eng kamida necha bitli rang chuqurligi kerak?", 2,
                                                    ["Bayroqda 4 rang: ko‘k, oq, yashil va qizil (ingichka yo‘llar).", "4 = 2² → i = 2 bit."], "medium")),
    # 23755 (Attestatsiya 2026-10)
    "1.2.2.05": A("Attestatsiya, 2026-oktabr", 0, q_raster(256, 128, 16)),
    # 23767 (Attestatsiya 2026-10)
    "1.2.2.06": A("Attestatsiya, 2026-oktabr", 0, q_green(64, 128, 5, 5)),
    # 18247 (Attestatsiya 2022-10)
    "1.2.2.07": A("Attestatsiya, 2022-oktabr", 0, O("Audiofayl yozilishida kod uzunligi 32 bit, chastota 32 000 Hz. Davomiyligi 5 daqiqa bo‘lsa, fayl hajmini (Kbayt) hisoblang.",
                                                    conv(32000 * 32 * 300, "Kbayt"),
                                                    ["t = 5 · 60 = 300 s.", f"V = 32 000 · 32 · 300 = {32000 * 32 * 300} bit.", chain(32000 * 32 * 300, "Kbayt")], "hard")),
    # 17952 (Attestatsiya 2022)
    "1.2.2.08": A("Attestatsiya, 2022", 0, S("Moslikni o‘rnating. 1. Bitreyt  2. Pleylist  3. Kadr.  a — audio yoki videofayllardan ixtiyoriy terilgan ro‘yxat; "
                                             "b — film parchasi yoki video ketma-ketligidagi alohida tasvir; c — ijroning bir sekundida sodir bo‘ladigan bitlar soni.",
                                             ["1-c, 2-a, 3-b", "1-a, 2-c, 3-b", "1-c, 2-b, 3-a", "1-a, 2-b, 3-c"], 0,
                                             ["Bitreyt — sekunddagi bitlar (c).", "Pleylist — ro‘yxat (a), kadr — alohida tasvir (b)."])),
    # 566 (Attestatsiya 2022)
    "1.2.2.09": A("Attestatsiya, 2022", 0, O("ADSL modem tezligi 128 000 bit/s. Matnli fayl uzatilishi 1 daqiqa davom etdi. Matn 16 bitli Unicode da bo‘lsa, "
                                             "u nechta belgidan iborat?", 128000 * 60 // 16,
                                             ["Hajm: 128 000 · 60 = 7 680 000 bit.", "K = 7 680 000 : 16 = 480 000 belgi."], "medium")),
    # 530 (Attestatsiya 2026-04) — manba kaliti xato (10), to'g'risi 70
    "1.2.2.10": A("Attestatsiya, 2026-aprel", 0, q_ids("Meteostansiya havo namligini o‘lchaydi: natija 0 dan 100 foizgacha butun son, eng kam bit bilan yoziladi. "
                                                       "Stansiya 80 marta o‘lchadi.", 101, 1, 80, False)),
}

if __name__ == "__main__":
    yoz("1.2.2", [("1.2.2.01", [t01a, t01b]), ("1.2.2.02", [t02]), ("1.2.2.03", [t03]), ("1.2.2.04", [t04]),
                  ("1.2.2.05", [t05a, t05b, t05c]), ("1.2.2.06", [t06a, t06b]), ("1.2.2.07", [t07]), ("1.2.2.08", [t08]),
                  ("1.2.2.09", [t09]), ("1.2.2.10", [t10])], ATT)

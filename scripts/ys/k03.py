"""Kurs 3-darsi: kodlash (Fano sharti, bir xil dekodlash, Xemming masofasi, xatoni tuzatish), harflarni shifrlash, Word/Paint/Access.
Rasmga tayanadigan savollar (Word lentasi rasmi, Paint burish, Access so'rov oynalari) olinmagan."""
import re
from itertools import product

from ys_yordam import K, manba, split

SRC = manba()


def pick(i, value, opts=None):
    o = opts if opts is not None else split(SRC[i]["matn"])[1]
    assert value in o, (i, value, o)
    return o.index(value)


def prefix_free(codes):
    return all(not b.startswith(a) for a in codes for b in codes if a is not b and a != b) and len(set(codes)) == len(codes)


def codes_in(text):
    return dict(re.findall(r"([A-GА-Г])\s*[–-]\s*([01]+)", text.replace("А", "A").replace("С", "C")))


# --- Ta'riflar ---
K(1172, "6.1.05", 3, "medium", "Word 2013+ da sahifa hoshiyasi (Page Borders) — Design (Конструктор) menyusida.")
K(1173, "6.1.07", 1, "easy", "Rasm tanlanganda «Picture Format» (Формат) menyusi paydo bo‘ladi.")
K(1176, "4.1.1.03", 3, "easy", "Dekompozitsiya — masalani kichikroq masalalarga bo‘lish.")
K(1181, "8.2.03", 0, "easy", "O‘lchamni Resize oynasi yoki chetdagi o‘zgartirish belgilarini tortib o‘zgartirish mumkin.")
K(1182, "8.2.03", 1, "medium", "Proporsiyani buzish (Skew) — shaklni tortib yoki og‘dirib o‘zgartirish.")
K(1186, "7.1.01", 2, "easy", "Oracle va FileMaker — MBBT; Prezi — taqdimot, Multiplan — elektron jadval, Scratch — dasturlash muhiti.")
K(1192, "7.1.04", 2, "easy", "ISBN — kitobning xalqaro takrorlanmas raqami (unikal identifikator).")
K(1193, "1.2.2.02", 0, "medium", "32 = 2⁵ → 5 bit · 80 = 400 bit; 64 = 2⁶ → 6 bit · 60 = 360 bit; jami 760 bit = 95 bayt.")
K(1202, "1.2.2.10", 0, "hard", "4000 ta raqam uchun 12 bit (2¹² = 4096). 300 · 12 = 3600 bit = 450 bayt.")

# --- Fano sharti: yangi harf uchun eng qisqa kod (variantlardan prefiks shartini buzmaydigan eng qisqasi) ---
for i in (1194, 1195, 1196, 1197, 1198, 1199, 1200, 1201, 1203, 1219, 1220, 1221, 1224):
    stem, opts = split(SRC[i]["matn"])
    known = list(codes_in(stem).values())
    ok = [o for o in opts if re.fullmatch(r"[01]+", o) and prefix_free(known + [o])]
    best = min(ok, key=len) if ok else None
    if best is None or sum(len(o) == len(best) for o in ok) != 1:     # noaniq (manbada kod yetishmaydi) — olinmaydi
        print("  noaniq, olinmadi:", i, ok)
        continue
    K(i, "1.2.3.04", opts.index(best), "medium",
      f"Ma’lum kodlar: {', '.join(known)}. Variantlardan hech bir kodning boshlanishi bo‘lmagan va o‘zi ham boshqa kod bilan "
      f"boshlanmaydigan eng qisqasi — {best}.")

# --- Bitta harf kodini qisqartirish (variantlar alohida qatorlarda edi) ---
SHORT = {1204: ("A – 10; B – 001; C – 0001; D – 110; E – 111", ["bu mumkin emas", "C harfi uchun – 000", "B harfi uchun – 0", "D harfi uchun – 11"]),
         1209: ("A – 011; B – 000; C – 11; D – 001; F – 10", ["bu mumkin emas", "A harfi uchun – 01", "B harfi uchun – 00", "D harfi uchun – 00"]),
         1214: ("A – 00; B – 01; C – 100; D – 101; F – 110", ["F harfi uchun – 11", "bu mumkin emas", "D harfi uchun – 10", "F harfi uchun – 10"])}
for i, (cs, opts) in SHORT.items():
    base = dict(re.findall(r"([A-F]) – ([01]+)", cs))
    good = []
    for k, o in enumerate(opts):
        m = re.match(r"([A-F]) harfi uchun – ([01]+)", o)
        if m and prefix_free(list({**base, m.group(1): m.group(2)}.values())):
            good.append(k)
    key = good[0] if len(good) == 1 else opts.index("bu mumkin emas")
    K(i, "1.2.3.03", key, "hard", f"Kodlar: {cs}. Qisqartirilgan kod boshqa kodning boshlanishi bo‘lmasligi va boshqasi u bilan "
                                  f"boshlanmasligi kerak (Fano sharti). Faqat «{opts[key]}» shartni saqlaydi.",
      text=f"Ikkilik notekis kod (Fano sharti bajariladi): {cs}. Bitta harf kodini qisqartirish kerak, qolganlari o‘zgarmaydi va "
           "xabar baribir bir xil dekodlanishi kerak. Qaysi usul to‘g‘ri?", opts=opts)

# --- Faqat bitta usulda dekodlanadigan so'z ---
for i in (1225, 1226):
    stem, opts = split(SRC[i]["matn"])
    code = {"A": "0", "B": "00", "C": "10", "D": "110", "F": "111"}

    def parses(s):
        if not s:
            return 1
        return sum(parses(s[len(c):]) for c in code.values() if s.startswith(c))
    uniq = [o for o in opts if o.isalpha() and o.isupper() and parses("".join(code[ch] for ch in o)) == 1]
    ans = sorted(uniq)[0] if uniq else "hech biri mos emas"
    K(i, "1.2.3.02", pick(i, ans, opts), "hard",
      "Har so‘zni kodlab, hosil bo‘lgan ikkilik qatorni barcha usullarda bo‘laklaymiz: A=0 va B=00 bo‘lgani uchun «00» bor joyda "
      f"bir necha talqin chiqadi. Faqat bitta talqinli — {ans}.")

# --- Kamida 3 pozitsiyada farq (Xemming masofasi) ---
for i in (1222, 1223):
    stem, opts = split(SRC[i]["matn"])
    known = list(codes_in(stem).values())
    dist = lambda a, b: sum(x != y for x, y in zip(a, b))
    ok = [o for o in opts if re.fullmatch(r"[01]+", o) and all(dist(o, c) >= 3 for c in known)]
    ans = ok[0] if len(ok) == 1 else "hech biri mos emas"
    K(i, "1.2.3.09", pick(i, ans, opts), "hard",
      f"Har variantni {', '.join(known)} kodlari bilan pozitsiyama-pozitsiya solishtiramiz; hammasidan kamida 3 ta farqli — {ans}.")

# --- Bitta xatoni tuzatib dekodlash ---
for i in range(1227, 1235):
    t = SRC[i]["matn"]
    code = dict(re.findall(r"([ABC]) – ([01]{5})", t))
    msg = re.search(r"Qabul qilingan xabar ([01 ]+)\.", t).group(1).split()
    dist = lambda a, b: sum(x != y for x, y in zip(a, b))
    out = "".join(next((k for k, c in code.items() if dist(w, c) <= 1), "x") for w in msg)
    _stem, opts = split(t)
    K(i, "1.2.3.09", pick(i, out, opts), "hard",
      "Har 5 bitli so‘zni A, B, C kodlari bilan solishtiramiz: farq 0 yoki 1 ta bo‘lsa — o‘sha harf, aks holda x. "
      f"{' '.join(msg)} → {out}.",
      text=f"Faqat A, B, C harflari 5 bitli kodlar bilan uzatiladi: A – {code['A']}, B – {code['B']}, C – {code['C']} (har ikki kod "
           "kamida 3 pozitsiyada farq qiladi). Qabul qilingan so‘z biror koddan ko‘pi bilan bitta pozitsiyada farq qilsa, o‘sha harf "
           f"deb olinadi, aks holda «x» yoziladi. Qabul qilingan xabar: {' '.join(msg)}. U qanday dekodlanadi?")

# --- Harflarni shifrlash: namunadan qoidani topib qo'llash ---
A = "abcdefghijklmnopqrstuvwxyz"


def rules():
    for k in range(1, 26):
        yield f"har harf alifboda {k} ta oldinga suriladi", lambda w, k=k: "".join(A[(A.index(c) + k) % 26] for c in w)
    for s in range(1, 4):
        yield (f"n-harf {s}+n−1 ta oldinga suriladi (+{s}, +{s + 1}, …)",
               lambda w, s=s: "".join(A[(A.index(c) + s + n) % 26] for n, c in enumerate(w)))
    for a, b in product(range(-5, 6), repeat=2):
        if a and b and a != b:
            yield (f"toq o‘rindagi harflar {a:+d}, juft o‘rindagilar {b:+d} ga suriladi",
                   lambda w, a=a, b=b: "".join(A[(A.index(c) + (a if n % 2 == 0 else b)) % 26] for n, c in enumerate(w)))
    yield "harflar alifbo tartibida saralanadi", lambda w: "".join(sorted(w))


for i in range(1235, 1245):
    t = SRC[i]["matn"]
    (w1, c1), w2 = re.findall(r"“(\w+)” so.zi (\w+) ko", t)[0], re.findall(r"“(\w+)” so.zi qanday", t)[0]
    _stem, opts = split(t)
    found = [(name, f(w2)) for name, f in rules() if f(w1) == c1 and f(w2) in opts]
    if not found:                                  # namuna manbada xato (qoida izchil emas) — olinmaydi
        print('  namuna izchil emas, olinmadi:', i, w1, c1)
        continue
    name, ans = found[0]
    K(i, "11.1.04", opts.index(ans), "medium", f"{w1} → {c1}: {name}. Shu qoida bilan {w2} → {ans}.")

"""Kurs 5-darsi: internet va pochta tushunchalari, minimal bitlar, juftlik biti, raqamli shartlar, parollar hajmi.
Ssital tayoqchasi masalalari (shart to'liq berilmagan) olinmagan."""
import math
import re

from ys_yordam import K, manba, split

SRC = manba()


def pick(i, value):
    o = split(SRC[i]["matn"])[1]
    return o.index(value) if value in o else None


K(1302, "9.2.1.07", 1, "easy", "Yangi Zelandiya davlat domeni — .nz (.de — Germaniya).")
K(1303, "9.2.1.02", 3, "easy", "URL protokol bilan boshlanadi: http:// yoki https://.")
K(1304, "9.2.1.03", 0, "easy", "Sahifa manzili brauzerning manzil panelida ko‘rinadi.")
K(1306, "9.2.1.03", 0, "easy", "Favourites (Sevimlilar, xatcho‘plar) — sahifaga tez kirish uchun saqlangan yorliq.")
K(1307, "9.2.1.01", 1, "easy", "FAQ — Frequently Asked Questions, ko‘p beriladigan savollar.")
K(1308, "9.2.1.01", 3, "medium", "Reply All — xatga uni olgan barcha qabul qiluvchilarga birdan javob berish.")
K(1309, "9.2.1.01", 3, "medium", "Bcc (yashirin nusxa) — boshqa qabul qiluvchilar bu manzilni ko‘rmaydi.")
K(1310, "9.2.1.01", 0, "medium", "Cc — xat nusxasi (hamma qabul qiluvchilar ko‘radi).")
K(1311, "6.3.07", 1, "easy", "Storyboard — taqdimot (yoki video) rejasini kadrma-kadr tuzish vositasi.")
K(1312, "1.2.3.05", 2, "easy", "60 dan kichik musbat sonlar: 1 … 59, ya’ni 59 ta; 2⁵ = 32 < 59 ≤ 64 = 2⁶ → 6 bit.")
K(1333, "1.2.2.03", 1, "easy", "440 KB = 450 560 bayt; «informatika» — 11 belgi: 450 560 : 11 = 40 960.")

# --- Juftlik biti: bitlar yig'indisi toq bo'lsa — 0000000 ---
for i in range(1313, 1317):
    t = SRC[i]["matn"]
    got = re.search(r"Qabul qilingan xabar: ([01 ]+?)\.? Qabul", t).group(1).split()
    out = " ".join(w if w.count("1") % 2 == 0 else "0000000" for w in got)
    k = pick(i, out)
    K(i, "1.2.3.09", k, "medium",
      "Har 7 bitli so‘zdagi birlar sonini sanaymiz: juft — o‘zgarmaydi, toq — xato, 0000000 bilan almashtiriladi. "
      + "; ".join(f"{w}: {w.count('1')} ta" for w in got) + f" → {out}.",
      text="Olti bitli kod oxiriga nazorat (juftlik) biti qo‘shiladi: birlar soni juft bo‘lsin. Qabul qilinganda birlar soni toq "
           f"bo‘lsa, so‘z 0000000 bilan almashtiriladi. Qabul qilingan xabar: {' '.join(got)}. Qayta ishlangandan keyin u qanday "
           "bo‘ladi?")

# --- Raqamli shartlar (ЕГЭ 9, tekshirilgan). Manbada shartlar ham «a) b)» bilan yozilgan: variantlar — oxirgi 4 tasi ---
_K = K


def K(i, dars, javob, d="medium", why="", text=None, **kw):
    if 1317 <= i <= 1321:
        stem, parts = split(SRC[i]["matn"])
        conds = " ".join(f"{n}) {c.split(' Quyida')[0].rstrip(';.')};" for n, c in zip((1, 2), parts[:2]))
        text = text or f"{stem} {conds} Qaysi son barcha shartlarga mos?"
        kw["opts"] = parts[-4:]
    return _K(i, dars, javob, d, why, text=text, **kw)


K(1317, "3.1.1.05", 1, "hard", "31250: birinchi raqam 3 oxirida yo‘q, o‘rta raqam 2 birinchi raqamga teng emas, son juft.",
  text="Besh xonali juft son 0–5 raqamlaridan tuzilgan: birinchi raqami 1, 2 yoki 3 va u oxirgi o‘rinda takrorlanmaydi; o‘rta raqami "
       "2, 3 yoki 5 va u birinchi raqamga teng emas. Qaysi son shartlarga mos?")
K(1318, "3.1.1.05", 3, "hard", "50786: birinchi 5 oxirida yo‘q, o‘rta 7 ∈ {5, 7, 9} va 5 ga teng emas, son juft.",
  text="Besh xonali juft son 0, 5, 6, 7, 8, 9 raqamlaridan tuzilgan: birinchi raqami 5, 6 yoki 8 va u oxirgi o‘rinda takrorlanmaydi; "
       "o‘rta raqami 5, 7 yoki 9 va u birinchi raqamga teng emas. Qaysi son shartlarga mos?")
K(1319, "3.1.1.05", 3, "medium", "Qo‘shni raqamlar ayirmasi < 1 — hamma raqamlar bir xil; besh xonali va 4 ga bo‘linadigan — 44444.")
K(1320, "3.1.1.05", 2, "medium", "Qo‘shni raqamlar teng emas va oxiri 0 (10 ga bo‘linadi): 75310.")
K(1321, "3.1.1.05", 0, "medium", "5 ga bo‘linadigan juft son — oxiri 0; qo‘shni raqamlar farqi ≤ 2: 11110 (62210 da 6 va 2 farqi 4).")

K = _K

# --- Parollar hajmi (ЕГЭ 11): belgi uchun bir xil minimal bit, parol — butun baytlar ---
for i in range(1322, 1332):
    t = SRC[i]["matn"]
    n = int(re.search(r"(\d+) (?:ta|nafar) (?:parolni|foydalanuvchi)", t).group(1))
    length = int(re.search(r"(\d+) (?:ta belgidan|belgidan) iborat parol", t).group(1))
    if m := re.search(r"faqatgina ([\w, ]+?) belgilarini", t):
        alpha = len(m.group(1).split(","))
    elif m := re.search(r"maxsus to.plamdagi (\d+) belgi", t):
        alpha = 10 + int(m.group(1))
    else:
        alpha = 18 + 10
    bits = math.ceil(math.log2(alpha))
    per = math.ceil(length * bits / 8)
    total = per * n
    kb = "kilobayt" in t
    ans = str(total // 1024) if kb and total % 1024 == 0 else (None if kb else str(total))
    k = pick(i, ans) if ans else None
    if k is None:
        print("  parol: javob variantlarda yo‘q, olinmadi:", i, total)
        continue
    K(i, "1.2.2.10", k, "hard",
      f"Alifbo {alpha} belgi → {bits} bit (2^{bits} ≥ {alpha}). Parol: {length} · {bits} = {length * bits} bit → {per} bayt. "
      f"{n} ta: {per} · {n} = {total} bayt" + (f" = {total // 1024} KB." if kb else "."))

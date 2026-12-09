"""Kurs 24–25-darslari: A parametrli mantiqiy ifodalar, mulohazalar, «mashina» masalalari (hammasi brute force), qidiruv so'rovlari
(Eyler–Venn). Rostlik jadvali va sxema rasmlari, kesilgan to'plam masalalari va noaniq ifodali savollar olinmagan."""
import re

from ys_yordam import K, manba

SRC = manba()


def imp(a, b):
    return (not a) or b


def opts_of(i):
    return re.findall(r"[a-d]\)\s*(\S+)", SRC[i]["matn"])


R = range(0, 60)
PAR = {
    1072: ("min", lambda A: all(imp(x <= 13, x * x < A) and imp(y * y <= A, y < 14) for x in R for y in R)),
    1073: ("min", lambda A: all(imp(x < 3, x * x <= A) and imp(y * y < A, y <= 15) for x in R for y in R)),
    1074: ("min", lambda A: all(imp(x < 11, x * x < A) and imp(y * y < A, y <= 12) for x in R for y in R)),
    1075: ("min", lambda A: all(imp(x <= 5, x * x < A) and imp(y * y <= A, y < 7) for x in R for y in R)),
    1076: ("min", lambda A: all(imp(x < 9, x * x <= A) and imp(y * y < A, y < 10) for x in R for y in R)),
    1077: ("max", lambda A: all(imp(x < 13, x * x <= A) and imp(y * y <= A, y < 14) for x in R for y in R)),
    1078: ("max", lambda A: all(imp(x < 3, x * x <= A) and imp(y * y < A, y <= 15) for x in R for y in R)),
    1079: ("max", lambda A: all(imp(x <= 11, x * x <= A) and imp(y * y < A, y < 12) for x in R for y in R)),
    1080: ("max", lambda A: all(imp(x <= 9, x * x < A) and imp(y * y < A, y <= 10) for x in R for y in R)),
}
for i, (kind, ok) in PAR.items():
    sols = [A for A in range(0, 400) if ok(A)]
    val = min(sols) if kind == "min" else max(sols)
    o = opts_of(i)
    assert str(val) in o, (i, val, o)
    K(i, "3.1.1.09", o.index(str(val)), "hard", f"Ikkala implikatsiya hamma x, y uchun rost bo‘ladigan A lar oralig‘i: {sols[0]}…{sols[-1]}; "
                                                f"eng {'kichigi' if kind == 'min' else 'kattasi'} {val}.", opts=o)
cnt = sum(all(imp(x <= 5, x * x < A) and imp(y * y <= A, y <= 8) for x in R for y in R) for A in range(0, 400))
o = opts_of(1071)
assert str(cnt) in o, (cnt, o)
K(1071, "3.1.1.09", o.index(str(cnt)), "hard", f"x ≤ 5 da x² < A → A ≥ 26; y² ≤ A → y ≤ 8 → A ≤ 80. A = 26…80 — {cnt} ta.", opts=o)

# --- Mulohazalar ---
K(1101, "3.1.1.02", 1, "easy", "«Avtobusda gazeta o‘qib ketyapti» — ikkalasi bir vaqtda: A ∧ B (kon’yunksiya).")
K(1102, "3.1.1.01", 2, "medium", "Mulohaza — rost yoki yolg‘onligini aytish mumkin bo‘lgan gap: 2 (rost) va 3 (yolg‘on); 1 — buyruq gap.")
K(1109, "3.1.1.04", 2, "medium", "A = 0, B = 1: 1) (1 ∧ 0) ∧ 0 = 0; 2) ¬(0 ∨ 1 ∧ 0) = ¬0 = 1; 3) (1 ∧ 1) ∨ (0 ∧ 1) = 1. Bir xil — 2 va 3.",
  text="A = yolg‘on, B = rost. Qaysi ifodalar bir xil qiymatga ega? 1) (B ∧ ¬B) ∧ A 2) ¬(A ∨ B ∧ A) 3) (¬A ∧ B) ∨ (A ∧ B)",
  opts=["1, 3", "1, 2", "2, 3", "1, 2, 3"])

# --- «Mashina» masalalari ---
def machine(n, k, op, groups, order):
    d = [int(c) for c in str(n)]
    if len(d) != k:
        return None
    vals = []
    for g in groups:
        v = 1 if op == "*" else 0
        for j in g:
            v = v * d[j] if op == "*" else v + d[j]
        vals.append(v)
    vals.sort(reverse=(order == "desc"))
    return "".join(map(str, vals))


DESC = {"*": "ko‘paytiriladi", "+": "qo‘shiladi"}
MACH = {  # i: (raqamlar soni, amal, guruhlar, tartib, natija, min/max/count, matndagi guruh tavsifi)
    1128: (4, "*", [(0, 1), (2, 3)], "desc", "124", "min", "1- va 2-, shuningdek 3- va 4-raqamlar"),
    1131: (3, "+", [(0, 1), (1, 2)], "desc", "1715", "count", "1- va 2-, shuningdek 2- va 3-raqamlar"),
    1134: (3, "*", [(0, 1), (1, 2)], "asc", "621", "max", "1- va 2-, shuningdek 2- va 3-raqamlar"),
    1137: (4, "+", [(0, 1), (2, 3)], "desc", "1311", "min", "1- va 2-, shuningdek 3- va 4-raqamlar"),
    1140: (5, "+", [(0, 2, 4), (1, 3)], "asc", "723", "min", "1-, 3- va 5-raqamlar, shuningdek 2- va 4-raqamlar"),
    1143: (5, "+", [(0, 2, 4), (1, 3)], "asc", "621", "min", "1-, 3- va 5-raqamlar, shuningdek 2- va 4-raqamlar"),
    1149: (3, "*", [(0, 1), (1, 2)], "desc", "205", "min", "1- va 2-, shuningdek 2- va 3-raqamlar"),
    1152: (3, "*", [(0, 1), (1, 2)], "desc", "123", "min", "1- va 2-, shuningdek 2- va 3-raqamlar"),
    1155: (3, "+", [(0, 1), (1, 2)], "asc", "714", "min", "1- va 2-, shuningdek 2- va 3-raqamlar"),
}
WORD = {3: "uch", 4: "to‘rt", 5: "besh"}
for i, (k, op, groups, order, res, want, gdesc) in MACH.items():
    nums = [n for n in range(10 ** (k - 1), 10 ** k) if machine(n, k, op, groups, order) == res]
    val = {"min": min, "max": max}[want](nums) if want != "count" else len(nums)
    o = opts_of(i + 2)
    assert str(val) in o, (i, val, o)
    ask = {"min": "Natijasi {r} bo‘ladigan eng kichik sonni toping.", "max": "Natijasi {r} bo‘ladigan eng katta sonni toping.",
           "count": "Natijasi {r} bo‘ladigan nechta son bor?"}[want].format(r=res)
    K(i, "4.2.1.05", o.index(str(val)), "hard",
      f"Hamma {WORD[k]} xonali sonlarni tekshiramiz: {gdesc} {DESC[op]}, natijalar {'kamayish' if order == 'desc' else 'o‘sish'} tartibida "
      f"yoziladi. Shartga mos: {nums[:6]}{'…' if len(nums) > 6 else ''} → javob {val}.",
      text=f"Mashina {WORD[k]} xonali sonni oladi: {gdesc} alohida {DESC[op]}, ikki natija {'kamayish' if order == 'desc' else 'o‘sish'} "
           f"tartibida bo‘sh joysiz yoziladi. {ask}", opts=o)

# --- Qidiruv so'rovlari va boshqalar (ochiq javob) ---
K(1162, "9.2.1.05", "3124", "medium", "Ko‘proq «&» — kamroq sahifa, ko‘proq «|» — ko‘proq: 3) d&k&q < 1) d&k < 2) d|k < 4) d|q|k.",
  text="Qidiruv so‘rovlarini topilgan sahifalar soni o‘sish tartibida joylashtiring (raqamlarini yozing): 1) daftar & kitob 2) daftar | kitob "
       "3) daftar & kitob & qalam 4) daftar | qalam | kitob", hint="To‘rt raqam, masalan 1234")
K(1167, "9.2.1.05", str(290 + 220 - 130), "medium", "|K ∪ D| = |K| + |D| − |K ∩ D| = 290 + 220 − 130 = 380.",
  text="Kitob — 290 ming, Daftar — 220 ming, Kitob & Daftar — 130 ming sahifa. Kitob | Daftar so‘rovi bo‘yicha necha ming sahifa topiladi?")
K(1168, "9.2.1.05", str(350 + 240 - 480), "hard", "K & (D | Q) = K&D + K&Q − K&D&Q → 480 = 350 + 240 − x → x = 110.",
  text="Kitob & Daftar — 350 ming, Kitob & Qalam — 240 ming, Kitob & (Daftar | Qalam) — 480 ming sahifa. Kitob & Daftar & Qalam so‘rovi "
       "bo‘yicha necha ming sahifa topiladi?")
K(1169, "3.1.1.05", "37", "easy", "x > 35 va x ≥ 23 → x > 35; eng kichik tub son — 37.",
  text="((x > 35) AND NOT (x < 23)) AND (x — tub son) ifodasi rost bo‘ladigan eng kichik natural x ni toping.")
K(1170, "1.2.2.01", "2", "medium", "26 belgi → 5 bit, 514 belgi → 10 bit (2⁹ = 512 < 514). Bir xil uzunlikda 10 : 5 = 2 marta ko‘p.",
  text="Ikki matnda belgilar soni bir xil. Birinchisi 26 belgili, ikkinchisi 514 belgili alifboda yozilgan. Ikkinchi matnda axborot necha marta "
       "ko‘p?", tur=0)

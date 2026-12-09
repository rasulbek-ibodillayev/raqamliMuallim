"""Kurs 9-darsi: tarmoq tushunchalari, hajm va tezlik, sanoq sistemalari (PDF da indekslar yo'qolgan — matnlar to'g'ri yozuv bilan
qayta yozildi, javoblar kodda). Ikki ustunli aralashgan qismlar (4-, 5-vazifalarning bir qismi) va rasmli savollar olinmagan."""
import math

from ys_yordam import K, manba, num, split

SRC = manba()
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
DIG = "0123456789ABCDEF"


def w(s, b):
    return f"{s}{str(b).translate(SUB)}"


def to_base(n, b):
    out = ""
    while n:
        out, n = DIG[n % b] + out, n // b
    return out or "0"


def V(i, value, dars, d, why, tur=0, text=None, opts=None):
    o = opts if opts is not None else split(SRC[i]["matn"])[1]
    nums = [x.split()[0].replace(",", ".") for x in o]
    assert str(value) in nums, (i, value, o)
    K(i, dars, nums.index(str(value)), d, why, tur=tur, text=text, opts=opts)


# --- Tarmoq, xavfsizlik ---
K(1487, "6.1.03", 1, "easy", "Courier New, Garamond, Georgia, Helvetica — shriftlar.")
K(1494, "9.1.1.04", 0, "easy", "Hub (konsentrator) kelgan signalni hamma portlarga tarqatadi; switch — faqat kerakli portga.")
K(1495, "9.1.1.05", 1, "easy", "Simsiz ulanish nuqtasi (access point) — kabel o‘rniga radio to‘lqin bilan bog‘laydi.")
K(1496, "9.1.1.03", 1, "medium", "Visio, Dia, Calligra Flow, Packet Tracer — tarmoq sxemalarini chizish (modellash) vositalari.")
K(1497, "11.1.02", 1, "easy", "Fayervol (brandmauer) tarmoq trafigini filtrlaydi.")
K(1498, "11.1.05", 0, "easy", "Kalit yordamida ma’lumotni o‘qib bo‘lmaydigan qilish — shifrlash.")
K(1499, "9.1.1.03", 2, "easy", "Hammasi markaziy qurilmaga ulangan — yulduz topologiyasi.")
K(1500, "9.1.1.03", 3, "easy", "To‘rli (mesh) — har kompyuter boshqalariga ulangan.")

# --- Hajm va tezlik ---
t1, t2 = 240 / 6, 180 / (18 / 8)
t3 = 2.25 * (t1 + t2)
V(1502, 2.46, "1.2.2.09", "hard", f"240 MB : 6 = {t1:.0f} s; 180 MB : 2,25 MB/s = {t2:.0f} s; qolgan 540 MB {t3:.0f} s da. Jami {t1 + t2 + t3:.0f} s; "
                                  f"960 : {t1 + t2 + t3:.0f} ≈ 2,46 MB/s.")
V(1503, 640 * 480 * 6 // 8 // 1024, "1.2.2.05", "medium", "64 rang → 6 bit; 640 · 480 · 6 = 1 843 200 bit = 225 KB.")
V(1504, 24 * 5 // 8, "1.2.2.10", "medium", "30 → 5 bit; 24 · 5 = 120 bit = 15 bayt.")
V(1505, math.ceil(16 * 4 / 8) * 20, "1.2.2.10", "medium", "9 belgi → 4 bit; 16 · 4 = 64 bit = 8 bayt; 20 · 8 = 160 bayt.")
V(1506, 2 ** (40 * 8192 // (480 * 640)), "1.2.2.05", "medium", "40 KB = 327 680 bit; : 307 200 ≈ 1,07 → 1 bit → 2 rang.", tur=2)
K(1507, "1.2.3.06", 1, "easy", "3² = 9 < 18 ≤ 27 = 3³ → 3 ta lampochka.")
K(1511, "11.1.04", "Ha", "easy", "Siljish 3: B→E, I→L, L→O, I→L, M→P — ELOLP.",
  text="Sezar shifrida (siljish 3, lotin alifbosi) BILIM so‘zi ELOLP ko‘rinishiga keladimi? «Ha» yoki «Yo‘q» deb yozing.",
  hint="Ha yoki Yo‘q")

# --- Sanoq sistemalari: ochiq javoblar (indekslar tiklangan) ---
K(1513, "1.2.1a.03", num(int("11111001001", 2)), "medium", "Yoyib qo‘shamiz: 1024 + 512 + 256 + 128 + 64 + 8 + 1 = 1993.",
  text=f"O‘tkazing: {w('11111001001', 2)} = ?₁₀")
v14 = int("11001100", 2) + int("113", 8) - int("A8", 16)
K(1514, "1.2.1a.09", num(v14), "medium", f"{w('11001100', 2)} = 204, {w('113', 8)} = 75, {w('A8', 16)} = 168: 204 + 75 − 168 = {v14}.",
  text=f"Hisoblang, natijani o‘nlikda yozing: {w('11001100', 2)} + {w('113', 8)} − {w('A8', 16)}")
K(1515, "1.2.1a.05", bin(int("5050", 8))[2:], "easy", "Har sakkizlik raqam — 3 bit: 5→101, 0→000, 5→101, 0→000.",
  text=f"O‘tkazing: {w('5050', 8)} = ?₂", hint="Ikkilik sonni kiriting")
v16 = int("11", 16) - int("111", 8) + int("1110111", 2)
K(1516, "1.2.1a.09", num(v16), "medium", f"{w('11', 16)} = 17, {w('111', 8)} = 73, {w('1110111', 2)} = 119: 17 − 73 + 119 = {v16}.",
  text=f"Hisoblang, natijani o‘nlikda yozing: {w('11', 16)} − {w('111', 8)} + {w('1110111', 2)}")
o17 = [w("1011000110", 2), w("707", 10), w("1302", 8), w("2C5", 16)]
K(1517, "1.2.1b.01", 1, "medium",
  f"{w('2C2', 16)} = 706, {w('1011000100', 2)} = 708 → b = 707. Variantlar: 710, 707, 706, 709.",
  text=f"{w('2C2', 16)} < b < {w('1011000100', 2)} bo‘lsa, b ni toping.", opts=o17)
v18 = int("213", 8) + int("1001111", 2) * 9 - int("21C", 16)
K(1518, "1.2.1a.09", num(v18), "hard", f"{w('213', 8)} = 139, {w('1001111', 2)} = 79, {w('21C', 16)} = 540: 139 + 79 · 9 − 540 = {v18}.",
  text=f"Hisoblang, natijani o‘nlikda yozing: {w('213', 8)} + {w('1001111', 2)} · {w('9', 16)} − {w('21C', 16)}")
K(1519, "1.2.1a.07", to_base(3003, 16), "medium", "3003 : 16 = 187 (11 qoldiq, B); 187 : 16 = 11 (11, B); 11 → B. Javob BBB.",
  text="O‘tkazing: 3003₁₀ = ?₁₆", hint="O‘n oltilik sonni kiriting", tur=1)
K(1520, "1.2.1a.07", num(int("7E6", 16)), "easy", "7 · 256 + 14 · 16 + 6 = 2022.", text=f"O‘tkazing: {w('7E6', 16)} = ?₁₀", tur=1)
K(1521, "1.2.1a.05", num(int("3711", 8)), "easy", "3 · 512 + 7 · 64 + 1 · 8 + 1 = 1993.", text=f"O‘tkazing: {w('3711', 8)} = ?₁₀")
for i, (a, ab, c, cb, rb) in {1523: ("34", 5, "34", 7, 8), 1524: ("100", 7, "210", 5, 6), 1525: ("100", 5, "200", 4, 7),
                              1526: ("100", 7, "200", 5, 16)}.items():
    x = int(c, cb) - int(a, ab)
    K(i, "1.2.1b.04", to_base(x, rb), "hard", f"{w(a, ab)} = {int(a, ab)}, {w(c, cb)} = {int(c, cb)} → x = {x} = {w(to_base(x, rb), rb)}.",
      text=f"{w(a, ab)} + x = {w(c, cb)}. x ni {rb} lik sanoq sistemasida yozing.", hint="Sonni kiriting")

# --- Variantli o'tkazish va amallar ---
h32 = hex(int("10110001101010110", 2))[2:].upper()
K(1532, "1.2.1a.07", split(SRC[1532]["matn"])[1].index(h32), "medium", f"O‘ngdan 4 tadan: 1 0110 0011 0101 0110 → {h32}.",
  text=f"{w('10110001101010110', 2)} sonini o‘n oltilik sistemaga o‘tkazing.")
o33 = oct(int("ABCDF", 16))[2:]
K(1533, "1.2.1a.07", split(SRC[1533]["matn"])[1].index(o33), "hard", f"Avval ikkilikka (tetradalar), so‘ng o‘ngdan 3 tadan guruhlab: {o33}.",
  text=f"{w('ABCDF', 16)} sonini sakkizlik sistemaga o‘tkazing.")
s34 = hex(int("AC96", 16) + int("25DF", 16))[2:].upper()
K(1534, "1.2.1a.08", split(SRC[1534]["matn"])[1].index(s34), "medium", f"Ustun bilan qo‘shamiz (16 ga yetganda ko‘chiramiz): {s34}.",
  text=f"{w('AC96', 16)} + {w('25DF', 16)} = ? (o‘n oltilikda)")
d35 = oct(int("5123465", 8) - int("652776", 8))[2:]
K(1535, "1.2.1a.06", split(SRC[1535]["matn"])[1].index(d35), "hard", f"Sakkizlikda ustun bilan ayiramiz (qarz — 8): {d35}.",
  text=f"{w('5123465', 8)} − {w('652776', 8)} = ? (sakkizlikda)")
d36 = hex(int("C96112", 16) - int("FFD9F", 16))[2:].upper()
K(1536, "1.2.1a.08", split(SRC[1536]["matn"])[1].index(d36), "hard", f"O‘n oltilikda ayiramiz (qarz — 16): {d36}.",
  text=f"{w('C96112', 16)} − {w('FFD9F', 16)} = ? (o‘n oltilikda)")
b39 = to_base(4526, 11)
o39 = ["852A", "3AAA", "4436", "3445"]
K(1539, "1.2.1a.09", o39.index(b39), "hard", f"4526 ni 11 ga ketma-ket bo‘lamiz (10 — A): {b39}.", text="4526₁₀ sonini 11 lik sistemaga o‘tkazing.",
  opts=o39, tur=1)
K(1540, "1.2.1b.02", 1, "hard", f"{w('10100', 2)} = 20, {w('110', 3)} = 12, {w('10', 16)} = 16; 12² + 16² = 20² → katetlar 12 va 16, yuza 96.",
  text=f"{w('10100', 2)}, {w('110', 3)}, {w('10', 16)} sonlari to‘g‘ri burchakli uchburchak tomonlari. Uning yuzini toping.",
  opts=["64", "96", "128", "48"], tur=2)
K(1541, "1.2.1b.02", 1, "hard", f"{w('234', 5)} = 69, {w('250', 9)} = 207, {w('439', 12)} = 621: 69 · 3 = 207, 207 · 3 = 621 → q = 3.",
  text=f"{w('439', 12)}, {w('250', 9)}, {w('234', 5)} sonlari (o‘sish tartibida) geometrik progressiya hadlari. Maxrajini toping.",
  opts=["2", "3", "6", "7"], tur=2)
a, b = int("156", 9), int("52", 14)
r = (a * b // math.gcd(a, b)) // math.gcd(a, b)
o42 = [w("CA1", 14), w("156", 8), w("21B", 12), w("231", 5)]
K(1542, "1.2.1b.02", 3, "hard", f"{w('156', 9)} = {a}, {w('52', 14)} = {b}; EKUB = {math.gcd(a, b)}, EKUK = {a * b // math.gcd(a, b)}; nisbat {r} = {w('231', 5)}.",
  text=f"{w('156', 9)} va {w('52', 14)} sonlarining EKUK ining EKUB iga nisbatini toping.", opts=o42, tur=2)
assert int("231", 5) == r
K(1543, "1.2.1b.03", 1, "hard", "32 = 5 · 6 + 2 → 52₆; 0,375 · 6 = 2,25 → 2; 0,25 · 6 = 1,5 → 1; 0,5 · 6 = 3 → 3. Javob 52,213₆.",
  text="32,375₁₀ sonini oltilik sistemaga o‘tkazing.", opts=["25,213", "52,213", "52,0213", "25,0213"])

"""Kurs 11-darsi: tizimli dasturlar, sanoq sistemalarida so'z masalalari (javoblar kodda; noma'lum raqamli tengliklar to'liq
qidiruv bilan, yechim yagona bo'lsagina olinadi). Matni to'liq bo'lmagan va noaniq savollar olinmagan."""
import math
from itertools import product

from ys_yordam import K, num

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
DIG = "0123456789ABCDEF"


def w(s, b):
    return f"{s}{str(b).translate(SUB)}"


def tb(n, b):
    out = ""
    while n:
        out, n = DIG[n % b] + out, n // b
    return out or "0"


def val(s, p, env):
    v = 0
    for ch in s:
        d = env[ch] if ch in env else int(ch, 16)
        if d >= p:
            return None
        v = v * p + d
    return v


def solve(lhs, rhs, letters, want, op="+"):
    """lhs: (a, b) yozuvlar, rhs — natija; harflar p asosli raqamlar. → (p, want qiymati o'nlikda) yagona bo'lsa."""
    sols = set()
    for p in range(2, 17):
        for digs in product(range(p), repeat=len(letters)):
            env = dict(zip(letters, digs))
            if any(env[c] == 0 for c in letters if any(s.startswith(c) for s in (*lhs, rhs, want))):
                continue
            a, b, r = (val(s, p, env) for s in (*lhs, rhs))
            if None in (a, b, r):
                continue
            if (a + b if op == "+" else a * b) == r:
                sols.add((p, val(want, p, env)))
    return sols


# --- Tizimli dasturlar ---
K(181, "2.2.1.05", 2, "easy", "Kompyuterni tahlil qilish, sozlash va optimallashtiruvchi dasturlar — utilitalar.")
K(184, "2.2.1.02", 2, "medium", "Kompyuter yoqilganda birinchi bootloader (yuklovchi) ishga tushib, OT ni yuklaydi.")
K(186, "2.1.04", 3, "easy", "Yoqilishdagi ko‘rsatmalar (BIOS) doimiy xotirada — ROM.")
K(187, "2.2.1.03", 2, "medium", "WIMP — Windows, Icons, Menus (mouse), Pointer: oyna, belgi, sichqoncha, ko‘rsatkich.")
K(192, "2.1.05", 0, "medium", "Sensorli ekranlar asosan rezistiv va sig‘imli turlarga bo‘linadi.")

# --- Noma'lum raqamli tengliklar ---
for i, (lhs, rhs, letters, want, op) in {196: (("y4y", "y65"), "xz23", "xyz", "xyz", "+"), 197: (("y4y", "y65"), "xz33", "xyz", "xyz", "+"),
                                         198: (("32x8", "xxx9"), "yy02", "xy", "yyx", "+"), 199: (("12", "34"), "xy2", "xy", "yx", "*")}.items():
    s = solve(lhs, rhs, letters, want, op)
    if len({v for _p, v in s}) != 1:
        print("  noaniq tenglik, olinmadi:", i, s)
        continue
    p, v = sorted(s)[0]
    sign = "+" if op == "+" else "·"
    K(i, "1.2.1b.04", num(v), "hard", f"Asos va raqamlarni tanlab tekshiramiz: p = {p} da tenglik bajariladi; {want}_{p} = {v}.",
      text=f"Asosi p bo‘lgan sanoq sistemasida {lhs[0]} {sign} {lhs[1]} = {rhs} (harflar — shu sistemadagi raqamlar). {want}_p sonining o‘nlik qiymatini toping.")
K(200, "1.2.1b.04", "4", "hard", "(p+2)(p+3) = 2p² + 2p + 2 → p² − 3p − 4 = 0 → p = 4.", text="12 · 13 = 222 tengligi qaysi asosli sanoq sistemasida o‘rinli?")
K(201, "1.2.1b.04", "5", "hard", "(p+2)(p+3) = 2p² + p + 1 → p² − 4p − 5 = 0 → p = 5.", text="12 · 13 = 211 tengligi qaysi asosli sanoq sistemasida o‘rinli?")
K(202, "1.2.1b.02", str(int("BF", 16) - int("BB", 16) - 1), "easy", "BB₁₆ = 187, BF₁₆ = 191: 188, 189, 190 — 3 ta.",
  text=f"{w('BB', 16)} < x < {w('BF', 16)} tengsizlikni qanoatlantiruvchi natural sonlar nechta?")
K(203, "1.2.1b.02", str(int("DF", 16) - int("DB", 16) - 1), "easy", "DB₁₆ = 219, DF₁₆ = 223: 3 ta son.",
  text=f"{w('DB', 16)} < x < {w('DF', 16)} tengsizlikni qanoatlantiruvchi natural sonlar nechta?")

# --- So'z masalalari ---
K(204, "1.2.1a.04", bin(9 * 5 - 3 * 3)[2:], "medium", "Pol 9 · 5 = 45, bo‘yalmagan 3 · 3 = 9; 36 = 100100₂.",
  text=f"Pol eni {w('1001', 2)}, bo‘yi {w('101', 2)}. Tomoni {w('11', 2)} bo‘lgan kvadrat qismi bo‘yalmadi. Bo‘yalgan yuzani ikkilikda yozing.",
  hint="Ikkilik sonni kiriting")
m, leg, small = int("13", 16), 17, int("1011", 2)
h = int(math.sqrt(leg ** 2 - (m - small) ** 2))
K(205, "1.2.1b.02", oct(m * h)[2:], "hard",
  f"O‘rta chiziq {m}, kichik asos {small} → katta asos {2 * m - small}; balandlik √({leg}² − {m - small}²) = {h}; yuza {m} · {h} = {m * h} = {w(oct(m * h)[2:], 8)}.",
  text=f"Teng yonli trapetsiyada o‘rta chiziq {w('13', 16)}, yon tomon {w('17', 10)}, kichik asos {w('1011', 2)}. Yuzani sakkizlik sistemada toping.",
  tur=2)
K(210, "1.2.1b.02", str(math.ceil((int("28", 16) * int("31", 8) - 10 * 85) / 85)), "hard",
  "Zal 40 · 25 = 1000; bor bo‘yoq 10 · 85 = 850; qolgan 150 : 85 ≈ 1,8 → yana 2 banka.",
  text=f"Zal o‘lchamlari {w('28', 16)} va {w('31', 8)}. 10 banka bo‘yoq bor, bittasi 85 kv birlikka yetadi. Yana nechta banka kerak?", tur=2)
K(213, "1.2.1a.09", num(int("44444", 5) + int("1000", 5)), "medium", "44444₅ = 3124, 1000₅ = 125; yig‘indi 3249.",
  text="5 lik sistemadagi eng katta besh xonali va eng kichik to‘rt xonali sonlar yig‘indisini o‘nlikda yozing.")
K(214, "1.2.1b.02", tb(int("34", 8) - 2 * int("110", 2), 16), "hard", "Toir 34₈ = 28; Zoir 6 ta oldi → Toirda 22, Zoirda z + 6 = 22 → z = 16 = 10₁₆.",
  text=f"Toirda {w('34', 8)} ta olma bor edi. Zoir Toirdan {w('110', 2)} ta olma olgach, ularning olmalari tenglashdi. Zoirda boshida nechta olma "
       "bo‘lgan? Javobni o‘n oltilikda yozing.", tur=2)
K(215, "1.2.1b.03", "3", "medium", "37,875 = 100101,111₂ — nollar: 3 ta.", text="37,875₁₀ sonining ikkilik yozuvida nechta nol bor?")
K(218, "1.2.1a.09", oct(int("33", 7) * 3)[2:], "medium", "33₇ = 24; 24 · 3 = 72 = 110₈.", text="33₇ dan uch marta katta son sakkizlikda nechaga teng?", tur=0)
s219 = sum(int(x, 11) for x in ("111", "333", "AAA"))
K(219, "1.2.1a.09", tb(s219, 11), "hard", f"Eng katta raqam A → asos 11. Yig‘indi {s219} = {tb(s219, 11)}₁₁.",
  text="111, 333, AAA sonlarini yozish mumkin bo‘lgan eng kichik asosli sistemada ularning yig‘indisini shu sistemada yozing.")
K(220, "1.2.1b.05", num(math.lcm(8, 9, 13)), "medium", "8, 9, 13 lik sistemalarda 0 bilan tugaydi → 8, 9, 13 ga bo‘linadi: EKUK = 936.",
  text="Son 8, 9 va 13 lik sanoq sistemalarida doim 0 bilan tugaydi. Eng kichik bunday natural sonni toping.")
xs = {"x": int("1012", 5), "y": int("2002", 3), "z": int("241", 7)}
s221 = sum(v for v in xs.values() if v % 6)
K(221, "1.2.1a.09", tb(s221, 12), "hard",
  f"x = {xs['x']}, y = {xs['y']}, z = {xs['z']}; 6 ga karrali emaslari y va z: {s221} = {tb(s221, 12)}₁₂.",
  text=f"x = {w('1012', 5)}, y = {w('2002', 3)}, z = {w('241', 7)}. Ulardan 6 ga karrali bo‘lmaganlari yig‘indisini 12 lik sistemada yozing.")
m, leg, small = 11, int("12", 8), 5
h = int(math.sqrt(leg ** 2 - (m - small) ** 2))
K(222, "1.2.1b.02", num(m * h), "hard", f"Katta asos {2 * m - small}; balandlik √({leg}² − {m - small}²) = {h}; yuza {m} · {h} = {m * h}.",
  text=f"Teng yonli trapetsiyada o‘rta chiziq {w('B', 16)}, yon tomon {w('12', 8)}, kichik asos {w('101', 2)}. Yuzani o‘nlikda toping.", tur=2)
K(224, "1.2.1b.04", tb(int("120", 7) - int("60", 8), 6), "medium", "60₈ = 48, 120₇ = 49 → x = 1.", text=f"{w('60', 8)} + x = {w('120', 7)}. x ni 6 lik sistemada yozing.")
d230 = math.dist((int("75", 8), int("62", 8)), (int("31", 16), int("2D", 16)))
K(230, "1.2.1b.02", bin(int(d230))[2:], "hard", "A(61; 50), B(49; 45): Δx = 12, Δy = 5 → √(144 + 25) = 13 = 1101₂.",
  text=f"A({w('75', 8)}; {w('62', 8)}), B({w('31', 16)}; {w('2D', 16)}). AB masofani ikkilikda toping.", hint="Ikkilik sonni kiriting", tur=2)
K(232, "1.2.1a.04", bin(int("11101", 2) - int("10011", 2))[2:], "easy", "11101₂ − 10011₂ = 1010₂ (29 − 19 = 10).",
  text="Sinfda 11101₂ o‘quvchi, ulardan 10011₂ nafari o‘g‘il bola. Qizlar sonini ikkilikda yozing.", hint="Ikkilik sonni kiriting")
K(235, "1.2.1b.02", tb(int(math.hypot(int("13", 4), int("33", 7))), 9), "hard", "13₄ = 7, 33₇ = 24; gipotenuza √(49 + 576) = 25 = 27₉.",
  text=f"To‘g‘ri burchakli uchburchak katetlari {w('13', 4)} va {w('33', 7)}. Gipotenuzani 9 lik sistemada toping.", tur=2)
K(239, "1.2.1b.03", 3, "medium", opts=["11110010,01", "11110010,1", "11110001,001", "11110010,001"], why= "242 = 11110010₂; 0,125 = 1/8 = 0,001₂.", text="242,125₁₀ sonini ikkilikka o‘tkazing.")
K(211, "1.2.1b.01", "312", "medium", "10011100₂ = 156, 9F₁₆ = 159, 222₈ = 146 → o‘sish tartibi: 3, 1, 2.",
  text=f"Sonlarni o‘sish tartibida joylashtiring va raqamlarini yozing (masalan, 123): 1) {w('10011100', 2)} 2) {w('9F', 16)} 3) {w('222', 8)}",
  hint="Uch raqam, masalan 123")
K(216, "1.2.1b.01", "24", "medium", "11111001₂ = 249, 265₈ = 181, 301, EA₁₆ = 234 → eng kichik ikkitasi 181 va 234 (2 va 4).",
  text=f"Qaysi ikki sonning yig‘indisi eng kichik? Raqamlarini yozing (masalan, 13): 1) {w('11111001', 2)} 2) {w('265', 8)} 3) {w('301', 10)} 4) {w('EA', 16)}",
  hint="Ikki raqam, masalan 13")
K(208, "1.2.1b.01", "24", "hard", "238, 206, 298, 217: faqat 217 − 206 = 11 oraliqda (10; 20).",
  text=f"Qaysi ikki sonning musbat ayirmasi 10 va 20 orasida? Raqamlarini yozing: 1) {w('11101110', 2)} 2) {w('206', 10)} 3) {w('452', 8)} 4) {w('D9', 16)}",
  hint="Ikki raqam, masalan 13")

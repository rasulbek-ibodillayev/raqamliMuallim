"""Kurs 10-darsi: animatsiya va grafika tushunchalari, sanoq sistemalari, alifbo tartibidagi parollar ro'yxati (ЕГЭ 8).
PDF da darajalar yo'qolgan ifodalar («255 + 514 – 5» kabi) va rasmli Pencil2D savollari olinmagan."""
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


# --- Animatsiya va grafika ---
K(65, "8.1.05", 3, "easy", "Ketma-ket ko‘rsatiladigan tasvirlar to‘plami — animatsiya.")
K(66, "6.3.07", 2, "easy", "Storyboard — jarayonni oldindan rasmlar ketma-ketligi bilan rejalashtirish.")
K(67, "8.1.06", 1, "easy", "Video yoki animatsiyadagi bitta harakatsiz tasvir — kadr.")
K(68, "8.2.03", 0, "easy", "Qismlar o‘lchamlarining o‘zaro nisbati — proporsiya.")
K(70, "8.1.05", 3, "medium", "Kadrlar ketma-ketligi va ularning vaqtdagi joyi — vaqt shkalasi (timeline).")
K(75, "8.1.01", 0, "easy", "Rastr kattalashtirilganda piksellar ko‘rinib qolishi — pikselizatsiya.")
K(76, "8.1.02", 3, "medium", "BMP, JPEG, GIF, PNG, TIF — rastr formatlar; EPS, AI, SWF — vektor.")
K(77, "8.1.05", 0, "medium", "Tween — kalit kadrlar orasidagi oraliq kadrlarni avtomatik hisoblash.")
K(78, "8.1.05", 0, "easy", "Movavi Video Editor — video montaj dasturi; Pencil2D — 2D animatsiya.")
K(79, "8.1.06", 1, "easy", "Preview — yakunlashdan oldin oldindan ko‘rish.")

# --- Sanoq sistemalari (variantli) ---
K(80, "1.2.1a.09", 0, "medium", f"{w('11111', 2)} − {w('11000', 2)} = 31 − 24 = 7 = {w('21', 3)}.")
K(82, "1.2.1b.02", 1, "hard", "3 likda oxiri 21 → n mod 9 = 7: 7, 16, 25 — uchta.", opts=["2", "3", "1", "4"])   # manbada «1» ikki marta
K(83, "1.2.1b.04", 1, "medium", "77_b = 7b + 7 = 70 → b = 9.")
s84 = sum(int(x, 12) for x in ("468", "741", "9B6"))
o84 = split(SRC[84]["matn"])[1]
K(84, "1.2.1b.04", o84.index(to_base(s84, 12)), "hard",
  f"Eng katta raqam B (11) → asos 12. Yig‘indi o‘nlikda {s84} = {w(to_base(s84, 12), 12)}.")
K(85, "1.2.1b.05", 0, "medium", "5, 11 va 7 lik sistemada 0 bilan tugaydi → 5, 11, 7 ga bo‘linadi: 5 · 7 · 11 = 385.")
K(86, "1.2.1b.04", 1, "medium", "120_b = b² + 2b = 63 → b = 7.")
K(87, "1.2.1b.02", 0, "hard", "4 likda oxiri 11 → n mod 16 = 5: 5 va 21 — ikkita.")
K(89, "1.2.1b.04", 3, "medium", "214_b = 2b² + b + 4 = 59 → 2b² + b − 55 = 0 → b = 5.")

# --- Ochiq javoblar ---
K(90, "1.2.1b.04", "6", "hard", "N² + 5N + 2 = (N+1)² + 2(N+1) + 5 = N² + 4N + 8 → N = 6.", text="152_N = 125_(N+1). Asos N ni o‘nlikda toping.")
K(91, "1.2.1b.04", "8", "hard", f"(N+1)² + 1 = N² + 1 + 17 ({w('11', 16)} = 17) → 2N + 1 = 17 → N = 8.",
  text=f"101_(N+1) = 101_N + {w('11', 16)}. Asos N ni o‘nlikda toping.")
K(125, "1.2.1b.04", "6", "hard", f"(N+1)² + 1 = N² + 1 + 13 ({w('15', 8)} = 13) → 2N + 1 = 13 → N = 6.",
  text=f"101_(N+1) = 101_N + {w('15', 8)}. Asos N ni o‘nlikda toping.")
K(122, "1.2.2.05", "91", "hard", "72 rang → 7 bit, 8 rang → 3 bit: hajm 4/7 ga kamaydi. 4/7 · V = 52 → V = 91 KB.", tur=2,
  text="72 rangli rastr fayl 8 rangli formatga o‘tkazilganda hajmi 52 Kbaytga kamaydi. Boshlang‘ich hajm necha Kbayt edi?")
K(123, "1.2.1a.03", str(bin(126)[2:].count("0")), "easy", "126 = 1111110₂ — bitta nol.", text="126₁₀ sonining ikkilik yozuvida nechta nol bor?")
K(124, "1.2.1b.04", to_base(7, 3), "hard", f"{w('203', 6)} = 75; 123_x + 9 = 75 → x² + 2x + 3 = 66 → x = 7 = {w('21', 3)}.",
  text=f"123_x + 9₁₀ = {w('203', 6)}. x ni uchlik sanoq sistemasida yozing.")
v126 = int("10101011", 2) - int("253", 8) + int("6", 16)
K(126, "1.2.1a.09", num(v126), "medium", f"171 − 171 + 6 = {v126}.", text=f"{w('10101011', 2)} − {w('253', 8)} + {w('6', 16)} = ?₁₀")
v127 = int("10101101", 2) - int("255", 8) + int("D", 16)
K(127, "1.2.1a.09", num(v127), "medium", f"173 − 173 + 13 = {v127}.", text=f"{w('10101101', 2)} − {w('255', 8)} + {w('D', 16)} = ?₁₀")
o128 = [w(x, 2) for x in ("1001100", "1011100", "1011011", "1111000")]
K(128, "1.2.1b.01", 3, "medium", f"N = {w('167', 8)} = 119, M = {w('79', 16)} = 121 → K = 120 = {w('1111000', 2)}.",
  text=f"N = {w('167', 8)}, M = {w('79', 16)}. Qaysi K uchun N < K < M?", opts=o128)


# --- Alifbo tartibidagi parollar: o'rin = so'zning «harflar sanoq sistemasidagi» qiymati + 1 ---
def pos(word, letters):
    b = len(letters)
    return sum(letters.index(c) * b ** (len(word) - 1 - k) for k, c in enumerate(word)) + 1


LISTS = {95: ("ABKMTU", "MAKTUB", None), 104: ("HKLN", "LKHN", None), 133: ("ABDEF", "BAAF", None), 153: ("ABMT", "TMBA", None),
         168: ("AESTV", "SVETA", None), 113: ("BFNO", "FFFF", "B harfi qatnashmagan birinchi parol"),
         142: ("AGILMORT", "GOAA", "GO harflari bilan boshlanuvchi birinchi parol"), 160: ("APRSU", "UAAA", "U harfi bilan boshlanuvchi birinchi parol")}
for i, (letters, word, what) in LISTS.items():
    p = pos(word, letters)
    n = len(word)
    head = ", ".join(letters)
    first = [letters[0] * (n - 1) + c for c in letters[:3]]
    ask = f"{what} nechanchi o‘rinda?" if what else f"{word} paroli nechanchi o‘rinda turadi?"
    K(i, "1.2.3.07", str(p), "hard",
      f"Harflarni raqam deb olamiz ({', '.join(f'{c}={k}' for k, c in enumerate(letters))}), ro‘yxat — {len(letters)} lik sanoq sistemasida "
      f"0 dan boshlab sanash. {word} = {p - 1}; o‘rin {p - 1} + 1 = {p}.",
      text=f"Faqat {head} harflaridan tuzilgan {n} belgili barcha parollar alifbo tartibida yozilgan: {', '.join(first)}, … {ask}")

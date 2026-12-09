"""Kurs 7-darsi: skanerlash va tovush hajmi, ma'lumotlar bazasida yozuv hajmi (ЕГЭ 11), axborot miqdori, kombinatorika.
Rasm/jadvalga tayanadigan (Scratch, URL bo'laklari jadvali) savollar olinmagan."""
import math

from ys_yordam import K, manba, split

SRC = manba()
B = lambda n: math.ceil(math.log2(n))          # n xil qiymat uchun minimal bit
BY = lambda bits: math.ceil(bits / 8)            # bitlarni butun baytga


def V(i, value, dars, d, why, tur=0, text=None):
    opts = split(SRC[i]["matn"])[1]
    nums = [o.split()[0].replace(",", ".") for o in opts]
    assert str(value) in nums, (i, value, opts)
    K(i, dars, nums.index(str(value)), d, why, tur=tur, text=text)


K(1398, "2.2.1.03", 1, "easy", "Interfeys — foydalanuvchi va dastur o‘rtasidagi muloqot qismi (kiritish va natija).")
K(1399, "1.1.02", 3, "easy", "Real hayotdagi uzluksiz ma’lumot — analog; kompyuterdagisi — raqamli (diskret).")
K(1402, "5.1.03", 1, "easy", "O‘zgaruvchi — qiymatni vaqtincha saqlash uchun nomlangan xotira joyi.")

# --- Skanerlash: hajm dpi² va bit chuqurligiga proporsional ---
V(1410, round(9 * (200 / 300) ** 2 * 8 / 16), "1.2.2.05", "hard", "Hajm ~ dpi² · bit: 9 · (200/300)² · 8/16 = 9 · 4/9 · 1/2 = 2 MB.", tur=1)
V(1414, round(12 * (300 / 600) ** 2 * 16 / 24), "1.2.2.05", "hard", "12 · (300/600)² · 16/24 = 12 · 1/4 · 2/3 = 2 MB.", tur=1)
V(1415, round(1 * (600 / 150) ** 2 * 24 / 16), "1.2.2.05", "hard", "1 · (600/150)² · 24/16 = 16 · 1,5 = 24 MB.", tur=1)

# --- Foydalanuvchi/obyekt yozuvi: kod + qo'shimcha ma'lumot (ЕГЭ 11) ---
V(1411, 500 // 20 - BY(9 * B(10 + 52 + 6)), "1.2.2.10", "hard",
  f"Alifbo 10 + 52 + 6 = 68 → {B(68)} bit; parol 9 · {B(68)} = {9 * B(68)} bit → {BY(9 * B(68))} bayt. Bir kishiga 500 : 20 = 25 bayt; "
  f"qo‘shimcha 25 − {BY(9 * B(68))} = {25 - BY(9 * B(68))}.")
V(1412, 13068 // 297 - BY(23 * B(12)), "1.2.2.10", "hard", f"12 → {B(12)} bit; 23 · 4 = 92 bit → 12 bayt; 13 068 : 297 = 44; 44 − 12 = 32.")
V(1413, 300 // 15 - BY(9 * B(26)), "1.2.2.10", "hard", "26 → 5 bit; 9 · 5 = 45 bit → 6 bayt; 300 : 15 = 20; 20 − 6 = 14.")
c16 = BY(B(7) + 10 * B(19) + B(2999))
V(1416, 918 // 34 - c16, "1.2.2.10", "hard", f"Toifa {B(7)} bit + guruh 10 · {B(19)} bit + raqam {B(2999)} bit = {B(7) + 10 * B(19) + B(2999)} bit → "
                                            f"{c16} bayt; 918 : 34 = 27; 27 − {c16} = {27 - c16}.")
c17 = BY(B(6) + 11 * B(20) + B(1999))
V(1417, 1188 // 36 - c17, "1.2.2.10", "hard", f"{B(6)} + 11 · {B(20)} + {B(1999)} = {B(6) + 11 * B(20) + B(1999)} bit → {c17} bayt; "
                                             f"1188 : 36 = 33; 33 − {c17} = {33 - c17}.")
c18 = BY(11 * B(26) + B(700))
V(1418, 880 // 44 - c18, "1.2.2.10", "hard", f"11 · 5 + {B(700)} = {11 * 5 + B(700)} bit → {c18} bayt; 880 : 44 = 20; 20 − {c18} = {20 - c18}.")
V(1419, 2500 // 50 - BY(9 * B(52)), "1.2.2.10", "hard", f"52 harf → 6 bit; 9 · 6 = 54 bit → 7 bayt; 2500 : 50 = 50; 50 − 7 = 43.")
for i, (idn, ida, el, k, objs, mb) in {1420: (9, 26, 1984, 50, 32768, 4), 1421: (7, 26, 1789, 70, 16384, 2),
                                       1422: (13, 36, 500, 60, 16384, 2), 1423: (11, 36, 1500, 30, 32768, 2)}.items():
    per = mb * 1024 * 1024 // objs
    a, s = BY(idn * B(ida)), BY(k * B(el))
    V(i, per - a - s, "1.2.2.10", "hard",
      f"Identifikator {idn} · {B(ida)} bit → {a} bayt; tuzilish {k} · {B(el)} bit → {s} bayt; bitta obyektga {mb} MB : {objs} = {per} bayt; "
      f"qo‘shimcha {per} − {a} − {s} = {per - a - s}.")
blk = BY(11 * B(52) + B(8000))
V(1424, 325 * 1024 // 640 // blk, "1.2.2.10", "hard",
  f"Blok: 11 · 6 + {B(8000)} = {11 * 6 + B(8000)} bit → {blk} bayt; obyektga 325 KB : 640 = 520 bayt; 520 : {blk} = {520 // blk} blok.")
for i, (code_len, blocks, objs, kb) in {1425: (6, 40, 2048, 480), 1426: (9, 60, 512, 240)}.items():
    per_block = kb * 1024 // objs // blocks * 8
    n = 2 ** (per_block - code_len * B(52))
    V(i, n, "1.2.2.10", "hard",
      f"Obyektga {kb} KB : {objs} = {kb * 1024 // objs} bayt; : {blocks} blok = {per_block // 8} bayt = {per_block} bit. Kod {code_len} · 6 = "
      f"{code_len * 6} bit, tur uchun {per_block - code_len * 6} bit → N = 2^{per_block - code_len * 6} = {n}.")

# --- Tasvir va tovush ---
V(1427, 10 * 1024 // (640 * 480 * 2 // 1024 + 60), "1.2.2.05", "medium", "640 · 480 · 2 bayt = 600 KB + 60 KB = 660 KB; 10 240 : 660 ≈ 15,5 → 15 ta.")
V(1428, 8640 * 256 * 192 // 1024 // 1024, "1.2.2.05", "hard", "Kunda 86 400 : 10 = 8640 ta; har biri 256 · 192 bayt = 48 KB; 8640 · 48 KB = 405 MB.")
V(1429, 5 * 128 * 6 * 128 * 2 // 1024, "1.2.2.05", "medium", "640 · 768 piksel · 2 bayt = 983 040 bayt = 960 KB.", tur=1)
V(1430, 2 * 48000 * 16 * 90 // 32000, "1.2.2.07", "hard", "Hajm 2 · 48 000 · 16 · 90 = 138 240 000 bit; : 32 000 = 4320 s.")
for i, (ch, f, bits, mb) in {1431: (2, 64000, 24, 48), 1433: (2, 64000, 24, 72), 1434: (2, 64000, 16, 32), 1436: (4, 32000, 32, 90)}.items():
    mins = mb * 8 * 1024 * 1024 / (ch * f * bits) / 60
    V(i, round(mins), "1.2.2.07", "hard", f"{mb} MB : ({ch} · {f} · {bits} bit/s) ≈ {mins * 60:.0f} s ≈ {mins:.2f} min → {round(mins)}.")
m32 = 5625 * 8 * 1024 * 1024 / (2 * 48000 * 24) / 60
V(1432, 5 * round(m32 / 5), "1.2.2.07", "hard", f"5625 MB : (2 · 48 000 · 24) ≈ {m32:.1f} min → 5 ga karrali eng yaqini 340.")
V(1435, 10 * round(2 * 32000 * 32 * 120 / 8 / 1024 / 1024 / 10), "1.2.2.07", "medium", "2 · 32 000 · 32 · 120 bit ≈ 29,3 MB → 30.")

# --- Axborot miqdori va kombinatorika ---
V(1437, 3 ** 5, "1.2.3.06", "easy", "5 o‘rin, har biriga 3 rang: 3⁵ = 243.")
V(1438, 5 ** 4, "1.2.3.06", "easy", "5⁴ = 625.")
V(1439, 3 ** 4, "1.2.3.06", "easy", "3⁴ = 81.")
V(1440, B(64), "1.1.06", "easy", "64 katak = 2⁶ → 6 bit.")
V(1441, int(math.log2(32 / 8)), "1.1.06", "medium", "Qora shar ehtimoli 8/32 = 1/4 → log₂4 = 2 bit.")
V(1442, 64 // 2 ** 4, "1.1.06", "medium", "4 bit → ehtimol 1/16; 64 : 16 = 4 ta oq qalam.")
V(1443, 20 // 2 ** 2, "1.1.06", "medium", "2 bit → ehtimol 1/4; 20 : 4 = 5 ta «4» baho.")
V(1444, 2 ** 5, "1.2.3.06", "easy", "2⁵ = 32.")
V(1445, 2 ** 5 + 2 ** 6, "1.2.3.08", "medium", "2⁵ + 2⁶ = 32 + 64 = 96.")
V(1446, 2 ** 3 + 2 ** 4 + 2 ** 5, "1.2.3.08", "medium", "2³ + 2⁴ + 2⁵ = 8 + 16 + 32 = 56.")

"""Kurs 8-darsi: tovush, tasvir va video hajmi (ЕГЭ 7) — hamma javob kodda hisoblanib manba variantlari bilan tekshiriladi.
Scratch rasmli savollari va o'rtasi yo'qolgan matn olinmagan."""
import math

from ys_yordam import K, manba, split

SRC = manba()


def V(i, value, dars, d, why, tur=0, text=None):
    opts = split(SRC[i]["matn"])[1]
    nums = [o.split()[0].replace(",", ".") for o in opts]
    assert str(value) in nums, (i, value, opts)
    K(i, dars, nums.index(str(value)), d, why, tur=tur, text=text)


MB = 8 * 1024 * 1024
K(1456, "9.2.1.07", 2, "medium", "Birinchi veb-sayt — CERN da Tim Berners-Li yaratgan http://info.cern.ch (1991).")

# --- Tovush: hajm ~ kanallar · chastota · bit ---
V(1458, round(40 * 1 / 2 * 16 / 32 * 16 / 32), "1.2.2.07", "medium", "Hajm kanal, chastota va bitga proporsional: 40 · ½ · ½ · ½ = 5 MB.")
V(1459, round(64 / 8), "1.2.2.07", "medium", "64 · ½ · ½ · ½ = 8 MB.")
V(1460, round(12 / 4 * 2 / 1.5), "1.2.2.07", "hard", "Kvadro → mono: : 4; aniqlik × 2; chastota : 1,5. 12 : 4 · 2 : 1,5 = 4 MB.")
V(1461, round(48 / 2 * 1.5 / 3), "1.2.2.07", "hard", "Stereo → mono: : 2; aniqlik × 1,5; chastota : 3. 48 : 2 · 1,5 : 3 = 12 MB.")
V(1462, 97 - 96, "1.2.2.07", "hard", "Ovoz A, xizmat s: A + s = 97, A/16 + s = 7 (4→1 kanal, 32→16 kHz, 32→16 bit) → 15A/16 = 90, A = 96, s = 1 MB.")
V(1463, 42 - 40, "1.2.2.07", "hard", "A + s = 42, A/8 + s = 7 → 7A/8 = 35, A = 40, s = 2 MB.")
V(1464, 16 * 720 // (120 * 2 * 2), "1.2.2.07", "hard", "Kanal × 2, chastota × 2 → 16 bitda 480 MB bo‘lardi; 720 : 480 = 1,5 → 16 · 1,5 = 24 bit.")
V(1465, 44 * 10 // (160 // 4 // 2), "1.2.2.07", "hard", "Kvadro → mono (: 4), 16 → 8 bit (: 2): 44 kHz da 20 MB bo‘lardi; 10 MB → 22 kHz.")
V(1466, 10 * 10 * (88 * 24) // (44 * 16) // 2, "1.2.2.07", "hard",
  "B arxivsiz 100 MB; A/B = (88 · 24)/(44 · 16) = 3 → A arxivsiz 300 MB; 2 barobar siqilgan — 150 MB.")
for i, (ch, f, bits, mb) in {1479: (1, 48000, 32, 16), 1480: (1, 16000, 32, 3)}.items():
    t = mb * MB / (ch * f * bits)
    opts = [int(o.split()[0]) for o in split(SRC[i]["matn"])[1]]
    V(i, min(opts, key=lambda x: abs(x - t)), "1.2.2.07", "medium", f"{mb} MB = {mb * MB} bit; : ({f} · {bits}) ≈ {t:.1f} s.")
for i, (ch, f, bits, mb) in {1481: (2, 64000, 16, 60), 1482: (2, 32000, 32, 60)}.items():
    m = mb * MB / (ch * f * bits) / 60
    V(i, round(m), "1.2.2.07", "medium", f"{mb} MB : ({ch} · {f} · {bits} bit/s) ≈ {m * 60:.0f} s ≈ {m:.1f} min.")

# --- Tasvir ---
V(1467, 5 * 128 * 6 * 128 * 2 // 1024, "1.2.2.05", "medium", "640 · 768 piksel · 2 bayt (65 536 rang) = 983 040 bayt = 960 KB.", tur=1)
V(1468, 4 * 256 * 5 * 256 // 1024, "1.2.2.05", "medium", "1024 · 1280 piksel · 1 bayt (256 rang) = 1 310 720 bayt = 1280 KB.", tur=1)
b69 = int(90 * 8192 / 0.65 // (192 * 960))
V(1469, 2 ** b69, "1.2.2.05", "hard", f"Arxivsiz hajm 90 : 0,65 ≈ 138,5 KB; : (192 · 960) piksel ≈ {90 * 8192 / 0.65 / (192 * 960):.2f} bit → {b69} bit → "
                                      f"{2 ** b69} rang.", tur=2)
for i, (w, h, mb) in {1470: (320, 240, 27), 1471: (640, 480, 54)}.items():
    photos = mb * 1024 * 1024 // (w * h)
    n = math.ceil(3600 / photos)
    V(i, n, "1.2.2.05", "hard", f"Bir surat {w} · {h} bayt; {mb} MB ga {photos} ta sig‘adi; 3600 : n ≤ {photos} → n ≥ {3600 / photos:.2f} → {n}.")
V(1472, round(4 / 0.8 * 4 * 0.6), "1.2.2.05", "hard", "Arxivsiz 4 : 0,8 = 5 MB; dpi 2 marta → hajm 4 marta: 20 MB; 40% siqish: 20 · 0,6 = 12 MB.", tur=1)
V(1473, round(15 / 0.75 * 2.25 * 0.6), "1.2.2.05", "hard", "15 : 0,75 = 20 MB; (300/200)² = 2,25 → 45 MB; · 0,6 = 27 MB.", tur=1)
V(1474, 12 * 2 * (640 * 480 * 16) // (1280 * 960 * 24), "1.2.2.09", "hard", "Yangi surat 4 · 1,5 = 6 marta katta; kanal 2 marta: 12 · 2 : 6 = 4.")
V(1475, 16 * 3 * (1200 * 900 * 8) // (1800 * 1800 * 16), "1.2.2.09", "hard", "Yangi surat (1800·1800·16)/(1200·900·8) = 6 marta katta; 16 · 3 : 6 = 8.")
V(1476, 1023 * 768 * 24 // 15872, "1.2.2.09", "medium", "1023 · 768 · 24 = 18 855 936 bit; : 15 872 = 1188 s.")
V(1477, int(750 * 1024 // (1024 * 768 * 0.15)), "1.2.2.08", "hard", "Kadr 1024 · 768 bayt · 0,15 ≈ 115,2 KB; 750 : 115,2 ≈ 6,5 → 6 kadr.")
V(1478, int(800 * 1024 // (900 * 600 * 10 / 8 * 0.1)), "1.2.2.08", "hard", "1024 rang → 10 bit; kadr 900 · 600 · 10 : 8 · 0,1 ≈ 65,9 KB; 800 : 65,9 ≈ 12,1 → 12.")
b83 = int((16 * 1024 // 32 - 128) * 8192 * 4 // (2048 * 1536))
V(1483, 2 ** b83, "1.2.2.05", "hard", f"Bir tasvir 16 MB : 32 = 512 KB; xizmatsiz 384 KB; arxivsiz 4 marta — 1536 KB = 12 582 912 bit; "
                                      f": (2048 · 1536) = {b83} bit → {2 ** b83} rang.", tur=2)
V(1484, 1024 * 768 * 12 // 8 * 256 // 1024 // 1024, "1.2.2.05", "medium", "4096 rang → 12 bit; 1024 · 768 · 12 bit = 1,125 MB; · 256 = 288 MB.")
V(1485, 2 ** (65 * 8192 // (200 * 256)), "1.2.2.05", "hard", "65 KB = 532 480 bit; : 51 200 ≈ 10,4 → 10 bit → 1024 rang.", tur=2)
V(1486, 2 ** (150 * 8192 // (512 * 300)), "1.2.2.05", "medium", "150 KB = 1 228 800 bit; : 153 600 = 8 bit → 256 rang.", tur=2)

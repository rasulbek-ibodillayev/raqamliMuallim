"""Kurs 6-darsi: Word/PowerPoint/Excel/Access tushunchalari, tasvir, tovush, video hajmi, minimal bit, palitra.
Rasmli (bitmap, ASCII jadvali) va noaniq savollar (ikki to'g'ri javobli, yaxlitlash ko'rsatilmagan) olinmagan."""
import math

from ys_yordam import K, manba, split

SRC = manba()


def V(i, value, dars, d, why, tur=0, text=None):
    """Hisoblangan qiymat manbadagi variantlardan biri bo'lishi shart (variant boshidagi son bilan solishtiriladi)."""
    opts = split(SRC[i]["matn"])[1]
    nums = [o.split()[0].replace(",", ".") for o in opts]
    v = str(value)
    assert v in nums, (i, v, opts)
    K(i, dars, nums.index(v), d, why, tur=tur, text=text)


def colors_for(px, kb):
    bits = kb * 1024 * 8 // px
    return 2 ** bits, bits


# --- Office va MBBT ---
K(1337, "6.1.07", 3, "easy", "Wrap Text — matnni rasm atrofida joylashtirish usuli.")
K(1338, "6.1.07", 3, "easy", "Behind Text — rasm matn orqasida.")
K(1339, "6.1.07", 0, "easy", "In Front of Text — rasm matn ustida (oldida).")
K(1340, "6.1.07", 1, "medium", "Tight — matn rasm konturi bo‘ylab zich joylashadi.")
K(1342, "6.1.07", 2, "easy", "Giperhavola: Insert (Вставка) → Links → Link (Ctrl+K).")
K(1343, "6.3.04", 1, "medium", "Trigger — bosilganda animatsiyani boshlovchi obyekt (tugma).")
K(1344, "6.3.04", 3, "easy", "On Mouse Click — keyingi slaydga sichqoncha bosilganda o‘tish.")
K(1345, "6.3.04", 2, "easy", "Duration — o‘tish (animatsiya) davomiyligi.")
K(1346, "6.3.06", 1, "medium", "Ovozli izoh: Slide Show → Record Slide Show.")
K(1347, "6.3.06", 0, "easy", "From Beginning (F5) — namoyish birinchi slayddan.")
K(1348, "6.2.1.02", 1, "easy", "Decrease Decimal — kasr xonalari sonini kamaytiradi.")
K(1349, "6.2.1.01", 2, "easy", "Merge & Center — kataklarni birlashtirib, markazga tekislaydi.")
K(1350, "6.2.1.11", 0, "easy", "Shartli formatlash — katak formati undagi qiymatga qarab o‘zgaradi.")
K(1351, "7.1.01", 3, "easy", "Jadvallar va so‘rovlar bilan ishlovchi MBBT — Microsoft Access.")
K(1352, "7.1.06", 0, "easy", "Forma — ma’lumot kiritish uchun qulay oyna.")
K(1354, "7.1.06", 3, "medium", "Excel: Data → Get Data → From Database → From Microsoft Access Database.")
K(1356, "7.1.03", 3, "medium", "Validatsiya (ma’lumot tekshiruvi) — kiritiladigan qiymatlarga cheklov qo‘yish.")
K(1364, "1.1.04", 1, "easy", "Kodlangan axborotni dastlabki ko‘rinishga qaytarish — dekodlash.")

# --- Matn, minimal bit, kombinatorika ---
v = 512 * 60 * 256 / 1024 / 1024
assert v == 7.5
V(1357, 5, "1.2.2.09", "medium", "512 · 60 · 256 = 7 864 320 bayt = 7,5 Mbayt; 7,5 : 1,5 = 5 s.",
  text="Kitobda 512 sahifa, har sahifada 60 satr, har satrda 256 belgi (1 belgi — 1 bayt). Kitob 1,5 Mbayt/s tezlik bilan necha "
       "sekundda uzatiladi?")
assert 640 * 480 * 9 / 8 / 1024 == 337.5
V(1358, 337.5, "1.2.2.05", "medium", "512 rang → 9 bit; 640 · 480 · 9 = 2 764 800 bit = 345 600 bayt = 337,5 KB.")
assert math.ceil(math.log2(43)) * 40 // 8 == 30
V(1359, 30, "1.2.2.10", "medium", "43 ta raqam → 6 bit (2⁶ = 64); 40 · 6 = 240 bit = 30 bayt.")
assert math.ceil(33 * 4 / 8) * 20 == 340
V(1360, 340, "1.2.2.10", "hard", "9 belgi → 4 bit; 33 · 4 = 132 bit → 17 bayt; 20 · 17 = 340 bayt.")
assert int((48 * 1024 * 8 / 6) ** 0.5) == 256
V(1361, 256, "1.2.2.05", "hard", "64 rang → 6 bit; 48 KB = 393 216 bit; : 6 = 65 536 piksel = 256 · 256.", tur=2)
K(1362, "1.2.3.01", 2, "medium", "MAKTAB da 5 xil harf → 3 bit. Alifbo tartibida A=000, B=001, K=010, M=011, T=100.")
assert 3 ** 3 >= 18 > 3 ** 2
K(1363, "1.2.3.06", 0, "easy", "3 holatli lampochka: 3² = 9 < 18 ≤ 27 = 3³ → 3 ta.")
V(1365, 5 ** 3, "1.2.3.06", "easy", "Har lampochka 5 rangdan biri: 5³ = 125.")
V(1367, 3 ** 5, "1.2.3.06", "easy", "Har daqiqada 3 holat, 5 daqiqa: 3⁵ = 243.")
V(1369, 1024 * 1024 * 4 // 8 // 1024, "1.2.2.05", "easy", "16 rang → 4 bit; 1024 · 1024 · 4 bit = 524 288 bayt = 512 KB.")
K(1370, "1.2.3.04", 0, "hard", "Kodlar 0, 10, 1110, 11110, 11111. «11» — 11111 ning boshlanishi; 3 bitli 110 hech biriga to‘qnashmaydi.")

# --- Palitra: eng ko'p ranglar soni ---
for i, (px, kb) in {1371: (600 * 1000, 250), 1372: (600 * 400, 120), 1373: (600 * 450, 90), 1374: (640 * 480, 320),
                    1375: (320 * 240, 80), 1376: (640 * 480, 240)}.items():
    n, bits = colors_for(px, kb)
    V(i, n, "1.2.2.05", "hard", f"{kb} KB = {kb * 8192} bit; : {px} piksel ≈ {kb * 8192 / px:.2f} → piksel uchun {bits} bit; "
                                f"2^{bits} = {n} rang.", tur=2)

# --- Tovush, video, Unicode ---
V(1377, 16 * 24000 * 480 // 8 // 1024, "1.2.2.07", "medium", "16 · 24 000 · 480 s = 184 320 000 bit = 23 040 000 bayt = 22 500 KB.")
V(1378, 3, "1.1.04", "easy", "Har belgi 1 baytga ko‘payadi: 3072 bayt = 3 KB.")
V(1379, 7 * 30, "1.2.2.10", "medium", "112 → 7 bit (2⁷ = 128); 30 · 7 = 210 bit.")
V(1380, math.ceil(25 * 4 / 8) * 15, "1.2.2.10", "hard", "9 belgi → 4 bit; 25 · 4 = 100 bit → 13 bayt; 15 · 13 = 195 bayt.")
V(1381, 2 ** (40 * 8192 // (160 * 256)), "1.2.2.05", "medium", "160 · 256 = 40 960 piksel; 40 KB = 327 680 bit; : 40 960 = 8 bit → 256 rang.", tur=2)
K(1382, "1.2.3.06", 1, "easy", "3² = 9 < 18 ≤ 27 = 3³ → 3 ta lampochka.")
V(1383, 480 // 8, "1.1.04", "medium", "Har belgi 8 bitga kamaydi: 480 : 8 = 60 belgi.")
V(1384, 20, "1.1.04", "easy", "Har belgi 2 baytdan 1 baytga: 20 bayt kamaydi.")
V(1385, 16 * 16000 * 960 // 8 // 1024, "1.2.2.07", "medium", "16 · 16 000 · 960 s = 245 760 000 bit = 30 000 KB.")
V(1386, 1024 * 960 * 2 * 32 * 480 // 1024 // 1024, "1.2.2.08", "hard",
  "65 536 rang → 16 bit (2 bayt). Kadr: 1024 · 960 · 2 = 1 966 080 bayt = 1,875 MB; 1,875 · 32 · 480 = 28 800 MB.")
pieces = round(1024 / 1.5 * 60 * 2 * 32000 * 16 / 8 / 1024 / 1024 * 0.2 / 20)
V(1388, pieces, "1.2.2.07", "hard", "Davomiylik 1024 : 1,5 ≈ 682,7 min. Oqim 2 · 32 000 · 16 bit/s = 128 000 bayt/s. Hajm ≈ 4998 MB, "
                                   f"siqilgandan keyin 20% ≈ 1000 MB; : 20 = {pieces} bo‘lak.")
V(1390, round(16 * 48000 * 120 / 8 / 1024 / 1024), "1.2.2.07", "medium", "16 · 48 000 · 120 = 92 160 000 bit ≈ 10,99 MB ≈ 11.")
V(1391, round(24 * 2 * 22000 * 120 / 8 / 1024 / 1024), "1.2.2.07", "medium", "24 · 2 · 22 000 · 120 = 126 720 000 bit ≈ 15,1 MB.")
t = 8 * 1024 * 1024 / (32 * 16000)
V(1392, min((30, 10, 50, 75), key=lambda x: abs(x - t)), "1.2.2.07", "hard", f"1 MB = 8 388 608 bit; : (32 · 16 000) ≈ {t:.1f} s → eng yaqini 10 s.")
m = 48 * 8 * 1024 * 1024 / (24 * 4 * 16000) / 60
V(1393, round(m), "1.2.2.07", "hard", f"48 MB = 402 653 184 bit; : (24 · 4 · 16 000) ≈ 262 s ≈ {m:.1f} min → 4 minut.")
pieces2 = round(1024 / 1.5 * 60 * 2 * 48000 * 24 / 8 / 1024 / 1024 * 0.16 / 15)
V(1394, pieces2, "1.2.2.07", "hard", "682,7 min · 60 · 288 000 bayt/s ≈ 11 250 MB; 16% i ≈ 1800 MB; : 15 = 120 bo‘lak.")

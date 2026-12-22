"""Kurs 1-darsi uy vazifalari: axborot hajmi, uzatish tezligi, kombinatorika, kompyuter savodxonligi."""
from ys_yordam import K, num

# --- 1-vazifa: hajm va tezlik (ochiq) ---
s = "O‘zbekiston – mustaqil davlat"
K(0, "1.2.2.03", num(696 * 1024 // len(s)), "medium",
  f"696 KB = 696 · 1024 = 712 704 bayt. Iborada {len(s)} belgi (har biri 1 bayt): 712 704 : {len(s)} = {696 * 1024 // len(s)}.",
  hint="Nechta marta — sonni kiriting")
K(1, "1.2.2.09", num(4 * 1024 * 1024 / 128), "easy", "4 GB = 4 · 1024 · 1024 KB = 4 194 304 KB; 4 194 304 : 128 = 32 768 s.",
  text="4 GB axborot 128 Kbayt/s tezlik bilan necha sekundda uzatiladi?")
K(2, "1.2.2.09", 0, "medium", opts=[num(120 * 32 * 16 / 1024 / 25), "19,2", "4,8", "24"], why=
  "Hajm: 120 · 32 · 16 = 61 440 bayt = 60 KB. Vaqt: 60 : 25 = 2,4 s.",
  text="Kitobda 120 sahifa, har sahifada 32 satr, har satrda 16 belgi (1 belgi — 1 bayt). Kitob 25 Kbayt/s tezlik bilan "
       "necha sekundda uzatiladi?")
K(3, "1.2.2.09", num(1024 / 256), "easy", "Tezlik = hajm : vaqt = 1024 Mbayt : 256 s = 4 Mbayt/s.",
  text="1024 Mbayt axborot 256 sekundda uzatildi. Uzatish tezligi necha Mbayt/s?")
code = "100110101101101110011100"
nib = [code[i:i + 4] for i in range(0, len(code), 4)]
K(6, "1.1.04", num(sum(nib.count(x) // 2 for x in set(nib))), "medium",
  f"Yarim bayt — 4 bit: {' '.join(nib)} → {', '.join(hex(int(x, 2))[2:].upper() for x in nib)}. Ikki marta takrorlangan belgi — "
  "bitta juft.", text=f"O‘quvchi maxfiy so‘zni yarim baytlarda (har belgi 4 bit) kodladi: {code}. So‘zda necha juft bir xil belgi bor?")
b = "11100111101100010101111001000111100100010000100001000100"
K(7, "1.1.05", num(len(b) // 8), "easy", f"Bitlar soni {len(b)}; 1 bayt = 8 bit: {len(b)} : 8 = {len(b) // 8} bayt.",
  text=f"Ikkilik kodda berilgan axborot hajmi necha bayt: {b}")
K(8, "4.1.1.04", 0, "medium", "Maximum guruhida ≤ 18 yoki ≥ 22 o‘quvchi: jami ≤ 36 yoki ≥ 40. Variantlardan faqat 44 mos.")
K(9, "1.2.3.06", "24", "medium", "To‘rt xil raqamni joylashtirish (o‘rin almashtirish): 4! = 4 · 3 · 2 · 1 = 24.",
  text="Kodli qulf 4 xonali; koddagi raqamlar 1, 4, 6, 8 ekani (har biri bir marta) ma’lum, tartibi esa yo‘q. Nechta kombinatsiyani "
       "tekshirish kerak?")
s2 = "Informatika – bu axborotlarni qayta ishlovchi fan"
K(12, "1.2.2.03", num(147 * 1024 * 1024 // len(s2)), "hard",
  f"147 Mbayt = 147 · 1024 · 1024 = {147 * 1024 * 1024} bayt; iborada {len(s2)} belgi. Butun qismi: {147 * 1024 * 1024 // len(s2)}.",
  text=f"Diskka 147 Mbayt axborot sig‘adi. «{s2}» iborasini (har belgi 1 bayt) diskka necha marta to‘liq yozish mumkin?")
K(13, "1.2.2.09", num(800 * 96 * 128 / 1024 / 40), "medium", "800 · 96 · 128 = 9 830 400 bayt = 9600 KB; 9600 : 40 = 240 s.",
  text="Kitobda 800 sahifa, har sahifada 96 satr, har satrda 128 belgi (1 belgi — 1 bayt). Kitob 40 KB/s tezlik bilan necha "
       "sekundda uzatiladi?")
K(14, "1.2.2.09", 2, "hard", opts=["54", "13,5", num(750 * 32 * 72 / 1024 / 250), "67,5"], why="750 · 32 · 72 = 1 728 000 bayt = 1687,5 KB; 1687,5 : 250 = 6,75 s.",
  text="Kitobda 750 sahifa, har sahifada 32 satr, har satrda 72 belgi (1 belgi — 1 bayt). Kitob 250 KB/s tezlik bilan necha "
       "sekundda uzatiladi?")

# --- 2-vazifa: ADSL (variantli) ---
K(15, "1.2.2.09", 2, "easy", "625 KB = 625 · 1024 · 8 = 5 120 000 bit; 5 120 000 : 128 000 = 40 s.")
K(16, "1.2.2.09", 3, "easy", "1 024 000 · 5 = 5 120 000 bit = 640 000 bayt = 625 KB.")
K(17, "1.2.2.09", 1, "easy", "500 · 1024 · 8 = 4 096 000 bit; 4 096 000 : 128 000 = 32 s.")
K(18, "1.2.2.09", 2, "medium", "256 000 · 120 = 30 720 000 bit = 3 840 000 bayt = 3750 KB.")
K(19, "1.2.2.09", 0, "hard", "30 MB = 245 760 Kbit. 256 Kbit/s da 960 s, 128 Kbit/s da 1920 s; jami 2880 s = 48 min.")
K(20, "1.2.2.09", 1, "hard", "1200 MB = 9600 Mbit. T/3 · 60 + 2T/3 · 90 = 80T = 9600 → T = 120 s = 2 min.")
K(21, "1.2.2.09", 0, "hard", "60 MB (480 Mbit) : 2 = 240 s; 360 MB : 8 MB/s = 45 s; 180 MB (1440 Mbit) : 24 = 60 s; jami 345 s.")
K(22, "1.2.2.09", 3, "easy", "225 · 1024 · 8 = 1 843 200 bit; 1 843 200 : 14 400 = 128 s.")

# --- 3-vazifa: arxivlab uzatish (ЕГЭ 7). PDF da daraja yo'qolgan: «218 bit» = 2^18 bit/s. Variantlar kod bilan. ---
ARX = {23: (10, 18, 30, 7, 1), 24: (5, 18, 20, 7, 1), 25: (10, 18, 25, 8, 2), 26: (20, 20, 20, 5, 1), 27: (12, 20, 25, 22, 2),
       28: (15, 20, 20, 18, 2), 29: (30, 22, 90, 16, 2), 30: (12, 21, 75, 13, 3), 31: (16, 21, 25, 12, 3), 32: (10, 23, 70, 15, 2)}
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
for i, (mb, k, pct, c, d_) in ARX.items():
    tb = mb * 2 ** (23 - k)                      # MB · 2^23 bit : 2^k bit/s
    ta = c + d_ + tb * pct / 100
    assert ta == int(ta)
    ta = int(ta)
    win, diff = ("A", tb - ta) if ta < tb else ("B", ta - tb)
    lose = "B" if win == "A" else "A"
    opts = [f"{win}, {diff} s tezroq", f"{lose}, {diff} s tezroq", f"{win}, {abs(diff - c - d_) or diff + 1} s tezroq",
            f"{win}, {diff + c} s tezroq"]
    K(i, "1.2.2.09", 0, "hard",
      f"B: {mb} MB = {mb}·2²³ bit, vaqt {mb}·2²³ : 2{str(k).translate(SUP)} = {tb} s. A: siqish {c} s + uzatish {pct}% · {tb} = "
      f"{tb * pct // 100} s + ochish {d_} s = {ta} s. Farq {diff} s.",
      text=f"{mb} MB hujjatni ikki usulda uzatish mumkin: A) arxivlab (siqish {c} s, arxiv hajmi aslining {pct}% i), uzatib, "
           f"ochish ({d_} s); B) arxivsiz to‘g‘ridan-to‘g‘ri uzatish. Kanal tezligi 2{str(k).translate(SUP)} bit/s. Qaysi usul va "
           "necha sekund tezroq?", opts=opts)

# --- 4-vazifa: kombinatorika (ЕГЭ 8) ---
K(33, "1.2.3.06", 1, "easy", "Har o‘ringa 4 harf: 4³ = 64.")
K(34, "1.2.3.08", 0, "medium", "3 + 3² + 3³ + 3⁴ = 3 + 9 + 27 + 81 = 120.")
K(35, "1.2.3.08", 2, "medium", "4⁵ + 4⁶ = 1024 + 4096 = 5120.")
K(36, "1.2.3.08", 3, "easy", "4 + 16 + 64 = 84.")
K(37, "1.2.1b.02", 2, "hard",
  "Yig‘indilar 11 va 15: a + b = 11, b + c = 15 (yoki aksincha). Eng kichik a: a = 2, b = 9, c = 6 → 296.",
  text="Mashina uch xonali sonni oladi: 1- va 2-raqamlar yig‘indisi hamda 2- va 3-raqamlar yig‘indisini o‘sish tartibida "
       "yonma-yon yozadi (misol: 348 → 7 va 12 → 712). Natija 1115 bo‘ladigan eng kichik sonni toping.",
  opts=["387", "478", "296", "175"])
K(40, "1.2.3.07", 1, "medium", "1-o‘ringa undosh (B yoki C) — 2 usul, qolgan 5 o‘ringa 3 tadan: 2 · 3⁵ = 486.")
K(41, "1.2.3.07", 2, "hard", "A ning o‘rni — 5 usul, qolgan 4 o‘ringa B, C, D: 5 · 3⁴ = 405.")
K(42, "1.2.3.07", 0, "hard", "A ning o‘rni — 5 usul, qolgan 4 o‘ringa B, C: 5 · 2⁴ = 80.")
K(43, "1.2.3.07", 3, "hard", "X ning o‘rni — 5 usul, qolgan 4 o‘ringa A, B, C: 5 · 3⁴ = 405.")
K(44, "1.2.3.07", 1, "medium", "Birinchi va oxirgi harf belgilangan, o‘rtadagi 3 o‘ringa 6 tadan: 6³ = 216.")

# --- 5-vazifa: kompyuter savodxonligi ---
K(45, "2.2.1.01", 0, "easy", "Dasturiy ta’minot — kompyuterda vazifalarni bajaruvchi dasturlar.")
K(46, "2.2.1.03", 2, "easy", "Ikonka (belgi) — rasm va/yoki yozuvdan iborat tugma.")
K(47, "2.2.1.03", 3, "easy", "Ko‘rsatkich — sichqoncha qayerdaligini bildiruvchi belgi; kursor — matn kiritiladigan joy.")
K(48, "6.1.02", 1, "easy", "Kursor — miltillovchi belgi, matn shu joydan kiritiladi.")
K(49, "6.1.02", 1, "easy", "Cut (kesish) — matn buferga olinadi va joyidan o‘chadi; Copy da joyida qoladi.")
K(50, "6.1.02", 0, "easy", "Clipboard (bufer) — kesilgan yoki nusxa olingan matn vaqtincha saqlanadigan joy.")
K(51, "6.1.01", 2, "easy", "Tasma (lenta) — oyna yuqorisidagi buyruqlar maydoni.")
K(52, "2.2.2.01", 3, "easy", "Qayta nomlash: fayl ustida o‘ng tugma → Rename (Переименовать).")
K(53, "8.2.01", 0, "easy", "Kanvas — chizish uchun sahifaga o‘xshash maydon.")
K(54, "8.2.01", 1, "easy", "Undo — oxirgi amalni bekor qiladi (Ctrl+Z).")
K(55, "8.2.02", 3, "easy", "Brush (cho‘tka) — bo‘yoq cho‘tkasiga o‘xshash chiziq chizadi.")
K(56, "8.2.02", 0, "easy", "Fill (to‘ldirish) — yopiq sohani bir rangga bo‘yaydi.")
K(57, "8.2.03", 2, "easy", "Select (belgilash) — tasvir qismini ajratib oladi.")
K(58, "8.2.01", 1, "easy", "Save as — fayl nomi va joyini tanlab saqlash (birinchi saqlashda ham).")
K(59, "6.2.2.01", 0, "easy", "Diagramma — sonli axborotning vizual ko‘rinishi.")
K(60, "6.2.2.01", 3, "easy", "Doiraviy diagramma — butun va uning ulushlari.")
K(62, "6.2.2.01", 0, "easy", "Piktogramma — so‘z o‘rniga tasvirlar bilan ko‘rsatilgan grafik.")
K(63, "6.2.2.02", 1, "easy", "Ustunli diagrammada toifalar gorizontal o‘q bo‘ylab joylashadi.")
K(64, "6.2.2.02", 3, "easy", "Legenda — har rang yoki bo‘lak nimani bildirishini ko‘rsatadi.")

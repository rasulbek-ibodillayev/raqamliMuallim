"""Kurs 15-darsi: zararli dasturlar va protokollar, MS Access (validatsiya, shartlar, LIKE), mulohaza mantiqi.
Rasmli bog'lanish sxemalari, jadval rasmlari, ikki ustunli aralashgan 3-vazifa va kesilgan variantli savollar olinmagan."""
from ys_yordam import K

K(381, "11.1.02", 1, "medium", "Bajariluvchi (ijro) fayllar: .exe, .bat, .com, .vbs, .reg, .msi, .pif, .pl, .php — ehtiyotkorlik kerak.")
K(383, "11.1.02", 1, "medium", "Rutkit — xakerga kompyuterni to‘liq (administrator darajasida) boshqarish imkonini yashirin beradi.")
K(384, "9.2.1.06", 0, "easy", "Ma’lumot va dasturlar internetdagi serverlarda — bulutli xizmatlar.")
K(386, "9.2.2.05", 2, "easy", "Netiquette (network + etiquette) — tarmoq odobi (axloqi).")
K(387, "9.1.1.06", 3, "medium", "Paket analizatori (sniffer) tarmoqdagi paketlarni ushlab tahlil qiladi.")
K(389, "9.1.1.06", 0, "easy", "Gipermatn uzatish protokoli — HTTP.")
K(390, "9.1.1.06", 3, "easy", "Veb-sahifalarni uzatish usulini belgilovchi protokol — HTTP.")
K(391, "9.1.1.06", 1, "easy", "HTTPS — shifrlangan (himoyalangan) ulanish orqali HTTP.")
K(393, "9.1.1.06", 0, "easy", "Simple Mail Transfer Protocol — SMTP.")
K(394, "9.1.1.06", 1, "easy", "File Transfer Protocol — FTP.")
K(395, "11.1.05", 3, "medium", "SSL — ma’lumotni shifrlab himoyalash protokoli (HTTPS asosida).")

# --- MS Access ---
K(397, "7.1.03", 3, "medium", "Qoida «4-10» yoki «9-12» yoki «14+» qiymatlaridan birini qabul qiladi — «9-12».")
K(398, "7.1.07", 3, "medium", "Sanadan oldin — «<» belgisi: < 01.01.2022 (shu kunning o‘zi kirmaydi).")
K(401, "7.1.04", 3, "easy", "Boshqa jadval bilan bog‘lovchi kalit — tashqi kalit (Foreign key).")
K(402, "7.1.02", 3, "medium", "Oddiy (yassi) faylli baza — bitta jadval, ustun va qatorlar, boshqa jadvallar bilan bog‘lanmaydi: 1, 3, 4.",
  text="Oddiy yozuvli (yassi) ma’lumotlar bazasi haqida to‘g‘ri fikrlarni belgilang: 1) boshqa jadvallar bilan bog‘lanmaydi; 2) bir nechta "
       "jadvaldan tashkil topadi; 3) ustun va qatorlardan iborat; 4) faqat bitta jadvaldan iborat.",
  opts=["1, 2, 3", "2, 3, 4", "2, 3", "1, 3, 4"])
K(407, "7.1.03", 0, "easy", "«+998…» — «+» belgili, hisoblash uchun emas: matnli tur (Short Text).")
K(408, "7.1.07", 1, "easy", "Ikkala shart bajarilishi — AND.")
K(409, "7.1.07", 2, "medium", "*ia* — ichida «ia» bor: Columbia, Russia, Australia — 3 ta.")
K(419, "7.1.01", 1, "medium", "Ma’lumotlar bazasi haqidagi ma’lumotlar (metama’lumotlar) — ma’lumotlar lug‘ati.")
K(410, "3.1.1.02", 1, "medium",
  "Shart: «13 yosh» YOKI «informatikani yoqtiradi». 1) 13 yosh — ha; 2) informatikani yoqtiradi — ha; 3) ikkalasi ham yo‘q — yo‘q.",
  text="«Agar 13 yoshda bo‘lsangiz yoki informatikani yoqtirsangiz, informatikadan besh olasiz.» Shu qoida bo‘yicha javob bering: 1) 13 yosh va "
       "matematikani yoqtiradi; 2) 12 yosh va informatikani yoqtiradi; 3) 12 yosh va matematikani yoqtiradi. Besh oladimi?",
  opts=["1 – ha, 2 – yo‘q, 3 – ha", "1 – ha, 2 – ha, 3 – yo‘q", "1 – yo‘q, 2 – yo‘q, 3 – ha", "1 – yo‘q, 2 – ha, 3 – ha"])

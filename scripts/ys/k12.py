"""Kurs 12–13-darslari: xotira qurilmalari, tarmoq, brauzer xavfsizligi, avtomatik kiritish, sanoq sistemalari va kombinatorika.
Paint / Paint.NET rasmli savollari, variantlari harfsiz yoki kesilgan savollar va o'quv rejasidan tashqari (GIS, ANPR) olinmagan."""
from ys_yordam import K, num

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def w(s, b):
    return f"{s}{str(b).translate(SUB)}"


# --- Xotira qurilmalari ---
K(241, "2.1.04", 1, "easy", "CD-R / DVD-R (Recordable) — bir marta yoziladi.")
K(242, "2.1.04", 1, "easy", "RW (ReWritable) — ko‘p marta qayta yoziladi.")
K(243, "2.1.04", 2, "easy", "Blu-ray — katta sig‘im (25 Gbayt+), yuqori aniqlikdagi video uchun.")
K(244, "2.1.04", 1, "medium", "Xotira kartalari (flesh) harakatlanuvchi qismsiz — mexanik shikastga chidamli.")
K(245, "2.1.04", 2, "medium", "Kamchilik: elektr yoki elektron shikast butun kartani o‘qib bo‘lmaydigan qilishi mumkin.")
K(249, "2.1.04", 1, "easy", "Variantlardan eng katta sig‘im — portativ qattiq disk (terabaytlar).")
K(250, "2.1.04", 3, "easy", "ROM (faqat o‘qish) disklarga yozib bo‘lmaydi.")

# --- Tarmoq ---
K(251, "9.1.1.02", 0, "easy", "Mintaqaviy (keng hududli) tarmoq — WAN.")
K(252, "9.1.1.05", 2, "easy", "WLAN — simsiz lokal tarmoq (radio yoki infraqizil signal).")
K(254, "9.1.1.02", 3, "easy", "Tashkilot ichidagi xususiy tarmoq — intranet.")
K(277, "9.2.1.01", 2, "easy", "Internet orqali ovozli aloqa — VoIP (Voice over IP).")
K(278, "6.1.10", 1, "easy", "Varaqning ikki tomoniga avtomatik chop etish — dupleks.")
K(279, "8.1.05", 2, "medium", "Multfilm va effektlar uchun kompyuter tasvirlari — CGI (Computer-generated imagery).")
K(280, "9.2.2.01", 0, "easy", "Cookie — sayt brauzer orqali kompyuterga saqlaydigan kichik ma’lumot.")
K(284, "2.1.05", 1, "medium", "Avtomatik kiritish: MICR (magnit siyoh), OMR (belgilarni o‘qish), RFID, OCR.")
K(288, "7.1.03", 1, "easy", "Kiritilayotgan ma’lumotni tekshirish qoidalari — validatsiya.")
K(289, "9.2.1.01", 2, "easy", "Tez-tez beriladigan savollar — FAQ.")
K(292, "9.2.2.01", 2, "easy", "InPrivate (inkognito) — seans tarixi, cookie saqlanmaydi.")
K(294, "9.2.2.01", 2, "easy", "Qalqib chiquvchi reklamalarni Pop-up bloker to‘xtatadi.")

# --- Sanoq sistemalari va kombinatorika (ochiq) ---
for i, (a, b, c) in {305: ("10101010", "250", "7"), 307: ("10101110", "256", "A")}.items():
    v = int(a, 2) - int(b, 8) + int(c, 16)
    K(i, "1.2.1a.09", num(v), "medium", f"{w(a, 2)} = {int(a, 2)}, {w(b, 8)} = {int(b, 8)}, {w(c, 16)} = {int(c, 16)}: natija {v}.",
      text=f"{w(a, 2)} − {w(b, 8)} + {w(c, 16)} = ?₁₀")
K(308, "1.2.1a.07", str(bin(0x777).count("1")), "easy", "777₁₆ = 0111 0111 0111₂ — 9 ta bir.", text="777₁₆ sonining ikkilik yozuvida nechta bir bor?", tur=0)
best = next(n for n in range(0o1000, 0o10000) if bin(n).count("1") == 5)
K(309, "1.2.1a.05", oct(best)[2:], "hard", f"Eng kichik to‘rt xonali sakkizlik son 1000₈ = 001 000 000 000₂. Beshta bir bo‘lishi uchun o‘ng uchlikka "
                                         f"111, keyingisiga 001: {oct(best)[2:]}₈.",
  text="Ikkilik yozuvida aynan 5 ta bir bo‘lgan eng kichik to‘rt xonali sakkizlik sonni toping.")
K(310, "1.2.1a.09", str(948 % 11), "easy", "Oxirgi raqam — 11 ga bo‘lishdagi qoldiq: 948 = 11 · 86 + 2.", text="948₁₀ sonining 11 lik yozuvidagi oxirgi raqam?")
K(311, "1.2.3.07", num(2 * 3 ** 4), "medium", "1-o‘ringa unli (A yoki E) — 2 usul, qolgan 4 o‘ringa 3 tadan: 2 · 3⁴ = 162.",
  text="A, B, E harflaridan unli bilan boshlanuvchi 5 harfli nechta so‘z tuzish mumkin (harflar takrorlanishi mumkin)?")
K(312, "1.2.3.07", num(2 * 2 * 4 ** 3), "medium", "Boshi unli (A, E) — 2, oxiri undosh (B, F) — 2, o‘rtadagi 3 o‘ringa 4 tadan: 2 · 2 · 4³ = 256.",
  text="A, B, E, F harflaridan unli bilan boshlanib undosh bilan tugaydigan 5 harfli nechta so‘z bor?")
K(313, "1.2.3.07", num(2 * 2 * 3 ** 4), "medium", "Boshi va oxiri undosh (M, N) — 2 · 2, o‘rtadagi 4 o‘ringa 3 tadan: 4 · 81 = 324.",
  text="M, N, O harflaridan undosh bilan boshlanib undosh bilan tugaydigan 6 harfli nechta so‘z bor?")
K(314, "1.2.3.08", num(2 ** 4 + 2 ** 5), "easy", "2⁴ + 2⁵ = 16 + 32 = 48.",
  text="Morze kodi nuqta va tiredan iborat. 4 yoki 5 signalli kodlar bilan nechta belgini kodlash mumkin?")
K(315, "1.2.3.08", num(sum(2 ** k for k in range(1, 6))), "medium", "2 + 4 + 8 + 16 + 32 = 62.",
  text="Morze kodi nuqta va tiredan iborat. Beshtadan ko‘p bo‘lmagan signalli kodlar bilan nechta belgini kodlash mumkin?")

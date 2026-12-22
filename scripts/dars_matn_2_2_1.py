"""2.2.1 Dasturiy ta'minot va operatsion tizimlar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Kompyuter ta’minoti", """
Kompyuter ikki turdagi ta’minotdan iborat:
- **Texnik ta’minot (hardware)** — qurilmalar: protsessor, xotira, monitor va hokazo.
- **Dasturiy ta’minot (software)** — kompyuterda ishlaydigan dasturlar majmui.

Dasturiy ta’minot uch sinfga bo‘linadi.
"""),
    MM("Dasturiy ta’minot sinflari", """
flowchart TD
  D["Dasturiy ta’minot"] --> S["Tizimli"]
  D --> A["Amaliy"]
  D --> U["Dasturlash tizimlari<br/>(instrumental)"]
  S --> S1["operatsion tizim, drayverlar,<br/>utilitalar, antiviruslar"]
  A --> A1["Word, Excel, brauzer,<br/>o‘yinlar, grafik muharrirlar"]
  U --> U1["Python, kompilyatorlar,<br/>dasturlash muhitlari"]
""", "Dasturiy ta’minot uch sinfi: tizimli (OT, drayverlar, utilitalar), amaliy (Word, Excel, brauzer) va dasturlash tizimlari (kompilyatorlar, muhitlar)"),
    T("Sinflarni farqlash", """
- **Tizimli** dasturlar kompyuterning o‘zini boshqaradi va unga xizmat ko‘rsatadi. Eng muhimi — **operatsion tizim**: u kompyuter resurslari va qurilmalarini boshqaradi.
- **Amaliy** dasturlar foydalanuvchining aniq vazifasini hal qiladi: matn yozish (Word), hisob-kitob (Excel), rasm chizish.
- **Dasturlash tizimlari** yangi dasturlar yaratish uchun xizmat qiladi.
"""),
    C("Attestatsiyada diqqat", """
Antivirus va arxivator — **tizimli** (xizmatchi) dasturlar, Word va Excel — **amaliy**. «Ta’minot necha turga bo‘linadi?» — **texnik va dasturiy**.
"""),
]

D02 = [
    T("Operatsion tizim vazifalari", """
**Operatsion tizim (OT)** — kompyuter yoqilganda yuklanadigan va foydalanuvchi, dasturlar hamda qurilmalar orasida vositachilik qiladigan dasturlar majmui. Vazifalari:
- protsessor, xotira va qurilmalarni boshqarish;
- fayllar bilan ishlash (fayl tizimi);
- dasturlarni ishga tushirish;
- foydalanuvchi interfeysi va himoya (foydalanuvchilar, huquqlar).
"""),
    T("Yuklanish tartibi va huquqlar", """
Kompyuter yoqilganda avval **BIOS** (UEFI) ishga tushadi: u qurilmalarni tekshiradi va diskdan **operatsion tizimni yuklaydi**.

- **Autentifikatsiya** — foydalanuvchining shaxsini tasdiqlash (login va parol).
- **Avtorizatsiya** — foydalanuvchiga tizim tomonidan berilgan **huquqlar majmui** (qaysi fayllarni ko‘ra yoki o‘zgartira oladi).
"""),
    TB("Operatsion tizimlar", ["OT", "Qayerda"], [
        ["Windows", "shaxsiy kompyuterlar"], ["Linux (Ubuntu va boshqalar)", "serverlar, kompyuterlar; ochiq kodli"],
        ["macOS", "Apple kompyuterlari"], ["Android, iOS", "smartfon va planshetlar"],
    ]),
    C("Attestatsiyada diqqat", """
**Autentifikatsiya** — «kimsiz?» (tekshirish), **avtorizatsiya** — «nimaga ruxsat?» (huquqlar). Kompyuter yoqilganda birinchi — **BIOS**, undan keyin OT.
"""),
]

D03 = [
    T("Windows interfeysi elementlari", """
- **Ish stoli** — tizim yuklangandan keyingi asosiy ekran; unda belgilar (yorliqlar) joylashadi.
- **Vazifalar paneli** — ekranning pastki qismidagi panel: unda **Pusk (Пуск)** tugmasi, ochiq dasturlar va bildirishnomalar sohasi (soat, til) bor.
- **Yorliq** — dastur yoki faylga havola (burchagida kichik o‘q bor); uni o‘chirsangiz, faylning o‘zi o‘chmaydi.
- **Kontekst menyu** — sichqonchaning o‘ng tugmasi bilan ochiladi.
"""),
    T("Oyna tuzilishi", """
- **Sarlavha satri** — oynaning yuqori qismi, dastur yoki hujjat nomi yoziladi.
- Sarlavha satrining **o‘ng yuqori burchagida** uchta tugma: **yig‘ish** (—), **yoyish/tiklash** (□), **yopish** (×).
- Menyu satri yoki lenta, asboblar paneli, ish sohasi, holat satri (pastda), aylantirish chiziqlari.
"""),
    C("Attestatsiyada diqqat", """
Pusk tugmasi — **vazifalar panelida**. Yopish/yoyish/yig‘ish tugmalari — **sarlavha satrining o‘ng yuqori burchagida**.
"""),
]

D04 = [
    T("Disklar va fayl tizimlari", """
Windows’da har bir disk (yoki disk bo‘limi) **lotin harfi va ikki nuqta** bilan nomlanadi:
- **C:** — odatda Windows o‘rnatilgan tizim diski;
- D:, E:, … — qo‘shimcha disklar, flesh xotira, DVD.

**Fayl tizimi** — diskda fayllarni joylashtirish va saqlash usuli. Windows’ning asosiy fayl tizimi — **NTFS**; flesh xotiralarda **FAT32** va **exFAT** ko‘p uchraydi. FAT32 da bitta fayl 4 Gbaytdan katta bo‘la olmaydi.
"""),
    T("Mulohazalarni tekshirish", """
Attestatsiyada bir nechta mulohazaning to‘g‘riligi so‘raladi. Ko‘p uchraydiganlari:
- 1-avlod EHM ning asosi — **elektron lampalar** (yarimo‘tkazgichlar emas) → noto‘g‘ri.
- BIOS yuklangach birinchi ishga tushadigan dasturiy ta’minot — **operatsion tizim** → to‘g‘ri.
- Tezkor xotira elektr o‘chganda ma’lumotni saqlaydi → noto‘g‘ri.
"""),
    C("Attestatsiyada diqqat", """
Har bir mulohazani alohida tekshiring va javobni ketma-ketlik bilan yozing. Bitta so‘z (lampa ↔ tranzistor, saqlaydi ↔ o‘chadi) butun mulohazani noto‘g‘ri qiladi.
"""),
]

D05 = [
    T("Xizmatchi dasturlar (utilitalar)", """
- **Defragmentatsiya** — fayllarning diskda tarqalib ketgan bo‘laklarini yonma-yon joylashtiradi; disk tezroq ishlaydi.
- **Diskni tozalash** — vaqtinchalik va keraksiz fayllarni o‘chiradi.
- **Diskni tekshirish** — xato sektorlarni topadi.
- **Arxivatorlar** (WinRAR, 7-Zip) — fayllarni siqadi.
- **Antiviruslar** — zararli dasturlarni aniqlaydi va yo‘q qiladi.
"""),
    T("Defragmentatsiya masalasi", """
Fragmentatsiyada bitta faylning bo‘laklari diskning turli joylarida turadi. Defragmentatsiyadan keyin har bir faylning bo‘laklari **ketma-ket** joylashadi, fayllar esa diskdagi **birinchi uchrash tartibida** keladi.

**Misol.** [C A B B A C D A C] → fayllar tartibi C, A, B, D; bo‘laklar soni C — 3, A — 3, B — 2, D — 1 → **C C C A A A B B D**.
"""),
    C("Attestatsiyada diqqat", """
Bo‘laklar sonini **sanab** tekshiring: natijadagi har bir harf soni boshlang‘ich holatdagi bilan teng bo‘lishi kerak. Fayllar tartibi — birinchi uchragan joyi bo‘yicha.
"""),
]

D06 = [
    TB("Litsenziya turlari", ["Tur", "Ma’nosi", "Misol"], [
        ["Commercial (tijorat)", "sotib olinadi", "Windows, MS Office"],
        ["Shareware (shartli bepul)", "sinov muddati yoki cheklangan imkoniyat, keyin to‘lov", "30 kunlik sinov versiyalari"],
        ["Freeware (bepul)", "tekin, lekin kodi yopiq", "ko‘p brauzerlar va pleyerlar"],
        ["Open source / GNU GPL", "bepul, kodi ochiq, o‘zgartirish mumkin", "Linux, LibreOffice"],
        ["Demo / Trial", "namoyish yoki sinov versiyasi", "o‘yinlarning demo versiyalari"],
    ]),
    T("Mualliflik huquqi", """
Dasturlar mualliflik huquqi bilan himoyalanadi. Litsenziyasiz (buzilgan) dasturdan foydalanish — qonunbuzarlik; bundan tashqari, bunday dasturlarda ko‘pincha zararli kod bo‘ladi.
"""),
    C("Attestatsiyada diqqat", """
«30 kun bepul, keyin to‘lov» — **shareware**. «Bepul, kodi yopiq» — **freeware**. «Bepul va kodi ochiq» — **open source**.
"""),
]

D07 = [
    TB("Windows tezkor tugmalari", ["Tugmalar", "Vazifa"], [
        ["Ctrl + C / Ctrl + X / Ctrl + V", "nusxa olish / qirqib olish / qo‘yish"],
        ["Ctrl + Z / Ctrl + Y", "amalni bekor qilish / bekor qilinganni qaytarish"],
        ["Ctrl + A", "hammasini belgilash"],
        ["F2", "fayl yoki papka nomini o‘zgartirish"],
        ["Delete / Shift + Delete", "savatga o‘chirish / butunlay o‘chirish"],
        ["Alt + F4", "faol oynani yopish"],
        ["Alt + Tab", "oynalar orasida o‘tish"],
        ["Win + D", "barcha oynalarni yig‘ib, Ish stolini ko‘rsatish"],
        ["Win + E", "Provodnikni ochish"],
        ["Ctrl + Shift + Esc", "Vazifalar dispetcherini ochish"],
    ]),
    TB("Brauzer tugmalari", ["Tugmalar", "Vazifa"], [
        ["Ctrl + T / Ctrl + W", "yangi varaq / varaqni yopish"],
        ["F5", "sahifani yangilash"], ["Ctrl + F", "sahifadan qidirish"],
    ]),
    C("Attestatsiyada diqqat", """
**F2** — nomini o‘zgartirish, **F5** — yangilash. **Shift + Delete** faylni savatga tashlamaydi — butunlay o‘chiradi.
"""),
]

if __name__ == "__main__":
    yoz("2.2.1", [("2.2.1.01", D01), ("2.2.1.02", D02), ("2.2.1.03", D03), ("2.2.1.04", D04),
                  ("2.2.1.05", D05), ("2.2.1.06", D06), ("2.2.1.07", D07)])

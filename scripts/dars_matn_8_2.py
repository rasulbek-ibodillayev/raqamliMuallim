"""8.2 Paint grafik muharriri — dars matni (20.12)."""
from dars_matn_yordam import C, T, TB, yoz

D01 = [
    T("Paint va Paint.NET", """
**Paint** — Windows bilan birga keladigan oddiy rastr muharrir (fayllar: .png, .jpg, .bmp, .gif).

**Paint.NET** — bepul, kuchliroq rastr muharrir: **qatlamlar**, effektlar, tarix. O‘z formati — **.pdn** (qatlamlarni saqlaydi).
"""),
    TB("Paint.NET oynalari (panellar)", ["Tugma", "Panel"], [
        ["F5", "asboblar"], ["F6", "tarix (bekor qilingan amallar ro‘yxati)"], ["F7", "qatlamlar"], ["F8", "ranglar palitrasi"],
    ]),
    T("Asosiy amallar", """
Ctrl + N — yangi rasm; Ctrl + O — ochish; Ctrl + S — saqlash; Ctrl + Z — bekor qilish; Ctrl + R — o‘lchamni o‘zgartirish; Ctrl + Shift + R — xolst (kanva) o‘lchami.
"""),
    C("Attestatsiyada diqqat", """
Paint.NET fayli — **.pdn**. Panellar: F5 asboblar, F6 tarix, **F7 qatlamlar**, **F8 palitra**.
"""),
]

D02 = [
    TB("Chizish asboblari", ["Asbob", "Vazifa"], [
        ["Qalam", "1 piksel qalinlikdagi erkin chiziq"], ["Cho‘tka (kist)", "tanlangan qalinlik va uslubda erkin chiziq"],
        ["Chelak (заливка)", "yopiq sohani bir bosishda bo‘yaydi"], ["Gradient", "sohani bir rangdan ikkinchisiga silliq o‘tish bilan bo‘yaydi"],
        ["O‘chirg‘ich (ластик)", "rasmning keraksiz qismini o‘chiradi"], ["Shakllar", "to‘g‘ri chiziq, to‘rtburchak, ellips va boshqalar"],
        ["Sehrli tayoqcha", "o‘xshash rangdagi sohani belgilaydi"],
    ]),
    T("Asosiy va qo‘shimcha rang", """
Paint’da ikki rang tanlanadi: **asosiy** (chap tugma bilan chiziladi) va **qo‘shimcha / fon** (o‘ng tugma bilan). Shakllarda konturni asosiy, ichini qo‘shimcha rang bilan bo‘yash mumkin. Shift bosib chizilsa — kvadrat, doira, to‘g‘ri burchakli chiziq.
"""),
    C("Attestatsiyada diqqat", """
Chelak sohani **yopiq** bo‘lsagina to‘g‘ri bo‘yaydi: konturda bitta piksel tirqish bo‘lsa, rang tashqariga «oqib» chiqadi.
"""),
]

D03 = [
    T("Tanlash", """
- **To‘rtburchak tanlash** va **erkin (lasso) tanlash**;
- Ctrl + A — hammasini tanlash; Ctrl + D (Paint.NET) — tanlovni bekor qilish;
- tanlangan sohani ko‘chirish, nusxalash (Ctrl + C, Ctrl + V), kesish (Ctrl + X), **qirqish** (Обрезать по выделению — Ctrl + Shift + X).
"""),
    TB("O‘zgartirish turlari", ["Natija", "Amal"], [
        ["Rasm bir xil nisbatda kichraydi yoki kattalashadi", "tomonlar nisbatini saqlab o‘lchamni o‘zgartirish"],
        ["Rasm faqat eniga yoki bo‘yiga cho‘ziladi", "nisbatni saqlamasdan o‘lchamni o‘zgartirish"],
        ["Rasm og‘adi (parallelogramm)", "qiyshaytirish (наклон)"], ["Rasm ko‘zgudagidek teskari", "aks ettirish (gorizontal/vertikal)"],
        ["Rasm 90° yoki 180° buriladi", "burish (поворот)"], ["Rasmning chetlari olib tashlanadi", "qirqish (обрезка)"],
    ]),
    C("Attestatsiyada diqqat", """
«Cho‘zilmagan, lekin kichraygan» — **nisbat saqlangan**. Aks ettirish va burishni farqlang: 180° burilganda rasm ham chapga-o‘ngga, ham pastga-yuqoriga teskari bo‘ladi.
"""),
]

D04 = [
    T("Matn va qatlamlar", """
**Matn** asbobi rasmga yozuv qo‘shadi; Paint.NET da matn tasdiqlangach piksellarga aylanadi — keyin tahrirlab bo‘lmaydi.

**Qatlamlar** (F7) — shaffof plyonkalar: har birida rasmning alohida qismi. Qatlam qo‘shish — Ctrl + Shift + N, nusxa — Ctrl + Shift + D, birlashtirish — Ctrl + M. Qatlamning shaffofligi va aralashish rejimi sozlanadi.
"""),
    TB("Paint.NET effektlari", ["Natija", "Yo‘l"], [
        ["Rasm xiralashdi", "Эффекты → Размытие → Гауссово размытие"], ["Relyef (bo‘rtma) ko‘rinishi", "Эффекты → Стилизация → Барельеф"],
        ["Qalamda chizilgandek", "Эффекты → Художественные → Карандашный набросок"], ["Shovqin qo‘shildi", "Эффекты → Шум → Добавить шум"],
        ["Oq-qora", "Коррекция → Чёрно-белое (Ctrl + Shift + G)"], ["Negativ (inversiya)", "Коррекция → Инверсия цветов (Ctrl + Shift + I)"],
    ]),
    C("Attestatsiyada diqqat", """
Effektlar **Эффекты** menyusida, rang tuzatish — **Коррекция** menyusida. Xiralik — Размытие, bo‘rtma — Барельеф.
"""),
]

D05 = [
    TB("Paint.NET asboblari", ["Tavsif", "Asbob"], [
        ["Rasmdagi rangni namuna sifatida oladi", "pipetka"], ["Yopiq sohani tanlangan rang bilan to‘ldiradi", "to‘ldirish (chelak)"],
        ["Tasvir qismini kattalashtirib ko‘rsatadi", "lupa (masshtab)"], ["O‘xshash rangli sohani bir bosishda belgilaydi", "sehrli tayoqcha"],
        ["Rasm qismini boshqa joydan nusxalab qoplaydi", "shtamp (klonlash)"], ["Rangni boshqa rang bilan almashtiradi", "rang almashtirgich (перекрашивание)"],
        ["Rasmni ekranda suradi", "qo‘l (panorama)"],
    ]),
    T("Qanday aniqlash kerak", """
Asbob nomini uning **natijasiga** qarab toping: rang **olindi** — pipetka; soha **to‘ldirildi** — chelak; **ko‘rinish** kattalashdi (rasmning o‘zi emas) — lupa; **belgilandi** — tanlash asboblari.
"""),
    C("Attestatsiyada diqqat", """
Lupa rasmni **o‘zgartirmaydi**, faqat ko‘rinishni kattalashtiradi. Rasm o‘lchamini o‘zgartirish — Изображение → Изменить размер.
"""),
]

if __name__ == "__main__":
    yoz("8.2", [("8.2.01", D01), ("8.2.02", D02), ("8.2.03", D03), ("8.2.04", D04), ("8.2.05", D05)])

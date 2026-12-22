"""8.2 Paint va Paint.NET — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, M, add

QS = {
    "8.2.01": [
        M(0, "Paint.NET oynasi elementini vazifasi bilan moslashtiring.", [
            ("asboblar paneli", "chizish va tanlash asboblari"), ("palitra", "asosiy va qo‘shimcha rangni tanlash"),
            ("qatlamlar oynasi", "rasm qatlamlarini boshqarish"), ("jurnal (История)", "bajarilgan amallar ro‘yxati")],
            ["Har oyna nima bilan ishlashini eslang.", "Jurnal — amallarni orqaga qaytarish uchun."]),
        K(0, "Paint.NET da qaysi oynalarni ko‘rsatish/yashirish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["Инструменты", "Палитра", "Слои", "Формулы", "Слайды"], [0, 1, 2],
          ["Paint.NET oynalari: asboblar, jurnal, qatlamlar, palitra.", "Formulalar va slaydlar — boshqa dasturlarda."]),
    ],
    "8.2.02": [
        M(0, "Asbobni vazifasi bilan moslashtiring.", [
            ("to‘ldirish (chelak)", "yopiq sohani rang bilan to‘ldiradi"), ("gradient", "bir rangdan boshqasiga silliq o‘tish"),
            ("pipetka", "rasmdagi rangni tanlab oladi"), ("o‘chirg‘ich", "rasmning bir qismini o‘chiradi"), ("cho‘tka", "erkin chiziq chizadi")],
            ["Har asbob nomi vazifasini aytadi.", "Pipetka — rangni olish, gradient — rang o‘tishi."], difficulty="easy"),
        K(0, "Mukammal doira yoki kvadrat chizish uchun nima qilinadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["ellips asbobini tanlash (doira uchun)", "to‘rtburchak asbobini tanlash (kvadrat uchun)", "chizayotganda Shift tugmasini bosib turish",
           "Ctrl+Z bosish", "pipetkani tanlash"], [0, 1, 2],
          ["Shift tomonlar nisbatini teng saqlaydi.", "Ctrl+Z — bekor qilish, pipetka — rang olish."]),
    ],
    "8.2.03": [
        M(0, "Tahrirlash amalini natijasi bilan moslashtiring.", [
            ("tomonlar nisbatini saqlab o‘lchamni o‘zgartirish", "rasm bir xil nisbatda kichrayadi"),
            ("gorizontal aks ettirish", "chap va o‘ng tomon almashadi"), ("90° ga burish", "rasm yon tomonga aylanadi"),
            ("kesish (обрезка)", "tanlangan sohadan tashqarisi olib tashlanadi")],
            ["Har amal rasmga qanday ta’sir qilishini tasavvur qiling.", "Aks ettirish — ko‘zgudagidek."]),
        K(0, "Tanlash asboblari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["to‘rtburchak bilan tanlash", "lasso (erkin tanlash)", "sehrli tayoqcha (rang bo‘yicha)", "cho‘tka", "matn"], [0, 1, 2],
          ["Tanlash asboblari sohani belgilaydi.", "Cho‘tka va matn — chizish asboblari."]),
    ],
    "8.2.04": [
        M(0, "Natijani Paint.NET effekti bilan moslashtiring.", [
            ("rasm bo‘rtma (relyef) ko‘rinishiga keldi", "Эффекты → Стилизация → Барельеф"), ("rasm xiralashdi", "Эффекты → Размытие"),
            ("rasm qora-oq bo‘ldi", "Коррекция → Черно-белое"), ("ranglar teskarisiga o‘zgardi", "Коррекция → Инверсия цветов")],
            ["Effekt nomi natijani tavsiflaydi.", "Барельеф — bo‘rtma, Размытие — xiralash."]),
        K(0, "Qatlamlar bilan ishlashning afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["rasm qismlarini alohida tahrirlash", "qatlam shaffofligini o‘zgartirish", "qatlamni yashirish va qayta ko‘rsatish",
           "fayl hajmi har doim kamayadi", "qatlamlar faqat .jpg da saqlanadi"], [0, 1, 2],
          ["Qatlam — rasmning alohida «varag‘i».", "Qatlamlarni saqlash uchun .pdn kabi formatlar kerak, jpg ularni birlashtiradi."]),
    ],
    "8.2.05": [
        M(0, "Asbob tavsifini asbob nomi bilan moslashtiring.", [
            ("yopiq sohani tanlangan rang bilan to‘ldiradi", "to‘ldirish (chelak)"), ("bir xil rangli sohani tanlaydi", "sehrli tayoqcha"),
            ("rasmning bir qismini boshqa joyga nusxalaydi", "klonlash shtampi"), ("rasmga yozuv qo‘shadi", "matn (T)")],
            ["Tavsifdagi kalit so‘zga qarang.", "Shtamp — nusxalash, tayoqcha — rang bo‘yicha tanlash."]),
        K(0, "Qaysi asboblar rasmga rang qo‘shadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["cho‘tka", "qalam", "to‘ldirish", "lupa (masshtab)", "to‘rtburchak bilan tanlash"], [0, 1, 2],
          ["Chizish asboblari rang qo‘yadi.", "Lupa va tanlash rasmni o‘zgartirmaydi."]),
    ],
}

if __name__ == "__main__":
    add("8.2", QS)

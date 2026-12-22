"""6.3 MS PowerPoint — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, KX, M, add

QS = {
    "6.3.01": [
        M(0, "Amalni bajarish usuli bilan moslashtiring.", [
            ("yangi slayd qo‘shish", "Ctrl+M"), ("joriy slayd nusxasini qo‘shish", "Ctrl+D"), ("namoyishni boshidan boshlash", "F5"),
            ("namoyishni joriy slayddan boshlash", "Shift+F5"), ("yangi taqdimot yaratish", "Ctrl+N")],
            ["M — new slide, D — duplicate.", "F5 — boshidan, Shift+F5 — joriy slayddan."]),
        K(0, "PowerPoint ko‘rinish rejimlari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["Обычный", "Сортировщик слайдов", "Страницы заметок", "Разметка страницы", "Черновик"], [0, 1, 2],
          ["Ko‘rinishlar Вид lentasida.", "«Разметка страницы» va «Черновик» — Word rejimlari."]),
    ],
    "6.3.02": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("maket (макет)", "slayddagi joy egallovchilar (sarlavha, matn, rasm) joylashuvi"),
            ("mavzu (тема)", "ranglar, shriftlar va effektlarning tayyor to‘plami"),
            ("namuna slayd (образец слайдов)", "barcha slaydlar uchun umumiy shablon"), ("Титульный слайд", "birinchi (sarlavha) slayd maketi")],
            ["Maket — joylashuv, mavzu — dizayn.", "Namuna slaydda o‘zgartirish hamma slaydlarga ta’sir qiladi."]),
        K(0, "Namuna slaydda (Вид → Образец слайдов) nima qilish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["barcha slaydlarga logotip qo‘yish", "sarlavhalar shriftini birdaniga o‘zgartirish", "maketlarni tahrirlash",
           "faqat bitta slayd fonini o‘zgartirish", "taqdimotni namoyish qilish"], [0, 1, 2],
          ["Namuna — umumiy shablon.", "Bitta slayd uchun — oddiy rejimda formatlanadi."]),
    ],
    "6.3.03": [
        M(0, "Slaydga qo‘yiladigan obyektni buyruq bilan moslashtiring.", [
            ("video", "Вставка → Видео"), ("jadval", "Вставка → Таблица"), ("diagramma", "Вставка → Диаграмма"),
            ("tovush", "Вставка → Звук"), ("tuzilma sxemasi", "Вставка → SmartArt")],
            ["Barcha obyektlar Вставка lentasida.", "Nomlari o‘zlari nimani qo‘yishini aytadi."], difficulty="easy"),
        K(0, "Slaydga qaysi obyektlarni qo‘yish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["rasm", "video", "giperhavola", "Excel formulasi hisob-kitobi bilan katak", "dastur kodi bajarilishi"], [0, 1, 2],
          ["PowerPoint — media va matn obyektlari.", "Formula hisoblash va kod bajarish — boshqa dasturlarning ishi."]),
    ],
    "6.3.04": [
        M(0, "Animatsiya boshlanish parametrini tavsifi bilan moslashtiring.", [
            ("По щелчку", "sichqoncha bosilganda boshlanadi"), ("С предыдущим", "oldingi animatsiya bilan bir vaqtda"),
            ("После предыдущего", "oldingi animatsiya tugagach o‘zi boshlanadi")],
            ["Parametr nomi qachon boshlanishini aytadi.", "С — bilan birga, После — keyin."]),
        KX(0, "Slaydda 3 ta animatsiya: 1-«По щелчку», 2-«С предыдущим», 3-«По щелчку». Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("hammasini ko‘rsatish uchun 2 marta bosish kerak", True), ("1 va 2 animatsiyalar bir vaqtda boshlanadi", True),
            ("3-animatsiya 2-bosishda boshlanadi", True), ("3 marta bosish kerak", False), ("2-animatsiya alohida bosishni kutadi", False)],
           ["«С предыдущим» alohida bosish talab qilmaydi.", "Bosishlar soni — «По щелчку» lar soni."]),
    ],
    "6.3.05": [
        M(0, "Giperhavola yoki boshqaruv tugmasi amalini vazifasi bilan moslashtiring.", [
            ("Вставка → Ссылка", "matn yoki obyektga havola qo‘yish"), ("Вставка → Фигуры → Управляющие кнопки", "boshqaruv tugmasini qo‘yish"),
            ("Вставка → Действие", "obyektga bosilganda bajariladigan amalni belgilash"), ("Ctrl+K", "giperhavola oynasini ochish")],
            ["Havola va amallar Вставка lentasida.", "Ctrl+K — havola qo‘yish."]),
        K(0, "Giperhavola qayerga olib borishi mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["shu taqdimotning boshqa slaydiga", "veb-sahifaga", "boshqa faylga", "printerning sozlamalariga", "BIOS ga"], [0, 1, 2],
          ["Havola — slayd, fayl, sayt yoki elektron pochta.", "Printer va BIOS — havola manzili emas."]),
    ],
    "6.3.06": [
        M(0, "Namoyish paytida bosilgan tugmani natija bilan moslashtiring.", [
            ("PageDown / probel", "keyingi slayd"), ("PageUp / Backspace", "oldingi slayd"), ("Esc", "namoyishni tugatish"),
            ("B", "ekranni qora qilish"), ("raqam va Enter", "shu raqamli slaydga o‘tish")],
            ["Oldinga — PageDown, probel, →; orqaga — PageUp, ←.", "B — black, W — white ekran."]),
        K(0, "Namoyishni qanday boshlash mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["F5", "Shift+F5", "Слайд-шоу → С начала", "Ctrl+M", "F7"], [0, 1, 2],
          ["F5 — boshidan, Shift+F5 — joriy slayddan.", "Ctrl+M — yangi slayd, F7 — imlo."]),
    ],
    "6.3.08": [
        M(0, "Fayl formatini tavsifi bilan moslashtiring.", [
            (".pptx", "oddiy taqdimot fayli"), (".ppsx", "ochilganda darhol namoyish boshlanadi"), (".potx", "taqdimot shabloni"),
            (".pdf", "tahrirlanmaydigan hujjat ko‘rinishi")],
            ["s — show (namoyish), t — template (shablon).", "PDF — universal hujjat formati."]),
        K(0, "PowerPoint taqdimotini qaysi formatlarda saqlash mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          [".pptx", ".ppsx", ".mp4 (video)", ".xlsx", ".docm"], [0, 1, 2],
          ["Taqdimot videoga ham eksport qilinadi.", ".xlsx — Excel, .docm — Word."]),
    ],
    "6.3.07": [
        M(0, "Taqdimot dizayni tamoyilini tavsifi bilan moslashtiring.", [
            ("6×6 qoidasi", "slaydda 6 qatorgacha, qatorda 6 so‘zgacha"), ("kontrast", "matn va fon rangi aniq farqlansin"),
            ("yagona uslub", "barcha slaydlarda bir xil shrift va ranglar"), ("o‘qiladigan o‘lcham", "matn kamida 24 pt atrofida")],
            ["Tamoyillar slaydni o‘qishni osonlashtiradi.", "Kam matn, aniq kontrast, bir xil uslub."]),
        K(0, "Yaxshi taqdimot uchun qaysi tavsiyalar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir slaydda bitta asosiy fikr", "ko‘p matn o‘rniga rasm va sxemalar", "2–3 tadan ortiq shrift ishlatmaslik",
           "har slaydda boshqa animatsiya va rang", "butun ma’ruza matnini slaydga yozish"], [0, 1, 2],
          ["Slayd — nutqni to‘ldiradi, takrorlamaydi.", "Ortiqcha effekt va matn diqqatni chalg‘itadi."]),
    ],
}

if __name__ == "__main__":
    add("6.3", QS)

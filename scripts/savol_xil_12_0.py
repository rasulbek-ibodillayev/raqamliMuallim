"""12.0 SMM, CMS, LMS, MOOC, frilans — moslashtirish va ko'p javobli savollar (statistika ko'rsatkichlari hisoblanadi)."""
from savol_xil_yordam import K, KX, M, add

REACH, LIKES, COMM, SHARES = 2000, 150, 30, 20
ER = (LIKES + COMM + SHARES) * 100 / REACH

QS = {
    "12.0.01": [
        M(0, "Ijtimoiy tarmoqni asosiy kontent turi bilan moslashtiring.", [
            ("YouTube", "uzun videoroliklar"), ("Instagram", "rasm va qisqa video (Reels)"), ("Telegram kanali", "xabarlarni obunachilarga tarqatish"),
            ("LinkedIn", "kasbiy aloqalar va rezyume"), ("TikTok", "qisqa vertikal videolar")],
            ["Har platformaning asosiy formatini eslang.", "LinkedIn — kasbiy tarmoq."], difficulty="easy"),
        K(0, "SMM (ijtimoiy media marketing) vazifalari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["auditoriyani jalb qilish", "brend yoki xizmatni tanitish", "obunachilar bilan muloqot", "sayt serverini sozlash", "ma’lumotlar bazasini normallashtirish"],
          [0, 1, 2],
          ["SMM — ijtimoiy tarmoqlarda targ‘ibot.", "Server va baza — texnik ishlar."]),
    ],
    "12.0.02": [
        M(0, "Statistika ko‘rsatkichini ta’rifi bilan moslashtiring.", [
            ("qamrov (reach)", "postni ko‘rgan noyob foydalanuvchilar soni"), ("ko‘rishlar (impressions)", "post jami necha marta ko‘rsatilgani"),
            ("jalb etish (engagement)", "layk, izoh va ulashishlar"), ("ER (engagement rate)", "jalb etishning qamrovga nisbati, %")],
            ["Qamrov — noyob odamlar, ko‘rishlar — jami ko‘rsatishlar.", "ER = reaksiyalar / qamrov · 100%."]),
        KX(0, f"Post qamrovi {REACH}, layklar {LIKES}, izohlar {COMM}, ulashishlar {SHARES}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"jami reaksiyalar {LIKES + COMM + SHARES}", True), (f"ER = {ER:g}%", True), ("ko‘rishlar soni qamrovdan kam bo‘lishi mumkin emas", True),
            (f"ER = {ER * 2:g}%", False), ("qamrov — layklar soni", False)],
           ["ER = (layk + izoh + ulashish) / qamrov · 100.", f"({LIKES} + {COMM} + {SHARES}) / {REACH} · 100 = {ER:g}%."]),
    ],
    "12.0.03": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("CMS", "sayt kontentini boshqarish tizimi"), ("hosting", "sayt ma’lumotlari saqlanadigan server joyi"), ("domen", "saytning nomi (manzili)"),
            ("admin panel", "saytni boshqarish oynasi"), ("plagin", "saytga qo‘shimcha imkoniyat qo‘shuvchi modul")],
            ["CMS — dasturlashsiz sayt yuritish.", "Plagin — kengaytma."]),
        K(0, "Qaysilari ochiq kodli CMS? Barcha to‘g‘ri javoblarni belgilang.",
          ["WordPress", "Joomla", "Drupal", "Wix (yopiq platforma)", "Tilda (yopiq platforma)"], [0, 1, 2],
          ["Ochiq kodli CMS bepul o‘rnatiladi va o‘zgartiriladi.", "Wix va Tilda — yopiq kodli konstruktorlar."]),
    ],
    "12.0.04": [
        M(0, "WordPress elementini vazifasi bilan moslashtiring.", [
            ("sahifa (page)", "«Biz haqimizda» kabi doimiy material"), ("yozuv (post)", "sana bo‘yicha chiqadigan yangiliklar"),
            ("mavzu (theme)", "saytning tashqi ko‘rinishi"), ("plagin", "qo‘shimcha funksiya (forma, SEO va h.k.)"), ("menyu", "sahifalarga navigatsiya")],
            ["Sahifa — doimiy, yozuv — vaqt bo‘yicha.", "Mavzu — dizayn, plagin — funksiya."]),
        K(0, "WordPress admin panelida nima qilish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["yangi yozuv qo‘shish", "mavzuni almashtirish", "plagin o‘rnatish", "server protsessorini almashtirish", "domen narxini belgilash"], [0, 1, 2],
          ["Admin panel — kontent va ko‘rinish.", "Server va domen — hosting/registrator ishi."]),
    ],
    "12.0.05": [
        M(0, "LMS platformasini tavsifi bilan moslashtiring.", [
            ("Moodle", "ochiq kodli, test va monitoring imkoniyatli LMS"), ("Google Classroom", "Google xizmatlariga bog‘langan sinf xonasi"),
            ("Canvas", "universitetlarda keng tarqalgan bulutli LMS"), ("Edmodo", "o‘qituvchi, o‘quvchi va ota-onalar uchun ijtimoiy tarmoqsimon platforma")],
            ["LMS — Learning Management System.", "Moodle — ochiq kodli."]),
        K(0, "LMS ning asosiy imkoniyatlari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["kurs materiallarini joylash", "test va topshiriqlar berish", "o‘quvchilar natijasini kuzatish", "videomontaj qilish", "grafik dizayn yaratish"],
          [0, 1, 2],
          ["LMS — o‘qitishni boshqarish.", "Montaj va dizayn — boshqa dasturlar."]),
    ],
    "12.0.06": [
        M(0, "Google Classroom elementini vazifasi bilan moslashtiring.", [
            ("sinf kodi", "o‘quvchilar sinfga qo‘shilishi uchun"), ("topshiriq", "muddat va maksimal ball bilan vazifa"),
            ("Google Forms testi", "avtomatik baholanadigan test"), ("lenta (stream)", "e’lonlar va muhokamalar")],
            ["Har element o‘qituvchining qaysi ishini bajaradi?", "Testlar Google Forms da tuziladi."]),
        K(0, "Google Classroom da topshiriq yaratishda nima belgilanadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["muddat", "maksimal ball", "biriktirilgan fayllar", "o‘quvchilarning parollari", "maktab direktorining imzosi"], [0, 1, 2],
          ["Topshiriq: sarlavha, ko‘rsatma, ball, muddat, fayllar.", "Parol va imzo — kerak emas."]),
    ],
    "12.0.07": [
        M(0, "MOOC platformasini tavsifi bilan moslashtiring.", [
            ("Coursera", "universitetlar bilan hamkorlikdagi kurslar va sertifikatlar"), ("edX", "Garvard va MIT tashkil etgan platforma"),
            ("Khan Academy", "bepul maktab darslari"), ("Stepik", "rus tilidagi dasturlash kurslari ko‘p platforma")],
            ["MOOC — Massive Open Online Courses.", "edX — Harvard va MIT."]),
        K(0, "MOOC ning xususiyatlari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["ommaviy (ko‘p ishtirokchi)", "ochiq (har kim yozila oladi)", "onlayn", "faqat yuzma-yuz darslar", "faqat bitta o‘quvchi uchun"], [0, 1, 2],
          ["Massive — ommaviy, Open — ochiq, Online — onlayn.", "Yuzma-yuz va yakka — MOOC emas."]),
    ],
    "12.0.08": [
        M(0, "Frilans platformasini tavsifi bilan moslashtiring.", [
            ("Upwork", "xalqaro frilans platformasi"), ("Fiverr", "xizmatlar «gig» ko‘rinishida sotiladi"), ("Kwork", "rus tilidagi frilans birjasi"),
            ("Behance", "dizaynerlar portfoliosi")],
            ["Frilans — buyurtma asosida mustaqil ish.", "Behance — portfolio, birja emas."]),
        K(0, "Frilanser muvaffaqiyati uchun nima muhim? Barcha to‘g‘ri javoblarni belgilang.",
          ["sifatli portfolio", "buyurtmachi bilan aniq kelishuv (muddat, narx)", "ijobiy sharhlar", "ishni muddatidan kechiktirish",
           "buyurtmachiga javob bermaslik"], [0, 1, 2],
          ["Ishonch — portfolio va sharhlar.", "Kechikish va javobsizlik reytingni tushiradi."]),
    ],
    "12.0.09": [
        M(0, "Vaziyatni unga mos tizim bilan moslashtiring.", [
            ("kutubxona sayti sahifalarini admin panel orqali yangilash", "CMS"), ("Instagram va Telegramda xizmatni targ‘ib qilish", "SMM"),
            ("o‘quvchilarga onlayn kurs, test va baholash", "LMS"), ("dunyo universitetlari kursini bepul o‘qish", "MOOC"),
            ("chet ellik buyurtmachiga sayt yasab berish", "frilans")],
            ["Vaziyatdagi kalit so‘zga qarang.", "Sayt kontenti — CMS, targ‘ibot — SMM, o‘qitish — LMS."]),
        K(0, "Maktab uchun o‘quvchilar topshiriq topshiradigan va baholanadigan tizim kerak. Qaysilar mos? Barcha to‘g‘ri javoblarni belgilang.",
          ["Moodle", "Google Classroom", "Canvas", "WordPress (faqat sayt)", "Instagram"], [0, 1, 2],
          ["Topshiriq va baholash — LMS vazifasi.", "WordPress — CMS, Instagram — SMM."]),
    ],
}

if __name__ == "__main__":
    add("12.0", QS)

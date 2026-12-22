"""12.0 SMM, CMS, LMS, MOOC va Web-freelance — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("SMM", """
**SMM (Social Media Marketing)** — ijtimoiy tarmoqlar orqali mahsulot, xizmat yoki tashkilotni targ‘ib qilish: kontent yaratish, auditoriya bilan muloqot, reklama va natijalarni tahlil qilish.
"""),
    TB("Platformalar va asoschilari", ["Platforma", "Asoschisi", "Yil", "Kontent"], [
        ["Facebook", "Mark Sukerberg", "2004", "postlar, guruhlar"], ["YouTube", "Stiv Chen, Chad Xarli, Javed Karim", "2005", "videoroliklar"],
        ["Twitter (X)", "Jek Dorsi", "2006", "qisqa xabarlar"], ["Instagram", "Kevin Sistrom", "2010", "rasm, reels"],
        ["Telegram", "Pavel va Nikolay Durovlar", "2013", "kanallar, guruhlar"], ["TikTok", "Chjan Imin (ByteDance)", "2016", "qisqa videolar"],
    ]),
    C("Attestatsiyada diqqat", """
Telegram — **Durov**; Instagram — **Kevin Sistrom**; Facebook — **Sukerberg**; YouTube — **Stiv Chen** (va hamkorlari).
"""),
]

D02 = [
    TB("SMM statistika ko‘rsatkichlari", ["Ko‘rsatkich", "Formula"], [
        ["ER (jalb qilish darajasi)", "(layklar + izohlar + ulashishlar) / obunachilar × 100%"],
        ["CTR (bosish darajasi)", "bosishlar / ko‘rishlar × 100%"], ["Qamrov (reach)", "postni ko‘rgan noyob foydalanuvchilar"],
        ["Ko‘rishlar (impressions)", "post necha marta ko‘rsatilgan"], ["Konversiya", "maqsadli harakat qilganlar / tashrif buyurganlar × 100%"],
    ]),
    T("Misollar", """
**ER.** Kanalda 2500 obunachi; postga 80 layk, 15 izoh, 5 ulashish → (80 + 15 + 5) / 2500 · 100% = 100 / 2500 · 100% = **4%**.

**CTR.** Reklama 8000 marta ko‘rsatildi, 200 marta bosildi → 200 / 8000 · 100% = **2,5%**.
"""),
    T("Kontent rejasi", """
**Kontent reja** — qaysi kuni, qaysi platformada, qanday post chiqishi jadvali: mavzu, format (rasm, video, so‘rovnoma), vaqt, mas’ul. Kontent turlari: foydali (o‘qituvchi), ko‘ngilochar, sotuvchi, yangilik.
"""),
    C("Attestatsiyada diqqat", """
ER da **barcha** faollik turlari (layk + izoh + ulashish) qo‘shiladi va **obunachilar** soniga bo‘linadi; CTR da — **ko‘rishlar** soniga.
"""),
]

D03 = [
    T("CMS", """
**CMS (Content Management System)** — kontentni boshqarish tizimi: dasturlashsiz sayt yaratish va yuritish uchun **tayyor shablonlar**, ma’lumot kiritish va dizayn funksiyalarini beradi. Mazmun **administrator paneli** orqali yangilanadi.
"""),
    TB("CMS guruhlari", ["Guruh", "Misollar"], [
        ["Ochiq kodli (bepul)", "WordPress, Joomla, Drupal, OpenCart"],
        ["Yopiq kodli (tijoriy, konstruktorlar)", "1C-Bitrix, Wix, Tilda, Shopify"],
    ]),
    T("Asosiy tushunchalar", """
- **Hosting** — sayt fayllari va ma’lumotlari saqlanadigan **serverdagi joy**;
- **Domen** — sayt nomi;
- **Shablon (mavzu)** — saytning tashqi ko‘rinishi;
- **Plagin (kengaytma)** — qo‘shimcha funksiya (forma, galereya, do‘kon).
"""),
    C("Attestatsiyada diqqat", """
CMS — **ochiq** va **yopiq kodli** 2 guruh. Ma’lumotlar saqlanadigan serverdagi joy — **hosting**.
"""),
]

D04 = [
    T("WordPress da sayt yuritish", """
WordPress boshqaruv paneli (wp-admin) asosiy bo‘limlari:
- **Yozuvlar (posts)** — sana bo‘yicha chiqadigan yangiliklar, maqolalar; rukn va teglar bilan;
- **Sahifalar (pages)** — doimiy materiallar: «Biz haqimizda», «Aloqa»;
- **Media** — rasm va fayllar kutubxonasi;
- **Tashqi ko‘rinish** — mavzu, menyu, vidjetlar;
- **Plaginlar** — kengaytmalar;
- **Foydalanuvchilar** — rollar: administrator, muharrir, muallif, obunachi.
"""),
    C("Attestatsiyada diqqat", """
Doimiy material — **sahifa (page)**; sana bo‘yicha yangilik — **yozuv (post)**. Sayt fayllari joylashadigan joy — **hosting**.
"""),
]

D05 = [
    T("LMS", """
**LMS (Learning Management System)** — o‘quv jarayonini boshqarish tizimi: kurslar, materiallar, topshiriqlar, testlar, baholash va o‘quvchilar natijalarini kuzatish.
"""),
    TB("LMS platformalari", ["Platforma", "Xususiyati"], [
        ["Moodle", "ochiq kodli, o‘z serveriga o‘rnatiladi; ko‘plab interfaol vositalar (test, forum, topshiriq), monitoring"],
        ["Google Classroom", "bulutli, bepul; Google Drive, Forms, Meet bilan integratsiya"],
        ["Microsoft Teams (ta’lim)", "bulutli, videodarslar va topshiriqlar"], ["Canvas, Edmodo", "boshqa bulutli LMS lar"],
    ]),
    C("Attestatsiyada diqqat", """
**Bulutli** LMS — **Google Classroom** (o‘rnatish shart emas). O‘z serveriga o‘rnatiladigan ochiq kodli LMS — **Moodle**.
"""),
]

D06 = [
    TB("Google Classroom bo‘limlari", ["Bo‘lim", "Vazifa"], [
        ["Stream (Lenta)", "e’lonlar va xabarlar"], ["Classwork (Topshiriqlar)", "kurs materiallari, topshiriqlar, testlar — mavzular bo‘yicha"],
        ["People (Foydalanuvchilar)", "o‘qituvchilar va o‘quvchilar ro‘yxati, taklif qilish"], ["Grades (Baholar)", "baholar jurnali"],
    ]),
    T("Kurs tashkil etish", """
1. Kurs yaratiladi — **kurs kodi** yoki havola orqali o‘quvchilar qo‘shiladi.
2. Classwork da mavzular va materiallar joylanadi.
3. Topshiriq yaratishda: **muddat**, **maksimal ball**, kimga berilishi, ilovalar.
4. Testlar — **Google Forms** da tuzilib, «Test bilan topshiriq» sifatida qo‘shiladi; avtomatik baholanadi.
"""),
    C("Attestatsiyada diqqat", """
Materiallar va topshiriqlar — **Classwork**; e’lonlar — Stream. Testlar — **Google Forms**.
"""),
]

D07 = [
    T("MOOC", """
**MOOC (Massive Open Online Courses)** — ommaviy ochiq onlayn kurslar: istalgan kishi Internet orqali, ko‘pincha bepul o‘qiy oladi. Atama **2008-yilda** paydo bo‘lgan.
"""),
    TB("MOOC platformalari", ["Platforma", "Xususiyati"], [
        ["Coursera", "dunyo universitetlari kurslari, sertifikatlar"], ["edX", "Garvard va MIT asos solgan"],
        ["Udacity", "IT va dasturlash bo‘yicha «nanodaraja» lar"], ["Khan Academy", "bepul maktab fanlari"],
        ["Stepik", "dasturlash va matematika"], ["Udemy", "pullik va bepul mualliflik kurslari"],
    ]),
    C("Attestatsiyada diqqat", """
MOOC: Coursera, edX, Udacity, Khan Academy. Moodle — **LMS**; Joomla, Drupal, WordPress — **CMS** (MOOC emas).
"""),
]

D08 = [
    T("Web-freelance", """
**Frilanser** — doimiy ish joyisiz, **buyurtma asosida** mustaqil ishlaydigan mutaxassis (dasturchi, dizayner, tarjimon, SMM-mutaxassis). **Frilans birjasi** — buyurtmachi va ijrochini bog‘laydigan platforma.
"""),
    TB("Frilans platformalari", ["Turi", "Misollar"], [
        ["Xalqaro", "Upwork, Fiverr, Freelancer.com, Kwork"], ["Mahalliy (O‘zbekiston)", "hirelancer.uz, Freelancehunt.uz"],
    ]),
    T("Muvaffaqiyat omillari", """
- **Portfolio** — bajarilgan ishlar namunalari;
- reyting va mijozlar fikri;
- muddatga rioya qilish;
- xavfsiz to‘lov: platformaning **eskrou** (kafolatli) tizimi orqali ishlash.
"""),
    C("Attestatsiyada diqqat", """
Mahalliy frilans sayti — **.uz** domenidagi (hirelancer.uz); Upwork, Fiverr — **xalqaro**.
"""),
]

D09 = [
    MM("Vaziyatga mos tizim", """
flowchart TD
  Q{"Vazifa nima?"} --> A["Sayt sahifalarini admin panel orqali yangilash"] --> CMS["CMS"]
  Q --> B["Ijtimoiy tarmoqlarda targ‘ib qilish va faollikni kuzatish"] --> SMM["SMM"]
  Q --> D["O‘z o‘quvchilari uchun kurs, topshiriq va baholash"] --> LMS["LMS"]
  Q --> E["Hamma uchun ochiq ommaviy onlayn kurs"] --> MOOC["MOOC"]
  Q --> F["Buyurtma asosida masofadan ish"] --> FR["Frilans"]
""", "Vaziyatga mos tizim: sayt yuritish — CMS, ijtimoiy tarmoqda targ‘ibot — SMM, o‘z kursi — LMS, ommaviy ochiq kurs — MOOC, buyurtma asosida ish — frilans"),
    T("Misol", """
Sport maktabi: 1) saytdagi musobaqalar jadvalini yangilash — **CMS**; 2) yangi to‘garak haqida Instagramda e’lon va qamrovni tahlil qilish — **SMM**; 3) o‘quvchilarga nazariy topshiriq berib, baholash — **LMS**; 4) xohlagan kishi uchun ochiq «Sport fiziologiyasi» kursi — **MOOC**.
"""),
    C("Attestatsiyada diqqat", """
LMS va MOOC farqi: LMS — **o‘z** (yopiq) guruh uchun boshqaruv; MOOC — **hamma uchun ochiq** ommaviy kurs.
"""),
]

if __name__ == "__main__":
    yoz("12.0", [("12.0.01", D01), ("12.0.02", D02), ("12.0.03", D03), ("12.0.04", D04), ("12.0.05", D05),
                 ("12.0.06", D06), ("12.0.07", D07), ("12.0.08", D08), ("12.0.09", D09)])

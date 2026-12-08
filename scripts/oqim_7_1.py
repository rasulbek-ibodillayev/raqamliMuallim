"""7.1 «Ma'lumotlar bazasi va SQL» dars oqimi: app/content/oqim/7.1.json.

Haqiqiy savollar (08.12 tahlili: 6 ta — SQL SELECT natijasi 4, Access 1). SQL so'rovlar natijasi sqlite3 da haqiqiy jadvallar
(teachers, market, foods — attestatsiya savollaridagi ma'lumotlar) ustida bajarib olinadi. Access dagi «*» shabloni SQL da «%».
Ishga tushirish: .venv/Scripts/python scripts/oqim_7_1.py
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, SQ, T, TB, bilim, code_q, tur, yoz  # noqa: E402

DB = sqlite3.connect(":memory:")
DB.executescript("""
CREATE TABLE teachers (id INTEGER PRIMARY KEY, full_name TEXT, date_of_birth TEXT, category TEXT, experience INT, salary INT);
INSERT INTO teachers VALUES (1,'Akbarov Botir','1988-06-14','first category',12,6200000),(2,'Ashurov Umid','1974-08-04','professor',19,6800000),
 (3,'Usmonova Xadicha','1964-01-01','first category',22,7200000),(4,'Rahimov Farhod','1994-09-26','assistant',3,5200000),
 (5,'Qurbonova Kamola','1976-12-24','second category',14,6600000),(6,'Rasulov Begzod','1980-03-29','professor',12,7100000),
 (7,'Akramova Malika','1985-06-14','professor',13,6900000),(8,'Jamilov Valijon','1992-04-10','second category',8,5700000);
CREATE TABLE market (id INTEGER PRIMARY KEY, product_name TEXT, unit INT, price INT, total_cost INT, region TEXT);
INSERT INTO market VALUES (1,'Apple',46,18000,828000,'Uzbekistan'),(2,'Orange',23,22000,506000,'China'),(3,'Tomato',61,10000,610000,'Uzbekistan'),
 (4,'Stawberry',34,37000,1258000,'Tajikistan'),(5,'Pineaplle',54,42000,2268000,'Columbia'),(6,'Lemon',49,29000,1421000,'Turkiye'),(7,'Carrot',37,8000,296000,'Russia');
CREATE TABLE foods (food_id INTEGER PRIMARY KEY, food_name TEXT, price_per_kg INT, full_weight INT, region TEXT, type TEXT);
INSERT INTO foods VALUES (1,'Apple',18000,72,'Uzbekistan','Golden'),(2,'Strawberry',54000,36,'China','Allstar'),(3,'Grape',34000,51,'Argentina','Concord'),
 (4,'Banana',29000,54,'Brasil','Lady finger'),(5,'Lemon',35000,37,'Spain','Lisbon');
CREATE TABLE classes (class_id INTEGER PRIMARY KEY, name TEXT, teacher_id INT);
INSERT INTO classes VALUES (1,'9-A',1),(2,'9-B',3),(3,'10-A',3),(4,'11-A',6),(5,'11-B',NULL);
""")

TABLES = {
    "teachers": "teachers(id, full_name, date_of_birth, category, experience, salary): 1 Akbarov Botir, 1988-06-14, first category, 12, 6200000; "
                "2 Ashurov Umid, 1974-08-04, professor, 19, 6800000; 3 Usmonova Xadicha, 1964-01-01, first category, 22, 7200000; 4 Rahimov Farhod, 1994-09-26, "
                "assistant, 3, 5200000; 5 Qurbonova Kamola, 1976-12-24, second category, 14, 6600000; 6 Rasulov Begzod, 1980-03-29, professor, 12, 7100000; "
                "7 Akramova Malika, 1985-06-14, professor, 13, 6900000; 8 Jamilov Valijon, 1992-04-10, second category, 8, 5700000",
    "market": "market(id, product_name, unit, price, total_cost, region): 1 Apple, 46, 18000, 828000, Uzbekistan; 2 Orange, 23, 22000, 506000, China; "
              "3 Tomato, 61, 10000, 610000, Uzbekistan; 4 Stawberry, 34, 37000, 1258000, Tajikistan; 5 Pineaplle, 54, 42000, 2268000, Columbia; "
              "6 Lemon, 49, 29000, 1421000, Turkiye; 7 Carrot, 37, 8000, 296000, Russia",
    "foods": "foods(food_id, food_name, price_per_kg, full_weight, region, type): 1 Apple, 18000, 72, Uzbekistan, Golden; 2 Strawberry, 54000, 36, China, Allstar; "
             "3 Grape, 34000, 51, Argentina, Concord; 4 Banana, 29000, 54, Brasil, Lady finger; 5 Lemon, 35000, 37, Spain, Lisbon",
    "classes": "classes(class_id, name, teacher_id): 1 9-A, 1; 2 9-B, 3; 3 10-A, 3; 4 11-A, 6; 5 11-B, NULL",
}


def rows(q):
    return DB.execute(q).fetchall()


def sqlq(q, table, text, value, steps, d="medium"):
    return code_q(O(f"Jadval {TABLES[table]}. {text}", value, steps, d, hint="Sonni kiriting"), q, "sql")


def q_count(q, table, d="medium"):
    n = len(rows(q))
    return sqlq(q, table, "So‘rov natijasida nechta yozuv (qator) chiqadi?", n, ["WHERE shartini har yozuvga qo‘llaymiz.", f"Mos yozuvlar: {n} ta."], d)


def q_first(q, table, d="medium"):
    r = rows(q)
    names = [str(x[0]) for x in r]
    first = names[0]
    col = q.split('SELECT ')[1].split(' FROM')[0].split(',')[0].split('.')[-1].strip()
    allv = [str(x[0]) for x in DB.execute(f"SELECT {col} FROM {table}").fetchall()]
    wrong = [v for v in allv if v != first][:3]
    return code_q(SQ(f"Jadval {TABLES[table]}. So‘rov natijasining birinchi qatoridagi qiymat qaysi?", first, wrong,
                     f"Natija tartibi: {', '.join(names)}.", d), q, "sql")


def q_val(q, table, d="medium", what="So‘rov natijasi (bitta son) nechaga teng?"):
    v = rows(q)[0][0]
    v = int(v) if isinstance(v, float) and v.is_integer() else (str(v).replace(".", ",") if isinstance(v, float) else v)
    return sqlq(q, table, what, v, ["So‘rovni bajarib, agregat funksiyani hisoblaymiz.", f"Natija: {v}."], d)


def q_list(q, table, wrong_qs, d="hard"):
    def show(rr):
        return "; ".join(", ".join(str(x) for x in r) for r in rr)
    right = show(rows(q))
    wrong = [w for w in dict.fromkeys(show(rows(w)) for w in wrong_qs) if w != right][:3]
    assert len(wrong) == 3, wrong
    return code_q(SQ(f"Jadval {TABLES[table]}. So‘rov natijasi qaysi?", right, wrong, "WHERE bo‘yicha tanlab, ORDER BY bo‘yicha tartiblaymiz.", d), q, "sql")


t01 = bilim("Ma’lumotlar bazasi va MBBT",
            "Ma’lumotlar bazasi (MB) — ma’lum soha haqidagi tartiblangan, o‘zaro bog‘langan ma’lumotlar to‘plami. MBBT (ma’lumotlar bazasini boshqarish "
            "tizimi) — MB yaratish, to‘ldirish, so‘rov va himoya qilish dasturi: MS Access, MySQL, PostgreSQL, SQLite, Oracle, MS SQL Server. SQL — "
            "MB bilan ishlash tili. Turlari: markazlashgan va taqsimlangan; lokal va tarmoq (klient-server). Access fayli — .accdb (2007+), .mdb (eski).",
            Q("MS Access qanday dastur?", ["MBBT (ma’lumotlar bazasini boshqarish tizimi)", "matn muharriri", "grafik muharrir", "brauzer"], 0, "To‘g‘ri: MBBT."),
            ["MB — ma’lumotlar; MBBT — ularni boshqaruvchi dastur.", "MBBT misollari: Access, MySQL, PostgreSQL, Oracle.", "SQL — so‘rovlar tili."],
            [SQ("MBBT nima?", "ma’lumotlar bazasini boshqarish tizimi", ["matn muharriri", "operatsion tizim", "kompyuter qurilmasi"], "DBMS."),
             SQ("Qaysi biri MBBT?", "MySQL", ["Excel", "Paint", "Word"], "Database server."),
             SQ("Ma’lumotlar bazasi bilan ishlash uchun standart til qaysi?", "SQL tili", ["HTML tili", "CSS tili", "LOGO tili"], "Structured Query Language."),
             SQ("Access 2007+ fayli kengaytmasi?", "«.accdb» kengaytmasi", ["«.xlsx» kengaytmasi", "«.docx» kengaytmasi", "«.sql» (asosiy)"], "Access database."),
             SQ("Ma’lumotlar bazasi nima?", "tartiblangan, o‘zaro bog‘langan ma’lumotlar to‘plami", ["bitta matn fayli", "dastur kodi", "rasm albomi"], "Database."),
             SQ("Klient-server MB ning afzalligi?", "ko‘p foydalanuvchi bir vaqtda ishlay oladi", ["internet kerak emas", "faqat bitta kompyuterda", "ma’lumot saqlanmaydi"], "Multi-user.", "medium"),
             SQ("Taqsimlangan MB nima?", "ma’lumotlari tarmoqdagi bir nechta kompyuterda joylashgan MB", ["bitta faylli MB", "qog‘ozdagi jadval", "Excel varag‘i"], "Distributed.", "medium"),
             SQ("Qaysi biri ochiq kodli MBBT?", "PostgreSQL", ["MS Access", "Oracle (tijorat)", "MS SQL Server (tijorat)"], "Open source.", "medium"),
             SQ("MB dan kerakli ma’lumotlarni ajratib olish nima deyiladi?", "so‘rov (query)", ["formatlash", "arxivlash", "kompilyatsiya"], "Query."),
             SQ("Kutubxona katalogi qanday ma’lumot tuzilmasiga misol?", "ma’lumotlar bazasi", ["matn hujjati", "rasm", "audio"], "Catalog — DB."),
             SQ("Eski Access fayli kengaytmasi?", "«.mdb» kengaytmasi", ["«.accdb» kengaytmasi", "«.dbf» (Excel)", "«.xls» kengaytmasi"], "Access 97–2003.", "medium")])

t02 = bilim("Ma’lumotlar modellari",
            "Ma’lumotlar modellari: ierarxik (daraxt — har yozuvning bitta «ota»si; papkalar), tarmoqli (graf — bir yozuv ko‘p bog‘lanishli), relyatsion "
            "(jadvallar — qator va ustunlar; eng keng tarqalgan; Access, MySQL), obyektga yo‘naltirilgan, hujjatli (NoSQL, JSON — MongoDB). Relyatsion "
            "modelda jadval — munosabat (relation), qator — kortej (yozuv), ustun — atribut (maydon).",
            Q("Jadvallardan iborat model qaysi?", ["relyatsion", "ierarxik", "tarmoqli", "hujjatli"], 0, "To‘g‘ri: relation — jadval."),
            ["Daraxt — ierarxik; graf — tarmoqli; jadval — relyatsion.", "Relyatsion: jadval = munosabat, qator = yozuv, ustun = maydon.", "NoSQL — hujjatli (JSON)."],
            [SQ("Kompyuterdagi papkalar tuzilmasi qaysi modelga mos?", "ierarxik", ["relyatsion", "tarmoqli", "hujjatli"], "Daraxt."),
             SQ("Bir yozuv bir nechta «ota»ga ega bo‘lishi mumkin bo‘lgan model?", "tarmoqli", ["ierarxik", "relyatsion", "chiziqli"], "Graf."),
             SQ("MS Access qaysi modelga asoslangan?", "relyatsion", ["ierarxik", "tarmoqli", "hujjatli"], "Jadvallar."),
             SQ("Relyatsion modelda «kortej» nima?", "jadval qatori (yozuv)", ["ustun", "jadval nomi", "kalit"], "Row.", "medium"),
             SQ("Relyatsion modelda «atribut» nima?", "jadval ustuni (maydon)", ["qator", "jadval", "baza"], "Column.", "medium"),
             SQ("MongoDB qanday MB?", "hujjatli (NoSQL)", ["relyatsion", "ierarxik", "tarmoqli"], "Document DB.", "medium"),
             SQ("Oila shajarasi qaysi modelga yaxshi mos?", "ierarxik", ["relyatsion", "hujjatli", "jadvalli"], "Daraxt."),
             SQ("Relyatsion modelning asosiy tushunchasi?", "jadval (munosabat)", ["daraxt", "fayl", "papka"], "Relation."),
             SQ("Ierarxik modelda har bir tugunning nechta «ota»si bor (ildizdan tashqari)?", "bitta", ["ikkita", "istalgancha", "hech qancha"], "Tree."),
             SQ("Qaysi model eng keng tarqalgan?", "relyatsion", ["ierarxik", "tarmoqli", "obyektli"], "Relational."),
             SQ("Metro sxemasi (bekatlar va yo‘llar) qaysi modelga mos?", "tarmoqli", ["ierarxik", "relyatsion", "chiziqli"], "Graf.", "medium")])

t03 = tur("Jadval, yozuv va maydon", "hisob", [
    T("Qator — yozuv, ustun — maydon",
      "Relyatsion jadvalda: maydon (ustun) — bitta xususiyat (nomi va turi: matn, son, sana, mantiqiy, valyuta, hisoblagich); yozuv (qator) — bitta "
      "obyekt haqidagi ma’lumot. Jadval tuzilmasi — maydonlar ro‘yxati. Kataklar soni = yozuvlar × maydonlar. Maydon turi kiritiladigan qiymatni "
      "cheklaydi: «Число» ga matn yozib bo‘lmaydi."),
    Q("Jadvalda 8 yozuv va 6 maydon. Kataklar soni?", ["48", "14", "8", "6"], 0, "To‘g‘ri: 8 · 6."),
], [M("Sanash", ["Yozuvlar — qatorlar (sarlavhasiz).", "Maydonlar — ustunlar.", "Kataklar = ko‘paytma."])],
    [O("teachers jadvalida (id, full_name, date_of_birth, category, experience, salary) 8 ta yozuv bor. Jami nechta katak (ma’lumot qiymati)?", 48, ["8 · 6 = 48."], "easy"),
     O("market jadvalida nechta maydon bor: id, product_name, unit, price, total_cost, region?", 6, ["Ustunlar soni — 6."], "easy"),
     SQ("Jadvaldagi bitta qator qanday ataladi?", "yozuv", ["maydon", "kalit", "so‘rov"], "Record."),
     SQ("Jadvaldagi ustun qanday ataladi?", "maydon", ["yozuv", "forma", "hisobot"], "Field."),
     SQ("Tug‘ilgan sana uchun maydon turi?", "Дата/время (sana)", ["Текстовый", "Логический", "Счётчик"], "Date."),
     SQ("Avtomatik o‘suvchi raqam maydon turi?", "Счётчик (hisoblagich)", ["Числовой", "Текстовый", "Денежный"], "AutoNumber.", "medium"),
     SQ("«Ha/Yo‘q» qiymatli maydon turi?", "Логический (mantiqiy)", ["Текстовый", "Числовой", "MEMO"], "Yes/No."),
     q_count("SELECT * FROM teachers WHERE category = 'professor'", "teachers", "easy"),
     q_count("SELECT * FROM foods WHERE price_per_kg > 30000", "foods", "easy"),
     SQ("Jadval tuzilmasi nima?", "maydonlar nomlari va turlari ro‘yxati", ["yozuvlar soni", "so‘rovlar ro‘yxati", "forma dizayni"], "Schema.", "medium"),
     SQ("Pul miqdori uchun maydon turi?", "Денежный (valyuta)", ["Текстовый", "Дата/время", "Логический"], "Currency.")])

t04 = bilim("Kalitlar",
            "Birlamchi kalit (PRIMARY KEY) — har yozuvni yagona aniqlaydigan maydon (takrorlanmaydi, bo‘sh bo‘lmaydi): id, pasport raqami. Tarkibli kalit — "
            "bir nechta maydon birgalikda. Tashqi kalit (FOREIGN KEY) — boshqa jadvalning birlamchi kalitiga havola (bog‘lanish uchun): classes.teacher_id → "
            "teachers.id. Indeks — qidiruvni tezlashtiradi. Ism yoki tug‘ilgan sana kalit bo‘la olmaydi — takrorlanishi mumkin.",
            Q("Qaysi maydon birlamchi kalit bo‘la oladi?", ["talaba ID raqami", "familiya", "tug‘ilgan yil", "shahar"], 0, "To‘g‘ri: yagona va takrorlanmas."),
            ["Birlamchi kalit — yagona, bo‘sh emas.", "Tashqi kalit — boshqa jadvalga havola.", "Takrorlanishi mumkin bo‘lgan maydon — kalit emas."],
            [SQ("Birlamchi kalitning asosiy xossasi?", "qiymatlari takrorlanmaydi va bo‘sh bo‘lmaydi", ["har doim matn bo‘ladi", "har doim sana bo‘ladi", "takrorlanishi mumkin"], "Unique, not null."),
             SQ("Tashqi kalit nima?", "boshqa jadvalning birlamchi kalitiga havola qiluvchi maydon", ["parol", "eng katta qiymat", "jadval nomi"], "Foreign key."),
             SQ("classes jadvalidagi teacher_id qanday kalit?", "tashqi kalit (teachers.id ga)", ["birlamchi kalit", "tarkibli kalit", "kalit emas"], "FK.", "medium"),
             SQ("Tarkibli kalit nima?", "birgalikda yagona bo‘ladigan bir nechta maydon", ["bitta matn maydon", "parol", "indeks emas"], "Composite.", "medium"),
             SQ("Indeks nima uchun?", "qidiruv va saralashni tezlashtirish uchun", ["jadvalni o‘chirish uchun", "parol uchun", "chop etish uchun"], "Index."),
             SQ("Familiya maydoni nega birlamchi kalit bo‘la olmaydi?", "familiyalar takrorlanishi mumkin", ["u matn", "u juda uzun", "u har doim bo‘sh"], "Not unique."),
             SQ("SQL da birlamchi kalit qanday e’lon qilinadi?", "PRIMARY KEY", ["MAIN KEY", "FIRST KEY", "UNIQUE INDEX ONLY"], "Syntax."),
             SQ("Access da birlamchi kalit belgisi?", "kalit (🔑) belgisi", ["yulduzcha", "qalam", "lupa"], "Key icon."),
             SQ("Pasport seriya va raqami qanday kalit bo‘la oladi?", "birlamchi kalit", ["tashqi kalit", "kalit bo‘la olmaydi", "indeks emas"], "Unique."),
             SQ("Tashqi kalit qiymati qanday bo‘lishi kerak?", "bog‘langan jadvalda mavjud kalit qiymati (yoki bo‘sh)", ["istalgan son", "faqat 0", "faqat matn"], "Referential integrity.", "hard"),
             SQ("«Счётчик» turidagi maydon ko‘pincha nima sifatida ishlatiladi?", "birlamchi kalit", ["tashqi kalit", "izoh maydoni", "rasm maydoni"], "AutoNumber PK.", "medium")])

t05 = bilim("Jadvallar orasidagi bog‘lanishlar",
            "Bog‘lanish turlari: birga-bir (1:1 — fuqaro va pasport), birga-ko‘p (1:M — o‘qituvchi va uning sinflari; eng ko‘p uchraydi), ko‘pga-ko‘p "
            "(M:M — talabalar va fanlar; oraliq jadval bilan ikki 1:M ga ajratiladi). Bog‘lanish birlamchi kalit va tashqi kalit orqali. Access da — "
            "«Схема данных»; «Обеспечение целостности данных» — mavjud bo‘lmagan kalitga havolani taqiqlaydi; kaskadli o‘chirish/yangilash.",
            Q("O‘qituvchi va u dars beradigan sinflar orasidagi bog‘lanish?", ["birga-ko‘p (1:M)", "birga-bir (1:1)", "ko‘pga-ko‘p (M:M)", "bog‘lanish yo‘q"], 0,
              "To‘g‘ri: bir o‘qituvchi — ko‘p sinf."),
            ["1:1 — bittaga bitta; 1:M — bittaga ko‘p; M:M — oraliq jadval kerak.", "Access — «Схема данных».", "Butunlik — mavjud bo‘lmagan kalitga havola yo‘q."],
            [SQ("Fuqaro va uning pasporti?", "birga-bir (1:1)", ["birga-ko‘p", "ko‘pga-ko‘p", "bog‘lanish yo‘q"], "1:1."),
             SQ("Talabalar va fanlar (har talaba ko‘p fan, har fanni ko‘p talaba)?", "ko‘pga-ko‘p (M:M)", ["birga-bir", "birga-ko‘p", "bog‘lanish yo‘q"], "M:M."),
             SQ("M:M bog‘lanish relyatsion MB da qanday amalga oshiriladi?", "oraliq (bog‘lovchi) jadval orqali", ["bitta jadvalga yozish bilan", "imkonsiz", "faqat Excel da"], "Junction table.", "medium"),
             SQ("Access da jadvallar bog‘lanishi qayerda?", "«Схема данных»", ["«Конструктор форм»", "«Отчёт»", "«Макрос»"], "Relationships."),
             SQ("«Ma’lumotlar butunligini ta’minlash» nimani taqiqlaydi?", "mavjud bo‘lmagan kalitga havola qiluvchi yozuvni", ["har qanday o‘zgartirishni", "jadval yaratishni", "so‘rovni"],
                "Referential integrity.", "medium"),
             SQ("Kaskadli o‘chirish nima?", "asosiy yozuv o‘chsa bog‘liq yozuvlar ham o‘chadi", ["faqat asosiy o‘chadi", "hech narsa o‘chmaydi", "jadval o‘chadi"], "Cascade delete.", "hard"),
             SQ("Mijoz va uning buyurtmalari?", "birga-ko‘p", ["birga-bir", "ko‘pga-ko‘p", "bog‘lanish yo‘q"], "1:M."),
             SQ("Bog‘lanish qaysi maydonlar orqali?", "birlamchi kalit va tashqi kalit", ["ikki ism maydoni", "ikki sana maydoni", "har qanday ikki maydon"], "PK–FK."),
             SQ("Sinf va sinf rahbari (har sinfda bitta rahbar, har o‘qituvchi bitta sinfga rahbar)?", "birga-bir", ["birga-ko‘p", "ko‘pga-ko‘p", "bog‘lanish yo‘q"], "1:1.", "medium"),
             SQ("Mualliflar va kitoblar (kitobning bir necha muallifi bo‘lishi mumkin)?", "ko‘pga-ko‘p", ["birga-bir", "birga-ko‘p", "bog‘lanish yo‘q"], "M:M.", "medium"),
             SQ("Birga-ko‘p bog‘lanishda tashqi kalit qaysi jadvalda?", "«ko‘p» tomondagi jadvalda", ["«bir» tomondagi jadvalda", "ikkalasida ham", "hech birida"], "FK on many side.", "hard")])

t06 = bilim("MS Access obyektlari",
            "Access obyektlari: Таблицы (jadvallar — ma’lumot saqlaydi), Запросы (so‘rovlar — tanlash, hisoblash, o‘zgartirish), Формы (formalar — qulay "
            "kiritish va ko‘rish), Отчёты (hisobotlar — chop etish uchun), Макросы va Модули (VBA — avtomatlashtirish). Rejimlar: jadval rejimi "
            "(ma’lumot) va konstruktor (tuzilma). Ma’lumot jadvalga to‘g‘ridan, forma yoki so‘rov (INSERT) orqali kiritiladi. So‘rov — «Конструктор "
            "запросов» yoki SQL rejimida.",
            Q("Ma’lumotlarni qulay kiritish uchun Access obyekti?", ["forma", "hisobot", "makros", "modul"], 0, "To‘g‘ri: Form."),
            ["Jadval — saqlash; so‘rov — tanlash; forma — kiritish; hisobot — chop.", "Konstruktor — tuzilma; jadval rejimi — ma’lumot.", "Makros/modul — avtomatlashtirish."],
            [SQ("Chop etish uchun ma’lumotni chiroyli ko‘rinishda chiqaruvchi obyekt?", "hisobot (Отчёт)", ["forma", "jadval", "makros"], "Report."),
             SQ("Ma’lumot qayerda saqlanadi?", "jadvallarda", ["formalarda", "hisobotlarda", "makroslarda"], "Tables."),
             SQ("Shart bo‘yicha ma’lumot tanlash obyekti?", "so‘rov (Запрос)", ["forma", "hisobot", "modul"], "Query."),
             SQ("Jadval maydonlari va turlarini o‘zgartirish rejimi?", "konstruktor (Конструктор)", ["jadval rejimi", "oldindan ko‘rish", "SQL rejimi"], "Design view.", "medium"),
             SQ("Access da ma’lumotni forma orqali kiritish mumkinmi?", "ha, formalar shu uchun", ["yo‘q", "faqat hisobot orqali", "faqat Excel orqali"], "Form input."),
             SQ("VBA kodlari qaysi obyektda?", "modul (Модуль)", ["forma", "jadval", "hisobot"], "Module.", "medium"),
             SQ("Amallar ketma-ketligini avtomatlashtiruvchi oddiy obyekt?", "makros", ["jadval", "hisobot", "so‘rov"], "Macro.", "medium"),
             SQ("So‘rovni SQL matnida ko‘rish?", "so‘rov → «Режим SQL»", ["Конструктор таблиц", "Отчёт", "Форма"], "SQL view."),
             SQ("Hisobotda guruhlash va jami (итоги) qo‘shish mumkinmi?", "ha, mumkin", ["yo‘q, mumkin emas", "faqat formada mumkin", "faqat Excel da mumkin"], "Grouping."),
             SQ("Jadvaldagi ma’lumotlarni ko‘rish rejimi?", "jadval rejimi (Режим таблицы)", ["Конструктор", "Макет", "SQL"], "Datasheet."),
             SQ("Formaning asosi nima bo‘ladi?", "jadval yoki so‘rov", ["hisobot", "makros", "modul"], "Record source.", "medium")])

t07 = tur("SQL: SELECT va WHERE", "hisob", [
    T("SELECT maydonlar FROM jadval WHERE shart",
      "SELECT — qaysi maydonlar (* — hammasi), FROM — jadval, WHERE — shart: =, <>, <, >, BETWEEN a AND b, IN (…), LIKE (shablon: SQL da % — istalgan "
      "belgilar, _ — bitta; Access da * va ?), IS NULL; mantiqiy AND, OR, NOT (ustuvorlik NOT > AND > OR). Natija — shartga mos qatorlar. "
      "Testda tez yo‘l: shartni har qatorga qo‘llab, mos qatorlarni belgilang; NOT ni alohida tekshiring."),
    Q("SELECT * FROM teachers WHERE experience > 15 — nechta qator?", ["2", "3", "1", "4"], 0, "To‘g‘ri: 19 va 22."),
], [M("Belgilash", ["Shartni har qatorga qo‘llang (NOT va qavslarga e’tibor).", "Mos qatorlarni belgilang.", "Kerakli maydonlarni oling."])],
    [q_count("SELECT * FROM teachers WHERE experience > 15", "teachers", "easy"), q_count("SELECT * FROM teachers WHERE NOT category = 'professor' AND salary > 6000000", "teachers"),
     q_count("SELECT * FROM market WHERE NOT region LIKE '%n%' AND unit > 34", "market", "hard"),
     q_count("SELECT * FROM foods WHERE region LIKE '%in%' OR full_weight IN (36, 37, 54)", "foods", "hard"),
     q_count("SELECT * FROM teachers WHERE experience BETWEEN 10 AND 14", "teachers", "medium"),
     q_first("SELECT full_name FROM teachers WHERE category = 'first category' AND experience > 15", "teachers", "medium"),
     q_count("SELECT * FROM market WHERE price < 20000 OR region = 'China'", "market", "medium"),
     q_count("SELECT * FROM teachers WHERE full_name LIKE 'A%'", "teachers", "easy"),
     q_count("SELECT * FROM foods WHERE NOT (price_per_kg > 30000 OR full_weight > 60)", "foods", "hard"),
     q_count("SELECT * FROM teachers WHERE date_of_birth < '1980-01-01'", "teachers", "medium"),
     SQ("Access da «nomida n harfi bor» shartining yozilishi?", "LIKE \"*n*\"", ["LIKE \"%n\"", "= \"n\"", "IN (\"n\")"], "Access — *, SQL — %.", "medium")])

t08 = tur("SQL: saralash, agregat va guruhlash", "hisob", [
    T("ORDER BY, LIMIT, COUNT/SUM/AVG/MIN/MAX, GROUP BY",
      "ORDER BY maydon ASC (o‘sish, standart) / DESC (kamayish); LIMIT n (Access da TOP n) — dastlabki n ta qator (ORDER BY siz — saqlangan tartibda). "
      "Agregatlar: COUNT(*) — soni, SUM, AVG — o‘rtacha, MIN, MAX. GROUP BY — guruhlar bo‘yicha agregat; HAVING — guruhga shart. DISTINCT — "
      "takrorsiz. Testda tez yo‘l: avval WHERE, keyin ORDER BY, oxirida LIMIT."),
    Q("SELECT COUNT(*) FROM teachers WHERE category = 'professor' = ?", ["3", "2", "4", "8"], 0, "To‘g‘ri: 3 ta professor."),
], [M("Tartib", ["WHERE bilan tanlang.", "GROUP BY va agregatni hisoblang.", "ORDER BY, keyin LIMIT."])],
    [q_val("SELECT COUNT(*) FROM teachers WHERE category = 'professor'", "teachers", "easy"), q_val("SELECT MAX(salary) - MIN(salary) FROM teachers", "teachers", "easy"),
     q_val("SELECT AVG(experience) FROM teachers WHERE category = 'professor'", "teachers", "medium"),
     q_first("SELECT full_name FROM teachers WHERE NOT category = 'second category' AND experience >= 13 ORDER BY salary DESC", "teachers", "medium"),
     q_val("SELECT SUM(unit) FROM market WHERE region = 'Uzbekistan'", "market", "easy"),
     q_val("SELECT COUNT(DISTINCT category) FROM teachers", "teachers", "medium"),
     q_first("SELECT product_name FROM market ORDER BY total_cost DESC LIMIT 3", "market", "easy"),
     q_val("SELECT COUNT(*) FROM (SELECT category FROM teachers GROUP BY category HAVING COUNT(*) >= 2)", "teachers", "hard",
           "Nechta kategoriyada kamida 2 o‘qituvchi bor? (So‘rov natijasi)"),
     q_val("SELECT SUM(experience) FROM (SELECT experience FROM teachers ORDER BY experience DESC LIMIT 3)", "teachers", "medium"),
     q_first("SELECT food_name FROM foods ORDER BY price_per_kg ASC", "foods", "easy"),
     q_val("SELECT MIN(price) FROM market WHERE unit > 40", "market", "medium")])

t09 = tur("Bog‘langan jadvallarda qidirish (JOIN)", "hisob", [
    T("JOIN … ON",
      "Ikki jadvaldan: SELECT t.full_name, c.name FROM teachers t JOIN classes c ON c.teacher_id = t.id. INNER JOIN — ikkala jadvalda mosi bor "
      "qatorlar; LEFT JOIN — chapdagi hammasi (mosi yo‘q bo‘lsa NULL). Bog‘lovchi shart — tashqi kalit = birlamchi kalit. Testda tez yo‘l: tashqi "
      "kalit ustunini o‘qib, har qiymatga mos yozuvni toping."),
    Q("classes.teacher_id: 1, 3, 3, 6, NULL. INNER JOIN teachers natijasida nechta qator?", ["4", "5", "3", "8"], 0, "To‘g‘ri: NULL li sinfga mos o‘qituvchi yo‘q."),
], [M("Moslash", ["Tashqi kalit qiymatlarini yozing.", "Har biriga birlamchi kalit bo‘yicha yozuv toping.", "INNER — mosi borlar; LEFT — chapdagi hammasi."])],
    [q_count("SELECT * FROM classes c JOIN teachers t ON c.teacher_id = t.id", "classes", "easy"),
     q_count("SELECT * FROM classes c LEFT JOIN teachers t ON c.teacher_id = t.id", "classes", "medium"),
     q_val("SELECT COUNT(*) FROM classes c JOIN teachers t ON c.teacher_id = t.id WHERE t.full_name = 'Usmonova Xadicha'", "classes", "easy",
           "teachers jadvali bilan bog‘langan. Usmonova Xadicha nechta sinfga dars beradi? (So‘rov natijasi)"),
     q_val("SELECT COUNT(*) FROM teachers t LEFT JOIN classes c ON c.teacher_id = t.id WHERE c.class_id IS NULL", "classes", "hard",
           "teachers bilan bog‘langan. Sinfi yo‘q o‘qituvchilar soni (so‘rov natijasi)?"),
     q_val("SELECT SUM(t.experience) FROM classes c JOIN teachers t ON c.teacher_id = t.id", "classes", "hard", "teachers bilan bog‘langan. So‘rov natijasi (bitta son)?"),
     q_first("SELECT c.name FROM classes c JOIN teachers t ON c.teacher_id = t.id WHERE t.category = 'professor'", "classes", "medium"),
     q_val("SELECT COUNT(DISTINCT c.teacher_id) FROM classes c", "classes", "medium"),
     SQ("LEFT JOIN ning INNER JOIN dan farqi?", "chapdagi jadvalning mosi yo‘q qatorlari ham chiqadi (NULL bilan)", ["farqi yo‘q", "faqat o‘ngdagi chiqadi", "faqat bitta qator chiqadi"],
        "LEFT — chap to‘liq.", "medium"),
     SQ("JOIN da ON qismida odatda nima yoziladi?", "tashqi kalit = birlamchi kalit", ["ORDER BY", "LIMIT 1", "GROUP BY"], "Join condition."),
     q_val("SELECT MAX(t.salary) FROM classes c JOIN teachers t ON c.teacher_id = t.id", "classes", "medium", "teachers bilan bog‘langan. So‘rov natijasi?"),
     q_count("SELECT DISTINCT t.id FROM teachers t JOIN classes c ON c.teacher_id = t.id", "classes", "medium")])


def after(sqls, query):
    db = sqlite3.connect(":memory:")
    db.executescript("\n".join(l for l in DB.iterdump() if not l.startswith("BEGIN") and not l.startswith("COMMIT")))
    for s_ in sqls:
        db.execute(s_)
    return db.execute(query).fetchone()[0]


def q_mod(sqls, query, table, d="medium", ask="Shundan keyin so‘rov natijasi?"):
    v = after(sqls, query)
    return code_q(O(f"Jadval {TABLES[table]}. Quyidagi buyruqlar bajarildi, so‘ng {query} so‘rovi. {ask}", v, ["Buyruqlarni ketma-ket jadvalga qo‘llaymiz.", f"Natija: {v}."], d,
                    hint="Sonni kiriting"), ";\n".join(sqls) + ";", "sql")


t10 = tur("Ma’lumotlarni o‘zgartirish: INSERT, UPDATE, DELETE", "hisob", [
    T("O‘zgartiruvchi so‘rovlar",
      "INSERT INTO jadval (maydonlar) VALUES (…) — yangi yozuv; UPDATE jadval SET maydon = qiymat WHERE shart — o‘zgartirish (WHERE siz — hamma "
      "yozuv!); DELETE FROM jadval WHERE shart — o‘chirish (WHERE siz — hammasi). Jadval tuzilmasi: CREATE TABLE, ALTER TABLE, DROP TABLE. "
      "Testda tez yo‘l: har buyruqdan keyin jadvalni qisqacha yozib boring."),
    Q("DELETE FROM teachers (WHERE siz) nima qiladi?", ["barcha yozuvlarni o‘chiradi", "jadvalni o‘chiradi", "hech narsa", "birinchi yozuvni"], 0, "To‘g‘ri: jadval bo‘sh qoladi, tuzilma qoladi."),
], [M("Ketma-ket qo‘llash", ["Har buyruqni jadvalga qo‘llang.", "WHERE yo‘q bo‘lsa — hamma yozuv.", "Oxirida so‘rovni bajaring."])],
    [q_mod(["DELETE FROM teachers WHERE experience < 10"], "SELECT COUNT(*) FROM teachers", "teachers", "easy"),
     q_mod(["UPDATE teachers SET salary = salary + 300000 WHERE category = 'assistant'"], "SELECT salary FROM teachers WHERE id = 4", "teachers", "easy"),
     q_mod(["INSERT INTO market VALUES (8, 'Melon', 20, 15000, 300000, 'Uzbekistan')"], "SELECT COUNT(*) FROM market WHERE region = 'Uzbekistan'", "market", "easy"),
     q_mod(["UPDATE foods SET price_per_kg = price_per_kg * 2"], "SELECT MAX(price_per_kg) FROM foods", "foods", "medium"),
     q_mod(["DELETE FROM market WHERE price > 30000", "UPDATE market SET unit = unit - 10"], "SELECT SUM(unit) FROM market", "market", "hard"),
     q_mod(["UPDATE teachers SET category = 'professor' WHERE experience > 20"], "SELECT COUNT(*) FROM teachers WHERE category = 'professor'", "teachers", "medium"),
     SQ("Jadvalga yangi yozuv qo‘shuvchi buyruq?", "INSERT INTO", ["UPDATE", "ALTER TABLE", "SELECT INTO"], "Insert."),
     SQ("UPDATE da WHERE yozilmasa nima bo‘ladi?", "barcha yozuvlar o‘zgaradi", ["hech narsa o‘zgarmaydi", "xato beradi", "faqat birinchisi"], "Ehtiyot bo‘ling.", "medium"),
     SQ("Jadvalni butunlay (tuzilmasi bilan) o‘chirish?", "DROP TABLE", ["DELETE FROM", "TRUNCATE ROW", "REMOVE"], "Drop."),
     SQ("Jadvalga yangi maydon qo‘shish?", "ALTER TABLE … ADD", ["INSERT INTO … COLUMN", "UPDATE … SET COLUMN", "CREATE COLUMN"], "Alter.", "medium"),
     q_mod(["INSERT INTO foods VALUES (6, 'Kiwi', 40000, 20, 'Italy', 'Hayward')", "DELETE FROM foods WHERE full_weight > 50"], "SELECT COUNT(*) FROM foods", "foods", "medium")])

t11 = bilim("Normallashtirish",
            "Normallashtirish — takrorlanish (ortiqchalik) va anomaliyalarni (qo‘shish, o‘zgartirish, o‘chirishdagi muammolar) yo‘qotish uchun jadvallarni "
            "bo‘lish. 1NF — har katakda bitta (atomar) qiymat, takrorlanuvchi guruhlar yo‘q. 2NF — 1NF + kalit bo‘lmagan maydonlar butun kalitga bog‘liq "
            "(tarkibli kalitning bir qismiga emas). 3NF — 2NF + kalit bo‘lmagan maydonlar bir-biriga bog‘liq emas (tranzitiv bog‘liqlik yo‘q). Natija — "
            "bir necha bog‘langan jadval.",
            Q("«Telefonlar» katagida «90…, 93…» ikki raqam yozilgan. Qaysi normal shakl buzilgan?", ["1NF", "2NF", "3NF", "buzilmagan"], 0, "To‘g‘ri: qiymat atomar emas."),
            ["1NF — atomar qiymatlar.", "2NF — butun kalitga bog‘liqlik.", "3NF — tranzitiv bog‘liqlik yo‘q."],
            [SQ("Normallashtirishdan maqsad?", "takrorlanish va anomaliyalarni kamaytirish", ["jadvalni chiroyli qilish", "faylni siqish", "parol qo‘yish"], "Normalization."),
             SQ("1NF talabi?", "har katakda bitta atomar qiymat", ["har jadvalda kamida 2 kalit", "barcha maydonlar matn", "jadvalda 1 qator"], "Atomic."),
             SQ("3NF qaysi bog‘liqlikni yo‘qotadi?", "kalit bo‘lmagan maydonlar orasidagi (tranzitiv) bog‘liqlikni", ["kalitga bog‘liqlikni", "jadvallar bog‘lanishini", "indekslarni"], "Transitive.", "medium"),
             SQ("2NF qachon muhim?", "tarkibli kalitli jadvallarda", ["bitta qatorli jadvalda", "faqat matnli jadvalda", "hech qachon"], "Partial dependency.", "hard"),
             SQ("Normallashtirish natijasida odatda nima bo‘ladi?", "jadval bir nechta bog‘langan jadvalga bo‘linadi", ["jadvallar bitta jadvalga birlashadi", "ma’lumotlar o‘chadi", "kalitlar yo‘qoladi"],
                "Decomposition."),
             SQ("O‘zgartirish anomaliyasi nima?", "bir ma’lumot ko‘p joyda bo‘lib, hammasini o‘zgartirish kerak bo‘lishi", ["jadval o‘chishi", "parol unutilishi", "kalit yo‘qligi"], "Update anomaly.", "medium"),
             SQ("Har yozuvda o‘qituvchi ismi va uning kafedrasi telefoni takrorlanadi. Yechim?", "kafedralarni alohida jadvalga ajratish", ["telefonni o‘chirish", "ustunni yashirish", "hech narsa"],
                "3NF.", "medium"),
             SQ("Qaysi jadval 1NF da?", "har katakda bitta qiymat bo‘lgan jadval", ["bir katakda ro‘yxat bo‘lgan jadval", "takrorlanuvchi ustun guruhlari bor jadval", "sarlavhasiz jadval"], "1NF."),
             SQ("Ortiqchalik (redundancy) nima?", "bir xil ma’lumotning bir necha marta saqlanishi", ["ma’lumot yetishmasligi", "kalit yo‘qligi", "parol"], "Redundancy."),
             SQ("Normallashtirishdan keyin ma’lumot olish uchun ko‘pincha nima kerak bo‘ladi?", "JOIN (jadvallarni bog‘lash)", ["DROP", "faqat Excel", "arxivlash"], "Join."),
             SQ("Qo‘shish anomaliyasi misoli?", "kurs yo‘q talabani qo‘shib bo‘lmasligi (kurs maydoni kalitda)", ["jadval nomi uzun", "maydon turi matn", "parol yo‘q"], "Insert anomaly.", "hard")])

ATT = {
    "7.1.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Quyidagilardan qaysi biri ma’lumotlar bazasini boshqarish tizimi (MBBT)?", "MS Access", ["MS Word", "MS Paint", "Notepad"],
                                                       "Access — MBBT.", "easy")),
    "7.1.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Ma’lumotlar o‘zaro bog‘langan jadvallar ko‘rinishida saqlanadigan model qaysi?", "relyatsion model", ["ierarxik model", "tarmoqli model",
                                                                                                                                       "hujjatli model"], "Jadval — relation.", "easy")),
    "7.1.03": A("Attestatsiyaga o‘xshash savol", 0, O("Jadvalda 12 ta yozuv va 5 ta maydon bor. Jadvalda jami nechta katak (qiymat)?", 60, ["12 · 5 = 60."], "easy")),
    "7.1.04": A("Attestatsiyaga o‘xshash savol", 0, SQ("«O‘quvchilar» jadvalida qaysi maydon birlamchi kalit bo‘la oladi?", "o‘quvchi ID raqami", ["familiya", "sinf", "tug‘ilgan yil"],
                                                       "Yagona va takrorlanmas.", "easy")),
    "7.1.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("«Sinflar» va «O‘quvchilar» jadvallari (har sinfda ko‘p o‘quvchi) orasidagi bog‘lanish turi?", "birga-ko‘p (1:M)",
                                                       ["birga-bir (1:1)", "ko‘pga-ko‘p (M:M)", "bog‘lanish yo‘q"], "Bir sinf — ko‘p o‘quvchi.", "easy")),
    # 18267 (Attestatsiya 2022-10) shakli
    "7.1.06": A("Attestatsiyaga o‘xshash savol", 0, SQ("Access da ma’lumotlarni qulay kiritish uchun mo‘ljallangan obyekt qaysi?", "forma (Форма)", ["hisobot (Отчёт)", "makros", "modul"],
                                                       "Forma — kiritish.", "easy")),
    # 17982 (Attestatsiya 2024-04)
    "7.1.07": A("Attestatsiya, 2024-aprel", 0, q_list("SELECT full_name, category, salary FROM teachers WHERE NOT category = 'second category' AND experience >= 13 ORDER BY salary DESC", "teachers",
                                                     ["SELECT full_name, category, salary FROM teachers WHERE NOT category = 'second category' AND experience >= 13 ORDER BY salary ASC",
                                                      "SELECT full_name, category, salary FROM teachers WHERE NOT category = 'second category' AND experience >= 12 ORDER BY salary DESC LIMIT 3",
                                                      "SELECT full_name, category, salary FROM teachers WHERE NOT category = 'professor' AND experience >= 3 ORDER BY salary DESC LIMIT 3"])),
    # 19483 (Attestatsiya 2024-10)
    "7.1.08": A("Attestatsiya, 2024-oktabr", 0, code_q(O(f"Jadval {TABLES['teachers']}. So‘rov natijasining experience maydonidagi eng kichik va eng katta qiymatlarining o‘rta arifmetigini toping.",
                                                       (min(r[4] for r in rows("SELECT * FROM teachers WHERE NOT category = 'assistant' LIMIT 5")) +
                                                        max(r[4] for r in rows("SELECT * FROM teachers WHERE NOT category = 'assistant' LIMIT 5"))) // 2,
                                                       ["LIMIT 5 — assistant bo‘lmagan dastlabki 5 yozuv: id 1, 2, 3, 5, 6 (experience 12, 19, 22, 14, 12).", "(12 + 22) / 2 = 17."], "medium"),
                                                     "SELECT * FROM teachers WHERE NOT category=\"assistant\" LIMIT 5;", "sql")),
    "7.1.09": A("Attestatsiyaga o‘xshash savol", 0, q_count("SELECT * FROM classes c JOIN teachers t ON c.teacher_id = t.id WHERE t.experience > 15", "classes", "medium")),
    "7.1.10": A("Attestatsiyaga o‘xshash savol", 0, q_mod(["DELETE FROM teachers WHERE category = 'second category'"], "SELECT COUNT(*) FROM teachers", "teachers", "easy")),
    "7.1.11": A("Attestatsiyaga o‘xshash savol", 0, SQ("Birinchi normal shakl (1NF) talabi qaysi?", "har katakda bitta (atomar) qiymat", ["har jadvalda tashqi kalit", "barcha maydonlar raqamli",
                                                                                                                         "jadvalda faqat bitta yozuv"], "Atomarlik.", "easy")),
}

if __name__ == "__main__":
    yoz("7.1", [(f"7.1.{i:02d}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, t11], 1)], ATT)

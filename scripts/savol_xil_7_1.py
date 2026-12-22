"""7.1 Ma'lumotlar bazalari — moslashtirish va ko'p javobli savollar (SQL natijalari sqlite3 da bajarib olinadi)."""
import sqlite3

from savol_xil_yordam import K, KX, M, add

T = [(1, "Akbarov Botir", "1988-06-14", "first category", 12, 6200000), (2, "Ashurov Umid", "1974-08-04", "professor", 19, 6800000),
     (3, "Usmonova Xadicha", "1964-01-01", "first category", 22, 7200000), (4, "Rahimov Farhod", "1994-09-26", "assistant", 3, 5200000),
     (5, "Qurbonova Kamola", "1976-12-24", "second category", 14, 6600000), (6, "Rasulov Begzod", "1980-03-29", "professor", 12, 7100000),
     (7, "Akramova Malika", "1985-06-14", "professor", 13, 6900000), (8, "Jamilov Valijon", "1992-04-10", "second category", 8, 5700000)]
C = [(1, "9-A", 1), (2, "9-B", 3), (3, "10-A", 3), (4, "11-A", 6), (5, "11-B", None)]

DB = sqlite3.connect(":memory:")
DB.execute("CREATE TABLE teachers(id, full_name, date_of_birth, category, experience, salary)")
DB.executemany("INSERT INTO teachers VALUES (?,?,?,?,?,?)", T)
DB.execute("CREATE TABLE classes(class_id, name, teacher_id)")
DB.executemany("INSERT INTO classes VALUES (?,?,?)", C)

T_TXT = ("Jadval teachers(id, full_name, date_of_birth, category, experience, salary): "
         + "; ".join(f"{r[0]} {r[1]}, {r[2]}, {r[3]}, {r[4]}, {r[5]}" for r in T) + ".")
C_TXT = "Jadval classes(class_id, name, teacher_id): " + "; ".join(f"{r[0]} {r[1]}, {r[2] if r[2] else 'NULL'}" for r in C) + "."


def q(sql):
    return DB.execute(sql).fetchall()


def n(sql):
    return str(len(q(sql)))


def v(sql):
    r = q(sql)[0][0]
    return str(int(r)) if isinstance(r, float) and r.is_integer() else str(r)


W = ["SELECT * FROM teachers WHERE experience > 15", "SELECT * FROM teachers WHERE category = 'professor'",
     "SELECT * FROM teachers WHERE salary < 5500000", "SELECT * FROM teachers WHERE experience BETWEEN 10 AND 14",
     "SELECT * FROM teachers WHERE salary > 6000000"]
G = ["SELECT COUNT(*) FROM teachers WHERE category = 'second category'", "SELECT MAX(experience) FROM teachers",
     "SELECT COUNT(DISTINCT category) FROM teachers", "SELECT MIN(experience) FROM teachers WHERE category = 'professor'"]
J = ["SELECT * FROM classes c JOIN teachers t ON c.teacher_id = t.id",
     "SELECT * FROM classes c LEFT JOIN teachers t ON c.teacher_id = t.id",
     "SELECT * FROM classes WHERE teacher_id IS NULL",
     "SELECT DISTINCT t.id FROM classes c JOIN teachers t ON c.teacher_id = t.id"]
def uniq(pairs):
    assert len({r for _l, r in pairs}) == len(pairs), pairs
    return pairs


def ddl(sql_list):
    """INSERT/UPDATE/DELETE dan keyin teachers dagi qatorlar soni (har biri alohida, toza nusxada)."""
    out = []
    for s in sql_list:
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE teachers(id, full_name, date_of_birth, category, experience, salary)")
        db.executemany("INSERT INTO teachers VALUES (?,?,?,?,?,?)", T)
        db.execute(s)
        out.append(db.execute("SELECT COUNT(*) FROM teachers").fetchone()[0])
    return out


DML = ["DELETE FROM teachers WHERE experience < 10", "INSERT INTO teachers VALUES (9, 'Nazarov Ali', '1999-01-01', 'assistant', 1, 5000000)",
       "DELETE FROM teachers WHERE category = 'professor'", "UPDATE teachers SET salary = salary + 100000"]
DML_N = ddl(DML)

QS = {
    "7.1.01": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("ma’lumotlar bazasi", "tartiblangan, o‘zaro bog‘langan ma’lumotlar to‘plami"), ("MBBT", "bazani yaratish va boshqarish dasturi"),
            ("SQL", "ma’lumotlar bazasiga so‘rovlar tili"), ("MS Access", "relyatsion MBBT namunasi")],
            ["Baza — ma’lumotlar, MBBT — uni boshqaradigan dastur.", "SQL — so‘rovlar tili."], difficulty="easy"),
        K(0, "Qaysilari MBBT (ma’lumotlar bazasini boshqarish tizimi)? Barcha to‘g‘ri javoblarni belgilang.",
          ["MySQL", "PostgreSQL", "MS Access", "MS Word", "Paint"], [0, 1, 2],
          ["MBBT — bazalar bilan ishlaydigan dasturlar.", "Word va Paint — matn va grafik muharrirlari."], difficulty="easy"),
    ],
    "7.1.02": [
        M(0, "Misolni ma’lumotlar modeli bilan moslashtiring.", [
            ("kompyuterdagi papkalar tuzilmasi", "ierarxik"), ("bir-biriga bog‘langan jadvallar", "relyatsion"),
            ("ijtimoiy tarmoqdagi do‘stlar aloqasi", "tarmoqli"), ("bitta ro‘yxat ko‘rinishidagi jadval", "jadvalli (yassi)")],
            ["Ierarxik — daraxt, tarmoqli — ixtiyoriy aloqalar, relyatsion — jadvallar.", "Har bir misol tuzilmasini tasavvur qiling."]),
        K(0, "Relyatsion model haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["ma’lumotlar jadvallarda saqlanadi", "jadvallar kalitlar orqali bog‘lanadi", "so‘rovlar SQL tilida yoziladi",
           "ma’lumotlar faqat daraxt ko‘rinishida", "har bir yozuvning bir nechta otasi bor"], [0, 1, 2],
          ["Relyatsion — jadval (munosabat) asosidagi model.", "Daraxt — ierarxik, ko‘p ota — tarmoqli model."]),
    ],
    "7.1.03": [
        M(0, "Jadval elementini ta’rifi bilan moslashtiring.", [
            ("yozuv", "jadvaldagi bitta qator"), ("maydon", "jadvaldagi bitta ustun"), ("maydon turi", "ustundagi qiymatlar turi (son, matn, sana)"),
            ("maydon nomi", "ustun sarlavhasi")],
            ["Qator — yozuv, ustun — maydon.", "Har maydonning nomi va turi bor."], difficulty="easy"),
        KX(0, f"{T_TXT} Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"jadvalda {len(T)} ta yozuv bor", True), ("jadvalda 6 ta maydon bor", True), ("experience maydoni sonli", True),
            ("jadvalda 6 ta yozuv bor", len(T) == 6), ("full_name maydoni sonli", False)],
           ["Yozuvlar — qatorlar, maydonlar — ustunlar.", "8 ta yozuv, 6 ta maydon."]),
    ],
    "7.1.04": [
        M(0, "Kalit turini ta’rifi bilan moslashtiring.", [
            ("birlamchi kalit", "har yozuvni yagona aniqlaydi, takrorlanmaydi"), ("tashqi kalit", "boshqa jadvalning birlamchi kalitiga havola"),
            ("tarkibiy kalit", "bir nechta maydondan iborat kalit"), ("sun’iy kalit (id)", "faqat aniqlash uchun qo‘shilgan raqam")],
            ["Birlamchi — o‘z jadvalida, tashqi — boshqa jadvalga bog‘lanish.", "Tarkibiy — bir nechta maydon birgalikda."]),
        K(0, "Qaysi maydonlar birlamchi kalit bo‘la oladi (har kishi uchun takrorlanmaydi)? Barcha to‘g‘ri javoblarni belgilang.",
          ["JSHSHIR (shaxsiy raqam)", "pasport seriya-raqami", "talaba ID raqami", "familiya", "tug‘ilgan yil"], [0, 1, 2],
          ["Birlamchi kalit takrorlanmasligi va bo‘sh bo‘lmasligi kerak.", "Familiya va tug‘ilgan yil takrorlanishi mumkin."]),
    ],
    "7.1.05": [
        M(0, "Bog‘lanishni bog‘lanish turi bilan moslashtiring.", [
            ("fuqaro va uning pasporti", "birga-bir (1:1)"), ("sinf va o‘quvchilar", "birga-ko‘p (1:N)"),
            ("o‘quvchilar va fanlar", "ko‘pga-ko‘p (M:N)")],
            ["Har tomonda bitta yoki ko‘p yozuv mos kelishini tekshiring.", "Ko‘pga-ko‘p oraliq jadval orqali amalga oshiriladi."]),
        K(0, "Birga-ko‘p (1:N) bog‘lanishga qaysilar misol bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["bo‘lim va xodimlar", "muallif va uning kitoblari (har kitob bitta muallifli)", "mijoz va uning buyurtmalari",
           "fuqaro va pasport", "talabalar va kurslar (har talaba ko‘p kursda)"], [0, 1, 2],
          ["1:N — bir tomonda bitta, ikkinchisida ko‘p.", "Pasport — 1:1, talaba–kurs — M:N."]),
    ],
    "7.1.06": [
        M(0, "MS Access obyektini vazifasi bilan moslashtiring.", [
            ("jadval (Таблица)", "ma’lumotlarni saqlaydi"), ("so‘rov (Запрос)", "shart bo‘yicha ma’lumotlarni tanlaydi"),
            ("forma (Форма)", "ma’lumot kiritish uchun qulay oyna"), ("hisobot (Отчёт)", "chop etish uchun chiroyli ko‘rinish"),
            ("makros", "amallarni avtomatlashtiradi")],
            ["Jadval — saqlash, so‘rov — tanlash, forma — kiritish, hisobot — chop etish.", "Makros — amallar ketma-ketligi."]),
        K(0, "MS Access da jadval qaysi rejimlarda ochiladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["Режим таблицы (ma’lumotlarni ko‘rish)", "Конструктор (tuzilmani o‘zgartirish)", "jadvalni ma’lumot kiritish uchun ochish",
           "Слайд-шоу", "Разметка страницы"], [0, 1, 2],
          ["Jadval — ma’lumot rejimi va konstruktor.", "Слайд-шоу va Разметка — boshqa dasturlar rejimlari."]),
    ],
    "7.1.07": [
        M(0, f"{T_TXT} So‘rovni u qaytaradigan qatorlar soni bilan moslashtiring.", uniq([(s, n(s)) for s in W]),
          ["WHERE sharti har yozuvga alohida tekshiriladi.", "BETWEEN chegaralarni ham o‘z ichiga oladi."]),
        KX(0, f"{T_TXT} SELECT full_name FROM teachers WHERE experience > 12 AND salary > 6700000 so‘rovi natijasida kimlar bor? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(r[1], (r[1],) in q("SELECT full_name FROM teachers WHERE experience > 12 AND salary > 6700000")) for r in T[:7]],
           ["Ikkala shart ham bajarilishi kerak (AND).", "Staj 12 dan katta va maosh 6 700 000 dan katta."]),
    ],
    "7.1.08": [
        M(0, f"{T_TXT} So‘rovni natija bilan moslashtiring.", uniq([(s, v(s)) for s in G]),
          ["COUNT — soni, MAX/MIN — eng katta/kichik, DISTINCT — takrorsiz.", "Kategoriyalar: first, professor, assistant, second."]),
        KX(0, f"{T_TXT} SELECT category, COUNT(*) FROM teachers GROUP BY category natijasida qaysi qatorlar bor? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{c}, {k}", (c, k) in q("SELECT category, COUNT(*) FROM teachers GROUP BY category"))
            for c, k in (("professor", 3), ("first category", 2), ("second category", 2), ("assistant", 2), ("professor", 2))],
           ["GROUP BY bir xil kategoriyalarni bitta qatorga yig‘adi.", "professor — 3, first — 2, second — 2, assistant — 1."]),
    ],
    "7.1.09": [
        M(0, f"{T_TXT} {C_TXT} So‘rovni qaytaradigan qatorlar soni bilan moslashtiring.", uniq([(s, n(s)) for s in J]),
          ["JOIN — faqat mosi bor qatorlar; LEFT JOIN — chap jadvalning hammasi.", "NULL teacher_id ga mos o‘qituvchi yo‘q."]),
        KX(0, f"{T_TXT} {C_TXT} SELECT t.full_name FROM classes c JOIN teachers t ON c.teacher_id = t.id natijasida kimlar bor? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(r[1], (r[1],) in q("SELECT t.full_name FROM classes c JOIN teachers t ON c.teacher_id = t.id")) for r in T[:6]],
           ["teacher_id qiymatlari: 1, 3, 3, 6.", "Shu id li o‘qituvchilar natijaga kiradi."]),
    ],
    "7.1.10": [
        M(0, f"{T_TXT} Har buyruq alohida bajarildi. Buyruqni undan keyingi yozuvlar soni bilan moslashtiring.",
          uniq([(s, str(k)) for s, k in zip(DML, DML_N)]),
          ["DELETE — o‘chiradi, INSERT — qo‘shadi, UPDATE — sonni o‘zgartirmaydi.", "Avval shartga mos yozuvlarni sanang."]),
        K(0, "Qaysi buyruqlar jadvaldagi ma’lumotni o‘zgartiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["INSERT INTO", "UPDATE … SET", "DELETE FROM", "SELECT", "SELECT COUNT(*)"], [0, 1, 2],
          ["DML buyruqlari: INSERT, UPDATE, DELETE.", "SELECT — faqat o‘qiydi."]),
    ],
    "7.1.11": [
        M(0, "Normal shaklni talabi bilan moslashtiring.", [
            ("1NF", "har katakda bitta (atomar) qiymat"), ("2NF", "kalit bo‘lmagan maydonlar butun kalitga bog‘liq"),
            ("3NF", "kalit bo‘lmagan maydonlar bir-biriga bog‘liq emas (tranzitivlik yo‘q)")],
            ["Har keyingi shakl oldingisini talab qiladi.", "1NF — atomarlik, 2NF — to‘liq bog‘liqlik, 3NF — tranzitivlik yo‘q."]),
        K(0, "Normallashtirishning foydasi nimada? Barcha to‘g‘ri javoblarni belgilang.",
          ["takrorlanuvchi ma’lumot kamayadi", "o‘zgartirishdagi anomaliyalar kamayadi", "ma’lumotlar yaxlitligi oshadi",
           "jadvallar soni har doim kamayadi", "so‘rovlar har doim tezlashadi"], [0, 1, 2],
          ["Normallashtirish — jadvallarni to‘g‘ri bo‘lish.", "Jadvallar soni odatda ortadi, tezlik har doim ham oshmaydi."]),
    ],
}

if __name__ == "__main__":
    add("7.1", QS)

"""7.1 Ma'lumotlar bazasi va SQL — dars matni (20.12). SQL natijalari sqlite3 da tekshirilgan."""
from dars_matn_yordam import C, KOD, MM, T, TB, yoz

KITOB = TB("Namuna jadval: kitoblar", ["id", "nomi", "muallif", "yil", "narx", "janr"], [
    ["1", "O‘tkan kunlar", "Qodiriy", "1926", "45000", "roman"],
    ["2", "Mehrobdan chayon", "Qodiriy", "1929", "40000", "roman"],
    ["3", "Sariq devni minib", "Xudoyberdiyev", "1968", "30000", "qissa"],
    ["4", "Shum bola", "G‘afur G‘ulom", "1936", "25000", "qissa"],
    ["5", "Kecha va kunduz", "Cho‘lpon", "1936", "50000", "roman"],
    ["6", "Ufq", "Said Ahmad", "1964", "35000", "roman"],
])

D01 = [
    T("Ma’lumotlar bazasi", """
**Ma’lumotlar bazasi (MB)** — ma’lum bir sohaga oid, tartiblangan va o‘zaro bog‘langan ma’lumotlar to‘plami (kutubxona fondi, maktab o‘quvchilari, do‘kon tovarlari).

**MBBT (ma’lumotlar bazasini boshqarish tizimi)** — MB yaratish, to‘ldirish, qidirish va o‘zgartirish dasturi.

MBBT misollari: **MS Access**, **MySQL**, **PostgreSQL**, **Oracle**, **SQLite**, MS SQL Server. Excel va Word — MBBT emas.
"""),
    C("Attestatsiyada diqqat", """
«Qaysi biri MBBT?» — Access, MySQL, Oracle, PostgreSQL. **SQL** — MBBT emas, balki so‘rovlar **tili**.
"""),
]

D02 = [
    TB("Ma’lumotlar modellari", ["Model", "Tuzilishi", "Misol"], [
        ["Ierarxik", "daraxt: har bir yozuvning bitta «ota»si bor", "papkalar tuzilmasi, tashkilot tuzilmasi"],
        ["Tarmoqli", "graf: yozuvning bir nechta «ota»si bo‘lishi mumkin", "transport yo‘llari tarmog‘i"],
        ["Relyatsion", "o‘zaro bog‘langan ikki o‘lchovli jadvallar", "Access, MySQL bazalari"],
    ]),
    MM("Ierarxik va tarmoqli model", """
flowchart TD
  M["Maktab"] --> S1["9-A"]
  M --> S2["9-B"]
  S1 --> O1["O‘quvchi 1"]
  S1 --> O2["O‘quvchi 2"]
  S2 --> O3["O‘quvchi 3"]
""", "Ierarxik model: maktab, uning sinflari va har sinfning o‘quvchilari daraxt ko‘rinishida"),
    C("Attestatsiyada diqqat", """
Jadvallar — **relyatsion**; daraxt (bitta ota) — **ierarxik**; bir nechta ota — **tarmoqli**.
"""),
]

D03 = [
    T("Jadval tuzilishi", """
Relyatsion bazada ma’lumot **jadvallarda** saqlanadi:
- **Maydon (ustun, atribut)** — bitta xususiyat: nomi, yil, narx. Har maydonning nomi va **turi** bor (matn, son, sana, mantiqiy).
- **Yozuv (qator, kortej)** — bitta obyekt haqidagi to‘liq ma’lumot.
- **Katak** — yozuv va maydon kesishmasidagi bitta qiymat.

Kataklar soni = **yozuvlar soni × maydonlar soni**.
"""),
    KITOB,
    T("Hisoblash", """
Yuqoridagi jadvalda **6 ta maydon** (id, nomi, muallif, yil, narx, janr) va **6 ta yozuv** bor → 6 · 6 = **36** katak. Sarlavha qatori yozuv hisoblanmaydi.
"""),
    C("Attestatsiyada diqqat", """
Maydonlar sonini sanashda **id** ham kiradi. Sarlavha (maydon nomlari) yozuvlar soniga qo‘shilmaydi.
"""),
]

D04 = [
    T("Kalitlar", """
- **Birlamchi kalit (PRIMARY KEY)** — har bir yozuvni **yagona** aniqlovchi maydon. Qiymatlari **takrorlanmaydi** va **bo‘sh bo‘lmaydi** (NULL emas). Odatda id, pasport raqami, JSHSHIR.
- **Tashqi kalit (FOREIGN KEY)** — boshqa jadvalning birlamchi kalitiga havola qiluvchi maydon; jadvallarni bog‘laydi.
- **Tarkibiy kalit** — bir nechta maydondan iborat birlamchi kalit.
"""),
    T("Misol", """
«Kitoblar» jadvalida birlamchi kalit bo‘la oladi: **id** (yoki ISBN). Bo‘la olmaydi: muallif (bitta muallifning ko‘p kitobi bor), yil, janr — qiymatlari **takrorlanadi**.
"""),
    C("Attestatsiyada diqqat", """
Ism, familiya, tug‘ilgan yil — takrorlanishi mumkin, shuning uchun birlamchi kalit bo‘lmaydi. To‘g‘ri javob — **ID raqami**.
"""),
]

D05 = [
    TB("Bog‘lanish turlari", ["Tur", "Ma’nosi", "Misol"], [
        ["Birga-bir (1:1)", "bir yozuvga ikkinchi jadvaldan faqat bitta yozuv mos", "fuqaro — pasport"],
        ["Birga-ko‘p (1:M)", "bir yozuvga ko‘p yozuv mos", "sinf — o‘quvchilar, muallif — kitoblar"],
        ["Ko‘pga-ko‘p (M:M)", "ikkala tomonda ham ko‘p", "talabalar — fanlar, o‘quvchilar — to‘garaklar"],
    ]),
    MM("Bog‘langan jadvallar (birga-ko‘p)", """
flowchart TD
  M["mualliflar<br/>id (PK), ism"] -- "1 : M" --> K["kitoblar<br/>id (PK), nomi, muallif_id (FK)"]
""", "Birga-ko‘p bog‘lanish: mualliflar jadvalining id maydoni kitoblar jadvalidagi muallif_id tashqi kalitiga bog‘langan"),
    T("Ko‘pga-ko‘p qanday amalga oshiriladi", """
M:M bog‘lanish uchun **oraliq jadval** yaratiladi: «talaba_fan(talaba_id, fan_id)». Shunda bitta M:M ikkita 1:M ga ajraladi.
"""),
    C("Attestatsiyada diqqat", """
Bog‘lanish turini aniqlashda **ikkala yo‘nalishni** tekshiring: «bir sinfda ko‘p o‘quvchi, bir o‘quvchi bitta sinfda» → 1:M.
"""),
]

D06 = [
    TB("MS Access obyektlari", ["Obyekt", "Vazifa"], [
        ["Jadval (Таблица)", "ma’lumotlar saqlanadi — asosiy obyekt"], ["So‘rov (Запрос)", "shart bo‘yicha tanlash, hisoblash, o‘zgartirish"],
        ["Forma (Форма)", "ma’lumotlarni qulay kiritish va ko‘rish"], ["Hisobot (Отчёт)", "chop etish uchun chiroyli ko‘rinish"],
        ["Makros, modul", "amallarni avtomatlashtirish (VBA)"],
    ]),
    T("Access haqida", """
Access bazasi bitta faylda saqlanadi: **.accdb** (eski versiyada .mdb). Jadval ikki rejimda ochiladi: «Режим таблицы» (ma’lumot kiritish) va «Конструктор» (maydonlar nomi va turini belgilash).
"""),
    C("Attestatsiyada diqqat", """
Ma’lumot **jadvalda** saqlanadi; forma — kiritish uchun, hisobot — chop etish uchun, so‘rov — tanlash uchun.
"""),
]

D07 = [
    T("SELECT", """
**SQL** — relyatsion bazalar bilan ishlash tili. Tanlash so‘rovi:

SELECT maydonlar FROM jadval WHERE shart;

- **SELECT \\*** — barcha maydonlar;
- **WHERE** — shart: =, <>, <, >, <=, >=, AND, OR, NOT;
- **BETWEEN a AND b** — oraliq (chegaralar kiradi);
- **IN (…)** — ro‘yxatdan biri;
- **LIKE** — andoza: % — istalgan belgilar, _ — bitta belgi;
- **IS NULL** — bo‘sh qiymat.
"""),
    KITOB,
    KOD("So‘rovlar va natijalar", """
SELECT nomi FROM kitoblar WHERE janr = 'roman' AND narx >= 40000;
-- O‘tkan kunlar, Mehrobdan chayon, Kecha va kunduz

SELECT COUNT(*) FROM kitoblar WHERE yil BETWEEN 1930 AND 1970;
-- 4

SELECT nomi FROM kitoblar WHERE muallif LIKE 'Q%';
-- O‘tkan kunlar, Mehrobdan chayon
""", lang="sql"),
    C("Attestatsiyada diqqat", """
Shartni **har bir yozuvga** alohida tekshiring va mos kelganlarini yozib boring. BETWEEN chegaralarni **o‘z ichiga oladi**. AND — ikkala shart, OR — kamida bittasi.
"""),
]

D08 = [
    T("Saralash va agregat funksiyalar", """
- **ORDER BY maydon** — o‘sish tartibida; **DESC** — kamayish; **LIMIT n** — birinchi n ta qator.
- Agregatlar: **COUNT**, **SUM**, **AVG**, **MIN**, **MAX**. COUNT(DISTINCT maydon) — takrorsiz qiymatlar soni.
- **GROUP BY maydon** — qatorlarni guruhlab, har guruh uchun agregat hisoblash.
- **HAVING** — guruhlarga shart (WHERE esa qatorlarga).
"""),
    KOD("Natijalar (yuqoridagi «kitoblar» jadvali)", """
SELECT nomi, narx FROM kitoblar ORDER BY narx DESC LIMIT 2;
-- Kecha va kunduz 50000; O‘tkan kunlar 45000

SELECT janr, COUNT(*), AVG(narx) FROM kitoblar GROUP BY janr;
-- qissa 2 27500; roman 4 42500

SELECT janr, MAX(narx) - MIN(narx) FROM kitoblar
GROUP BY janr HAVING COUNT(*) > 2;
-- roman 15000

SELECT COUNT(DISTINCT muallif) FROM kitoblar;
-- 5
""", lang="sql"),
    C("Attestatsiyada diqqat", """
SQL bajarilish tartibi: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT. Avval qatorlar WHERE bilan filtrlanadi, keyin guruhlanadi.
"""),
]

D09 = [
    T("JOIN", """
**JOIN** — bog‘langan jadvallardan ma’lumotni birga olish:
- **INNER JOIN** (JOIN) — faqat **ikkala** jadvalda mosi bor qatorlar;
- **LEFT JOIN** — chap jadvalning **barcha** qatorlari; mosi bo‘lmasa, o‘ng tomon NULL;
- **RIGHT JOIN** — o‘ng jadvalning barcha qatorlari.
"""),
    TB("sinflar", ["id", "nomi", "rahbar_id"], [["1", "8-A", "2"], ["2", "8-B", "NULL"], ["3", "9-A", "5"], ["4", "9-B", "2"]]),
    TB("ustozlar", ["id", "ism"], [["2", "Karimova"], ["5", "Toshev"], ["7", "Nazarov"]]),
    KOD("JOIN natijalari", """
SELECT s.nomi, u.ism FROM sinflar s
JOIN ustozlar u ON s.rahbar_id = u.id;
-- 8-A Karimova; 9-A Toshev; 9-B Karimova   (3 qator)

SELECT s.nomi, u.ism FROM sinflar s
LEFT JOIN ustozlar u ON s.rahbar_id = u.id;
-- yuqoridagilar + 8-B NULL                  (4 qator)
""", lang="sql"),
    C("Attestatsiyada diqqat", """
NULL hech narsaga teng emas — INNER JOIN da bunday qator **tushib qoladi**. Rahbarlik qilmagan Nazarov ikkala so‘rovda ham chiqmaydi (u faqat RIGHT JOIN da chiqardi).
"""),
]

D10 = [
    T("Ma’lumotlarni o‘zgartirish", """
- **INSERT INTO jadval (maydonlar) VALUES (…)** — yangi yozuv qo‘shish;
- **UPDATE jadval SET maydon = qiymat WHERE shart** — o‘zgartirish;
- **DELETE FROM jadval WHERE shart** — o‘chirish.

**WHERE siz** UPDATE va DELETE **barcha** yozuvlarga ta’sir qiladi!
"""),
    KOD("Ketma-ket o‘zgarishlar (yuqoridagi «kitoblar» jadvali)", """
UPDATE kitoblar SET narx = narx + 5000 WHERE janr = 'qissa';
-- 3-kitob: 35000, 4-kitob: 30000

DELETE FROM kitoblar WHERE yil < 1930;
-- 1 va 2-kitoblar o‘chadi

SELECT COUNT(*), SUM(narx) FROM kitoblar;
-- 4 150000
""", lang="sql"),
    C("Attestatsiyada diqqat", """
O‘zgarishlarni **tartib bilan** qo‘llang: keyingi so‘rov oldingi o‘zgarishdan keyingi jadval bilan ishlaydi. DELETE yozuvni o‘chiradi, maydonni emas.
"""),
]

D11 = [
    T("Normallashtirish", """
**Normallashtirish** — jadvallar tuzilishini takrorlanish va anomaliyalarni (qo‘shish, o‘zgartirish, o‘chirishdagi xatolarni) kamaytiradigan qilib o‘zgartirish.

1. **1NF** — har katakda **bitta (atomar)** qiymat; takrorlanuvchi guruhlar yo‘q. «Telefonlar: 90…, 93…» bitta katakda — 1NF buzilgan.
2. **2NF** — 1NF + har bir kalit bo‘lmagan maydon **butun** birlamchi kalitga bog‘liq (tarkibiy kalitning bir qismiga emas).
3. **3NF** — 2NF + kalit bo‘lmagan maydonlar bir-biriga bog‘liq emas (tranzitiv bog‘liqlik yo‘q).
"""),
    T("Misol", """
«buyurtmalar(id, mijoz, mijoz_telefoni, tovar)» — mijoz telefoni har buyurtmada takrorlanadi. Yechim: «mijozlar(id, ism, telefon)» jadvalini ajratib, buyurtmalarda faqat mijoz_id saqlash (3NF).
"""),
    C("Attestatsiyada diqqat", """
1NF — **atomar qiymat**. Normallashtirish maqsadi — **takrorlanishni** va anomaliyalarni kamaytirish.
"""),
]

if __name__ == "__main__":
    yoz("7.1", [("7.1.01", D01), ("7.1.02", D02), ("7.1.03", D03), ("7.1.04", D04), ("7.1.05", D05), ("7.1.06", D06),
                ("7.1.07", D07), ("7.1.08", D08), ("7.1.09", D09), ("7.1.10", D10), ("7.1.11", D11)])

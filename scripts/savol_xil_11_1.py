"""11.1 Axborot xavfsizligi va kriptografiya — moslashtirish va ko'p javobli savollar (shifrlar hisoblanadi)."""
import string

from savol_xil_yordam import K, KX, M, add

AB = string.ascii_uppercase


def caesar(s, k):
    return "".join(AB[(AB.index(c) + k) % 26] for c in s)


def atbash(s):
    return "".join(AB[25 - AB.index(c)] for c in s)


WORDS = [("KITOB", 3), ("MAKTAB", 5), ("DARS", 1), ("ZARB", 2)]

QS = {
    "11.1.01": [
        M(0, "Axborot xavfsizligi xususiyatini ta’rifi bilan moslashtiring.", [
            ("maxfiylik", "ma’lumotni faqat ruxsati borlar ko‘radi"), ("yaxlitlik", "ma’lumot ruxsatsiz o‘zgartirilmaydi"),
            ("foydalanuvchanlik", "kerak bo‘lganda ma’lumotdan foydalanish mumkin")],
            ["Uch asosiy xususiyat: maxfiylik, yaxlitlik, foydalanuvchanlik.", "Har biri bitta tahdidga qarshi."]),
        K(0, "Qaysilari axborot xavfsizligiga tahdidlar? Barcha to‘g‘ri javoblarni belgilang.",
          ["fishing", "zararli dasturlar", "parolni boshqalarga aytish", "antivirusni yangilash", "zaxira nusxa olish"], [0, 1, 2],
          ["Tahdid — xavf tug‘diradigan narsa.", "Antivirus va zaxira — himoya choralari."]),
    ],
    "11.1.02": [
        M(0, "Zararli dastur turini tavsifi bilan moslashtiring.", [
            ("troyan", "foydali dastur niqobidagi zararli dastur"), ("ransomware (tovlamachi)", "fayllarni shifrlab, to‘lov talab qiladi"),
            ("kompyuter virusi", "boshqa fayllarga yozilib ko‘payadi"), ("keylogger", "bosilgan tugmalarni yozib oladi"),
            ("adware", "majburan reklama ko‘rsatadi")],
            ["Har nom dastur «xatti-harakatini» bildiradi.", "Key logger — tugmalar jurnali."]),
        K(0, "Qaysilari antivirus dasturlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Kaspersky", "ESET NOD32", "Avast", "WinRAR", "Total Commander"], [0, 1, 2],
          ["Antiviruslar zararli dasturlarni topadi.", "WinRAR — arxivator, Total Commander — fayl menejeri."], difficulty="easy"),
    ],
    "11.1.03": [
        M(0, "Jarayonni uning nomi bilan moslashtiring.", [
            ("foydalanuvchi o‘zini tanishtiradi (login kiritadi)", "identifikatsiya"), ("parol yoki barmoq izi bilan tekshiriladi", "autentifikatsiya"),
            ("foydalanuvchiga huquqlar beriladi", "avtorizatsiya"), ("harakatlar jurnalga yoziladi", "audit")],
            ["Tartib: identifikatsiya → autentifikatsiya → avtorizatsiya.", "Kim? → Rostmi? → Nimaga ruxsat?"]),
        K(0, "Autentifikatsiya usullari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["parol", "barmoq izi (biometrik)", "SMS orqali bir martalik kod", "foydalanuvchi ismini aytish", "sahifani yangilash"], [0, 1, 2],
          ["Autentifikatsiya — biladigan, egalik qiladigan yoki o‘zingizga xos narsa.", "Ism — identifikatsiya, tasdiq emas."]),
    ],
    "11.1.04": [
        M(0, "Sezar shifri (lotin alifbosi A–Z). So‘z va kalitni shifrlangan matn bilan moslashtiring.",
          [(f"{w}, k = {k}", caesar(w, k)) for w, k in WORDS],
          ["Har harf alifboda k o‘ringa o‘ngga suriladi.", "Oxiridan o‘tsa, boshiga qaytadi: Z + 2 → B."]),
        KX(0, "Sezar shifri (A–Z). Qaysi juftliklar to‘g‘ri (ochiq matn → shifr)? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{w} → {c} (k = {k})", caesar(w, k) == c) for w, c, k in
            (("ABC", "DEF", 3), ("XYZ", "ABC", 3), ("SALOM", "TBMPN", 1), ("OLMA", "PMNB", 2), ("KOD", "MQF", 3))],
           ["Har harfni k ga suring.", "OLMA, k = 2 → QNOC; KOD, k = 3 → NRG."]),
    ],
    "11.1.05": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("simmetrik shifrlash", "shifrlash va ochish uchun bitta umumiy kalit"), ("asimmetrik shifrlash", "ochiq va yopiq kalitlar juftligi"),
            ("RSA", "asimmetrik shifrlash algoritmi"), ("AES", "simmetrik shifrlash algoritmi"), ("xesh-funksiya", "ma’lumotdan qaytarib bo‘lmaydigan qisqa «barmoq izi»")],
            ["Simmetrik — bitta kalit, asimmetrik — juft kalit.", "RSA — asimmetrik, AES — simmetrik."]),
        K(0, "Asimmetrik shifrlash haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["ochiq kalit hammaga beriladi", "yopiq kalit faqat egasida", "ochiq kalit bilan shifrlangan xabar yopiq kalit bilan ochiladi",
           "ikkala tomonda bir xil maxfiy kalit", "kalit umuman kerak emas"], [0, 1, 2],
          ["Asimmetrik — juft kalitlar.", "Bir xil kalit — simmetrik usul."]),
    ],
    "11.1.06": [
        M(0, "ERI bilan bog‘liq tushunchani ta’rifi bilan moslashtiring.", [
            ("elektron raqamli imzo (ERI)", "hujjat muallifini va o‘zgarmaganini tasdiqlaydi"), ("yopiq kalit", "imzo qo‘yish uchun, faqat egasida"),
            ("ochiq kalit", "imzoni tekshirish uchun"), ("sertifikat", "ochiq kalit kimga tegishliligini tasdiqlaydi")],
            ["Imzo yopiq kalit bilan qo‘yiladi, ochiq kalit bilan tekshiriladi.", "Sertifikat — kalit egasini tasdiqlaydi."]),
        K(0, "ERI nimani kafolatlaydi? Barcha to‘g‘ri javoblarni belgilang.",
          ["hujjat muallifini", "hujjat imzodan keyin o‘zgarmaganini", "muallif imzodan tona olmasligini", "hujjat maxfiyligini (shifrlanganini)",
           "hujjat hajmi kichrayishini"], [0, 1, 2],
          ["ERI — haqiqiylik, yaxlitlik va inkor etib bo‘lmaslik.", "Imzo hujjatni shifrlamaydi."]),
    ],
    "11.1.07": [
        M(0, "Zaxira nusxa turini tavsifi bilan moslashtiring.", [
            ("to‘liq zaxira", "barcha ma’lumotlarning nusxasi"), ("inkremental zaxira", "oxirgi har qanday zaxiradan keyingi o‘zgarishlar"),
            ("differensial zaxira", "oxirgi to‘liq zaxiradan keyingi barcha o‘zgarishlar")],
            ["Inkremental — oxirgi zaxiradan, differensial — oxirgi to‘liq zaxiradan.", "To‘liq — hammasi."]),
        K(0, "«3-2-1» zaxira qoidasi nimani anglatadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["ma’lumotning 3 ta nusxasi", "2 xil turdagi tashuvchida", "1 nusxa boshqa joyda (masalan, bulutda)", "3 kunda bir marta", "2 ta parol bilan"],
          [0, 1, 2],
          ["3 nusxa, 2 xil tashuvchi, 1 tasi tashqarida.", "Muddat va parol bilan bog‘liq emas."]),
    ],
}

for _w, _c, _k in (("ABC", "DEF", 3), ("XYZ", "ABC", 3), ("SALOM", "TBMPN", 1)):
    assert caesar(_w, _k) == _c

if __name__ == "__main__":
    add("11.1", QS)

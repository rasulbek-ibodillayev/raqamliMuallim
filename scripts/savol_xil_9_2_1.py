"""9.2.1 Internet xizmatlari — moslashtirish va ko'p javobli savollar (URL qismlari va qidiruv natijalari hisoblanadi)."""
from urllib.parse import urlparse

from savol_xil_yordam import K, KX, M, add

URL = "https://edu.uz/files/test.pdf"
U = urlparse(URL)

# Eyler–Venn: A — 400, B — 300, A & B — 120
A, B, AB = 400, 300, 120
REQ = [("A | B", A + B - AB), ("A & B", AB), ("A & ¬B", A - AB), ("B & ¬A", B - AB)]
assert len({x for _q, x in REQ}) == len(REQ)

QS = {
    "9.2.1.01": [
        M(0, "Internet xizmatini vazifasi bilan moslashtiring.", [
            ("WWW", "veb-sahifalarni ko‘rish"), ("e-mail", "elektron xat almashish"), ("FTP", "fayllarni uzatish"),
            ("messenjer", "tezkor xabar almashish"), ("bulutli saqlash", "fayllarni internetdagi serverda saqlash")],
            ["Har xizmat nomidan vazifasini chiqaring.", "WWW — gipermatn, FTP — fayllar."], difficulty="easy"),
        K(0, "Elektron pochta manzili haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["@ belgisi foydalanuvchi nomi va domenni ajratadi", "manzilda probel bo‘lmaydi", "domen qismi pochta serverini bildiradi",
           "manzil http:// bilan boshlanadi", "bitta manzilda ikkita @ bo‘ladi"], [0, 1, 2],
          ["Manzil: nom@domen.", "http:// — veb-sahifa manzili uchun."]),
    ],
    "9.2.1.07": [
        M(0, "Domen zonasini u bildiradigan narsa bilan moslashtiring.", [
            (".uz", "O‘zbekiston"), (".edu", "ta’lim muassasalari"), (".gov", "AQSh davlat tashkilotlari"), (".org", "notijorat tashkilotlar"),
            (".com", "tijorat tashkilotlari")],
            ["Ikki harfli zonalar — davlatlar.", "edu — education, gov — government."], difficulty="easy"),
        K(0, "Qaysilari davlat (milliy) domen zonalari? Barcha to‘g‘ri javoblarni belgilang.",
          [".uz", ".ru", ".kz", ".com", ".net"], [0, 1, 2],
          ["Milliy zonalar — ikki harfli.", ".com va .net — umumiy zonalar."]),
    ],
    "9.2.1.02": [
        M(0, f"{URL} manzilini qismlarga ajrating. Qismni qiymati bilan moslashtiring.", [
            ("protokol", U.scheme), ("domen (server nomi)", U.netloc), ("fayl yo‘li", U.path), ("fayl nomi", U.path.rsplit("/", 1)[1])],
            ["URL: protokol://domen/yo‘l/fayl.", "Protokol — «://» dan oldin, domen — birinchi «/» gacha."]),
        KX(0, "Qaysi URL manzillar to‘g‘ri yozilgan? Barcha to‘g‘ri javoblarni belgilang.",
           [("https://www.edu.uz/index.html", True), ("http://site.uz/rasm/1.png", True), ("ftp://files.uz/doc.zip", True),
            ("https:/www.edu.uz", False), ("www,edu,uz", False)],
           ["To‘g‘ri yozuv: protokol://domen/yo‘l.", "Ikki «/» va nuqtalar shart."]),
    ],
    "9.2.1.03": [
        M(0, "Brauzer tezkor tugmasini vazifasi bilan moslashtiring.", [
            ("Ctrl+T", "yangi varaq"), ("Ctrl+W", "joriy varaqni yopish"), ("Ctrl+Shift+T", "yopilgan varaqni qayta ochish"),
            ("F5", "sahifani yangilash"), ("Ctrl+D", "sahifani xatcho‘pga qo‘shish")],
            ["T — tab, W — yopish, D — bookmark.", "F5 — yangilash."]),
        K(0, "Qaysilari brauzerlar? Barcha to‘g‘ri javoblarni belgilang.",
          ["Google Chrome", "Mozilla Firefox", "Microsoft Edge", "Google", "Yandex qidiruv tizimi"], [0, 1, 2],
          ["Brauzer — veb-sahifalarni ko‘rsatuvchi dastur.", "Google va Yandex qidiruvi — qidiruv tizimlari (sayt)."]),
    ],
    "9.2.1.04": [
        M(0, "Qidiruv so‘rovi operatorini vazifasi bilan moslashtiring.", [
            ("\"…\" (qo‘shtirnoq)", "aynan shu iborani qidiradi"), ("& (VA)", "ikkala so‘z ham bo‘lgan sahifalar"),
            ("| (YOKI)", "kamida bitta so‘z bo‘lgan sahifalar"), ("− (minus)", "so‘zni natijadan chiqarib tashlaydi"), ("site:", "faqat ko‘rsatilgan saytda qidiradi")],
            ["& — kesishma, | — birlashma.", "Qo‘shtirnoq — aniq ibora."]),
        K(0, "Qaysi so‘rovlar «Toshkent metro» so‘roviga qaraganda kamroq yoki teng natija beradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["Toshkent & metro & 2026", "\"Toshkent metro\"", "Toshkent & metro & −avtobus", "Toshkent | metro", "metro"], [0, 1, 2],
          ["Qo‘shimcha shart (&, aniq ibora, minus) natijani kamaytiradi.", "| va bitta so‘z — ko‘paytiradi."]),
    ],
    "9.2.1.05": [
        M(0, f"Qidiruv tizimida «A» — {A} ta, «B» — {B} ta, «A & B» — {AB} ta sahifa. So‘rovni natija bilan moslashtiring.",
          [(q, str(x)) for q, x in REQ],
          ["Birlashma = A + B − kesishma.", f"Faqat A: {A} − {AB} = {A - AB}."]),
        KX(0, f"«A» — {A}, «B» — {B}, «A & B» — {AB}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"«A | B» — {A + B - AB} ta", True), ("«A & B» natijasi «A» dan katta bo‘la olmaydi", True), (f"«B & ¬A» — {B - AB} ta", True),
            (f"«A | B» — {A + B} ta", False), ("«A & B» natijasi «A | B» dan katta", False)],
           ["Kesishma har doim har bir to‘plamdan kichik yoki teng.", "Birlashmada kesishma ikki marta sanalmaydi."]),
    ],
    "9.2.1.06": [
        M(0, "Onlayn xizmatni vazifasi bilan moslashtiring.", [
            ("Google Forms", "so‘rovnoma va test yaratish"), ("Google Docs", "hujjatni birgalikda tahrirlash"), ("Google Drive", "fayllarni bulutda saqlash"),
            ("Zoom", "video konferensiya"), ("Google Sheets", "onlayn elektron jadval")],
            ["Xizmat nomi vazifasini aytadi.", "Forms — so‘rovnoma, Drive — saqlash."], difficulty="easy"),
        K(0, "Bulutli xizmatlarning afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["fayllarga istalgan qurilmadan kirish", "hujjatni bir vaqtda bir necha kishi tahrirlashi", "kompyuter buzilsa ham fayllar saqlanadi",
           "internetsiz ham har doim ishlaydi", "hech qanday parol talab qilinmaydi"], [0, 1, 2],
          ["Bulut — internetdagi serverlar.", "Internet va hisob (parol) kerak."]),
    ],
}

if __name__ == "__main__":
    add("9.2.1", QS)

"""11.1 Axborot xavfsizligi va shifrlash — dars matni (20.12). Sezar va RSA misollari Python bilan tekshirilgan."""
from dars_matn_yordam import C, KOD, MM, T, TB, yoz

D01 = [
    T("Axborot xavfsizligi", """
**Axborot xavfsizligi** — axborotni ruxsatsiz kirish, o‘zgartirish va yo‘q qilishdan himoya qilish. Uchta asosiy xususiyat (**CIA triadasi**):
- **Maxfiylik (konfidensiallik)** — axborotni faqat ruxsat etilganlar ko‘radi;
- **Yaxlitlik** — axborot ruxsatsiz o‘zgartirilmagan;
- **Foydalanuvchanlik (erishuvchanlik)** — kerak paytda axborotdan foydalanish mumkin.
"""),
    TB("Himoya vositalari", ["Vosita", "Vazifa"], [
        ["Xavfsizlik devori (firewall, brandmauer)", "tarmoq trafigini filtrlaydi, ruxsatsiz kirishni bloklaydi"],
        ["Antivirus", "zararli dasturlarni aniqlaydi va yo‘q qiladi"], ["Shifrlash", "ma’lumotni kalitsiz o‘qib bo‘lmaydigan qiladi"],
        ["Autentifikatsiya", "foydalanuvchini tekshiradi (parol, biometrika)"], ["Zaxira nusxa", "yo‘qolgan ma’lumotni tiklash"],
        ["VPN", "ommaviy tarmoqda shifrlangan xavfsiz kanal"],
    ]),
    C("Attestatsiyada diqqat", """
Firewall — **tarmoq trafigini filtrlovchi va kirishni boshqaruvchi** vosita (viruslarni davolamaydi). Uch xususiyat: **maxfiylik, yaxlitlik, foydalanuvchanlik**.
"""),
]

D02 = [
    TB("Viruslar tasnifi", ["Belgi", "Turlari"], [
        ["Ta’siri bo‘yicha", "xavfsiz, xavfli va o‘ta xavfli"], ["Yashash muhiti bo‘yicha", "fayl, yuklovchi (boot), makro, tarmoq viruslari"],
        ["Yashirinish usuli", "stels (ko‘rinmas), polimorf (o‘zgaruvchan)"],
    ]),
    TB("Antivirus dasturlari", ["Tur", "Vazifa", "Misollar"], [
        ["Detektor (skaner)", "virusni aniqlaydi", "Kaspersky, ESET NOD32"], ["Doktor (fag)", "faylni virusdan tozalaydi", "Dr.Web"],
        ["Monitor (rezident)", "doimiy kuzatib, real vaqtda bloklaydi", "Windows Defender"],
        ["Revizor", "fayllarning o‘zgarishini nazorat qiladi", "—"], ["Vaksina", "faylni virus yuqmaydigan qilib o‘zgartiradi", "—"],
    ]),
    C("Attestatsiyada diqqat", """
Ta’siri bo‘yicha: **xavfsiz, xavfli, o‘ta xavfli**. Foydali dastur niqobida — **troyan**; fayllarni shifrlab pul so‘raydi — **ransomware**.
"""),
]

D03 = [
    MM("Tizimga kirish bosqichlari", """
flowchart TD
  A["Identifikatsiya: «Men kimman?» — login"] --> B["Autentifikatsiya: «Haqiqatan menmi?» — parol, barmoq izi, kod"]
  B --> C["Avtorizatsiya: «Menga nima ruxsat?» — huquqlar"]
""", "Identifikatsiya — login kiritish, autentifikatsiya — haqiqiyligini tekshirish, avtorizatsiya — huquqlarni berish"),
    TB("Autentifikatsiya omillari", ["Omil", "Misol"], [
        ["Biladigan narsa", "parol, PIN kod"], ["Ega bo‘lgan narsa", "telefon, smart-karta, token"],
        ["O‘zi (biometrika)", "barmoq izi, yuz, ko‘z qorachig‘i"],
    ]),
    T("Parol turlari", """
- **Statik parol** — bir xil, ko‘p marta ishlatiladi.
- **Dinamik (bir martalik) parol — OTP** — har kirishda yangi: SMS kod, autentifikator ilovasi (30 soniyada o‘zgaradi).
"""),
    C("Attestatsiyada diqqat", """
Haqiqiylikni **tekshirish** — autentifikatsiya; **huquqlar** berish — avtorizatsiya; login kiritish — identifikatsiya. Dinamik parol — **bir marta** ishlatiladi.
"""),
]

D04 = [
    T("Kriptografiya", """
- **Kriptografiya** — axborotni shifrlash usullari haqidagi fan.
- **Kriptotahlil** — kalitni bilmasdan shifrni ochish (deshifrlash) usullari.
- **Kriptologiya** — ikkalasini o‘z ichiga oladi.

**Ochiq matn** — asl xabar; **shifrmatn (kriptogramma)** — shifrlangan xabar; **kalit** — shifrlash qoidasining maxfiy parametri.
"""),
    T("Sezar shifri", """
Har bir harf alifboda **k ta o‘ringa o‘ngga** suriladi (oxiridan keyin boshiga qaytadi). Deshifrlash — k ta chapga.

**Misol (A–Z, k = 3).** S → V, A → D, L → O, O → R, M → P: **SALOM → VDORP**.
**k = 2:** YULDUZ → AWNFWB (Y → A, Z → B — alifbo boshiga qaytdi).
"""),
    KOD("Python bilan tekshirish", """
def sezar(s, k):
    return "".join(chr((ord(h) - 65 + k) % 26 + 65) for h in s)
print(sezar("DARS", 4), sezar("HEVW", -4))
""", natija="HEVW DARS"),
    T("Boshqa klassik shifrlar", """
- **O‘rin almashtirish** — harflar joyi o‘zgaradi (masalan, so‘z teskari yoziladi).
- **Atbash** — A ↔ Z, B ↔ Y …
- **Vijener** — har bir harf kalit so‘zning mos harfi qadar suriladi.
"""),
    C("Attestatsiyada diqqat", """
Alifbo oxiriga yetganda **boshiga qayting** (X + 3 = A). Deshifrlashda **chapga** suriladi.
"""),
]

D05 = [
    TB("Shifrlash turlari", ["Tur", "Kalitlar", "Misollar"], [
        ["Simmetrik", "shifrlash va ochish uchun bitta maxfiy kalit", "AES, DES, Sezar"],
        ["Asimmetrik", "ikki kalit: ochiq (shifrlash) va yopiq (ochish)", "RSA, El-Gamal"],
    ]),
    T("RSA algoritmi", """
1. Ikki tub son p va q tanlanadi; **n = p · q** (modul).
2. **φ(n) = (p − 1)(q − 1)** — Eyler funksiyasi.
3. e — φ(n) bilan o‘zaro tub son (ochiq kalit: e, n).
4. d — **e · d ≡ 1 (mod φ(n))** (yopiq kalit: d, n).
5. Shifrlash: **c = mᵉ mod n**; ochish: **m = cᵈ mod n**.
"""),
    TB("Misol: p = 3, q = 11, e = 3", ["Qadam", "Hisob"], [
        ["n", "3 · 11 = 33"], ["φ(n)", "2 · 10 = 20"], ["d", "3 · 7 = 21 ≡ 1 (mod 20) → d = 7"],
        ["m = 4 ni shifrlash", "4³ = 64; 64 mod 33 = 31"], ["c = 31 ni ochish", "31⁷ mod 33 = 4"],
    ]),
    KOD("Tekshirish", """
print(pow(4, 3, 33), pow(31, 7, 33))
""", natija="31 4"),
    C("Attestatsiyada diqqat", """
RSA — **asimmetrik**. n = p · q, φ(n) = (p − 1)(q − 1) — formulalarni chalkashtirmang.
"""),
]

D06 = [
    T("Elektron raqamli imzo (ERI)", """
**ERI** — elektron hujjatning **muallifini** tasdiqlaydigan va hujjat **o‘zgartirilmaganini** kafolatlaydigan rekvizit. U asimmetrik kriptografiyaga asoslanadi: **RSA**, **El-Gamal** algoritmlari.

- Imzolash — muallifning **yopiq** kaliti bilan;
- Tekshirish — muallifning **ochiq** kaliti bilan.

O‘zbekistonda ERI kalitlari e-imzo.uz markazlari orqali beriladi; ERI qo‘l bilan qo‘yilgan imzo bilan **teng kuchli**.
"""),
    C("Attestatsiyada diqqat", """
ERI algoritmlari — **RSA va El-Gamal**. ERI **muallifni** va **yaxlitlikni** (o‘zgartirilmaganini) tasdiqlaydi.
"""),
]

D07 = [
    TB("Zaxira nusxa turlari", ["Tur", "Nimani saqlaydi", "Tiklash uchun kerak"], [
        ["To‘liq", "barcha ma’lumotlar", "faqat oxirgi to‘liq nusxa"],
        ["Differensial", "oxirgi to‘liq zaxiradan keyin o‘zgarganlar", "to‘liq + oxirgi differensial"],
        ["Inkremental", "oxirgi har qanday zaxiradan keyin o‘zgarganlar", "to‘liq + barcha inkrementallar"],
    ]),
    T("3-2-1 qoidasi", """
Ma’lumotning **3 ta** nusxasi, **2 xil** tashuvchida, ulardan **1 tasi** boshqa joyda (bulutda) saqlansin. Zaxira yo‘qolgan yoki shikastlangan ma’lumotni **tiklash** uchun kerak.
"""),
    C("Attestatsiyada diqqat", """
**Differensial** — oxirgi to‘liq zaxiradan beri; **inkremental** — oxirgi **har qanday** zaxiradan beri.
"""),
]

if __name__ == "__main__":
    yoz("11.1", [("11.1.01", D01), ("11.1.02", D02), ("11.1.03", D03), ("11.1.04", D04), ("11.1.05", D05),
                 ("11.1.06", D06), ("11.1.07", D07)])

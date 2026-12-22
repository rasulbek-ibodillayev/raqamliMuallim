"""9.2.1 Internet xizmatlari va qidiruv — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Internet xizmatlari", """
**Internet** — butun dunyo kompyuter tarmoqlarini TCP/IP orqali birlashtirgan global tarmoq. Internetga ulanish xizmatini **Internet provayderi** (masalan, Uztelecom) taqdim etadi.
"""),
    TB("Asosiy xizmatlar", ["Xizmat", "Vazifa", "Protokol"], [
        ["WWW", "gipermatnli hujjatlar (veb-sahifalar) ni ko‘rish", "HTTP / HTTPS"],
        ["Elektron pochta", "xat yuborish va qabul qilish", "SMTP; POP3 / IMAP"],
        ["Fayl almashish", "fayllarni yuklash va olish", "FTP"],
        ["Messenjerlar, videoaloqa", "matnli va video muloqot", "turli protokollar"],
        ["Bulutli xizmatlar", "fayllarni saqlash, onlayn hujjatlar", "HTTPS"],
    ]),
    MM("Domen nomidan sahifagacha", """
flowchart TD
  A["Brauzerga kun.uz yoziladi"] --> B["DNS: kun.uz → IP-manzil"]
  B --> C["Brauzer serverga HTTP(S) so‘rov yuboradi"]
  C --> D["Server HTML sahifani qaytaradi"]
  D --> E["Brauzer sahifani ko‘rsatadi"]
""", "Brauzer domen nomini DNS orqali IP-manzilga o‘giradi, serverga so‘rov yuboradi va olingan HTML sahifani ko‘rsatadi"),
    C("Attestatsiyada diqqat", """
Internetga ulanish xizmatini beruvchi — **provayder**. WWW — **veb-sahifalarni ko‘rish** xizmati; pochta qabul qilish — POP3 / IMAP.
"""),
]

D07 = [
    TB("Domen zonalari", ["Domen", "Ma’nosi"], [
        [".com", "tijorat"], [".org", "notijorat tashkilotlar"], [".net", "tarmoq xizmatlari"], [".edu", "ta’lim muassasalari"],
        [".gov", "davlat idoralari (AQSh)"], [".mil", "harbiy muassasalar"], [".uz, .ru, .de, .kz", "mamlakat domenlari"],
    ]),
    T("Domen nomi tuzilishi", """
Domen nomi o‘ngdan chapga o‘qiladi: **www.edu.uz** → «uz» — **birinchi (yuqori) daraja**, «edu» — ikkinchi daraja, «www» — uchinchi daraja.
"""),
    TB("Internet tarixidan", ["Kim", "Nima qilgan"], [
        ["Tim Berners-Li", "WWW, HTML, HTTP (1989–1991)"], ["Sergey Brin va Larri Peyj", "Google qidiruv tizimi (1998)"],
        ["Mark Sukerberg", "Facebook (2004)"], ["Pavel Durov", "Telegram (2013)"], ["Rey Tomlinson", "birinchi elektron xat (1971)"],
    ]),
    C("Attestatsiyada diqqat", """
**.mil** — harbiy, **.edu** — ta’lim, **.gov** — davlat. Google asoschilari — **Brin va Peyj**.
"""),
]

D02 = [
    TB("URL qismlari: https://www.example.uz:443/docs/info.html?id=5", ["Qism", "Qiymat"], [
        ["Protokol", "https"], ["Ajratuvchi", "://"], ["Domen (server nomi)", "www.example.uz"], ["Port", "443 (ko‘pincha yozilmaydi)"],
        ["Yo‘l (papkalar)", "/docs/"], ["Fayl nomi", "info.html"], ["Parametrlar", "?id=5"],
    ]),
    T("URL ni bo‘laklardan yig‘ish", """
To‘g‘ri tartib: **protokol → :// → domen → papkalar → fayl**.

**Misol.** Bo‘laklar: A: «/rasm.png», B: «gov», C: «http», D: «.uz», E: «://». To‘g‘ri tartib: C E B D A → **http://gov.uz/rasm.png**.
"""),
    C("Attestatsiyada diqqat", """
Fayl nomi — URL ning **oxirgi** «/» dan keyingi qismi (kengaytmasi bilan). Domen nomida «/» bo‘lmaydi.
"""),
]

D03 = [
    T("Brauzerlar", """
**Brauzer** — veb-sahifalarni ko‘rish dasturi: Google Chrome, Mozilla Firefox, Microsoft Edge, Opera, Safari, Yandex Browser.

Brauzer emas: Google (qidiruv tizimi), Windows (OT), Telegram (messenjer), Outlook (pochta mijozi).
"""),
    TB("Brauzer tezkor tugmalari", ["Tugmalar", "Vazifa"], [
        ["Ctrl + L (yoki F6, Alt + D)", "manzil satriga o‘tish"], ["Ctrl + T", "yangi tab"], ["Ctrl + W", "tabni yopish"],
        ["Ctrl + Shift + T", "yopilgan tabni qayta ochish"], ["Ctrl + J", "yuklanmalar"], ["Ctrl + H", "tarix"],
        ["Ctrl + D", "xatcho‘pga qo‘shish"], ["F5 / Ctrl + F5", "yangilash / keshsiz yangilash"],
        ["Ctrl + Shift + N", "inkognito oyna (Chrome)"], ["Ctrl + F", "sahifada qidirish"],
    ]),
    C("Attestatsiyada diqqat", """
Manzil satri — **Ctrl + L**; yuklanmalar — **Ctrl + J**; tarix — **Ctrl + H**. Brauzerlar qatorida qidiruv tizimi yoki messenjer bo‘lmasligi kerak.
"""),
]

D04 = [
    TB("Qidiruv so‘rovlari tili", ["Operator", "Ma’nosi", "Misol"], [
        ["& (AND, probel)", "barcha so‘zlar bo‘lgan sahifalar", "olma & nok"],
        ["| (OR)", "kamida bittasi bo‘lgan sahifalar", "olma | nok"],
        ["- (minus)", "bu so‘z bo‘lmasin", "olma -kompaniya"],
        ["\"…\"", "aniq ibora", "\"Amir Temur ko‘chasi\""],
        ["site:", "faqat shu saytda / domenda", "informatika site:uz"],
        ["filetype:", "fayl turi bo‘yicha", "darslik filetype:pdf"],
    ]),
    T("Qaysi so‘rov ko‘proq yoki kamroq topadi", """
- **&** qo‘shilgani sari natija **kamayadi** (barcha shartlar bajarilishi kerak).
- **|** qo‘shilgani sari natija **ko‘payadi**.

**Misol.** Tartiblang (kamdan ko‘pga): 1) futbol & basketbol & tennis; 2) futbol & basketbol; 3) futbol; 4) futbol | basketbol. Javob: **1, 2, 3, 4**.
"""),
    C("Attestatsiyada diqqat", """
Eng **kam** sahifa — eng ko‘p **&** bo‘lgan so‘rov; eng **ko‘p** — eng ko‘p **|** bo‘lgan so‘rov.
"""),
]

D05 = [
    T("Natijalar sonini hisoblash", """
Eyler–Venn doiralari va **qo‘shish-ayirish formulasi**:

**|X | Y| = |X| + |Y| − |X & Y|**

So‘rovlarda: A & (B | C) = (A & B) | (A & C). Demak:
**A & B & C = (A & B) + (A & C) − A & (B | C)**.
"""),
    T("Misol", """
Matematika & Fizika — 600 ming; Matematika & Kimyo — 450 ming; Matematika & (Fizika | Kimyo) — 800 ming.

Matematika & Fizika & Kimyo = 600 + 450 − 800 = **250 ming**.

Boshqa ko‘rinish: X | Y = 900, X = 500, Y = 700 → X & Y = 500 + 700 − 900 = **300**.
"""),
    C("Attestatsiyada diqqat", """
Formulani to‘g‘ri yozing: kesishma = yig‘indi − birlashma. Natija manfiy yoki birlashmadan katta chiqsa, hisobni qayta tekshiring.
"""),
]

D06 = [
    TB("Onlayn hamkorlik va bulutli xizmatlar", ["Xizmat", "Vazifa"], [
        ["Google Docs / Sheets / Slides", "bir hujjatni bir vaqtda bir necha kishi tahrirlaydi"],
        ["Microsoft 365 (Word / Excel online)", "onlayn ofis dasturlari"], ["Google Forms", "onlayn so‘rovnoma va test"],
        ["Google Drive, OneDrive, Dropbox", "bulutli saqlash"], ["Zoom, Google Meet, Teams", "videokonferensiya"],
        ["Google Classroom, Moodle", "onlayn ta’lim platformalari"], ["Trello, Miro", "loyihalar va g‘oyalar ustida birgalikda ishlash"],
    ]),
    T("Bulutli texnologiya afzalliklari", """
- Fayllarga **istalgan qurilmadan** kirish;
- **birgalikda tahrirlash** va izohlar;
- o‘zgarishlar tarixi va avtomatik saqlash;
- kirish huquqlarini berish: ko‘rish, izoh qoldirish, tahrirlash.
"""),
    C("Attestatsiyada diqqat", """
Birgalikda tahrir — **Google Docs**; so‘rovnoma — **Google Forms**; videokonferensiya — **Zoom**.
"""),
]

if __name__ == "__main__":
    yoz("9.2.1", [("9.2.1.01", D01), ("9.2.1.07", D07), ("9.2.1.02", D02), ("9.2.1.03", D03), ("9.2.1.04", D04),
                  ("9.2.1.05", D05), ("9.2.1.06", D06)])

"""11.2 Elektron hukumat va raqamli iqtisodiyot — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Elektron hukumat", """
**Elektron hukumat** — davlat organlari faoliyatini va davlat xizmatlarini axborot-kommunikatsiya texnologiyalari orqali amalga oshirish tizimi. Maqsadi: xizmatlarni tez, shaffof, navbatsiz va korrupsiyasiz qilish. O‘zbekistonda «Elektron hukumat to‘g‘risida»gi qonun 2015-yilda qabul qilingan.
"""),
    TB("Elektron hukumat yo‘nalishlari", ["Yo‘nalish", "Ma’nosi"], [
        ["G2G (Government to Government)", "davlat organlarining o‘zaro elektron hamkorligi"],
        ["G2C (Government to Citizens)", "davlatning fuqarolarga xizmatlari"],
        ["G2B (Government to Business)", "davlatning tadbirkorlarga xizmatlari"],
        ["G2F (Government to Foreigners)", "davlatning chet el fuqarolariga xizmatlari"],
    ]),
    MM("Elektron davlat xizmati", """
flowchart TD
  A["Fuqaro my.gov.uz ga OneID orqali kiradi"] --> B["Xizmatni tanlab, ariza to‘ldiradi"]
  B --> C["Ariza davlat organiga elektron yuboriladi"]
  C --> D["Natija shaxsiy kabinetga keladi"]
""", "Elektron davlat xizmati: OneID orqali kirish, ariza, idoraga elektron yuborish va natijani shaxsiy kabinetda olish"),
    C("Attestatsiyada diqqat", """
To‘rt yo‘nalish — **G2G, G2C, G2B, G2F**. Davlat ↔ davlat — G2G; davlat → tadbirkor — G2B.
"""),
]

D02 = [
    TB("Davlat portallari", ["Manzil", "Vazifasi"], [
        ["my.gov.uz", "Yagona interaktiv davlat xizmatlari portali"], ["id.egov.uz (OneID)", "yagona identifikatsiya tizimi — bitta login bilan barcha xizmatlarga"],
        ["lex.uz", "qonun hujjatlari milliy bazasi"], ["gov.uz", "hukumat portali"], ["data.egov.uz", "ochiq ma’lumotlar portali"],
        ["e-imzo.uz", "elektron raqamli imzo"], ["soliq.uz", "soliq xizmatlari"], ["emaktab.uz", "elektron kundalik"],
    ]),
    C("Attestatsiyada diqqat", """
Davlat xizmatlari — **my.gov.uz**; qonunlar — **lex.uz**; yagona identifikatsiya — **OneID**.
"""),
]

D03 = [
    T("Raqamli iqtisodiyot", """
**Raqamli iqtisodiyot** — raqamli texnologiyalar asosidagi iqtisodiy faoliyat: elektron tijorat, elektron to‘lovlar, onlayn xizmatlar.
"""),
    TB("Elektron tijorat modellari", ["Model", "Kim kimga sotadi", "Misol"], [
        ["B2B", "kompaniya → kompaniya", "ulgurji savdo platformalari"], ["B2C", "kompaniya → iste’molchi", "Uzum Market, internet do‘konlar"],
        ["C2C", "fuqaro → fuqaro", "OLX e’lonlari"], ["C2B", "fuqaro → kompaniya", "frilanser xizmatlari"],
        ["B2G / G2B", "kompaniya ↔ davlat", "davlat xaridlari (xarid.uz)"],
    ]),
    T("Elektron to‘lovlar", """
To‘lov tizimlari va kartalar: **Uzcard**, **Humo**, Visa, Mastercard. To‘lov ilovalari: Click, Payme, Uzum. Xavfsizlik: karta raqamini faqat ishonchli saytda kiriting, SMS kodni hech kimga aytmang.
"""),
    C("Attestatsiyada diqqat", """
**C2C** — fuqarolar o‘zaro (OLX); **B2B** — kompaniyalar o‘zaro; **B2C** — kompaniyadan xaridorga.
"""),
]

D04 = [
    T("Elektron hujjat aylanishi", """
**Elektron hujjat aylanishi (EHA)** — hujjatlarni qog‘ozsiz yaratish, imzolash, yuborish va saqlash. Elektron hujjat qonuniy kuchga ega bo‘lishi uchun **ERI** bilan imzolanadi.

ERI asosidagi algoritmlar: **RSA**, **El-Gamal**.
"""),
    TB("Tizimlar", ["Tizim", "Vazifa"], [
        ["Faktura.uz, Didox", "elektron hisob-fakturalar"], ["ijro.gov.uz", "davlat idoralarida ijro nazorati"],
        ["e-imzo.uz", "ERI kalitlari"], ["my.gov.uz", "fuqarolarning elektron arizalari"],
    ]),
    C("Attestatsiyada diqqat", """
Elektron hisob-faktura — **Faktura.uz**. ERI — **RSA, El-Gamal**.
"""),
]

D05 = [
    T("Shaxsga doir ma’lumotlar", """
**Shaxsga doir ma’lumotlar** — muayyan shaxsni aniqlash imkonini beruvchi ma’lumotlar: F.I.Sh., tug‘ilgan sana, pasport ma’lumotlari, **JShShIR** (jismoniy shaxsning shaxsiy identifikatsiya raqami), manzil, telefon, biometrik ma’lumotlar.

O‘zbekistonda **«Shaxsga doir ma’lumotlar to‘g‘risida»gi qonun** **2019-yilda** qabul qilingan.
"""),
    T("Asosiy qoidalar", """
- Ma’lumotni yig‘ish va qayta ishlash uchun **egasining roziligi** kerak.
- Ma’lumot faqat e’lon qilingan maqsadda ishlatiladi.
- O‘zbekiston fuqarolarining shaxsiy ma’lumotlari **O‘zbekiston hududidagi** serverlarda saqlanishi lozim.
- Ma’lumot egasi o‘z ma’lumotini ko‘rish, tuzatish va o‘chirishni talab qilishi mumkin.
"""),
    C("Attestatsiyada diqqat", """
Shaxsga doir ma’lumot — **shaxsni aniqlovchi** ma’lumot (JShShIR, pasport). Ob-havo, valyuta kursi — shaxsga doir emas. Asosiy shart — **egasining roziligi**.
"""),
]

if __name__ == "__main__":
    yoz("11.2", [("11.2.01", D01), ("11.2.02", D02), ("11.2.03", D03), ("11.2.04", D04), ("11.2.05", D05)])

"""9.2.2 Internet xavflari va mualliflik huquqi — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    TB("Zararli dasturlar", ["Tur", "Belgisi"], [
        ["Virus", "boshqa fayllarga yozilib ko‘payadi, ular ishga tushganda faollashadi"],
        ["Chuvalchang (worm)", "tarmoq orqali o‘zi tarqaladi, faylga ehtiyoj yo‘q"],
        ["Troyan", "foydali dastur ko‘rinishida, yashirin zararli ish qiladi"],
        ["Ransomware (to‘lov talab qiluvchi)", "fayllarni shifrlab, ochish uchun pul talab qiladi"],
        ["Spyware (josus)", "foydalanuvchi ma’lumotlarini yashirin yig‘adi"],
        ["Keylogger", "klaviatura bosishlarini yozib oladi (parollarni)"],
        ["Adware", "majburiy reklama ko‘rsatadi"],
    ]),
    TB("Tarmoq hujumlari", ["Hujum", "Ma’nosi"], [
        ["Fishing", "soxta xat yoki sayt orqali login, parol, karta ma’lumotlarini olish"],
        ["Farming (pharming)", "DNS buzilib, haqiqiy manzil yozilsa ham soxta saytga yo‘naltirish"],
        ["DDoS", "serverni ko‘plab so‘rovlar bilan ishdan chiqarish"], ["Spam", "ommaviy keraksiz xabarlar"],
    ]),
    C("Attestatsiyada diqqat", """
Fishingda foydalanuvchi **havolani o‘zi bosadi**; farmingda esa u **to‘g‘ri manzilni yozsa ham** (DNS buzilgani uchun) soxta saytga tushadi.
"""),
]

D02 = [
    T("Ijtimoiy muhandislik", """
**Ijtimoiy muhandislik** — texnik buzish emas, balki **odamni aldash** orqali maxfiy ma’lumot olish: ishonch, qo‘rquv, shoshilinchlik yoki ochko‘zlikdan foydalaniladi.
"""),
    TB("Turlari", ["Usul", "Kanal"], [
        ["Fishing (phishing)", "elektron pochta, soxta sayt"], ["Vishing (voice + phishing)", "telefon qo‘ng‘irog‘i"],
        ["Smishing (SMS + phishing)", "soxta havolali SMS"], ["Pretexting", "o‘zini bank xodimi, o‘qituvchi va hokazo qilib ko‘rsatish"],
        ["Baiting (qarmoq)", "«bepul» fayl, topilgan fleshka"],
    ]),
    T("Himoyalanish", """
- Bank xodimlari **hech qachon** SMS kodni, karta PIN kodini yoki CVV ni so‘ramaydi.
- Shoshiltirayotgan, «yutuq» yoki «bloklanish» bilan qo‘rqitayotgan xabarlarga ishonmang.
- Havolani bosmasdan avval manzilini tekshiring; rasmiy raqamga o‘zingiz qo‘ng‘iroq qiling.
"""),
    C("Attestatsiyada diqqat", """
Firibgarlik **qo‘ng‘iroq** bilan davom etsa — **vishing**; faqat **SMS havola** bo‘lsa — **smishing**; elektron xat va soxta sayt — fishing.
"""),
]

D03 = [
    T("Xavfsiz parol", """
Kuchli parol:
- kamida **12 belgi**;
- katta va kichik harflar, raqamlar va maxsus belgilar (#, !, @) aralash;
- lug‘atdagi so‘z, ism, tug‘ilgan sana, 123456 yoki qwerty emas;
- har bir sayt uchun **alohida** parol (parol menejeri yordamida).
"""),
    T("Parollar sonini hisoblash", """
Har bir o‘rin uchun N ta belgi bo‘lsa, uzunligi k bo‘lgan parollar soni = **Nᵏ**.
- 6 xonali PIN (raqamlar): 10⁶ = **1 000 000**;
- 2 ta lotin harfi (26) va 2 ta raqam: 26² · 10² = **67 600**;
- 8 belgili, 62 xil belgidan (a–z, A–Z, 0–9): 62⁸ ≈ 2,2 · 10¹⁴.
"""),
    MM("Ikki bosqichli autentifikatsiya", """
flowchart TD
  A["1-bosqich: login va parol"] --> B{"To‘g‘rimi?"}
  B -- ha --> C["2-bosqich: telefonga kod yoki ilova"]
  B -- yo‘q --> X["Kirish rad etildi"]
  C --> D{"Kod to‘g‘rimi?"}
  D -- ha --> E["Kirish ruxsat etildi"]
  D -- yo‘q --> X
""", "Ikki bosqichli autentifikatsiya: avval parol, keyin telefonga kelgan kod tekshiriladi"),
    C("Attestatsiyada diqqat", """
Eng xavfsiz parol — **uzun** va **turli belgilar** aralash, ma’noli so‘zsiz. Ikki bosqichli himoyada parol o‘g‘irlansa ham kod bo‘lmasa kirib bo‘lmaydi.
"""),
]

D04 = [
    T("Mualliflik huquqi", """
**Mualliflik huquqi** — muallifning o‘z asari (matn, rasm, musiqa, dastur, video) ustidagi huquqlari. **©** belgisi asar himoyalanganini bildiradi. O‘zbekistonda «Mualliflik huquqi va turdosh huquqlar to‘g‘risida»gi qonun amal qiladi.
"""),
    TB("Qonuniy va noqonuniy foydalanish", ["Holat", "Baho"], [
        ["Manbani ko‘rsatib, iqtibos sifatida ishlatish", "qonuniy"], ["Erkin litsenziyali (Creative Commons) asar, shartlariga amal qilib", "qonuniy"],
        ["Boshqaning asarini o‘ziniki deb ko‘rsatish — plagiat", "noqonuniy"], ["Pullik dasturning buzilgan nusxasi (pirat)", "noqonuniy"],
        ["Ruxsatsiz film yoki musiqani tarqatish", "noqonuniy"],
    ]),
    TB("Dastur litsenziyalari", ["Tur", "Ma’nosi"], [
        ["Proprietar (tijoriy)", "pullik, kodi yopiq (Windows, MS Office)"], ["Freeware", "bepul, lekin kodi yopiq"],
        ["Shareware", "sinov muddati bepul, keyin pullik"], ["Ochiq kodli (open source)", "kodi ochiq, o‘zgartirish mumkin (Linux, LibreOffice)"],
    ]),
    C("Attestatsiyada diqqat", """
Qonuniy foydalanish — **manbani ko‘rsatgan holda iqtibos**. Plagiat — **boshqaning asarini o‘ziniki deb ko‘rsatish**.
"""),
]

D05 = [
    T("Raqamli etika (netiket)", """
- Hurmat bilan yozing; **KATTA HARFLAR** bilan yozish — **baqirish** deb qabul qilinadi.
- Boshqalarning shaxsiy ma’lumoti va rasmini ruxsatsiz tarqatmang.
- Ma’lumotni tarqatishdan oldin uning **haqiqiyligini** tekshiring (feyk yangiliklar).
- Internetga joylangan narsa butunlay o‘chmasligi mumkin — «raqamli iz».
"""),
    T("Bolalar xavfsizligi", """
- **Shaxsiy ma’lumot** (uy manzili, maktab, telefon, parol) notanish odamlarga **berilmaydi**.
- Onlayn tanishgan odam bilan kattalarsiz uchrashilmaydi.
- **Kiberbulling** (internetda haqorat, ta’qib): javob qaytarmang, **dalilni saqlang** (skrinshot), **bloklang** va **kattalarga xabar bering**.
- Shubhali fayl va havolalarni ochmang.
"""),
    C("Attestatsiyada diqqat", """
Notanish odam shaxsiy ma’lumot so‘rasa — **bermaslik va kattalarga aytish**. Kiberbullingda — dalil, bloklash, kattalarga xabar.
"""),
]

if __name__ == "__main__":
    yoz("9.2.2", [("9.2.2.01", D01), ("9.2.2.02", D02), ("9.2.2.03", D03), ("9.2.2.04", D04), ("9.2.2.05", D05)])

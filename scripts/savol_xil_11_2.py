"""11.2 Elektron hukumat va raqamli iqtisodiyot — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, M, add

QS = {
    "11.2.01": [
        M(0, "Elektron hukumat yo‘nalishini tavsifi bilan moslashtiring.", [
            ("G2G", "davlat organlarining o‘zaro elektron hamkorligi"), ("G2B", "davlatning tadbirkorlarga xizmati"),
            ("G2C", "davlatning fuqarolarga xizmati"), ("G2E", "davlatning o‘z xodimlari bilan munosabati")],
            ["G — government, B — business, C — citizen, E — employee.", "Ikkinchi harf xizmat oluvchini bildiradi."]),
        K(0, "Elektron hukumatning afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["xizmatlarni uydan turib olish", "navbat va qog‘ozbozlikning kamayishi", "korrupsiya xavfining kamayishi",
           "internet talab qilinmasligi", "barcha xizmatlar faqat davlat idorasida ko‘rsatilishi"], [0, 1, 2],
          ["Elektron xizmat — onlayn va shaffof.", "Internet kerak, idoraga borish shart emas."]),
    ],
    "11.2.02": [
        M(0, "Portalni vazifasi bilan moslashtiring.", [
            ("my.gov.uz", "Yagona interaktiv davlat xizmatlari portali"), ("lex.uz", "qonun hujjatlari ma’lumotlari bazasi"),
            ("OneID (id.egov.uz)", "yagona identifikatsiya tizimi"), ("data.egov.uz", "ochiq ma’lumotlar portali")],
            ["Har portal nomi vazifasiga ishora qiladi.", "lex — qonun, id — identifikatsiya."]),
        K(0, "my.gov.uz orqali qaysi xizmatlarni olish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["ma’lumotnoma va guvohnomalar olish", "davlat organlariga murojaat yuborish", "davlat bojini to‘lash", "kitob sotib olish",
           "ijtimoiy tarmoqda post joylash"], [0, 1, 2],
          ["Portal — davlat xizmatlari uchun.", "Savdo va ijtimoiy tarmoq — boshqa platformalar."]),
    ],
    "11.2.03": [
        M(0, "Elektron savdo modelini misol bilan moslashtiring.", [
            ("B2C", "internet-do‘kon xaridorga sotadi"), ("B2B", "kompaniyalar o‘rtasidagi savdo"), ("C2C", "fuqarolar o‘zaro sotadi (OLX)"),
            ("C2B", "fuqaro kompaniyaga xizmat sotadi (frilans)")],
            ["Birinchi harf — sotuvchi, ikkinchisi — xaridor.", "C — iste’molchi, B — biznes."]),
        K(0, "Qaysilari elektron to‘lov tizimlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Click", "Payme", "Uzum Bank ilovasi", "Telegram kanali", "Google Docs"], [0, 1, 2],
          ["To‘lov tizimlari pul o‘tkazish va to‘lash uchun.", "Telegram kanali va Google Docs — to‘lov tizimi emas."]),
    ],
    "11.2.04": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("elektron hujjat aylanishi", "hujjatlarni elektron shaklda yaratish, yuborish va saqlash"),
            ("ERI kaliti", "elektron hujjatni imzolash vositasi"), ("Faktura.uz", "elektron hisob-faktura tizimi"),
            ("elektron arxiv", "hujjatlarning elektron saqlanishi")],
            ["Elektron hujjat — qog‘ozsiz ish yuritish.", "ERI — imzo, faktura — hisob-faktura."]),
        K(0, "Elektron hujjat qog‘ozdagi bilan teng yuridik kuchga ega bo‘lishi uchun nima kerak? Barcha to‘g‘ri javoblarni belgilang.",
          ["ERI bilan imzolangan bo‘lishi", "rekvizitlari to‘liq bo‘lishi", "belgilangan tizim orqali yuborilishi", "rangli printerda chop etilishi",
           "skanerdan o‘tkazilishi"], [0, 1, 2],
          ["Yuridik kuch — ERI va rekvizitlar bilan.", "Chop etish yoki skaner shart emas."]),
    ],
    "11.2.05": [
        M(0, "Shaxsga doir ma’lumotlar bilan bog‘liq tushunchani ta’rifi bilan moslashtiring.", [
            ("shaxsga doir ma’lumot", "shaxsni aniqlash imkonini beruvchi ma’lumot"), ("ma’lumot egasi (subyekt)", "ma’lumot tegishli bo‘lgan shaxs"),
            ("operator", "ma’lumotlarni qayta ishlovchi tashkilot"), ("rozilik", "egasining ma’lumotni qayta ishlashga ruxsati")],
            ["Qonun 2019-yilda qabul qilingan.", "Qayta ishlash uchun odatda egasining roziligi kerak."]),
        K(0, "Qaysilari shaxsga doir ma’lumotlar? Barcha to‘g‘ri javoblarni belgilang.",
          ["pasport ma’lumotlari", "telefon raqami", "yashash manzili", "ob-havo ma’lumoti", "valyuta kursi"], [0, 1, 2],
          ["Shaxsni aniqlashga imkon beruvchi ma’lumotlar.", "Ob-havo va kurs — umumiy ma’lumot."]),
    ],
}

if __name__ == "__main__":
    add("11.2", QS)

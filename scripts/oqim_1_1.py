"""1.1 dars oqimi kontentini yozadi: app/content/oqim/1.1.json (06.12 kech — attestatsiyaga yo'naltirilgan; 08.12 — har dars
attestatsiya savolidan boshlanadi). Ishga tushirish: .venv/Scripts/python scripts/oqim_1_1.py"""
import json
import sys
from pathlib import Path


def S(text, options, key, steps, d="easy"):
    return {"type": "single", "difficulty": d, "text": text, "data": {"options": options}, "answer": {"keys": [key]}, "qadamlar": steps}


def M(text, options, keys, steps, d="medium"):
    return {"type": "multiple", "difficulty": d, "text": text, "data": {"options": options}, "answer": {"keys": keys}, "qadamlar": steps}


def O(text, value, steps, d="medium", accept=None, hint="Faqat sonni kiriting"):
    a = {"value": value}
    if accept:
        a["accept"] = accept
    return {"type": "open", "difficulty": d, "text": text, "data": {"hint": hint}, "answer": a, "qadamlar": steps}


def T(title, body):
    return {"kind": "text", "data": {"title": title, "body": body}}


def C(title, body):
    return {"kind": "callout", "data": {"title": title, "body": body}}


def TB(title, head, rows):
    return {"kind": "table", "data": {"title": title, "head": head, "rows": rows}}


def Q(question, options, answer, why):
    w = [""] * len(options)
    w[answer] = why
    return {"kind": "quiz", "data": {"type": "choice", "title": "Aqliy hujum", "question": question, "options": options,
                                     "answer": answer, "why": w, "idk": True}}


INF = "kompyuter va kommunikatsiya vositalari yordamida axborotni izlash, to‘plash, saqlash, qayta ishlash va uzatish usullarini o‘rganuvchi fan"
AT = "inson faoliyatining turli sohalarida axborotni izlash, to‘plash, saqlash, qayta ishlash va uzatishda ishlatiladigan usullar va texnik vositalar majmui"
KIB = "axborotni qabul qilish, saqlash va qayta ishlash jarayonlarini avtomatik boshqarish qonuniyatlarini o‘rganuvchi fan"
SEZ = "sezgi organlari orqali olingan ma’lumotlarni avtomatik tahlil qiluvchi fan"

# ---------------- 1.1.01 ----------------
t_tarif = {
    "nom": "Ta’rifdan atamani topish: informatika, axborot texnologiyasi, kibernetika",
    "tur": "bilim",
    "nazariya": [
        T("Attestatsiyada qanday keladi",
          "Uzun ta’rif beriladi va «bu nima?» deb so‘raladi yoki aksincha. Ta’rifni to‘liq yodlash shart emas: har bir atamaning "
          "bitta kalit so‘zi bor. O‘sha so‘zni toping — javob tayyor."),
        TB("Kalit so‘zlar", ["Atama", "Ta’rifdagi kalit so‘z"], [
            ["Informatika", "«…usullarini o‘rganuvchi FAN», «kompyuter yordamida»"],
            ["Axborot texnologiyasi", "«usullar va (texnik) VOSITALAR majmui», «jarayon»"],
            ["Kibernetika", "«BOSHQARISH» (avtomatik boshqarish qonuniyatlari)"],
        ]),
        Q("Ta’rifda «boshqarish» so‘zi bor. Bu qaysi atama?", ["Kibernetika", "Informatika", "Axborot texnologiyasi", "Axborot"], 0,
          "To‘g‘ri: «boshqarish» — kibernetikaning kalit so‘zi."),
    ],
    "usullar": [{"nom": "Kalit so‘z bo‘yicha", "qadamlar": [
        "Ta’rifda «boshqarish» bormi? Bor bo‘lsa — kibernetika.",
        "«Usullar va vositalar (majmui)» deyilganmi? — axborot texnologiyasi.",
        "«…ni o‘rganuvchi fan» va «kompyuter yordamida» — informatika.",
        "«Sezgi organlari orqali avtomatik tahlil» kabi aralash ta’rif — chalg‘ituvchi variant."]}],
    "savollar": [
        S("Qaysi ta’rif kibernetikaga tegishli?", [KIB, INF, AT, SEZ], 0,
          ["Kibernetikaning kalit so‘zi — «boshqarish».", "«Boshqarish» so‘zi bor variantni tanlang; «sezgi organlari orqali tahlil» — chalg‘ituvchi.", "Javob: avtomatik boshqarish qonuniyatlarini o‘rganuvchi fan."]),
        S("… — " + INF + ".", ["Informatika", "Axborot texnologiyasi", "Kibernetika", "Algoritm"], 0,
          ["Ta’rif «…o‘rganuvchi fan» va «kompyuter yordamida» bilan.", "Bu — informatikaning kalit so‘zlari.", "Javob: informatika."]),
        S("… — " + AT + ".", ["Axborot texnologiyasi", "Informatika", "Kibernetika", "Axborot jarayoni"], 0,
          ["Ta’rifda «usullar va texnik vositalar majmui» bor.", "Bu — axborot texnologiyasining kalit so‘zi.", "Javob: axborot texnologiyasi."]),
        S("Axborot texnologiyasiga to‘g‘ri ta’rif berilgan javobni belgilang.", [AT, INF, KIB, SEZ], 0,
          ["Axborot texnologiyasi — «usullar va vositalar».", "Shu so‘zlar bor variantni tanlang.", "Javob: usullar va texnik vositalar majmui."]),
        S("Informatikaga to‘g‘ri ta’rif berilgan javobni belgilang.", [INF, AT, KIB, SEZ], 0,
          ["Informatika — «…usullarini o‘rganuvchi fan», kompyuter yordamida.", "«Vositalar majmui» — axborot texnologiyasi, «boshqarish» — kibernetika.", "Javob: kompyuter yordamida usullarni o‘rganuvchi fan."]),
        S("Ta’rifida «boshqarish» so‘zi kalit hisoblanadigan fan qaysi?", ["Kibernetika", "Informatika", "Axborot texnologiyasi", "Dokumentalistika"], 0,
          ["«Boshqarish» — kibernetikaning kalit so‘zi.", "Javob: kibernetika."]),
        S("Kibernetika fanining asoschisi kim?", ["Norbert Viner", "Klod Shennon", "Charlz Bebbij", "Jon fon Neyman"], 0,
          ["Kibernetika — boshqarish haqidagi fan, 1948-yilda Norbert Vinerning kitobi bilan boshlangan.", "Javob: Norbert Viner."], "medium"),
    ],
}

t_tarkib = {
    "nom": "Informatika tarkibi, atamaning kelib chiqishi va olimlar",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Informatika uch qismdan iborat: Hardware — texnik ta’minot (qurilmalar), Software — dasturiy ta’minot (dasturlar), "
          "Brainware — aqliy ta’minot (bilim, algoritm, yechish usuli). Fanning obyekti — axborot, quroli — kompyuter. "
          "Atama fransuzcha information (axborot) va automatique (avtomatika) so‘zlaridan; AQShda bu fan computer science deyiladi."),
        TB("Olimlar", ["Olim", "Nima bilan bog‘liq"], [
            ["al-Xorazmiy", "«Algoritm» so‘zi uning nomidan"],
            ["Klod Shennon", "Axborot nazariyasi, axborot miqdori, bit"],
            ["Norbert Viner", "Kibernetika"],
        ]),
        Q("Masalani yechish algoritmi informatikaning qaysi qismiga kiradi?", ["Brainware", "Hardware", "Software", "Shareware"], 0,
          "To‘g‘ri: algoritm — bilim, ya’ni aqliy ta’minot (Brainware)."),
    ],
    "usullar": [{"nom": "Ware so‘zining boshiga qarang", "qadamlar": [
        "Hard — «qattiq», qo‘l bilan ushlanadigan: qurilma.",
        "Soft — «yumshoq», ushlab bo‘lmaydi: dastur.",
        "Brain — «miya»: bilim va algoritm.",
        "Freeware, Shareware — dastur tarqatish turlari, informatika tarkibiga kirmaydi."]}],
    "savollar": [
        S("Informatika fanini tashkil etuvchi bo‘limlarni ko‘rsating.", ["Software, Hardware, Brainware", "Hardware, Freeware, Shareware",
          "Freeware, Shareware, Brainware", "Software, Hardware, Office"], 0,
          ["Informatika tarkibi: qurilma, dastur, bilim.", "Bular — Hardware, Software, Brainware.", "Freeware, Shareware, Office tarkibga kirmaydi."]),
        S("Informatikada aqliy ta’minot qanday ataladi?", ["Brainware", "Software", "Hardware", "Firmware"], 0,
          ["Brain — «miya».", "Javob: Brainware."]),
        S("Informatika fanining asosiy obyekti nima?", ["axborot", "kompyuter", "dastur", "algoritm"], 0,
          ["Obyekt — nima o‘rganiladi; quroli — nima bilan.", "Informatika axborotni o‘rganadi, kompyuter — quroli.", "Javob: axborot."]),
        S("«Informatika» atamasi qaysi so‘zlardan hosil bo‘lgan?", ["information va automatique (fransuzcha)", "informatio va matematika (lotincha)",
          "information va computer (inglizcha)", "inform va technology (inglizcha)"], 0,
          ["Atama Fransiyada paydo bo‘lgan.", "information — axborot, automatique — avtomatika.", "Javob: information va automatique."], "medium"),
        S("AQShda informatika fani qanday ataladi?", ["computer science", "informatique", "cybernetics", "documentation"], 0,
          ["Fransiya va Yevropada — informatique/informatics, AQShda — computer science.", "Javob: computer science."]),
        S("«Algoritm» so‘zi qaysi olim nomi bilan bog‘liq?", ["al-Xorazmiy", "al-Forobiy", "Ibn Sino", "Beruniy"], 0,
          ["Al-Xorazmiy nomi lotinchada «Algoritmi» deb yozilgan.", "Javob: al-Xorazmiy."]),
        S("Axborot nazariyasi va axborot miqdorini o‘lchash qaysi olim nomi bilan bog‘liq?", ["Klod Shennon", "Norbert Viner", "al-Xorazmiy", "Blez Paskal"], 0,
          ["Axborot miqdori va bit — Shennon.", "Viner — kibernetika, al-Xorazmiy — algoritm.", "Javob: Klod Shennon."], "medium"),
    ],
}

# ---------------- 1.1.02 ----------------
t_turlar = {
    "nom": "Axborot turlari va qabul qilinishi",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Uzatilishi bo‘yicha axborot ikki turga bo‘linadi: uzluksiz (analog) va uzlukli (diskret, raqamli). "
          "Inson axborotni sezgi a’zolari orqali oladi: ko‘rish — taxminan 90%, eshitish — 9%, qolgan sezgilar (ta’m, hid, teri) — 1%. "
          "Kompyuterda har qanday axborot (matn, son, rasm, tovush) 0 va 1 bilan ifodalanadi."),
        Q("Termometr ustunining bir tekis ko‘tarilishi qanday axborot?", ["uzluksiz (analog)", "diskret", "raqamli", "matnli"], 0,
          "To‘g‘ri: qiymat sakramasdan, bir tekis o‘zgaradi — analog."),
    ],
    "usullar": [{"nom": "Bir savol bilan ajrating", "qadamlar": [
        "Qiymat bir tekis, sakramasdan o‘zgaradimi (soat mili, termometr, ovoz)? — analog.",
        "Alohida-alohida qadamlar bilanmi (raqamli soat, matn, son)? — diskret.",
        "Foiz so‘ralsa: ko‘z 90, quloq 9, qolgani 1."]}],
    "savollar": [
        O("Uzatilishi bo‘yicha axborot necha turga bo‘linadi?", "2", ["Analog (uzluksiz) va diskret (uzlukli).", "Javob: 2."], "easy"),
        O("Inson axborotning taxminan necha foizini ko‘rish orqali oladi?", "90", ["Ko‘rish — 90%, eshitish — 9%, qolgani — 1%.", "Javob: 90."], "easy", ["90%"]),
        O("Inson axborotning taxminan necha foizini eshitish orqali oladi?", "9", ["Ko‘rish — 90%, eshitish — 9%, qolgani — 1%.", "Javob: 9."], "easy", ["9%"]),
        S("Axborot turlarini ko‘rsating.", ["uzluksiz (analog) va uzlukli (diskret)", "matnli va grafik", "ichki va tashqi", "foydali va foydasiz"], 0,
          ["Asosiy bo‘linish — uzatilishi bo‘yicha.", "Javob: analog va diskret."]),
        S("Kompyuterda barcha turdagi axborot qanday ifodalanadi?", ["0 va 1 raqamlari bilan", "o‘nlik sonlar bilan", "harflar bilan", "rasmlar bilan"], 0,
          ["Kompyuter ikkilik kod bilan ishlaydi.", "Javob: 0 va 1 bilan."]),
        S("Quyidagilardan qaysi biri diskret axborot?", ["raqamli soat ko‘rsatkichi", "termometr ustuni", "mexanik soat mili", "inson ovozi"], 0,
          ["Diskret — alohida qadamlar bilan o‘zgaradi.", "Raqamli soat raqami sakrab almashadi.", "Javob: raqamli soat."], "medium"),
        S("Quyidagilardan qaysi biri analog (uzluksiz) axborot?", ["simob termometri ustuni", "kitobdagi matn", "telefon raqami", "imtihon bahosi"], 0,
          ["Analog — bir tekis o‘zgaradi.", "Termometr ustuni sakramasdan ko‘tariladi.", "Javob: termometr."], "medium"),
    ],
}

t_xossa = {
    "nom": "Axborot xossalari; ma’lumot, axborot, bilim",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Xossalar: to‘liqlik (yetarli), ishonchlilik (rost), dolzarblik (vaqtida, eskirmagan), foydalilik (qimmatlilik), "
          "aniqlik, tushunarlilik. Ma’lumot — qayd etilgan faktlar; axborot — ma’nosi tushunilgan, yangi narsa beradigan ma’lumot; "
          "bilim — inson faoliyati natijasida to‘plangan, tizimlashgan axborot. Ilmiy axborot — tabiat, jamiyat va tafakkur "
          "qonuniyatlarini ifodalovchi mantiqiy axborot."),
        Q("Kechagi ob-havo ma’lumoti bugun nima uchun foydasiz?", ["dolzarb emas", "to‘liq emas", "tushunarsiz", "ishonchsiz"], 0,
          "To‘g‘ri: eskirgan — dolzarbligini yo‘qotgan."),
    ],
    "usullar": [{"nom": "Holatdagi so‘zdan xossani toping", "qadamlar": [
        "«Eskirgan», «kechikdi» — dolzarblik.",
        "«Yolg‘on», «xato» — ishonchlilik.",
        "«Yetmaydi», «qismi yo‘q» — to‘liqlik.",
        "«Chet tilida», «tushunmadi» — tushunarlilik.",
        "«Qonuniyat», «mantiqiy» — ilmiy axborot; «faoliyat natijasi», «tajriba» — bilim."]}],
    "savollar": [
        S("Ilmiy axborotga to‘g‘ri ta’rif berilgan javobni belgilang.", ["tabiat, jamiyat va tafakkurning obyektiv qonuniyatlarini ifodalovchi mantiqiy axborot",
          "kundalik hayotda olinadigan har qanday axborot", "faqat kitoblardagi axborot", "kompyuterda saqlanadigan axborot"], 0,
          ["Kalit so‘z — «qonuniyat» va «mantiqiy».", "Javob: qonuniyatlarni ifodalovchi mantiqiy axborot."]),
        S("Bilim deyilganda nimani tushunasiz?", ["inson nazariy va amaliy faoliyatining natijasi bo‘lgan, tajribani jamlagan axborot",
          "qog‘ozga yozilgan har qanday ma’lumot", "kompyuter xotirasidagi fayllar", "sezgi a’zolari orqali olingan signal"], 0,
          ["Kalit so‘z — «faoliyat natijasi», «tajriba».", "Javob: faoliyat natijasi bo‘lgan, tajribani jamlagan axborot."]),
        S("Kechikib kelgan poyezd jadvali qaysi xossani yo‘qotgan?", ["dolzarblik", "to‘liqlik", "tushunarlilik", "aniqlik"], 0,
          ["«Kechikdi», «eskirdi» — dolzarblik.", "Javob: dolzarblik."]),
        S("Telefon raqamining oxirgi ikki raqami yozilmagan. Axborotning qaysi xossasi yo‘q?", ["to‘liqlik", "dolzarblik", "ishonchlilik", "foydalilik"], 0,
          ["«Qismi yo‘q» — to‘liqlik.", "Javob: to‘liqlik."]),
        S("Xabar inglizcha yozilgan, o‘quvchi ingliz tilini bilmaydi. Axborotning qaysi xossasi yo‘q?", ["tushunarlilik", "to‘liqlik", "dolzarblik", "ishonchlilik"], 0,
          ["«Tilini bilmaydi» — tushunarlilik.", "Javob: tushunarlilik."]),
        S("Haqiqatga to‘g‘ri keladigan, buzilmagan axborot qanday ataladi?", ["ishonchli", "dolzarb", "to‘liq", "foydali"], 0,
          ["«Rost», «haqiqatga mos» — ishonchlilik.", "Javob: ishonchli."]),
        M("Quyidagilardan qaysilari axborot xossalari?", ["dolzarblik", "to‘liqlik", "ishonchlilik", "diskretlik"], [0, 1, 2],
          ["Xossalar: to‘liqlik, ishonchlilik, dolzarblik, foydalilik, aniqlik, tushunarlilik.", "Diskretlik — axborot turi, xossa emas.", "Javob: dolzarblik, to‘liqlik, ishonchlilik."]),
    ],
}

# ---------------- 1.1.03 ----------------
t_jarayon = {
    "nom": "Axborot jarayonlari va uzatish sxemasi",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Axborot jarayonlari: to‘plash (yig‘ish), saqlash, qayta ishlash, uzatish (ularga izlash va himoyalash ham qo‘shiladi). "
          "Uzatish sxemasi: manba → kodlovchi → aloqa kanali → dekodlovchi → qabul qiluvchi. Kanalda xalaqit (shovqin) bo‘lishi mumkin."),
        TB("Fe’ldan jarayonni topish", ["Holatdagi fe’l", "Jarayon"], [
            ["o‘lchadi, so‘radi, yig‘di", "to‘plash"],
            ["yozib qo‘ydi, arxivladi, xotiraga oldi", "saqlash"],
            ["hisobladi, tarjima qildi, saraladi", "qayta ishlash"],
            ["yubordi, gapirdi, ko‘rsatdi", "uzatish"],
        ]),
        Q("Telefon orqali gaplashganda telefon tarmog‘i nima vazifasini bajaradi?", ["aloqa kanali", "manba", "qabul qiluvchi", "kodlovchi"], 0,
          "To‘g‘ri: axborot tarmoq orqali o‘tadi — bu aloqa kanali."),
    ],
    "usullar": [{"nom": "Fe’l yoki rolga qarang", "qadamlar": [
        "Holatdagi asosiy fe’lni toping va jadvaldan jarayonni oling.",
        "Sxema so‘ralsa: kim gapiradi — manba, kim eshitadi — qabul qiluvchi, nima orqali — kanal."]}],
    "savollar": [
        S("O‘qituvchi o‘quvchilar baholarini hisoblab, o‘rtachasini chiqardi. Bu qaysi axborot jarayoni?", ["qayta ishlash", "saqlash", "uzatish", "to‘plash"], 0,
          ["Fe’l — «hisobladi».", "Hisoblash — qayta ishlash.", "Javob: qayta ishlash."]),
        S("Meteostansiya har soatda havo haroratini o‘lchab boradi. Bu qaysi jarayon?", ["to‘plash", "uzatish", "qayta ishlash", "himoyalash"], 0,
          ["Fe’l — «o‘lchaydi».", "O‘lchash — axborot to‘plash.", "Javob: to‘plash."]),
        S("Shifokor bemor tahlillarini kartaga yozib qo‘ydi. Bu qaysi jarayon?", ["saqlash", "uzatish", "qayta ishlash", "izlash"], 0,
          ["Fe’l — «yozib qo‘ydi».", "Javob: saqlash."]),
        S("Axborot uzatish sxemasida axborot qaysi qism orqali o‘tadi?", ["aloqa kanali", "manba", "qabul qiluvchi", "dekodlovchi"], 0,
          ["Manba → kodlovchi → kanal → dekodlovchi → qabul qiluvchi.", "Axborot kanal orqali o‘tadi.", "Javob: aloqa kanali."]),
        S("Xat yozib, pochta orqali yubordingiz. Pochta bu sxemada nima?", ["aloqa kanali", "manba", "qabul qiluvchi", "kodlovchi"], 0,
          ["Siz — manba, do‘stingiz — qabul qiluvchi.", "Pochta xatni yetkazadi — kanal.", "Javob: aloqa kanali."]),
        M("Quyidagilardan qaysilari axborot jarayonlari?", ["saqlash", "uzatish", "qayta ishlash", "kodlovchi"], [0, 1, 2],
          ["Jarayonlar — fe’l bilan ifodalanadi: to‘plash, saqlash, qayta ishlash, uzatish.", "Kodlovchi — sxema qismi, jarayon emas."]),
    ],
}

# ---------------- 1.1.04 ----------------
t_kod = {
    "nom": "Kodlash: ikkilik kod, ASCII, Unicode",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Kodlash — axborotni boshqa, qulayroq belgilar tizimiga o‘tkazish. Kompyuterda — ikkilik kodlash (0 va 1). "
          "ASCII — American Standard Code for Information Interchange: bitta belgi 8 bit (1 bayt), 256 belgi. "
          "Unicode — bitta belgi 16 bit (2 bayt), 65 536 belgi. Morze alifbosi — qisqa va uzun signal (nuqta va tire)."),
        Q("ASCII nomidagi oxirgi ikki so‘z qaysi?", ["Information Interchange", "International Interchange", "Information Internet", "International Internet"], 0,
          "To‘g‘ri: axborot almashinuvi — Information Interchange."),
    ],
    "usullar": [{"nom": "ASCII tuzog‘idan qoching", "qadamlar": [
        "ASCII — axborot almashinuvi kodi: Information Interchange.",
        "«International» yoki «Internet» bor variant — xato.",
        "Bitlar: ASCII — 8, Unicode — 16."]}],
    "savollar": [
        S("ASCII qisqartmasining to‘liq yozilishini ko‘rsating.", ["American Standard Code for Information Interchange", "American Standard Code for International Interchange",
          "American Standard Code for Information Internet", "American Standard Code for International Internet"], 0,
          ["Kerakli so‘zlar — Information va Interchange.", "Javob: American Standard Code for Information Interchange."]),
        O("ASCII kodlashda bitta belgi necha bit?", "8", ["ASCII — 1 bayt = 8 bit.", "Javob: 8."], "easy"),
        O("Unicode kodlashda bitta belgi necha bit?", "16", ["Unicode — 2 bayt = 16 bit.", "Javob: 16."], "easy"),
        O("ASCII jadvalida nechta belgi bor?", "256", ["8 bit bilan 2⁸ = 256 ta belgi.", "Javob: 256."]),
        S("Kompyuterda axborotni kodlash usuli nima deb ataladi?", ["ikkilik kodlash", "o‘nlik kodlash", "grafik kodlash", "Morze kodi"], 0,
          ["Kompyuter 0 va 1 bilan ishlaydi.", "Javob: ikkilik kodlash."]),
        S("Telegrafda ism uzun va qisqa signallar bilan uzatildi. Bu qanday kodlash?", ["belgili kodlash", "raqamli kodlash", "grafik kodlash", "tovushli kodlash"], 0,
          ["Morze alifbosi — har harf nuqta va tire belgilari bilan.", "Javob: belgili kodlash."], "medium"),
    ],
}

# ---------------- 1.1.05 ----------------
STAIR = "bit —(×8)→ bayt —(×1024)→ Kbayt —(×1024)→ Mbayt —(×1024)→ Gbayt —(×1024)→ Tbayt"
t_birlik = {
    "nom": "Birliklarni o‘tkazish va taqqoslash",
    "tur": "hisob",
    "nazariya": [
        T("Zinapoya",
          "Eng kichik birlik — bit. 1 bayt = 8 bit, keyingi har pog‘ona 1024 marta katta. Kichik birlikka tushsangiz — ko‘paytirasiz, "
          "katta birlikka chiqsangiz — bo‘lasiz. Qulay yo‘l: 8 = 2³, 1024 = 2¹⁰, shuning uchun 1 Kbayt = 2¹³ bit, 1 Mbayt = 2²³ bit."),
        TB("Birliklar", ["Birlik", "Baytda", "Bitda"], [
            ["1 bayt", "1", "2³ = 8"], ["1 Kbayt", "2¹⁰ = 1024", "2¹³"], ["1 Mbayt", "2²⁰", "2²³"], ["1 Gbayt", "2³⁰", "2³³"]]),
        Q("Kbaytdan baytga o‘tishda nima qilamiz?", ["1024 ga ko‘paytiramiz", "1024 ga bo‘lamiz", "8 ga ko‘paytiramiz", "1000 ga ko‘paytiramiz"], 0,
          "To‘g‘ri: kichik birlikka tushganda ko‘paytiriladi, Kbayt → bayt — 1024."),
    ],
    "usullar": [
        {"nom": "Zinapoya", "qadamlar": [STAIR, "Pastga (kichik birlikka) — ko‘paytiring, yuqoriga — bo‘ling.", "Har pog‘onani alohida o‘ting."]},
        {"nom": "Testda tez yo‘l: 2 ning darajalari", "qadamlar": [
            "Sonni va birlikni 2 ning darajasiga aylantiring: Kbayt = 2¹⁰ bayt, bayt = 2³ bit.",
            "Darajalarni qo‘shing yoki ayiring.", "Taqqoslashda hammasini bitta birlikka keltiring."]},
    ],
    "savollar": [
        O("3 Kbayt necha bayt?", "3072", ["Kbayt → bayt: 1024 ga ko‘paytiramiz.", "3 · 1024 = 3072."], "easy"),
        O("2 Kbayt necha bit?", "16384", ["2 Kbayt = 2 · 1024 = 2048 bayt.", "2048 · 8 = 16384 bit."]),
        O("16384 bit necha Kbayt?", "2", ["16384 : 8 = 2048 bayt.", "2048 : 1024 = 2 Kbayt."]),
        O("4096 bayt necha Kbayt?", "4", ["Baytdan Kbaytga — 1024 ga bo‘lamiz.", "4096 : 1024 = 4."], "easy"),
        O("1 Mbayt necha Kbayt?", "1024", ["Mbayt → Kbayt: bir pog‘ona pastga.", "1 · 1024 = 1024."], "easy"),
        O("0,5 Mbayt necha Kbayt?", "512", ["Mbayt → Kbayt: 1024 ga ko‘paytiramiz.", "0,5 · 1024 = 512."]),
        O("2²⁰ bit necha Kbayt?", "128", ["Bayt: 2²⁰ : 2³ = 2¹⁷.", "Kbayt: 2¹⁷ : 2¹⁰ = 2⁷ = 128."], "hard"),
        O("1 Kbayt = 2ˣ bit. x ni toping.", "13", ["1 Kbayt = 2¹⁰ bayt.", "1 bayt = 2³ bit, demak 2¹⁰ · 2³ = 2¹³ bit.", "Javob: 13."], "medium"),
        S("Quyidagi tengliklardan qaysi biri noto‘g‘ri?", ["1 Gbayt = 1024 Tbayt", "1 bayt = 8 bit", "1 Kbayt = 1024 bayt", "1 Tbayt = 1024 Gbayt"], 0,
          ["Katta birlik kichigidan ko‘p bo‘lolmaydi.", "Gbayt Tbaytdan kichik — 1 Gbayt 1024 Tbayt bo‘lolmaydi.", "Javob: 1 Gbayt = 1024 Tbayt."]),
        S("Qaysi biri eng katta hajm?", ["1,5 Kbayt", "1500 bayt", "12000 bit", "1 Kbayt"], 0,
          ["Hammasini baytga keltiramiz.", "1,5 Kbayt = 1536 bayt, 12000 bit = 1500 bayt, 1 Kbayt = 1024 bayt.", "Eng kattasi — 1,5 Kbayt."], "medium"),
    ],
}

# ---------------- 1.1.06 ----------------
t_n2i = {
    "nom": "N = 2ⁱ: hodisalar soni va axborot miqdori",
    "tur": "hisob",
    "nazariya": [
        T("Bitta formula",
          "N ta teng ehtimolli variantdan bittasini bilsak, i bit axborot olamiz: N = 2ⁱ. «Necha bit?» — i ni topasiz, "
          "«nechta variant?» — N ni. N ikkining darajasi bo‘lmasa, i — kattaroq eng yaqin daraja: 50 ta o‘quvchi uchun 2⁵ = 32 yetmaydi, "
          "2⁶ = 64 yetadi, demak 6 bit."),
        TB("2 ning darajalari", ["i", "1", "2", "3", "4", "5", "6", "7", "8", "10"], [["N = 2ⁱ", "2", "4", "8", "16", "32", "64", "128", "256", "1024"]]),
        Q("50 xil holatni kodlash uchun necha bit kerak? Qaysi daraja yetadi?", ["2⁶ = 64, demak 6 bit", "2⁵ = 32, demak 5 bit", "50 : 2 = 25 bit", "2⁷ = 128, demak 7 bit"], 0,
          "To‘g‘ri: 32 yetmaydi, 64 yetadi — 6 bit."),
    ],
    "usullar": [{"nom": "Darajalar jadvali", "qadamlar": [
        "Savol nimani so‘rayapti: bit (i) yoki variantlar soni (N)?",
        "i so‘ralsa: N dan katta yoki unga teng bo‘lgan eng kichik 2 darajasini toping — daraja ko‘rsatkichi javob.",
        "N so‘ralsa: 2 ni i-darajaga ko‘taring."]},
        {"nom": "Testda tez yo‘l", "qadamlar": [
            "Variantlardagi bitni 2 ga daraja qilib tekshiring: 2ⁱ ≥ N bo‘lishi kerak.",
            "Shartni qanoatlantiradigan eng kichik i — javob."]}],
    "savollar": [
        O("32 ta kartochkadan bittasi tanlandi. Bu xabar necha bit axborot beradi?", "5", ["N = 32.", "32 = 2⁵, demak i = 5."], "easy"),
        O("Sinfda 50 ta o‘quvchi bor. Bitta o‘quvchini ajratish uchun kamida necha bit kerak?", "6", ["N = 50 — 2 ning darajasi emas.", "2⁵ = 32 < 50 ≤ 64 = 2⁶.", "Javob: 6."]),
        O("Xabar 7 bit axborot beradi. Nechta teng ehtimolli variant bo‘lgan?", "128", ["i = 7.", "N = 2⁷ = 128."], "easy"),
        O("Shaxmat taxtasidagi 64 ta katakdan biri tanlandi. Necha bit axborot olindi?", "6", ["N = 64.", "64 = 2⁶, i = 6."], "easy"),
        O("1 dan 100 gacha o‘ylangan sonni topish uchun kamida necha bit axborot kerak?", "7", ["N = 100.", "2⁶ = 64 < 100 ≤ 128 = 2⁷.", "Javob: 7."]),
        O("Svetofor 3 xil rangda yonadi. Bitta rangni kodlash uchun kamida necha bit kerak?", "2", ["N = 3.", "2¹ = 2 < 3 ≤ 4 = 2².", "Javob: 2."]),
        O("4 bit bilan nechta turli holatni kodlash mumkin?", "16", ["i = 4.", "N = 2⁴ = 16."], "easy"),
        O("Lotoreyada 200 ta chiptadan biri yutdi. Bu xabarni kodlash uchun kamida necha bit kerak?", "8", ["N = 200.", "2⁷ = 128 < 200 ≤ 256 = 2⁸.", "Javob: 8."], "hard"),
        O("Xabar 10 bit axborot beradi. Nechta teng ehtimolli variant bo‘lgan?", "1024", ["i = 10.", "N = 2¹⁰ = 1024."]),
    ],
}

# ---------------- 1.1.07 ----------------
t_jamiyat = {
    "nom": "Axborotlashgan jamiyat: asosiy belgilar",
    "tur": "bilim",
    "nazariya": [
        T("Eslab qolish kerak bo‘lganlar",
          "Axborotlashgan jamiyatda ishlovchilarning ko‘pchiligi axborot bilan band (yaratish, saqlash, qayta ishlash, sotish), "
          "asosiy resurs va mahsulot — axborot va bilim. Axborot madaniyati — axborot bilan to‘g‘ri ishlash ko‘nikmasi. "
          "O‘zbekistonda «Raqamli O‘zbekiston — 2030» strategiyasi qabul qilingan."),
        Q("Axborotlashgan jamiyatda asosiy resurs nima?", ["axborot va bilim", "yer", "neft", "zavod uskunalari"], 0,
          "To‘g‘ri: bu jamiyatda axborot va bilim asosiy boylik."),
    ],
    "usullar": [{"nom": "Uchta belgini eslang", "qadamlar": [
        "Ko‘pchilik axborot bilan ishlaydi.", "Asosiy resurs — axborot va bilim.", "Hamma joyda kompyuter va tarmoqlar.",
        "Yer, neft, zavod — sanoat yoki agrar jamiyat belgilari."]}],
    "savollar": [
        S("Axborotlashgan jamiyatning asosiy belgisini ko‘rsating.", ["ishlovchilarning ko‘pchiligi axborot bilan band", "aholining ko‘pchiligi qishloq xo‘jaligida ishlaydi",
          "asosiy resurs — yer", "asosiy mahsulot — sanoat mollari"], 0,
          ["Axborotlashgan jamiyat — axborot bilan ishlovchilar ko‘p.", "Qolganlari agrar va sanoat jamiyati belgilari."]),
        S("Axborotlashgan jamiyatda asosiy mahsulot nima?", ["axborot va bilim", "oziq-ovqat", "temir va po‘lat", "mashinalar"], 0,
          ["Asosiy resurs va mahsulot — axborot va bilim.", "Javob: axborot va bilim."]),
        S("Axborot bilan to‘g‘ri ishlash, uni izlash, baholash va qo‘llash ko‘nikmasi nima deb ataladi?", ["axborot madaniyati", "axborot xavfsizligi",
          "axborot texnologiyasi", "kibernetika"], 0, ["Kalit so‘z — «ko‘nikma», «to‘g‘ri ishlash».", "Javob: axborot madaniyati."]),
        S("O‘zbekistonda raqamli iqtisodiyotni rivojlantirish strategiyasi qanday nomlanadi?", ["«Raqamli O‘zbekiston — 2030»", "«Elektron O‘zbekiston — 2020»",
          "«Axborotlashgan O‘zbekiston — 2025»", "«IT-O‘zbekiston — 2035»"], 0, ["Strategiya 2020-yilda qabul qilingan.", "Javob: «Raqamli O‘zbekiston — 2030»."], "medium"),
        M("Quyidagilardan qaysilari axborotlashgan jamiyat belgilari?", ["axborot asosiy resurs", "ko‘pchilik axborot bilan band", "kompyuter va tarmoqlar keng tarqalgan",
          "aholining ko‘pchiligi dehqonchilik bilan band"], [0, 1, 2],
          ["Uchta belgi: axborot — resurs, ko‘pchilik axborot bilan band, kompyuter va tarmoqlar.", "Dehqonchilik — agrar jamiyat belgisi."]),
        S("Quyidagilardan qaysi biri sanoat jamiyatining belgisi?", ["asosiy mahsulot — zavod va fabrikalarda ishlab chiqariladigan mollar",
          "asosiy resurs — axborot", "ko‘pchilik axborot bilan band", "hamma joyda internet"], 0,
          ["Axborot va internet — axborotlashgan jamiyat.", "Zavod mollari — sanoat jamiyati."], "medium"),
    ],
}

def A(manba, tur, q):
    """Dars boshidagi attestatsiya savoli (08.12)."""
    return {"manba": manba, "tur": tur, **q}


ATT = {
    # 18318 (Attestatsiya 2026) — variantlar manbadagidek
    "1.1.01": A("Attestatsiya, 2026", 0, S("Kibernetika atamasiga to‘g‘ri ta’rif berilgan javobni belgilang.", [
        "kompyuter va kommunikatsion texnologiyalar yordamida axborotni katta tezlikda izlash, to‘plash, saqlash, qayta ishlash va uzatish usullarini o‘rgatuvchi fan",
        "inson faoliyatining turli sohalarida axborotlarni izlash, to‘plash, saqlash, qayta ishlash va uzatish jarayonida ishlatiladigan usullar va texnik vositalar",
        "inson sezgi organlari orqali atrof-muhitdan olingan turli ma’lumotlarni avtomatik tahlil qiluvchi fan",
        "axborotni qabul qilish, saqlash, uni qayta ishlash jarayonlarni avtomatik tarzda boshqarish bilan shug‘ullanuvchi fan"], 3,
        ["Kibernetikaning kalit so‘zi — «boshqarish».", "«Fan … o‘rgatuvchi» — informatika, «usullar va texnik vositalar» — axborot texnologiyasi, "
         "«sezgi organlari orqali tahlil» — chalg‘ituvchi.", "Javob: jarayonlarni avtomatik boshqarish bilan shug‘ullanuvchi fan."], "medium")),
    # 668 (Attestatsiya 2022) — manbada variantsiz; javob manbadagi kalit
    "1.1.02": A("Attestatsiya, 2022", 1, S("Qanday axborotga ilmiy axborot deyiladi?", [
        "tabiat, jamiyat va fikrlashning obyektiv qonuniyatlarini ifodalovchi mantiqiy axborot",
        "inson nazariy va amaliy faoliyati natijasida to‘plangan tajriba", "ommaviy axborot vositalarida e’lon qilingan axborot",
        "kompyuter xotirasida saqlanadigan ma’lumotlar"], 0,
        ["Kalit so‘zlar — «qonuniyat» va «mantiqiy».", "«Faoliyat natijasi, tajriba» — bilimning ta’rifi.", "Javob: qonuniyatlarni ifodalovchi mantiqiy axborot."])),
    "1.1.03": A("Attestatsiyaga o‘xshash savol", 0, S("Talaba ma’ruzani diktofonga yozib oldi. Bu qaysi axborot jarayoni?",
        ["saqlash", "uzatish", "qayta ishlash", "to‘plash"], 0, ["Fe’l — «yozib oldi».", "Yozib qo‘yish — saqlash.", "Javob: saqlash."], "easy")),
    # 19544 (namunaviy savollar to'plami)
    "1.1.04": A("Namunaviy attestatsiya savollari", 0, S("ASCII so‘zining kengaytmasi qaysi qatorda berilgan?", [
        "American Standard Code for International Interchange", "American Standard Code for Information Internet",
        "American Standard Code for International Internet", "American Standard Code for Information Interchange"], 3,
        ["ASCII — axborot almashinuvi kodi: Information Interchange.", "«International» yoki «Internet» bor variantlar xato.",
         "Javob: American Standard Code for Information Interchange."])),
    # 20334 (namunaviy savollar to'plami) — manbada variantsiz
    "1.1.05": A("Namunaviy attestatsiya savollari", 0, S("Xato ko‘rsatilgan axborot o‘lchovini ko‘rsating.", [
        "1 Gigabayt = 1024 Terabayt", "1 Kilobayt = 1024 bayt", "1 Megabayt = 1024 Kilobayt", "1 bayt = 8 bit"], 0,
        ["Zinapoya: bit → bayt → Kbayt → Mbayt → Gbayt → Tbayt, har pog‘ona katta.", "Gigabayt Terabaytdan kichik — 1 Gbayt 1024 Tbayt bo‘lolmaydi.",
         "Javob: 1 Gigabayt = 1024 Terabayt."], "easy")),
    "1.1.06": A("Attestatsiyaga o‘xshash savol", 0, O("Musobaqada 30 ta sportchi qatnashmoqda. G‘olibning raqamini xabar qilish uchun kamida necha bit kerak?", "5",
        ["N = 30 — 2 ning darajasi emas.", "2⁴ = 16 < 30 ≤ 32 = 2⁵.", "Javob: 5."])),
    "1.1.07": A("Attestatsiyaga o‘xshash savol", 0, S("Axborotlashgan jamiyatda ishlovchilarning ko‘pchiligi nima bilan band bo‘ladi?",
        ["axborotni yaratish, saqlash, qayta ishlash va sotish", "qishloq xo‘jaligi mahsulotlarini yetishtirish", "zavod va fabrikalarda mol ishlab chiqarish",
         "qurilish"], 0, ["Axborotlashgan jamiyat — ko‘pchilik axborot bilan ishlaydi.", "Dehqonchilik — agrar, zavod — sanoat jamiyati."], "easy")),
}

doc = {
    "mavzu": "1.1",
    "_izoh": "Dars oqimi kontenti (06.12 kech, attestatsiyaga yo'naltirilgan): turlar haqiqiy attestatsiya savollari to'plamidan, "
             "hajm dars dolzarbligiga mos; bilim turi — qisqa oqim, hisob turi — to'liq oqim. Son yoki ≤ 3 belgili javob — ochiq, "
             "qolgani — yopiq. I = K·i va uzatish tezligi 1.2.2 da. Claude yozgan, foydalanuvchi tekshirib tasdiqlaydi.",
    "darslar": [
        {"kod": "1.1.01", "turlar": [t_tarif, t_tarkib]},
        {"kod": "1.1.02", "turlar": [t_turlar, t_xossa]},
        {"kod": "1.1.03", "turlar": [t_jarayon]},
        {"kod": "1.1.04", "turlar": [t_kod]},
        {"kod": "1.1.05", "turlar": [t_birlik]},
        {"kod": "1.1.06", "turlar": [t_n2i]},
        {"kod": "1.1.07", "turlar": [t_jamiyat]},
    ],
}

# Attestatsiya savoli turidan qo'shimcha savollar (08.12: dars testi kamida 3 savol, shu tipdagi)
EXTRA = {
    "1.1.01": [
        S("Axborotni qabul qilish, saqlash va qayta ishlash jarayonlarini avtomatik tarzda boshqarish bilan shug‘ullanuvchi fan — bu …",
          ["kibernetika", "informatika", "axborot texnologiyasi", "robototexnika"], 0,
          ["Kalit so‘z — «boshqarish».", "Javob: kibernetika."]),
        S("«Kompyuter va kommunikatsion texnologiyalar yordamida axborotni katta tezlikda izlash, to‘plash, saqlash, qayta ishlash va "
          "uzatish usullarini o‘rgatuvchi fan». Bu ta’rif qaysi atamaga tegishli?", ["informatika", "kibernetika", "axborot texnologiyasi", "axborot jarayoni"], 0,
          ["Kalit so‘zlar — «o‘rgatuvchi fan» va «kompyuter yordamida».", "Javob: informatika."]),
        S("«Inson faoliyatining turli sohalarida axborotni izlash, to‘plash, saqlash, qayta ishlash va uzatish jarayonida ishlatiladigan usullar "
          "va texnik vositalar». Bu qaysi atamaning ta’rifi?", ["axborot texnologiyasi", "informatika", "kibernetika", "axborot jarayoni"], 0,
          ["Kalit so‘z — «usullar va texnik vositalar».", "Javob: axborot texnologiyasi."]),
        S("«Kibernetika» atamasining asosiy ma’nosi qaysi so‘z bilan bog‘liq?", ["boshqarish", "hisoblash", "saqlash", "uzatish"], 0,
          ["Kibernetika — boshqarish va aloqa qonuniyatlari haqidagi fan.", "Javob: boshqarish."], "easy"),
    ],
    "1.1.02": [
        S("Inson nazariy va amaliy faoliyatining natijasi bo‘lib, tajribani jamlagan axborot qanday ataladi?",
          ["bilim", "ilmiy axborot", "ma’lumot", "xabar"], 0, ["Kalit so‘zlar — «faoliyat natijasi», «tajriba».", "Javob: bilim."]),
        S("Tabiat, jamiyat va tafakkurning obyektiv qonuniyatlarini ifodalovchi mantiqiy axborot qanday ataladi?",
          ["ilmiy axborot", "bilim", "ma’lumot", "dolzarb axborot"], 0, ["Kalit so‘zlar — «qonuniyat», «mantiqiy».", "Javob: ilmiy axborot."]),
        S("Qayd etilgan, lekin hali ma’nosi tahlil qilinmagan faktlar qanday ataladi?",
          ["ma’lumot", "bilim", "ilmiy axborot", "axborot jarayoni"], 0, ["Ma’lumot — qayd etilgan faktlar.", "Ma’nosi tushunilsa — axborot, tizimlashsa — bilim."]),
        S("Ob-havo ma’lumoti haqiqiy holatga to‘g‘ri kelmadi. Axborotning qaysi xossasi buzilgan?",
          ["ishonchlilik", "dolzarblik", "to‘liqlik", "tushunarlilik"], 0, ["«Haqiqatga mos emas» — ishonchlilik.", "Javob: ishonchlilik."], "easy"),
    ],
    "1.1.03": [
        S("Kutubxonachi kitoblarni mualliflar bo‘yicha alifbo tartibida saraladi. Bu qaysi axborot jarayoni?",
          ["qayta ishlash", "saqlash", "uzatish", "to‘plash"], 0, ["Fe’l — «saraladi».", "Saralash — qayta ishlash."], "easy"),
        S("Sinf rahbari ota-onalarga SMS orqali e’lon yubordi. Bu qaysi axborot jarayoni?",
          ["uzatish", "saqlash", "qayta ishlash", "to‘plash"], 0, ["Fe’l — «yubordi».", "Javob: uzatish."], "easy"),
        S("Sotsiolog aholi o‘rtasida so‘rovnoma o‘tkazdi. Bu qaysi axborot jarayoni?",
          ["to‘plash", "uzatish", "saqlash", "qayta ishlash"], 0, ["So‘rovnoma — axborot yig‘ish.", "Javob: to‘plash."], "easy"),
        S("Fotograf suratlarni flesh-xotiraga ko‘chirib qo‘ydi. Bu qaysi axborot jarayoni?",
          ["saqlash", "uzatish", "qayta ishlash", "to‘plash"], 0, ["Fe’l — «ko‘chirib qo‘ydi» (keyinroq foydalanish uchun).", "Javob: saqlash."], "easy"),
    ],
    "1.1.04": [
        O("Unicode kodlashda bitta belgi necha bayt?", "2", ["Unicode — 16 bit.", "16 : 8 = 2 bayt."], "easy"),
        S("Kompyuterda matnli axborotni kodlash uchun qaysi jadval ishlatiladi?", ["ASCII", "HTML", "JPEG", "MP3"], 0,
          ["HTML — veb-sahifa tili, JPEG — rasm, MP3 — tovush formati.", "Javob: ASCII."], "easy"),
        O("8 bit yordamida nechta turli belgini kodlash mumkin?", "256", ["N = 2ⁱ, i = 8.", "2⁸ = 256."]),
        S("ASCII qisqartmasidagi oxirgi ikki «I» harfi nimani bildiradi?", ["Information Interchange", "International Internet",
          "Information Internet", "International Interchange"], 0, ["ASCII — axborot almashinuvi kodi.", "Javob: Information Interchange."]),
    ],
    "1.1.05": [
        S("Quyidagi tengliklardan qaysi biri to‘g‘ri?", ["1 Kbayt = 1024 bayt", "1 Kbayt = 1000 bit", "1 bayt = 10 bit", "1 Mbayt = 1024 bayt"], 0,
          ["1 bayt = 8 bit, keyingi pog‘onalar 1024 marta.", "Javob: 1 Kbayt = 1024 bayt."], "easy"),
        S("Qaysi qatorda xato tenglik berilgan?", ["1 bayt = 1024 bit", "1 Tbayt = 1024 Gbayt", "1 Kbayt = 8192 bit", "1 Mbayt = 1024 Kbayt"], 0,
          ["1 bayt = 8 bit, 1024 emas.", "Javob: 1 bayt = 1024 bit."]),
        O("1 Kbayt necha bit?", "8192", ["1 Kbayt = 1024 bayt.", "1024 · 8 = 8192 bit."]),
        O("Axborotning eng kichik o‘lchov birligi qanday ataladi?", "bit", ["Eng kichik birlik — bit (0 yoki 1).", "Javob: bit."], "easy",
          hint="Bitta so‘z bilan yozing"),
    ],
    "1.1.06": [
        O("Guruhda 20 ta talaba bor. Bitta talabani ajratish uchun kamida necha bit kerak?", "5", ["N = 20.", "2⁴ = 16 < 20 ≤ 32 = 2⁵.", "Javob: 5."]),
        O("Kutubxonada 1000 ta kitob bor. Bitta kitob raqamini kodlash uchun kamida necha bit kerak?", "10", ["N = 1000.", "2⁹ = 512 < 1000 ≤ 1024 = 2¹⁰.", "Javob: 10."]),
        O("O‘yin kubigida 6 ta tomon bor. Tushgan tomonni kodlash uchun kamida necha bit kerak?", "3", ["N = 6.", "2² = 4 < 6 ≤ 8 = 2³.", "Javob: 3."], "easy"),
        O("Binoda 12 qavat bor. Lift to‘xtagan qavatni kodlash uchun kamida necha bit kerak?", "4", ["N = 12.", "2³ = 8 < 12 ≤ 16 = 2⁴.", "Javob: 4."], "easy"),
    ],
    "1.1.07": [
        S("Axborotlashgan jamiyatning asosiy resursi nima?", ["axborot va bilim", "yer", "kapital", "ishchi kuchi"], 0,
          ["Axborotlashgan jamiyatda asosiy boylik — axborot va bilim.", "Javob: axborot va bilim."], "easy"),
        S("Axborotlashgan jamiyatda qaysi kasb egalari eng ko‘p bo‘ladi?", ["axborot bilan ishlovchilar (dasturchi, tahlilchi, operator)",
          "dehqonlar", "temirchilar", "konchilar"], 0, ["Bu jamiyatda ko‘pchilik axborot bilan ishlaydi.", "Javob: axborot bilan ishlovchilar."], "easy"),
        S("Quyidagilardan qaysi biri axborotlashgan jamiyat belgisi emas?", ["aholining ko‘pchiligi dehqonchilik bilan band",
          "kompyuter va internet keng tarqalgan", "axborot — tovar", "ko‘pchilik axborot bilan band"], 0,
          ["Dehqonchilik — agrar jamiyat belgisi.", "Javob: aholining ko‘pchiligi dehqonchilik bilan band."]),
        S("Axborot madaniyati deganda nima tushuniladi?", ["axborot bilan to‘g‘ri ishlash ko‘nikmasi", "kompyuter qurilmasi", "dastur turi", "aloqa kanali"], 0,
          ["Madaniyat — ko‘nikma va odob.", "Javob: axborot bilan to‘g‘ri ishlash ko‘nikmasi."], "easy"),
    ],
}

for lesson in doc["darslar"]:
    lesson["attestatsiya"] = ATT[lesson["kod"]]
    lesson["turlar"][lesson["attestatsiya"]["tur"]]["savollar"] += EXTRA[lesson["kod"]]

out = Path(__file__).resolve().parent.parent / "app" / "content" / "oqim" / "1.1.json"
out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
n = sum(len(t["savollar"]) for d in doc["darslar"] for t in d["turlar"])
print(out, "turlar:", sum(len(d["turlar"]) for d in doc["darslar"]), "savollar:", n)

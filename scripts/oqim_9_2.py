"""9.2.1 «Internet xizmatlari va qidiruv» va 9.2.2 «Axborot xavfsizligi» dars oqimlari: app/content/oqim/9.2.1.json, 9.2.2.json.

Haqiqiy savollar (08.12 tahlili: 9.2.1 — 44, 9.2.2 — 4). Qidiruv so'rovlari natijalari (Eyler–Venn, kiritish-chiqarish formulasi)
kod bilan hisoblanadi; URL bo'laklarini tiklash — barcha tartiblarni tekshirib.
Ishga tushirish: .venv/Scripts/python scripts/oqim_9_2.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, T, TB, bilim, tur, yoz  # noqa: E402
from oqim_yordam import SQ as _SQ  # noqa: E402


def SQ(text, right, wrong, why, d="easy"):
    if len(right) <= 3:
        return _SQ(text, right + " (javob)", [w + " (javob)" for w in wrong], why, d)
    return _SQ(text, right, wrong, why, d)


s01 = bilim("Internet va uning xizmatlari",
            "Internet xizmatlari: WWW (gipermatnli hujjatlar — veb-sahifalar, HTTP/HTTPS), elektron pochta (yuborish — SMTP, olish — POP3/IMAP; bir xatni "
            "ro‘yxatdagi barcha manzillarga birdan yuborish mumkin; manzil: login@domen), FTP (fayl almashish), messenjerlar va IP-telefoniya, forum, "
            "bulutli xizmatlar, onlayn ta’lim. Internet provayderi (ISP) — Internetga ulanish xizmatini ko‘rsatuvchi tashkilot.",
            Q("Internetga ulanish xizmatini ko‘rsatuvchi tashkilot?", ["Internet provayderi", "brauzer", "server", "hosting"], 0, "To‘g‘ri: ISP."),
            ["WWW — veb-sahifalar; e-mail — SMTP/POP3/IMAP; FTP — fayllar.", "Provayder — ulanish beradi.", "E-mail manzili — login@domen."],
            [SQ("WWW qanday xizmat?", "gipermatnli hujjatlarni (veb-sahifalarni) ko‘rish xizmati", ["elektron pochta", "fayl arxivlash", "IP-telefoniya"], "World Wide Web."),
             SQ("Elektron pochta xabarlarini qabul qilish protokoli?", "POP3 yoki IMAP", ["SMTP", "FTP", "HTTP"], "Retrieve."),
             SQ("Bir xatni elektron pochtadan nechta mijozga birdan yuborish mumkin?", "ro‘yxatdagi barcha mijozlarga", ["faqat bittasiga", "faqat ikkitasiga", "faqat 10 tagacha"],
                "Ko‘p manzilli yuborish."),
             SQ("E-mail manzilining to‘g‘ri yozilishi?", "ali.valiyev@mail.uz", ["ali.valiyev.mail.uz", "@ali.valiyev mail.uz", "www.ali@uz"], "login@domen."),
             SQ("Fayl almashish protokoli?", "FTP protokoli", ["SMTP protokoli", "DNS protokoli", "POP3 protokoli"], "FTP."),
             SQ("Xatga fayl biriktirish nima deyiladi?", "ilova (attachment)", ["imzo", "spam", "mavzu"], "Attachment."),
             SQ("«Nusxa» (CC) maydoni nima uchun?", "xatning nusxasini boshqa qabul qiluvchilarga yuborish uchun", ["xatni o‘chirish uchun", "fayl biriktirish uchun", "parol uchun"], "Carbon copy.", "medium"),
             SQ("«Yashirin nusxa» (BCC) dagi manzillar boshqa qabul qiluvchilarga ko‘rinadimi?", "yo‘q, ko‘rinmaydi", ["ha, ko‘rinadi", "faqat jo‘natuvchiga emas", "faqat serverga ko‘rinmaydi"],
                "Blind copy.", "medium"),
             SQ("IP-telefoniyaga misol?", "Telegram yoki WhatsApp orqali qo‘ng‘iroq", ["SMS", "faks", "pochta qutisi"], "VoIP."),
             SQ("Veb-sahifalar qaysi protokol orqali uzatiladi?", "HTTP/HTTPS", ["SMTP", "POP3", "FTP (faqat)"], "Web."),
             SQ("Keraksiz ommaviy reklama xatlari qanday ataladi?", "spam", ["vishing", "attachment", "forum"], "Spam.")])

s07 = bilim("Internet tarixi va domen zonalari",
            "Tarix: ARPANET (1969), Ethernet (1976 — lokal tarmoq texnologiyasi), TCP/IP (1983), WWW va birinchi brauzer (1990, Tim Berners-Li, CERN), "
            "birinchi veb-sayt info.cern.ch (1991-yil 6-avgust), Google (1998, Sergey Brin va Larri Peyj, Stenford). Domen zonalari: .com — tijorat, .org — "
            "notijorat tashkilot, .edu — ta’lim, .gov — davlat, .mil — harbiy, .net — tarmoq; milliy: .uz — O‘zbekiston, .ru, .de, .us. Domen o‘ngdan "
            "chapga o‘qiladi: tuit.uz — uz birinchi daraja.",
            Q(".mil domeni nimani bildiradi?", ["harbiy muassasa", "ta’lim muassasasi", "tijorat", "davlat"], 0, "To‘g‘ri: military."),
            [".com — tijorat, .edu — ta’lim, .gov — davlat, .mil — harbiy, .org — notijorat.", "Milliy: .uz.", "Google — Brin va Peyj; WWW — Berners-Li."],
            [SQ("Google asoschilari?", "Sergey Brin va Larri Peyj", ["Bill Geyts va Pol Allen", "Stiv Jobs va Stiv Voznyak", "Tim Berners-Li"], "1998."),
             SQ("Ta’lim muassasalari domeni?", ".edu domeni", [".gov domeni", ".mil domeni", ".com domeni"], "Education."),
             SQ("O‘zbekiston milliy domeni?", ".uz domeni", [".uzb domeni", ".oz domeni", ".ru domeni"], "ccTLD."),
             SQ("1976-yilda yaratilgan lokal tarmoq texnologiyasi?", "Ethernet", ["ARPANET", "Wi-Fi", "Bluetooth"], "Xerox PARC.", "medium"),
             SQ("Birinchi veb-sayt manzili?", "info.cern.ch", ["google.com", "yahoo.com", "microsoft.com"], "1991.", "medium"),
             SQ("Davlat tashkilotlari domeni?", ".gov domeni", [".org domeni", ".edu domeni", ".net domeni"], "Government."),
             SQ("Notijorat tashkilotlar domeni?", ".org domeni", [".com domeni", ".mil domeni", ".gov domeni"], "Organization."),
             SQ("www.kun.uz manzilida birinchi (yuqori) darajali domen qaysi?", "«uz» qismi", ["«kun» qismi", "«www» qismi", "«kun.uz» qismi"], "O‘ngdagi qism."),
             SQ("Birinchi veb-brauzer qachon va kim tomonidan yaratilgan?", "1990-yil, Tim Berners-Li (CERN)", ["1995-yil, Bill Geyts", "1983-yil, Vint Serf", "2004-yil, Mark Sukerberg"], "WorldWideWeb."),
             SQ("Tijorat tashkilotlari domeni?", ".com domeni", [".edu domeni", ".mil domeni", ".gov domeni"], "Commercial."),
             SQ("Harbiy maqsadda yaratilgan va keyin Internetga aylangan tarmoq?", "ARPANET", ["Intranet", "WWW", "Ethernet"], "1969.")])


def url_pieces(pieces, code, d="medium"):
    s = "".join(pieces[k] for k in code)
    wrong = ["".join(p) for p in itertools.permutations(pieces) if "".join(p) != code][:3]
    shown = "; ".join(f"{k}: «{v}»" for k, v in pieces.items())
    return SQ(f"Fayl manzili bo‘laklari: {shown}. Qaysi tartib to‘g‘ri URL ni beradi?", code, wrong,
              f"Protokol :// server / papka / fayl: {s}.", d)


s02 = tur("URL tuzilishi", "hisob", [
    T("protokol://server/yo‘l/fayl",
      "URL (manzil): protokol (http, https, ftp) + «://» + server (domen) nomi + «/» + papkalar yo‘li + fayl nomi: https://edu.uz/files/test.pdf. Domen "
      "qismlari o‘ngdan chapga: uz — yuqori daraja, edu — ikkinchi. Port (:8080), so‘rov (?q=…), qism (#bo‘lim). Bo‘laklardan URL tiklash: avval protokol "
      "va «://», keyin server, oxirida fayl (kengaytmasi bilan)."),
    Q("https://edu.uz/files/test.pdf da server nomi?", ["edu.uz", "https", "files", "test.pdf"], 0, "To‘g‘ri: :// dan keyingi qism."),
], [M("Qismlar", ["Protokol — «://» gacha.", "Server — keyingi «/» gacha.", "Qolgani — yo‘l va fayl."])],
    [SQ("https://edu.uz/files/test.pdf manzilida protokol qaysi?", "https", ["edu.uz", "files", "test.pdf"], "Boshidagi qism."),
     SQ("http://kun.uz/news/2026/sport.html da fayl nomi?", "sport.html", ["kun.uz", "news", "2026"], "Oxirgi qism."),
     url_pieces({"A": "://", "B": "ftp", "C": ".uz/", "D": "edu", "E": "doc.txt"}, "BADCE"),
     url_pieces({"A": "/img/", "B": "https", "C": "://", "D": "site.uz", "E": "a.png"}, "BCDAE"),
     url_pieces({"A": "http", "B": ".org", "C": "/index.htm", "D": "://", "E": "wiki"}, "ADEBC", "hard"),
     SQ("URL da «?» belgisidan keyin nima keladi?", "so‘rov parametrlari (q=…)", ["protokol", "domen", "port"], "Query string.", "medium"),
     SQ("http://site.uz:8080/ da 8080 nima?", "port raqami", ["IP-manzil", "fayl nomi", "papka"], "Port.", "medium"),
     SQ("URL nima?", "Internetdagi resurs (sahifa, fayl) manzili", ["elektron pochta", "brauzer nomi", "protokol turi"], "Uniform Resource Locator."),
     SQ("www.inbox.uz, www.yahoo.com, www.google.uz yozuvlari nima?", "veb-saytlar (portallar, qidiruv tizimlari) manzillari", ["e-mail manzillari", "IP-manzillar", "fayl nomlari"], "Domen."),
     SQ("Shifrlangan ulanishni bildiruvchi protokol?", "https", ["http", "ftp", "file"], "TLS."),
     O("https://www.tuit.uz/abiturient/qabul.html manzilida nechta «/» belgisi bor?", 4, ["https:// — 2 ta, keyin 2 ta.", "Jami 4."], "easy")])

s03 = bilim("Brauzerlar va tezkor tugmalar",
            "Brauzerlar: Google Chrome, Mozilla Firefox, Microsoft Edge, Opera, Safari, Yandex.Browser. Tezkor tugmalar: Ctrl+T — yangi vkladka, Ctrl+W — yopish, "
            "Ctrl+Shift+T — yopilganni qayta ochish, Ctrl+L (yoki F6, Alt+D) — manzil satri, Ctrl+J — yuklanmalar, Ctrl+H — tarix, Ctrl+D — xatcho‘p, Ctrl+P — "
            "chop, Ctrl+F — sahifada qidirish, F5 — yangilash, F11 — to‘liq ekran, F1 — yordam (Spravka), Ctrl+Shift+N — inkognito. Birinchi brauzer — "
            "WorldWideWeb (1990).",
            Q("Manzil satrini tez tahrirlash tugmalari?", ["Ctrl+L", "Ctrl+J", "Ctrl+K", "Ctrl+H"], 0, "To‘g‘ri: Location."),
            ["T — tab, W — yopish, L — manzil, J — yuklanmalar, H — tarix, D — xatcho‘p.", "F5 — yangilash, F11 — to‘liq ekran.", "Ctrl+Shift+N — inkognito."],
            [SQ("Brauzerlar to‘g‘ri ko‘rsatilgan qator?", "Opera, Google Chrome, Edge", ["Word, Excel, Opera", "Windows, Linux, Chrome", "Google, Yandex, Bing"], "Brauzerlar."),
             SQ("Yuklanmalar ro‘yxati?", "Ctrl+J", ["Ctrl+D", "Ctrl+L", "Ctrl+P"], "Downloads."),
             SQ("Sahifani xatcho‘plarga qo‘shish?", "Ctrl+D", ["Ctrl+J", "Ctrl+B+F", "Ctrl+S"], "Bookmark."),
             SQ("Ko‘rilgan sahifalar tarixi?", "Ctrl+H", ["Ctrl+T", "Ctrl+J", "Ctrl+L"], "History."),
             SQ("Yopilgan vkladkani qayta ochish?", "Ctrl+Shift+T", ["Ctrl+T", "Ctrl+Z", "Ctrl+Shift+N"], "Reopen tab.", "medium"),
             SQ("Inkognito (yashirin) oyna?", "Ctrl+Shift+N", ["Ctrl+N", "Ctrl+Shift+T", "Ctrl+I"], "Incognito.", "medium"),
             SQ("Moslang: 1) Ctrl+J 2) Ctrl+D 3) Ctrl+P 4) Ctrl+L; a) chop etish b) yuklanmalar c) manzilni tahrirlash d) xatcho‘p", "1-b, 2-d, 3-a, 4-c",
                ["1-d, 2-b, 3-a, 4-c", "1-b, 2-a, 3-d, 4-c", "1-c, 2-d, 3-a, 4-b"], "J — yuklanma, D — xatcho‘p, P — chop, L — manzil.", "medium"),
             SQ("Brauzerda F1 vazifasi?", "yordam (Spravka)", ["yangilash", "to‘liq ekran", "tarix"], "Help."),
             SQ("Sahifani yangilash tugmasi?", "F5 tugmasi", ["F1 tugmasi", "F11 tugmasi", "F12 tugmasi"], "Reload."),
             SQ("To‘liq ekran rejimi?", "F11 tugmasi", ["F5 tugmasi", "F2 tugmasi", "F1 tugmasi"], "Fullscreen."),
             SQ("Qaysi biri brauzer emas?", "Google (qidiruv tizimi)", ["Mozilla Firefox", "Opera", "Microsoft Edge"], "Google — qidiruv tizimi.", "medium")])

s04 = bilim("Qidiruv so‘rovlari tili",
            "Qidiruv tizimlari: Google, Yandex, Bing. So‘rov operatorlari: «&» yoki AND (bo‘sh joy) — ikkala so‘z ham bo‘lsin (natija kamayadi), «|» yoki OR — "
            "kamida biri (natija ortadi), «-» yoki NOT — so‘zni chiqarish, «\"…\"» — aniq ibora, «*» — istalgan so‘z, site:uz — faqat shu sayt/zona, filetype:pdf — "
            "fayl turi. Natijalar soni bo‘yicha tartib: A & B & C ≤ A & B ≤ A ≤ A | B ≤ A | B | C.",
            Q("Qaysi so‘rov eng ko‘p sahifa topadi?", ["informatika | matematika", "informatika & matematika", "informatika & matematika & fizika", "\"informatika va matematika\""], 0,
              "To‘g‘ri: YOKI — birlashma."),
            ["& — kesishma (kam); | — birlashma (ko‘p).", "\"…\" — aniq ibora; - — chiqarish.", "site:, filetype: — cheklovlar."],
            [SQ("Qaysi so‘rov eng kam sahifa topadi?", "Toshkent & metro & 2026", ["Toshkent | metro", "Toshkent", "Toshkent | metro | 2026"], "Ko‘p & — kam natija."),
             SQ("Faqat .uz saytlarida qidirish?", "site:uz", ["filetype:uz", "\"uz\"", "-uz"], "Site operator."),
             SQ("Faqat PDF fayllarni qidirish?", "filetype:pdf", ["site:pdf", "\"pdf\"", "pdf*"], "Filetype."),
             SQ("Aniq iborani qidirish uchun?", "qo‘shtirnoq ichida yozish", ["& bilan", "| bilan", "* bilan"], "Phrase."),
             SQ("Natijadan «reklama» so‘zini chiqarish?", "-reklama", ["+reklama", "|reklama", "\"reklama\""], "Exclude."),
             SQ("So‘rovlarni natijalar soni o‘sishi bo‘yicha tartiblang: 1) A | B 2) A & B 3) A", "2, 3, 1", ["1, 3, 2", "3, 2, 1", "2, 1, 3"], "& < A < |.", "medium"),
             SQ("Qaysi biri qidiruv tizimi?", "Yandex", ["Opera", "Edge", "Safari"], "Search engine."),
             SQ("«*» operatori qidiruvda nimani bildiradi?", "istalgan so‘z (o‘rinbosar)", ["so‘zni chiqarish", "aniq ibora", "faqat rasmlar"], "Wildcard.", "medium"),
             SQ("So‘rovlarni natijalar soni kamayishi bo‘yicha: 1) A & B & C 2) A | B 3) A & B", "2, 3, 1", ["1, 3, 2", "3, 2, 1", "2, 1, 3"], "| > & > & &.", "medium"),
             SQ("Google da \"informatika fani\" so‘rovi?", "aynan shu iborani topadi", ["ikkala so‘zni alohida", "informatika ni chiqaradi", "faqat rasm"], "Phrase."),
             SQ("Qidiruv natijalari soni & operatori qo‘shilganda qanday o‘zgaradi?", "kamayadi yoki o‘zgarmaydi", ["ortadi", "har doim ikki baravar", "nolga teng"], "Intersection.", "medium")])


def three_and(ab, ac, a_bc, d="hard"):
    x = ab + ac - a_bc
    return O(f"So‘rovlar natijalari (ming sahifa): A & B — {ab}; A & C — {ac}; A & (B | C) — {a_bc}. A & B & C so‘roviga necha ming sahifa topiladi?", x,
             ["A & (B | C) = (A & B) + (A & C) − (A & B & C).", f"{a_bc} = {ab} + {ac} − x → x = {x}."], d)


def or_and(cp, cs, s_cp, d="hard"):
    x = cp + (s_cp - cs)
    return O(f"So‘rovlar natijalari (ming sahifa): C & P — {cp}; C & S — {cs}; S & (C | P) — {s_cp}. (C | S) & P so‘roviga necha ming sahifa topiladi?", x,
             ["S & (C | P) − (C & S) = (S & P) − (C & S & P).", "(C | S) & P = (C & P) + (S & P) − (C & S & P).", f"= {cp} + ({s_cp} − {cs}) = {x}."], d)


s05 = tur("Qidiruv natijalari soni", "hisob", [
    T("Kiritish-chiqarish formulasi",
      "Ikki to‘plam: |A | B| = |A| + |B| − |A & B|. Uch so‘zli so‘rovlarda: A & (B | C) = (A & B) + (A & C) − (A & B & C). Noma’lumni shu tenglikdan "
      "toping. (C | S) & P = (C & P) + (S & P) − (C & S & P), S & P − C & S & P esa S & (C | P) − C & S dan topiladi. Testda tez yo‘l: Eyler–Venn "
      "diagrammasini chizib, har sohaga son yozing."),
    Q("A — 300, B — 200, A & B — 50. A | B = ?", ["450", "500", "550", "250"], 0, "To‘g‘ri: 300 + 200 − 50."),
], [M("Formula", ["Ma’lum so‘rovlarni formulaga qo‘ying.", "Noma’lumni toping.", "Natija mantiqan tekshiring (& ≤ har biri ≤ |)."])],
    [three_and(500, 380, 700), three_and(300, 250, 400, "medium"), or_and(360, 410, 600), or_and(200, 150, 330),
     O("«Matematika» — 500, «Informatika» — 400, «Matematika | Informatika» — 700 ming. «Matematika & Informatika»?", 200, ["500 + 400 − 700 = 200."], "easy"),
     O("A — 600, A & B — 250, A | B — 900. B = ?", 550, ["900 = 600 + B − 250.", "B = 550."], "medium"),
     O("Matematika & Informatika — 200, Matematika & Fizika — 150, Matematika & (Informatika | Fizika) — 270 ming. Matematika & Informatika & Fizika?", 80,
       ["200 + 150 − 270 = 80."], "hard"),
     O("Faqat A (B siz): A — 700, A & B — 260. Natija?", 440, ["700 − 260 = 440."], "easy"),
     O("A | B — 1000, A — 650, B — 520. A & B?", 170, ["650 + 520 − 1000 = 170."], "easy"),
     three_and(150, 120, 200, "medium"),
     SQ("«A & B» natijasi «A» natijasidan katta bo‘lishi mumkinmi?", "yo‘q, hech qachon", ["ha, har doim", "ba’zan", "faqat B ko‘p bo‘lsa"], "Kesishma ≤ har biri.", "easy")])

s06 = bilim("Onlayn hamkorlik va bulutli xizmatlar",
            "Bulutli xizmatlar — fayllarni Internetdagi serverlarda saqlash va har qanday qurilmadan ishlash: Google Drive (15 Gbayt bepul), OneDrive, Yandex "
            "Disk, Dropbox, iCloud, MEGA. Hamkorlikda ishlash: Google Docs/Sheets/Slides, Microsoft 365 — bir hujjatni bir vaqtda bir necha kishi tahrirlaydi, "
            "izoh qoldiradi, versiyalar tarixi saqlanadi; havola orqali kirish huquqi (ko‘rish, izoh, tahrirlash). Onlayn uchrashuv: Zoom, Google Meet, Teams. "
            "Onlayn test va so‘rovnoma: Google Forms, Kahoot.",
            Q("Bir hujjatni bir vaqtda bir necha kishi tahrirlaydigan xizmat?", ["Google Docs", "Notepad", "Paint", "WinRAR"], 0, "To‘g‘ri: onlayn hamkorlik."),
            ["Bulut — Drive, OneDrive, Dropbox.", "Hamkorlik — Google Docs, Microsoft 365.", "Uchrashuv — Zoom, Meet; so‘rovnoma — Forms."],
            [SQ("Onlayn so‘rovnoma va test yaratish xizmati?", "Google Forms", ["Google Maps", "Paint", "WinRAR"], "Forms."),
             SQ("Videokonferensiya xizmati?", "Zoom", ["Excel", "Dropbox", "Google Forms"], "Meetings."),
             SQ("Bulutli saqlashning afzalligi?", "fayllarga istalgan qurilmadan kirish", ["Internet kerak emas", "fayllar faqat bitta kompyuterda", "hajmi cheksiz va bepul"], "Access anywhere."),
             SQ("Google Drive bepul hajmi?", "15 Gbayt", ["1 Mbayt", "1 Tbayt", "cheksiz"], "Free tier.", "medium"),
             SQ("Hujjatga havola orqali faqat ko‘rish huquqini berish mumkinmi?", "ha (ko‘rish, izoh yoki tahrirlash huquqi tanlanadi)", ["yo‘q", "faqat tahrirlash", "faqat egasiga"],
                "Sharing."),
             SQ("Hujjatning oldingi holatlarini qayerdan tiklash mumkin?", "versiyalar tarixidan", ["Savatdan faqat", "BIOS dan", "brauzer tarixidan"], "Version history.", "medium"),
             SQ("Qaysi biri bulutli saqlash xizmati?", "Dropbox", ["Paint", "Notepad", "Calculator"], "Cloud storage."),
             SQ("Interaktiv viktorina platformasi?", "Kahoot", ["Dropbox", "OneDrive", "Gmail"], "Quiz."),
             SQ("Microsoft ning bulutli saqlash xizmati?", "OneDrive", ["Google Drive", "iCloud", "MEGA"], "OneDrive."),
             SQ("Onlayn hamkorlikda izoh qoldirish nima uchun kerak?", "hujjatni o‘zgartirmasdan fikr bildirish uchun", ["hujjatni o‘chirish uchun", "parol qo‘yish uchun", "chop etish uchun"],
                "Comments."),
             SQ("Qaysi xizmat videodars yozib, ulashishga qulay?", "YouTube", ["Excel", "Notepad", "WinRAR"], "Video hosting.")])

# ================= 9.2.2 =================
x01 = bilim("Internetdagi xavflar",
            "Xavflar: viruslar va zararli dasturlar (malware: troyan, chuvalchang — worm, josus — spyware, to‘lov talab qiluvchi — ransomware, rutkit), "
            "fishing (soxta sayt/xat orqali login-parol o‘g‘irlash), farming (pharming — DNS buzilib, foydalanuvchi haqiqiy ko‘rinishdagi soxta saytga "
            "yo‘naltiriladi), spam, DDoS hujum (serverni so‘rovlar bilan to‘ldirish). Himoya: antivirus, yangilanishlar, firewall (tarmoqlararo ekran), "
            "HTTPS, shubhali havolani ochmaslik, zaxira nusxa.",
            Q("DNS buzilib foydalanuvchi soxta saytga yo‘naltirilsa — bu?", ["farming (pharming)", "smishing", "vishing", "spam"], 0, "To‘g‘ri: pharming."),
            ["Soxta xat — fishing; soxta DNS — farming; SMS — smishing; qo‘ng‘iroq — vishing.", "Ransomware — fayllarni shifrlab to‘lov so‘raydi.", "Firewall — tarmoq trafigini filtrlaydi."],
            [SQ("Fayllarni shifrlab, ochish uchun to‘lov talab qiluvchi dastur?", "ransomware", ["spyware", "adware", "firewall"], "Ransom."),
             SQ("Foydali dastur ko‘rinishidagi zararli dastur?", "troyan", ["antivirus", "chuvalchang (worm) emas", "firewall"], "Trojan."),
             SQ("Tarmoq orqali o‘zini o‘zi tarqatuvchi zararli dastur?", "chuvalchang (worm)", ["troyan", "spyware", "rutkit"], "Worm.", "medium"),
             SQ("Foydalanuvchi ma’lumotlarini yashirincha yig‘uvchi dastur?", "spyware (josus dastur)", ["ransomware", "adware", "antivirus"], "Spyware."),
             SQ("Serverni ko‘p so‘rovlar bilan ishdan chiqarish hujumi?", "DDoS", ["fishing", "spam", "farming"], "Denial of service."),
             SQ("Kiruvchi va chiquvchi tarmoq trafigini filtrlovchi himoya vositasi?", "firewall (tarmoqlararo ekran)", ["arxivator", "brauzer", "drayver"], "Firewall."),
             SQ("Soxta xat orqali parolni o‘g‘irlashga urinish?", "fishing (phishing)", ["farming", "DDoS", "spam (faqat reklama)"], "Phishing."),
             SQ("Zararli dasturlarga qarshi asosiy vosita?", "antivirus", ["arxivator", "defragmentator", "brauzer"], "Antivirus."),
             SQ("Tizimda o‘z izini yashiruvchi zararli dasturlar to‘plami?", "rutkit (rootkit)", ["troyan", "adware", "firewall"], "Rootkit.", "hard"),
             SQ("Muntazam zaxira nusxa olish nimadan himoya qiladi?", "ma’lumot yo‘qolishi (masalan, ransomware) oqibatlaridan", ["spamdan", "reklamadan", "sekin Internetdan"], "Backup.", "medium"),
             SQ("Majburiy reklama ko‘rsatuvchi dastur?", "adware", ["spyware", "ransomware", "rootkit"], "Adware.")])

x02 = bilim("Ijtimoiy muhandislik",
            "Ijtimoiy muhandislik — texnik buzish o‘rniga odamni aldash. Turlari: fishing (phishing — soxta elektron xat/sayt), smishing (SMS orqali), "
            "vishing (ovozli qo‘ng‘iroq: «bank xodimi», «tasdiqlash kodini ayting»), farming (soxta DNS yo‘naltirish), pretexting (soxta bahona), baiting "
            "(«qiziq» flesh-disk). Qoidalar: SMS-kod, parol, karta ma’lumotini hech kimga aytmaslik; havolani tekshirish; bank o‘zi kod so‘ramaydi.",
            Q("Qo‘ng‘iroq qilib tasdiqlash kodini so‘rash — qaysi tahdid?", ["vishing", "smishing", "pharming", "virus"], 0, "To‘g‘ri: voice phishing."),
            ["E-mail — fishing; SMS — smishing; qo‘ng‘iroq — vishing.", "Hech kimga SMS-kod aytmang.", "Havola manzilini tekshiring."],
            [SQ("«Siz pul yutdingiz» degan SMS, so‘ng qo‘ng‘iroq qilib kodni so‘rashdi. Qanday tahdid?", "vishing", ["pharming", "smishing (faqat SMS)", "virus"], "Kod — qo‘ng‘iroqda so‘ralgan.", "medium"),
             SQ("Soxta havolali SMS orqali firibgarlik?", "smishing", ["vishing", "farming", "DDoS"], "SMS phishing."),
             SQ("«Bankdan» kelgan, parolni kiritishni so‘ragan elektron xat?", "fishing (phishing)", ["malware", "spam (reklama)", "pharming"], "Phishing."),
             SQ("Bank xodimi qo‘ng‘iroq qilib karta SMS-kodini so‘rasa nima qilish kerak?", "kodni aytmaslik va bankka o‘zi qo‘ng‘iroq qilish", ["kodni aytish", "kartani berish", "parolni SMS qilish"],
                "Bank kod so‘ramaydi."),
             SQ("Ko‘chada topilgan «qiziq» flesh-diskni kompyuterga ulash xavfi qaysi usulga tegishli?", "baiting (qarmoq)", ["vishing", "pharming", "DDoS"], "Baiting.", "medium"),
             SQ("Soxta bahona bilan ma’lumot olish?", "pretexting", ["firewall", "backup", "spam"], "Pretexting.", "hard"),
             SQ("Fishing saytni qanday aniqlash mumkin?", "manzildagi imlo xatolari va shubhali domen orqali", ["rangi orqali", "shrift orqali", "aniqlab bo‘lmaydi"], "URL check.", "medium"),
             SQ("Ijtimoiy muhandislik nimaga asoslanadi?", "insonni aldash va ishonchidan foydalanishga", ["dastur xatolariga", "kuchli kompyuterga", "antivirusga"], "Human factor."),
             SQ("Do‘stingiz nomidan «pul yuborib tur» degan xabar kelsa?", "boshqa yo‘l bilan (qo‘ng‘iroq) tekshirish", ["darhol pul yuborish", "parolni yuborish", "javob bermasdan pul jo‘natish"],
                "Verify."),
             SQ("Elektron pochtaga «rasm» ilovali shubhali xat keldi. Bu qaysi tahdid turi?", "fishing (phishing)", ["malware (faqat)", "spam (reklama)", "pharming"], "Phishing.", "medium"),
             SQ("Vishing so‘zining ma’nosi?", "ovozli (telefon) fishing", ["video fishing", "virus", "veb-sayt"], "Voice.")])

x03 = bilim("Xavfsiz parol va ikki bosqichli autentifikatsiya",
            "Kuchli parol: kamida 12 belgi; katta va kichik harflar, raqamlar, maxsus belgilar; lug‘atdagi so‘z, ism, tug‘ilgan sana emas; har sayt uchun boshqa "
            "parol; parol menejeri. Ikki bosqichli autentifikatsiya (2FA): parol + ikkinchi omil (SMS-kod, ilova kodi, kalit). Parol variantlari soni: N^L "
            "(N — belgilar soni, L — uzunlik) — uzunlik oshsa keskin ortadi.",
            Q("Qaysi parol eng kuchli?", ["T7#mq!2Lr9@w", "123456", "qwerty", "ali2005"], 0, "To‘g‘ri: uzun va turli belgili."),
            ["Uzunlik ≥ 12, turli belgilar.", "Ism, sana, lug‘at so‘zi — kuchsiz.", "2FA — parol + ikkinchi omil."],
            [O("Parol 4 ta raqamdan (0–9). Nechta turli parol bor?", 10000, ["10⁴ = 10 000."], "easy"),
             O("Parol 3 ta kichik lotin harfidan (26 ta). Nechta variant?", 26 ** 3, ["26³ = 17 576."], "medium"),
             SQ("Ikki bosqichli autentifikatsiya nima?", "parol va qo‘shimcha tasdiq (SMS yoki ilova kodi)", ["ikki marta parol kiritish", "ikki xil brauzer", "ikki antivirus"], "2FA."),
             SQ("Qaysi parol kuchsiz?", "Toshkent2008", ["v#9Lq!2pT7&z", "Kz8$wq1!Pm4r", "9!aRt#2mQx7L"], "So‘z + yil — taxmin qilinadi."),
             SQ("Har sayt uchun bir xil parol ishlatish xavfi?", "bitta sayt buzilsa, hamma akkauntlar xavf ostida qoladi", ["xavf yo‘q", "kompyuter sekinlashadi", "parol eskiradi"], "Reuse.", "medium"),
             SQ("Parollarni xavfsiz saqlash vositasi?", "parol menejeri", ["qog‘ozga yozib monitorga yopishtirish", "SMS da saqlash", "do‘stga aytish"], "Password manager."),
             O("Parol uzunligi 8 dan 10 ga oshirildi, belgilar 10 xil. Variantlar necha marta ko‘paydi?", 100, ["10¹⁰ / 10⁸ = 100."], "medium"),
             SQ("Kuchli parolning tavsiya etilgan eng kam uzunligi?", "12 belgi", ["4 belgi", "6 belgi", "1 belgi"], "Length."),
             SQ("2FA da ikkinchi omil sifatida nima ishlatiladi?", "telefonga kelgan kod yoki autentifikator ilovasi", ["ikkinchi parol yozuvi", "foydalanuvchi ismi", "e-mail manzili"], "Second factor."),
             SQ("Parolni qachon almashtirish kerak?", "buzilganlik shubhasi bo‘lganda va muntazam", ["hech qachon", "faqat yangi kompyuter olganda", "har kuni"], "Rotation.", "medium"),
             O("Parol 2 ta harf (26 ta) va 2 ta raqamdan iborat (harflar oldin). Nechta variant?", 26 * 26 * 100, ["26² · 10² = 67 600."], "medium")])

x04 = bilim("Mualliflik huquqi",
            "Mualliflik huquqi — asar (matn, musiqa, rasm, dastur, video) muallifining huquqi; asar yaratilgan paytdan himoyalanadi (©). Qonuniy foydalanish: "
            "muallif ruxsati yoki litsenziya bilan, iqtibos — manba ko‘rsatilib, ta’lim maqsadida cheklangan hajmda. Creative Commons (CC) — muallif "
            "erkin foydalanish shartlarini belgilaydi (BY — muallifni ko‘rsatish, NC — notijorat). Plagiat — boshqaning asarini o‘ziniki deb ko‘rsatish. "
            "Qaroqchilik — litsenziyasiz nusxa.",
            Q("Raqamli materialdan qonuniy foydalanish holati?", ["manbani ko‘rsatib, iqtibos sifatida ishlatish", "muallif ruxsatisiz tarqatish", "pullik kursni bepul joylash",
                                                                 "logotipni o‘zgartirib o‘ziniki qilish"], 0, "To‘g‘ri: iqtibos + manba."),
            ["Ruxsat/litsenziya yoki manbali iqtibos — qonuniy.", "Plagiat — o‘ziniki deb ko‘rsatish.", "CC — erkin foydalanish shartlari."],
            [SQ("Plagiat nima?", "boshqaning asarini o‘ziniki deb ko‘rsatish", ["manbani ko‘rsatish", "litsenziya sotib olish", "asar yaratish"], "Plagiarism."),
             SQ("© belgisi nimani bildiradi?", "mualliflik huquqi himoyalanganini", ["bepul foydalanishni", "tovar belgisini", "ochiq kodni"], "Copyright."),
             SQ("Creative Commons «BY» sharti?", "muallifni ko‘rsatish shart", ["faqat notijorat", "o‘zgartirish taqiqlangan", "pul to‘lash shart"], "Attribution.", "medium"),
             SQ("«NC» sharti nimani bildiradi?", "faqat notijorat maqsadda foydalanish", ["istalgan maqsadda", "muallifsiz", "o‘zgartirish shart"], "NonCommercial.", "medium"),
             SQ("Litsenziyasiz dastur nusxasini tarqatish?", "qaroqchilik (qonunbuzarlik)", ["qonuniy", "ochiq kod", "iqtibos"], "Piracy."),
             SQ("Mualliflik huquqi qachondan himoyalanadi?", "asar yaratilgan paytdan", ["ro‘yxatdan o‘tgandan 10 yil keyin", "muallif vafotidan keyin", "faqat sotilgandan keyin"], "Automatic.", "medium"),
             SQ("Taqdimotga Internetdan rasm qo‘yishda to‘g‘ri yo‘l?", "litsenziyasini tekshirib, manbani ko‘rsatish", ["istalganini manbasiz", "logotipini o‘chirib", "o‘ziniki deb yozish"], "Attribution."),
             SQ("Ochiq litsenziyali rasmlar qayerdan olinadi?", "CC litsenziyali banklardan (Wikimedia Commons, Unsplash)", ["istalgan saytdan", "pullik kurslardan nusxalab", "televizordan"],
                "Free images.", "medium"),
             SQ("Pullik onlayn kursni bepul tarqatish?", "mualliflik huquqi buzilishi", ["qonuniy", "iqtibos", "ochiq litsenziya"], "Violation."),
             SQ("Iqtibos keltirishda nima shart?", "manba va muallifni ko‘rsatish", ["matnni to‘liq ko‘chirish", "muallif nomini olib tashlash", "hech narsa"], "Citation."),
             SQ("Kompyuter dasturi mualliflik huquqi bilan himoyalanadimi?", "ha, himoyalanadi", ["yo‘q, himoyalanmaydi", "faqat o‘yinlar himoyalanadi", "faqat Windows himoyalanadi"], "Software.")])

x05 = bilim("Raqamli etika va bolalar xavfsizligi",
            "Raqamli etika (netiket): hurmatli muloqot, KATTA HARFLAR bilan yozmaslik (qichqiriq), boshqalarning shaxsiy ma’lumotini tarqatmaslik, kiberbullingga "
            "qarshi turish (haqoratni saqlab, kattalarga xabar berish, bloklash). Bolalar xavfsizligi: ota-ona nazorati (parental control), yosh chegarasi, "
            "begonalarga shaxsiy ma’lumot (manzil, maktab, rasm) bermaslik, ekran vaqti. Raqamli iz — Internetdagi har harakat saqlanib qoladi.",
            Q("Kiberbulling nima?", ["Internetda haqorat va ta’qib", "kompyuter virusi", "tez Internet", "parol turi"], 0, "To‘g‘ri: onlayn ta’qib."),
            ["Hurmat, shaxsiy ma’lumotni himoya qilish.", "Kiberbulling — saqlash, bloklash, xabar berish.", "Raqamli iz o‘chmaydi."],
            [SQ("Chatda hammasini KATTA HARFLAR bilan yozish nimani anglatadi?", "baqirish (odobsizlik)", ["hurmat", "rasmiylik", "tezlik"], "Netiquette."),
             SQ("Kiberbullingga duch kelinganda to‘g‘ri harakat?", "dalilni saqlab, bloklash va kattalarga xabar berish", ["javob qaytarib haqorat qilish", "e’tibor bermay davom etish", "parolni berish"],
                "Response."),
             SQ("Raqamli iz nima?", "Internetdagi harakatlarimizdan qolgan ma’lumotlar", ["barmoq izi", "virus", "fayl kengaytmasi"], "Digital footprint."),
             SQ("Ota-ona nazorati (parental control) nima uchun?", "bolalar uchun zararli kontentni cheklash", ["Internetni tezlashtirish", "virus yaratish", "parol o‘g‘irlash"], "Parental."),
             SQ("Notanish odam onlayn uy manzilingizni so‘rasa?", "bermaslik va kattalarga aytish", ["darhol berish", "rasm yuborish", "maktab nomini aytish"], "Safety."),
             SQ("Boshqa odamning rasmini ruxsatsiz joylash?", "noto‘g‘ri — shaxsiy hayotga tajovuz", ["to‘g‘ri", "farqi yo‘q", "majburiy"], "Privacy."),
             SQ("Netiket nima?", "Internetdagi odob-axloq qoidalari", ["tarmoq kabeli", "brauzer", "virus turi"], "Netiquette."),
             SQ("Ekran vaqtini cheklash nima uchun foydali?", "sog‘liq (ko‘z, uyqu) va o‘qish uchun", ["Internetni tezlashtirish uchun", "virusdan himoya uchun", "foydasi yo‘q"], "Screen time."),
             SQ("Ijtimoiy tarmoqda profilni yopiq qilish nima beradi?", "ma’lumotlaringizni faqat do‘stlar ko‘radi", ["hamma ko‘radi", "profil o‘chadi", "virus tozalanadi"], "Privacy settings."),
             SQ("Soxta yangilikni tarqatishdan oldin nima qilish kerak?", "manbani tekshirish", ["darhol ulashish", "sharhlarga ishonish", "rasmiga qarab ishonish"], "Fact check."),
             SQ("Ijtimoiy tarmoqlarning ko‘pchiligida ro‘yxatdan o‘tish uchun eng kichik yosh?", "13 yosh", ["5 yosh", "8 yosh", "21 yosh"], "Age limit.", "medium")])

ATT921 = {
    # 19126 (Attestatsiya 2022)
    "9.2.1.01": A("Attestatsiya, 2022", 0, SQ("Internet xizmatini taqdim etuvchi tashkilot qanday nomlanadi?", "Internet provayderi", ["Internet brauzeri", "hosting serveri", "domen registratori"],
                                              "Provayder — ulanish xizmati.", "easy")),
    # 615 (Attestatsiya 2022)
    "9.2.1.07": A("Attestatsiya, 2022", 0, SQ(".mil domeni bizga nima haqida xabar beradi?", "harbiy muassasa haqida", ["ta’lim muassasasi haqida", "tijorat tashkiloti haqida",
                                                                                                                        "davlat organi haqida"], "military.", "easy")),
    "9.2.1.02": A("Attestatsiyaga o‘xshash savol", 0, url_pieces({"A": "edu", "B": "://", "C": "https", "D": "/test.pdf", "E": ".uz"}, "CBAED")),
    # 149 (Attestatsiya 2022)
    "9.2.1.03": A("Attestatsiya, 2022", 0, SQ("Veb-brauzerdagi joriy sahifa manzilini tezkorlik bilan o‘zgartirish yoki tahrirlash qaysi tugmalar juftligi orqali amalga oshiriladi?", "Ctrl+L",
                                              ["Ctrl+J", "Ctrl+K", "Ctrl+H"], "L — Location (manzil satri).", "easy")),
    "9.2.1.04": A("Attestatsiyaga o‘xshash savol", 0, SQ("Qidiruv tizimida quyidagi so‘rovlardan qaysi biri eng kam sahifa topadi?", "Scratch & Python & AppInventor", ["Scratch | Python", "Scratch", "Scratch & Python"],
                                                         "& qo‘shilgan sari natija kamayadi.", "easy")),
    # 18314 (Attestatsiya 2026)
    "9.2.1.05": A("Attestatsiya, 2026", 0, O("So‘rovlar: Scratch & AppInventor — 480 000; Scratch & Python — 420 000; Scratch & (AppInventor | Python) — 670 000. Scratch & AppInventor & Python "
                                             "so‘roviga nechta sahifa topiladi?", 230000, ["S & (A | P) = (S & A) + (S & P) − (S & A & P).", "670 000 = 480 000 + 420 000 − x → x = 230 000."], "hard")),
    "9.2.1.06": A("Attestatsiyaga o‘xshash savol", 0, SQ("Bir hujjatni bir vaqtda bir necha o‘qituvchi tahrirlashi uchun qaysi xizmat qulay?", "Google Docs", ["Notepad", "Paint", "WinRAR"],
                                                         "Onlayn hamkorlik.", "easy")),
}
ATT922 = {
    # 499 (Attestatsiya 2026-04)
    "9.2.2.01": A("Attestatsiya, 2026-aprel", 0, SQ("Xakerlar lokal tarmoq DNS serverini buzib, foydalanuvchini haqiqiy veb-sayt ko‘rinishidagi soxta saytga yo‘naltirdi. Bu firibgarlik usuli qanday nomlanadi?",
                                                    "farming (pharming)", ["smishing (SMIShing)", "rutkit (rootkit)", "vishing"], "DNS orqali yo‘naltirish — pharming.", "medium")),
    # 19519 (Attestatsiya 2026-10)
    "9.2.2.02": A("Attestatsiya, 2026-oktabr", 0, SQ("Telefonga «siz pul yutib oldingiz» degan SMS keldi. So‘ngra qo‘ng‘iroq qilib, pulni olish uchun tasdiqlash kodini so‘rashdi. Bu qanday tahdid?",
                                                     "vishing", ["pharming", "smishing", "virus"], "Kod ovozli qo‘ng‘iroqda so‘ralgan — vishing.", "medium")),
    "9.2.2.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("Qaysi parol eng xavfsiz?", "R7#kq!2Lm9@x", ["12345678", "ali2008", "parol123"], "Uzun, turli belgili.", "easy")),
    # 505 (Attestatsiya 2026-04)
    "9.2.2.04": A("Attestatsiya, 2026-aprel", 0, SQ("Qaysi holatda raqamli materialdan qonuniy foydalanilgan hisoblanadi?", "manbani ko‘rsatib, iqtibos sifatida ishlatish",
                                                    ["muallif ruxsatisiz yuklab olish", "pullik kursni bepul tarqatish", "logotipni o‘zgartirib joylash"], "Iqtibos — manba bilan.", "easy")),
    "9.2.2.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("Onlayn o‘yinda notanish odam maktabingiz va uy manzilingizni so‘radi. To‘g‘ri harakat?", "ma’lumot bermaslik va kattalarga aytish",
                                                         ["manzilni aytish", "rasm yuborish", "telefon raqamini berish"], "Shaxsiy ma’lumot — maxfiy.", "easy")),
}

if __name__ == "__main__":
    yoz("9.2.1", [("9.2.1.01", [s01]), ("9.2.1.07", [s07]), ("9.2.1.02", [s02]), ("9.2.1.03", [s03]), ("9.2.1.04", [s04]), ("9.2.1.05", [s05]), ("9.2.1.06", [s06])], ATT921)
    yoz("9.2.2", [(f"9.2.2.0{i}", [t]) for i, t in enumerate([x01, x02, x03, x04, x05], 1)], ATT922)

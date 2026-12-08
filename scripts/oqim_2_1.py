"""2.1 «Kompyuter qurilmalari» dars oqimi: app/content/oqim/2.1.json.

Bo'lim asosan bilim savollari (08.12 tahlili: 26 savol — klaviatura/kiritish 8, xotira 5, klassifikatsiya 4, protsessor 3,
sistemali blok 2, arxitektura 2). 2.1.09 (parallel jarayonlar) — hisob turi, haqiqiy savol yo'q: «Attestatsiyaga o'xshash».
Ishga tushirish: .venv/Scripts/python scripts/oqim_2_1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

# ================= 2.1.01 — arxitektura =================
t01 = bilim("Fon Neyman arxitekturasi",
            "Fon Neyman tamoyillari: dastur va ma’lumotlar bitta xotirada ikkilik kodda saqlanadi, buyruqlar ketma-ket bajariladi. "
            "Asosiy qismlar: kiritish qurilmasi → xotira ↔ protsessor (arifmetik-mantiqiy qurilma — AMQ, hisoblaydi; boshqaruv "
            "qurilmasi — BQ, buyruqlarni boshqaradi) → chiqarish qurilmasi. AMQ + BQ = markaziy protsessor. Sxemada strelkalar "
            "yo‘nalishiga qarang: ma’lumot kiritishdan keladi, chiqarishga ketadi.",
            Q("AMQ va boshqaruv qurilmasi birgalikda nima deb ataladi?", ["markaziy protsessor", "operativ xotira", "shina", "kiritish qurilmasi"], 0,
              "To‘g‘ri: AMQ + BQ = markaziy protsessor."),
            ["Sxemada AMQ va BQ joylashgan blokni toping — bu protsessor.", "Unga strelka kirgan tashqi blok — kiritish, chiqqani — chiqarish.",
             "«Saqlash» so‘zi bor blok — xotira."],
            [SQ("Fon Neyman tamoyiliga ko‘ra dastur qayerda saqlanadi?", "ma’lumotlar bilan birga xotirada", ["faqat protsessorda", "printerda", "klaviaturada"],
                "Dastur saqlanuvchi tamoyil: dastur va ma’lumotlar — bitta xotirada."),
             SQ("Arifmetik va mantiqiy amallarni qaysi qurilma bajaradi?", "arifmetik-mantiqiy qurilma (AMQ)", ["boshqaruv qurilmasi", "operativ xotira", "monitor"],
                "Hisob — AMQ, boshqarish — BQ."),
             SQ("Buyruqlarni xotiradan olib, bajarilishini boshqaradigan qurilma qaysi?", "boshqaruv qurilmasi", ["arifmetik-mantiqiy qurilma", "qattiq disk", "skaner"],
                "BQ buyruqlar ketma-ketligini boshqaradi."),
             SQ("Fon Neyman arxitekturasida buyruqlar qanday bajariladi?", "ketma-ket, birin-ketin", ["hammasi bir vaqtda", "tasodifiy tartibda", "faqat foydalanuvchi buyrug‘i bilan"],
                "Ketma-ket bajarilish — Fon Neyman tamoyillaridan biri."),
             SQ("Kompyuter xotirasida ma’lumotlar qanday ko‘rinishda saqlanadi?", "ikkilik kodda", ["o‘nlik sonlarda", "rasm ko‘rinishida", "matn shaklida"],
                "Ikkilik kodlash tamoyili."),
             SQ("Sxemada ma’lumot qaysi qurilmadan protsessorga kirib keladi?", "kiritish qurilmasidan", ["chiqarish qurilmasidan", "printerdan", "monitordan"],
                "Kiritish → xotira/protsessor → chiqarish."),
             SQ("Fon Neyman arxitekturasi asosiy qismlari to‘g‘ri ko‘rsatilgan qatorni toping.", "kiritish, xotira, AMQ, boshqaruv, chiqarish qurilmalari",
                ["monitor, sichqoncha, printer, modem", "faqat protsessor va xotira", "klaviatura, skaner, kolonka"], "Besh asosiy qism.", "medium")])

# ================= 2.1.02 — sistemali blok =================
t02 = bilim("Sistemali blok ichidagi qurilmalar",
            "Sistemali blok ichida: ona (tizim) plata — hamma qurilmalarni tutashtiradi; protsessor; operativ xotira (RAM); qattiq disk "
            "(HDD/SSD) — tashqi xotira deb atalsa ham blok ichida; videokarta, tarmoq va tovush kartalari; ta’minot bloki (kuchlanish "
            "beradi). Blokdan tashqarida — periferiya: klaviatura, sichqoncha, monitor, printer, kolonkalar. Testda: «foydalanuvchi "
            "kiritadi / ko‘rsatadi / chop etadi» — tashqarida.",
            Q("Qattiq disk sistemali blokning ichidami?", ["ha, ichida", "yo‘q, tashqarida", "faqat noutbukda", "faqat serverda"], 0,
              "To‘g‘ri: «tashqi xotira» deb atalsa ham HDD blok ichida."),
            ["Har tavsifdagi kalit so‘zni toping: «tutashtiradi», «tok beradi», «saqlaydi», «ishlaydi» — ichida.",
             "«Kiritadi», «ko‘rsatadi», «chop etadi» — tashqarida (periferiya).", "Mos raqamlar to‘plamini tanlang."],
            [SQ("Kompyuterning barcha ichki qurilmalarini tutashtiruvchi asosiy plata qanday ataladi?", "ona (tizim) plata", ["videokarta", "tarmoq kartasi", "ta’minot bloki"],
                "Motherboard — ona plata."),
             SQ("Qurilmalarni zarur kuchlanishdagi tok bilan ta’minlovchi qism qaysi?", "ta’minot bloki", ["ona plata", "protsessor", "kesh-xotira"], "Power supply — ta’minot bloki."),
             SQ("Qaysi qurilma sistemali blok ichida joylashmaydi?", "monitor", ["videokarta", "operativ xotira", "qattiq disk"], "Monitor — chiqarish qurilmasi, tashqarida."),
             SQ("Qaysi qurilmalar sistemali blok ichida?", "protsessor, operativ xotira, videokarta", ["klaviatura, sichqoncha, monitor", "printer, skaner, kolonka",
                                                                                                  "monitor, protsessor, printer"], "Periferiya qurilmalari tashqarida.", "medium"),
             SQ("Videokartaning vazifasi nima?", "tasvirni qayta ishlab monitorga uzatish", ["ma’lumotni uzoq saqlash", "tok bilan ta’minlash", "matn kiritish"],
                "Video — tasvir."),
             SQ("Tarmoq kartasi nima uchun kerak?", "kompyuterni tarmoqqa ulash uchun", ["ovoz chiqarish uchun", "tasvir chizish uchun", "faylni chop etish uchun"],
                "Tarmoq — boshqa kompyuterlar bilan bog‘lanish."),
             SQ("Sistemali blok ichidagi qurilmalar to‘plamini toping: 1) ta’minot bloki 2) ona plata 3) klaviatura 4) qattiq disk 5) monitor",
                "1, 2, 4", ["1, 2, 3", "2, 4, 5", "1, 3, 4, 5"], "Klaviatura va monitor — tashqarida.", "medium")])

# ================= 2.1.03 — protsessor =================
t03 = bilim("Protsessor va uning xarakteristikalari",
            "Protsessor tezligini belgilaydigan asosiy ko‘rsatkichlar: takt chastotasi (GHz — sekundiga milliardlab takt), razryadi "
            "(bir taktda ishlanadigan bitlar: 32 yoki 64), yadrolar soni va kesh-xotira hajmi. Registr — protsessor ichidagi eng tez "
            "xotira, triggerlardan tuzilgan (trigger — 1 bitni saqlaydi). Windows da: «Kompyuter» belgisi ustida o‘ng tugma → «Свойства» "
            "(Svoystva) — protsessor, operativ xotira (OZU) va tizim turi (razryad) ko‘rinadi.",
            Q("Kompyuterning ishlash tezligi birinchi navbatda nimaga bog‘liq?", ["protsessor takt chastotasiga", "monitor o‘lchamiga", "klaviatura turiga", "sichqoncha rangiga"], 0,
              "To‘g‘ri: takt chastotasi — protsessor tezligi."),
            ["Tezlik — chastota (GHz), yadrolar, kesh.", "Registr — triggerlar; trigger — 1 bit.", "Windows: o‘ng tugma → Свойства."],
            [SQ("Protsessor takt chastotasi qaysi birlikda o‘lchanadi?", "GHz (gigagers)", ["Gbayt", "dpi", "bit/s"], "Chastota — Hz."),
             SQ("Registr nimadan tashkil topgan?", "triggerlardan", ["kondensatorlardan", "magnit disklardan", "lazer nurlaridan"], "Trigger — 1 bitli xotira elementi."),
             SQ("Protsessor ichidagi eng tez xotira qaysi?", "registrlar", ["qattiq disk", "flesh xotira", "DVD disk"], "Tezlik: registr > kesh > RAM > disk."),
             SQ("64 razryadli protsessor nimani bildiradi?", "bir taktda 64 bitli ma’lumotni qayta ishlaydi", ["64 ta yadrosi bor", "64 GHz chastotada ishlaydi", "64 Gbayt xotirasi bor"],
                "Razryad — bir martada ishlanadigan bitlar."),
             SQ("Kesh-xotira nima uchun kerak?", "protsessor va operativ xotira orasida tez almashish uchun", ["fayllarni uzoq saqlash uchun", "internetga ulanish uchun", "chop etish uchun"],
                "Kesh — tez bufer."),
             SQ("Windows da kompyuter konfiguratsiyasini ko‘rish tartibi qaysi?", "«Kompyuter» ustida o‘ng tugma → «Свойства»", ["chap tugma → «Параметры»",
                                                                                                                       "o‘ng tugma → «Удалить»", "Пуск → «Выключение»"],
                "Kontekst menyu — o‘ng tugma; xususiyatlar — Свойства.", "medium"),
             SQ("Ko‘p yadroli protsessorning afzalligi nimada?", "bir nechta vazifani parallel bajaradi", ["xotirasi kattaroq", "monitorni yorqinroq qiladi", "elektr talab qilmaydi"],
                "Har yadro alohida oqimni bajaradi.")])

# ================= 2.1.04 — xotira =================
t04 = bilim("Xotira turlari",
            "Ichki xotira: operativ (RAM, OZU) — ishlayotgan dastur va ma’lumotlar, tok o‘chsa o‘chadi; doimiy (ROM, PZU) — BIOS shu "
            "yerda, faqat o‘qiladi, o‘chmaydi; kesh — protsessor yonidagi tez xotira. Tashqi (uzoq muddatli): qattiq disk — HDD (magnit), "
            "SSD (flesh, tezroq va kam energiya), flesh-disk, optik disklar (CD 700 Mbayt, DVD 4,7 Gbayt). Fayllar tashqi xotirada "
            "saqlanadi. Formatlash: diskni tanlab o‘ng tugma → «Форматировать…» → «Файловая система» (NTFS/FAT32) → «Начать».",
            Q("Kompyuter o‘chganda qaysi xotiradagi ma’lumot yo‘qoladi?", ["operativ xotira (RAM)", "doimiy xotira (ROM)", "qattiq disk", "flesh-disk"], 0,
              "To‘g‘ri: RAM — energiyaga bog‘liq xotira."),
            ["«O‘chganda yo‘qoladi» — RAM; «faqat o‘qiladi, BIOS» — ROM.", "«Uzoq saqlash, fayllar» — tashqi xotira (HDD, SSD).", "SSD — tez, shovqinsiz, kam energiya."],
            [SQ("Doimiy xotira qurilmasida nima saqlanadi?", "BIOS", ["ochiq hujjatlar", "internet sahifalari", "o‘yin natijalari"], "ROM — o‘zgarmas dasturlar, BIOS."),
             SQ("Fayllar kompyuterning qayerida saqlanadi?", "qattiq diskda (vinchesterda)", ["operativ xotirada", "registrlarda", "protsessorda"], "Uzoq muddatli saqlash — disk."),
             SQ("SSD ning HDD dan afzalligi qaysi?", "tezroq ishlaydi va kam energiya sarflaydi", ["hajmi doim katta", "magnit diskdan iborat", "faqat o‘qish mumkin"],
                "SSD — harakatlanuvchi qismsiz flesh xotira."),
             SQ("Standart DVD disk hajmi qancha?", "4,7 Gbayt", ["700 Mbayt", "1,44 Mbayt", "25 Gbayt"], "CD — 700 Mbayt, DVD — 4,7 Gbayt, Blu-ray — 25 Gbayt."),
             SQ("To‘g‘ri mulohazani toping.", "vinchester — kompyuterning tashqi xotirasi", ["modem — kompyuterning asosiy qurilmasi", "RAM ma’lumotni o‘chganda ham saqlaydi",
                                                                                           "BIOS operativ xotirada saqlanadi"], "Vinchester (HDD) — tashqi xotira.", "medium"),
             SQ("Flesh-diskni formatlashda fayl tizimi qaysi bandda tanlanadi?", "«Файловая система»", ["«Размер кластера»", "«Метка тома»", "«Свойства»"],
                "NTFS/FAT32 — fayl tizimi.", "medium"),
             SQ("Operativ xotiraning boshqa nomi qaysi?", "RAM (OZU)", ["ROM (PZU)", "BIOS", "HDD"], "Random Access Memory — operativ xotira.")])

# ================= 2.1.05 — kiritish qurilmalari =================
t05 = bilim("Kiritish qurilmalari va klaviatura",
            "Kiritish qurilmalari axborotni kompyuterga kiritadi: klaviatura, sichqoncha, skaner (tasvirni raqamli kodga o‘giradi), "
            "digitayzer (grafik planshet), mikrofon, veb-kamera, joystik. Klaviatura tugmalari: Shift — bosh harf yoki raqam ustidagi "
            "belgi; Caps Lock — faqat bosh harflar; Backspace — kursordan chapdagi belgini o‘chiradi; Delete — o‘ngdagini; Enter — "
            "buyruqni tasdiqlaydi. Klaviaturalar ulanishiga ko‘ra simli va simsiz.",
            Q("Kursordan chapdagi belgini qaysi tugma o‘chiradi?", ["Backspace", "Delete", "Enter", "Shift"], 0, "To‘g‘ri: Backspace — orqaga (chapga)."),
            ["Qurilma axborotni kompyuterga kiritsa — kiritish, chiqarsa — chiqarish.", "Backspace — chap, Delete — o‘ng.", "Shift — bitta bosh harf, Caps Lock — doimiy bosh harf."],
            [SQ("Tasvirni kompyuter xotirasiga raqamli kodlab kirituvchi qurilmalar qaysi?", "skaner, digitayzer", ["grafyasagich, printer", "monitor, proyektor", "kolonka, quloqchin"],
                "Printer va grafyasagich — chiqarish qurilmalari."),
             SQ("Kursordan o‘ngdagi belgini qaysi tugma o‘chiradi?", "Delete", ["Backspace", "Tab", "Esc"], "Delete — o‘ng tomon."),
             SQ("Faqat bosh harflarni yozish rejimini qaysi tugma yoqadi?", "Caps Lock", ["Shift", "Num Lock", "Alt"], "Caps Lock — doimiy, Shift — bosib turilganda."),
             SQ("Klaviaturalar kompyuterga ulanishiga ko‘ra qanday turlarga bo‘linadi?", "simli va simsiz", ["katta va kichik", "rangli va oq-qora", "ichki va tashqi"],
                "Ulanish usuli — sim yoki simsiz (Bluetooth, radio)."),
             SQ("Qaysi biri kiritish qurilmasi emas?", "printer", ["skaner", "mikrofon", "veb-kamera"], "Printer — chiqarish qurilmasi."),
             SQ("Enter tugmasining vazifasi qaysi?", "buyruq yoki amalni tasdiqlash", ["belgini o‘chirish", "bosh harf yozish", "dasturni yopish"], "Enter — tasdiqlash, yangi qator."),
             SQ("Tugmalar va vazifalarni moslang: 1) Shift 2) Backspace 3) Enter 4) Delete; a) chapdagi belgini o‘chirish b) tasdiqlash c) o‘ngdagi belgini o‘chirish "
                "e) bosh harf yoki raqam ustidagi belgi", "1-e, 2-a, 3-b, 4-c", ["1-a, 2-e, 3-b, 4-c", "1-e, 2-c, 3-b, 4-a", "1-b, 2-a, 3-e, 4-c"],
                "Backspace — chap, Delete — o‘ng.", "medium")])

# ================= 2.1.06 — chiqarish =================
t06 = bilim("Chiqarish qurilmalari",
            "Chiqarish qurilmalari natijani foydalanuvchiga beradi: monitor (tasvir), printer (qog‘ozga chop etadi: matritsali, "
            "purkagichli — siyohli, lazerli), plotter (grafyasagich — katta chizmalar), proyektor, kolonka va quloqchin (tovush). "
            "Printer sifati dpi bilan, tezligi sahifa/daqiqa bilan o‘lchanadi. Testda: «chop etadi», «ko‘rsatadi», «eshittiradi» — chiqarish.",
            Q("Plotter qanday qurilma?", ["katta chizmalarni chiqaruvchi qurilma", "tasvir kirituvchi qurilma", "xotira qurilmasi", "tarmoq qurilmasi"], 0,
              "To‘g‘ri: plotter (grafyasagich) — chiqarish."),
            ["Axborot kompyuterdan foydalanuvchiga ketadimi — chiqarish.", "Printer turlari: matritsali, purkagichli, lazerli.", "Sifat — dpi, tezlik — sahifa/daqiqa."],
            [SQ("Printer qanday qurilma?", "chop etish (chiqarish) qurilmasi", ["kiritish qurilmasi", "xotira qurilmasi", "hisoblash qurilmasi"], "Printer — axborotni qog‘ozga chiqaradi."),
             SQ("Qaysi qurilma faqat chiqarish qurilmasi?", "proyektor", ["skaner", "klaviatura", "mikrofon"], "Proyektor tasvirni ekranga chiqaradi."),
             SQ("Lazerli printer qaysi xususiyati bilan ajralib turadi?", "tez va sifatli chop etadi, kukun (toner) ishlatadi", ["siyoh tomchilarini purkaydi", "ignalar bilan uradi", "faqat chizma chizadi"],
                "Purkagichli — siyoh, matritsali — igna, lazerli — toner."),
             SQ("Printer chop etish sifati qaysi birlikda o‘lchanadi?", "dpi — dyuymdagi nuqtalar", ["GHz — gigagers", "Mbayt — megabayt", "Vatt — quvvat"], "dpi — dyuymdagi nuqtalar."),
             SQ("Tovush chiqaruvchi qurilmalar qaysi qatorda?", "kolonka, quloqchin", ["mikrofon, skaner", "klaviatura, sichqoncha", "veb-kamera, joystik"], "Mikrofon — kiritish."),
             SQ("Monitor qanday qurilma?", "tasvirni ko‘rsatuvchi chiqarish qurilmasi", ["kiritish qurilmasi", "tashqi xotira", "tarmoq qurilmasi"], "Monitor — vizual chiqarish."),
             SQ("Sensorli ekran qanday qurilma?", "ham kiritish, ham chiqarish qurilmasi", ["faqat kiritish", "faqat chiqarish", "xotira qurilmasi"],
                "Teginish — kiritish, tasvir — chiqarish.", "medium")])

# ================= 2.1.07 — portlar =================
t07 = bilim("Portlar va interfeyslar",
            "Port — tashqi qurilma ulanadigan uya. USB — universal (flesh-disk, sichqoncha, printer); tezligi versiyaga bog‘liq: USB 2.0 — "
            "480 Mbit/s, USB 3.0 — 5 Gbit/s. HDMI — tasvir va tovush (monitor, televizor), VGA — eski analog video, RJ-45 — tarmoq "
            "(Ethernet) kabeli, 3,5 mm audio uya — kolonka va mikrofon. Flesh-diskka nusxalash tezligini ko‘pincha port tezligi cheklaydi "
            "(fayl nomi yoki kengaytmasi emas).",
            Q("Monitorga tasvir va tovushni birga uzatadigan port qaysi?", ["HDMI", "RJ-45", "PS/2", "VGA"], 0, "To‘g‘ri: HDMI — raqamli video + audio."),
            ["Qurilma turiga qarang: tasvir — HDMI/VGA, tarmoq — RJ-45, universal — USB.", "Tezlik so‘ralsa — port (USB versiyasi) tezligi.",
             "Fayl nomi, papka nomi tezlikka ta’sir qilmaydi."],
            [SQ("Flesh-diskka ma’lumot ko‘chirish tezligini cheklovchi asosiy omil qaysi?", "kompyuter USB portining tezligi", ["fayl kengaytmasi", "fayl nomining uzunligi", "papka nomi"],
                "Flesh xotira tez, lekin port tezligidan oshib ketolmaydi.", "medium"),
             SQ("Tarmoq kabeli (Ethernet) qaysi portga ulanadi?", "RJ-45", ["HDMI", "VGA", "3,5 mm audio"], "RJ-45 — tarmoq uyasi."),
             SQ("Qaysi port universal hisoblanadi (flesh-disk, printer, sichqoncha)?", "USB porti", ["VGA porti", "RJ-45 porti", "HDMI porti"], "Universal Serial Bus."),
             SQ("USB 3.0 ning USB 2.0 dan asosiy farqi nima?", "ma’lumot uzatish tezligi ancha yuqori", ["faqat sichqoncha ulanadi", "tasvir uzatadi", "simsiz ishlaydi"],
                "USB 2.0 — 480 Mbit/s, USB 3.0 — 5 Gbit/s."),
             SQ("VGA porti nima uchun ishlatiladi?", "monitorga analog video signal uzatish", ["tarmoqqa ulanish", "tovush yozish", "flesh-disk ulash"], "VGA — eski video interfeys."),
             SQ("Kolonka yoki quloqchin qaysi uyaga ulanadi?", "3,5 mm audio uyaga", ["RJ-45 ga", "VGA ga", "HDMI ga"], "Audio uya — tovush."),
             SQ("Simsiz qurilmalarni yaqin masofada ulovchi interfeys qaysi?", "Bluetooth", ["VGA", "RJ-45", "PS/2"], "Bluetooth — qisqa masofali radio aloqa.")])

# ================= 2.1.08 — tavsifdan aniqlash =================
t08 = bilim("Qurilmani tavsifidan aniqlash",
            "Tavsifdagi kalit so‘z qurilmani ko‘rsatadi: «uzoq muddat saqlaydi, o‘chganda ham saqlanadi» — qattiq disk; «hamma "
            "qurilmalarni bog‘laydi» — ona plata; «tasvirni qayta ishlab monitorga uzatadi» — videokarta; «elektr bilan ta’minlaydi» — "
            "ta’minot bloki; «hisoblaydi, buyruqlarni bajaradi» — protsessor; «vaqtincha, o‘chganda yo‘qoladi» — operativ xotira; "
            "«matn kiritadi» — klaviatura; «ko‘rsatadi» — monitor.",
            Q("«Ma’lumotni vaqtincha saqlaydi, kompyuter o‘chganda yo‘qoladi» — bu qaysi qurilma?", ["operativ xotira", "qattiq disk", "ona plata", "ta’minot bloki"], 0,
              "To‘g‘ri: RAM — vaqtinchalik xotira."),
            ["Har tavsifdagi fe’lni ajrating (saqlaydi, bog‘laydi, ko‘rsatadi).", "Fe’lni qurilmaga moslang.", "Ichki/tashqi so‘ralsa — periferiyani chiqarib tashlang."],
            [SQ("«Kompyuterning barcha asosiy qurilmalarini o‘zaro bog‘laydi» — bu nima?", "ona plata", ["videokarta", "qattiq disk", "monitor"], "Bog‘laydi — ona plata."),
             SQ("«Tasvirlarni qayta ishlaydi va monitorga uzatadi» — bu nima?", "videokarta", ["tovush kartasi", "ta’minot bloki", "protsessor"], "Tasvir — videokarta."),
             SQ("«Ma’lumotni uzoq muddat saqlaydi, o‘chganda ham yo‘qolmaydi» — bu nima?", "qattiq disk", ["operativ xotira", "kesh-xotira", "registr"], "Uzoq muddat — disk."),
             SQ("«Qurilmalarni elektr energiyasi bilan ta’minlaydi va kuchlanishni moslashtiradi» — bu nima?", "ta’minot bloki", ["ona plata", "kuchaytirgich", "modem"],
                "Elektr — ta’minot bloki."),
             SQ("«Buyruqlarni bajaradi va hisoblaydi» — bu nima?", "protsessor", ["operativ xotira", "monitor", "ona plata"], "Hisoblaydi — protsessor."),
             SQ("«Raqamli signalni telefon liniyasi uchun analog signalga va aksincha o‘giradi» — bu nima?", "modem", ["router", "skaner", "printer"],
                "Modulyator-demodulyator.", "medium"),
             SQ("Tavsiflardan qaysilari sistemali blok ichidagi qurilmalar: 1) uzoq saqlaydi 2) qurilmalarni bog‘laydi 3) matn kiritadi 4) tasvirni ishlaydi 5) natijani ko‘rsatadi 6) tok beradi",
                "1, 2, 4, 6", ["1, 2, 3, 5", "2, 3, 4, 6", "1, 3, 5, 6"], "Klaviatura (3) va monitor (5) — tashqarida.", "medium")])

# ================= 2.1.09 — parallel jarayonlar =================


def finish(procs):
    """procs: {nom: (vaqt, [oldingilar])} → eng erta tugash vaqtlari."""
    done = {}

    def f(p):
        if p not in done:
            t, deps = procs[p]
            done[p] = t + max((f(d) for d in deps), default=0)
        return done[p]
    for p in procs:
        f(p)
    return done


def ptable(procs):
    return "; ".join(f"{p} — {t} ms" + (f" ({', '.join(d)} tugagach)" if d else " (mustaqil)") for p, (t, d) in procs.items())


def q_par(procs, d="medium"):
    fin = finish(procs)
    tot = max(fin.values())
    return O(f"Jarayonlar parallel bajarilishi mumkin: {ptable(procs)}. Hammasi tugashi uchun eng kam qancha vaqt (ms) kerak?", tot,
             ["Har jarayonning eng erta tugash vaqti = o‘z vaqti + oldingilarning eng kechi tugashi.",
              ", ".join(f"{p}: {v}" for p, v in fin.items()) + ".", f"Eng kattasi — {tot} ms."], d)


def q_seq(procs):
    tot = sum(t for t, _ in procs.values())
    return O(f"Jarayonlar faqat bittadan (ketma-ket) bajariladi: {ptable(procs)}. Hammasi necha ms da tugaydi?", tot,
             ["Ketma-ket bajarishda vaqtlar qo‘shiladi.", " + ".join(str(t) for t, _ in procs.values()) + f" = {tot}."], "easy")


P1 = {"A": (4, []), "B": (3, []), "C": (2, ["A"]), "D": (5, ["B", "C"])}
P2 = {"A": (3, []), "B": (6, []), "C": (4, ["A"]), "D": (2, ["A", "B"]), "E": (3, ["C", "D"])}
P3 = {"A": (5, []), "B": (2, ["A"]), "C": (7, ["A"]), "D": (1, ["B"]), "E": (4, ["C", "D"])}
P4 = {"A": (2, []), "B": (8, []), "C": (3, ["A"]), "D": (4, ["C"]), "E": (1, ["B", "D"])}
P5 = {"A": (6, []), "B": (1, ["A"]), "C": (2, ["A"]), "D": (3, ["B"]), "E": (5, ["C"]), "F": (2, ["D", "E"])}

t09 = tur("Parallel jarayonlar: eng kam vaqt", "hisob", [
    T("Eng uzun zanjir",
      "Jarayonlar parallel bajarilsa, umumiy vaqt — eng uzun bog‘liqlik zanjirining vaqti. Har jarayon uchun eng erta tugash "
      "vaqtini topamiz: mustaqil jarayon — o‘z vaqtida tugaydi; bog‘liq jarayon — oldingilarning eng kechi tugashi + o‘z vaqti. "
      "Javob — tugash vaqtlarining eng kattasi. Ketma-ket (bitta protsessor) bo‘lsa — hamma vaqtlar yig‘indisi. Testda tez yo‘l: "
      "jadvalga «tugash» ustunini qo‘shib, yuqoridan pastga to‘ldiring."),
    TB("Misol", ["Jarayon", "Vaqt", "Kutadi", "Tugaydi"], [["A", "4", "—", "4"], ["B", "3", "—", "3"], ["C", "2", "A", "6"], ["D", "5", "B, C", "11"]]),
    Q("A — 3 ms (mustaqil), B — 2 ms (A tugagach). Eng kam umumiy vaqt?", ["5", "3", "2", "6"], 0, "To‘g‘ri: B faqat 3-ms dan boshlanadi: 3 + 2 = 5."),
], [M("Tugash ustuni", ["Mustaqil jarayonlar: tugash = vaqt.", "Bog‘liq: max(oldingilar tugashi) + vaqt.", "Javob — eng katta tugash vaqti."])],
    [q_par(P1, "easy"), q_par(P2), q_par(P3), q_par(P4), q_par(P5, "hard"), q_seq(P1),
     O("Jarayonlar: A — 4 ms, B — 6 ms (ikkalasi mustaqil), C — 3 ms (A va B tugagach). A ning vaqti 2 ms ga oshsa, umumiy eng kam vaqt o‘zgaradimi? "
       "Yangi umumiy vaqtni yozing (ms).", 9, ["Oldin: max(4, 6) + 3 = 9.", "Keyin: max(6, 6) + 3 = 9 — o‘zgarmaydi.", "Javob: 9."], "hard")])

# ================= 2.1.10 — avlodlar va turlar =================
t10 = bilim("Kompyuter avlodlari va turlari",
            "Avlodlar element bazasi bo‘yicha: I — elektron lampalar (1940–50-yillar), II — tranzistorlar, III — integral sxemalar, "
            "IV — katta integral sxemalar va mikroprotsessor (shaxsiy kompyuterlar). Klassifikatsiya (kattadan kichikka): super kompyuter, "
            "katta kompyuter (meynfreym), mini kompyuter, shaxsiy kompyuter (PC), portativ kompyuterlar — noutbuk (Notebook), "
            "netbuk (Netbook), planshet. Testda: eng to‘liq va to‘g‘ri tartiblangan qatorni tanlang.",
            Q("Ikkinchi avlod kompyuterlari qaysi elementlarda qurilgan?", ["tranzistorlar", "elektron lampalar", "integral sxemalar", "mikroprotsessorlar"], 0,
              "To‘g‘ri: I — lampa, II — tranzistor, III — IS, IV — KIS."),
            ["Avlod — element bazasi: lampa → tranzistor → IS → KIS/mikroprotsessor.", "Klassifikatsiya — kattadan kichikka, to‘liq ro‘yxat.", "Qisqartirilgan yoki aralash tartibli qatorlar — noto‘g‘ri."],
            [SQ("Birinchi avlod kompyuterlarining element bazasi qaysi?", "elektron lampalar", ["tranzistorlar", "integral sxemalar", "mikroprotsessorlar"], "I avlod — lampalar."),
             SQ("Shaxsiy kompyuterlar qaysi avlodda paydo bo‘ldi?", "to‘rtinchi (mikroprotsessorlar)", ["birinchi", "ikkinchi", "uchinchi"], "Mikroprotsessor — IV avlod."),
             SQ("Eng katta hisoblash quvvatiga ega kompyuter turi qaysi?", "super kompyuter", ["mini kompyuter", "netbuk", "planshet"], "Super kompyuter — eng tez."),
             SQ("Uchinchi avlod kompyuterlari qaysi elementlarda qurilgan?", "integral sxemalar", ["elektron lampalar", "tranzistorlar", "rele"], "III — integral sxemalar."),
             SQ("Qaysi biri portativ kompyuter?", "noutbuk", ["meynfreym", "super kompyuter", "server shkafi"], "Portativ — ko‘tarib yuriladigan."),
             SQ("Kompyuterlar klassifikatsiyasi to‘g‘ri ko‘rsatilgan qatorni belgilang.",
                "super, katta, mini, shaxsiy kompyuter, portativ: Notebook, Netbook", ["Notebook, super, katta, mini kompyuter", "super, katta, mini kompyuter",
                                                                                     "mini, super, Netbook, katta kompyuter"], "To‘liq va kattadan kichikka tartib.", "medium"),
             SQ("Meynfreym nima?", "katta kompyuter — ko‘p foydalanuvchiga xizmat qiladi", ["cho‘ntak kompyuteri", "o‘yin pristavkasi", "monitor turi"],
                "Mainframe — katta kompyuter (banklar, korxonalar).")])


# ================= qo'shimcha savollar (dars testi, takrorlash va mavzu testi uchun zaxira) =================
t01["savollar"] += [
    SQ("Fon Neyman tamoyillari qaysi olim nomi bilan bog‘liq?", "Jon fon Neyman", ["Klod Shennon", "Charlz Bebbij", "Alan Tyuring"], "1945-yil, Jon fon Neyman."),
    SQ("Protsessor va xotira orasida ma’lumot qaysi yo‘l orqali almashadi?", "shina (magistral) orqali", ["printer orqali", "monitor orqali", "skaner orqali"],
       "Shina — qurilmalarni bog‘lovchi umumiy yo‘l."),
    SQ("Fon Neyman sxemasida natija qaysi qurilmaga yo‘naltiriladi?", "chiqarish qurilmasiga", ["kiritish qurilmasiga", "ta’minot blokiga", "klaviaturaga"],
       "Natija foydalanuvchiga — chiqarish orqali."),
    SQ("Qaysi qurilma Fon Neyman sxemasidagi «xotira» blokiga mos?", "operativ xotira", ["monitor", "sichqoncha", "kolonka"], "Dastur va ma’lumotlar — xotirada.")]
t02["savollar"] += [
    SQ("Tovush kartasi qayerda joylashadi?", "sistemali blok ichida (ona platada)", ["monitor ichida", "klaviatura ichida", "printer ichida"], "Kengaytirish kartalari — ona platada."),
    SQ("Operativ xotira modullari qayerga o‘rnatiladi?", "ona plataga", ["ta’minot blokiga", "monitorga", "qattiq diskka"], "RAM slotlari ona platada."),
    SQ("Qaysi qurilma periferiya qurilmasi hisoblanadi?", "sichqoncha", ["ona plata", "protsessor", "ta’minot bloki"], "Periferiya — blokdan tashqaridagi qurilmalar."),
    SQ("Protsessor qaysi qismga o‘rnatiladi?", "ona plataga (sokketga)", ["videokartaga", "qattiq diskka", "ta’minot blokiga"], "Sokket — protsessor uyasi.")]
t03["savollar"] += [
    SQ("Trigger nechta bit axborotni saqlaydi?", "bitta bitni", ["bir baytni", "bir Kbaytni", "hech nimani"], "Trigger — ikki holatli element.", "medium"),
    SQ("Kompyuter razryadini (32/64 bit) Windows da qaysi bandda ko‘rish mumkin?", "«Тип системы»", ["«Процессор»", "«Имя компьютера»", "«Диспетчер задач»"],
       "Tizim turi — razryad.", "medium"),
    SQ("Qaysi protsessor tezroq ishlaydi (boshqa ko‘rsatkichlar teng)?", "takt chastotasi 3,6 GHz bo‘lgani", ["takt chastotasi 2,4 GHz bo‘lgani", "1,8 GHz bo‘lgani",
                                                                                                         "800 MHz bo‘lgani"], "Chastota katta — tezroq."),
    SQ("Protsessorning ikki asosiy qismi qaysi?", "arifmetik-mantiqiy qurilma va boshqaruv qurilmasi", ["monitor va klaviatura", "RAM va ROM", "kesh va disk"],
       "AMQ + BQ = protsessor.")]
t04["savollar"] += [
    SQ("Tezligi bo‘yicha xotiralar to‘g‘ri tartiblangan qatorni toping (tezdan sekinga).", "registr, kesh, operativ xotira, qattiq disk",
       ["qattiq disk, kesh, registr, operativ xotira", "operativ xotira, registr, qattiq disk, kesh", "kesh, qattiq disk, registr, operativ xotira"],
       "Protsessorga yaqin — tezroq.", "medium"),
    SQ("CD diskning standart hajmi qancha?", "700 Mbayt", ["4,7 Gbayt", "25 Gbayt", "1,44 Mbayt"], "CD — 700 Mbayt."),
    SQ("BIOS qaysi xotirada saqlanadi?", "doimiy xotirada (ROM)", ["operativ xotirada", "kesh-xotirada", "registrda"], "BIOS — o‘chganda ham saqlanishi kerak."),
    SQ("Flesh-disk qaysi xotira turiga kiradi?", "tashqi xotira", ["ichki operativ xotira", "registr", "kesh-xotira"], "Olinadigan uzoq muddatli xotira.")]
t05["savollar"] += [
    SQ("Ekrandagi kursorni boshqaruvchi kiritish qurilmasi qaysi?", "sichqoncha", ["printer", "kolonka", "proyektor"], "Manipulyator — sichqoncha."),
    SQ("O‘yinlarda ishlatiladigan kiritish qurilmasi qaysi?", "joystik", ["plotter", "monitor", "printer"], "Joystik — boshqarish dastagi."),
    SQ("Tab tugmasi matnda nima qiladi?", "kursorni tabulyatsiya pozitsiyasiga suradi", ["belgini o‘chiradi", "bosh harf yozadi", "dasturni yopadi"], "Tab — xatboshi/ustun."),
    SQ("Esc tugmasining vazifasi qaysi?", "amalni bekor qilish", ["tasdiqlash", "o‘chirish", "saqlash"], "Escape — chiqish, bekor qilish.")]
t06["savollar"] += [
    SQ("Siyoh tomchilarini purkab chop etuvchi printer qaysi?", "purkagichli (siyohli) printer", ["lazerli printer", "matritsali printer", "plotter"], "Inkjet — purkagichli."),
    SQ("Matritsali printer qanday chop etadi?", "ignalar lenta orqali qog‘ozga uriladi", ["siyoh purkaydi", "lazer nuri va toner bilan", "termo qog‘ozni qizdiradi"],
       "Matritsa — ignalar to‘plami."),
    SQ("Qaysi qurilma ham chiqarish qurilmasi?", "quloqchin", ["mikrofon", "skaner", "klaviatura"], "Quloqchin tovush chiqaradi."),
    SQ("Printer tezligi qanday o‘lchanadi?", "sahifa/daqiqa", ["dpi", "GHz", "Mbayt"], "Tezlik — vaqt birligida sahifalar.")]
t07["savollar"] += [
    SQ("PS/2 porti nima uchun ishlatilgan?", "klaviatura va sichqoncha ulash uchun", ["monitor ulash uchun", "tarmoqqa ulanish uchun", "printer ulash uchun"],
       "PS/2 — eski klaviatura/sichqoncha porti.", "medium"),
    SQ("Wi-Fi qanday ulanish?", "simsiz tarmoq ulanishi", ["simli video ulanish", "audio kabel", "USB kabel"], "Wi-Fi — simsiz lokal tarmoq."),
    SQ("Tasvirni raqamli shaklda uzatadigan zamonaviy portlar qaysilar?", "HDMI va DisplayPort", ["VGA va PS/2", "RJ-45 va RJ-11", "3,5 mm va COM"],
       "VGA — analog, HDMI/DP — raqamli.", "medium"),
    SQ("Telefon liniyasi (modem) qaysi uyaga ulanadi?", "RJ-11", ["RJ-45", "HDMI", "USB"], "RJ-11 — telefon, RJ-45 — tarmoq.", "medium")]
t08["savollar"] += [
    SQ("«Tovushni qayta ishlab kolonkaga uzatadi» — bu nima?", "tovush kartasi", ["videokarta", "tarmoq kartasi", "ta’minot bloki"], "Tovush — tovush kartasi."),
    SQ("«Kompyuterni lokal tarmoqqa ulaydi» — bu nima?", "tarmoq kartasi", ["tovush kartasi", "videokarta", "ona plata"], "Tarmoq — tarmoq kartasi."),
    SQ("«Qog‘ozdagi tasvirni raqamli shaklga o‘tkazadi» — bu nima?", "skaner", ["printer", "plotter", "proyektor"], "Kiritish — skaner."),
    SQ("«Protsessor yonida joylashgan, tez-tez kerak bo‘ladigan ma’lumotlar uchun juda tez xotira» — bu nima?", "kesh-xotira", ["qattiq disk", "flesh-disk", "DVD"],
       "Kesh — tez bufer.", "medium")]
t09["savollar"] += [
    q_par({"A": (2, []), "B": (2, ["A"]), "C": (2, ["B"]), "D": (7, [])}, "easy"),
    q_par({"A": (4, []), "B": (1, []), "C": (3, ["A", "B"]), "D": (6, ["B"]), "E": (2, ["C"])}),
    q_par({"A": (1, []), "B": (5, ["A"]), "C": (2, ["A"]), "D": (2, ["C"]), "E": (2, ["D"]), "F": (1, ["B", "E"])}, "hard"),
    q_seq({"A": (3, []), "B": (4, ["A"]), "C": (5, [])})]
t10["savollar"] += [
    SQ("Mikroprotsessor qaysi avlod kompyuterlarining asosi?", "to‘rtinchi avlod", ["birinchi avlod", "ikkinchi avlod", "uchinchi avlod"], "Mikroprotsessor — IV avlod."),
    SQ("Netbuk noutbukdan nimasi bilan farq qiladi?", "kichikroq va kuchsizroq, asosan internet uchun", ["kattaroq va kuchliroq", "stol ustida qo‘zg‘almaydi", "monitorsiz ishlaydi"],
       "Netbook — internet uchun kichik noutbuk."),
    SQ("Ob-havoni prognoz qilish kabi ulkan hisoblashlar uchun qaysi kompyuter ishlatiladi?", "super kompyuter", ["netbuk", "planshet", "mini kompyuter"], "Eng kuchli — super kompyuter."),
    SQ("Birinchi elektron kompyuterlardan biri qaysi?", "ENIAC", ["iPhone", "Pentium", "Windows"], "ENIAC — 1946-yil, lampali.", "medium")]

# ================= dars boshidagi attestatsiya savollari =================
ATT = {
    # 17963/19297 (Attestatsiya 2024-aprel) — rasmsiz shakli
    "2.1.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Fon Neyman arxitekturasi sxemasida arifmetik-mantiqiy qurilma va boshqaruv qurilmasi joylashgan blok qanday ataladi?",
                                                       "markaziy protsessor", ["operativ xotira", "kiritish qurilmasi", "chiqarish qurilmasi"], "AMQ + BQ = markaziy protsessor.", "medium")),
    # 19535 (Attestatsiya 2026-10)
    "2.1.02": A("Attestatsiya, 2026-oktabr", 0, SQ(
        "Quyidagilardan qaysilari kompyuterning tizimli bloki ichida joylashgan asosiy qurilmalar? 1) Tizim qismlarini zarur kuchlanishdagi tok bilan ta’minlovchi manba "
        "2) Barcha ichki elementlar va kengaytirish kartalarini tutashtiruvchi asosiy bosma plata 3) Buyruq va matnni kirituvchi tashqi qurilma 4) Dastur va ma’lumotlarni "
        "magnit diskda uzoq saqlovchi tashqi xotira qurilmasi 5) Natijalarni vizual ko‘rsatuvchi qurilma", "1, 2, 4", ["1, 2, 3", "2, 4, 5", "1, 3, 4, 5"],
        "1 — ta’minot bloki, 2 — ona plata, 4 — qattiq disk (blok ichida); 3 — klaviatura, 5 — monitor tashqarida.", "medium")),
    # 17903 (Attestatsiya 2024-05)
    "2.1.03": A("Attestatsiya, 2024-may", 0, SQ(
        "Windows da Ish stolida kompyuter konfiguratsiyasini ko‘rish: «Мой компьютер» ustida sichqonchaning ① tugmasi bosiladi → kontekst menyudan ② tanlanadi → ③ bandida "
        "protsessor nomi, turi va tezligi; «Установленная память (ОЗУ)» bandida ④ hajmi; ⑤ bandida kompyuter razryadi. Tushirib qoldirilgan so‘zlarni toping.",
        "o‘ng, «Свойства», «Процессор», tezkor xotira, «Тип системы»", ["o‘ng, «Параметры», «Процессор», kesh-xotira, «Характеристики»",
                                                                       "chap, «Свойства», «Имя устройства», tashqi xotira, «Характеристики»",
                                                                       "chap, «Параметры», «Процессор», doimiy xotira, «Тип системы»"],
        "Kontekst menyu — o‘ng tugma; OZU — tezkor (operativ) xotira; razryad — «Тип системы».", "medium")),
    # 18292 (Attestatsiya 2026)
    "2.1.04": A("Attestatsiya, 2026", 0, SQ(
        "Windows da flesh xotirani odatiy tezlikda formatlash: flesh xotira tanlanib, sichqonchaning ① tugmasi bosiladi → kontekst menyudan ② tanlanadi → ③ bandidan NTFS yoki "
        "FAT32 tanlanadi → «Быстрое (очистка оглавления)» ④ va ⑤ tugmasi bosiladi → «OK». Tushirib qoldirilgan so‘zlarni toping.",
        "o‘ng, «Форматировать…», «Файловая система», tanlanmaydi, «Начать»", ["chap, «Форматировать…», «Размер кластера», tanlanmaydi, «Начать»",
                                                                            "chap, «Форматировать и очистить…», «Размер кластера», tanlanadi, «Далее»",
                                                                            "o‘ng, «Форматировать и очистить…», «Файловая система», tanlanadi, «OK»"],
        "Odatiy (to‘liq) formatlashda «Быстрое» belgilanmaydi; boshlash — «Начать».", "hard")),
    # 17966 (Attestatsiya 2024-04)
    "2.1.05": A("Attestatsiya, 2024-aprel", 0, SQ(
        "Klaviatura tugmalarini vazifasi bilan moslang: 1) Shift 2) Back Space 3) Enter 4) Delete; a) kursordan chapdagi belgini o‘chirish b) buyruq yoki amalni tasdiqlash "
        "c) kursordan o‘ngdagi belgini o‘chirish d) faqat bosh harflarni yozish e) bosh harf yoki sonlar bilan birga kelgan belgilarni tanlash",
        "1-e, 2-a, 3-b, 4-c", ["1-e, 2-c, 3-a, 4-b", "1-d, 2-b, 3-a, 4-c", "1-d, 2-c, 3-e, 4-a"], "Shift — e (d — Caps Lock); Backspace — chap, Delete — o‘ng.", "medium")),
    # 19179 (Attestatsiya 2022)
    "2.1.06": A("Attestatsiya, 2022", 0, SQ("Printer nima?", "chop etish qurilmasi", ["kiritish qurilmasi", "saqlash qurilmasi", "tarmoq qurilmasi"],
                                            "Printer axborotni qog‘ozga chiqaradi.")),
    # 18340 (Attestatsiya 2026-04)
    "2.1.07": A("Attestatsiya, 2026-aprel", 0, SQ("Flesh xotira juda tez bo‘lishiga qaramay, kompyuterdan flesh-diskka ma’lumot ko‘chirishda tezlikni cheklovchi asosiy omil qaysi?",
                                                  "kompyuter USB portining tezligi pastroq bo‘lishi", ["fayllarning turli kengaytmaga ega bo‘lishi", "fayl nomlarining qisqa yoki uzunligi",
                                                                                                       "fayllar joylashgan papkaning nomi"],
                                                  "Ma’lumot port orqali o‘tadi — eng sekin bo‘g‘in tezlikni belgilaydi.", "medium")),
    # 23763 (Attestatsiya 2026-10)
    "2.1.08": A("Attestatsiya, 2026-oktabr", 0, SQ(
        "Tavsiflar: 1) ma’lumotni uzoq saqlaydi, o‘chganda ham saqlanadi 2) barcha asosiy qurilmalarni bog‘laydi 3) matn, raqam va buyruqlarni kiritadi 4) tasvirlarni qayta "
        "ishlab monitorga uzatadi 5) tayyor axborotni ko‘rsatadi 6) qurilmalarni elektr bilan ta’minlaydi. Qaysi tavsiflarda sistemali blok ichidagi qurilmalar berilgan?",
        "1, 2, 4, 6", ["1, 2, 3, 5", "2, 3, 4, 6", "1, 3, 5, 6"], "1 — qattiq disk, 2 — ona plata, 4 — videokarta, 6 — ta’minot bloki; 3, 5 — tashqi.", "medium")),
    "2.1.09": A("Attestatsiyaga o‘xshash savol", 0, q_par({"A": (3, []), "B": (5, []), "C": (4, ["A"]), "D": (2, ["B", "C"])})),
    # 150 (Attestatsiya 2022)
    "2.1.10": A("Attestatsiya, 2022", 0, SQ("Kompyuterlarning klassifikatsiyasi ko‘rsatilgan qatorni belgilang.",
                                            "Super kompyuter, katta kompyuter, mini kompyuter, PC-shaxsiy kompyuter, portativ kompyuter, Notebook, Netbook",
                                            ["Super kompyuter, katta kompyuter, mini kompyuter", "Notebook – Bloknot kompyuter, Super kompyuter, katta kompyuter, mini kompyuter",
                                             "Super kompyuter, katta kompyuter, mini kompyuter, PC-shaxsiy kompyuter, portativ kompyuter, Notebook – Bloknot kompyuter"],
                                            "Eng to‘liq ro‘yxat — Netbook ham bor qator.", "medium")),
}

if __name__ == "__main__":
    yoz("2.1", [("2.1.01", [t01]), ("2.1.02", [t02]), ("2.1.03", [t03]), ("2.1.04", [t04]), ("2.1.05", [t05]), ("2.1.06", [t06]),
                ("2.1.07", [t07]), ("2.1.08", [t08]), ("2.1.09", [t09]), ("2.1.10", [t10])], ATT)

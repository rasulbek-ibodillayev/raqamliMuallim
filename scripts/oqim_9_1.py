"""9.1.1 «Kompyuter tarmoqlari» va 9.1.2 «IP-manzillash» dars oqimlari: app/content/oqim/9.1.1.json, 9.1.2.json.

Haqiqiy savollar (08.12 tahlili: 9.1.1 — 14, 9.1.2 — 18). IP hisoblari Python ipaddress moduli bilan; IP bo'laklarini tiklash —
barcha tartiblarni sanab, yagona to'g'ri manzil tekshiriladi. Manbadagi xato: 18987 — tarmoq manzili 177.68.32.0 (manbada 172…).
Ishga tushirish: .venv/Scripts/python scripts/oqim_9_1.py
"""
import ipaddress
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402
from oqim_yordam import SQ as _SQ  # noqa: E402


def SQ(text, right, wrong, why, d="easy"):
    """Javob ≤ 3 belgi (FTP, MAN, 5G) bo'lsa — variantlarga izoh so'zi qo'shiladi, savol yopiq qoladi."""
    if len(right) <= 3:
        suf = " tarmog‘i" if right in ("LAN", "MAN", "WAN", "PAN") else " standarti" if right.endswith("G") else " protokoli"
        return _SQ(text, right + suf, [w + suf for w in wrong], why, d)
    return _SQ(text, right, wrong, why, d)

# ================= 9.1.1 =================
n01 = bilim("Kompyuter tarmog‘i va Internet tarixi",
            "Kompyuter tarmog‘i — ma’lumot almashish va resurslardan (printer, fayl, Internet) birga foydalanish uchun aloqa kanallari bilan bog‘langan "
            "kompyuterlar. Server — xizmat ko‘rsatadi, klient (mijoz) — xizmatdan foydalanadi; bir rangli (peer-to-peer) tarmoqda hamma teng. Internet "
            "ARPANET dan boshlangan (1969, AQSh Mudofaa vazirligi buyurtmasi); TCP/IP — 1983; WWW — 1989–1991, Tim Berners-Li (CERN).",
            Q("Harbiy maqsadda yaratilib, Internetning asosi bo‘lgan tarmoq?", ["ARPANET", "Ethernet", "Wi-Fi", "Bluetooth"], 0, "To‘g‘ri: 1969-yil."),
            ["ARPANET — 1969; TCP/IP — 1983; WWW — Berners-Li.", "Server — xizmat beradi, klient — foydalanadi.", "Peer-to-peer — teng huquqli."],
            [SQ("WWW (Butunjahon o‘rgimchak to‘ri) muallifi?", "Tim Berners-Li", ["Bill Geyts", "Stiv Jobs", "Vint Serf"], "CERN, 1989."),
             SQ("ARPANET qachon ishga tushgan?", "1969-yil", ["1983-yil", "1991-yil", "2000-yil"], "Birinchi tugunlar."),
             SQ("Tarmoqda xizmat ko‘rsatuvchi kompyuter?", "server", ["klient", "modem", "router"], "Server."),
             SQ("Bir rangli (peer-to-peer) tarmoq?", "barcha kompyuterlar teng huquqli tarmoq", ["markaziy serverli tarmoq", "faqat printerlar tarmog‘i", "global tarmoq"], "P2P."),
             SQ("Tarmoqning asosiy maqsadi?", "ma’lumot almashish va resurslardan birga foydalanish", ["kompyuterni tezlashtirish", "ekranni kattalashtirish", "virusni yo‘qotish"], "Purpose."),
             SQ("Internetning asosiy protokoli?", "TCP/IP", ["HTML", "FTP (faqat)", "USB"], "TCP/IP."),
             SQ("Mijoz (klient) nima?", "serverdan xizmat so‘raydigan kompyuter yoki dastur", ["tarmoq kabeli", "router", "server"], "Client."),
             SQ("Tarmoqda birga foydalaniladigan resursga misol?", "tarmoq printeri", ["klaviatura", "monitor", "sichqoncha"], "Shared resource."),
             SQ("TCP/IP qachon ARPANET ning standart protokoliga aylandi?", "1983-yil", ["1969-yil", "1991-yil", "2001-yil"], "1 yanvar 1983.", "medium"),
             SQ("Internet nima?", "butun dunyo tarmoqlarini birlashtiruvchi global tarmoq", ["bitta kompyuter", "brauzer dasturi", "Wi-Fi qurilmasi"], "Network of networks."),
             SQ("Birinchi veb-sahifa qayerda yaratilgan?", "CERN (Shveytsariya)", ["MIT", "Microsoft", "Google"], "CERN.", "medium")])

n02 = bilim("Tarmoq turlari",
            "Hududiga ko‘ra: PAN — shaxsiy (bir necha metr, Bluetooth), LAN — lokal (bitta bino/xona/kampus), MAN — shahar, WAN — global (davlatlar, "
            "qit’alar; Internet). Wi-Fi — LAN da simsiz ulanish (simsiz Ethernet, IEEE 802.11). Intranet — tashkilot ichki tarmog‘i, Extranet — "
            "hamkorlarga ochilgan qismi. Asosiy turlar soni — 3 (lokal, mintaqaviy, global) deb ham beriladi.",
            Q("Bitta binodagi kompyuterlarni birlashtiruvchi tarmoq?", ["LAN (lokal)", "WAN (global)", "MAN (shahar)", "Internet"], 0, "To‘g‘ri: Local Area Network."),
            ["LAN — bino; MAN — shahar; WAN — mamlakat/dunyo.", "Wi-Fi — simsiz LAN; Bluetooth — PAN.", "Intranet — tashkilot ichida."],
            [SQ("Turli davlat va qit’alardagi kompyuterlarni birlashtiruvchi tarmoq?", "WAN (global)", ["LAN", "PAN", "MAN"], "Wide Area Network."),
             SQ("Shahar miqyosidagi tarmoq?", "MAN", ["LAN", "PAN", "WAN"], "Metropolitan."),
             SQ("Wi-Fi nima?", "LAN da simsiz ulanish texnologiyasi", ["global tarmoq", "kabel turi", "protokol emas"], "Wireless LAN."),
             SQ("Mulohazalar: 1) LAN — global tarmoq; 2) WAN — bitta binodagi tarmoq; 3) Wi-Fi — simsiz Ethernet texnologiyasi. Qaysilari rost?", "faqat 3", ["1 va 2", "faqat 1", "hammasi"],
                "LAN — lokal, WAN — global.", "medium"),
             SQ("Telefon va qo‘l soati orasidagi Bluetooth tarmog‘i?", "PAN (shaxsiy)", ["WAN", "MAN", "LAN (kampus)"], "Personal Area Network.", "medium"),
             SQ("Tashkilot ichida Internet texnologiyalari asosidagi yopiq tarmoq?", "Intranet", ["Extranet", "WAN", "PAN"], "Intranet."),
             SQ("Asosiy tarmoq turlari (hududiga ko‘ra) nechta deb ko‘rsatiladi?", "uchta: lokal, mintaqaviy, global", ["bitta", "beshta", "o‘nta"], "LAN, MAN, WAN."),
             SQ("Maktab kompyuter sinfi tarmog‘i?", "LAN", ["WAN", "MAN", "Internet"], "Lokal."),
             SQ("Internet qaysi turga kiradi?", "global (WAN)", ["lokal", "shaxsiy", "shahar"], "Global."),
             SQ("Wi-Fi standarti qaysi?", "IEEE 802.11", ["IEEE 802.3", "USB 3.0", "HDMI 2.1"], "802.11.", "hard"),
             SQ("Hamkorlar uchun ochilgan korporativ tarmoq qismi?", "Extranet", ["Intranet", "LAN", "PAN"], "Extranet.", "medium")])

n03 = bilim("Tarmoq topologiyalari",
            "Topologiya — kompyuterlarning ulanish sxemasi. Shina (bus) — hammasi bitta umumiy kabelga ulangan, ma’lumot ikkala yo‘nalishda, uchlarida "
            "terminator; kabel uzilsa butun tarmoq ishlamaydi. Yulduz (star) — hammasi markaziy qurilmaga (kommutator/hab); bitta kabel uzilsa faqat shu "
            "kompyuter uziladi. Halqa (ring) — har kompyuter ikki qo‘shnisiga, ma’lumot bir yo‘nalishda (marker). To‘liq bog‘langan (mesh) — har biri "
            "hammasi bilan: n(n − 1)/2 kabel. Daraxt — ierarxik yulduzlar.",
            Q("Kompyuterlar bitta umumiy kabelga ulangan topologiya?", ["shina", "yulduz", "halqa", "daraxt"], 0, "To‘g‘ri: bus."),
            ["Umumiy kabel — shina; markaz — yulduz; aylana — halqa.", "Mesh: n(n − 1)/2 ulanish.", "Yulduzda markaz ishdan chiqsa — butun tarmoq to‘xtaydi."],
            [SQ("Barcha kompyuterlar markaziy kommutatorga ulangan topologiya?", "yulduz", ["shina", "halqa", "to‘liq bog‘langan"], "Star."),
             SQ("Ma’lumot bir yo‘nalishda, har kompyuter ikki qo‘shnisiga ulangan?", "halqa", ["shina", "yulduz", "daraxt"], "Ring."),
             O("To‘liq bog‘langan topologiyada 6 kompyuter uchun nechta kabel kerak?", 15, ["6 · 5 / 2 = 15."], "medium"),
             SQ("Yulduz topologiyada bitta kompyuter kabeli uzilsa?", "faqat shu kompyuter tarmoqdan uziladi", ["butun tarmoq ishlamaydi", "hech narsa bo‘lmaydi", "server o‘chadi"], "Star."),
             SQ("Shina topologiyasida asosiy kabel uzilsa?", "butun tarmoq ishlamay qoladi", ["faqat bitta kompyuter uziladi", "hech narsa bo‘lmaydi", "tezlik oshadi"], "Bus weakness.", "medium"),
             SQ("Yulduz topologiyasining markazida nima bo‘ladi?", "kommutator (switch) yoki hab", ["printer", "monitor", "skaner"], "Hub/switch."),
             O("Yulduz topologiyasida 12 kompyuter. Nechta kabel kerak?", 12, ["Har kompyuterdan markazga bittadan."], "easy"),
             SQ("Halqa topologiyasida ma’lumot uzatish huquqi nima orqali beriladi?", "marker (token)", ["IP-manzil", "DNS", "parol"], "Token ring.", "hard"),
             SQ("Ierarxik bog‘langan yulduzlar topologiyasi?", "daraxt", ["shina", "halqa", "to‘liq bog‘langan"], "Tree."),
             SQ("Shina uchlariga signal qaytmasligi uchun nima o‘rnatiladi?", "terminator", ["router", "modem", "antenna"], "Terminator.", "medium"),
             O("Halqa topologiyasida 8 kompyuter. Nechta ulanish (kabel)?", 8, ["Halqa yopiq: n ta."], "easy")])

n04 = bilim("Tarmoq qurilmalari",
            "Tarmoq kartasi (adapter, NIC) — kompyuterni tarmoqqa ulaydi, MAC-manzilga ega. Hab (konsentrator) — signalni hamma portlarga yuboradi. "
            "Kommutator (switch) — paketni faqat kerakli portga (MAC bo‘yicha). Marshrutizator (router) — turli tarmoqlarni bog‘laydi, marshrut (eng yaxshi "
            "yo‘l) tanlaydi (IP bo‘yicha). Modem — raqamli signalni analogga va aksincha (modulyatsiya-demodulyatsiya). Kirish nuqtasi (access point) — "
            "Wi-Fi. Repiter — signalni kuchaytiradi. Shlyuz (gateway) — turli protokolli tarmoqlarni bog‘laydi.",
            Q("Turli tarmoqlarni bog‘lab, paket uchun yo‘l tanlaydigan qurilma?", ["marshrutizator (router)", "hab", "repiter", "tarmoq kartasi"], 0, "To‘g‘ri: routing."),
            ["Router — tarmoqlar orasi (IP); switch — tarmoq ichida (MAC); hub — hammaga.", "Modem — signal turini o‘zgartiradi.", "Marshrutlash — yo‘l tanlash jarayoni."],
            [SQ("Raqamli signalni telefon liniyasi uchun analogga o‘giruvchi?", "modem", ["router", "switch", "hab"], "Modulator-demodulator."),
             SQ("Paketni faqat qabul qiluvchi portiga yuboruvchi qurilma?", "kommutator (switch)", ["hab", "repiter", "modem"], "Switch."),
             SQ("Signalni barcha portlarga yuboruvchi oddiy qurilma?", "hab (konsentrator)", ["kommutator", "router", "shlyuz"], "Hub."),
             SQ("Tarmoq kartasining yagona apparat manzili?", "MAC-manzil", ["IP-manzil", "URL", "DNS"], "MAC."),
             SQ("Simsiz qurilmalarni lokal tarmoqqa ulovchi qurilma?", "kirish nuqtasi (access point)", ["hab", "terminator", "repiter (faqat)"], "AP."),
             SQ("Uzoq masofada susaygan signalni kuchaytiruvchi?", "repiter", ["router", "modem", "switch"], "Repeater."),
             SQ("Turli protokolli tarmoqlarni bog‘lovchi?", "shlyuz (gateway)", ["hab", "repiter", "tarmoq kartasi"], "Gateway.", "medium"),
             SQ("Router qaysi manzil bo‘yicha ishlaydi?", "IP-manzil", ["MAC-manzil (faqat)", "URL", "e-mail"], "Layer 3.", "medium"),
             SQ("Switch qaysi manzil bo‘yicha ishlaydi?", "MAC-manzil", ["IP-manzil", "domen nomi", "URL"], "Layer 2.", "medium"),
             SQ("MAC-manzil uzunligi?", "48 bit (6 bayt)", ["32 bit", "128 bit", "8 bit"], "MAC-48.", "hard")])

n05 = bilim("Simli va simsiz texnologiyalar",
            "Simli: o‘ralgan juftlik (twisted pair, UTP — Ethernet, RJ-45, 100 m gacha), koaksial kabel (televidenie, eski shina tarmoqlari), optik tola "
            "(yorug‘lik bilan; eng tez, uzoq masofa, elektromagnit xalaqitga chidamli). Simsiz: Wi-Fi (radio, 2,4/5 GGs), Bluetooth (qisqa masofa), "
            "mobil (3G/4G/5G), sun’iy yo‘ldosh, infraqizil. Internetga ulanish: ADSL (telefon liniyasi), optik (FTTH), mobil, Wi-Fi, sun’iy yo‘ldosh.",
            Q("Eng yuqori tezlik va uzoq masofani ta’minlovchi kabel?", ["optik tola", "o‘ralgan juftlik", "koaksial", "telefon kabeli"], 0, "To‘g‘ri: yorug‘lik bilan uzatish."),
            ["Optik — yorug‘lik, eng tez; UTP — Ethernet; koaksial — TV.", "Simsiz: Wi-Fi, Bluetooth, mobil, sun’iy yo‘ldosh.", "Internetga ulanish — barcha aloqa liniyalari orqali."],
            [SQ("Ethernet tarmog‘ida keng ishlatiladigan kabel?", "o‘ralgan juftlik (UTP)", ["optik tola (faqat)", "koaksial", "USB"], "Twisted pair."),
             SQ("Optik tolada ma’lumot nima orqali uzatiladi?", "yorug‘lik impulslari", ["elektr toki", "radio to‘lqin", "tovush"], "Light."),
             SQ("Qisqa masofali simsiz texnologiya (quloqchin, telefon)?", "Bluetooth", ["Wi-Fi 6E", "optik", "ADSL"], "Bluetooth."),
             SQ("UTP kabelning odatiy maksimal uzunligi (Ethernet)?", "100 metr", ["10 metr", "1 km", "10 km"], "100 m.", "medium"),
             SQ("Wi-Fi qaysi chastotalarda ishlaydi?", "2,4 va 5 GGs", ["50 Hz", "100 kHz", "1 THz"], "Bands.", "medium"),
             SQ("Telefon liniyasi orqali tezkor Internet texnologiyasi?", "ADSL", ["Bluetooth", "NFC", "HDMI"], "DSL."),
             SQ("Elektromagnit xalaqitga eng chidamli uzatish muhiti?", "optik tola", ["koaksial", "UTP", "radio"], "Fiber."),
             SQ("Mobil aloqaning beshinchi avlodi?", "5G", ["Wi-Fi 5", "USB 5", "IPv5"], "5G."),
             SQ("Kabel televideniyasida ishlatiladigan kabel?", "koaksial", ["UTP", "optik (faqat)", "USB"], "Coax."),
             SQ("Masofadan boshqarish pulti qaysi aloqadan foydalanadi?", "infraqizil", ["optik tola", "Ethernet", "ADSL"], "IR.", "easy")])

n06 = bilim("Protokollar va modellar",
            "Protokol — tarmoqda ma’lumot almashish qoidalari. TCP/IP — Internet asosi: IP — manzillash va marshrutlash, TCP — kafolatli yetkazish (bo‘laklarni "
            "tartiblash, qayta yuborish), UDP — tez, kafolatsiz. Ilova protokollari: HTTP/HTTPS (veb), FTP (fayl), SMTP (pochta yuborish), POP3/IMAP (pochta "
            "olish), DNS (nom → IP), DHCP (IP avtomatik berish). OSI modeli — 7 pog‘ona (1983/84): fizik, kanal, tarmoq, transport, seans, taqdimot, ilova. "
            "Kommutatsiya: kanallar (aloqa vaqtida doimiy kanal — telefon), paketlar (ma’lumot paketlarga bo‘linib turli yo‘l bilan boradi, qabul qiluvchida yig‘iladi), xabarlar.",
            Q("OSI modeli nechta pog‘onadan iborat?", ["7", "4", "5", "9"], 0, "To‘g‘ri: 7 pog‘ona."),
            ["OSI — 7 pog‘ona; TCP/IP — 4 qatlam.", "HTTP — veb, FTP — fayl, SMTP — pochta yuborish, DNS — nom.", "Paket kommutatsiyasi — Internet."],
            [SQ("Elektron pochta yuborish protokoli?", "SMTP", ["FTP", "HTTP", "DNS"], "Simple Mail Transfer."),
             SQ("Fayllarni uzatish protokoli?", "FTP", ["SMTP", "POP3", "DHCP"], "File Transfer."),
             SQ("Domen nomini IP-manzilga aylantiruvchi xizmat?", "DNS", ["DHCP", "FTP", "SMTP"], "Domain Name System."),
             SQ("IP-manzilni avtomatik beruvchi protokol?", "DHCP", ["DNS", "HTTP", "FTP"], "Dynamic Host Configuration."),
             SQ("Ma’lumot paketlarga bo‘linib, turli yo‘llar bilan boradigan usul?", "paketlarni kommutatsiyalash", ["kanallarni kommutatsiyalash", "xabarlarni kommutatsiyalash",
                                                                                                                 "simplex uzatish"], "Packet switching.", "medium"),
             SQ("OSI modelining eng quyi pog‘onasi?", "fizik", ["ilova", "transport", "seans"], "Physical."),
             SQ("Kafolatli yetkazishni ta’minlovchi transport protokoli?", "TCP", ["UDP", "IP", "HTTP"], "TCP."),
             SQ("Xavfsiz (shifrlangan) veb protokol?", "HTTPS", ["HTTP", "FTP", "Telnet"], "TLS."),
             SQ("OSI modelining eng yuqori pog‘onasi?", "ilova (application)", ["fizik", "kanal", "tarmoq"], "Application."),
             SQ("Telefon so‘zlashuvidagi kabi aloqa davomida doimiy kanal ajratiladigan usul?", "kanallarni kommutatsiyalash", ["paketlarni kommutatsiyalash", "xabarlarni kommutatsiyalash",
                                                                                                                             "broadcast"], "Circuit switching.", "medium"),
             SQ("Pochta qutisidan xatlarni olish protokoli?", "POP3 (yoki IMAP)", ["SMTP", "FTP", "DHCP"], "Retrieve.", "medium")])


def tq(text, ans, steps, d="medium"):
    return O(text, ans, steps, d)


n07 = tur("Tarmoqda uzatish tezligi va vaqti", "hisob", [
    T("V = v · t",
      "Uzatish: hajm = tezlik · vaqt. Tezlik — bit/s (Kbit/s, Mbit/s; tarmoqda 1 Mbit/s = 1 000 000 bit/s deb ham, 2²⁰ deb ham beriladi — masala "
      "shartiga qarang), hajm — bayt (1 bayt = 8 bit). t = V : v. Ikki bosqichli uzatishda (A → B → C, B to‘liq qabul qilib keyin uzatsa) vaqtlar qo‘shiladi. "
      "Testda tez yo‘l: hamma narsani bitga va 2 ning darajalariga keltiring."),
    Q("Tezlik 2²⁰ bit/s. 4 Mbayt fayl necha soniyada?", ["32", "4", "8", "2"], 0, "To‘g‘ri: 2²⁵ / 2²⁰ = 32."),
], [M("Birliklar", ["Hajmni bitga o‘tkazing.", "Tezlikni bit/s ga.", "t = V : v; bosqichlar — qo‘shing."])],
    [tq("Fayl 10 Mbayt, tezlik 2²³ bit/s. Uzatish necha soniya?", 10, ["10 Mbayt = 10 · 2²³ bit.", "t = 10 s."], "easy"),
     tq("Tezlik 100 Mbit/s (1 Mbit = 10⁶ bit). 50 Mbayt (1 Mbayt = 10⁶ bayt) fayl necha soniya?", 4, ["50 · 8 = 400 Mbit.", "400 / 100 = 4 s."], "easy"),
     tq("A dan B ga 2¹⁹ bit/s, B dan C ga 2¹⁸ bit/s. 2 Mbayt fayl B da to‘liq qabul qilingach C ga yuboriladi. Jami necha soniya?", 32 + 64,
        ["2 Mbayt = 2²⁴ bit.", "A→B: 2²⁴ / 2¹⁹ = 32 s; B→C: 2²⁴ / 2¹⁸ = 64 s.", "Jami 96 s."], "hard"),
     tq("Modem 28 800 bit/s. 5 sahifa (har biri 3600 bayt) necha soniyada uzatiladi?", 5, ["5 · 3600 · 8 = 144 000 bit.", "144 000 / 28 800 = 5 s."], "medium"),
     tq("2 daqiqada 15 000 Kbayt (1 Kbayt = 1000 bayt) uzatildi. Tezlik necha Kbit/s?", 1000, ["15 000 · 8 = 120 000 Kbit.", "120 000 / 120 = 1000 Kbit/s."], "medium"),
     tq("Tezlik 64 Kbit/s (1 Kbit = 1000 bit). 1 daqiqada necha Kbayt uzatiladi?", 480, ["64 · 60 = 3840 Kbit.", "3840 / 8 = 480 Kbayt."], "easy"),
     tq("Fayl 3 Mbayt. Birinchi kanal 2²¹ bit/s, ikkinchisi 2²² bit/s. Ikkinchisi qancha soniya tezroq?", 12 - 6, ["3 · 2²³ bit.", "12 s va 6 s.", "Farq 6 s."], "medium"),
     tq("Tezlik 20% ga kamaydi: 50 Mbit/s dan. 40 Mbit (10⁶ bit) necha soniya?", 1, ["Yangi tezlik 40 Mbit/s.", "40 / 40 = 1 s."], "easy"),
     tq("Video 720 Mbayt, Internet 48 Mbit/s (1 Mbayt = 8 Mbit). Yuklash necha daqiqa?", 2, ["720 · 8 = 5760 Mbit.", "5760 / 48 = 120 s = 2 daqiqa."], "medium"),
     tq("Ping (bir tomonga) 25 ms. So‘rov-javob necha ms?", 50, ["Borish + qaytish: 2 · 25."], "easy"),
     SQ("Tarmoq tezligi odatda qaysi birlikda?", "bit/s (Mbit/s)", ["bayt (Mbayt)", "Hz", "dpi"], "Bitrate.", "easy")])

# ================= 9.1.2 — IP =================


def ip2bin(ip):
    return "".join(format(int(x), "08b") for x in ip.split("."))


def bin2ip(b):
    return ".".join(str(int(b[i:i + 8], 2)) for i in range(0, 32, 8))


def mask(pref):
    return str(ipaddress.IPv4Network(f"0.0.0.0/{pref}").netmask)


def q_bin2ip(b, d="medium"):
    ip = bin2ip(b)
    parts = [b[i:i + 8] for i in range(0, 32, 8)]
    wrong = [bin2ip(b[8:] + b[:8]), ".".join(str(int(p[::-1], 2)) for p in parts), ".".join(str(int(p, 2) ^ 1) for p in parts)]
    return SQ(f"Ikkilikda yozilgan IP-manzilning o‘nlik ko‘rinishi qaysi: {b}?", ip, wrong,
              f"8 bitdan ajratamiz: {' '.join(parts)} → {ip}.", d)


def q_ip2bin_byte(ip, k, d="easy"):
    v = ip.split(".")[k]
    return O(f"IP-manzil {ip}. Uning {k + 1}-baytini (oktetini) ikkilikda 8 xonada yozing.", format(int(v), "08b"),
             [f"{v} = {format(int(v), '08b')}₂."], d, hint="8 ta raqam")


def q_mask(pref, ip="192.168.10.32", d="medium"):
    m = mask(pref)
    wrong = [w for w in [mask(pref - 1), mask(pref + 1), f"255.255.255.{pref}"] if w != m]
    return SQ(f"Kompyuter IP-manzili {ip}/{pref}. Tarmoq maskasi qaysi?", m, wrong[:3], f"/{pref} — boshidan {pref} ta bir: {m}.", d)


def q_net(ip, m, d="medium"):
    net = ipaddress.IPv4Network(f"{ip}/{m}", strict=False)
    a = str(net.network_address)
    o = a.split(".")
    wrong = [w for w in dict.fromkeys([ip, ".".join(o[:3] + ["255"]), str(ipaddress.IPv4Address(int(net.network_address) + 256)) if int(net.network_address) + 256 < 2 ** 32 else "0.0.0.0",
                                       ".".join(ip.split(".")[:2] + ["0", "0"])]) if w != a][:3]
    return SQ(f"IP-manzil {ip}, maska {m}. Tarmoq manzilini toping.", a, wrong, f"Tarmoq manzili = IP AND maska (bitma-bit): {a}.", d)


def q_count(pref, hosts=False, d="medium"):
    n = 2 ** (32 - pref)
    v = n - 2 if hosts else n
    return O(f"Tarmoq maskasi /{pref}. Tarmoqda {'kompyuterlarga berish mumkin bo‘lgan (tarmoq va broadcast manzilidan tashqari)' if hosts else 'jami'} nechta IP-manzil bor?", v,
             [f"Tugun qismi 32 − {pref} = {32 - pref} bit: 2^{32 - pref} = {n}.", f"Javob: {v}."], d)


def q_host(ip, pref, d="hard"):
    net = ipaddress.IPv4Network(f"{ip}/{pref}", strict=False)
    h = int(ipaddress.IPv4Address(ip)) - int(net.network_address)
    return O(f"IP-manzil {ip}, maska /{pref}. Tarmoqdagi tugun (kompyuter) raqami nechaga teng?", h,
             [f"Tarmoq manzili {net.network_address}.", f"Tugun raqami = IP − tarmoq manzili = {h}."], d)


def q_pieces(pieces, code, d="medium", private=False):
    """code — to'g'ri tartib; noto'g'ri variantlar — IP hosil qilmaydigan tartiblar (variantlar ichida yagona to'g'ri)."""
    def valid(order):
        t = "".join(pieces[k] for k in order)
        parts = t.split(".")
        ok = len(parts) == 4 and all(x.isdigit() and str(int(x)) == x and 0 <= int(x) <= 255 for x in parts)
        return ok and (not private or ipaddress.IPv4Address(t).is_private), t
    good, ip = valid(code)
    assert good, (code, ip)
    wrong = [o for o in ("".join(p) for p in itertools.permutations(pieces)) if o != code and not valid(o)[0]][:3]
    shown = "; ".join(f"{k}: «{v}»" for k, v in pieces.items())
    extra = " Manzil lokal («kulrang», xususiy) ekani ma’lum." if private else ""
    return SQ(f"IP-manzil to‘rt bo‘lak qog‘ozga yozilgan: {shown}.{extra} Quyidagi tartiblardan qaysi birida to‘g‘ri IP-manzil hosil bo‘ladi?", code, wrong,
              f"Har oktet 0–255, nuqta bilan to‘rtta son: {code} → {ip}; qolgan variantlarda noto‘g‘ri oktet hosil bo‘ladi.", d)


def q_global(ips, d="medium"):
    ok = [x for x in ips if not ipaddress.IPv4Address(x).is_private]
    assert len(ok) == 1, ok
    return SQ(f"Manzillar: {', '.join(sorted(ips))}. Qaysi biri global («oq», Internetda ishlatiladigan) manzil bo‘la oladi?", ok[0], [x for x in ips if x != ok[0]],
              "Xususiy diapazonlar: 10.0.0.0/8, 172.16.0.0–172.31.255.255, 192.168.0.0/16 — ular lokal.", d)


def q_private(ips, d="medium"):
    ok = [x for x in ips if ipaddress.IPv4Address(x).is_private]
    assert len(ok) == 1, ok
    return SQ(f"Manzillar: {', '.join(sorted(ips))}. Qaysi biri lokal («kulrang», xususiy) manzil?", ok[0], [x for x in ips if x != ok[0]], "Xususiy: 10.x, 172.16–31.x, 192.168.x.", d)


i01 = bilim("IP-manzil tuzilishi",
            "IP-manzil — qurilmaning tarmoqdagi takrorlanmas manzili. IPv4 — 32 bit, nuqta bilan ajratilgan 4 ta o‘nlik son (oktet), har biri 0–255 "
            "(192.168.1.10). Manzil tarmoq qismi va tugun (host) qismidan iborat; ular maska bilan ajratiladi. Har oktet — 8 bit, 256 ta qiymat. "
            "Noto‘g‘ri: 256 dan katta son, 4 tadan ko‘p/kam oktet, boshidagi nol bilan yozilgan son (25.025…).",
            Q("IPv4 manzil necha bitdan iborat?", ["32", "8", "64", "128"], 0, "To‘g‘ri: 4 · 8 = 32."),
            ["4 oktet × 8 bit = 32 bit.", "Har oktet 0–255.", "Tarmoq qismi + tugun qismi (maska ajratadi)."],
            [SQ("Qurilmaning tarmoqdagi takrorlanmas manzili?", "IP-manzil", ["URL", "e-mail", "domen"], "IP."),
             SQ("Qaysi IP-manzil to‘g‘ri?", "192.168.10.255", ["192.168.256.1", "10.0.0", "172.16.1.2.5"], "4 oktet, 0–255."),
             SQ("Bitta oktet qanday qiymatlar oladi?", "0 dan 255 gacha", ["0 dan 256 gacha", "1 dan 999 gacha", "0 dan 99 gacha"], "8 bit."),
             SQ("A = 25, B = 225, C = 55, D = 225. Qaysi tartib to‘g‘ri IP manzil beradi (hammasi mos)?", "istalgan tartib to‘g‘ri (hammasi 0–255)", ["faqat ABCD", "faqat DCBA",
                                                                                                                                                     "hech qaysi"],
                "Har son 0–255 oralig‘ida.", "medium"),
             SQ("Qaysi manzil noto‘g‘ri?", "300.12.5.1", ["12.5.1.300 emas, 12.5.1.30", "8.8.8.8", "127.0.0.1"], "300 > 255."),
             SQ("IP-manzil qanday qismlardan iborat?", "tarmoq qismi va tugun qismi", ["ism va familiya", "domen va pochta", "port va protokol"], "Network + host."),
             SQ("127.0.0.1 manzili nima?", "o‘z kompyuteri (localhost)", ["Google serveri", "router", "noto‘g‘ri manzil"], "Loopback.", "medium"),
             O("IPv4 da jami nechta turli manzil bo‘lishi mumkin? Javobni 2 ning darajasi ko‘rsatkichi bilan yozing.", 32, ["2³² ta manzil.", "Ko‘rsatkich 32."], "medium"),
             SQ("IP-manzildagi sonlar nima bilan ajratiladi?", "nuqta bilan", ["vergul bilan", "chiziqcha bilan", "probel bilan"], "Dotted decimal."),
             SQ("8.8.8.8 qanday manzil?", "global (ommaviy) IP — Google DNS", ["xususiy", "noto‘g‘ri", "lokal"], "Public DNS.", "medium"),
             SQ("Qaysi manzil to‘g‘ri yozilgan?", "10.0.0.1", ["10.0.0.01.", "10..0.1", "10.0.0.256"], "Format.")])

i02 = tur("IP-manzilni ikkilikka va ikkilikdan o‘tkazish", "hisob", [
    T("Har oktet — 8 bit",
      "Ikkilik 32 bitli manzilni 8 bitdan to‘rtga bo‘ling va har birini o‘nlikka o‘tkazing: 11001001 → 201. Teskarisi: har o‘nlik oktetni 8 xonali "
      "ikkilikka (boshidagi nollar bilan): 10 → 00001010. Tez hisob: 128, 64, 32, 16, 8, 4, 2, 1 og‘irliklari. Testda tez yo‘l: faqat birinchi "
      "oktetni o‘tkazib, variantlarni ajrating."),
    TB("Og‘irliklar", ["128", "64", "32", "16", "8", "4", "2", "1"], [["1", "1", "0", "0", "1", "0", "0", "1"]]),
    Q("11000000 = ?", ["192", "128", "224", "160"], 0, "To‘g‘ri: 128 + 64."),
], [M("Oktetlar", ["32 bitni 8 tadan bo‘ling.", "Har bo‘lakni og‘irliklar bilan o‘nlikka.", "Nuqta bilan yozing."])],
    [q_bin2ip(ip2bin("192.168.1.100")), q_bin2ip(ip2bin("10.20.30.40"), "easy"),
     q_bin2ip(ip2bin("172.16.254.1")), q_ip2bin_byte("192.168.5.77", 3), q_ip2bin_byte("10.0.130.1", 2), q_ip2bin_byte("200.1.1.1", 0),
     O("IP 255.255.255.0 ning ikkilik yozuvida nechta 1 bor?", 24, ["255 — sakkizta 1.", "3 · 8 = 24."], "easy"),
     O("11111111.11111111.11110000.00000000 maskasi o‘nlikda — uchinchi oktet?", 240, ["11110000 = 128 + 64 + 32 + 16 = 240."], "easy"),
     q_bin2ip(ip2bin("91.212.89.4"), "medium"),
     O("IP 128.0.0.1 ikkilik yozuvining birinchi biti?", 1, ["128 = 10000000."], "easy")])

i03 = tur("Tarmoq maskasi", "hisob", [
    T("/n — n ta bir",
      "Maska — 32 bit: boshida ketma-ket birlar (tarmoq qismi), keyin nollar (tugun qismi). /n yozuvi — n ta bir: /24 → 255.255.255.0, /26 → 255.255.255.192, "
      "/27 → .224, /19 → 255.255.224.0. Oktetdagi mumkin qiymatlar: 0, 128, 192, 224, 240, 248, 252, 254, 255. Maskaning nollari soni — tugun bitlari. "
      "Testda tez yo‘l: n − 24 (yoki n − 16) ta birni oktet ichida yozing."),
    TB("Oktet qiymatlari", ["birlar", "1", "2", "3", "4", "5", "6", "7", "8"], [["qiymat", "128", "192", "224", "240", "248", "252", "254", "255"]]),
    Q("/26 maska?", ["255.255.255.192", "255.255.255.224", "255.255.255.128", "255.255.255.26"], 0, "To‘g‘ri: 24 + 2 bir — 192."),
], [M("Jadval", ["n ni 8 lik bloklarga bo‘ling.", "To‘liq bloklar — 255, qoldiq k bir — jadvaldan.", "Qolgan oktetlar — 0."])],
    [q_mask(26, "192.168.7.222"), q_mask(19, "192.168.48.95"), q_mask(22, "10.1.5.9"), q_mask(28, "172.16.3.40"), q_mask(20, "10.10.10.10"), q_mask(30, "192.168.0.5", "hard"),
     O("Maska 255.255.255.240. /n ko‘rinishida n = ?", 28, ["255 · 3 = 24 bir, 240 = 11110000 — 4 bir.", "n = 28."], "easy"),
     O("Maska 255.255.248.0. /n = ?", 21, ["16 + 5 = 21."], "medium"),
     O("Maska /27. Tugun qismi necha bit?", 5, ["32 − 27 = 5."], "easy"),
     SQ("Qaysi maska noto‘g‘ri (birlar ketma-ket emas)?", "255.255.255.100", ["255.255.255.128", "255.255.0.0", "255.255.255.252"], "100 = 01100100 — ketma-ket emas.", "medium"),
     O("Maska 255.255.255.0 da nechta nol bit?", 8, ["32 − 24 = 8."], "easy")])

i04 = tur("Tarmoq manzili va tugun raqami", "hisob", [
    T("IP AND maska",
      "Tarmoq manzili = IP va maskaning bitli VA (AND) amali: maska 255 bo‘lgan oktet — IP dagi qiymat o‘zgarmaydi, 0 — 0 bo‘ladi, oraliq qiymatda "
      "(224, 192 …) — oktetni ikkilikda AND qiling: 32 & 224 = 32, 95 & 224 = 64. Tugun raqami = IP − tarmoq manzili (tugun qismi). Broadcast — tugun "
      "bitlari hammasi 1. Testda tez yo‘l: faqat maska 255 va 0 bo‘lmagan oktetni hisoblang."),
    Q("IP 192.168.1.75, maska 255.255.255.0. Tarmoq manzili?", ["192.168.1.0", "192.168.1.75", "192.168.0.0", "255.255.255.0"], 0, "To‘g‘ri: oxirgi oktet 0."),
], [M("Oktetma-oktet", ["255 — o‘zi qoladi; 0 — nol.", "Boshqa oktetda: IP & maska ikkilikda.", "Tugun raqami — IP − tarmoq manzili."])],
    [q_net("177.68.32.5", "255.255.254.0"), q_net("192.168.48.95", "255.255.224.0"), q_net("10.11.12.13", "255.255.255.240", "hard"),
     q_net("172.16.200.9", "255.255.192.0"), q_host("192.168.1.75", 24, "easy"), q_host("10.0.5.130", 25), q_host("172.16.33.70", 20),
     q_net("192.168.10.32", "255.255.255.224", "easy"),
     O("IP 192.168.1.100/26. Tarmoq manzilining oxirgi okteti?", 64, ["100 & 192 = 64."], "medium"),
     O("IP 10.0.0.77/28. Broadcast manzilining oxirgi okteti?", 79, ["Tarmoq: 77 & 240 = 64.", "Broadcast: 64 + 15 = 79."], "hard")])

i05 = tur("Tarmoqdagi manzillar soni", "hisob", [
    T("2^(32 − n)",
      "/n tarmoqda jami 2^(32 − n) ta IP-manzil; kompyuterlarga beriladigani 2^(32 − n) − 2 (tarmoq manzili va broadcast band). /24 — 256 (254 tugun), "
      "/27 — 32 (30), /19 — 8192. Ikki manzil bitta tarmoqdami — ikkalasining tarmoq manzilini (AND maska) solishtiring. Testda tez yo‘l: 32 − n ni "
      "toping va 2 ning darajasini eslang."),
    Q("/27 tarmoqda jami nechta manzil?", ["32", "27", "30", "64"], 0, "To‘g‘ri: 2⁵."),
], [M("Daraja", ["Tugun bitlari k = 32 − n.", "Jami 2^k; kompyuterlarga 2^k − 2.", "Bitta tarmoqmi — tarmoq manzillarini solishtiring."])],
    [q_count(27, d="easy"), q_count(19), q_count(24, True, "easy"), q_count(26, True), q_count(22), q_count(30, True, "medium"), q_count(16, d="medium"),
     SQ("A — 192.0.10.32/27, B — 192.168.10.95/19. Mulohazalar: 1) A tarmog‘ida jami 32 manzil; 2) B tarmog‘ida 1024 manzil; 3) A va B bitta tarmoqda. Qaysilari rost?", "faqat 1",
        ["1 va 2", "hammasi", "faqat 3"], "/19 — 8192 manzil; tarmoqlar har xil.", "hard"),
     O("Tarmoqqa 50 ta kompyuter ulanishi kerak. Eng kichik mos maska prefiksi /n (n eng katta)?", 26, ["2⁶ − 2 = 62 ≥ 50; 2⁵ − 2 = 30 < 50.", "Tugun bitlari 6: n = 26."], "hard"),
     O("IP 10.0.0.1/8 tarmog‘ida jami manzillar sonining ikkilik ko‘rsatkichi (2^k dagi k)?", 24, ["32 − 8 = 24."], "easy"),
     O("192.168.1.10/24 va 192.168.1.200/24 bitta tarmoqdami? Ha bo‘lsa 1, yo‘q bo‘lsa 0 yozing.", 1, ["Ikkalasining tarmoq manzili 192.168.1.0."], "easy")])

i06 = tur("Manzilni bo‘laklardan tiklash", "hisob", [
    T("Har oktet 0–255",
      "Qog‘ozga yozilgan IP bo‘laklarni to‘g‘ri tartibda qo‘yish: natijada nuqta bilan ajratilgan aynan 4 ta son bo‘lishi, har biri 0–255 oralig‘ida va "
      "boshida ortiqcha nol bo‘lmasligi kerak. Nuqta bilan tugagan bo‘lak — oktet oxiri; nuqta bilan boshlangan — oktet boshi. Usul: birinchi va oxirgi "
      "o‘rinda turishi mumkin bo‘lgan bo‘laklarni aniqlang (nuqta bilan boshlangan bo‘lak birinchi bo‘la olmaydi), qolganini sinab ko‘ring."),
    Q("«1.10», «2.», «19», «.8» — to‘g‘ri tartib?", ["19, 2., 1.10, .8 → 192.1.10.8", "2., 19, .8, 1.10", ".8, 19, 2., 1.10", "1.10, 2., 19, .8"], 0, "To‘g‘ri: 192.1.10.8."),
], [M("Chiqarib tashlash", ["Nuqta bilan boshlangan bo‘lak birinchi bo‘lmaydi, nuqta bilan tugagan — oxirgi bo‘lmaydi.", "Oktetlar 0–255 ekanini tekshiring.", "Yagona to‘g‘ri tartibni tanlang."])],
    [q_pieces({"A": "2.16", "B": ".64", "C": "8.32", "D": "16"}, "DACB", "hard"),
     q_pieces({"A": "185.1", "B": "20", "C": "5.1", "D": "10."}, "DACB", "hard", private=True), q_pieces({"A": "1.25", "B": "19", "C": "2.16", "D": "8."}, "BCDA", "medium"),
     q_pieces({"A": "0.1", "B": "17", "C": ".2", "D": "2.1"}, "BDAC", "hard"), q_pieces({"A": ".10", "B": "12", "C": "0.5", "D": "7.2"}, "BCDA", "medium"),
     q_pieces({"A": "4.5", "B": ".2", "C": "21", "D": "3.1"}, "CDAB"), q_pieces({"A": "9.1", "B": "2.", "C": "68.1", "D": "6"}, "BDAC", "medium"),
     SQ("IP bo‘lagi «.64» qayerda tura olmaydi?", "eng boshida", ["o‘rtada", "oxirida", "istalgan joyda tura oladi"], "Nuqta bilan boshlanmaydi.", "easy"),
     q_pieces({"A": "25", "B": "5.0", "C": ".10", "D": "1.2"}, "ABCD", "hard"),
     SQ("Qaysi bo‘laklar to‘plamidan to‘g‘ri IP hosil bo‘lmaydi?", "«300.», «1.2», «.5», «7»", ["«19», «2.1», «68.», «1.1»", "«10.», «0.», «0.1»", "«8.», «8.8», «.8»"],
        "300 > 255 — oktet bo‘la olmaydi.", "medium")])

i07 = bilim("Xususiy va ommaviy IP, DNS, IPv6",
            "Xususiy («kulrang», lokal) diapazonlar Internetda marshrutlanmaydi: 10.0.0.0–10.255.255.255, 172.16.0.0–172.31.255.255, 192.168.0.0–192.168.255.255; "
            "qolganlari ommaviy («oq», global). Lokal tarmoq Internetga NAT (router) orqali chiqadi. DNS — domen nomini IP ga aylantiradi (google.com → 142.…). "
            "IPv6 — 128 bit, 8 guruh 16 lik son (2001:db8::1). Domen tuzilishi: kun.uz — kun — ikkinchi daraja, uz — birinchi (yuqori) daraja domeni.",
            Q("Qaysi manzil lokal (xususiy)?", ["192.168.1.10", "91.212.89.4", "8.8.8.8", "213.230.64.1"], 0, "To‘g‘ri: 192.168.x.x."),
            ["Xususiy: 10.x, 172.16–31.x, 192.168.x.", "DNS — nom → IP.", "IPv6 — 128 bit."],
            [q_private(["10.5.1.20", "85.1.20.5", "195.158.1.7", "8.8.4.4"]),
             q_private(["185.10.20.5", "172.20.5.1", "172.32.0.1", "11.0.0.1"], "hard"),
             O("IPv6 manzili necha bitdan iborat?", 128, ["8 guruh × 16 bit = 128."], "easy"),
             SQ("Domen nomini IP-manzilga aylantiruvchi tizim?", "DNS tizimi", ["DHCP tizimi", "HTTP tizimi", "FTP tizimi"], "DNS."),
             SQ("Lokal tarmoq kompyuterlari Internetga bitta global IP orqali chiqishini ta’minlovchi texnologiya?", "NAT", ["DNS", "FTP", "DHCP (faqat)"], "Network Address Translation.", "medium"),
             SQ("«uz» domeni qanday daraja?", "birinchi (yuqori) darajali milliy domen", ["ikkinchi daraja", "uchinchi daraja", "IP-manzil"], "TLD."),
             SQ("Qaysi qator xususiy diapazonlarni ko‘rsatadi?", "10.x, 172.16–31.x, 192.168.x", ["8.x, 9.x, 11.x", "100.x, 200.x", "1.x, 2.x, 3.x"], "RFC 1918.", "medium"),
             SQ("IPv6 manzil qanday yoziladi?", "16 lik sonli 8 guruh, ikki nuqta bilan (2001:db8::1)", ["4 ta o‘nlik son nuqta bilan", "faqat harflar", "ikkilikda 32 bit"], "Format.", "medium"),
             SQ("Global («oq») IP-manzil nima?", "Internetda yagona va marshrutlanadigan manzil", ["faqat lokal tarmoqda ishlaydigan manzil", "noto‘g‘ri manzil", "MAC-manzil"], "Public IP."),
             q_global(["10.10.10.10", "172.16.0.5", "192.168.100.1", "100.43.5.7"], "medium")])

ATT911 = {
    # 664 (Attestatsiya 2022)
    "9.1.1.01": A("Attestatsiya, 2022", 0, SQ("Harbiy maqsadlar uchun moliyalashtirilgan va keyinchalik boshqa nom bilan atalgan (Internet asosi bo‘lgan) tarmoq qanday ataladi?", "ARPANET",
                                              ["ETHERNET", "BITNET", "FIDONET"], "AQSh Mudofaa vazirligi ARPA agentligi, 1969.", "easy")),
    # 23754 (Attestatsiya 2026-10)
    "9.1.1.02": A("Attestatsiya, 2026-oktabr", 0, SQ("Mulohazalarning rost yoki yolg‘onligini aniqlang: I. LAN — uzoq masofadagi qurilmalarni bog‘laydigan global tarmoq. II. WAN — bitta bino "
                                                     "yoki hududdagi qurilmalarni birlashtiradigan lokal tarmoq. III. Wi-Fi — LAN dagi qurilmalarga simsiz ulanish imkonini beradigan simsiz Ethernet texnologiyasi.",
                                                     "I — yolg‘on, II — yolg‘on, III — rost", ["I — rost, II — rost, III — yolg‘on", "I — rost, II — yolg‘on, III — rost", "hammasi rost"],
                                                     "LAN — lokal, WAN — global; Wi-Fi ta’rifi to‘g‘ri.", "medium")),
    # 19470 (Attestatsiya 2024-10)
    "9.1.1.03": A("Attestatsiya, 2024-oktabr", 0, SQ("Ta’rif: kompyuterlar bitta kabel (segment) bo‘ylab ulangan; ma’lumot ikkala yo‘nalishda uzatiladi, uni har qanday tugun qabul qilishi mumkin; barcha "
                                                     "stansiyalar umumiy kabeldan foydalanadi. Qaysi topologiya?", "shina (umumiy magistral)", ["yulduz", "halqa", "daraxt"],
                                                     "Umumiy kabel — shina.", "easy")),
    # 19243 (Attestatsiya 2022)
    "9.1.1.04": A("Attestatsiya, 2022", 0, SQ("Marshrutlash nima?", "kerakli manzilga axborotni uzatish yo‘lini aniqlash jarayoni", ["fayllarni siqish jarayoni", "parolni tekshirish",
                                                                                                                                         "kabelni ulash"], "Routing — yo‘l tanlash.", "easy")),
    # 19136 (Attestatsiya 2022)
    "9.1.1.05": A("Attestatsiya, 2022", 0, SQ("Internetga qanday ulanish mumkin?", "mavjud bo‘lgan barcha aloqa liniyalari orqali", ["faqat Wi-Fi orqali", "faqat optik kabel orqali",
                                                                                                                                     "faqat mobil aloqa orqali"], "Kabel, telefon, mobil, sun’iy yo‘ldosh …", "easy")),
    # 576 (Attestatsiya 2022)
    "9.1.1.06": A("Attestatsiya, 2022", 0, SQ("Internetda qaysi protokol asosiy hisoblanadi?", "TCP/IP", ["HTTP (faqat)", "FTP", "SMTP"], "TCP/IP — Internet asosi.", "easy")),
    "9.1.1.07": A("Attestatsiyaga o‘xshash savol", 0, tq("Tarmoq tezligi 2²¹ bit/s. 8 Mbayt fayl necha soniyada uzatiladi?", 32, ["8 Mbayt = 2²⁶ bit.", "2²⁶ / 2²¹ = 32 s."], "medium")),
}
ATT912 = {
    # 18877 (Attestatsiya 2022)
    "9.1.2.01": A("Attestatsiya, 2022", 0, SQ("Qurilmaning tarmoqdagi takrorlanmas manzili nima?", "IP-manzil", ["URL-manzil", "domen nomi", "elektron pochta"], "IP — tarmoq manzili.", "easy")),
    # 17984 (Attestatsiya 2024-04)
    "9.1.2.02": A("Attestatsiya, 2024-aprel", 0, SQ("Ikkilikda yozilgan IP-manzilning o‘nlik ko‘rinishi qaysi: 11001001000010101101100001101101?", "201.10.216.109",
                                                    ["196.45.193.105", "195.168.201.99", "168.72.149.113"], "11001001 = 201, 00001010 = 10, 11011000 = 216, 01101101 = 109.", "medium")),
    # 500 (Attestatsiya 2026-04)
    "9.1.2.03": A("Attestatsiya, 2026-aprel", 0, SQ("Lokal tarmoqdagi kompyuter IP-manzili 192.168.10.32/27. Tarmoq maskasini toping.", "255.255.255.224",
                                                    ["255.255.252.0", "255.255.255.132", "255.255.255.27"], "/27 — 27 ta bir: 255.255.255.224.", "medium")),
    # 18987 (Attestatsiya 2022) — manbadagi javobda xato (172…)
    "9.1.2.04": A("Attestatsiya, 2022", 0, q_net("177.68.32.5", "255.255.224.0")),
    # 18088 (Attestatsiya savollari to'plami)
    "9.1.2.05": A("Attestatsiya savollari to‘plami", 0, SQ("A kompyuter 192.0.10.32/27, B kompyuter 192.168.10.95/19. Mulohazalar: 1) A tarmog‘ida jami 32 ta IP-manzil. 2) B tarmog‘ida 1024 ta. "
                                                           "3) A va B bitta tarmoqda. Qaysilari rost?", "faqat 1", ["1 va 2", "1 va 3", "hammasi"],
                                                           "/27 → 2⁵ = 32 ✓; /19 → 2¹³ = 8192 ✗; tarmoq manzillari har xil ✗.", "hard")),
    # 19467 (Attestatsiya 2024-10)
    "9.1.2.06": A("Attestatsiya, 2024-oktabr", 0, q_pieces({"a": "36.4", "b": "101.", "c": "3.2", "d": "11"}, "bdca")),
    # 17914 (Attestatsiya 2024-05)
    "9.1.2.07": A("Attestatsiya, 2024-may", 0, q_global(["192.168.1.10", "91.212.89.4", "172.31.16.101", "10.0.48.91"])),
}

if __name__ == "__main__":
    yoz("9.1.1", [(f"9.1.1.0{i}", [t]) for i, t in enumerate([n01, n02, n03, n04, n05, n06, n07], 1)], ATT911)
    yoz("9.1.2", [(f"9.1.2.0{i}", [t]) for i, t in enumerate([i01, i02, i03, i04, i05, i06, i07], 1)], ATT912)

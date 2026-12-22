"""9.1.1 Kompyuter tarmoqlari — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Kompyuter tarmog‘i", """
**Kompyuter tarmog‘i** — aloqa kanallari orqali o‘zaro bog‘langan, ma’lumot va resurslarni (printer, fayl, Internet) birgalikda ishlatadigan kompyuterlar va qurilmalar majmui.

Tarmoq afzalliklari: ma’lumot almashish, umumiy resurslardan foydalanish, muloqot, markazlashgan boshqaruv.
"""),
    TB("Internet tarixi", ["Yil", "Voqea"], [
        ["1969", "AQSh Mudofaa vazirligi (ARPA) loyihasi — ARPANET ishga tushdi (Internet asosi)"],
        ["1971", "birinchi elektron xat (R. Tomlinson, @ belgisi)"], ["1983", "ARPANET TCP/IP protokoliga o‘tdi — «Internet» tug‘ildi"],
        ["1989–1991", "Tim Berners-Li (CERN) WWW, HTML, HTTP va birinchi brauzerni yaratdi"],
        ["1995", "O‘zbekistonda Internetga ulanish; .uz domeni"],
    ]),
    C("Attestatsiyada diqqat", """
Harbiy maqsadda yaratilgan, Internet asosi bo‘lgan tarmoq — **ARPANET** (1969). WWW muallifi — **Tim Berners-Li**. Internet va WWW bir narsa emas: WWW — Internet xizmatlaridan biri.
"""),
]

D02 = [
    TB("Tarmoq turlari (hudud bo‘yicha)", ["Tur", "To‘liq nomi", "Hudud"], [
        ["PAN", "Personal Area Network", "bir kishining qurilmalari (Bluetooth): bir necha metr"],
        ["LAN", "Local Area Network — lokal", "xona, bino, maktab"],
        ["MAN", "Metropolitan Area Network — shahar", "shahar miqyosi"],
        ["WAN", "Wide Area Network — global", "davlatlar va qit’alar; eng kattasi — Internet"],
    ]),
    T("Boshqa tasniflar", """
- **Bir rangli (peer-to-peer)** tarmoq — barcha kompyuterlar teng huquqli.
- **Server asosidagi** tarmoq — markaziy kompyuter (server) xizmat ko‘rsatadi, qolganlari — mijozlar.
- **Intranet** — tashkilotning ichki, Internet texnologiyalari asosidagi yopiq tarmog‘i.
"""),
    C("Attestatsiyada diqqat", """
**LAN** — lokal (bino), **MAN** — shahar, **WAN** — global. Rost-yolg‘on mulohazalarda ta’riflar almashtirib berilishi mumkin — har birini alohida tekshiring.
"""),
]

D03 = [
    MM("Tarmoq topologiyalari", """
flowchart TD
  subgraph Y["Yulduz"]
    S(("Kommutator")) --- Y1["PC"]
    S --- Y2["PC"]
    S --- Y3["PC"]
  end
  subgraph Sh["Shina"]
    Z1["PC"] --- K1["umumiy kabel"] --- Z2["PC"]
  end
  subgraph H["Halqa"]
    H1["PC"] --> H2["PC"] --> H3["PC"] --> H1
  end
""", "Tarmoq topologiyalari: yulduz — markaziy kommutator, shina — umumiy kabel, halqa — yopiq zanjir"),
    TB("Topologiyalar", ["Topologiya", "Tuzilishi", "Xususiyati"], [
        ["Shina (umumiy magistral)", "barcha kompyuterlar bitta kabelga ulangan", "ma’lumot ikkala yo‘nalishda; kabel uzilsa, tarmoq ishlamaydi"],
        ["Yulduz", "har kompyuter markaziy qurilmaga (kommutator) ulangan", "bitta kabel uzilsa, faqat shu kompyuter uziladi; eng keng tarqalgan"],
        ["Halqa", "har kompyuter ikki qo‘shnisiga ulangan, yopiq zanjir", "ma’lumot bir yo‘nalishda aylanadi"],
        ["To‘rsimon (mesh)", "kompyuterlar bir-biriga ko‘p yo‘llar bilan ulangan", "ishonchli, lekin qimmat"],
    ]),
    C("Attestatsiyada diqqat", """
«Bitta umumiy kabel» — **shina**; «markaziy qurilma» — **yulduz**; «bir yo‘nalish, ikki qo‘shni» — **halqa**.
"""),
]

D04 = [
    TB("Tarmoq qurilmalari", ["Qurilma", "Vazifa"], [
        ["Tarmoq kartasi (adapter)", "kompyuterni tarmoqqa ulaydi; MAC-manzili bor"],
        ["Konsentrator (hub)", "kelgan signalni barcha portlarga yuboradi"],
        ["Kommutator (switch)", "paketni faqat qabul qiluvchi portiga yuboradi"],
        ["Marshrutizator (router)", "turli tarmoqlarni bog‘laydi, paket yo‘lini tanlaydi"],
        ["Modem", "raqamli signalni analogga va aksincha o‘giradi (modulyatsiya–demodulyatsiya)"],
        ["Kirish nuqtasi (access point)", "simsiz (Wi-Fi) qurilmalarni tarmoqqa ulaydi"],
        ["Repiter", "signalni kuchaytirib, masofani oshiradi"],
    ]),
    T("Marshrutlash", """
**Marshrutlash** — ma’lumot paketini kerakli manzilga uzatish **yo‘lini aniqlash** jarayoni. Uni **marshrutizator** bajaradi: paketdagi IP-manzilga qarab, eng qulay yo‘lni tanlaydi.
"""),
    C("Attestatsiyada diqqat", """
Hub — **hammaga**, switch — **faqat kerakli portga**. Modem nomi — **mo**dulyator + **dem**odulyator.
"""),
]

D05 = [
    TB("Aloqa liniyalari", ["Tur", "Xususiyati"], [
        ["O‘ralgan juftlik (UTP, «vitaya para»)", "Ethernet tarmoqlarida eng keng tarqalgan, RJ-45 ulagichi, 100 m gacha"],
        ["Koaksial kabel", "markaziy o‘tkazgich va ekran; televidenie, eski tarmoqlar"],
        ["Optik tola", "ma’lumot yorug‘lik impulslari bilan; eng tez, uzoq masofa, xalaqitga chidamli"],
        ["Wi-Fi", "radiokanal orqali simsiz lokal tarmoq (2,4 / 5 GHz)"],
        ["Bluetooth", "qisqa masofali simsiz aloqa (~10 m)"],
        ["Mobil aloqa (3G, 4G, 5G)", "uyali tarmoq orqali Internet"], ["Sun’iy yo‘ldosh", "olis hududlarda Internet"],
    ]),
    C("Attestatsiyada diqqat", """
Internetga **barcha mavjud aloqa liniyalari** orqali ulanish mumkin. Optik tolada — **yorug‘lik**, mis kabelda — elektr signali.
"""),
]

D06 = [
    T("Protokollar", """
**Protokol** — tarmoqda ma’lumot almashish **qoidalari** to‘plami. Internetning asosiy protokollar to‘plami — **TCP/IP**:
- **IP** — paketlarni manzillash va yo‘naltirish;
- **TCP** — ma’lumotni ishonchli yetkazish (paketlarni tartiblash, yo‘qolganini qayta so‘rash).
"""),
    TB("Amaliy protokollar", ["Protokol", "Vazifa"], [
        ["HTTP / HTTPS", "veb-sahifalarni uzatish (HTTPS — shifrlangan)"], ["FTP", "fayllarni uzatish"],
        ["SMTP", "elektron pochta yuborish"], ["POP3 / IMAP", "elektron pochtani qabul qilish"],
        ["DNS", "domen nomini IP-manzilga o‘girish"], ["DHCP", "qurilmaga IP-manzilni avtomatik berish"],
    ]),
    TB("OSI modelining 7 sathi", ["№", "Sath", "Misol"], [
        ["7", "Amaliy (Application)", "HTTP, FTP, SMTP"], ["6", "Taqdimot (Presentation)", "shifrlash, kodlash"],
        ["5", "Seans (Session)", "aloqa seansi"], ["4", "Transport", "TCP, UDP"], ["3", "Tarmoq (Network)", "IP, marshrutizator"],
        ["2", "Kanal (Data Link)", "Ethernet, MAC, kommutator"], ["1", "Fizik (Physical)", "kabel, signal"],
    ]),
    C("Attestatsiyada diqqat", """
Pochta **yuborish** — SMTP, **qabul qilish** — POP3/IMAP. Internetning asosiy protokoli — **TCP/IP**.
"""),
]

D07 = [
    T("Uzatish vaqti", """
**Vaqt = hajm / tezlik**. Avval birliklarni bir xil qiling: tezlik **bit/s** da bo‘lsa, hajmni ham **bitga** o‘tkazing (1 bayt = 8 bit).

Ikkilik birliklar: 1 Kbayt = 2¹⁰ bayt, 1 Mbayt = 2²⁰ bayt = 2²³ bit. Masalada o‘nlik birlik ko‘rsatilsa (1 Mbit = 10⁶ bit), shunga amal qiling.
"""),
    T("Misollar", """
**1.** Tezlik 2²² bit/s, fayl 3 Mbayt.
3 Mbayt = 3 · 2²³ bit → 3 · 2²³ / 2²² = 3 · 2 = **6 s**.

**2.** Tezlik 40 Mbit/s, fayl 15 Mbayt (o‘nlik birliklar).
15 Mbayt = 120 Mbit → 120 / 40 = **3 s**.

**3.** 1 daqiqada 2²⁴ bit/s tezlikda qancha Mbayt? 60 · 2²⁴ bit = 60 · 2²¹ bayt = 60 · 2 Mbayt = **120 Mbayt**.
"""),
    C("Attestatsiyada diqqat", """
**Bayt va bitni** chalkashtirmang: tezlik odatda bit/s da (Mbit/s), fayl esa baytda. Daraja ko‘rsatkichlarini qo‘shib-ayirish hisobni osonlashtiradi.
"""),
]

if __name__ == "__main__":
    yoz("9.1.1", [("9.1.1.01", D01), ("9.1.1.02", D02), ("9.1.1.03", D03), ("9.1.1.04", D04), ("9.1.1.05", D05),
                  ("9.1.1.06", D06), ("9.1.1.07", D07)])

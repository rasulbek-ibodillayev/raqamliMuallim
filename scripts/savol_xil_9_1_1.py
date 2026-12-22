"""9.1.1 Kompyuter tarmoqlari — moslashtirish va ko'p javobli savollar (uzatish vaqti hisoblanadi)."""
from savol_xil_yordam import K, KX, M, add


def secs(size_mb, speed_mbit):
    """size MB (1 MB = 8 Mbit deb), tezlik Mbit/s → sekund."""
    return size_mb * 8 / speed_mbit


TR = [(10, 8), (25, 10), (100, 20), (6, 16)]
assert len({secs(*x) for x in TR}) == len(TR) and all(float(secs(*x)).is_integer() for x in TR)

QS = {
    "9.1.1.01": [
        M(0, "Voqeani u bilan bog‘liq nom bilan moslashtiring.", [
            ("WWW (Butunjahon o‘rgimchak to‘ri) muallifi", "Tim Berners-Li"), ("Internetning ilk o‘tmishdoshi (1969)", "ARPANET"),
            ("TCP/IP protokollari mualliflari", "Vint Serf va Bob Kan"), ("birinchi elektron pochta yuboruvchi (1971)", "Rey Tomlinson")],
            ["Internet tarixi: ARPANET → TCP/IP → WWW.", "WWW — 1989–1991, CERN."]),
        K(0, "Kompyuter tarmog‘ining afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["resurslardan (printer, disk) birgalikda foydalanish", "ma’lumot almashish", "masofadan aloqa", "kompyuter protsessorini tezlashtirish",
           "elektr energiyasini tejash"], [0, 1, 2],
          ["Tarmoq — kompyuterlarni bog‘lash.", "Protsessor tezligi va elektr tarmoqqa bog‘liq emas."], difficulty="easy"),
    ],
    "9.1.1.02": [
        M(0, "Tarmoq turini misol bilan moslashtiring.", [
            ("PAN (shaxsiy)", "telefon va simsiz quloqchin (Bluetooth)"), ("LAN (lokal)", "maktab kompyuter xonasidagi tarmoq"),
            ("MAN (shahar)", "shahar bo‘ylab tarmoq"), ("WAN (global)", "Internet")],
            ["Tarmoq turi qamrov hududiga qarab ajratiladi.", "PAN < LAN < MAN < WAN."]),
        K(0, "Lokal tarmoq (LAN) haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["bitta bino yoki xona doirasida", "uzatish tezligi yuqori", "kommutator (switch) orqali ulanishi mumkin",
           "qit’alarni bog‘laydi", "faqat sun’iy yo‘ldosh orqali ishlaydi"], [0, 1, 2],
          ["LAN — kichik hudud.", "Qit’alarni bog‘lash — WAN."]),
    ],
    "9.1.1.03": [
        M(0, "Topologiyani tavsifi bilan moslashtiring.", [
            ("yulduz", "barcha kompyuterlar markaziy qurilmaga ulangan"), ("shina", "barcha kompyuterlar bitta umumiy kabelga ulangan"),
            ("halqa", "har kompyuter ikki qo‘shnisiga ulanib, yopiq zanjir hosil qiladi"), ("to‘liq bog‘langan (mesh)", "har kompyuter qolganlarining hammasiga ulangan")],
            ["Topologiya — ulanish sxemasi.", "Yulduz — markaz, shina — bitta kabel, halqa — doira."]),
        KX(0, "6 ta kompyuter to‘liq bog‘langan (har biri qolganlari bilan) topologiyada ulangan. Qaysi tasdiqlar to‘g‘ri? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(f"jami {6 * 5 // 2} ta kabel kerak", True), ("har kompyuterdan 5 ta kabel chiqadi", True), ("bitta kabel uzilsa, tarmoq ishlayveradi", True),
            ("jami 6 ta kabel kerak", False), ("markaziy kommutator kerak", False)],
           ["Kabellar soni n · (n − 1) / 2.", "6 · 5 / 2 = 15."]),
    ],
    "9.1.1.04": [
        M(0, "Tarmoq qurilmasini vazifasi bilan moslashtiring.", [
            ("modem", "raqamli signalni analogga va aksincha o‘giradi"), ("marshrutizator (router)", "turli tarmoqlar o‘rtasida paketlarni yo‘naltiradi"),
            ("kommutator (switch)", "lokal tarmoqdagi kompyuterlarni ulaydi"), ("tarmoq kartasi", "kompyuterni tarmoqqa ulaydigan qurilma"),
            ("kirish nuqtasi (access point)", "simsiz qurilmalarni tarmoqqa ulaydi")],
            ["Har qurilma tarmoqning qaysi qismida ishlashini eslang.", "Modem — signal turini o‘zgartiradi."]),
        K(0, "Qaysilari tarmoq qurilmalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["router", "switch", "tarmoq kartasi", "skaner", "videokarta"], [0, 1, 2],
          ["Tarmoq qurilmalari ma’lumot uzatish bilan shug‘ullanadi.", "Skaner va videokarta — kiritish/chiqarish qurilmalari."]),
    ],
    "9.1.1.05": [
        M(0, "Texnologiyani xossasi bilan moslashtiring.", [
            ("o‘ralgan juftlik (UTP)", "Ethernet uchun mis kabel, RJ-45 ulagichli"), ("optik tola", "yorug‘lik signali, eng yuqori tezlik"),
            ("Wi-Fi", "radio to‘lqinlar orqali simsiz lokal tarmoq"), ("Bluetooth", "qisqa masofadagi simsiz ulanish")],
            ["Simli: mis va optik kabel; simsiz: Wi-Fi, Bluetooth.", "Optik tola — yorug‘lik."]),
        K(0, "Qaysilari simsiz aloqa texnologiyalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Wi-Fi", "Bluetooth", "4G / LTE", "optik tola", "koaksial kabel"], [0, 1, 2],
          ["Simsiz — radio to‘lqinlar.", "Optik va koaksial — kabellar."]),
    ],
    "9.1.1.06": [
        M(0, "Protokolni vazifasi bilan moslashtiring.", [
            ("HTTP", "veb-sahifalarni uzatish"), ("SMTP", "elektron pochta yuborish"), ("POP3", "elektron pochtani qabul qilish"),
            ("FTP", "fayllarni uzatish"), ("DNS", "domen nomini IP-manzilga aylantirish")],
            ["Protokol nomidagi so‘zlarni eslang.", "Mail Transfer — SMTP, File Transfer — FTP."]),
        K(0, "OSI modelining qaysi pog‘onalari bor? Barcha to‘g‘ri javoblarni belgilang.",
          ["fizik", "transport", "amaliy", "grafik", "mantiqiy-arifmetik"], [0, 1, 2],
          ["OSI — 7 pog‘ona: fizik, kanal, tarmoq, transport, seans, taqdimot, amaliy.", "Grafik va mantiqiy-arifmetik — yo‘q."]),
    ],
    "9.1.1.07": [
        M(0, "Fayl hajmi va tarmoq tezligini uzatish vaqti bilan moslashtiring (1 MB = 8 Mbit).",
          [(f"{s} MB, {v} Mbit/s", f"{int(secs(s, v))} s") for s, v in TR],
          ["Vaqt = hajm (bit) / tezlik (bit/s).", "10 MB = 80 Mbit; 80 / 8 = 10 s."]),
        KX(0, "Tezlik 16 Mbit/s. Qaysi fayllar 5 sekunddan kam vaqtda uzatiladi (1 MB = 8 Mbit)? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{s} MB", secs(s, 16) < 5) for s in (4, 6, 9, 10, 12)],
           ["5 s da 16 · 5 = 80 Mbit = 10 MB uzatiladi.", "10 MB dan kichik fayllar ulguradi."]),
    ],
}

if __name__ == "__main__":
    add("9.1.1", QS)

"""2.2.1 Dasturiy ta'minot va operatsion tizim — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, KX, M, add


def defrag(s: str) -> str:
    """Defragmentatsiya: har fayl bo'laklari birinchi uchragan tartibda ketma-ket."""
    order = list(dict.fromkeys(s.split()))
    return " ".join(c for f in order for c in s.split() if c == f)


QS = {
    "2.2.1.01": [
        M(0, "Dasturni u tegishli dasturiy ta’minot sinfi bilan moslashtiring.", [
            ("Windows 11", "tizimli dasturiy ta’minot"), ("Microsoft Excel", "amaliy dasturiy ta’minot"),
            ("Python tarjimoni", "dasturlash vositalari (instrumental)"), ("antivirus", "xizmatchi dastur (utilita)")],
            ["Har dastur nima uchun ishlatilishini eslang.",
             "OT — tizimli; Excel — amaliy; tarjimon — dasturlash vositasi; antivirus — xizmatchi dastur."]),
        K(0, "Qaysilari amaliy dasturiy ta’minotga kiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["Microsoft Word", "grafik muharrir", "brauzer", "operatsion tizim", "drayver"], [0, 1, 2],
          ["Amaliy dastur foydalanuvchining aniq vazifasini bajaradi.", "OT va drayver — tizimli dasturiy ta’minot."], difficulty="easy"),
    ],
    "2.2.1.02": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("operatsion tizim", "kompyuter resurslarini boshqaradi va foydalanuvchi bilan muloqotni ta’minlaydi"),
            ("BIOS", "kompyuter yoqilganda qurilmalarni tekshirib, OTni yuklaydi"),
            ("drayver", "OTga aniq qurilma bilan ishlashni o‘rgatadi"),
            ("autentifikatsiya", "foydalanuvchi shaxsini tekshirish (login va parol)")],
            ["Har tushunchaning asosiy vazifasini ajrating.", "OT — boshqaruv; BIOS — yuklash; drayver — qurilma; autentifikatsiya — shaxsni tekshirish."]),
        K(0, "Qaysilari operatsion tizimlar? Barcha to‘g‘ri javoblarni belgilang.",
          ["Linux", "Android", "macOS", "Google Chrome", "Microsoft Office"], [0, 1, 2],
          ["OT kompyuter yoki qurilmani boshqaradi.", "Chrome — brauzer, Office — amaliy dasturlar to‘plami."], difficulty="easy"),
    ],
    "2.2.1.03": [
        M(0, "Windows interfeysi elementini vazifasi bilan moslashtiring.", [
            ("Vazifalar paneli", "ochiq dasturlar va Pusk tugmasi joylashgan qator"),
            ("Ish stoli", "oynalar ostidagi asosiy ekran maydoni"),
            ("Sarlavha satri", "oyna nomi va yopish, yig‘ish tugmalari"),
            ("Kontekst menyu", "sichqonchaning o‘ng tugmasi bilan ochiladigan menyu")],
            ["Elementlar ekranning qayerida joylashganini eslang.",
             "Vazifalar paneli — pastda; ish stoli — fon; sarlavha — oyna tepasida; kontekst menyu — o‘ng tugma."], difficulty="easy"),
        K(0, "Oyna sarlavha satrida qaysi tugmalar bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["yopish", "yig‘ish (minimallashtirish)", "kattalashtirish / tiklash", "Pusk", "til almashtirish"], [0, 1, 2],
          ["Sarlavha satrining o‘ng yuqori burchagini eslang.", "Pusk va til belgisi — vazifalar panelida."], difficulty="easy"),
    ],
    "2.2.1.04": [
        M(0, "Fayl tizimini u asosan ishlatiladigan joy bilan moslashtiring.", [
            ("NTFS", "Windows ning asosiy diski"), ("FAT32", "eski flesh-disklar (fayl ≤ 4 GB)"),
            ("ext4", "Linux tizimi"), ("APFS", "macOS tizimi")],
            ["Har fayl tizimi qaysi OT bilan bog‘liqligini eslang.", "NTFS — Windows; FAT32 — flesh; ext4 — Linux; APFS — macOS."]),
        K(0, "Diskni to‘liq formatlaganda nima bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["yangi fayl tizimi yaratiladi", "diskdagi ma’lumotlar o‘chadi", "disk ishlatishga tayyorlanadi",
           "disk hajmi ikki baravar oshadi", "fayllar arxivlanadi"], [0, 1, 2],
          ["Formatlash — diskni yangidan tayyorlash.", "Hajm oshmaydi, fayllar saqlanmaydi."]),
    ],
    "2.2.1.05": [
        M(0, "Xizmatchi dasturni vazifasi bilan moslashtiring.", [
            ("defragmentator", "fayl bo‘laklarini diskda ketma-ket joylashtiradi"),
            ("arxivator", "fayllarni siqib, hajmini kichraytiradi"),
            ("antivirus", "zararli dasturlarni topadi va yo‘q qiladi"),
            ("diskni tozalash", "keraksiz vaqtinchalik fayllarni o‘chiradi")],
            ["Har dastur nima bilan ishlashini eslang.", "Bo‘laklar — defragmentator; siqish — arxivator; virus — antivirus."], difficulty="easy"),
        M(0, "Fragmentlangan joylashuvni defragmentatsiyadan keyingi joylashuv bilan moslashtiring "
             "(fayllar birinchi uchragan tartibda joylashadi).",
          [(f"[{s}]", defrag(s)) for s in ("A B A C B", "B A B C A", "C A C B A", "A C B C A")],
          ["Har fayl bo‘laklarini birinchi uchragan tartibda yonma-yon qo‘ying.", "Masalan, [A B A C B] → A A B B C."]),
        K(0, "Qaysilari arxiv fayllarining kengaytmalari? Barcha to‘g‘ri javoblarni belgilang.",
          [".zip", ".rar", ".7z", ".docx", ".exe"], [0, 1, 2],
          ["Arxivatorlar yaratadigan fayllarni eslang.", ".docx — Word hujjati, .exe — dastur."], difficulty="easy"),
    ],
    "2.2.1.06": [
        M(0, "Litsenziya turini tavsifi bilan moslashtiring.", [
            ("freeware", "bepul, lekin kodi yopiq"), ("shareware", "sinov muddatidan keyin pullik"),
            ("open source", "kodi ochiq, o‘zgartirish mumkin"), ("proprietary (tijorat)", "sotib olinadi, kodi yopiq")],
            ["Narx va dastur kodining ochiqligiga qarang.", "Freeware — bepul yopiq; shareware — sinovdan keyin pullik; open source — ochiq."]),
        K(0, "Qaysilari ochiq kodli dasturlar? Barcha to‘g‘ri javoblarni belgilang.",
          ["Linux", "LibreOffice", "Mozilla Firefox", "Microsoft Windows", "Adobe Photoshop"], [0, 1, 2],
          ["Ochiq kodli dasturning manba kodi hammaga ochiq.", "Windows va Photoshop — tijorat, kodi yopiq."]),
    ],
    "2.2.1.07": [
        M(0, "Tezkor tugmalarni bajaradigan amali bilan moslashtiring.", [
            ("Ctrl + C", "nusxa olish"), ("Ctrl + V", "qo‘yish"), ("Ctrl + Z", "oxirgi amalni bekor qilish"),
            ("Ctrl + Y", "bekor qilingan amalni qaytarish"), ("Alt + F4", "faol oynani yopish")],
            ["Eng ko‘p ishlatiladigan tugmalarni eslang.", "C — copy, V — paste, Z — undo, Y — redo, Alt+F4 — yopish."], difficulty="easy"),
        M(0, "Windows tugmalar birikmasini amali bilan moslashtiring.", [
            ("Win + D", "barcha oynalarni yig‘ib, ish stolini ko‘rsatadi"), ("Win + E", "Provodnikni ochadi"),
            ("Win + L", "kompyuterni qulflaydi"), ("Ctrl + Shift + Esc", "Vazifalar dispetcherini ochadi")],
            ["Win tugmasi bilan birikmalarni eslang.", "D — desktop, E — explorer, L — lock."]),
        K(0, "Brauzerda qaysi tugmalar yangi yoki yopilgan varaq bilan ishlaydi? Barcha to‘g‘ri javoblarni belgilang.",
          ["Ctrl + T — yangi varaq", "Ctrl + W — joriy varaqni yopish", "Ctrl + Shift + T — yopilgan varaqni qayta ochish",
           "Ctrl + P — yangi varaq", "Ctrl + S — varaqni yopish"], [0, 1, 2],
          ["T — tab, W — window/varaqni yopish.", "Ctrl+P — chop etish, Ctrl+S — saqlash."]),
    ],
}

if __name__ == "__main__":
    add("2.2.1", QS)

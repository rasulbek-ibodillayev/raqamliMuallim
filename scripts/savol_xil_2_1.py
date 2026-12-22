"""2.1 Kompyuter arxitekturasi va qurilmalari — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, KX, M, add

# 2.1.09: jarayon → (davomiylik, oldin tugashi kerak bo'lganlar); eng erta tugash vaqti
JOBS = {"A": (4, ()), "B": (3, ()), "C": (2, ("A",)), "D": (5, ("B", "C")), "E": (1, ("B",))}


def end(name):
    d, deps = JOBS[name]
    return d + max((end(x) for x in deps), default=0)


JOBS_TEXT = "; ".join(f"{n} — {d} ms ({'mustaqil' if not deps else ', '.join(deps) + ' tugagach'})" for n, (d, deps) in JOBS.items())

QS = {
    "2.1.01": [
        M(0, "Fon Neyman arxitekturasidagi qurilmani vazifasi bilan moslashtiring.", [
            ("arifmetik-mantiqiy qurilma (AMQ)", "hisoblash va mantiqiy amallarni bajaradi"),
            ("boshqarish qurilmasi", "buyruqlarni o‘qib, qurilmalar ishini muvofiqlashtiradi"),
            ("xotira", "dastur va ma’lumotlarni saqlaydi"),
            ("kiritish-chiqarish qurilmalari", "axborotni kiritadi va natijani chiqaradi")],
            ["Fon Neyman sxemasi: AMQ, boshqarish qurilmasi, xotira, kiritish va chiqarish.",
             "AMQ va boshqarish qurilmasi birgalikda protsessorni tashkil etadi."]),
        K(0, "Qaysilari fon Neyman tamoyillariga kiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["dastur ma’lumotlar bilan birga xotirada saqlanadi", "axborot ikkilik kodda ifodalanadi",
           "buyruqlar ketma-ket bajariladi", "har bir dastur alohida protsessorda ishlaydi", "xotiraga faqat bir marta yoziladi"], [0, 1, 2],
          ["Asosiy tamoyillar: ikkilik kodlash, dastur xotirada saqlanishi, buyruqlarning ketma-ket bajarilishi, xotira manzillanishi.",
           "Har dastur uchun alohida protsessor va bir marta yoziladigan xotira — tamoyil emas."]),
    ],
    "2.1.02": [
        M(0, "Sistemali blok qismini vazifasi bilan moslashtiring.", [
            ("ona (tizim) plata", "barcha ichki qurilmalarni tutashtiradi"), ("ta’minot bloki", "qurilmalarni kerakli kuchlanish bilan ta’minlaydi"),
            ("sovutgich (kuler)", "protsessor va qurilmalarni sovutadi"), ("videokarta", "tasvirni hosil qilib monitorga uzatadi")],
            ["Har qismning asosiy ishini eslang.", "Ona plata — bog‘lovchi; ta’minot bloki — tok; kuler — sovutish; videokarta — tasvir."], difficulty="easy"),
        K(0, "Qaysi qurilmalar odatda sistemali blok ichida joylashadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["protsessor", "operativ xotira", "qattiq disk", "monitor", "klaviatura"], [0, 1, 2],
          ["Sistemali blok ichida: ona plata, protsessor, operativ xotira, disklar, ta’minot bloki.",
           "Monitor va klaviatura — tashqi (periferik) qurilmalar."], difficulty="easy"),
    ],
    "2.1.03": [
        M(0, "Protsessor xarakteristikasini ma’nosi bilan moslashtiring.", [
            ("takt chastotasi", "bir sekunddagi taktlar soni (GHz)"), ("razryadliligi", "bir vaqtda ishlov beriladigan bitlar soni"),
            ("kesh xotira", "protsessor ichidagi tezkor oraliq xotira"), ("yadrolar soni", "parallel bajariladigan hisoblash bloklari soni")],
            ["Har xarakteristika protsessor tezligiga qanday ta’sir qilishini eslang.",
             "Chastota — taktlar, razryad — bitlar, kesh — tezkor xotira, yadro — parallel ishlash."]),
        K(0, "Qaysilari protsessor xarakteristikalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["takt chastotasi", "razryadliligi", "kesh xotira hajmi", "ekran diagonali", "chop etish tezligi"], [0, 1, 2],
          ["Protsessor: chastota, razryad, kesh, yadrolar soni.", "Diagonal — monitor, chop etish tezligi — printer xarakteristikasi."],
          difficulty="easy"),
    ],
    "2.1.04": [
        M(0, "Xotira turini xossasi bilan moslashtiring.", [
            ("operativ xotira (RAM)", "tok o‘chsa ma’lumot yo‘qoladi"), ("doimiy xotira (ROM)", "BIOS saqlanadi, faqat o‘qiladi"),
            ("kesh xotira", "protsessor va RAM orasidagi eng tezkor xotira"), ("qattiq disk", "fayllar uzoq muddat saqlanadi")],
            ["Xotiralarni tezligi va saqlash muddati bo‘yicha ajrating.", "RAM — vaqtinchalik, ROM — BIOS, kesh — eng tez, disk — fayllar."]),
        K(0, "Qaysilari tashqi (uzoq muddatli) xotira qurilmalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["qattiq disk (HDD)", "SSD", "flesh-disk", "operativ xotira", "protsessor registrlari"], [0, 1, 2],
          ["Tashqi xotira tok o‘chganda ham ma’lumotni saqlaydi.", "Operativ xotira va registrlar — ichki, vaqtinchalik."], difficulty="easy"),
    ],
    "2.1.05": [
        M(0, "Klaviatura tugmasini vazifasi bilan moslashtiring.", [
            ("Delete", "kursordan o‘ngdagi belgini o‘chiradi"), ("Backspace", "kursordan chapdagi belgini o‘chiradi"),
            ("Caps Lock", "bosh harflar rejimini yoqadi"), ("Esc", "joriy amalni bekor qiladi")],
            ["O‘chirish tugmalarini yo‘nalishi bo‘yicha ajrating.", "Delete — o‘ngdagi, Backspace — chapdagi; Caps Lock — bosh harf; Esc — bekor qilish."],
            difficulty="easy"),
        K(0, "Qaysilari kiritish qurilmalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["skaner", "sichqoncha", "mikrofon", "printer", "monitor"], [0, 1, 2],
          ["Kiritish qurilmasi axborotni kompyuterga uzatadi.", "Printer va monitor — chiqarish qurilmalari."], difficulty="easy"),
    ],
    "2.1.06": [
        M(0, "Chiqarish qurilmasini u beradigan natija bilan moslashtiring.", [
            ("monitor", "tasvir ekranda"), ("printer", "matn va rasm qog‘ozda"), ("karnay (kolonka)", "tovush"),
            ("plotter", "katta formatdagi chizmalar")],
            ["Har qurilma natijani qaysi ko‘rinishda berishini eslang.", "Monitor — ekran, printer — qog‘oz, karnay — tovush, plotter — chizma."],
            difficulty="easy"),
        K(0, "Qaysilari faqat chiqarish qurilmalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["proyektor", "printer", "karnay", "sensorli ekran", "skaner"], [0, 1, 2],
          ["Faqat chiqarish — axborotni faqat foydalanuvchiga beradi.", "Sensorli ekran — ham kiritish, ham chiqarish; skaner — kiritish."]),
    ],
    "2.1.07": [
        M(0, "Port yoki interfeysni unga ulanadigan qurilma bilan moslashtiring.", [
            ("RJ-45", "tarmoq kabeli (Ethernet)"), ("HDMI", "monitor yoki televizor (tasvir va tovush)"),
            ("USB", "flesh-disk, sichqoncha, klaviatura"), ("3,5 mm audio", "quloqchin yoki karnay")],
            ["Port shakli va vazifasini eslang.", "RJ-45 — tarmoq; HDMI — raqamli tasvir va tovush; USB — universal; 3,5 mm — audio."],
            difficulty="easy"),
        K(0, "Qaysilari simsiz ulanish texnologiyalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Wi-Fi", "Bluetooth", "NFC", "HDMI", "RJ-45"], [0, 1, 2],
          ["Simsiz texnologiyalar radio to‘lqinlardan foydalanadi.", "HDMI va RJ-45 — kabel bilan ulanadi."], difficulty="easy"),
    ],
    "2.1.08": [
        M(0, "Tavsifni qurilma bilan moslashtiring.", [
            ("«Tasvirlarni qayta ishlaydi va monitorga uzatadi»", "videokarta"),
            ("«Kompyuterni tarmoqqa ulaydi»", "tarmoq kartasi"),
            ("«Dastur buyruqlarini bajaradi va hisoblaydi»", "protsessor"),
            ("«Ishlayotgan dastur va ma’lumotlarni vaqtincha saqlaydi»", "operativ xotira")],
            ["Tavsifdagi kalit so‘zni toping: tasvir, tarmoq, hisoblash, vaqtincha saqlash.", "Har kalit so‘z bitta qurilmaga mos keladi."]),
        K(0, "Qaysi qurilmalar ham kiritish, ham chiqarish vazifasini bajaradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["sensorli ekran", "modem", "garnitura (quloqchin va mikrofon)", "skaner", "proyektor"], [0, 1, 2],
          ["Ikkala yo‘nalishda axborot almashadigan qurilmalarni tanlang.", "Skaner — faqat kiritish, proyektor — faqat chiqarish."]),
    ],
    "2.1.09": [
        M(0, f"Jarayonlar parallel bajarilishi mumkin: {JOBS_TEXT}. Jarayonni u eng erta tugaydigan vaqt bilan moslashtiring.",
          [(n, f"{end(n)} ms") for n in ("A", "B", "C", "D")],
          ["Mustaqil jarayon 0 dan boshlanadi; bog‘liq jarayon kutayotganlarining eng kechi tugagach boshlanadi.",
           "A = 4, B = 3; C = 4 + 2 = 6; D = max(3, 6) + 5 = 11."]),
        KX(0, f"Jarayonlar: {JOBS_TEXT}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"hammasi eng kamida {max(end(n) for n in JOBS)} ms da tugaydi", True), ("D jarayoni 6-ms da boshlanadi", end("D") - 5 == 6),
            ("E jarayoni 3-ms da boshlanadi", end("E") - 1 == 3), ("C jarayoni 3-ms da boshlanadi", end("C") - 2 == 3),
            (f"hammasi eng kamida {sum(d for d, _ in JOBS.values())} ms da tugaydi", False)],
           ["Har jarayonning boshlanish vaqti — kutayotgan jarayonlar tugash vaqtlarining eng kattasi.",
            "C — A tugagach (4-ms), D — C tugagach (6-ms), E — B tugagach (3-ms); hammasi — 11 ms, yig‘indi (15) emas."]),
    ],
    "2.1.10": [
        M(0, "Kompyuter avlodini element bazasi bilan moslashtiring.", [
            ("I avlod", "elektron lampalar"), ("II avlod", "tranzistorlar"), ("III avlod", "integral sxemalar"),
            ("IV avlod", "katta integral sxemalar (mikroprotsessorlar)")],
            ["Avlodlar element bazasi bilan farqlanadi.", "Lampa → tranzistor → integral sxema → mikroprotsessor."], difficulty="easy"),
        K(0, "To‘rtinchi avlod kompyuterlarining belgilarini belgilang (barcha to‘g‘ri javoblarni).",
          ["mikroprotsessorlar asosida", "shaxsiy kompyuterlar paydo bo‘ldi", "katta integral sxemalar ishlatildi",
           "elektron lampalar asosida", "perfokarta yagona kiritish vositasi"], [0, 1, 2],
          ["IV avlod — katta integral sxemalar, mikroprotsessor va shaxsiy kompyuterlar.", "Lampalar — I avlod belgisi."]),
    ],
}

if __name__ == "__main__":
    add("2.1", QS)

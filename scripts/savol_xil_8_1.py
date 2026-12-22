"""8.1 Kompyuter grafikasi va multimedia — moslashtirish va ko'p javobli savollar (o'lcham va hajm hisoblanadi)."""
from savol_xil_yordam import K, KX, M, add


def px(inch, dpi):
    return inch * dpi


def kb(w, h, bits):
    return w * h * bits // 8 // 1024


IMG = [(1024, 768, 8), (512, 512, 16), (640, 480, 24), (1024, 512, 4)]
assert len({kb(*x) for x in IMG}) == len(IMG) and all(x[0] * x[1] * x[2] % (8 * 1024) == 0 for x in IMG)

QS = {
    "8.1.01": [
        M(0, "Grafika turini xossasi bilan moslashtiring.", [
            ("rastr grafika", "nuqtalardan (piksellardan) iborat, kattalashtirilsa sifati yomonlashadi"),
            ("vektor grafika", "geometrik shakllar va formulalar bilan tasvirlanadi, sifat yo‘qolmaydi"),
            ("fraktal grafika", "o‘z-o‘ziga o‘xshash tasvirlar formulalar bilan quriladi"), ("uch o‘lchamli (3D) grafika", "fazoviy modellar va ularning proyeksiyasi")],
            ["Rastr — piksel, vektor — formula.", "Fraktal — o‘z-o‘ziga o‘xshashlik."]),
        K(0, "Vektor grafikaning afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["kattalashtirilsa sifat yo‘qolmaydi", "fayl hajmi odatda kichik", "shakllarni alohida tahrirlash oson",
           "fotosuratlarni aniq tasvirlaydi", "har bir pikselni alohida tahrirlash mumkin"], [0, 1, 2],
          ["Vektor tasvir formulalar bilan saqlanadi.", "Fotosurat va piksel tahriri — rastr grafikaning kuchli tomoni."]),
    ],
    "8.1.02": [
        M(0, "Grafik fayl formatini xossasi bilan moslashtiring.", [
            (".jpg", "fotosuratlar uchun yo‘qotishli siqish"), (".png", "shaffof fonli, yo‘qotishsiz siqish"), (".gif", "oddiy animatsiya, 256 rang"),
            (".svg", "veb uchun vektor format"), (".psd", "Photoshop qatlamlari bilan")],
            ["Har format nima uchun yaratilganini eslang.", "svg — vektor, psd — Photoshop."]),
        K(0, "Qaysilari vektor grafik formatlari? Barcha to‘g‘ri javoblarni belgilang.",
          [".svg", ".cdr", ".ai", ".bmp", ".jpg"], [0, 1, 2],
          ["svg — veb, cdr — CorelDRAW, ai — Illustrator.", "bmp va jpg — rastr formatlari."]),
    ],
    "8.1.03": [
        M(0, "Rang modelini ishlatilish sohasi bilan moslashtiring.", [
            ("RGB", "ekranda tasvirlash (qizil, yashil, ko‘k)"), ("CMYK", "bosmaxonada chop etish"), ("HSB", "rang tusi, to‘yinganlik, yorqinlik"),
            ("Grayscale", "kulrang tuslar")],
            ["RGB — nur (qo‘shiluvchi), CMYK — bo‘yoq (ayiriluvchi).", "HSB — inson qabul qilishiga yaqin model."]),
        KX(0, "RGB modelida qaysi ranglar to‘g‘ri yozilgan? Barcha to‘g‘ri javoblarni belgilang.",
           [("(255, 0, 0) — qizil", True), ("(255, 255, 255) — oq", True), ("(0, 0, 0) — qora", True), ("(0, 255, 0) — ko‘k", False),
            ("(255, 255, 0) — binafsha", False)],
           ["Tartib: R (qizil), G (yashil), B (ko‘k).", "(0, 255, 0) — yashil, (255, 255, 0) — sariq."]),
    ],
    "8.1.04": [
        M(0, "Rasm 300 dpi da skanerlandi. Rasm o‘lchamini piksellardagi kengligi bilan moslashtiring (1 dyuym = 2,54 sm).",
          [(f"{w} dyuym kenglikdagi rasm", f"{px(w, 300)} piksel") for w in (2, 3, 4, 5)],
          ["Piksellar soni = dyuymlar × dpi.", "3 dyuym × 300 = 900 piksel."]),
        M(0, "Rastr tasvir o‘lchami va rang chuqurligini (bit/piksel) fayl hajmi bilan moslashtiring (siqishsiz).",
          [(f"{w}×{h}, {b} bit", f"{kb(w, h, b)} KB") for w, h, b in IMG],
          ["Hajm = kenglik × balandlik × bit / 8 bayt.", "1 KB = 1024 bayt."]),
        KX(0, "Rasm bosma uchun tayyorlanmoqda. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("bosma uchun 300 dpi tavsiya etiladi", True), ("ekran uchun 72–96 dpi yetarli", True), ("dpi oshsa, piksellar soni oshadi", True),
            ("dpi oshsa, fayl hajmi kamayadi", False), ("bosma uchun 72 dpi eng yaxshi", False)],
           ["dpi — dyuymdagi nuqtalar soni.", "Ko‘proq nuqta — sifat yuqori, hajm katta."]),
    ],
    "8.1.05": [
        M(0, "Dasturni vazifasi bilan moslashtiring.", [
            ("Adobe Photoshop", "rastr tasvirlarni tahrirlash"), ("CorelDRAW", "vektor grafika"), ("AutoCAD", "muhandislik chizmalari"),
            ("Blender", "3D modellashtirish va animatsiya"), ("Adobe Premiere Pro", "video montaj")],
            ["Har dastur qaysi turdagi ish uchun ekanini eslang.", "AutoCAD — chizma, Blender — 3D."]),
        K(0, "Qaysi dasturlar vektor grafika bilan ishlaydi? Barcha to‘g‘ri javoblarni belgilang.",
          ["CorelDRAW", "Adobe Illustrator", "Inkscape", "Paint", "Adobe Photoshop (asosiy vazifasi)"], [0, 1, 2],
          ["Vektor muharrirlar: CorelDRAW, Illustrator, Inkscape.", "Paint va Photoshop — rastr muharrirlari."]),
    ],
    "8.1.06": [
        M(0, "Multimedia tushunchasini ta’rifi bilan moslashtiring.", [
            ("bitreyt", "sekundiga uzatiladigan bitlar soni"), ("pleylist", "ijro ro‘yxati"), ("kadr", "videodagi alohida tasvir"),
            ("FPS", "sekunddagi kadrlar soni"), ("diskretlash chastotasi", "sekundda olinadigan tovush o‘lchovlari soni")],
            ["Bit — ma’lumot, kadr — tasvir.", "FPS — frames per second."]),
        K(0, "Qaysilari audio fayl formatlari? Barcha to‘g‘ri javoblarni belgilang.",
          [".mp3", ".wav", ".flac", ".mp4", ".avi"], [0, 1, 2],
          ["mp3 — siqilgan, wav — siqilmagan, flac — yo‘qotishsiz siqilgan.", "mp4 va avi — video formatlari."]),
    ],
}

if __name__ == "__main__":
    add("8.1", QS)

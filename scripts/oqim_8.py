"""8.1 «Kompyuter grafikasi va multimedia», 8.2 «Paint / Paint.NET», 8.3 «Photoshop» dars oqimlari:
app/content/oqim/8.1.json, 8.2.json, 8.3.json (uchala mavzu bitta skriptda — bilim turlari).

Haqiqiy savollar (08.12 tahlili: 8.1 — 14, 8.2 — 13, 8.3 — 25; ko'pi tezkor tugmalar va menyular). Rasmli savollar matnli
«Attestatsiyaga o'xshash savol». Hajm hisoblari kod bilan.
Ishga tushirish: .venv/Scripts/python scripts/oqim_8.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402
from oqim_yordam import SQ as _SQ  # noqa: E402


def SQ(text, right, wrong, why, d="easy"):
    """Javob ≤ 3 belgi bo'lsa (PSD, GIF, RGB) — variantlarga «formati»/«modeli» qo'shiladi (yopiq savol qoladi)."""
    if len(right) <= 3:
        suf = (" modeli" if right in ("RGB", "Lab") else " rang" if right in ("oq", "qora") else " tugmasi" if right in ("Alt", "Tab") else " formati")
        return _SQ(text, right + suf, [w + suf for w in wrong], why, d)
    return _SQ(text, right, wrong, why, d)

# ================= 8.1 =================
g01 = bilim("Grafika turlari",
            "Kompyuter grafikasi turlari: rastr (piksellar to‘ri; fotosuratlar; kattalashtirilsa «zinapoya» effekti; Paint, Photoshop), vektor (geometrik "
            "figuralar formulalari; logotip, chizma; sifat yo‘qotmasdan masshtablanadi; CorelDRAW, Illustrator, Inkscape), fraktal (matematik formula — "
            "o‘z-o‘ziga o‘xshash shakllar; daraxt, qor parchasi; Apophysis, Fractint), uch o‘lchamli 3D (Blender, 3ds Max). Rastr hajmi o‘lcham va rang "
            "chuqurligiga bog‘liq, vektor hajmi — obyektlar soniga.",
            Q("Matematik formula asosida o‘z-o‘ziga o‘xshash tasvir yaratiladigan grafika?", ["fraktal", "rastr", "vektor", "3D"], 0, "To‘g‘ri: fraktal."),
            ["Piksel — rastr; formula-figura — vektor; o‘z-o‘ziga o‘xshash — fraktal.", "Masshtabda sifat yo‘qolmasa — vektor.", "Dasturlar: Photoshop — rastr, CorelDRAW — vektor."],
            [SQ("Kattalashtirilganda sifati yomonlashadigan grafika?", "rastr grafika", ["vektor grafika", "fraktal grafika", "3D model"], "Piksellar ko‘rinadi."),
             SQ("Logotip uchun qulay grafika turi?", "vektor grafika", ["rastr grafika", "fotosurat", "skaner tasviri"], "Masshtablanadi."),
             SQ("CorelDRAW qanday muharrir?", "vektor grafik muharrir", ["rastr muharrir", "matn muharriri", "audio muharrir"], "Vector."),
             SQ("Fotosurat qanday grafikaga kiradi?", "rastr", ["vektor", "fraktal", "matnli"], "Pixels."),
             SQ("Fraktal grafikaga misol?", "qor parchasi (Kox egri chizig‘i)", ["fotosurat", "logotip", "jadval"], "Self-similar."),
             SQ("Vektor tasvir hajmi nimaga bog‘liq?", "obyektlar soni va murakkabligiga", ["piksellar soniga", "rang chuqurligiga faqat", "monitor o‘lchamiga"], "Vector size.", "medium"),
             SQ("Blender qanday dastur?", "3D modellashtirish dasturi", ["rastr muharrir", "matn muharriri", "brauzer"], "3D."),
             SQ("Rastr tasvirning eng kichik elementi?", "piksel", ["vektor", "kontur", "qatlam"], "Pixel."),
             SQ("Inkscape qanday muharrir?", "vektor (ochiq kodli)", ["rastr", "audio", "video"], "Vector, SVG.", "medium"),
             SQ("Qaysi grafika turida tasvir nuqtalardan emas, chiziq va figuralardan iborat?", "vektor", ["rastr", "skaner", "fotosurat"], "Vector."),
             SQ("Rastr tasvirni vektorga aylantirish nima deyiladi?", "trassirovka (vektorlashtirish)", ["rasterizatsiya", "siqish", "skanerlash"], "Tracing.", "hard")])

g02 = bilim("Grafik fayl formatlari",
            "Rastr formatlar: BMP (siqilmagan, katta hajm), JPEG/JPG (yo‘qotishli siqish — fotosuratlar), PNG (yo‘qotishsiz, shaffoflik), GIF (256 rang, "
            "animatsiya, shaffoflik), TIFF (poligrafiya, yuqori sifat), PSD (Photoshop qatlamlari bilan), PDN (Paint.NET). Vektor: SVG (veb), CDR (CorelDRAW), "
            "AI (Illustrator), EPS, WMF. Animatsiya — GIF; shaffof fon — PNG yoki GIF.",
            Q("Animatsiyani qo‘llab-quvvatlovchi rastr format?", ["GIF", "BMP", "JPEG", "TIFF"], 0, "To‘g‘ri: GIF."),
            ["Fotosurat — JPEG; shaffof — PNG; animatsiya — GIF.", "Qatlamlar bilan: PSD (Photoshop), PDN (Paint.NET).", "Vektor: SVG, CDR, AI, EPS."],
            [SQ("Photoshop o‘z formatida qatlamlarni saqlaydi. Bu format?", "PSD", ["PNG", "JPEG", "BMP"], "Photoshop Document."),
             SQ("Fotosuratlar uchun keng tarqalgan siqilgan format?", "JPEG", ["BMP", "PSD", "CDR"], "Lossy."),
             SQ("Shaffof fonli logotip saqlash uchun rastr format?", "PNG", ["JPEG", "BMP", "TIFF (siqilmagan)"], "Transparency."),
             SQ("Veb uchun vektor format?", "SVG", ["BMP", "GIF", "JPEG"], "Scalable Vector Graphics."),
             SQ("CorelDRAW fayl kengaytmasi?", "CDR", ["PSD", "AI", "PDN"], "Corel."),
             SQ("Siqilmagan, katta hajmli rastr format?", "BMP", ["JPEG", "PNG", "GIF"], "Bitmap."),
             SQ("GIF formatida nechta rang bo‘lishi mumkin?", "256 tagacha", ["16 million", "2 ta", "cheksiz"], "8 bit."),
             SQ("Paint.NET loyiha fayli kengaytmasi?", "PDN", ["PSD", "CDR", "SVG"], "Paint.NET."),
             SQ("Poligrafiya uchun yuqori sifatli rastr format?", "TIFF", ["GIF", "BMP (veb)", "ICO"], "TIFF."),
             SQ("JPEG siqishining xususiyati?", "yo‘qotishli (ba’zi ma’lumot yo‘qoladi)", ["yo‘qotishsiz", "siqmaydi", "faqat matnni siqadi"], "Lossy.", "medium"),
             SQ("Qaysi formatlar vektor?", "SVG, CDR, AI", ["JPEG, PNG, GIF", "BMP, TIFF, PSD", "MP3, WAV, OGG"], "Vector set.", "medium")])

g03 = bilim("Rang modellari",
            "Rang modellari: RGB (Red, Green, Blue — additiv, ekranlar; hammasi to‘liq — oq), CMYK (Cyan, Magenta, Yellow, blacK — subtraktiv, bosma/printer; "
            "hammasi — qora), HSB/HSV (Hue — ton, Saturation — to‘yinganlik, Brightness — yorqinlik; rassomlar uchun qulay), Lab (L — yorqinlik, a, b — "
            "rang o‘qlari; qurilmaga bog‘liq emas), Grayscale (kulrang). Indekslangan rang — palitra (GIF).",
            Q("Printerda ishlatiladigan rang modeli?", ["CMYK", "RGB", "HSB", "Lab"], 0, "To‘g‘ri: bosma — CMYK."),
            ["Ekran — RGB (qo‘shiladi); bosma — CMYK (ayiriladi).", "HSB — ton, to‘yinganlik, yorqinlik.", "Lab — qurilmadan mustaqil."],
            [SQ("Rang modellari to‘g‘ri berilgan qator?", "RGB, CMYK, HSB, Lab", ["RED, GREEN, BLUE", "RGH, CMK, HSB, Lab", "RGB, BLACK, CMYK, Lab"], "Standart modellar."),
             SQ("Monitor qaysi modelda ishlaydi?", "RGB", ["CMYK", "Lab (faqat)", "Grayscale"], "Light."),
             SQ("CMYK dagi K nimani bildiradi?", "qora (Key/blacK)", ["ko‘k", "qizil", "kulrang"], "Black."),
             SQ("RGB da uchala tashkil etuvchi maksimal bo‘lsa qanday rang?", "oq", ["qora", "kulrang", "sariq"], "Additiv."),
             SQ("HSB modelidagi H nima?", "rang toni (Hue)", ["yorqinlik", "to‘yinganlik", "shaffoflik"], "Hue."),
             SQ("Qurilmaga bog‘liq bo‘lmagan rang modeli?", "Lab", ["RGB", "CMYK", "Indexed"], "Device-independent.", "medium"),
             SQ("RGB nega additiv model deyiladi?", "ranglar nur sifatida qo‘shiladi", ["ranglar ayiriladi", "faqat qora-oq", "bo‘yoq ishlatiladi"], "Additive.", "medium"),
             SQ("Qizil + yashil (RGB) qanday rang beradi?", "sariq", ["ko‘k", "binafsha", "qora"], "R + G = Y."),
             SQ("CMYK da C nima?", "havorang (Cyan)", ["qizil", "qora", "yashil"], "Cyan."),
             SQ("Faqat kulrang tuslardan iborat rejim?", "Grayscale", ["CMYK", "RGB", "Lab"], "Gray."),
             SQ("Palitraga asoslangan rejim (GIF)?", "indekslangan rang", ["Lab", "CMYK", "HSB"], "Indexed.", "medium")])


def scan_bytes(wcm, hcm, dpi, colors, inch=2.5):
    px = round(wcm / inch * dpi) * round(hcm / inch * dpi)
    i = (colors - 1).bit_length()
    return px * i // 8


g04 = tur("Ruxsat (dpi) va tasvir sifati", "hisob", [
    T("dpi va piksellar",
      "Ruxsat (piksel zichligi) — dpi/ppi: dyuymdagi nuqtalar soni; ekran uchun 72–96 ppi, bosma uchun 300 dpi. Piksellar = o‘lcham (dyuym) · dpi; "
      "1 dyuym = 2,54 sm (masalada 2,5 deb berilishi mumkin). Hajm = piksellar · rang chuqurligi. Ruxsat oshsa — sifat va hajm ortadi. Testda tez "
      "yo‘l: avval dyuymga o‘tkazing, keyin dpi ga ko‘paytiring."),
    Q("Piksel zichligi qaysi birlikda?", ["dpi (ppi)", "GHz", "bit/s", "Hz"], 0, "To‘g‘ri: dots per inch."),
], [M("Hajm", ["sm → dyuym.", "Piksellar = dyuym · dpi (eni va bo‘yi).", "Hajm = piksellar · i (bit) : 8."])],
    [O("10 × 15 sm tasvir, 150 dpi (1 dyuym = 2,5 sm), 8 rang. Hajmi necha bayt?", scan_bytes(10, 15, 150, 8), ["600 × 900 piksel, 3 bit.", f"{scan_bytes(10, 15, 150, 8)} bayt."], "hard"),
     O("2 × 3 dyuym rasm 300 dpi da skanerlandi. Nechta piksel?", 600 * 900, ["600 × 900 = 540 000."], "medium"),
     O("Rasm 4 × 6 dyuym, 100 dpi, 256 rang. Hajmi necha bayt?", 400 * 600, ["400 × 600 piksel, 8 bit = 1 bayt.", "240 000 bayt."], "medium"),
     SQ("Bosma uchun tavsiya etiladigan ruxsat?", "300 dpi", ["10 dpi", "72 dpi", "3000 dpi"], "Print.", "easy"),
     SQ("Ruxsat 2 marta oshsa piksellar soni?", "4 marta ortadi", ["2 marta ortadi", "o‘zgarmaydi", "2 marta kamayadi"], "Eni va bo‘yi ham 2 marta.", "medium"),
     O("Ekran 1920 × 1080 piksel. Jami necha piksel?", 1920 * 1080, ["1920 · 1080 = 2 073 600."], "easy"),
     O("Tasvir 800 × 600, 24 bit. Hajmi necha Kbayt (1 Kbayt = 1024 bayt; butun qismi)?", 800 * 600 * 3 // 1024, ["1 440 000 bayt.", "1 440 000 / 1024 ≈ 1406."], "medium"),
     SQ("dpi qisqartmasi nimani bildiradi?", "dyuymdagi nuqtalar soni", ["sekunddagi kadrlar", "bitdagi ranglar", "pikseldagi bitlar"], "dots per inch."),
     O("5 × 5 sm tasvir 200 dpi (1 dyuym = 2,5 sm). Nechta piksel?", 400 * 400, ["2 dyuym · 200 = 400.", "400 × 400 = 160 000."], "medium"),
     SQ("Monitor uchun odatiy ruxsat?", "72–96 ppi", ["1200 dpi", "3 dpi", "10 000 dpi"], "Screen.", "easy"),
     O("Rasm 3 × 2 dyuym, 600 dpi, 1 bit (oq-qora). Hajmi necha bayt?", 1800 * 1200 // 8, ["1800 × 1200 piksel, 1 bit.", "2 160 000 bit = 270 000 bayt."], "hard")])

g05 = bilim("Grafik va animatsiya dasturlari",
            "Rastr muharrirlar: Paint, Paint.NET, Adobe Photoshop, GIMP (bepul), Krita. Vektor: CorelDRAW, Adobe Illustrator, Inkscape. 3D: Blender, 3ds Max, "
            "Maya, SketchUp. Chizma/muhandislik: AutoCAD, KOMPAS. Animatsiya: Pencil2D (kadrma-kadr), Adobe Animate, Synfig. Fraktal: Apophysis, Fractint. "
            "Kadrma-kadr animatsiyada har kadr alohida chiziladi; kadrlar soni / fps = davomiylik.",
            Q("Bepul ochiq kodli rastr muharrir?", ["GIMP", "Photoshop", "CorelDRAW", "AutoCAD"], 0, "To‘g‘ri: GIMP."),
            ["Rastr: Paint, Photoshop, GIMP; vektor: CorelDRAW, Illustrator, Inkscape.", "3D: Blender; chizma: AutoCAD.", "Animatsiya: Pencil2D, Animate."],
            [SQ("Muhandislik chizmalari dasturi?", "AutoCAD", ["Paint", "Audacity", "PowerPoint"], "CAD."),
             SQ("Kadrma-kadr 2D animatsiya uchun bepul dastur?", "Pencil2D", ["Excel", "AutoCAD", "Audacity"], "2D animation."),
             SQ("Adobe Illustrator qanday muharrir?", "vektor", ["rastr", "audio", "video"], "Vector."),
             O("Animatsiya 12 kadr/s, 60 kadr. Davomiyligi necha soniya?", 5, ["60 / 12 = 5."], "easy"),
             O("GENIUS so‘zi animatsiyasi: har harf 4 kadrda yoziladi, harflar orasida 3 ta bo‘sh kadr (oxirgisidan keyin yo‘q). Jami kadrlar?", 6 * 4 + 5 * 3,
               ["6 harf · 4 = 24.", "5 oraliq · 3 = 15.", "Jami 39."], "hard"),
             SQ("Qaysi dastur 3D modellashtirish uchun?", "Blender", ["Paint", "Word", "Notepad"], "3D."),
             SQ("Fraktal tasvirlar yaratish dasturi?", "Apophysis", ["Excel", "Audacity", "Word"], "Fractals.", "medium"),
             SQ("Photoshop qaysi kompaniya mahsuloti?", "Adobe", ["Microsoft", "Corel", "Autodesk"], "Adobe."),
             SQ("Krita qanday dastur?", "raqamli rasm chizish (rastr) dasturi", ["vektor CAD", "audio muharrir", "MBBT"], "Painting.", "medium"),
             SQ("SketchUp qanday dastur?", "3D modellashtirish (arxitektura)", ["matn muharriri", "rastr filtr", "audio"], "3D.", "medium"),
             O("Animatsiya 24 kadr/s da 3 soniya. Nechta kadr kerak?", 72, ["24 · 3 = 72."], "easy")])

g06 = bilim("Multimedia: audio va video",
            "Multimedia — matn, tovush, tasvir, video va animatsiyaning birlashuvi. Audio formatlar: WAV (siqilmagan), MP3, AAC, OGG (siqilgan), FLAC (yo‘qotishsiz), "
            "MIDI (notalar). Video: MP4, AVI, MKV, MOV, WMV. Atamalar: bitreyt — bir sekunddagi bitlar; kadr — alohida tasvir; fps — sekundiga kadrlar; "
            "pleylist — ijro ro‘yxati; subtitr — video mazmunini ifodalovchi matn; kodek — siqish/ochish algoritmi. Dasturlar: Audacity (audio), Movavi, "
            "DaVinci Resolve, Shotcut (video), Bandicam/OBS (ekranni yozish). Video tahrirda fragment o‘chirish: boshini kesish → oxirini kesish → belgilash → Delete.",
            Q("Videoning asl tili yoki tarjimasidagi mazmunini ifodalovchi matn?", ["subtitr", "pleylist", "kodek", "bitreyt"], 0, "To‘g‘ri: subtitr."),
            ["Bitreyt — sekunddagi bitlar; kadr — tasvir; pleylist — ro‘yxat.", "Audacity — audio; Movavi/Shotcut — video; OBS/Bandicam — ekran yozish.", "Kodek — siqish algoritmi."],
            [SQ("Moslang: 1) Bitreyt 2) Pleylist 3) Kadr; a) ijro ro‘yxati b) alohida tasvir c) sekunddagi bitlar", "1-c, 2-a, 3-b", ["1-a, 2-c, 3-b", "1-c, 2-b, 3-a", "1-a, 2-b, 3-c"],
                "Bitreyt — c; pleylist — a; kadr — b.", "medium"),
             SQ("Ekrandagi videoni yozib oluvchi dastur?", "Bandicam (yoki OBS)", ["Audacity", "Paint", "Excel"], "Screen recorder."),
             SQ("Audio tahrirlash uchun bepul dastur?", "Audacity", ["Photoshop", "CorelDRAW", "Access"], "Audio editor."),
             SQ("Kodek nima?", "audio/videoni siqish va ochish algoritmi (dasturi)", ["video formati nomi", "monitor turi", "subtitr turi"], "Codec.", "medium"),
             SQ("Siqilmagan audio format?", "WAV", ["MP3", "AAC", "OGG"], "PCM."),
             SQ("Notalar (ijro ko‘rsatmalari) saqlanadigan format?", "MIDI", ["MP3", "WAV", "FLAC"], "MIDI.", "medium"),
             SQ("Video tahrirda fragmentni o‘chirish tartibi?", "boshini kesish → oxirini kesish → fragmentni belgilash → Delete", ["Delete → kesish → belgilash", "belgilash → saqlash → kesish",
                                                                                                                         "oxirini kesish → saqlash → Delete"], "Kesib, keyin o‘chirish.", "medium"),
             SQ("Multimedia nima?", "matn, tovush, tasvir va videoning birlashuvi", ["faqat audio", "faqat matn", "operatsion tizim"], "Multimedia."),
             SQ("Qaysi biri video formati?", "MP4", ["MP3", "PNG", "DOCX"], "Video."),
             SQ("Yo‘qotishsiz siqilgan audio format?", "FLAC", ["MP3", "AAC", "MIDI"], "Lossless.", "medium"),
             SQ("fps nimani bildiradi?", "sekundiga kadrlar soni", ["sekundiga bitlar", "kadrdagi piksellar", "fayl hajmi"], "Frames per second.")])

# ================= 8.2 =================
p01 = bilim("Paint va Paint.NET oynasi",
            "Paint (Windows): «Главная» — buferi, tasvir (tanlash, qirqish, o‘lcham), asboblar (qalam, to‘ldirish, matn, o‘chirg‘ich, rang tanlash, lupa), "
            "cho‘tkalar, shakllar, ranglar; «Вид» — masshtab, chizg‘ich, to‘r, butun ekran (palitra «Вид» da emas). Fayl — .png (standart), .bmp, .jpg. "
            "Paint.NET — kengaytirilgan bepul muharrir: qatlamlar, effektlar; o‘z formati — .pdn; oynalar: Инструменты (F5), Журнал (F6), Слои (F7), Палитра (F8).",
            Q("Paint.NET loyiha fayli kengaytmasi?", [".pdn", ".psd", ".bmp", ".cdr"], 0, "To‘g‘ri: Paint.NET — .pdn."),
            ["Paint.NET oynalari: F5 — asboblar, F6 — jurnal, F7 — qatlamlar, F8 — palitra.", "Paint: «Главная» va «Вид».", ".pdn — qatlamlar bilan."],
            [SQ("Paint.NET da ranglar palitrasi oynasini yashirish/ko‘rsatish tugmasi?", "F8 tugmasi", ["F12 tugmasi", "F6 tugmasi", "F4 tugmasi"], "Colors — F8."),
             SQ("Paint.NET da qatlamlar oynasi tugmasi?", "F7 tugmasi", ["F5 tugmasi", "F8 tugmasi", "F2 tugmasi"], "Layers — F7.", "medium"),
             SQ("Paint.NET da jurnal (tarix) oynasi tugmasi?", "F6 tugmasi", ["F7 tugmasi", "F8 tugmasi", "F9 tugmasi"], "History — F6.", "medium"),
             SQ("Paint «Вид» yorlig‘ida nima bor?", "masshtab, chizg‘ich, to‘r chiziqlari", ["palitra va qatlamlar", "skanerdan yuklash", "versiyalar"], "View."),
             SQ("Paint da standart saqlash formati (Windows 7+)?", "PNG", ["PDN", "PSD", "CDR"], "Default PNG.", "medium"),
             SQ("Paint da rasmni yaqinlashtirish asbobi?", "lupa (masshtab)", ["qalam", "o‘chirg‘ich", "to‘ldirish"], "Magnifier."),
             SQ("Rangni rasmdan olib tanlash asbobi?", "pipetka (rang tanlash)", ["cho‘tka", "lupa", "matn"], "Color picker."),
             SQ("Yopiq sohani rang bilan to‘ldirish asbobi?", "to‘ldirish (chelak)", ["qalam", "pipetka", "lupa"], "Fill."),
             SQ("Paint.NET qanday dastur?", "bepul rastr grafik muharrir", ["vektor muharrir", "matn muharriri", "video muharrir"], "Raster."),
             SQ("Paint.NET da asboblar oynasi tugmasi?", "F5 tugmasi", ["F8 tugmasi", "F1 tugmasi", "F12 tugmasi"], "Tools — F5.", "medium"),
             SQ("Paint da tasvirni 90° burish qayerda?", "Главная → Изображение → Повернуть", ["Вид → Повернуть", "Файл → Повернуть", "Кисти → Повернуть"], "Rotate.")])

p02 = bilim("Shakllar, rang va cho‘tka (Paint.NET asboblari)",
            "Paint.NET asboblari: Выделение (to‘rtburchak, ellips, lasso), Волшебная палочка (sehrli tayoqcha — bir xil rangli sohani belgilash), Заливка "
            "(to‘ldirish), Градиент (ranglar o‘tishi), Кисть (cho‘tka), Карандаш (qalam, 1 piksel), Ластик (o‘chirg‘ich), Пипетка, Клонирование (shtamp — "
            "nusxalab bo‘yash), Текст, Фигуры, Линия/кривая. Asosiy va ikkinchi rang: chap tugma — asosiy, o‘ng — ikkinchi.",
            Q("Bir xil rangli sohani bir bosishda belgilovchi asbob?", ["sehrli tayoqcha", "lasso", "cho‘tka", "gradient"], 0, "To‘g‘ri: magic wand."),
            ["Belgilash: to‘rtburchak, ellips, lasso, sehrli tayoqcha.", "Gradient — ranglar o‘tishi; shtamp — nusxalash.", "Chap tugma — asosiy rang."],
            [SQ("Belgilangan sohani bir necha rang o‘tishi bilan bo‘yash asbobi?", "gradient", ["to‘ldirish", "qalam", "pipetka"], "Gradient."),
             SQ("Rasmning keraksiz qismini o‘chiruvchi asbob?", "o‘chirg‘ich", ["gradient", "lupa", "matn"], "Eraser."),
             SQ("Bir joydan nusxa olib boshqa joyga bo‘yash asbobi?", "klonlash (shtamp)", ["sehrli tayoqcha", "pipetka", "gradient"], "Clone stamp.", "medium"),
             SQ("Erkin shakldagi sohani belgilash asbobi?", "lasso", ["to‘rtburchak belgilash", "gradient", "to‘ldirish"], "Lasso."),
             SQ("Chap tugma bilan chizish qaysi rang bilan?", "asosiy rang", ["ikkinchi rang", "oq rang", "tasodifiy rang"], "Primary."),
             SQ("Qalam (Карандаш) cho‘tkadan nimasi bilan farq qiladi?", "1 piksel qalinlikda, silliqlashsiz chizadi", ["faqat to‘g‘ri chiziq", "rangsiz", "matn yozadi"], "Pencil.", "medium"),
             SQ("Yopiq sohani bir rangda to‘ldirish asbobi?", "zalivka (to‘ldirish)", ["lasso", "lupa", "shtamp"], "Fill."),
             SQ("Moslang: a) sehrli tayoqcha b) gradient c) o‘chirg‘ich; 1) rang o‘tishi 2) bir xil rangli soha 3) keraksiz qismni o‘chirish", "a-2, b-1, c-3",
                ["a-1, b-2, c-3", "a-3, b-1, c-2", "a-2, b-3, c-1"], "Tayoqcha — soha, gradient — o‘tish.", "medium"),
             SQ("Matn qo‘yish asbobi?", "Текст (T)", ["Кисть", "Ластик", "Лассо"], "Text."),
             SQ("Ellips shaklidagi sohani belgilash?", "ellips belgilash asbobi", ["lasso", "gradient", "pipetka"], "Ellipse select."),
             SQ("Sehrli tayoqchaning «допуск» (tolerance) parametri nima?", "rangga o‘xshashlik chegarasi", ["cho‘tka qalinligi", "shrift o‘lchami", "qatlam shaffofligi"], "Tolerance.", "hard")])

p03 = bilim("Tanlash va o‘zgartirish",
            "Tasvirni o‘zgartirish: «Изображение → Изменить размер» (Ctrl+R) — piksellarda yoki foizda, «Сохранять пропорции» (tomonlar nisbati) belgilansa "
            "rasm cho‘zilmaydi; «Размер полотна» (Ctrl+Shift+R) — kanvas, tasvir o‘zgarmaydi; «Обрезать по выделению» (Ctrl+Shift+X); burish (90°, 180°), "
            "aks ettirish (gorizontal/vertikal). Belgilangan sohani ko‘chirish, nusxalash (Ctrl+C), qo‘yish (Ctrl+V), qirqish (Ctrl+X).",
            Q("Tasvirni cho‘zmasdan kichraytirish uchun nima belgilanadi?", ["tomonlar nisbatini saqlash", "kanvas o‘lchami", "aks ettirish", "gradient"], 0, "To‘g‘ri: proportsiya."),
            ["Изменить размер — tasvir; Размер полотна — kanvas.", "Proportsiya saqlansa — cho‘zilmaydi.", "Belgilangan bo‘yicha qirqish — Ctrl+Shift+X."],
            [SQ("Uy rasmi bir xil nisbatda kichraydi (cho‘zilmadi). Qanday tahrir?", "tomonlar nisbatini saqlab o‘lchamni o‘zgartirish", ["nisbatni saqlamasdan o‘lchamni o‘zgartirish",
                                                                                                                                  "kanvas o‘lchamini o‘zgartirish", "aks ettirish"], "Proportional resize."),
             SQ("Rasm faqat eniga cho‘zildi. Qanday tahrir?", "tomonlar nisbatini saqlamasdan o‘lchamni o‘zgartirish", ["nisbatni saqlab o‘zgartirish", "burish", "qirqish"], "Stretch."),
             SQ("Paint.NET da tasvir o‘lchamini o‘zgartirish tugmalari?", "Ctrl+R", ["Ctrl+Shift+R", "Ctrl+E", "Ctrl+I"], "Resize.", "medium"),
             SQ("Belgilangan soha bo‘yicha qirqish?", "Ctrl+Shift+X", ["Ctrl+X", "Ctrl+Shift+C", "Ctrl+Q"], "Crop to selection.", "medium"),
             SQ("Kanvas o‘lchamini o‘zgartirsa tasvirga nima bo‘ladi?", "tasvir o‘zgarmaydi, atrofida bo‘sh joy qo‘shiladi yoki kesiladi", ["tasvir cho‘ziladi", "tasvir o‘chadi", "rang o‘zgaradi"],
                "Canvas size.", "medium"),
             SQ("Rasmni oynadagidek teskari qilish?", "aks ettirish (gorizontal)", ["90° burish", "qirqish", "gradient"], "Flip."),
             SQ("Belgilangan qismni nusxalash?", "Ctrl+C", ["Ctrl+X", "Ctrl+V", "Ctrl+D"], "Copy."),
             SQ("Belgilashni bekor qilish (Paint.NET)?", "Ctrl+D", ["Ctrl+A", "Esc+Del", "Ctrl+Z"], "Deselect.", "hard"),
             SQ("Hammasini belgilash?", "Ctrl+A", ["Ctrl+D", "Ctrl+S", "Ctrl+H"], "Select all."),
             SQ("Rasmni 180° burish natijasi?", "rasm teskari (ostin-ustun va chap-o‘ng) bo‘ladi", ["faqat chap-o‘ng almashadi", "o‘zgarmaydi", "rang o‘zgaradi"], "Rotate 180."),
             SQ("Foizda o‘lchamni 50% qilsa eni 800 bo‘lgan rasm eni?", "400 piksel", ["800 piksel", "1600 piksel", "50 piksel"], "50%.")])

p04 = bilim("Matn, qatlamlar va effektlar (Paint.NET)",
            "Qatlamlar (Слои, F7): yangi qatlam (Ctrl+Shift+N), nusxa, birlashtirish, shaffoflik, ko‘rinish. «Эффекты»: Размытие (xiralashtirish — Гауссово, "
            "в движении), Искажение, Шум (shovqin qo‘shish/kamaytirish, Медиана), Для фотографий (Резкость, Свечение, Портрет, Виньетка), Художественные "
            "(карандашный набросок, масляная живопись), Стилизация (Барельеф, Рельеф, Выделение краёв). «Коррекция»: yorqinlik/kontrast, ton, oq-qora, sepiya, inversiya.",
            Q("Tasvirni xiralashtiruvchi effekt qaysi guruhda?", ["Размытие", "Шум", "Стилизация", "Коррекция"], 0, "To‘g‘ri: Blur."),
            ["Xiralik — Размытие; relyef — Стилизация; shovqin — Шум.", "Rang tuzatish — Коррекция.", "Qatlamlar — F7, yangi — Ctrl+Shift+N."],
            [SQ("Rasm relyef (bo‘rtma) ko‘rinishiga keldi. Effekt yo‘li?", "Эффекты → Стилизация → Барельеф", ["Эффекты → Размытие → Гауссово", "Коррекция → Сепия", "Эффекты → Шум → Медиана"],
                "Emboss — stilizatsiya.", "medium"),
             SQ("Rasm biroz xiralashdi. Effekt yo‘li?", "Эффекты → Размытие → Гауссово размытие", ["Эффекты → Стилизация → Рельеф", "Коррекция → Инверсия", "Эффекты → Шум → Добавить шум"], "Gaussian blur."),
             SQ("Rasmdagi mayda dog‘larni (shovqinni) kamaytirish?", "Эффекты → Шум → Медиана", ["Эффекты → Размытие в движении", "Коррекция → Яркость", "Слои → Новый"], "Median.", "medium"),
             SQ("Rasmni oq-qora qilish qayerda?", "Коррекция → Чёрно-белое", ["Эффекты → Шум", "Слои → Свойства", "Вид → Сетка"], "Black and white."),
             SQ("Ranglarni teskari (negativ) qilish?", "Коррекция → Инверсия цветов", ["Эффекты → Барельеф", "Изображение → Отразить", "Слои → Объединить"], "Invert."),
             SQ("Yangi qatlam qo‘shish (Paint.NET)?", "Ctrl+Shift+N", ["Ctrl+N", "Ctrl+L", "Ctrl+Shift+L"], "Add layer.", "medium"),
             SQ("Qatlam shaffofligi qayerda sozlanadi?", "qatlam xususiyatlarida (Свойства слоя)", ["Эффекты → Шум", "Изображение → Размер", "Вид → Масштаб"], "Opacity.", "medium"),
             SQ("Eski fotosurat (jigarrang) effekti?", "Сепия", ["Инверсия", "Барельеф", "Медиана"], "Sepia."),
             SQ("Tasvir chetlarini qoraytiruvchi effekt?", "Виньетка", ["Резкость", "Шум", "Рельеф"], "Vignette.", "hard"),
             SQ("Tasvirni aniqroq (keskinroq) qilish?", "Эффекты → Для фотографий → Резкость", ["Размытие", "Шум → Добавить", "Сепия"], "Sharpen."),
             SQ("Qatlamlarni bitta qilish?", "qatlamlarni birlashtirish (Объединить слой с нижним)", ["qatlamni o‘chirish", "yangi qatlam", "qatlam nusxasi"], "Merge down.", "medium")])

p05 = bilim("Asbob vazifasini aniqlash",
            "Tavsifdan asbobni toping: «bir xil rangli soha» — sehrli tayoqcha; «rang o‘tishi» — gradient; «nusxalab bo‘yash» — shtamp; «rangni olish» — "
            "pipetka; «erkin chegara» — lasso; «yopiq sohani to‘ldirish» — chelak; «yaqinlashtirish» — lupa; «chiziq qalinligi 1 piksel» — qalam; "
            "«matn» — T. Menyular: «Изображение» — o‘lcham, burish; «Коррекция» — ranglar; «Эффекты» — filtrlar; «Слои» — qatlamlar.",
            Q("«Rasmdan rang namunasini oladi» — qaysi asbob?", ["pipetka", "lupa", "lasso", "gradient"], 0, "To‘g‘ri: color picker."),
            ["Tavsifdagi fe’lni toping (belgilaydi, bo‘yaydi, oladi, o‘chiradi).", "Asbobga moslang.", "Menyu: o‘lcham — Изображение; rang — Коррекция; filtr — Эффекты."],
            [SQ("«Yopiq sohani tanlangan rang bilan to‘ldiradi»?", "to‘ldirish (chelak)", ["gradient", "lasso", "pipetka"], "Fill."),
             SQ("«Tasvir qismini kattalashtirib ko‘rsatadi»?", "lupa", ["shtamp", "cho‘tka", "lasso"], "Zoom."),
             SQ("«Erkin chiziq bo‘ylab sohani belgilaydi»?", "lasso", ["sehrli tayoqcha", "gradient", "ellips"], "Lasso."),
             SQ("«Tasvir o‘lchamini o‘zgartirish» qaysi menyuda?", "Изображение", ["Коррекция", "Эффекты", "Слои"], "Image."),
             SQ("«Yorqinlik va kontrast» qaysi menyuda?", "Коррекция", ["Изображение", "Слои", "Вид"], "Adjustments."),
             SQ("«Barelyef, rasm-chizma, xiralashtirish» qaysi menyuda?", "Эффекты", ["Коррекция", "Изображение", "Правка"], "Effects."),
             SQ("«Bir joydagi tasvirni boshqa joyga nusxalab chizadi»?", "shtamp (klonlash)", ["pipetka", "lasso", "o‘chirg‘ich"], "Clone."),
             SQ("«Rang ikkinchi rangga silliq o‘tadi»?", "gradient", ["chelak", "qalam", "lupa"], "Gradient."),
             SQ("«Bir xil rangli qo‘shni piksellarni bir bosishda belgilaydi»?", "sehrli tayoqcha", ["lasso", "to‘rtburchak", "pipetka"], "Magic wand."),
             SQ("«Qatlam qo‘shish, o‘chirish, shaffoflik» qaysi menyuda?", "Слои", ["Эффекты", "Коррекция", "Файл"], "Layers."),
             SQ("«Keraksiz piksellarni shaffof yoki fon rangiga aylantiradi»?", "o‘chirg‘ich", ["gradient", "lupa", "shtamp"], "Eraser.")])

# ================= 8.3 =================
h01 = bilim("Photoshop interfeysi va tezkor tugmalar",
            "Adobe Photoshop (1990-yil) — professional rastr muharrir; fayl .psd. Menyular: Файл, Редактирование, Изображение (Image — o‘lcham: Alt+Ctrl+I, "
            "kanvas: Alt+Ctrl+C, rejim, tuzatish), Слои, Выделение, Фильтр, Просмотр (View — masshtab Ctrl++ / Ctrl+−, chizg‘ich, to‘r), Окно (panellar). "
            "Panellar: Слои (F7), История (tarix — oldingi holatga qaytish), Навигатор, Цвет. F12 — «Восстановить» (oxirgi saqlangan holatga qaytarish). "
            "Ctrl+Alt+W / Ctrl+W — oynalarni yopish; Ctrl+Shift+W — yopib Bridge ga o‘tish.",
            Q("Photoshop da tasvir o‘lchami qaysi menyuda?", ["Изображение (Image)", "Фильтр", "Просмотр", "Окно"], 0, "To‘g‘ri: Image → Image Size (Alt+Ctrl+I)."),
            ["Image Size — Alt+Ctrl+I; Canvas — Alt+Ctrl+C.", "F12 — Восстановить; History — tarix paneli.", "Masshtab — Ctrl++ / Ctrl+−."],
            [SQ("Tasvir o‘lchamini o‘zgartirish tugmalari?", "Alt+Ctrl+I", ["Alt+Ctrl+C", "Ctrl+T", "Ctrl+Shift+I"], "Image Size."),
             SQ("Photoshop da F12 vazifasi?", "Восстановить (oxirgi saqlangan holatga qaytarish)", ["yangi hujjat", "chop etish", "qatlam yaratish"], "Revert."),
             SQ("«История» (History) paneli vazifasi?", "tasvirni oldingi holatlarga qaytarish", ["qatlamlar ro‘yxati", "ranglar tanlash", "filtrlar"], "History."),
             SQ("Masshtabni kattalashtirish tugmalari?", "Ctrl++", ["Ctrl+−", "Ctrl+0", "Alt+Z"], "Zoom in."),
             SQ("Photoshop qaysi yili yaratilgan?", "1990-yil", ["1985-yil", "2000-yil", "1995-yil"], "1990.", "medium"),
             SQ("Photoshop fayl formati?", "PSD", ["PDN", "CDR", "AI"], "Photoshop Document."),
             SQ("Kanvas o‘lchamini o‘zgartirish tugmalari?", "Alt+Ctrl+C", ["Alt+Ctrl+I", "Ctrl+Alt+V", "Ctrl+K"], "Canvas Size.", "medium"),
             SQ("Panellarni ko‘rsatish/yashirish qaysi menyuda?", "Окно (Window)", ["Изображение", "Фильтр", "Слои"], "Window."),
             SQ("Chizg‘ich va to‘rni ko‘rsatish qaysi menyuda?", "Просмотр (View)", ["Окно", "Изображение", "Выделение"], "View.", "medium"),
             SQ("Erkin o‘zgartirish (Free Transform) tugmalari?", "Ctrl+T", ["Ctrl+F", "Ctrl+R", "Ctrl+E"], "Transform.", "medium"),
             SQ("Barcha ochiq hujjatlarni yopish?", "Ctrl+Alt+W", ["Ctrl+N", "Ctrl+Shift+N", "Ctrl+P"], "Close all.", "hard")])

h02 = bilim("Qatlamlar",
            "Qatlamlar — ustma-ust shaffof varaqlar: har obyekt alohida tahrirlanadi. Yangi qatlam — Ctrl+Shift+N; nusxa — Ctrl+J; birlashtirish — Ctrl+E (pastki "
            "bilan), Ctrl+Shift+E (ko‘rinadiganlar); guruh — Ctrl+G. Qatlamlar paneli tugmalari: fx — qatlam uslublari (soya, chegara, porlash), niqob qo‘shish, "
            "zanjir — qatlamlarni bog‘lash, + — yangi qatlam, savat — o‘chirish. Ko‘z belgisi — ko‘rinish; Opacity — shaffoflik; Blending mode — qo‘shilish usuli. "
            "Fon (Background) qatlami qulflangan.",
            Q("Yangi qatlam yaratish tugmalari?", ["Ctrl+Shift+N", "Ctrl+N", "Ctrl+J", "Ctrl+E"], 0, "To‘g‘ri: Ctrl+Shift+N (Ctrl+N — yangi hujjat)."),
            ["Ctrl+Shift+N — yangi qatlam; Ctrl+J — nusxa; Ctrl+E — birlashtirish.", "fx — uslublar; zanjir — bog‘lash; niqob — qisman yashirish.", "Ko‘z — ko‘rinish."],
            [SQ("Qatlam nusxasini olish?", "Ctrl+J", ["Ctrl+C", "Ctrl+D", "Ctrl+Shift+J"], "Duplicate layer."),
             SQ("Qatlamni pastdagisi bilan birlashtirish?", "Ctrl+E", ["Ctrl+G", "Ctrl+M", "Ctrl+B"], "Merge down."),
             SQ("Qatlamlar panelidagi fx tugmasi?", "qatlam uslublari (soya, chegara va b.) qo‘shadi", ["qatlamni o‘chiradi", "yangi hujjat ochadi", "filtr qo‘llaydi"], "Layer styles."),
             SQ("Qatlamlar panelidagi zanjir belgisi?", "tanlangan qatlamlarni bog‘laydi", ["qatlamni qulflaydi", "qatlamni o‘chiradi", "niqob qo‘shadi"], "Link layers.", "medium"),
             SQ("Qatlamni vaqtincha yashirish?", "ko‘z belgisini bosish", ["qatlamni o‘chirish", "Opacity 100%", "Ctrl+E"], "Visibility."),
             SQ("Qatlam shaffofligi parametri?", "Opacity (Непрозрачность)", ["Blending", "Fill only", "Lock"], "Opacity."),
             SQ("Qatlamlarni guruhlash?", "Ctrl+G", ["Ctrl+E", "Ctrl+J", "Ctrl+L"], "Group.", "medium"),
             SQ("Qatlam niqobi nima uchun?", "qatlam qismini o‘chirmasdan yashirish uchun", ["qatlamni nusxalash uchun", "rang tanlash uchun", "matn yozish uchun"], "Layer mask.", "medium"),
             SQ("Background qatlami odatda qanday?", "qulflangan", ["shaffof", "yashirin", "o‘chirilgan"], "Locked."),
             SQ("Ko‘rinadigan barcha qatlamlarni birlashtirish?", "Ctrl+Shift+E", ["Ctrl+E", "Ctrl+Alt+N", "Ctrl+Shift+N"], "Merge visible.", "hard"),
             SQ("Qatlamlar panelini ochish tugmasi?", "F7 tugmasi", ["F5 tugmasi", "F12 tugmasi", "F1 tugmasi"], "Layers panel.")])

h03 = bilim("Tanlash asboblari va niqoblar",
            "Tanlash: to‘rtburchak/oval (M), lasso — erkin, ko‘pburchakli, magnitli (L), sehrli tayoqcha va tez tanlash (W), «Выделение → Цветовой диапазон». "
            "Shift — qo‘shish, Alt — ayirish. Ctrl+A — hammasi, Ctrl+D — bekor qilish, Ctrl+Shift+I — teskari tanlash. Растушёвка (Feather) — chegarani "
            "yumshatish. Tez niqob (Q) — tanlovni cho‘tka bilan tahrirlash. Ctrl+C / F3 — nusxa, Ctrl+V — qo‘yish.",
            Q("Tanlovni teskari qilish tugmalari?", ["Ctrl+Shift+I", "Ctrl+I", "Ctrl+D", "Ctrl+A"], 0, "To‘g‘ri: Inverse."),
            ["Shift — qo‘shish, Alt — ayirish.", "Ctrl+D — bekor, Ctrl+Shift+I — teskari.", "Feather — yumshoq chegara."],
            [SQ("Tanlovni bekor qilish?", "Ctrl+D", ["Ctrl+A", "Ctrl+Z", "Esc+S"], "Deselect."),
             SQ("Obyekt chegarasiga «yopishib» boruvchi lasso?", "magnitli lasso", ["oddiy lasso", "ko‘pburchakli lasso", "to‘rtburchak"], "Magnetic lasso.", "medium"),
             SQ("Tanlovga qo‘shish uchun qaysi tugma bosib turiladi?", "Shift", ["Alt", "Ctrl+Alt", "Tab"], "Add."),
             SQ("Tanlovdan ayirish uchun?", "Alt", ["Shift", "Ctrl", "Tab"], "Subtract."),
             SQ("Tanlov chegarasini yumshatish?", "Растушёвка (Feather)", ["Инверсия", "Резкость", "Шум"], "Feather.", "medium"),
             SQ("Tez niqob rejimi tugmasi?", "Q tugmasi", ["M tugmasi", "W tugmasi", "L tugmasi"], "Quick mask.", "medium"),
             SQ("Rasmdan nusxa olish tezkor tugmasi?", "Ctrl+C", ["Ctrl+V", "Ctrl+X", "Ctrl+N"], "Copy."),
             SQ("Sehrli tayoqcha va tez tanlash tugmasi?", "W tugmasi", ["M tugmasi", "L tugmasi", "B tugmasi"], "Wand.", "medium"),
             SQ("Rang bo‘yicha sohani tanlash buyrug‘i?", "Выделение → Цветовой диапазон", ["Изображение → Размер", "Фильтр → Шум", "Слои → Новый"], "Color Range.", "hard"),
             SQ("Hammasini tanlash?", "Ctrl+A", ["Ctrl+D", "Ctrl+Shift+A", "Alt+A"], "Select all."),
             SQ("To‘rtburchak tanlash asbobi tugmasi?", "M tugmasi", ["L tugmasi", "W tugmasi", "T tugmasi"], "Marquee.", "medium")])

h04 = bilim("Rangni tuzatish va filtrlar",
            "Изображение → Коррекция: Яркость/Контраст, Уровни (Ctrl+L), Кривые (Ctrl+M), Цветовой тон/Насыщенность (Ctrl+U), Цветовой баланс (Ctrl+B), "
            "Обесцветить (Ctrl+Shift+U), Инверсия (Ctrl+I), Порог. Rejimlar: RGB, CMYK, Grayscale. Filtrlar (Фильтр): Размытие (Gaussian), Резкость, Шум, "
            "Стилизация, Искажение, Рендеринг (облака, блик), Camera Raw, Liquify (Пластика). Oxirgi filtrni takrorlash — Ctrl+F (eski versiyalar).",
            Q("Ranglarni negativga aylantirish tugmalari?", ["Ctrl+I", "Ctrl+U", "Ctrl+L", "Ctrl+M"], 0, "To‘g‘ri: Invert."),
            ["Ctrl+L — Уровни, Ctrl+M — Кривые, Ctrl+U — Тон/Насыщенность, Ctrl+B — Баланс.", "Ctrl+Shift+U — rangsizlantirish, Ctrl+I — inversiya.", "Filtrlar — «Фильтр» menyusi."],
            [SQ("«Уровни» (Levels) tugmalari?", "Ctrl+L", ["Ctrl+M", "Ctrl+U", "Ctrl+B"], "Levels."),
             SQ("«Кривые» (Curves) tugmalari?", "Ctrl+M", ["Ctrl+L", "Ctrl+K", "Ctrl+C"], "Curves.", "medium"),
             SQ("Rang to‘yinganligini o‘zgartirish?", "Ctrl+U (Цветовой тон/Насыщенность)", ["Ctrl+I", "Ctrl+E", "Ctrl+T"], "Hue/Saturation.", "medium"),
             SQ("Rasmni oq-qora qilish (rangsizlantirish)?", "Ctrl+Shift+U", ["Ctrl+Shift+I", "Ctrl+U", "Ctrl+Alt+B"], "Desaturate."),
             SQ("Xiralashtirish filtri qayerda?", "Фильтр → Размытие", ["Изображение → Размер", "Слои → Стиль", "Выделение → Растушёвка"], "Blur."),
             SQ("Yuz shaklini «suyuqlik» kabi o‘zgartirish filtri?", "Пластика (Liquify)", ["Шум", "Резкость", "Облака"], "Liquify.", "medium"),
             SQ("Rang balansi tugmalari?", "Ctrl+B", ["Ctrl+L", "Ctrl+I", "Ctrl+R"], "Color Balance.", "medium"),
             SQ("Bosma uchun rang rejimi?", "CMYK", ["RGB", "Indexed", "Bitmap"], "Print."),
             SQ("Tasvirni aniqroq qilish filtri?", "Резкость (Sharpen)", ["Размытие", "Шум", "Пластика"], "Sharpen."),
             SQ("Rangni tuzatish buyruqlari qaysi menyuda?", "Изображение → Коррекция", ["Фильтр → Коррекция", "Окно → Цвет", "Слои → Цвет"], "Adjustments."),
             SQ("«Облака» (bulutlar) filtri guruhi?", "Рендеринг", ["Размытие", "Шум", "Стилизация"], "Render.", "hard")])

h05 = bilim("Retush va kompozitsiya",
            "Retush asboblari: Точечная восстанавливающая кисть (dog‘ va husnbuzarni bir bosishda yo‘qotish), Восстанавливающая кисть (namuna bilan), Заплатка "
            "(patch — sohani almashtirish), Штамп (Clone Stamp — Alt bilan namuna olib nusxalash), «Устранение эффекта красных глаз», Content-Aware Fill "
            "(ortiqcha obyektni olib tashlab fonni to‘ldirish). Kompozitsiya: uchdan bir qoidasi, kesish (Crop, C), gorizontni tekislash, fon almashtirish "
            "(tanlash + niqob).",
            Q("Yuzdagi kichik dog‘ni bir bosishda yo‘qotuvchi asbob?", ["Точечная восстанавливающая кисть", "Градиент", "Лассо", "Перо"], 0, "To‘g‘ri: Spot Healing Brush."),
            ["Dog‘ — nuqtali tiklovchi cho‘tka; namunali — shtamp (Alt).", "Qizil ko‘z — maxsus asbob.", "Kompozitsiya — uchdan bir qoidasi, Crop."],
            [SQ("Shtamp (Clone Stamp) da namuna qaysi tugma bilan olinadi?", "Alt bosib turib", ["Shift bosib", "Ctrl bosib", "Tab bosib"], "Alt-click."),
             SQ("Rasmni kesish (ramkalash) asbobi?", "Рамка (Crop, C)", ["Лассо", "Штамп", "Ластик"], "Crop."),
             SQ("Fotosuratdagi ortiqcha obyektni olib tashlab fonni avtomatik to‘ldirish?", "«С учётом содержимого» (Content-Aware Fill)", ["Gaussian Blur", "Инверсия", "Порог"],
                "Content-Aware.", "medium"),
             SQ("«Uchdan bir qoidasi» nima?", "kadrni 3 × 3 ga bo‘lib, muhim obyektni chiziqlar kesishmasiga qo‘yish", ["rasmni 3 marta kichraytirish", "3 ta rang ishlatish", "3 qatlam qilish"],
                "Rule of thirds.", "medium"),
             SQ("Qizil ko‘zni tuzatish?", "«Красные глаза» asbobi", ["Gradient", "Lasso", "Перо"], "Red eye."),
             SQ("«Заплатка» (Patch) asbobi?", "tanlangan sohani boshqa soha teksturasi bilan almashtiradi", ["matn yozadi", "rang tanlaydi", "qatlam qo‘shadi"], "Patch.", "medium"),
             SQ("Qiyshiq gorizontni tekislash?", "Crop asbobidagi «Выпрямить» yoki burish", ["Gaussian Blur", "Инверсия", "Ctrl+Shift+N"], "Straighten.", "medium"),
             SQ("Retush nima?", "tasvirdagi nuqson va kamchiliklarni tuzatish", ["rasmni chop etish", "fayl formatini o‘zgartirish", "matn yozish"], "Retouching."),
             SQ("Fonni almashtirish uchun avval nima qilinadi?", "obyektni tanlab ajratish (tanlov + niqob)", ["rasmni o‘chirish", "rangni invertlash", "faylni yopish"], "Selection."),
             SQ("Восстанавливающая кисть (Healing Brush) shtampdan farqi?", "namuna teksturasini atrofdagi rang va yorug‘likka moslaydi", ["farqi yo‘q", "faqat matnga ishlaydi", "faqat oq-qora"],
                "Blending.", "hard"),
             SQ("Kesish asbobi tugmasi?", "C tugmasi", ["M tugmasi", "J tugmasi", "S tugmasi"], "Crop — C.", "medium")])

ATT81 = {
    "8.1.01": A("Attestatsiya, 2022", 0, SQ("Qaysi grafika turida tasvir matematik formula asosida (o‘z-o‘ziga o‘xshash shakllar) yaratiladi?", "fraktal grafika",
                                            ["rastr grafika", "vektor grafika", "3D grafika"], "Fraktal — formula va takrorlanuvchi o‘xshashlik.", "easy")),
    "8.1.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Shaffof fonli va animatsiyali rastr format qaysi?", "GIF", ["BMP", "JPEG", "TIFF"], "GIF — animatsiya va shaffoflik.", "easy")),
    "8.1.03": A("Attestatsiya, 2022", 0, SQ("Rang modellari tizimi to‘g‘ri berilgan qatorni belgilang.", "RGB, CMYK, HSB, Lab", ["RED, GREEN, BLUE", "RGH, CMK, HSB, Lab", "RGB, BLACK, CMYK, Lab"],
                                            "Standart modellar.", "easy")),
    "8.1.04": A("Attestatsiya, 2022", 0, SQ("Piksellar zichligi qaysi birlikda o‘lchanadi?", "dpi (dyuymdagi nuqtalar)", ["GHz (gigagers)", "bit/s (sekundiga bit)", "fps (sekundiga kadr)"],
                                            "dots per inch.", "easy")),
    "8.1.05": A("Attestatsiyaga o‘xshash savol", 0, O("Pencil2D da animatsiya 8 kadr/s tezlikda 6 soniya davom etadi. Nechta kadr chizish kerak?", 48, ["8 · 6 = 48."], "easy")),
    "8.1.06": A("Attestatsiya, 2022", 0, SQ("Videorolikning asl tili yoki tarjimasidagi umumiy mazmunni ifodalovchi matn qanday ataladi?", "subtitr", ["pleylist", "kodek", "bitreyt"],
                                            "Subtitr — ekrandagi matn.", "easy")),
}
ATT82 = {
    # 712 (Attestatsiya 2022)
    "8.2.01": A("Attestatsiya, 2022", 0, SQ("Paint.NET dasturi fayli kengaytmasi qaysi?", "«.pdn» kengaytmasi", ["«.psd» kengaytmasi", "«.cdr» kengaytmasi", "«.bmp» kengaytmasi"],
                                            "Paint.NET — .pdn.", "easy")),
    # 19464 (Attestatsiya 2024-10) — rasmli; matnli moslik
    "8.2.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Moslang: a) sehrli tayoqcha b) gradient c) o‘chirg‘ich; 1) belgilangan sohani bir necha rangda bo‘yash 2) chegara rangi bilan sohani belgilash "
                                                       "3) rasmning keraksiz qismini o‘chirish", "a-2, b-1, c-3", ["a-1, b-2, c-3", "a-3, b-2, c-1", "a-2, b-3, c-1"], "Tayoqcha — belgilash, gradient — bo‘yash.",
                                                       "medium")),
    # 18363 (Attestatsiya 2026-04) — rasmli
    "8.2.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("Uy rasmi tahrirdan keyin bir xil nisbatda kichraydi (cho‘zilmagan). Qanday tahrir bajarilgan?", "tomonlar nisbatini saqlab o‘lchamni o‘zgartirish",
                                                       ["tomonlar nisbatini saqlamasdan o‘lchamni o‘zgartirish", "kanvas o‘lchamini o‘zgartirish", "rasmni aks ettirish"], "Proportsional.", "easy")),
    # 19315 (Attestatsiya savollari to'plami)
    "8.2.04": A("Attestatsiya savollari to‘plami", 0, SQ("Paint.NET grafik dasturida ranglar palitrasi oynasini qaysi klavish yordamida yashirish mumkin?", "F8 tugmasi",
                                                         ["F12 tugmasi", "F6 tugmasi", "F4 tugmasi"], "F8 — palitra.", "medium")),
    "8.2.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("«Rasmdagi rangni namuna sifatida oladi» — bu qaysi asbob?", "pipetka", ["lupa", "lasso", "shtamp"], "Color picker.", "easy")),
}
ATT83 = {
    # 18271 (Attestatsiya 2022-10)
    "8.3.01": A("Attestatsiya, 2022-oktabr", 0, SQ("Photoshop da tasvir o‘lchamini o‘zgartirish qaysi menyudan bajariladi?", "Изображение (Image)", ["Фильтр (Filter)", "Просмотр (View)", "Окно (Window)"],
                                                   "Image → Image Size.", "easy")),
    # 18266 (Attestatsiya 2022-10)
    "8.3.02": A("Attestatsiya, 2022-oktabr", 0, SQ("PhotoShop dasturida CTRL+SHIFT+N tugmalari qanday vazifani bajaradi?", "yangi qatlam yaratadi", ["yangi hujjat yaratadi", "qatlamni nusxalaydi",
                                                                                                                                     "qatlamlarni birlashtiradi"],
                                                   "Ctrl+N — hujjat, Ctrl+Shift+N — qatlam.", "easy")),
    "8.3.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("Photoshop da tanlovni teskari qilish (inversiya) tugmalari?", "Ctrl+Shift+I", ["Ctrl+I", "Ctrl+D", "Ctrl+Shift+D"], "Inverse selection.", "medium")),
    "8.3.04": A("Attestatsiyaga o‘xshash savol", 0, SQ("Photoshop da rasmni rangsizlantirish (oq-qora) tugmalari?", "Ctrl+Shift+U", ["Ctrl+U", "Ctrl+I", "Ctrl+Shift+I"], "Desaturate.", "medium")),
    "8.3.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("Fotosuratdagi kichik dog‘ni bir bosishda yo‘qotuvchi asbob?", "Точечная восстанавливающая кисть", ["Градиент", "Ластик", "Пипетка"],
                                                       "Spot Healing.", "easy")),
}

if __name__ == "__main__":
    yoz("8.1", [(f"8.1.0{i}", [t]) for i, t in enumerate([g01, g02, g03, g04, g05, g06], 1)], ATT81)
    yoz("8.2", [(f"8.2.0{i}", [t]) for i, t in enumerate([p01, p02, p03, p04, p05], 1)], ATT82)
    yoz("8.3", [(f"8.3.0{i}", [t]) for i, t in enumerate([h01, h02, h03, h04, h05], 1)], ATT83)

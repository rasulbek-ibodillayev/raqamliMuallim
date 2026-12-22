"""8.1 Kompyuter grafikasi asoslari — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    TB("Grafika turlari", ["Tur", "Tasvir nimadan iborat", "Xususiyati", "Dasturlar"], [
        ["Rastr", "piksellar (nuqtalar) to‘ri", "fotosuratlarga mos; kattalashtirilganda «zinapoya» paydo bo‘ladi, sifat yomonlashadi", "Photoshop, Paint, GIMP"],
        ["Vektor", "matematik tavsiflangan obyektlar: chiziq, egri, shakl", "sifat yo‘qolmasdan kattalashadi; logotip, chizmalar", "CorelDRAW, Illustrator, Inkscape"],
        ["Fraktal", "formulalar asosida o‘z-o‘ziga o‘xshash shakllar", "kichik formula — murakkab tasvir (qor parchasi, daraxt)", "Apophysis, Ultra Fractal"],
        ["3D (uch o‘lchovli)", "fazoviy modellar", "o‘yinlar, animatsiya, muhandislik", "Blender, 3ds Max"],
    ]),
    MM("Kompyuter grafikasi turlari", """
flowchart TD
  G["Kompyuter grafikasi"] --> R["Rastr: piksellar"]
  G --> V["Vektor: obyektlar, formulalar"]
  G --> F["Fraktal: o‘z-o‘ziga o‘xshash shakllar"]
  G --> D["3D: fazoviy modellar"]
""", "Kompyuter grafikasi turlari: rastr, vektor, fraktal va uch o‘lchovli"),
    C("Attestatsiyada diqqat", """
Kattalashtirilganda sifat yomonlashadi — **rastr**; sifat saqlanadi, logotip — **vektor**; o‘z-o‘ziga o‘xshash shakllar — **fraktal**.
"""),
]

D02 = [
    TB("Grafik fayl formatlari", ["Format", "Turi", "Xususiyati"], [
        ["BMP", "rastr", "siqilmagan, hajmi katta"], ["JPEG (.jpg)", "rastr", "yo‘qotishli siqish, fotosuratlar uchun"],
        ["PNG", "rastr", "yo‘qotishsiz siqish, shaffof fon"], ["GIF", "rastr", "256 rang, shaffoflik va animatsiya"],
        ["TIFF", "rastr", "poligrafiya, yuqori sifat"], ["PSD", "rastr", "Photoshop formati, qatlamlarni saqlaydi"],
        ["SVG", "vektor", "veb uchun vektor format"], ["CDR / AI", "vektor", "CorelDRAW / Illustrator formatlari"],
        ["PDN", "rastr", "Paint.NET formati, qatlamlar bilan"],
    ]),
    C("Attestatsiyada diqqat", """
**Animatsiya** + shaffoflik — **GIF**; qatlamlar (Photoshop) — **PSD**; fotosurat — **JPEG**; vektor — SVG, CDR, AI.
"""),
]

D03 = [
    TB("Rang modellari", ["Model", "Tarkibi", "Qayerda"], [
        ["RGB", "Red, Green, Blue — qizil, yashil, ko‘k (qo‘shiluvchi)", "monitor, telefon ekrani, proyektor"],
        ["CMYK", "Cyan, Magenta, Yellow, blacK — havorang, binafsha, sariq, qora (ayiriluvchi)", "printer, bosmaxona"],
        ["HSB (HSV)", "Hue — ton, Saturation — to‘yinganlik, Brightness — yorqinlik", "rang tanlash oynalari"],
        ["Lab", "L — yorqinlik, a va b — rang o‘qlari", "qurilmaga bog‘liq bo‘lmagan model"],
    ]),
    T("RGB ranglar", """
RGB da har bir kanal 0…255 (8 bit). Uch kanal: 24 bit → 2²⁴ ≈ 16,7 mln rang.
- (255, 0, 0) — qizil; (0, 255, 0) — yashil; (0, 0, 255) — ko‘k;
- (255, 255, 0) — sariq; (0, 255, 255) — havorang; (255, 0, 255) — binafsha (magenta);
- (0, 0, 0) — qora; (255, 255, 255) — oq.

HTML da: #FF0000 — qizil (16 lik sanoq tizimida).
"""),
    C("Attestatsiyada diqqat", """
Monitor — **RGB**, printer — **CMYK**. To‘g‘ri modellar qatori: **RGB, CMYK, HSB, Lab** (JPEG, PNG — model emas, format).
"""),
]

D04 = [
    T("Ruxsat (razreshenie)", """
**Ruxsat** — birlik uzunlikdagi piksellar (nuqtalar) soni. Birligi — **dpi** (dots per inch, dyuymdagi nuqtalar) yoki ppi. 1 dyuym = 2,54 sm (masalalarda ko‘pincha 2,5 sm deb olinadi).

**Rasm hajmini hisoblash:**
1. O‘lchamni dyuymga o‘tkazing.
2. Piksellar: eni (dyuym) · dpi × bo‘yi (dyuym) · dpi.
3. Rang chuqurligi: N rang → i bit (N = 2ⁱ).
4. Hajm = piksellar · i bit → / 8 bayt.
"""),
    T("Misol", """
5 × 10 sm rasm, 100 dpi, 16 rang (1 dyuym = 2,5 sm).
1. 5 sm = 2 dyuym, 10 sm = 4 dyuym.
2. 200 × 400 = 80 000 piksel.
3. 16 = 2⁴ → 4 bit.
4. 80 000 · 4 = 320 000 bit = **40 000 bayt**.
"""),
    C("Attestatsiyada diqqat", """
Har bir tomonni **alohida** dpi ga ko‘paytiring. Rang soni bitga o‘tkaziladi (8 rang → 3 bit), keyin 8 ga bo‘linadi — baytlar.
"""),
]

D05 = [
    TB("Grafik va animatsiya dasturlari", ["Dastur", "Vazifa"], [
        ["Adobe Photoshop, GIMP", "rastr tasvirlar, fotosuratlarga ishlov"], ["Paint, Paint.NET", "oddiy rastr muharrirlar"],
        ["CorelDRAW, Adobe Illustrator, Inkscape", "vektor grafika"], ["AutoCAD, KOMPAS", "muhandislik chizmalari"],
        ["Blender, 3ds Max, Maya", "3D modellash va animatsiya"], ["Pencil2D, Synfig", "kadrma-kadr 2D animatsiya (bepul)"],
        ["Adobe Animate", "2D animatsiya"],
    ]),
    T("Animatsiya kadrlari", """
**Kadrlar soni = kadr tezligi (kadr/s) × davomiylik (s)**.

**Misol.** 12 kadr/s, 5 soniya → 12 · 5 = **60** kadr. Kino — odatda 24 kadr/s, video — 25 yoki 30 kadr/s.
"""),
    C("Attestatsiyada diqqat", """
Chizmalar — **AutoCAD**; bepul kadrma-kadr 2D animatsiya — **Pencil2D**; 3D — Blender.
"""),
]

D06 = [
    T("Multimedia", """
**Multimedia** — matn, tovush, tasvir, video va animatsiyaning birgalikda ishlatilishi.

Asosiy tushunchalar:
- **Kadr** — videodagi alohida tasvir;
- **Kadr tezligi (FPS)** — sekunddagi kadrlar soni;
- **Bitreyt** — sekunddagi bitlar soni (kbit/s); qancha yuqori bo‘lsa, sifat va hajm shuncha katta;
- **Pleylist** — ijro ro‘yxati;
- **Subtitr** — videodagi nutqning asl tilda yoki tarjimadagi matni;
- **Kodek** — audio/videoni siqish va tiklash dasturi.
"""),
    TB("Formatlar va dasturlar", ["Tur", "Formatlar", "Dasturlar"], [
        ["Audio", "MP3, WAV, AAC, FLAC, OGG", "Audacity (tahrir), AIMP, Winamp"],
        ["Video", "MP4, AVI, MKV, MOV, WMV", "VLC, Movavi, Adobe Premiere, DaVinci Resolve"],
        ["Ekrandan yozish", "—", "OBS Studio, Bandicam, Camtasia"],
    ]),
    C("Attestatsiyada diqqat", """
Bitreyt — **sekunddagi bitlar**; pleylist — **ijro ro‘yxati**; kadr — **alohida tasvir**. Nutq matni — **subtitr**.
"""),
]

if __name__ == "__main__":
    yoz("8.1", [("8.1.01", D01), ("8.1.02", D02), ("8.1.03", D03), ("8.1.04", D04), ("8.1.05", D05), ("8.1.06", D06)])

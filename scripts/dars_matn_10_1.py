"""10.1 HTML va veb-sahifalar — dars matni (20.12). Sinov maydonlari mavjud, shuning uchun KOD bloklari."""
from dars_matn_yordam import C, KOD, MM, T, TB, yoz

D01 = [
    T("HTML hujjat", """
**HTML (HyperText Markup Language)** — veb-sahifalarni belgilash (razmetka) tili. Hujjat **teglar** dan iborat; fayl kengaytmasi — **.html** (.htm). Brauzer HTML ni o‘qib, sahifani ko‘rsatadi.
"""),
    KOD("Hujjat tuzilishi", """
<!DOCTYPE html>
<html lang="uz">
  <head>
    <meta charset="utf-8">
    <title>Vkladkadagi nom</title>
  </head>
  <body>
    <h1>Sahifada ko‘rinadigan sarlavha</h1>
    <p>Abzas matni.</p>
  </body>
</html>
""", lang="html"),
    T("Qismlari", """
- **<head>** — xizmat ma’lumotlari (sahifada ko‘rinmaydi): **<title>** — brauzer vkladkasidagi nom, <meta>, CSS ulash.
- **<body>** — sahifada **ko‘rinadigan** mazmun.
- <!-- izoh --> — izoh, brauzerda ko‘rinmaydi.
"""),
    C("Attestatsiyada diqqat", """
Vkladka nomi — **title** (head ichida); ko‘rinadigan mazmun — **body**. h1 sahifadagi sarlavha, title emas.
"""),
]

D02 = [
    TB("Matn formatlash teglari", ["Teg", "Ko‘rinish"], [
        ["b, strong", "qalin"], ["i, em", "og‘ma (kursiv)"], ["u", "tagiga chizilgan"], ["s, del", "ustidan chizilgan"],
        ["sup / sub", "yuqori / pastki indeks"], ["mark", "sariq bilan ajratilgan"], ["br", "yangi qator (yopilmaydi)"], ["hr", "gorizontal chiziq"],
    ]),
    T("Ichma-ich teglar", """
Teglar ichma-ich joylashsa, matnga **barcha ochiq** teglar ta’sir qiladi: <b>A <i>B</i></b> <i>C</i> → A — qalin, B — **qalin va og‘ma**, C — faqat og‘ma.

Teg qaysi joyda **yopilganiga** qarab boring: har bir so‘z uchun shu paytda ochiq turgan teglar ro‘yxatini yozing.

**Atribut** — tegning qo‘shimcha xossasi: <p align="center">, <a href="…">. Atribut faqat ochuvchi tegda yoziladi.
"""),
    KOD("Mashq: qaysi so‘z qanday ko‘rinadi?", """
<b>X <i>XL</i></b> <u><i>LV</i> V</u> <i>IX</i>
""", lang="html"),
    T("Javob", """
X — qalin; XL (40) — qalin + og‘ma; LV (55) — tagchiziqli + og‘ma; V — tagchiziqli; IX (9) — og‘ma.
Ham og‘ma, ham qalin: **XL = 40**. Ham og‘ma, ham tagchiziqli: **LV = 55**.
"""),
    C("Attestatsiyada diqqat", """
Rim sonlari: I = 1, V = 5, X = 10, L = 50, C = 100. Kichik raqam katta raqamdan **oldin** kelsa ayiriladi: XL = 40, XC = 90, IX = 9.
"""),
]

D03 = [
    T("Sarlavha va abzas", """
- **h1 … h6** — sarlavhalar (h1 eng katta);
- **p** — abzas (oldidan va keyin bo‘sh joy qoldiradi);
- **br** — abzas ichida yangi qator.
"""),
    TB("Ro‘yxatlar", ["Teg", "Turi"], [
        ["ul > li", "markerli (•) ro‘yxat"], ["ol > li", "raqamlangan ro‘yxat"],
        ["ol type=\"A\" / \"a\"", "katta / kichik harflar"], ["ol type=\"I\" / \"i\"", "katta / kichik rim raqamlari"],
        ["ol start=\"5\"", "5 dan boshlab"], ["ol reversed", "kamayib boruvchi"], ["dl > dt, dd", "ta’riflar ro‘yxati"],
    ]),
    T("Misol", """
<ol type="i" start="4"> ro‘yxatining bandlari: **iv, v, vi, …**
<ol type="a" start="5"> → **e, f, g, …**

start — **son** bilan beriladi (type="A" bo‘lsa ham start="3" → C).
"""),
    C("Attestatsiyada diqqat", """
start qiymati — **birinchi** bandning tartib raqami. 2-band = start + 1. Ichma-ich ro‘yxatda ichki ro‘yxat o‘z raqamlanishini boshidan boshlaydi.
"""),
]

D04 = [
    KOD("Havolalar", """
<a href="https://uzedu.uz">Vazirlik sayti</a>
<a href="page2.html">Keyingi sahifa</a>
<a href="#bob3">3-bobga o‘tish</a>
<a href="mailto:info@maktab.uz">Xat yozish</a>
<a href="tel:+998901234567">Qo‘ng‘iroq</a>
<a href="https://kun.uz" target="_blank">Yangi vkladkada</a>
""", lang="html"),
    T("Atributlar", """
- **href** — havola manzili;
- **target="_blank"** — yangi vkladkada ochish;
- **title** — sichqoncha ustiga kelganda chiqadigan izoh;
- **#id** — sahifa ichidagi joyga (id="bob3" bo‘lgan elementga) o‘tish.

Nisbiy manzil (page2.html) — joriy papkaga nisbatan; mutlaq manzil (https://…) — to‘liq.
"""),
    C("Attestatsiyada diqqat", """
Manzil — **href** (src emas). Yangi vkladka — **target="_blank"**. Pochta — **mailto:**.
"""),
]

D05 = [
    KOD("Rasm, audio, video", """
<img src="rasm.jpg" alt="Maktab binosi" width="300">
<audio src="qoshiq.mp3" controls></audio>
<video src="dars.mp4" width="480" controls></video>
<iframe src="https://www.youtube.com/embed/..."></iframe>
""", lang="html"),
    T("Atributlar", """
- **src** — fayl manzili (rasm, audio, video uchun);
- **alt** — rasm ochilmasa ko‘rinadigan matn (ko‘zi ojizlar uchun ham);
- **width, height** — o‘lcham (faqat bittasi berilsa, nisbat saqlanadi);
- **controls** — ijro tugmalari; autoplay, loop, muted.

<img> — **yopuvchi tegsiz** (bo‘sh teg).
"""),
    C("Attestatsiyada diqqat", """
Rasm — **<img src="…">** (href emas!). Alternativ matn — **alt**.
"""),
]

D06 = [
    T("Jadval", """
- **table** — jadval; **tr** — qator; **td** — katak; **th** — sarlavha katagi (qalin, markazda);
- **colspan="n"** — katak **n ta ustunni** egallaydi (gorizontal birlashtirish);
- **rowspan="n"** — katak **n ta qatorni** egallaydi (vertikal birlashtirish);
- border, cellpadding, cellspacing — chegara va oraliqlar (eski atributlar).
"""),
    KOD("Birlashtirilgan kataklar", """
<table border="1">
  <tr><td colspan="2">8</td><td>3</td></tr>
  <tr><td rowspan="2">5</td><td>1</td><td>7</td></tr>
  <tr><td>4</td><td>6</td></tr>
</table>
""", lang="html"),
    T("Tahlil", """
Jadval 3 × 3 = 9 ta joydan iborat. Birlashtirilgan kataklar: «8» (2 ustun) va «5» (2 qator); ularning yig‘indisi **13**.
Kodda **7 ta** td bor (ko‘rinadigan kataklar), 2 tasi birlashtirilgan, 5 tasi oddiy (yig‘indisi 3 + 1 + 7 + 4 + 6 = 21).
"""),
    C("Attestatsiyada diqqat", """
«Kataklar soni» deganda nima nazarda tutilganini aniqlang: **td teglari soni** (ko‘rinadigan kataklar). rowspan bilan birlashtirilgan katak keyingi qatorlarda **qayta yozilmaydi**.
"""),
]

D07 = [
    KOD("Forma elementlari", """
<form action="/yuborish" method="post">
  <input type="text" name="ism" placeholder="Ismingiz">
  <input type="password" name="parol">
  <input type="radio" name="jins" value="o"> O‘g‘il
  <input type="radio" name="jins" value="q"> Qiz
  <input type="checkbox" name="obuna"> Obuna bo‘lish
  <select name="fanlar" multiple size="4">
    <option>Informatika</option><option>Matematika</option>
  </select>
  <textarea name="izoh" rows="3"></textarea>
  <button type="submit">Yuborish</button>
</form>
""", lang="html"),
    TB("Elementlar", ["Element", "Vazifa"], [
        ["input type=\"text\"", "bir qatorli matn"], ["type=\"password\"", "parol (yulduzchalar)"],
        ["type=\"radio\"", "bir guruhdan faqat bittasini tanlash (bir xil name)"], ["type=\"checkbox\"", "bir nechtasini belgilash"],
        ["select > option", "ochiluvchi ro‘yxat"], ["select multiple", "bir nechtasini tanlash mumkin; size — ko‘rinadigan qatorlar"],
        ["textarea", "ko‘p qatorli matn"], ["type=\"submit\"", "formani yuborish"],
    ]),
    C("Attestatsiyada diqqat", """
Faqat **bittasi** — radio; **bir nechtasi** — checkbox yoki **select multiple**. Radio tugmalar guruhi bir xil **name** bilan bog‘lanadi.
"""),
]

D08 = [
    MM("Semantik sahifa tuzilishi", """
flowchart TD
  H["header — sarlavha, logotip"] --> N["nav — navigatsiya menyusi"]
  N --> M["main — asosiy mazmun"]
  M --> A["article — mustaqil maqola"]
  M --> S["section — bo‘lim"]
  M --> AS["aside — yon panel"]
  M --> F["footer — pastki qism: muallif, kontaktlar"]
""", "HTML5 semantik teglar: header, nav, main, article, section, aside, footer"),
    T("Nega semantik teglar kerak", """
**Semantik teg** — ma’nosini bildiruvchi teg: u brauzer, qidiruv tizimi va ekran o‘quvchi dasturlarga sahifa tuzilishini tushuntiradi. div va span — **semantik emas** (umumiy konteynerlar).
"""),
    C("Attestatsiyada diqqat", """
Menyu — **nav**; pastki qism — **footer**; asosiy mazmun — **main**; sahifa sarlavhasi qismi — **header** (head bilan adashtirmang!).
"""),
]

D09 = [
    T("Kod natijasini aniqlash", """
HTML kodining ko‘rinishini aniqlashda:
1. **Blokli** elementlar (p, h1–h6, div, li, table) yangi qatordan boshlanadi; **qatoriy** elementlar (b, i, a, span, img) qator ichida qoladi.
2. **br** — qator uzilishi; kodning o‘zidagi yangi qatorlar va bir nechta probellar **bitta probelga** aylanadi.
3. Jadvalda katak kengligi — width atributi yoki eng uzun mazmun bo‘yicha.
"""),
    KOD("Nechta qator ko‘rinadi?", """
<h3>Kun</h3>
<p>Olma   nok
uzum<br>anor</p>
<span>gilos</span> <b>behi</b>
""", lang="html"),
    T("Javob", """
1. «Kun» (h3)
2. «Olma nok uzum» — ortiqcha probellar va yangi qator bitta probelga aylanadi
3. «anor» — br dan keyin
4. «gilos behi» — span va b qatoriy, bitta qatorda
Jami: **4 qator**.
"""),
    C("Attestatsiyada diqqat", """
Koddagi **Enter** brauzerda yangi qator **emas** — faqat br va blokli teglar qatorni uzadi.
"""),
]

D10 = [
    TB("Sayt nashri tushunchalari", ["Atama", "Ma’nosi"], [
        ["Hosting", "sayt fayllari uchun serverda joy ajratish xizmati"], ["Domen", "saytning Internetdagi nomi (maktab.uz)"],
        ["index.html", "saytning bosh sahifasi fayli"], ["FTP", "fayllarni serverga yuklash protokoli"],
        ["SSL sertifikat", "HTTPS — shifrlangan ulanish"], ["Statik sayt", "o‘zgarmas HTML sahifalar (GitHub Pages)"],
    ]),
    T("Nashr bosqichlari", """
1. Sahifalarni yaratish va kompyuterda tekshirish.
2. Domen nomini ro‘yxatdan o‘tkazish (.uz domenlari — cctld.uz).
3. Hosting tanlash.
4. Fayllarni yuklash (FTP yoki boshqaruv paneli).
5. Saytni turli brauzer va qurilmalarda tekshirish.
"""),
    C("Attestatsiyada diqqat", """
**Hosting** — serverdagi **joy**; **domen** — saytning **nomi**. Bosh sahifa — **index.html**.
"""),
]

if __name__ == "__main__":
    yoz("10.1", [("10.1.01", D01), ("10.1.02", D02), ("10.1.03", D03), ("10.1.04", D04), ("10.1.05", D05),
                 ("10.1.06", D06), ("10.1.07", D07), ("10.1.08", D08), ("10.1.09", D09), ("10.1.10", D10)])

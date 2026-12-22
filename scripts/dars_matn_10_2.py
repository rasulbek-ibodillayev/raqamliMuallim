"""10.2 Veb-dizayn va CSS — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, T, TB, yoz

D01 = [
    T("CSS", """
**CSS (Cascading Style Sheets)** — kaskadli uslublar jadvali: HTML elementlarining **ko‘rinishini** (rang, shrift, o‘lcham, joylashuv) belgilaydi. HTML — tuzilma, CSS — bezak.

CSS qoidasi: **selektor { xossa: qiymat; xossa: qiymat; }**
"""),
    KOD("CSS ni ulashning uch usuli", """
<!-- 1. Tashqi fayl (eng yaxshi usul) — head ichida -->
<link rel="stylesheet" href="style.css">

<!-- 2. Ichki uslub — head ichida -->
<style>
  p { color: navy; font-size: 18px; }
</style>

<!-- 3. Inline — tegning o‘zida -->
<p style="color: blue">Matn</p>
""", lang="html"),
    C("Attestatsiyada diqqat", """
Tashqi fayl — **<link rel="stylesheet" href="…">** (script yoki style src emas). Qoidada xossa va qiymat **ikki nuqta** bilan, xossalar **nuqtali vergul** bilan ajratiladi.
"""),
]

D02 = [
    TB("Asosiy selektorlar", ["Selektor", "Nimani tanlaydi", "Misol"], [
        ["teg", "shu tegli barcha elementlar", "p, h1"], [".sinf", "class=\"sinf\" bo‘lgan elementlar", ".title"],
        ["#id", "id=\"id\" bo‘lgan bitta element", "#menu"], ["*", "barcha elementlar (universal)", "*"],
        ["A, B", "A va B (guruhlash)", "h1, h2"], ["teg.sinf", "shu sinfli shu teg", "p.muhim"],
    ]),
    KOD("Misol", """
<style>
  p { color: gray; }
  .qizil { color: red; }
  #bosh { color: green; }
</style>
<p>1-abzas</p>
<p class="qizil">2-abzas</p>
<p class="qizil" id="bosh">3-abzas</p>
""", lang="html"),
    T("Natija", """
1-abzas — kulrang; 2-abzas — qizil (sinf teg selektoridan kuchli); 3-abzas — yashil (id sinfdan kuchli).

Bir elementda bir nechta sinf bo‘lishi mumkin: class="qizil katta". id esa sahifada **yagona** bo‘ladi.
"""),
    C("Attestatsiyada diqqat", """
Sinf — **nuqta** (.title), id — **panjara** (#menu), hamma — **yulduzcha** (*).
"""),
]

D03 = [
    TB("Murakkab selektorlar", ["Selektor", "Nimani tanlaydi"], [
        ["A B (probel)", "A ichidagi barcha B lar (har qanday chuqurlikda)"],
        ["A > B", "A ning bevosita farzandi bo‘lgan B lar"],
        ["A + B", "A dan darhol keyin keladigan qo‘shni B"],
        ["A ~ B", "A dan keyin keladigan barcha qo‘shni B lar"],
        ["a:hover", "sichqoncha ustiga kelgan holat"], ["li:first-child", "birinchi farzand bo‘lgan li"],
    ]),
    T("Misol", """
CSS: .k i {color: blue} .k b + i {color: red} .k i + b {color: green}
HTML: <div class="k"><b>A</b><i>B</i><b>C</b></div>

- A — b, oldida i yo‘q → .k i + b mos emas → rangi meros (standart qora);
- B — i, .k i (ko‘k) va .k b + i (qizil) mos; ikkinchisi aniqroq (2 teg + sinf) → **qizil**;
- C — b, oldida i bor → .k i + b → **yashil**.
"""),
    C("Attestatsiyada diqqat", """
**+** — faqat **darhol keyingi** qo‘shni; zanjir (span + h1 + p) chapdan o‘ngga ketma-ket tekshiriladi. Probel — har qanday avlod, **>** — faqat bevosita farzand.
"""),
]

D04 = [
    T("Kaskad va ustuvorlik", """
Bir elementga bir nechta qoida mos kelsa, **aniqligi (specificity)** yuqorirog‘i yutadi:
1. inline uslub (style="…") — eng kuchli;
2. **#id**;
3. **.sinf**, :hover, [atribut];
4. **teg**;
5. * — eng kuchsiz.

Aniqlik teng bo‘lsa — **keyinroq** yozilgan qoida yutadi. **!important** barcha qoidalardan ustun.
"""),
    T("Meros", """
Ba’zi xossalar (color, font-…) ota elementdan farzandlarga **meros** o‘tadi. Lekin farzandning **o‘ziga** qo‘yilgan har qanday qoida (hatto * {…}) merosdan ustun.

**Misol.** * {color: gray} div {color: red} .q {color: blue}. HTML: <div class="q"><em>Matn</em></div>.
em ga to‘g‘ridan-to‘g‘ri * qoidasi mos → **kulrang** (div ning ko‘k rangi meros bo‘lib o‘tmaydi, chunki em ning o‘z qoidasi bor).
"""),
    C("Attestatsiyada diqqat", """
Avval **elementning o‘ziga** qaysi qoidalar mos kelishini toping (* ham!). Faqat birorta qoida mos kelmasagina meros olinadi.
"""),
]

D05 = [
    TB("Matn va shrift xossalari", ["Xossa", "Vazifa", "Misol"], [
        ["color", "matn rangi", "color: #ff0000"], ["background-color", "fon rangi", "background-color: yellow"],
        ["font-size", "shrift o‘lchami", "font-size: 16px"], ["font-family", "shrift nomi", "font-family: Arial"],
        ["font-weight", "qalinlik", "font-weight: bold"], ["font-style", "og‘ma", "font-style: italic"],
        ["text-align", "tekislash", "text-align: center"], ["text-decoration", "tagchiziq, ustchiziq", "text-decoration: underline"],
        ["text-transform", "registr", "text-transform: uppercase"], ["line-height", "qatorlar oralig‘i", "line-height: 1.5"],
    ]),
    T("Ranglar", """
Rang nomi (red), 16 lik kod (#ff0000, qisqasi #f00), rgb(255, 0, 0), rgba(…, 0.5) — shaffoflik bilan.
"""),
    C("Attestatsiyada diqqat", """
Og‘ma — **font-style: italic**; qalin — **font-weight: bold**; markazga — **text-align: center**. Fon — background-color (color emas).
"""),
]

D06 = [
    T("Box model", """
Har bir element — to‘rtburchak «quti»: ichdan tashqariga **content** (mazmun) → **padding** (ichki chekinish) → **border** (chegara) → **margin** (tashqi chekinish).

- **content-box** (standart): to‘liq kenglik = width + 2 · padding + 2 · border.
- **box-sizing: border-box**: to‘liq kenglik = **width** (padding va border ichiga kiradi).
"""),
    TB("Misol: width: 250px; padding: 15px; border: 3px", ["box-sizing", "To‘liq kenglik", "Mazmun kengligi"], [
        ["content-box", "250 + 30 + 6 = 286px", "250px"], ["border-box", "250px", "250 − 30 − 6 = 214px"],
    ]),
    T("Margin «yutilishi»", """
Ketma-ket kelgan blokli elementlarning **vertikal** marginlari qo‘shilmaydi — **kattasi** olinadi (margin collapse).
Masalan, h2 {margin-bottom: 20px} va p {margin-top: 30px} → orasidagi masofa **30px** (50 emas).

Qisqa yozuvlar: margin: 10px — 4 tomonga; margin: 10px 20px — yuqori-past, chap-o‘ng; margin: 1px 2px 3px 4px — soat mili bo‘yicha (yuqori, o‘ng, past, chap).
"""),
    C("Attestatsiyada diqqat", """
padding va border **ikki tomondan** qo‘shiladi (× 2). Ikki p orasidagi masofa — margin ning **o‘zi**, ikki baravari emas.
"""),
]

D07 = [
    TB("display", ["Qiymat", "Xususiyati"], [
        ["block", "yangi qatordan, butun kenglikni egallaydi (div, p, h1)"], ["inline", "qator ichida, width/height ishlamaydi (span, a, b)"],
        ["inline-block", "qator ichida, lekin o‘lcham beriladi"], ["none", "element ko‘rinmaydi va joy egallamaydi"],
        ["flex", "farzandlarni qator yoki ustun bo‘ylab joylashtirish"], ["grid", "to‘r (jadval) bo‘yicha joylashtirish"],
    ]),
    TB("position", ["Qiymat", "Xususiyati"], [
        ["static", "standart oqim"], ["relative", "o‘z o‘rniga nisbatan siljish (top, left)"],
        ["absolute", "eng yaqin joylashtirilgan ota elementga nisbatan"], ["fixed", "ekranga nisbatan — aylantirilganda joyida turadi"],
        ["sticky", "aylantirilganda ma’lum joyga yetgach yopishib qoladi"],
    ]),
    T("float", """
**float: left** — element chapga suriladi, matn uni **o‘ngdan** aylanib oqadi (rasm yonidagi matn). float: right — aksincha. clear: both — oqishni to‘xtatadi.

visibility: hidden — element ko‘rinmaydi, lekin **joyi saqlanadi** (display: none dan farqi).
"""),
    C("Attestatsiyada diqqat", """
Aylantirilganda ham joyida — **fixed**. Rasm chapda, matn o‘ngda — **float: left**.
"""),
]

D08 = [
    T("Moslashuvchan (adaptiv) dizayn", """
Sahifa telefon, planshet va kompyuterda qulay ko‘rinishi kerak:
1. **viewport** meta tegi — telefonda to‘g‘ri masshtab.
2. **@media** so‘rovlari — ekran kengligiga qarab turli uslublar.
3. Nisbiy birliklar: %, em, rem, vw, vh; rasm uchun **max-width: 100%**.
4. flex va grid — elementlar avtomatik qatorga tushadi.
"""),
    KOD("Media so‘rov", """
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  .ustun { width: 33%; float: left; }
  @media (max-width: 599px) {
    .ustun { width: 100%; }
  }
  img { max-width: 100%; height: auto; }
</style>
""", lang="html"),
    T("Tushuntirish", """
Ekran **600px dan kichik** bo‘lsa (max-width: 599px), ustunlar butun kenglikni egallaydi — ustma-ust tushadi. min-width — «dan katta» shart uchun.
"""),
    C("Attestatsiyada diqqat", """
«X px dan **kichik**» — **max-width: (X − 1)px**; «X px va undan katta» — min-width: Xpx. Rasm chiqib ketmasligi — **max-width: 100%**.
"""),
]

if __name__ == "__main__":
    yoz("10.2", [("10.2.01", D01), ("10.2.02", D02), ("10.2.03", D03), ("10.2.04", D04), ("10.2.05", D05),
                 ("10.2.06", D06), ("10.2.07", D07), ("10.2.08", D08)])

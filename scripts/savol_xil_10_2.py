"""10.2 CSS — moslashtirish va ko'p javobli savollar (box model va ustuvorlik hisoblanadi)."""
from savol_xil_yordam import K, KX, M, add


def spec(sel):
    """Soddalashtirilgan ustuvorlik: (id, sinf, teg) — faqat oddiy selektorlar uchun."""
    ids = sel.count("#")
    cls = sel.count(".")
    tags = sum(1 for part in sel.replace(">", " ").replace("+", " ").split() if part[0].isalpha())
    return ids, cls, tags


SPEC = ["p", ".menu", "#top", "ul li", "div .menu p", "#top .menu"]
assert len({spec(s) for s in SPEC}) == len(SPEC)


def box(w, pad, border, margin):
    return w + 2 * pad + 2 * border, w + 2 * pad + 2 * border + 2 * margin


BOX = [(200, 10, 5, 20), (100, 20, 2, 0), (300, 0, 10, 15), (150, 25, 0, 5)]
assert len({box(*b)[0] for b in BOX}) == len(BOX)

QS = {
    "10.2.01": [
        M(0, "CSS ni ulash usulini misol bilan moslashtiring.", [
            ("tashqi fayl", "<link rel=\"stylesheet\" href=\"style.css\">"), ("ichki (sahifa ichida)", "<style> p { color: red; } </style>"),
            ("inline (teg ichida)", "<p style=\"color: blue\">"), ("boshqa CSS fayl ichida import", "@import url(\"base.css\");")],
            ["Tashqi — link, ichki — style tegi, inline — style atributi.", "@import — CSS ichida boshqa faylni ulash."]),
        K(0, "Tashqi CSS faylning afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir fayl bilan butun sayt uslubini boshqarish", "HTML kodi toza qoladi", "brauzer faylni keshlaydi", "inline uslubdan ustuvorligi yuqori",
           "JavaScript ni almashtiradi"], [0, 1, 2],
          ["Tashqi fayl — umumiy uslublar.", "Inline uslub ustuvorligi yuqoriroq; CSS JavaScript emas."]),
    ],
    "10.2.02": [
        M(0, "Selektorni u tanlaydigan elementlar bilan moslashtiring.", [
            ("p", "barcha <p> elementlari"), (".menu", "class=\"menu\" bo‘lgan elementlar"), ("#menu", "id=\"menu\" bo‘lgan element"),
            ("*", "barcha elementlar"), ("h1, h2", "barcha <h1> va <h2> elementlari")],
            ["Nuqta — sinf, panjara — id.", "Vergul — bir nechta selektor."], difficulty="easy"),
        KX(0, "<p class=\"note big\" id=\"x\">Matn</p> elementini qaysi selektorlar tanlaydi? Barcha to‘g‘ri javoblarni belgilang.",
           [(".note", True), (".big", True), ("#x", True), ("p.note", True), (".note.small", False), ("#note", False)],
           ["Element bir nechta sinfga ega bo‘lishi mumkin.", "#note — id emas, sinf nomi."]),
    ],
    "10.2.03": [
        M(0, "Murakkab selektorni tavsifi bilan moslashtiring.", [
            ("div p", "div ichidagi barcha p (har qanday chuqurlikda)"), ("div > p", "div ning bevosita farzandi bo‘lgan p"),
            ("h1 + p", "h1 dan keyin darhol keladigan p"), ("h1 ~ p", "h1 dan keyingi barcha qo‘shni p"), ("a:hover", "sichqoncha ustida turgan havola")],
            ["Probel — avlod, > — farzand.", "+ — darhol keyingi, ~ — keyingi barcha qo‘shnilar."]),
        KX(0, "HTML: <div><p>1</p><section><p>2</p></section><p>3</p></div>. «div > p» qaysi p larni tanlaydi? Barcha to‘g‘ri javoblarni belgilang.",
           [("1-p", True), ("3-p", True), ("2-p", False), ("hech qaysi", False)],
           ["> — faqat bevosita farzand.", "2-p section ichida — div ning nevarasi."]),
    ],
    "10.2.04": [
        M(0, "Selektorni uning ustuvorligi (id, sinf, teg) bilan moslashtiring.", [(s, "({}, {}, {})".format(*spec(s))) for s in SPEC],
          ["Har # — id, har . — sinf, har teg nomi — teg.", "Ustuvorlik avval id, keyin sinf, keyin teg bo‘yicha taqqoslanadi."]),
        K(0, "Qoidalar: li { color: blue } .p1 { color: black } #a { color: red }. <li class=\"p1\" id=\"a\" style=\"color: green\"> matni haqida "
             "qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["matn yashil (inline uslub eng ustuvor)", "style bo‘lmasa, matn qizil bo‘lardi", "#a qoidasi .p1 dan ustuvor", "matn ko‘k", ".p1 qoidasi #a dan ustuvor"],
          [0, 1, 2],
          ["Ustuvorlik: inline > id > sinf > teg.", "!important bo‘lmasa, inline uslub yutadi."]),
    ],
    "10.2.05": [
        M(0, "CSS xossasini vazifasi bilan moslashtiring.", [
            ("color", "matn rangi"), ("background-color", "fon rangi"), ("font-size", "shrift o‘lchami"), ("font-weight: bold", "qalin shrift"),
            ("text-align: center", "matnni markazga tekislash")],
            ["Xossa nomi vazifasini aytadi.", "color — matn, background — fon."], difficulty="easy"),
        K(0, "Qaysilari to‘g‘ri rang qiymatlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["#ff0000", "rgb(255, 0, 0)", "red", "rgb(300, 0, 0)", "#gg0000"], [0, 1, 2],
          ["Ranglar: nomi, #RRGGBB, rgb(0–255).", "300 > 255, «g» — o‘n oltilik raqam emas."]),
    ],
    "10.2.06": [
        M(0, "Element o‘lchamlarini uning to‘liq kengligi (width + padding + border, box-sizing: content-box) bilan moslashtiring.",
          [(f"width {w}, padding {p}, border {b}", f"{box(w, p, b, m)[0]}px") for w, p, b, m in BOX],
          ["To‘liq kenglik = width + 2·padding + 2·border.", "margin kenglikka kirmaydi, u tashqi bo‘shliq."]),
        KX(0, "div { width: 200px; padding: 10px; border: 5px solid; margin: 20px; } Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"ko‘rinadigan kenglik {box(200, 10, 5, 20)[0]}px", True), (f"egallangan joy (margin bilan) {box(200, 10, 5, 20)[1]}px", True),
            ("box-sizing: border-box bo‘lsa, ko‘rinadigan kenglik 200px", True), ("ko‘rinadigan kenglik 200px (content-box da)", False),
            ("margin elementning ichki bo‘shlig‘i", False)],
           ["content-box: width faqat mazmun kengligi.", "border-box: width ichiga padding va border kiradi."]),
    ],
    "10.2.07": [
        M(0, "Joylashuv qiymatini vazifasi bilan moslashtiring.", [
            ("position: fixed", "sahifa aylantirilganda ham ekranda joyida turadi"), ("position: absolute", "eng yaqin joylashgan ota-elementga nisbatan"),
            ("position: relative", "o‘zining odatiy joyiga nisbatan siljiydi"), ("float: left", "elementni chapga surib, matn o‘ngdan oqadi"),
            ("display: none", "elementni butunlay yashiradi")],
            ["fixed — oynaga, absolute — ota-elementga, relative — o‘ziga nisbatan.", "display: none — joy ham egallamaydi."]),
        K(0, "Qaysilari blokli (display: block) elementlar (yangi qatordan boshlanadi)? Barcha to‘g‘ri javoblarni belgilang.",
          ["<div>", "<p>", "<h1>", "<span>", "<a>"], [0, 1, 2],
          ["Blok elementlar butun kenglikni egallaydi.", "span va a — qatoriy (inline)."]),
    ],
    "10.2.08": [
        M(0, "Moslashuvchan dizayn vositasini vazifasi bilan moslashtiring.", [
            ("@media (max-width: 600px)", "ekran 600px gacha bo‘lsa qo‘llanadigan uslublar"),
            ("<meta name=\"viewport\" …>", "telefonda sahifani to‘g‘ri masshtablash"), ("max-width: 100%", "rasm konteynerdan chiqib ketmasin"),
            ("display: flex", "elementlarni moslashuvchan qatorda joylash")],
            ["Media so‘rov — ekran o‘lchamiga qarab uslub.", "viewport — mobil masshtab."]),
        K(0, "Moslashuvchan o‘lcham birliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["%", "em / rem", "vw / vh", "px (qat’iy)", "pt (bosma uchun)"], [0, 1, 2],
          ["Nisbiy birliklar ekran yoki shriftga moslashadi.", "px va pt — mutlaq birliklar."]),
    ],
}

if __name__ == "__main__":
    add("10.2", QS)

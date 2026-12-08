"""10.1 «HTML» va 10.2 «CSS» dars oqimlari: app/content/oqim/10.1.json, 10.2.json.

Haqiqiy savollar (08.12 tahlili: 10.1 — 58, 10.2 — 7). HTML formatlash (qalin/og'ma/tagchiziq — html.parser bilan teglar steki),
jadval kataklari (rowspan/colspan) va ustun kengliklari kod bilan hisoblanadi. CSS ustuvorlik savollari qo'lda, izoh bilan.
Manbadagi kalit xatolari: 19192 (og'ma va qalin rim sonlari) — to'g'risi 121 (manbada 126); 511 (ikki <p> orasi,
margin 15px) — to'g'risi 15 px (chegaralar qo'shilib ketadi; manbada 0 px).
Ishga tushirish: .venv/Scripts/python scripts/oqim_10.py
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, T, TB, bilim, code_q, tur, yoz  # noqa: E402
from oqim_yordam import SQ as _SQ  # noqa: E402

ITAL, BOLD, UND = {"i", "em", "cite", "var", "dfn", "address"}, {"b", "strong", "th"}, {"u", "ins"}


def SQ(text, right, wrong, why, d="easy"):
    if len(right) <= 3:
        return _SQ(text, f"«{right}» tegi" if right.isalpha() else right + " (javob)", [f"«{w}» tegi" if w.isalpha() else w + " (javob)" for w in wrong], why, d)
    return _SQ(text, right, wrong, why, d)


def pretty(code):
    """Jadval kodini qatorlarga bo'ladi: <tr> — yangi qator, <td> — ichkarida."""
    if "<table" not in code or "\n" in code:
        return code
    code = re.sub(r"\s*(<tr[ >]|</tr>|</table>)", r"\n\1", code)
    return re.sub(r"\s*(<t[dh][ >])", r"\n  \1", code).strip()


def hq(q, code):
    return code_q(q, pretty(code), "html")


class Styles(HTMLParser):
    """Har bir matn bo'lagi uchun faol teglar to'plami (yopilmagan/aralash yopilgan teglar ham brauzerdagidek taxminan)."""
    def __init__(self):
        super().__init__()
        self.stack, self.chunks = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in ("br", "img", "hr"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        for k in range(len(self.stack) - 1, -1, -1):
            if self.stack[k] == tag:
                del self.stack[k]
                break

    def handle_data(self, data):
        if data.strip():
            self.chunks.append((data.strip(), set(self.stack)))


def styled(code):
    p = Styles()
    p.feed(code)
    out = []
    for txt, tags in p.chunks:
        out.append((txt, bool(tags & ITAL), bool(tags & BOLD), bool(tags & UND)))
    return out


ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def roman(s):
    v = 0
    for a, b in zip(s, s[1:] + " "):
        v += -ROMAN[a] if b != " " and ROMAN[a] < ROMAN.get(b, 0) else ROMAN[a]
    return v


def q_only_italic(code, d="hard"):
    ok = [t for t, i, b, u in styled(code) if i and not b and not u]
    ans = "".join(ok)
    return hq(O("Brauzerda faqat og‘ma shriftda (qalin ham, tagchiziqli ham emas) ko‘rinadigan harflarni yozing (tartib bilan, bo‘shliqsiz).", ans,
                ["Har harf atrofidagi ochiq teglarni yozamiz: og‘ma — i, em, cite; qalin — b, strong; tagchiziq — u.", f"Faqat og‘ma: {ans}."], d,
                hint="Harflarni kiriting"), code)


def q_roman(code, want, d="hard"):
    names = {"ib": ("og‘ma", "qalin"), "iu": ("og‘ma", "tagchiziqli"), "bu": ("qalin", "tagchiziqli")}[want]
    keep = []
    for t, i, b, u in styled(code):
        f = {"i": i, "b": b, "u": u}
        if f[want[0]] and f[want[1]]:
            keep.append(t)
    s = sum(roman(x) for x in keep)
    return hq(O(f"Brauzerda ham {names[0]}, ham {names[1]} shriftda ko‘rinadigan rim sonlari yig‘indisini toping.", s,
                [f"Mos kelganlar: {', '.join(f'{x} = {roman(x)}' for x in keep)}.", f"Yig‘indi: {s}."], d), code)


def cells(code):
    """<td>/<th> lar: (matn, rowspan, colspan)."""
    out = []
    for m in re.finditer(r"<t([dh])([^>]*)>(.*?)</t\1>", code, re.S):
        attrs, txt = m.group(2), re.sub(r"<[^>]+>", "", m.group(3)).strip()
        rs = int((re.search(r"rowspan\s*=\s*\"?(\d+)", attrs) or [0, 1])[1])
        cs = int((re.search(r"colspan\s*=\s*\"?(\d+)", attrs) or [0, 1])[1])
        out.append((txt, rs, cs))
    return out


def q_merged(code, kind, d="hard"):
    cs = cells(code)
    merged = [int(t) for t, r, c in cs if r > 1 or c > 1]
    plain = [int(t) for t, r, c in cs if r == 1 and c == 1]
    base = sum(merged) if kind == "merged" else sum(plain)
    v = base * len(cs)
    word = "birlashtirilgan" if kind == "merged" else "birlashtirilmagan"
    return hq(O(f"Jadvalda {word} kataklardagi sonlar yig‘indisini barcha kataklar soniga ko‘paytiring.", v,
                [f"Kataklar soni (td): {len(cs)}.", f"{word.capitalize()}: {', '.join(map(str, merged if kind == 'merged' else plain))} → {base}.", f"{base} · {len(cs)} = {v}."], d), code)


def widths(total, specs):
    """Bitta qator: ['180px', '35%', None …] → kengliklar (qolgan joy kengligi berilmaganlarga teng bo'linadi)."""
    w = [int(s[:-2]) if s and s.endswith("px") else total * int(s[:-1]) // 100 if s else None for s in specs]
    free = total - sum(x for x in w if x)
    n = sum(1 for x in w if x is None)
    return [x if x is not None else free // n for x in w]


def q_width(total, row, d="hard"):
    specs = [s for s, _ in row]
    w = widths(total, specs)
    vals = [v for _, v in row]
    lo, hi = vals[w.index(min(w))], vals[w.index(max(w))]
    code = f'<table width="{total}px" border="1px"> <tr> ' + " ".join(f'<td width="{s}">{v}</td>' if s else f"<td>{v}</td>" for s, v in row) + " </tr> </table>"
    return hq(O("Jadvalning eni eng qisqa va eng uzun kataklaridagi sonlar yig‘indisini toping.", lo + hi,
                [f"Kengliklar: {', '.join(f'{v} — {x}px' for (_, v), x in zip(row, w))} (kengligi berilmagan katak qolgan joyni oladi).", f"{lo} + {hi} = {lo + hi}."], d), code)


# ================= 10.1 =================
h01 = bilim("Veb-sahifa va HTML hujjat",
            "HTML (HyperText Markup Language) — veb-sahifalarni belgilash (dasturlash emas) tili. Hujjat tuzilishi: <!DOCTYPE html>, <html>, <head> (<title>, "
            "<meta>, <link>, <style>), <body> (ko‘rinadigan mazmun). Fayl kengaytmasi — .html yoki .htm; brauzer HTML ni o‘qib, sahifani chizadi. Teg — <…>, "
            "ko‘pi juft (<p>…</p>), ba’zilari yakka (<br>, <img>, <hr>). Brauzer xato yozilgan kodni ham iloji boricha ko‘rsatadi.",
            Q("HTML qisqartmasi nima?", ["HyperText Markup Language", "High Text Making Language", "Hyper Tool Markup Language", "Home Text Markup Link"], 0, "To‘g‘ri: gipermatn belgilash tili."),
            ["<head> — xizmat ma’lumoti, <body> — ko‘rinadigan qism.", ".html/.htm — kengaytma.", "Yakka teglar: br, img, hr, input."],
            [SQ("Brauzer oynasining sarlavhasi (vkladka nomi) qaysi tegda?", "<title>", ["<h1>", "<head>", "<header>"], "title — head ichida."),
             SQ("Sahifada ko‘rinadigan mazmun qaysi tegda?", "<body>", ["<head>", "<title>", "<meta>"], "Body."),
             SQ("Veb-sahifalar uchun keng tarqalgan fayl kengaytmasi?", ".html va .htm", [".doc va .txt", ".exe va .bat", ".css va .js (faqat)"], "HTML."),
             SQ("HTML qanday til?", "gipermatnni belgilash tili", ["dasturlash tili", "ma’lumotlar bazasi tili", "operatsion tizim"], "Markup."),
             SQ("Yakka (yopilmaydigan) teg qaysi?", "<br>", ["<p>", "<b>", "<li>"], "Line break."),
             SQ("Hujjat HTML5 ekanini bildiruvchi birinchi qator?", "<!DOCTYPE html>", ["<html5>", "<?xml?>", "<head>"], "Doctype.", "medium"),
             SQ("Kodlash (UTF-8) qaysi tegda ko‘rsatiladi?", "<meta charset=\"UTF-8\">", ["<title charset>", "<body utf>", "<p charset>"], "Meta.", "medium"),
             SQ("HTML hujjatni nima ochib ko‘rsatadi?", "veb-brauzer", ["Excel", "kompilyator", "arxivator"], "Browser."),
             SQ("Teglar qanday qavslarda yoziladi?", "burchakli qavslar < >", ["kvadrat qavslar [ ]", "figurali { }", "oddiy ( )"], "Angle brackets."),
             SQ("Sahifaga CSS faylni ulash tegi?", "<link rel=\"stylesheet\" href=\"…\">", ["<css src=\"…\">", "<style src=\"…\">", "<script href=\"…\">"], "Link.", "medium"),
             SQ("HTML da izoh qanday yoziladi?", "<!-- izoh -->", ["// izoh", "# izoh", "/* izoh */ (HTML da)"], "Comment.", "medium")])

h02 = tur("Teglar va atributlar: matn formatlash", "hisob", [
    T("Qalin, og‘ma, tagchiziq",
      "Qalin: <b>, <strong>, <th> (jadval sarlavhasi); og‘ma (kursiv): <i>, <em>, <cite>, <var>, <address>; tagchiziq: <u>, <ins>; ustidan chiziq: <s>, <del>; "
      "yuqori indeks (x³): <sup>, quyi indeks (H₂O): <sub>; <h1>…<h6> — sarlavha (qalin). Ichma-ich teglarda matn barcha ochiq teglarning ko‘rinishini oladi: "
      "<b><i>A</i></b> — qalin va og‘ma. Atribut — teg xossasi: <img src=\"…\" alt=\"…\">. Testda tez yo‘l: har harf oldidagi ochilgan va hali yopilmagan teglarni yozing."),
    TB("Teglar", ["Ko‘rinish", "Teglar"], [["qalin", "b, strong, th, h1–h6"], ["og‘ma", "i, em, cite, var"], ["tagchiziq", "u, ins"], ["ustidan chiziq", "s, del"],
                                          ["daraja", "sup"], ["indeks", "sub"]]),
    Q("<cite> tegi matnni qanday ko‘rsatadi?", ["og‘ma", "qalin", "tagchiziqli", "ustidan chiziqli"], 0, "To‘g‘ri: cite — og‘ma."),
], [M("Teglar steki", ["Har matn oldidagi ochilgan, hali yopilmagan teglarni yozing.", "Ularni og‘ma/qalin/tagchiziq guruhlariga ajrating.", "Shartga mos matnlarni tanlang."])],
    [q_only_italic("<html> <strong><u>A</u></strong><sup><cite>B</cite> C </sup><cite>D</cite><b><i><br> E </i></b><u> F </u></html>"),
     q_roman("<strong><u>CXXXI</u></strong><cite><b>LXI</b></cite><em><u>CXVI</u></em><b><i>LXIV</i></b><u><cite>XXI</cite></u><b><u>XXXVI</u></b>", "iu"),
     q_roman("<strong><u>CXLIV</u></strong><cite><b>LXXIV</b></cite><em><u>CXXIX</u></em><b><i>LXXVII</i></b><u><cite>XLIV</cite></u><b><u>XLIX</u></b>", "ib"),
     q_roman("<b><u>XL</u></b><i>XV</i><strong><em>XXX</em></strong><u>LX</u><b>CX</b><u><b>V</b></u>", "bu", "medium"),
     SQ("Matn ustiga chiziq chizish teglari?", "<del> yoki <s>", ["<u> yoki <ins>", "<sup> yoki <sub>", "<b> yoki <i>"], "Strikethrough."),
     SQ("x ning kubini (x³) yozish uchun qaysi teg?", "sup", ["sub", "big", "pre"], "Superscript."),
     SQ("<sub>…</sub> tegi nima qiladi?", "indeksga (pastga) yozadi", ["darajaga yozadi", "ustiga chiziq tortadi", "ostiga chiziq tortadi"], "Subscript."),
     q_only_italic("<em>K</em><b><cite>L</cite></b><u><i>M</i></u><var>N</var><strong>O</strong>", "medium"),
     SQ("<cite> tegi nimani bildiradi?", "asar/manba nomi — og‘ma ko‘rinishda", ["qalin sarlavha", "jadval katagi", "rasm"], "Citation.", "medium"),
     SQ("Rasm manzilini ko‘rsatuvchi atribut?", "src", ["href", "alt", "rel"], "Source."),
     q_roman("<i><b>XIX</b></i><cite>XI</cite><b>VI</b><em><strong>IX</strong></em>", "ib", "medium")])

h03 = tur("Sarlavha, abzats va ro‘yxatlar", "hisob", [
    T("<h1>–<h6>, <p>, <ol>, <ul>",
      "Sarlavhalar: <h1> (eng katta) … <h6>. Abzats — <p>, qator uzilishi — <br>, gorizontal chiziq — <hr>. Raqamli ro‘yxat <ol>: type=\"1\" (standart), \"a\", "
      "\"A\", \"i\", \"I\"; start=\"n\" — n-belgidan boshlash (type=\"a\" start=\"2\" → b, c, d …). Markerli ro‘yxat <ul> (type: disc, circle, square). Band — <li>; "
      "ichma-ich ro‘yxat — <li> ichida yangi <ul>/<ol>. Ta’riflar ro‘yxati — <dl>, <dt>, <dd>."),
    Q("<ol type=\"I\" start=\"3\"> ning birinchi bandi belgisi?", ["III", "I", "C", "3"], 0, "To‘g‘ri: rim raqamlarida 3."),
], [M("Belgini hisoblash", ["type — belgi turi (1, a, A, i, I).", "start — tartib raqami.", "Keyingi bandlar ketma-ket."])],
    [O("<ol type=\"a\" start=\"2\"> ro‘yxatining birinchi bandi qaysi harf bilan belgilanadi?", "b", ["type=\"a\" — kichik harflar, start=\"2\" — 2-harf.", "Javob: b."], "medium",
       hint="Belgini kiriting"),
     O("<ol type=\"A\" start=\"5\"> ning uchinchi bandi belgisi?", "G", ["5-harf — E; keyingilari F, G.", "Javob: G."], "medium", hint="Harfni kiriting"),
     O("<ol start=\"7\"> da 4 ta band. Oxirgi band raqami?", 10, ["7, 8, 9, 10."], "easy"),
     O("<ol type=\"i\" start=\"4\"> birinchi bandi belgisi?", "iv", ["4 — rim raqamida iv."], "medium", hint="Belgini kiriting"),
     SQ("Eng katta sarlavha tegi?", "<h1>", ["<h6>", "<head>", "<header>"], "h1 > h6."),
     SQ("Markerli ro‘yxat tegi?", "<ul>", ["<ol>", "<dl>", "<li>"], "Unordered list."),
     SQ("Ro‘yxat bandi tegi?", "<li>", ["<ul>", "<td>", "<dt>"], "List item."),
     O("<ul><li>Olma</li><li>Anor</li><li>Behi<ul><li>Banan</li><li>Ananas</li><li>Kivi</li></ul></li></ul> — sahifada nechta band ko‘rinadi?", 6,
       ["Tashqi ro‘yxat: 3 band; Behi ichida: 3 band.", "Jami 6."], "easy"),
     SQ("Kvadrat markerli ro‘yxat?", "<ul type=\"square\">", ["<ol type=\"square\">", "<ul start=\"square\">", "<li type=\"box\">"], "Square.", "medium"),
     SQ("Abzats tegi?", "<p>", ["<br>", "<hr>", "<pre>"], "Paragraph."),
     O("<ol type=\"I\" start=\"9\"> ning ikkinchi bandi belgisi?", "X", ["9 — IX, 10 — X."], "medium", hint="Belgini kiriting")])

h04 = bilim("Giperhavolalar",
            "Giperhavola: <a href=\"manzil\">matn</a>. Tashqi sahifa — to‘liq URL (https://…), shu saytdagi sahifa — nisbiy yo‘l (about.html), sahifa ichidagi joy — "
            "#id (<a href=\"#bob2\"> va <h2 id=\"bob2\">), pochta — mailto:ali@mail.uz, telefon — tel:+998…. target=\"_blank\" — yangi oynada ochish; title — maslahat "
            "matni. Rasm ham havola bo‘lishi mumkin: <a href=\"…\"><img …></a>.",
            Q("Havolani yangi vkladkada ochish atributi?", ["target=\"_blank\"", "href=\"_new\"", "rel=\"open\"", "new=\"tab\""], 0, "To‘g‘ri: _blank."),
            ["<a href> — havola.", "#id — sahifa ichi; mailto: — pochta.", "target=\"_blank\" — yangi oyna."],
            [SQ("Havola manzili qaysi atributda?", "href", ["src", "alt", "link"], "Hypertext reference."),
             SQ("Elektron pochtaga havola?", "<a href=\"mailto:ali@mail.uz\">", ["<a href=\"email:ali@mail.uz\">", "<mail to=\"ali@mail.uz\">", "<a src=\"ali@mail.uz\">"], "mailto."),
             SQ("Shu sahifadagi id=\"natija\" bo‘limiga havola?", "<a href=\"#natija\">", ["<a href=\"natija\">", "<a id=\"#natija\">", "<a name=\"natija.html\">"], "Anchor."),
             SQ("Havola ustiga sichqoncha kelganda chiqadigan maslahat atributi?", "title", ["alt", "href", "target"], "Tooltip.", "medium"),
             SQ("Facebook ning rasmiy sayti manzili?", "facebook.com", ["facebook.uz", "fb.org", "facebook.net"], "Domain."),
             SQ("Telefon raqamiga havola?", "<a href=\"tel:+998901234567\">", ["<a href=\"phone:…\">", "<call href=\"…\">", "<a src=\"tel\">"], "tel:.", "medium"),
             SQ("Rasmni havola qilish to‘g‘ri yozuvi?", "<a href=\"x.html\"><img src=\"r.png\"></a>", ["<img href=\"x.html\">", "<a src=\"r.png\">", "<link img=\"r.png\">"], "Nested."),
             SQ("Nisbiy havola misoli?", "<a href=\"darslar/1.html\">", ["<a href=\"https://site.uz/1.html\">", "<a href=\"mailto:a@b.uz\">", "<a href=\"tel:123\">"], "Relative.", "medium"),
             SQ("Havola tegining nomi?", "<a>", ["<link>", "<href>", "<url>"], "Anchor."),
             SQ("target=\"_self\" nima qiladi?", "havolani shu oynada ochadi", ["yangi oynada ochadi", "havolani o‘chiradi", "faylni yuklaydi"], "Default.", "medium"),
             SQ("Faylni yuklab olishga majbur qiluvchi atribut?", "download", ["target", "rel", "href=\"_save\""], "Download.", "hard")])

h05 = bilim("Rasm va multimedia",
            "Rasm: <img src=\"fayl.jpg\" alt=\"tavsif\" width=\"200\" height=\"150\"> — src manzil, alt — rasm ochilmasa ko‘rinadigan matn (va ekran o‘quvchilar "
            "uchun), width/height — o‘lcham (piksel yoki %). Audio: <audio src=\"…\" controls>, video: <video src=\"…\" controls width=\"…\">; autoplay, loop, muted. "
            "Boshqa sahifa yoki xarita: <iframe src=\"…\">. Formatlar: jpg, png, gif, svg, webp; mp3, ogg; mp4, webm.",
            Q("HTML ga rasm qo‘yish tegi?", ["<img src=\"fayl\">", "<image href=\"fayl\">", "<pic src=\"fayl\">", "<a img=\"fayl\">"], 0, "To‘g‘ri: img + src."),
            ["img — src, alt, width, height.", "audio/video — controls.", "iframe — boshqa sahifani ichiga qo‘yish."],
            [SQ("Rasm ochilmasa ko‘rinadigan matn atributi?", "alt", ["title", "src", "href"], "Alternative text."),
             SQ("Video qo‘yish tegi?", "<video src=\"…\" controls>", ["<movie src=\"…\">", "<media video=\"…\">", "<img src=\"film.mp4\">"], "Video."),
             SQ("Audio pleyerda boshqaruv tugmalarini ko‘rsatish atributi?", "controls", ["play", "autoplay", "loop"], "Controls."),
             SQ("Video avtomatik boshlanishi uchun?", "autoplay", ["controls", "loop", "start"], "Autoplay."),
             SQ("Boshqa sahifani (xaritani) ichiga joylash tegi?", "<iframe>", ["<frame>", "<embed page>", "<include>"], "Inline frame.", "medium"),
             SQ("Rasm kengligi atributi?", "width", ["size", "length", "w"], "Width."),
             SQ("Video qayta-qayta takrorlanishi uchun?", "loop", ["repeat", "again", "cycle"], "Loop."),
             SQ("Veb uchun vektor rasm formati qaysi?", "SVG formati", ["BMP formati", "PSD formati", "TIFF formati"], "SVG."),
             SQ("Rasmni sahifa kengligiga moslash?", "width=\"100%\"", ["width=\"full\"", "size=\"max\"", "fit=\"page\""], "Percent.", "medium"),
             SQ("<img> tegi qanday teg?", "yakka (yopilmaydigan)", ["juft", "ro‘yxat tegi", "jadval tegi"], "Void."),
             SQ("Rasmni chapga surib, matnni o‘ngdan oqizish?", "style=\"float: left\"", ["align=\"top\"", "src=\"left\"", "alt=\"left\""], "Float.", "medium")])

h06 = tur("Jadvallar: kataklar va kengliklar", "hisob", [
    T("<table>, <tr>, <td>, rowspan, colspan",
      "Jadval: <table> — <tr> (qator) — <td> (katak) yoki <th> (sarlavha katagi, qalin va markazda). colspan=\"n\" — katak gorizontal n ustunni egallaydi, "
      "rowspan=\"n\" — vertikal n qatorni. Kataklar soni — <td>/<th> teglari soni (birlashgani bitta). Kengliklar: width=\"600px\" — jadval; katak — piksel yoki foiz "
      "(jadval kengligidan); kengligi berilmagan katak qolgan joyni oladi. border — chegara, cellspacing/cellpadding — oraliqlar."),
    TB("Misol: <td>42</td><td>21</td><td>-42</td><td rowspan=2>42</td> / <td colspan=2>21</td><td>26</td>", ["Ko‘rsatkich", "Qiymat"],
       [["kataklar (td) soni", "6"], ["birlashtirilganlar", "42 (rowspan), 21 (colspan)"], ["yig‘indi × soni", "63 · 6 = 378"]]),
    Q("Jadval qatori tegi?", ["<tr>", "<td>", "<row>", "<th>"], 0, "To‘g‘ri: table row."),
], [M("Kataklar", ["<td>/<th> larni sanang.", "rowspan/colspan li — birlashtirilgan.", "Kenglik: px — o‘zi, % — jadvaldan, bo‘sh — qolgan joy."])],
    [q_merged("<table><tr><td>42</td><td>21</td><td>-42</td><td rowspan=2>42</td></tr><tr><td colspan=2>21</td><td>26</td></tr></table>", "merged"),
     q_merged("<table><tr><td>200</td><td>100</td><td>-200</td><td rowspan=2>200</td></tr><tr><td colspan=2>100</td><td>105</td></tr></table>", "plain"),
     q_merged("<table><tr><td>102</td><td>51</td><td>-102</td><td rowspan=2>102</td></tr><tr><td colspan=2>51</td><td>56</td></tr></table>", "merged", "medium"),
     q_merged("<table><tr><td>160</td><td>80</td><td>-160</td><td rowspan=2>160</td></tr><tr><td colspan=2>80</td><td>85</td></tr></table>", "plain"),
     q_width(500, [("100px", 12), ("40%", 30), (None, 25), ("150px", 7)]), q_width(800, [("25%", 4), ("300px", 9), (None, 15), ("10%", 20)], "medium"),
     SQ("Gorizontal yonma-yon kataklarni birlashtirish atributi?", "colspan", ["rowspan", "union", "unity"], "Column span."),
     SQ("Jadval sarlavha katagi tegi?", "<th>", ["<td>", "<thead> (faqat)", "<caption>"], "Table header."),
     SQ("Vertikal (ustma-ust) kataklarni birlashtirish?", "rowspan", ["colspan", "merge", "join"], "Row span."),
     O("<table><tr><td colspan=3>A</td></tr><tr><td>B</td><td>C</td><td>D</td></tr></table> — nechta td tegi?", 4, ["1-qatorda 1, 2-qatorda 3.", "Jami 4."], "easy"),
     SQ("Jadval nomini (sarlavhasini) jadval ustida ko‘rsatish tegi?", "<caption>", ["<title>", "<th>", "<head>"], "Caption.", "medium")])

h07 = bilim("Formalar",
            "Forma: <form action=\"…\" method=\"get|post\">. Elementlar: <input type=\"text\"> (matn), \"password\" (yashirin), \"email\", \"number\", \"date\", \"radio\" "
            "(bittasini tanlash — bir xil name), \"checkbox\" (bir nechtasini), \"file\", \"submit\" (yuborish), \"reset\"; <textarea> — ko‘p qatorli matn; <select> "
            "<option> — ochiluvchi ro‘yxat (multiple — bir nechtasini tanlash, size — ko‘rinadigan qatorlar); <label for=\"id\">; required — majburiy, placeholder — namuna matn.",
            Q("Bir nechta qatorni ko‘rsatib, bir nechtasini tanlash mumkin bo‘lgan ro‘yxat?", ["select tegining multiple atributi", "input tegining radio turi", "form tegining option atributi",
                                                                                               "form tegining checkbox atributi"], 0, "To‘g‘ri: <select multiple>."),
            ["Bitta tanlov — radio; bir nechta — checkbox; ro‘yxat — select/option.", "password — yashirin matn; submit — yuborish.", "required — majburiy maydon."],
            [SQ("Parol maydoni?", "<input type=\"password\">", ["<input type=\"hidden\">", "<input type=\"secret\">", "<password>"], "Password."),
             SQ("Bir nechta variantdan faqat bittasini tanlash?", "type=\"radio\"", ["type=\"checkbox\"", "type=\"text\"", "type=\"list\""], "Radio."),
             SQ("Bir nechta variantni belgilash?", "type=\"checkbox\"", ["type=\"radio\"", "type=\"submit\"", "type=\"date\""], "Checkbox."),
             SQ("Ko‘p qatorli matn maydoni?", "<textarea>", ["<input type=\"text\">", "<p>", "<pre>"], "Textarea."),
             SQ("Forma ma’lumotlarini yuborish tugmasi?", "<input type=\"submit\">", ["<input type=\"reset\">", "<button type=\"button\"> (faqat)", "<send>"], "Submit."),
             SQ("Maydonni majburiy qilish atributi?", "required", ["placeholder", "value", "disabled"], "Required."),
             SQ("Ochiluvchi ro‘yxat elementi?", "<option>", ["<li>", "<item>", "<choice>"], "Option."),
             SQ("Maydon ichidagi kulrang namuna matn?", "placeholder", ["value", "title", "label"], "Placeholder."),
             SQ("Radio tugmalar bitta guruh bo‘lishi uchun?", "bir xil name atributi", ["bir xil id", "bir xil value", "bir xil type (yetarli)"], "Name group.", "medium"),
             SQ("Forma ma’lumotlari qayerga yuborilishini belgilovchi atribut?", "action", ["method", "target", "href"], "Action.", "medium"),
             SQ("Sana tanlash maydoni?", "<input type=\"date\">", ["<input type=\"time\"> (sana)", "<calendar>", "<date>"], "Date.")])

h08 = bilim("Semantik teglar",
            "HTML5 semantik teglari mazmunni bildiradi: <header> — sahifa/bo‘lim boshi, <nav> — navigatsiya menyusi, <main> — asosiy mazmun (bitta), <article> — "
            "mustaqil maqola, <section> — bo‘lim, <aside> — yon ma’lumot, <footer> — pastki qism, <figure>/<figcaption> — rasm va izohi. Ular qidiruv tizimlari va "
            "ekran o‘quvchilar uchun foydali; <div> va <span> — ma’nosiz konteynerlar (div — blokli, span — qatorli).",
            Q("Sayt navigatsiya menyusi uchun semantik teg?", ["<nav>", "<menu-bar>", "<div>", "<header> (faqat)"], 0, "To‘g‘ri: navigation."),
            ["header, nav, main, article, section, aside, footer.", "div — blok, span — qator ichi.", "Semantika — qidiruv va qulaylik uchun."],
            [SQ("Sahifa pastki qismi (mualliflik, kontaktlar)?", "<footer>", ["<bottom>", "<aside>", "<end>"], "Footer."),
             SQ("Asosiy mazmun tegi?", "<main>", ["<body> (ichki)", "<center>", "<article> (majburiy)"], "Main."),
             SQ("Mustaqil maqola yoki yangilik?", "<article>", ["<aside>", "<nav>", "<span>"], "Article."),
             SQ("Yon panel (reklama, qo‘shimcha havolalar)?", "<aside>", ["<footer>", "<header>", "<main>"], "Aside."),
             SQ("Rasm izohi tegi?", "<figcaption>", ["<caption>", "<alt>", "<label>"], "Figure caption.", "medium"),
             SQ("Blokli ma’nosiz konteyner?", "<div>", ["<span>", "<nav>", "<b>"], "Division."),
             SQ("Qator ichidagi ma’nosiz konteyner?", "<span>", ["<div>", "<section>", "<p>"], "Inline."),
             SQ("Semantik teglarning foydasi?", "qidiruv tizimlari va ekran o‘quvchilar mazmunni tushunadi", ["sahifa tezroq yuklanadi (har doim)", "rang chiroyli bo‘ladi", "foydasi yo‘q"],
                "Semantics."),
             SQ("Sahifa boshi (logotip, sarlavha)?", "<header>", ["<head>", "<title>", "<h1> (faqat)"], "Header vs head.", "medium"),
             SQ("Mavzuli bo‘lim tegi?", "<section>", ["<span>", "<br>", "<hr>"], "Section."),
             SQ("<head> va <header> farqi?", "head — xizmat ma’lumoti (ko‘rinmaydi), header — sahifadagi ko‘rinadigan bosh qism", ["farqi yo‘q", "header ko‘rinmaydi",
                                                                                                                          "head faqat rasm uchun"], "Distinction.", "medium")])

h09 = tur("Kod natijasini aniqlash", "hisob", [
    T("Brauzer qanday ko‘rsatadi",
      "Kod natijasini topish: ketma-ket probellar va qator uzilishlari bitta probelga aylanadi (<pre> dan tashqari); <br> — yangi qator; blokli teglar (<p>, <h1>, "
      "<li>, <div>) yangi qatordan; qatorli (<b>, <span>, <a>) — matn ichida. <ol> ichidagi <li> bo‘lmagan teglar (masalan, <b>) raqamlanmaydi. Xato yopilgan teglarni "
      "brauzer tuzatadi — ta’sir oxirgi ochilgan tegning yopilishigacha davom etadi."),
    Q("<p>A</p><p>B</p> — nechta qatorda?", ["2", "1", "3", "0"], 0, "To‘g‘ri: har abzats yangi qatordan."),
], [M("Qatorlarni sanash", ["Blokli teglar va <br> — yangi qator.", "Ro‘yxat bandlari — alohida qatorlar.", "Formatni teglar stekidan aniqlang."])],
    [q_width(700, [("200px", 48), ("120px", 75), ("30%", 33), (None, 90)]),
     O("<p>Bir</p><p>Ikki<br>Uch</p><h2>To‘rt</h2> — brauzerda nechta qator matn?", 4, ["Bir | Ikki | Uch | To‘rt."], "easy"),
     O("<ol start=\"2\" type=\"a\"><b>Asosiy</b><li>X</li><li>Y</li><b>Qo‘shimcha</b><li>Z</li></ol> — Z bandi qaysi harf bilan?", "d",
       ["<b> bandlari raqamlanmaydi.", "X — b, Y — c, Z — d."], "hard", hint="Harfni kiriting"),
     q_only_italic("<i>P</i><b><i>Q</i></b><cite><u>R</u></cite><em>S</em>", "medium"),
     O("<ul><li>A<ul><li>B</li><li>C</li></ul></li><li>D</li></ul> — nechta band (li)?", 4, ["A, B, C, D."], "easy"),
     O("<table><tr><td>1</td><td>2</td></tr><tr><td colspan=\"2\">3</td></tr></table> — nechta katak ko‘rinadi?", 3, ["1-qatorda 2, 2-qatorda 1."], "easy"),
     q_roman("<b><i>XV</i></b><i>XX</i><strong><cite>VII</cite></strong><u><em>L</em></u>", "ib", "medium"),
     SQ("<pre> tegi nima qiladi?", "matndagi probel va qator uzilishlarini saqlaydi", ["matnni qalin qiladi", "rasm qo‘yadi", "havola yaratadi"], "Preformatted.", "medium"),
     O("<h1 style=\"font-size:60px\">Salom</h1> da shrift o‘lchami necha piksel?", 60, ["style dagi font-size: 60px."], "easy"),
     q_merged("<table><tr><td>2</td><td>1</td><td>-2</td><td rowspan=2>2</td></tr><tr><td colspan=2>3</td><td>6</td></tr></table>", "merged", "medium"),
     q_only_italic("<html><b>A</b><i>B</i><u><i>C</i></u><cite>D</cite></html>", "easy")])

h10 = bilim("Saytni nashr qilish",
            "Sayt Internetda ko‘rinishi uchun: domen (nom — site.uz; ro‘yxatdan o‘tkaziladi) va hosting (sayt fayllari uchun server joyi) kerak. Fayllar serverga FTP "
            "yoki panel orqali yuklanadi; bosh sahifa — index.html. Bepul hostinglar: GitHub Pages, Netlify. HTTPS uchun SSL sertifikat. Statik sayt — faqat HTML/CSS/JS; "
            "dinamik — server dasturi (PHP, Python) va ma’lumotlar bazasi bilan.",
            Q("Hosting qanday xizmat?", ["veb-sayt fayllari uchun serverda joy ajratadi", "domen nomini o‘ylab topadi", "rasmlarni tahrirlaydi", "antivirus"], 0, "To‘g‘ri: hosting."),
            ["Domen — nom; hosting — joy.", "Bosh sahifa — index.html.", "Yuklash — FTP yoki panel."],
            [SQ("Domen nima?", "saytning Internetdagi nomi (manzili)", ["server kompyuteri", "fayl formati", "brauzer"], "Domain name."),
             SQ("Saytning bosh sahifasi fayli odatda?", "index.html", ["main.css", "home.exe", "start.txt"], "Index."),
             SQ("Fayllarni serverga yuklash protokoli?", "FTP protokoli", ["SMTP protokoli", "DNS protokoli", "POP3 protokoli"], "FTP."),
             SQ("Bepul statik hosting misoli?", "GitHub Pages", ["Microsoft Word", "Photoshop", "Excel"], "Pages."),
             SQ("HTTPS uchun nima kerak?", "SSL/TLS sertifikat", ["FTP parol", "kattaroq disk", "yangi brauzer"], "Certificate.", "medium"),
             SQ("Statik sayt nima?", "faqat HTML, CSS, JS fayllardan iborat sayt", ["ma’lumotlar bazasi bilan ishlovchi sayt", "faqat video", "mobil ilova"], "Static."),
             SQ("Dinamik sayt uchun nima kerak?", "server dasturi va (ko‘pincha) ma’lumotlar bazasi", ["faqat rasm", "faqat CSS", "hech narsa"], "Dynamic.", "medium"),
             SQ("O‘zbekiston domen zonasi?", ".uz zonasi", [".oz zonasi", ".uzb zonasi", ".org zonasi"], "ccTLD."),
             SQ("Domen va hosting farqi?", "domen — nom, hosting — fayllar saqlanadigan joy", ["farqi yo‘q", "hosting — nom", "domen — server disk"], "Name vs space."),
             SQ("Sayt sahifalarini Internetga chiqarish jarayoni?", "nashr qilish (deploy)", ["kompilyatsiya", "formatlash", "arxivlash"], "Publish."),
             SQ("Yangi sayt qidiruv tizimida tezroq chiqishi uchun nima foydali?", "sarlavha, meta-tavsif va semantik teglar", ["ko‘p animatsiya", "faqat rasm", "parol qo‘yish"], "SEO.", "medium")])

# ================= 10.2 CSS =================
c01 = bilim("CSS ni ulash",
            "CSS — sahifa ko‘rinishi (rang, shrift, joylashuv) tili. Ulash usullari: inline — style atributi (<p style=\"color:red\">), ichki — <head> dagi <style>, "
            "tashqi — <link rel=\"stylesheet\" href=\"style.css\"> (bir fayl ko‘p sahifaga). Qoida: selektor { xossa: qiymat; }. Izoh — /* … */. Ustuvorlik "
            "(teng selektorda): inline > ichki/tashqi (keyin yozilgani).",
            Q("Tashqi CSS faylni ulash?", ["<link rel=\"stylesheet\" href=\"style.css\">", "<style src=\"style.css\">", "<css>style.css</css>", "<script href=\"style.css\">"], 0, "To‘g‘ri: link."),
            ["Inline — style atributi; ichki — <style>; tashqi — <link>.", "selektor { xossa: qiymat; }", "Inline eng ustuvor."],
            [SQ("CSS qoidasining to‘g‘ri yozilishi?", "p { color: red; }", ["p = color: red", "{p} color(red)", "p: color { red }"], "Syntax."),
             SQ("Inline uslub qanday yoziladi?", "<p style=\"color: blue\">", ["<p css=\"color: blue\">", "<p color=\"blue\"> (CSS)", "<style p=\"blue\">"], "Inline."),
             SQ("CSS izohi?", "/* izoh */", ["<!-- izoh -->", "// izoh", "# izoh"], "Comment."),
             SQ("Ichki CSS qayerda yoziladi?", "<head> dagi <style> tegida", ["<body> oxirida <css>", "<title> ichida", "<meta> ichida"], "Internal."),
             SQ("Tashqi CSS ning afzalligi?", "bir fayl bir nechta sahifaga qo‘llanadi", ["eng ustuvor", "brauzersiz ishlaydi", "faqat bitta sahifaga"], "Reuse."),
             SQ("CSS qisqartmasi?", "Cascading Style Sheets", ["Computer Style System", "Creative Site Styles", "Colored Sheet Script"], "CSS."),
             SQ("Inline, ichki va tashqi uslublar bir elementga turli rang bersa qaysi ustun?", "inline (style atributi)", ["tashqi fayl", "ichki <style>", "birinchi yozilgani"],
                "Inline — eng yuqori.", "medium"),
             SQ("CSS fayl kengaytmasi qaysi?", "«.css» kengaytmasi", ["«.html» kengaytmasi", "«.js» kengaytmasi", "«.csv» kengaytmasi"], "CSS."),
             SQ("Xossa va qiymat orasiga nima qo‘yiladi?", "ikki nuqta (:)", ["tenglik (=)", "vergul (,)", "nuqta (.)"], "Colon."),
             SQ("Deklaratsiyalar orasiga nima qo‘yiladi?", "nuqta-vergul (;)", ["vergul (,)", "ikki nuqta (:)", "probel (faqat)"], "Semicolon."),
             SQ("Teng ustuvorlikdagi ikki qoidadan qaysi biri qo‘llanadi?", "keyin yozilgani", ["oldin yozilgani", "qisqasi", "tasodifiy"], "Cascade.", "medium")])

c02 = bilim("Selektorlar: teg, sinf, id",
            "Teg selektori: p { } — barcha <p>. Sinf: .nom { } — class=\"nom\" bo‘lgan barcha elementlar (bir element bir necha sinfga ega bo‘lishi mumkin). Id: #nom { } — "
            "id=\"nom\" (sahifada yagona). Universal: * { } — hamma. Guruhlash: h1, h2 { }. Ustuvorlik: id (1,0,0) > sinf (0,1,0) > teg (0,0,1).",
            Q("class=\"news\" elementlarni tanlovchi selektor?", [".news", "#news", "news", "*news"], 0, "To‘g‘ri: nuqta — sinf."),
            [". — sinf, # — id, teg nomi — teg.", "id yagona, sinf takrorlanadi.", "Ustuvorlik: id > sinf > teg."],
            [SQ("id=\"menu\" elementni tanlash?", "#menu", [".menu", "menu", "*menu"], "Id."),
             SQ("Barcha elementlarni tanlovchi selektor qaysi?", "universal selektor *", ["all selektori", "# selektori", "body selektori (hammasi)"], "Universal."),
             SQ("h1 va h2 ga bir xil uslub berish?", "h1, h2 { … }", ["h1 h2 { … }", "h1 + h2 { … }", "h1.h2 { … }"], "Group."),
             SQ("Qaysi selektor eng ustuvor?", "#id", [".class", "teg", "*"], "Specificity."),
             SQ("Bir elementga ikki sinf berish?", "class=\"a b\"", ["class=\"a\" class=\"b\"", "class=\"a,b\"", "class=\"a+b\""], "Multiple classes.", "medium"),
             SQ("p.muhim selektori nimani tanlaydi?", "muhim sinfli <p> elementlarni", ["muhim id li elementni", "barcha p va muhim larni", "p ichidagi muhim ni"], "Tag + class.", "medium"),
             SQ("Sahifada bir xil id bir necha marta ishlatilishi to‘g‘rimi?", "yo‘q, id yagona bo‘lishi kerak", ["ha, cheklov yo‘q", "faqat 2 marta", "faqat divlarda"], "Unique."),
             SQ("Teg selektorining ustuvorligi?", "(0,0,1) — eng past", ["(1,0,0)", "(0,1,0)", "eng yuqori"], "Specificity.", "medium"),
             SQ(".a.b selektori nimani tanlaydi?", "ham a, ham b sinfiga ega elementlarni", ["a yoki b sinflilarni", "a ichidagi b ni", "hech narsani"], "Compound.", "hard"),
             SQ("Sinf selektorining belgisi?", "nuqta (.)", ["panjara (#)", "yulduzcha (*)", "ikki nuqta (:)"], "Dot."),
             SQ("Id selektorining belgisi?", "panjara (#)", ["nuqta (.)", "yulduzcha (*)", "tilda (~)"], "Hash.")])

c03 = bilim("Murakkab selektorlar",
            "Kombinatorlar: A B — A ichidagi barcha B (avlod); A > B — A ning bevosita farzandi B; A + B — A dan keyin darhol kelgan qo‘shni B; A ~ B — A dan keyingi "
            "barcha qo‘shni B. Psevdosinflar: :hover (ustiga kelganda), :first-child, :last-child, :nth-child(2n), :visited. Atribut selektori: a[target=\"_blank\"]. "
            "Bir elementga bir nechta qoida mos kelsa — ustuvorligi (id, sinf, teg soni) kattasi; teng bo‘lsa — keyin yozilgani.",
            Q(".box span + h1 nimani tanlaydi?", [".box ichida span dan darhol keyin kelgan h1", ".box ichidagi barcha h1", "span ichidagi h1", "span va h1 ni"], 0, "To‘g‘ri: + — qo‘shni."),
            ["Bo‘shliq — avlod; > — farzand; + — keyingi qo‘shni; ~ — keyingi barcha qo‘shnilar.", "Ustuvorlik: (id, sinf, teg) sonlari.", ":hover — ustiga kelganda."],
            [SQ(".box {color:green} .box p {color:magenta} .box span {color:blue} .box span+h1+p {color:red} .box span+h1 {color:yellow}. HTML: <div class=\"box\"><span>A</span>"
                "<h1>B</h1><p>C</p></div>. A, B, C ranglari?", "ko‘k, sariq, qizil", ["ko‘k, yashil, pushti", "yashil, sariq, pushti", "ko‘k, sariq, pushti"],
                "A — .box span (ko‘k); B — .box span+h1 (sariq); C — .box span+h1+p (0,1,3) > .box p (0,1,1) → qizil.", "hard"),
             SQ("ul > li qaysi li larni tanlaydi?", "faqat ul ning bevosita farzandi bo‘lgan li larni", ["barcha ichki li larni", "ul dan keyingi li larni", "hech birini"], "Child."),
             SQ("Havola ustiga sichqoncha kelganda rang o‘zgarishi?", "a:hover { color: red; }", ["a:active-mouse { }", "a.hover { }", "a#hover { }"], "Hover."),
             SQ("Ro‘yxatning birinchi bandi?", "li:first-child", ["li:first", "li.first", "li#1"], "First child.", "medium"),
             SQ("Juft qatorlarni tanlash?", "tr:nth-child(2n)", ["tr:even-row", "tr.2n", "tr + 2n"], "nth-child.", "medium"),
             SQ("h1 ~ p nimani tanlaydi?", "h1 dan keyingi barcha qo‘shni p larni", ["faqat darhol keyingi p ni", "h1 ichidagi p larni", "h1 dan oldingi p larni"], "General sibling.", "hard"),
             SQ("Yangi oynada ochiladigan havolalarni tanlash?", "a[target=\"_blank\"]", ["a.blank", "a#_blank", "a > blank"], "Attribute.", "medium"),
             SQ("div p nimani tanlaydi?", "div ichidagi barcha p larni (har qanday chuqurlikda)", ["faqat div ning bevosita farzandi p", "div dan keyingi p", "div va p ni"], "Descendant."),
             SQ("Qaysi ustuvorlik kattaroq: .box p yoki .box span+h1+p?", ".box span+h1+p (0,1,3)", [".box p (0,1,1)", "teng", "aniqlab bo‘lmaydi"], "Count tags.", "hard"),
             SQ("Tashrif buyurilgan havola rangi?", "a:visited", ["a:hover", "a:link-old", "a.visited"], "Visited.", "medium"),
             SQ("Oxirgi bandni tanlash?", "li:last-child", ["li:end", "li.last", "li~last"], "Last child.")])

c04 = bilim("Kaskad, meros va ustuvorlik",
            "Meros: rang, shrift kabi xossalar ota elementdan farzandlarga o‘tadi (agar farzandga o‘z qoidasi berilmagan bo‘lsa). Elementga bevosita qo‘llangan qoida "
            "(hatto * bo‘lsa ham) merosdan ustun. Ustuvorlik: inline > id > sinf/psevdosinf/atribut > teg > *; teng bo‘lsa keyin yozilgani; !important — hammasidan ustun. "
            "Misol: li.p1 {color:black}, li {color:blue}, p {color:green} — <li class=\"p1\" id=\"id2\"><p>…</p></li> ichidagi p yashil (p ga bevosita qoida bor).",
            Q("Ota div qizil, ichidagi <p> ga qoida yo‘q. p matni rangi?", ["qizil (meros)", "qora", "ko‘k", "aniqlab bo‘lmaydi"], 0, "To‘g‘ri: rang meros o‘tadi."),
            ["Bevosita qoida > meros.", "inline > #id > .class > teg > *.", "!important — eng kuchli."],
            [SQ("*{color:green} body{color:red}. <body> ichidagi to‘g‘ridan-to‘g‘ri matn rangi?", "qizil", ["yashil", "qora", "ko‘k"], "body qoidasi * dan ustuvor.", "medium"),
             SQ("li{color:blue} .p1{color:black}. <li class=\"p1\"> matni?", "qora", ["ko‘k", "yashil", "qizil"], "Sinf > teg.", "medium"),
             SQ(".p1{color:black} #id2{color:magenta}. <li class=\"p1\" id=\"id2\"> matni?", "pushti (magenta)", ["qora", "ko‘k", "yashil"], "Id > sinf.", "medium"),
             SQ("#id2{color:magenta} p{color:green}. <li id=\"id2\"><p>Matn</p></li> — p matni rangi?", "yashil", ["pushti", "qora", "ko‘k"],
                "p ga bevosita qoida bor — merosdan ustun.", "hard"),
             SQ("!important nima qiladi?", "qoidani boshqa (oddiy) qoidalardan ustun qiladi", ["qoidani o‘chiradi", "faqat rangga ta’sir qiladi", "faylni ulaydi"], "Important."),
             SQ("Qaysi xossa odatda meros o‘tmaydi?", "border (chegara)", ["color", "font-family", "font-size"], "Non-inherited.", "hard"),
             SQ("Kaskad nima?", "bir elementga mos bir nechta qoidadan ustuvorlik bo‘yicha birini tanlash", ["fayl turi", "rang palitrasi", "animatsiya"], "Cascade."),
             SQ("p{color:red} p{color:blue} (ketma-ket). p rangi?", "ko‘k", ["qizil", "binafsha", "qora"], "Keyin yozilgani.", "easy"),
             SQ("Teg selektoridan qaysi ustuvorroq?", "sinf selektori", ["universal *", "meros", "hech biri"], "Class > tag."),
             SQ("*{font-weight:bold} li{font-weight:normal}. li matni?", "oddiy (normal)", ["qalin", "og‘ma", "aniqlab bo‘lmaydi"], "li qoidasi aniqroq.", "medium"),
             SQ("ol{color:red} li{color:blue}. <ol> ichidagi <li> matni?", "ko‘k", ["qizil", "yashil", "qora"], "li ga bevosita qoida.", "medium")])

c05 = bilim("Rang, shrift va matn xossalari",
            "Rang: color (matn), background-color (fon); qiymatlar — nom (red), #ff0000, rgb(255,0,0), rgba(…, shaffoflik). Shrift: font-family, font-size (px, em, rem, %), "
            "font-weight (bold, 400/700), font-style (italic). Matn: text-align (left, center, right, justify), text-decoration (underline, line-through, none), "
            "text-transform (uppercase), line-height, letter-spacing. Ro‘yxat: list-style-type (disc, square, decimal, lower-alpha).",
            Q("Matnni markazga tekislash?", ["text-align: center", "align: middle", "font-align: center", "text-center: yes"], 0, "To‘g‘ri."),
            ["color — matn, background-color — fon.", "font-* — shrift; text-* — matn.", "list-style-type — marker turi."],
            [SQ("Fon rangi xossasi?", "background-color", ["color", "bg", "fill"], "Background."),
             SQ("Qalin shrift?", "font-weight: bold", ["font-style: bold", "text-weight: bold", "font: heavy"], "Weight."),
             SQ("Og‘ma shrift?", "font-style: italic", ["font-weight: italic", "text-style: italic", "font: oblique-line"], "Italic."),
             SQ("Havola tagidagi chiziqni olib tashlash?", "text-decoration: none", ["underline: off", "text-line: 0", "decoration: hidden"], "Decoration."),
             SQ("Barcha harflarni katta qilish?", "text-transform: uppercase", ["font-case: upper", "text-upper: yes", "font-variant: big"], "Transform."),
             SQ("#ff0000 qaysi rang?", "qizil", ["yashil", "ko‘k", "oq"], "RGB."),
             SQ("Raqamli ro‘yxatni kichik lotin harflari bilan?", "list-style-type: lower-alpha", ["list-style: a", "list-type: abc", "ol-style: lower"], "List style.", "medium"),
             SQ("Qatorlar oralig‘i xossasi?", "line-height", ["letter-spacing", "word-gap", "row-space"], "Line height."),
             SQ("Yarim shaffof qora fon?", "background-color: rgba(0, 0, 0, 0.5)", ["background: black 50", "opacity-color: 0.5", "rgb(0,0,0,50%) color"], "RGBA.", "medium"),
             SQ("Shrift turini belgilash?", "font-family: Arial, sans-serif", ["font-type: Arial", "family: Arial", "text-font: Arial"], "Font family."),
             SQ("Ustidan chiziq?", "text-decoration: line-through", ["text-decoration: overline-through", "strike: yes", "font-style: strike"], "Strikethrough.")])

c06 = tur("Box model: margin, border, padding", "hisob", [
    T("Quti modeli",
      "Har element — quti: content (mazmun) → padding (ichki chekinish) → border (chegara) → margin (tashqi chekinish). Standart (box-sizing: content-box): to‘liq "
      "kenglik = width + 2·padding + 2·border (+ 2·margin — egallaydigan joy). box-sizing: border-box — width ichiga padding va border kiradi. Vertikal marginlar "
      "qo‘shni bloklar orasida qo‘shilmaydi, kattasi olinadi (margin collapsing): ikki <p> {margin:15px} orasi — 15px."),
    TB("width: 200px; padding: 10px; border: 2px", ["Qism", "px"], [["mazmun", "200"], ["+ padding (2 × 10)", "20"], ["+ border (2 × 2)", "4"], ["= to‘liq kenglik", "224"]]),
    Q("p{margin:15px} — ketma-ket ikki p orasidagi vertikal masofa?", ["15 px", "30 px", "0 px", "10 px"], 0, "To‘g‘ri: vertikal marginlar qo‘shilib ketadi (kattasi)."),
], [M("Qo‘shish", ["width + chap/o‘ng padding + chap/o‘ng border.", "border-box bo‘lsa — width o‘zi.", "Vertikal qo‘shni marginlar — kattasi."])],
    [O("width: 300px; padding: 20px; border: 5px (content-box). Elementning to‘liq kengligi (margin siz) necha px?", 350, ["300 + 2 · 20 + 2 · 5 = 350."], "medium"),
     O("width: 300px; padding: 20px; border: 5px; box-sizing: border-box. To‘liq kenglik?", 300, ["border-box — width ichida.", "300 px."], "medium"),
     O("width: 100px; padding: 10px 20px; border: 1px; margin: 5px. Egallagan gorizontal joy (margin bilan)?", 100 + 40 + 2 + 10, ["100 + 2·20 + 2·1 + 2·5 = 152."], "hard"),
     O("Birinchi blok margin-bottom: 20px, ikkinchisi margin-top: 30px. Ular orasidagi vertikal masofa?", 30, ["Vertikal marginlar qo‘shilmaydi — kattasi.", "30 px."], "hard"),
     SQ("Mazmun va chegara orasidagi bo‘shliq?", "padding", ["margin", "border", "outline"], "Padding."),
     SQ("Element tashqarisidagi bo‘shliq?", "margin", ["padding", "border", "spacing"], "Margin."),
     O("width: 50%; ota element kengligi 800px; padding: 0. Element kengligi?", 400, ["50% · 800 = 400."], "easy"),
     SQ("margin: 10px 20px qanday qo‘llanadi?", "yuqori-past 10px, chap-o‘ng 20px", ["hamma tomondan 10px", "yuqori 10, o‘ng 20, qolganlari 0", "chap-o‘ng 10, yuqori-past 20"], "Shorthand.", "medium"),
     O("Ikki <p> margin: 15px. Ular orasidagi vertikal masofa (px)?", 15, ["Vertikal marginlar birlashadi.", "15 px."], "medium"),
     SQ("border: 2px solid black nimani bildiradi?", "2px qalinlikdagi uzluksiz qora chegara", ["2px shaffof chegara", "nuqtali chegara", "2 ta chegara"], "Border."),
     O("height: 100px; padding: 10px; border: 3px (content-box). To‘liq balandlik?", 126, ["100 + 20 + 6 = 126."], "easy")])

c07 = bilim("Joylashuv: display, position, float",
            "display: block (yangi qatordan, to‘liq kenglik — div, p), inline (qator ichida, width ishlamaydi — span, a), inline-block, none (yashirish), flex, grid. "
            "position: static (standart), relative (o‘z joyiga nisbatan siljiydi), absolute (eng yaqin joylashgan ota elementga nisbatan, oqimdan chiqadi), fixed "
            "(ekranga nisbatan — aylantirganda qimirlamaydi), sticky. float: left/right — element chetga suriladi, matn uni aylanib oqadi; clear — oqishni to‘xtatish. "
            "z-index — ustma-ust tartib.",
            Q("Elementni butunlay yashirish (joy ham qolmaydi)?", ["display: none", "visibility: hidden", "opacity: 0", "z-index: -1"], 0, "To‘g‘ri: visibility da joy qoladi."),
            ["block — yangi qator; inline — qator ichi; none — yashirin.", "fixed — ekranga yopishadi; absolute — otaga nisbatan.", "float — matn aylanib oqadi."],
            [SQ("Sahifa aylantirilganda ham joyida turuvchi menyu?", "position: fixed", ["position: static", "position: relative", "float: left"], "Fixed."),
             SQ("Rasmni chapga surib, matn o‘ngdan oqishi?", "float: left", ["position: left", "align: left", "display: left"], "Float."),
             SQ("span qanday element?", "qatorli (inline)", ["blokli", "yashirin", "jadval"], "Inline."),
             SQ("div qanday element?", "blokli (block)", ["qatorli", "yashirin", "flex (standart)"], "Block."),
             SQ("visibility: hidden va display: none farqi?", "hidden — joy saqlanadi, none — joy ham yo‘qoladi", ["farqi yo‘q", "none — joy saqlanadi", "hidden — element o‘chadi"],
                "Space.", "medium"),
             SQ("Ustma-ust elementlarda qaysi biri ustida turadi?", "z-index qiymati kattasi", ["z-index kichigi", "birinchi yozilgani", "eng kichik o‘lchamli"], "Z-index."),
             SQ("position: absolute nimaga nisbatan joylashadi?", "eng yaqin joylashtirilgan (static bo‘lmagan) ota elementga", ["har doim ekranga", "o‘z oldingi joyiga", "body ga hech qachon"],
                "Absolute.", "hard"),
             SQ("Float dan keyin keladigan blokni pastga tushirish?", "clear: both", ["float: none (ota)", "display: block (yetarli)", "position: clear"], "Clear.", "medium"),
             SQ("Elementlarni bir qatorga moslashuvchan joylashtirish?", "display: flex", ["display: inline (faqat)", "position: row", "float: center"], "Flexbox."),
             SQ("position: relative; top: 10px nima qiladi?", "element o‘z joyidan 10px pastga siljiydi", ["10px yuqoriga", "ekranning tepasidan 10px", "o‘zgarmaydi"], "Relative.", "medium"),
             SQ("Inline elementga width berilsa?", "ta’sir qilmaydi", ["kengligi o‘zgaradi", "element yo‘qoladi", "blokka aylanadi"], "Inline.", "hard")])

c08 = bilim("Moslashuvchan (adaptiv) dizayn",
            "Moslashuvchan dizayn — sahifa telefon, planshet va kompyuterda qulay ko‘rinishi. Vositalar: <meta name=\"viewport\" content=\"width=device-width, "
            "initial-scale=1\">; foiz va nisbiy birliklar (%, em, rem, vw, vh); media so‘rovlar: @media (max-width: 600px) { … } — ekran 600px gacha bo‘lsa; flexbox "
            "(flex-wrap) va grid; max-width: 100% rasmlar uchun. «Mobile first» — avval telefon uchun yozish.",
            Q("Ekran kengligi 600px gacha bo‘lgandagi uslublar?", ["@media (max-width: 600px) { … }", "@screen 600 { … }", "@media (min-width: 600px) (kichik ekran)", "@phone { … }"], 0,
              "To‘g‘ri: max-width — shu qiymatgacha."),
            ["viewport meta — telefon uchun.", "@media (max-width) — kichik ekran; (min-width) — katta.", "Rasmlar: max-width: 100%."],
            [SQ("Telefonda sahifa to‘g‘ri masshtablanishi uchun meta teg?", "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">", ["<meta charset=\"mobile\">",
                                                                                                                                                 "<meta phone=\"yes\">", "<viewport>"], "Viewport."),
             SQ("Rasm konteynerdan chiqib ketmasligi uchun?", "max-width: 100%", ["width: 1000px", "float: none", "position: fixed"], "Responsive images."),
             SQ("1vw nimaga teng?", "ekran kengligining 1%", ["1 piksel", "shriftning 1 qismi", "1 sm"], "Viewport width.", "medium"),
             SQ("@media (min-width: 1024px) qachon ishlaydi?", "ekran kengligi 1024px va undan katta bo‘lganda", ["1024px dan kichik bo‘lganda", "doim", "hech qachon"], "Min-width."),
             SQ("Flex elementlar sig‘masa keyingi qatorga o‘tishi?", "flex-wrap: wrap", ["flex: none", "display: block", "wrap: yes"], "Wrap.", "medium"),
             SQ("rem birligi nimaga nisbatan?", "ildiz (html) elementi shrift o‘lchamiga", ["ota element shriftiga", "ekran kengligiga", "piksel"], "Root em.", "hard"),
             SQ("«Mobile first» yondashuvi?", "avval telefon uchun uslub, keyin kattaroq ekranlar", ["faqat kompyuter", "telefon uchun alohida sayt", "media so‘rovsiz"], "Mobile first."),
             SQ("Planshet va kompyuterda 3 ustun, telefonda 1 ustun — qaysi vosita qulay?", "CSS grid + media so‘rov", ["jadval (table)", "float faqat", "position: absolute"], "Grid."),
             SQ("Adaptiv dizaynning maqsadi?", "sahifa har xil ekranlarda qulay ko‘rinishi", ["sahifa faqat kompyuterda ishlashi", "rasmlarni o‘chirish", "tezlikni oshirish (faqat)"], "Goal."),
             SQ("Media so‘rovda ekran yo‘nalishi?", "orientation: portrait / landscape", ["rotate: 90", "direction: vertical", "screen-turn"], "Orientation.", "medium"),
             SQ("50vh nimani bildiradi?", "ekran balandligining yarmi", ["50 piksel", "sahifa kengligining yarmi", "50 qator"], "Viewport height.")])

ATT101 = {
    # 19489 (Attestatsiya 2024-10)
    "10.1.01": A("Attestatsiya, 2024-oktabr", 0, hq(O("Ushbu HTML fragmentida «Data Structures & Algorithm» bandi brauzerda qaysi belgi bilan raqamlanadi?", "b",
                                                     ["type=\"a\" — kichik harflar, start=\"2\" — 2-harf: b.", "<b><u> qatorlari raqamlanmaydi; keyingi bandlar c, d, e."], "medium",
                                                     hint="Belgini kiriting"),
                                                   "<ol start=\"2\" type=\"a\">\n<b><u>List of main courses</u></b>\n<li>Data Structures & Algorithm</li>\n<li>Web Technology</li>\n"
                                                   "<b><u>List of secondary courses</u></b>\n<li>Aptitude & Logical Reasoning</li>\n<li>Programming Languages</li>\n</ol>")),
    # 19192 (Attestatsiya 2022) — manba kaliti 126, to'g'risi 121
    "10.1.02": A("Attestatsiya, 2022", 0, q_roman("<strong><u>CXXIX</strong></u><cite><b>LIX</cite></b><em><u>CXIV</em></u><b><i>LXII</b></i><u><cite>XXIX</u></cite><b><u>XXXIV</b></u>", "ib")),
    "10.1.03": A("Attestatsiyaga o‘xshash savol", 0, O("<ol type=\"A\" start=\"3\"> ro‘yxatining ikkinchi bandi qaysi harf bilan belgilanadi?", "D", ["3-harf — C, keyingisi D."], "easy",
                                                       hint="Harfni kiriting")),
    "10.1.04": A("Attestatsiyaga o‘xshash savol", 0, SQ("Havolani yangi vkladkada ochish uchun <a> tegiga qaysi atribut qo‘shiladi?", "target=\"_blank\"", ["href=\"_new\"", "rel=\"tab\"", "open=\"new\""],
                                                        "_blank — yangi oyna.", "easy")),
    # 18204 (Attestatsiya 2022-10)
    "10.1.05": A("Attestatsiya, 2022-oktabr", 0, SQ("HTML hujjatga rasm joylashtirish tegi to‘g‘ri ko‘rsatilgan qatorni toping.", "<img src=\"fayl nomi\">",
                                                    ["<image href=\"fayl nomi\">", "<img href=\"fayl nomi\">", "<picture src=\"fayl nomi\"> (yakka)"], "img + src.", "easy")),
    # 19191 (Attestatsiya 2022)
    "10.1.06": A("Attestatsiya, 2022", 0, q_merged("<table><tr><td> 42 </td><td> 21 </td><td> -42 </td><td rowspan=2> 42 </td></tr><tr><td colspan=2> 21 </td><td> 26 </td></tr></table>", "merged")),
    # 17910 (Attestatsiya 2024-05)
    "10.1.07": A("Attestatsiya, 2024-may", 0, SQ("HTML. Bir nechta fan (Informatika, Matematika, Fizika, Ingliz tili) ko‘rinib turgan va bir nechtasini tanlash mumkin bo‘lgan tanlash oynasi "
                                                 "uchun qanday teg va atribut ishlatiladi?", "select tegining multiple atributi",
                                                 ["form tegining option atributi", "input tegining radio atributi", "form tegining checkbox atributi"], "<select multiple>.", "medium")),
    "10.1.08": A("Attestatsiyaga o‘xshash savol", 0, SQ("Saytning navigatsiya menyusi uchun HTML5 semantik tegi qaysi?", "<nav>", ["<menu-bar>", "<aside>", "<footer>"], "Navigation.", "easy")),
    # 19476 (Attestatsiya 2024-10)
    "10.1.09": A("Attestatsiya, 2024-oktabr", 0, q_width(600, [("180px", 159), ("160px", 209), ("35%", 111), (None, 160)])),
    # 735 (Attestatsiya 2022)
    "10.1.10": A("Attestatsiya, 2022", 0, SQ("Hosting qanday xizmat?", "veb-sayt uchun serverda joy ajratib beradi", ["sayt uchun nom o‘ylab beradi", "saytni tarjima qiladi", "rasmlarni siqadi"],
                                             "Hosting — joy.", "easy")),
}
ATT102 = {
    "10.2.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Tashqi CSS faylni HTML ga ulash to‘g‘ri yozuvi?", "<link rel=\"stylesheet\" href=\"style.css\">",
                                                        ["<style src=\"style.css\">", "<css href=\"style.css\">", "<script src=\"style.css\">"], "link.", "easy")),
    "10.2.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("class=\"title\" bo‘lgan barcha elementlarni tanlovchi CSS selektor?", ".title", ["#title", "title", "*title"], "Nuqta — sinf.", "easy")),
    # 23768 (Attestatsiya 2026-10)
    "10.2.03": A("Attestatsiya, 2026-oktabr", 0, code_q(S("CSS: .box {color:green} .box p {color:magenta} .box span {color:blue} .box span+h1+p {color:red} .box p+h1+span {color:orange} "
                                                            ".box span+h1 {color:yellow}. HTML: <div class=\"box\"><span>A</span><h1>B</h1><p>C</p></div>. A, B va C qanday rangda ko‘rinadi?",
                                                            ["ko‘k, sariq, qizil", "ko‘k, yashil, pushti", "yashil, sariq, qizil", "to‘q sariq, sariq, pushti"], 0,
                                                            ["A — .box span (ko‘k); B — .box span+h1 (sariq).", "C: .box span+h1+p (0,1,3) > .box p (0,1,1) — qizil."], "hard"),
                                                        ".box {color:green}\n.box p {color:magenta}\n.box span {color:blue}\n.box span+h1+p {color:red}\n.box p+h1+span {color:orange}\n.box span+h1 {color:yellow}",
                                                        "css")),
    # 18371 (Attestatsiya 2026-04) — natija rasmli; bir qism matn shaklida
    "10.2.04": A("Attestatsiya, 2026-aprel", 0, code_q(S("CSS: *{color:green} body{color:red} ol{color:red} li{color:blue} p{color:green} .p1{color:black} #id2{color:magenta}. HTML: "
                                                           "<li class=\"p1\" id=\"id2\"><p>Social networks …</p></li>. «Social networks» matni qanday rangda?", ["yashil", "pushti", "qora", "ko‘k"], 0,
                                                           ["Matn <p> ichida; p ga bevosita p{color:green} qo‘llanadi.", "li#id2 (pushti) — faqat meros, bevosita qoida ustun."], "hard"),
                                                       "*{color:green; font-weight:bold;}\nbody{color:red;}\nol{color:red;}\nli{color:blue;}\np{color:green;}\n.p1{color:black;}\n#id2{color:magenta;}",
                                                       "css")),
    "10.2.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("Matnni kursiv (og‘ma) qiladigan CSS xossasi?", "font-style: italic", ["font-weight: italic", "text-style: italic", "font: slant"],
                                                        "font-style.", "easy")),
    # 19465 (Attestatsiya 2024-10) / 511 (2026-04) — 511 kaliti xato (0 px)
    "10.2.06": A("Attestatsiya, 2024-oktabr", 0, SQ("CSS da p{margin: 15px;} berilgan. Ketma-ket kelgan ikkita <p> orasidagi vertikal masofa qanday?", "15 px",
                                                    ["30 px", "0 px", "ma’lumotlar yetarli emas"], "Vertikal marginlar birlashadi (collapsing) — kattasi: 15 px.", "medium")),
    "10.2.07": A("Attestatsiyaga o‘xshash savol", 0, SQ("Sahifa aylantirilganda ham ekranda bir joyda turadigan sarlavha uchun position qiymati?", "fixed", ["static", "relative", "absolute"],
                                                        "Fixed — ekranga nisbatan.", "easy")),
    "10.2.08": A("Attestatsiyaga o‘xshash savol", 0, SQ("Ekran kengligi 768px dan kichik bo‘lganda uslub qo‘llash uchun?", "@media (max-width: 767px) { … }",
                                                        ["@media (min-width: 768px) { … }", "@screen small { … }", "@media print { … }"], "max-width.", "medium")),
}

if __name__ == "__main__":
    yoz("10.1", [(f"10.1.{i:02d}", [t]) for i, t in enumerate([h01, h02, h03, h04, h05, h06, h07, h08, h09, h10], 1)], ATT101)
    yoz("10.2", [(f"10.2.0{i}", [t]) for i, t in enumerate([c01, c02, c03, c04, c05, c06, c07, c08], 1)], ATT102)

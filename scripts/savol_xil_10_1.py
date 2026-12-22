"""10.1 HTML — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, KX, M, add


def grid_cells(rows):
    """Har qatordagi colspan lar ro'yxati → jami ustunlar soni (rowspansiz jadval)."""
    widths = {sum(r) for r in rows}
    assert len(widths) == 1
    return widths.pop()


TBL = [[1, 1, 1], [2, 1], [3]]

QS = {
    "10.1.01": [
        M(0, "HTML tegini vazifasi bilan moslashtiring.", [
            ("<html>", "butun hujjatni o‘raydigan ildiz teg"), ("<head>", "xizmat ma’lumotlari (sarlavha, kodlash, uslublar)"),
            ("<title>", "brauzer varag‘idagi sarlavha"), ("<body>", "sahifada ko‘rinadigan mazmun"), ("<!DOCTYPE html>", "hujjat HTML5 ekanini bildiradi")],
            ["HTML hujjat tuzilishi: DOCTYPE → html → head + body.", "title — varaq nomi, body — ko‘rinadigan qism."], difficulty="easy"),
        K(0, "<head> ichida odatda qaysi teglar bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["<title>", "<meta charset=\"utf-8\">", "<link rel=\"stylesheet\">", "<h1>", "<table>"], [0, 1, 2],
          ["head — xizmat ma’lumotlari.", "h1 va table — body ichidagi mazmun."]),
    ],
    "10.1.02": [
        M(0, "Matn formatlash tegini natija bilan moslashtiring.", [
            ("<b>", "qalin"), ("<i>", "kursiv"), ("<u>", "tagiga chizilgan"), ("<sup>", "yuqori indeks (x³)"), ("<sub>", "pastki indeks (H₂O)"),
            ("<del>", "ustidan chizilgan")],
            ["b — bold, i — italic, u — underline.", "sup — superscript, sub — subscript."], difficulty="easy"),
        K(0, "Qaysi teglar matnni qalin yoki ajratilgan qilib ko‘rsatadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["<b>", "<strong>", "<mark>", "<br>", "<hr>"], [0, 1, 2],
          ["strong — muhim (qalin), mark — sariq fon bilan ajratish.", "br — qator uzish, hr — gorizontal chiziq."]),
    ],
    "10.1.03": [
        M(0, "Tegni vazifasi bilan moslashtiring.", [
            ("<h1>", "eng katta sarlavha"), ("<p>", "abzats"), ("<ul>", "markerli ro‘yxat"), ("<ol>", "raqamlangan ro‘yxat"), ("<li>", "ro‘yxat elementi")],
            ["h1–h6 — sarlavhalar, h1 eng kattasi.", "ul — unordered, ol — ordered."], difficulty="easy"),
        KX(0, "<ol start=\"3\" type=\"A\"><li>…</li><li>…</li><li>…</li></ol> ro‘yxati haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("birinchi element «C» bilan belgilanadi", True), ("oxirgi element «E» bilan belgilanadi", True), ("bu raqamlangan ro‘yxat", True),
            ("birinchi element «A» bilan belgilanadi", False), ("bu markerli ro‘yxat", False)],
           ["start — boshlanish raqami, type=\"A\" — katta harflar.", "3-harf — C, keyin D, E."]),
    ],
    "10.1.04": [
        M(0, "Havolani u ochadigan narsa bilan moslashtiring.", [
            ("<a href=\"https://edu.uz\">", "boshqa sayt"), ("<a href=\"#bob2\">", "shu sahifadagi id=\"bob2\" joy"),
            ("<a href=\"mailto:ali@mail.uz\">", "pochta dasturida xat yozish"), ("<a href=\"tel:+998901234567\">", "telefon qo‘ng‘irog‘i"),
            ("<a href=\"fayl.pdf\" download>", "faylni yuklab olish")],
            ["href — havola manzili.", "# — sahifa ichidagi joy, mailto — pochta, tel — telefon."]),
        K(0, "<a href=\"https://edu.uz\" target=\"_blank\">EDU</a> havolasi haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["yangi varaqda ochiladi", "sahifada «EDU» matni ko‘rinadi", "manzil href atributida", "joriy varaqni yopadi", "rasm sifatida ko‘rinadi"],
          [0, 1, 2],
          ["target=\"_blank\" — yangi varaq.", "Teglar orasidagi matn — havola matni."]),
    ],
    "10.1.05": [
        M(0, "<img> atributini vazifasi bilan moslashtiring.", [
            ("src", "rasm fayli manzili"), ("alt", "rasm ochilmasa ko‘rinadigan matn"), ("width", "rasm kengligi"), ("title", "sichqoncha olib kelinganda chiqadigan izoh")],
            ["src — source, alt — alternative.", "width — kenglik, title — maslahat matni."]),
        K(0, "Qaysi teglar multimedia qo‘yadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["<video>", "<audio>", "<iframe> (masalan, YouTube video)", "<table>", "<form>"], [0, 1, 2],
          ["video, audio va iframe — media yoki tashqi sahifa.", "table va form — jadval va forma."]),
    ],
    "10.1.06": [
        M(0, "Jadval tegini yoki atributini vazifasi bilan moslashtiring.", [
            ("<tr>", "jadval qatori"), ("<td>", "oddiy katak"), ("<th>", "sarlavha katagi"), ("colspan", "kataklarni gorizontal birlashtirish"),
            ("rowspan", "kataklarni vertikal birlashtirish")],
            ["tr — table row, td — table data, th — table header.", "col — ustun, row — qator."]),
        KX(0, "Jadvalda 3 ta qator: 1-qatorda 3 ta oddiy <td>; 2-qatorda <td colspan=\"2\"> va <td>; 3-qatorda <td colspan=\"3\">. "
              "Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"jadvalda {grid_cells(TBL)} ta ustun bor", True), (f"jami {sum(len(r) for r in TBL)} ta <td> tegi bor", True),
            ("3-qatordagi katak butun kenglikni egallaydi", True), ("jadvalda 6 ta ustun bor", False), ("2-qatorda 3 ta katak ko‘rinadi", False)],
           ["Ustunlar soni — qatordagi colspan lar yig‘indisi.", "1-qator: 1 + 1 + 1 = 3."]),
    ],
    "10.1.07": [
        M(0, "<input> turini vazifasi bilan moslashtiring.", [
            ("type=\"password\"", "parol (yashirin belgilar)"), ("type=\"radio\"", "bir nechta variantdan bittasini tanlash"),
            ("type=\"checkbox\"", "bir nechta variantni belgilash"), ("type=\"email\"", "elektron pochta manzili"), ("type=\"submit\"", "formani yuborish tugmasi")],
            ["Tur nomi maydon vazifasini aytadi.", "radio — bitta, checkbox — bir nechta."]),
        K(0, "Qaysilari forma elementlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["<input>", "<select>", "<textarea>", "<img>", "<nav>"], [0, 1, 2],
          ["Forma elementlari ma’lumot kiritadi.", "img — rasm, nav — navigatsiya."]),
    ],
    "10.1.08": [
        M(0, "Semantik tegni vazifasi bilan moslashtiring.", [
            ("<header>", "sahifa yoki bo‘limning yuqori qismi"), ("<nav>", "navigatsiya menyusi"), ("<main>", "asosiy mazmun"),
            ("<article>", "mustaqil maqola"), ("<footer>", "pastki qism (mualliflik, kontaktlar)")],
            ["Semantik teglar mazmunning ma’nosini bildiradi.", "header — tepa, footer — past, nav — menyu."]),
        K(0, "Qaysilari semantik teglar? Barcha to‘g‘ri javoblarni belgilang.",
          ["<section>", "<aside>", "<article>", "<div>", "<span>"], [0, 1, 2],
          ["Semantik teg — ma’noli nom.", "div va span — ma’nosiz konteynerlar."]),
    ],
    "10.1.09": [
        M(0, "Kod bo‘lagini brauzerda ko‘rinishi bilan moslashtiring.", [
            ("H<sub>2</sub>O", "H₂O"), ("x<sup>2</sup>", "x²"), ("&lt;p&gt;", "<p>"), ("5 &amp; 6", "5 & 6"), ("&copy; 2026", "© 2026")],
            ["sub — pastki, sup — yuqori indeks.", "&lt; — <, &amp; — &, &copy; — ©."]),
        K(0, "<pre> tegi haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["probellarni saqlaydi", "qator uzilishlarini saqlaydi", "odatda bir xil kenglikdagi shriftda chiqaradi", "matnni qalin qiladi", "rasm qo‘yadi"],
          [0, 1, 2],
          ["pre — preformatted (oldindan formatlangan) matn.", "Qalin — b/strong, rasm — img."]),
    ],
    "10.1.10": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("domen", "saytning Internetdagi nomi"), ("hosting", "sayt fayllari joylashgan server xizmati"), ("index.html", "saytning bosh sahifasi fayli"),
            ("FTP", "fayllarni serverga yuklash protokoli"), ("SSL sertifikat", "https orqali shifrlangan ulanish")],
            ["Domen — nom, hosting — joy.", "index.html — bosh sahifa."]),
        K(0, "Saytni Internetda nashr qilish uchun nima kerak? Barcha to‘g‘ri javoblarni belgilang.",
          ["domen nomi", "hosting (server)", "sayt fayllarini serverga yuklash", "printer", "skaner"], [0, 1, 2],
          ["Sayt — serverdagi fayllar va ularga nom.", "Printer va skaner kerak emas."]),
    ],
}

if __name__ == "__main__":
    add("10.1", QS)

"""6.1 «MS Word» dars oqimi: app/content/oqim/6.1.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 79 ta — tezkor tugmalar 30, jadval 11, jadvalda hisoblash 13,
maxsus belgilar 8, tekshirish 10). Manbadagi kalit xatosi: 153 («jadvalga qator qo‘shish tugmasi») — to'g'risi Tab
(oxirgi katakda; manbada Shift+Tab). Word jadvali formulalari kod bilan hisoblanadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_6_1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

t01 = bilim("Word oynasi va interfeysi",
            "Word 2007 dan boshlab menyu o‘rniga lenta (Ribbon) — yorliqlar: Fayl, Главная (Bosh), Вставка (Qo‘yish), Дизайн/Конструктор, Макет "
            "(Разметка страницы), Ссылки, Рассылки, Рецензирование, Вид. Tez kirish paneli — oynaning yuqori chap burchagida. Ochilganda: Главная "
            "yorlig‘i, «Обычный» uslubi, chapdan tekislash faol; ko‘rinish — «Разметка страницы» (sahifa belgisi). Holat satri — pastda (sahifa, so‘zlar "
            "soni, til, masshtab). Hujjat kengaytmasi: Word 2007+ — .docx, Word 97–2003 — .doc.",
            Q("Word 2007 da lenta (Ribbon) bormi?", ["ha, menyu o‘rniga lenta", "yo‘q, faqat menyu", "faqat Word 2003 da", "faqat Excel da"], 0, "To‘g‘ri: 2007 dan lenta interfeysi."),
            ["Lenta yorliqlari: Главная, Вставка, Макет, Ссылки, Рецензирование, Вид.", "Holat satri — pastda; tez kirish paneli — yuqori chapda.", ".docx — 2007+, .doc — eski format."],
            [SQ("Word 2007+ hujjat fayli kengaytmasi qaysi?", "«.docx» kengaytmasi", ["«.xlsx» kengaytmasi", "«.pptx» kengaytmasi", "«.txt» kengaytmasi"], "Word — .docx."),
             SQ("Word ochilganda qaysi yorliq faol bo‘ladi?", "Главная (Bosh)", ["Вставка", "Вид", "Рецензирование"], "Bosh yorliq."),
             SQ("Word ochilganda qaysi uslub faol?", "Обычный (Oddiy)", ["Заголовок 1", "Название", "Цитата"], "Standart uslub."),
             SQ("Sahifalar va so‘zlar soni qayerda ko‘rinadi?", "holat satrida (pastda)", ["lentada", "tez kirish panelida", "chizg‘ichda"], "Status bar."),
             SQ("Rasm, jadval, sahifa raqami qaysi yorliqda qo‘yiladi?", "Вставка (Qo‘yish)", ["Главная", "Вид", "Рассылки"], "Insert."),
             SQ("Imlo tekshirish va izohlar qaysi yorliqda?", "Рецензирование", ["Вставка", "Макет", "Ссылки"], "Review."),
             SQ("Mundarija va izohlar (snoska) qaysi yorliqda?", "Ссылки", ["Главная", "Вставка", "Рассылки"], "References.", "medium"),
             SQ("Hujjatni 2003 formatida saqlash kengaytmasi?", "«.doc» kengaytmasi", ["«.docx» kengaytmasi", "«.odt» kengaytmasi", "«.rtf» kengaytmasi"], "Word 97–2003 — .doc.", "medium"),
             SQ("Tez kirish paneli qayerda joylashgan?", "oynaning yuqori chap burchagida", ["holat satrida", "o‘ng chetda", "hujjat ichida"], "Quick Access Toolbar."),
             SQ("Chizg‘ichni (lineyka) ko‘rsatish qaysi yorliqda?", "Вид (Ko‘rinish)", ["Главная", "Вставка", "Рецензирование"], "View → Линейка.", "medium"),
             SQ("Word ochilganda hujjat qaysi rejimda ko‘rinadi?", "«Разметка страницы» (sahifa belgilash)", ["«Черновик»", "«Структура»", "«Режим чтения»"], "Print Layout.", "medium")])

t02 = bilim("Matn kiritish, belgilash va tahrirlash",
            "Belgilash: so‘z ustida 2 marta bosish — so‘z; 3 marta — abzas; chap maydonda (chetda) 1 marta — qator, 2 marta — abzas, 3 marta — butun "
            "hujjat; Ctrl+A — hammasi; Shift + strelka — belgidan-belgiga; Ctrl + bosish — gap. O‘chirish: Backspace — kursordan chapdagi, Delete — "
            "o‘ngdagi; abzas oxirida Delete — keyingi abzasni ulaydi. Enter — yangi abzas, Shift+Enter — yangi qator (abzas emas), Ctrl+Enter — yangi "
            "sahifa. Ctrl+Z — bekor qilish, Ctrl+Y — qaytarish.",
            Q("So‘z ustida sichqoncha 3 marta bosilsa nima belgilanadi?", ["shu so‘z turgan abzas", "shu so‘z", "shu qator", "butun hujjat"], 0, "To‘g‘ri: 2 marta — so‘z, 3 marta — abzas."),
            ["2 marta — so‘z, 3 marta — abzas.", "Chap maydonda: 1 — qator, 2 — abzas, 3 — hujjat.", "Delete abzas oxirida — ulash."],
            [SQ("So‘z ustida sichqoncha 2 marta bosilsa?", "shu so‘z belgilanadi", ["abzas belgilanadi", "qator belgilanadi", "kontekst menyu chiqadi"], "Double click — so‘z."),
             SQ("Kursor abzas oxirida. Keyingi abzasni ulash uchun qaysi tugma?", "Delete", ["Backspace", "Enter", "Tab"], "Delete — o‘ngdagi belgi (abzas belgisi).", "medium"),
             SQ("Yangi sahifaga o‘tish (sahifa uzilishi) tugmalari?", "Ctrl+Enter", ["Shift+Enter", "Alt+Enter", "Enter"], "Page break."),
             SQ("Abzas ichida yangi qatorga o‘tish (abzassiz)?", "Shift+Enter", ["Ctrl+Enter", "Enter", "Tab"], "Line break.", "medium"),
             SQ("Butun hujjatni belgilash tugmalari?", "Ctrl+A", ["Ctrl+S", "Ctrl+H", "Ctrl+E"], "Select All."),
             SQ("Chap maydonda sichqoncha 1 marta bosilsa?", "shu qator belgilanadi", ["abzas belgilanadi", "butun hujjat", "so‘z"], "Left margin click — qator.", "medium"),
             SQ("Kursordan chapdagi belgini o‘chirish tugmasi?", "Backspace", ["Delete", "Esc", "Insert"], "Orqaga o‘chirish."),
             SQ("Oxirgi amalni bekor qilish tugmalari?", "Ctrl+Z", ["Ctrl+Y", "Ctrl+X", "Esc"], "Undo."),
             SQ("Gapni belgilash usuli?", "Ctrl bosib turib gap ichida bosish", ["Alt bilan bosish", "3 marta bosish", "Shift+Tab"], "Ctrl + click.", "hard"),
             SQ("Belgilangan matnni qirqib olish tugmalari?", "Ctrl+X", ["Ctrl+C", "Ctrl+V", "Ctrl+B"], "Cut."),
             SQ("Insert tugmasi nima qiladi?", "qo‘shish/almashtirish (ustiga yozish) rejimini almashtiradi", ["yangi sahifa qo‘shadi", "rasm qo‘yadi", "hujjatni saqlaydi"],
                "Overtype rejimi.", "medium")])

t03 = bilim("Shriftni formatlash",
            "Shrift: nomi (Times New Roman), o‘lchami (pt), uslubi — qalin (Ctrl+B), kursiv (Ctrl+I), tagi chizilgan (Ctrl+U), ikki chiziq tagi "
            "(Ctrl+Shift+D); yuqori indeks x² (Ctrl+Shift+=), quyi indeks x₂ (Ctrl+=). Shift+F3 — registrni almashtirish (KATTA/kichik/Bosh). "
            "Ctrl+Shift+> / Ctrl+] — shriftni kattalashtirish, Ctrl+Shift+< / Ctrl+[ — kichraytirish. Ctrl+D — «Shrift» oynasi; Ctrl+Probel — "
            "belgi formatini bekor qilish; Ctrl+Shift+C / V — formatni nusxalash/qo‘yish (format namunasi — mo‘yqalam).",
            Q("Matnni katta/kichik harflarga o‘tkazish tugmalari?", ["Shift+F3", "Ctrl+F3", "Alt+F3", "F7"], 0, "To‘g‘ri: Shift+F3 — registr."),
            ["B — Bold, I — Italic, U — Underline.", "Indekslar: Ctrl+= quyi, Ctrl+Shift+= yuqori.", "Shift+F3 — registr; Ctrl+D — Shrift oynasi."],
            [SQ("Qalin shrift tugmalari?", "Ctrl+B", ["Ctrl+I", "Ctrl+U", "Ctrl+Q"], "Bold."),
             SQ("Kursiv (yotiq) tugmalari?", "Ctrl+I", ["Ctrl+B", "Ctrl+K", "Ctrl+J"], "Italic."),
             SQ("Tagiga ikki chiziq tortish?", "Ctrl+Shift+D", ["Ctrl+U", "Ctrl+D", "Ctrl+Shift+U"], "Double underline.", "medium"),
             SQ("Quyi indeks (x₂) tugmalari?", "Ctrl+=", ["Ctrl+Shift+=", "Ctrl+-", "Alt+="], "Subscript.", "medium"),
             SQ("Yuqori indeks (x²) tugmalari?", "Ctrl+Shift+=", ["Ctrl+=", "Ctrl+2", "Shift+2"], "Superscript.", "medium"),
             SQ("«Shrift» muloqot oynasini ochish?", "Ctrl+D", ["Ctrl+F", "Ctrl+P", "Ctrl+O"], "Font dialog.", "medium"),
             SQ("Shrift o‘lchamini bir qadam kattalashtirish?", "Ctrl+Shift+>", ["Ctrl+Shift+<", "Ctrl+>", "Alt+>"], "Grow font.", "medium"),
             SQ("Belgi formatini bekor qilish?", "Ctrl+Probel", ["Ctrl+Z", "Esc", "Ctrl+Q"], "Clear character formatting.", "hard"),
             SQ("Formatni nusxalash vositasi qaysi?", "Format namunasi (mo‘yqalam)", ["Qirqish", "Almashtirish", "Kolontitul"], "Format Painter."),
             SQ("Shrift o‘lchami qaysi birlikda o‘lchanadi?", "punkt (pt)", ["piksel", "santimetr", "dyuym"], "Point."),
             SQ("Belgilangan matnning tagiga chizish?", "Ctrl+U", ["Ctrl+I", "Ctrl+B", "Ctrl+L"], "Underline.")])

t04 = bilim("Abzasni formatlash va ro‘yxatlar",
            "Tekislash: chapga — Ctrl+L, markazga — Ctrl+E, o‘ngga — Ctrl+R, ikki tomondan (kenglik bo‘yicha) — Ctrl+J. Qatorlar oralig‘i: Ctrl+1 — "
            "birlik, Ctrl+2 — ikkilik, Ctrl+5 — 1,5. Xatboshi (otstup), abzas oldidan/keyin interval — «Абзац» oynasida. Ro‘yxatlar: markerli "
            "(Ctrl+Shift+L), raqamli, ko‘p darajali; Tab — darajani pasaytirish, Shift+Tab — ko‘tarish. Abzas belgisi ¶ — «Отобразить все знаки» (Ctrl+*).",
            Q("Matnni markaz bo‘yicha tekislash?", ["Ctrl+E", "Ctrl+C", "Ctrl+M", "Ctrl+J"], 0, "To‘g‘ri: E — cEnter."),
            ["L — Left, E — cEnter, R — Right, J — Justify.", "Ctrl+1/2/5 — interval.", "Ctrl+Shift+L — markerli ro‘yxat."],
            [SQ("Ikki tomondan (kenglik bo‘yicha) tekislash?", "Ctrl+J", ["Ctrl+E", "Ctrl+W", "Ctrl+B"], "Justify."),
             SQ("O‘ngga tekislash?", "Ctrl+R", ["Ctrl+L", "Ctrl+O", "Ctrl+E"], "Right."),
             SQ("Chapga tekislash?", "Ctrl+L", ["Ctrl+R", "Ctrl+J", "Ctrl+H"], "Left."),
             SQ("Markerli ro‘yxat yaratish tugmalari?", "Ctrl+Shift+L", ["Ctrl+L", "Ctrl+Shift+M", "Alt+L"], "List bullet.", "medium"),
             SQ("Qatorlar orasini 1,5 qilish?", "Ctrl+5", ["Ctrl+1", "Ctrl+2", "Ctrl+15"], "1,5 interval.", "medium"),
             SQ("Ro‘yxat bandini ichki darajaga tushirish?", "Tab tugmasi", ["Shift+Tab tugmalari", "Enter tugmasi", "Ctrl+Tab tugmalari"], "Demote."),
             SQ("Yashirin belgilarni (¶) ko‘rsatish?", "«Отобразить все знаки» (Ctrl+*)", ["Ctrl+P", "F7", "Shift+F3"], "Show formatting marks.", "medium"),
             SQ("Abzasning birinchi qatori chekinishi nima deyiladi?", "xatboshi (krasnaya stroka)", ["kolontitul", "snoska", "ustun"], "First line indent."),
             SQ("Mulohazalar: Ali — «Ctrl+Shift+L markerli ro‘yxat hosil qiladi», Vali — «Ctrl+Shift+D ikki chiziq tagini hosil qiladi». Qaysilari rost?", "ikkalasi ham rost",
                ["faqat Ali", "faqat Vali", "ikkalasi ham yolg‘on"], "Ikkala tugma ham to‘g‘ri.", "medium"),
             SQ("Abzasdan keyingi interval qayerda sozlanadi?", "«Абзац» oynasida", ["«Шрифт» oynasida", "«Стили» panelida", "holat satrida"], "Paragraph spacing."),
             SQ("Qatorlar orasini ikkilik qilish?", "Ctrl+2", ["Ctrl+1", "Ctrl+5", "Ctrl+D"], "Double spacing.")])

t05 = bilim("Sahifa parametrlari",
            "«Макет» (Разметка страницы): maydonlar (chekinishlar), yo‘nalish — kitob (portret) yoki albom (landshaft), o‘lcham (A4 — 210 × 297 mm), "
            "ustunlar (kolonkalar), uzilishlar (sahifa, bo‘lim). Kolontitullar — sahifaning yuqori va pastki qismidagi takrorlanuvchi matn (sarlavha, "
            "sahifa raqami); «Вставка → Колонтитулы». Sahifa raqami — «Вставка → Номер страницы». Fon, chegara, suv belgisi (podlojka) — «Дизайн».",
            Q("Kolontitullar sahifaning qaysi qismida bo‘ladi?", ["yuqorisida va pastida", "faqat yuqorisida", "faqat pastida", "ixtiyoriy qismida"], 0,
              "To‘g‘ri: yuqori va pastki kolontitul."),
            ["Maydon, yo‘nalish, o‘lcham, ustun — «Макет».", "Sahifa raqami, kolontitul — «Вставка».", "A4 — 210 × 297 mm."],
            [SQ("Sahifalarni raqamlash buyrug‘i qaysi lentada?", "Вставка (Qo‘yish)", ["Главная", "Ссылки", "Вид"], "Insert → Номер страницы."),
             SQ("Sahifani albom (gorizontal) holatiga o‘tkazish qayerda?", "Макет → Ориентация", ["Главная → Абзац", "Вид → Масштаб", "Вставка → Таблица"], "Orientation."),
             SQ("A4 varaq o‘lchami qancha?", "210 × 297 mm", ["148 × 210 mm", "297 × 420 mm", "216 × 279 mm"], "ISO A4.", "medium"),
             SQ("Matnni gazetadek 2 ustunga bo‘lish qayerda?", "Макет → Колонки", ["Вставка → Таблица", "Главная → Список", "Вид → Разделить"], "Columns."),
             SQ("Suv belgisi (podlojka) qaysi yorliqda?", "Дизайн (Конструктор)", ["Главная", "Ссылки", "Рассылки"], "Watermark.", "medium"),
             SQ("Sahifa maydonlari nima?", "matn bilan varaq cheti orasidagi bo‘sh joylar", ["sahifa raqamlari", "jadval kataklari", "rasm chegaralari"], "Margins."),
             SQ("Kitob (portret) yo‘nalishi qanday?", "vertikal", ["gorizontal", "diagonal", "teskari"], "Portrait."),
             SQ("Bo‘lim uzilishi nima uchun kerak?", "hujjat qismlarida turli sahifa parametrlari qo‘llash uchun", ["so‘zni bo‘lish uchun", "jadval yaratish uchun", "imlo tekshirish uchun"],
                "Section break.", "medium"),
             SQ("Sahifa chegarasi (ramka) qayerda qo‘yiladi?", "Дизайн → Границы страниц", ["Главная → Шрифт", "Вставка → Фигуры", "Вид → Сетка"], "Page borders.", "medium"),
             SQ("Pastki kolontitulda odatda nima joylashadi?", "sahifa raqami", ["sarlavha shrifti", "jadval", "imlo xatolari"], "Footer."),
             SQ("Kolontitul qaysi yorliqdan qo‘yiladi?", "Вставка → Колонтитулы", ["Главная → Стили", "Рецензирование", "Рассылки"], "Header/Footer.")])

t06 = bilim("Jadvallar",
            "Jadval: Вставка → Таблица (qatorlar × ustunlar). Kataklar orasida Tab — keyingi katakka, Shift+Tab — oldingisiga; oxirgi katakda Tab — "
            "yangi qator qo‘shadi. Belgilangan qator/ustun Backspace bilan o‘chiriladi (Delete — faqat mazmunini). Kataklarni birlashtirish/bo‘lish, "
            "chegara va to‘ldirish — «Макет»/«Конструктор» (jadval bilan ishlash). Jadvalni matnga aylantirish va aksincha. SmartArt — diagrammalar "
            "(Процесс, Иерархия, Матрица, Список, Цикл).",
            Q("Jadvalning oxirgi katagida Tab bosilsa?", ["yangi qator qo‘shiladi", "jadval o‘chadi", "kursor jadvaldan chiqadi", "hech narsa"], 0, "To‘g‘ri: Tab — yangi qator."),
            ["Tab — keyingi katak, oxirgisida — yangi qator.", "Backspace — belgilangan qator/ustunni o‘chiradi; Delete — mazmunini.", "Birlashtirish — «Макет → Объединить ячейки»."],
            [SQ("Kataklar orasida oldingi katakka o‘tish?", "Shift+Tab", ["Tab", "Ctrl+Tab", "Alt+Tab"], "Orqaga."),
             SQ("Jadvalning belgilangan qatorini klaviatura bilan o‘chirish?", "Backspace", ["Delete", "Esc", "Ctrl+X+Tab"], "Backspace — qatorni o‘chiradi.", "medium"),
             SQ("Belgilangan kataklarda Delete bosilsa?", "kataklar mazmuni o‘chadi, jadval tuzilmasi qoladi", ["qatorlar o‘chadi", "jadval yo‘qoladi", "yangi qator qo‘shiladi"], "Delete — mazmun.", "medium"),
             SQ("Bir nechta katakni bittaga aylantirish?", "kataklarni birlashtirish", ["kataklarni bo‘lish", "jadvalni bo‘lish", "matnga aylantirish"], "Merge cells."),
             SQ("Jadval qaysi yorliqdan qo‘yiladi?", "Вставка → Таблица", ["Главная → Таблица", "Вид → Таблица", "Ссылки → Таблица"], "Insert Table."),
             SQ("SmartArt «Иерархия» qanday diagramma?", "daraxtsimon tuzilma (tashkiliy chizma)", ["ketma-ket bosqichlar", "ro‘yxat", "doiraviy jarayon"], "Hierarchy.", "medium"),
             SQ("SmartArt «Процесс» qanday diagramma?", "ketma-ket bosqichlar (strelkalar)", ["daraxt", "matritsa", "piramida"], "Process.", "medium"),
             SQ("Jadval chegaralari va ranglari qayerda sozlanadi?", "jadval Конструктор yorlig‘ida", ["Рассылки yorlig‘ida", "holat satrida", "Вид yorlig‘ida"], "Table Design."),
             SQ("Matnni jadvalga aylantirish uchun matn qanday ajratilgan bo‘lishi kerak?", "tabulyatsiya, vergul yoki boshqa belgi bilan", ["faqat probel bilan", "faqat raqamlar bilan", "ajratish shart emas"],
                "Ajratuvchi belgi.", "hard"),
             SQ("Jadvalga yangi ustun qo‘shish qayerda?", "Макет → Вставить слева/справа", ["Главная → Абзац", "Вид → Линейка", "Рецензирование → Создать примечание"], "Insert column.", "medium"),
             SQ("Jadval ustun kengligini kataklar mazmuniga moslash?", "«Автоподбор по содержимому»", ["«Объединить ячейки»", "«Разделить таблицу»", "«Сортировка»"], "AutoFit.", "hard")])

# ================= 6.1.11 — Word jadvalida hisoblash =================


def wcalc(row, func, d="medium"):
    names = "ABCDEFG"[:len(row)]
    vals = dict(zip(names, row))
    r = {"SUM": sum(row), "MAX": max(row), "MIN": min(row), "AVERAGE": sum(row) / len(row), "PRODUCT": 1}[func]
    if func == "PRODUCT":
        for v in row:
            r *= v
    r = int(r) if float(r).is_integer() else str(r).replace(".", ",")
    cells = ", ".join(f"{k}1 = {v}" for k, v in vals.items())
    return O(f"Word jadvalining 1-qatori: {cells}. Keyingi katakka ={func}(LEFT) formulasi qo‘yildi. Natija?", r,
             [f"LEFT — chapdagi barcha sonli kataklar: {', '.join(map(str, row))}.", f"{func} = {r}."], d)


t11 = tur("Word jadvalida hisoblash", "hisob", [
    T("Formula: = funksiya(yo‘nalish yoki kataklar)",
      "Word jadvalida: Макет → Формула (fx). Funksiyalar: SUM (yig‘indi), AVERAGE (o‘rta arifmetik), MAX, MIN, PRODUCT (ko‘paytma), COUNT, ABS, "
      "ROUND, MOD, INT, AND, OR, IF, DEFINED (argument aniqlangan va xatosiz bo‘lsa 1, aks holda 0). Yo‘nalishlar: LEFT (chapdagi), ABOVE "
      "(yuqoridagi), RIGHT, BELOW. Kataklar Excel kabi: A1, B2 (ustun — harf, qator — raqam), diapazon A1:C1. Formula natijasi maydon: ma’lumot "
      "o‘zgarsa F9 bilan yangilanadi."),
    Q("Word da o‘rta arifmetikni hisoblovchi funksiya?", ["AVERAGE", "SUM", "MEAN", "MIDDLE"], 0, "To‘g‘ri: AVERAGE."),
], [M("Hisoblash", ["Yo‘nalish yoki diapazondagi sonlarni yozing.", "Funksiyani qo‘llang.", "Murakkab formulada amallarni tartib bilan bajaring."])],
    [wcalc([75, 50, 25], "SUM", "easy"), wcalc([12, 18, 30], "AVERAGE"), wcalc([7, 5, 13, 11], "MAX", "easy"), wcalc([2, 3, 4], "PRODUCT"),
     O("A1 = 75, B1 = 50, C1 = 25. =SUM(A1:C1)/C1/2 natijasi?", 3, ["SUM = 150.", "150 / 25 / 2 = 3."], "medium"),
     O("A1 = 7, B1 = 5, C1 = 13, D1 = 11. =MAX(A1:D1) − MIN(A1:D1) natijasi?", 8, ["MAX = 13, MIN = 5.", "13 − 5 = 8."], "medium"),
     O("A1 = 10, A2 = 20, A3 = 45. A4 ga =AVERAGE(ABOVE) qo‘yildi. Natija?", 25, ["ABOVE — yuqoridagi: 10, 20, 45.", "75 / 3 = 25."], "easy"),
     O("=MOD(17; 5) natijasi?", 2, ["17 = 3 · 5 + 2."], "easy"),
     SQ("DEFINED(x) funksiyasi nima qaytaradi?", "x aniqlangan va xatosiz bo‘lsa 1, aks holda 0", ["x ning modulini", "x ning yaxlitlangan qiymatini", "x katak manzilini"], "Word maxsus funksiyasi.", "hard"),
     SQ("Word jadvalida formula qayerdan qo‘yiladi?", "jadval Макет yorlig‘i → Формула", ["Главная → Формула", "Вставка → Уравнение", "Вид → Формула"], "Layout → Formula.", "medium"),
     O("A1 = −8, B1 = 3. =ABS(A1) + B1 natijasi?", 11, ["|−8| = 8.", "8 + 3 = 11."], "easy")])

t07 = bilim("Rasm, shakl, SmartArt va formula",
            "«Вставка» yorlig‘i: Рисунки (rasm fayldan), Изображения из Интернета, Фигуры (shakllar), SmartArt (diagramma), Диаграмма, Снимок "
            "(ekran tasviri — skrinshot), WordArt (bezakli matn), Уравнение (formula, Alt+=), Символ (maxsus belgi). Rasm joylashuvi — «Обтекание текстом» "
            "(matn bilan o‘rash: в тексте, вокруг рамки, за текстом, перед текстом). Shakllarni guruhlash — Ctrl bilan belgilab «Группировать».",
            Q("Ekran tasvirini (skrinshot) Word ga qo‘yish qayerda?", ["Вставка → Снимок", "Главная → Вставить", "Вид → Снимок", "Ссылки → Снимок"], 0, "To‘g‘ri: Вставка → Иллюстрации → Снимок."),
            ["Hammasi — «Вставка».", "Formula — Уравнение (Alt+=).", "Matn bilan joylashuv — «Обтекание текстом»."],
            [SQ("Matematik formula kiritish tugmalari?", "Alt+=", ["Ctrl+=", "Shift+=", "Ctrl+F"], "Equation."),
             SQ("Bezakli (badiiy) matn qaysi vosita?", "WordArt", ["SmartArt", "Clip Art", "Снимок"], "WordArt."),
             SQ("Rasm matn orqasida turishi uchun qaysi rejim?", "«За текстом»", ["«В тексте»", "«Перед текстом»", "«Сверху и снизу»"], "Behind text.", "medium"),
             SQ("Bir nechta shaklni bitta obyektga aylantirish?", "guruhlash (Группировать)", ["birlashtirish (Объединить ячейки)", "nusxalash", "o‘chirish"], "Group."),
             SQ("Tashkiliy chizma (daraxt) qaysi vosita bilan tez yasaladi?", "SmartArt (Иерархия)", ["WordArt", "Уравнение", "Колонтитул"], "SmartArt."),
             SQ("Diagramma (grafik) qo‘yilganda ma’lumotlar qayerda kiritiladi?", "Excel jadvali oynasida", ["Word holat satrida", "kolontitulda", "izohda"], "Chart data — Excel."),
             SQ("Maxsus belgi (©, Ω) qo‘yish qayerda?", "Вставка → Символ", ["Главная → Шрифт", "Вид → Символ", "Ссылки → Символ"], "Symbol."),
             SQ("Rasmni qirqish (obrezka) qayerda?", "rasm Формат yorlig‘i → Обрезка", ["Главная → Вырезать", "Вид → Масштаб", "Вставка → Фигуры"], "Crop.", "medium"),
             SQ("Rasm matn qatori ichida belgi kabi turishi?", "«В тексте»", ["«За текстом»", "«Вокруг рамки»", "«Перед текстом»"], "In line with text.", "medium"),
             SQ("Shakl (strelka, to‘rtburchak) qo‘yish?", "Вставка → Фигуры", ["Главная → Стили", "Макет → Поля", "Рассылки → Фигуры"], "Shapes."),
             SQ("SmartArt «Матрица» qanday diagramma?", "butunning to‘rt qismga bo‘linishi (kvadrantlar)", ["ketma-ket jarayon", "daraxt", "ro‘yxat"], "Matrix.", "hard")])

t08 = bilim("Uslublar va mundarija",
            "Uslub — saqlangan format to‘plami (shrift, abzas): Обычный, Заголовок 1, 2, 3, Название. Sarlavhalarga «Заголовок» uslublari berilsa, "
            "avtomatik mundarija tuziladi: Ссылки → Оглавление; hujjat o‘zgarsa «Обновить таблицу» (F9). Navigatsiya paneli sarlavhalar bo‘yicha "
            "yuradi. Izohlar: sahifa ostidagi (snoska — Ctrl+Alt+F) va oxirgi (koncevaya). Ro‘yxat adabiyotlar, rasm nomlari — «Ссылки».",
            Q("Avtomatik mundarija uchun sarlavhalarga nima berilishi kerak?", ["«Заголовок» uslublari", "qalin shrift", "katta o‘lcham", "markazga tekislash"], 0,
              "To‘g‘ri: mundarija uslublar bo‘yicha tuziladi."),
            ["Mundarija — Ссылки → Оглавление.", "Sarlavhalar — «Заголовок 1/2/3».", "Yangilash — F9 yoki «Обновить таблицу»."],
            [SQ("Mundarija qaysi yorliqda?", "Ссылки", ["Вставка", "Главная", "Вид"], "References → TOC."),
             SQ("Hujjat o‘zgargach mundarijani yangilash?", "«Обновить таблицу» (F9)", ["mundarijani o‘chirib qayta yozish", "Ctrl+Z", "Shift+F3"], "Update field."),
             SQ("Sahifa ostidagi izoh (snoska) qo‘yish?", "Ссылки → Вставить сноску", ["Вставка → Примечание", "Рецензирование → Сноска", "Главная → Сноска"], "Footnote.", "medium"),
             SQ("Uslub nima?", "nomlangan format to‘plami (shrift va abzas sozlamalari)", ["fayl turi", "jadval turi", "rasm effekti"], "Style."),
             SQ("Standart matn uslubi nomi?", "Обычный", ["Заголовок 1", "Цитата", "Строгий"], "Normal."),
             SQ("Hujjat bo‘ylab sarlavhalar orqali tez yurish paneli?", "Navigatsiya paneli (Область навигации)", ["Tez kirish paneli", "Holat satri", "Lenta"], "Navigation pane.", "medium"),
             SQ("Rasm ostiga avtomatik raqamli nom qo‘yish?", "Ссылки → Вставить название", ["Вставка → Подпись", "Главная → Номер", "Вид → Название"], "Caption.", "hard"),
             SQ("«Заголовок 2» mundarijada qanday ko‘rinadi?", "ikkinchi daraja (ichkariroq)", ["birinchi daraja", "ko‘rinmaydi", "oxirida alohida"], "Level 2."),
             SQ("Uslubni o‘zgartirsa nima bo‘ladi?", "shu uslubdagi barcha matn formati o‘zgaradi", ["faqat belgilangan so‘z", "hech narsa", "hujjat o‘chadi"], "Bir joyda — hammasi."),
             SQ("Oxirgi izoh (hujjat oxiridagi) qanday ataladi?", "концевая сноска", ["колонтитул", "примечание", "закладка"], "Endnote.", "hard"),
             SQ("Mundarijadagi sarlavhaga bosib o‘tish uchun?", "Ctrl bosib sarlavhaga bosish", ["Alt bosib", "Shift bosib", "2 marta bosish"], "Ctrl + click.", "medium")])

t09 = bilim("Qidirish, almashtirish va tezkor tugmalar",
            "Ctrl+F — qidirish (navigatsiya paneli), Ctrl+H — almashtirish (Найти и заменить), Ctrl+G — o‘tish. Ctrl+K — giperhavola, Alt+Shift+D — "
            "joriy sana, Alt+Shift+T — vaqt, F7 — imlo, Shift+F3 — registr, F12 — «Сохранить как», Ctrl+S — saqlash, Ctrl+P — chop, Ctrl+N — yangi, "
            "Ctrl+O — ochish, Ctrl+W — yopish. Format: Ctrl+B/I/U; tekislash Ctrl+L/E/R/J; Ctrl+Shift+C/V — formatni nusxalash/qo‘yish.",
            Q("Matnni almashtirish oynasi tugmalari?", ["Ctrl+H", "Ctrl+F", "Ctrl+R", "Ctrl+A"], 0, "To‘g‘ri: Ctrl+H — Replace."),
            ["F — Find, H — replace, K — linK, G — Go to.", "Alt+Shift+D — sana, T — vaqt.", "F7 — imlo, F12 — Сохранить как."],
            [SQ("Joriy sanani qo‘yish tugmalari?", "Alt+Shift+D", ["Alt+Shift+T", "Ctrl+D", "Ctrl+Shift+D"], "Date."),
             SQ("Joriy vaqtni qo‘yish?", "Alt+Shift+T", ["Alt+Shift+D", "Ctrl+T", "Shift+T"], "Time."),
             SQ("Giperhavola qo‘yish?", "Ctrl+K", ["Ctrl+H", "Ctrl+L", "Ctrl+G"], "Hyperlink."),
             SQ("Matn qismini qidirish?", "Ctrl+F", ["Ctrl+H", "Ctrl+S", "Ctrl+Q"], "Find."),
             SQ("«Сохранить как» oynasi qaysi tugma bilan ochiladi?", "F12 tugmasi", ["F2 tugmasi", "F7 tugmasi", "Ctrl+S tugmalari"], "Save As.", "medium"),
             SQ("Ma’lum sahifaga o‘tish oynasi?", "Ctrl+G", ["Ctrl+P", "Ctrl+J", "F5+Shift"], "Go To.", "medium"),
             SQ("Matnni qalin, kursiv va tagi chizilgan qilish tugmalari qaysilar?", "Ctrl+B, Ctrl+I, Ctrl+U", ["Ctrl+Q, Ctrl+K, Ctrl+U", "Ctrl+B, Ctrl+K, Ctrl+P", "Ctrl+I, Ctrl+U, Ctrl+J"],
                "Bold, Italic, Underline."),
             SQ("Formatni xotiraga olish (nusxalash) tugmalari?", "Ctrl+Shift+C", ["Ctrl+C", "Ctrl+Shift+V", "Alt+C"], "Copy format.", "hard"),
             SQ("Hujjatni yopish tugmalari?", "Ctrl+W", ["Ctrl+Q", "Alt+F2", "Ctrl+E"], "Close window."),
             SQ("Teskari so‘roq belgisi (¿) qaysi kombinatsiya bilan chiqariladi?", "Alt+0191", ["Alt+0145", "Alt+0169", "Ctrl+Alt+?"], "Alt + kod.", "hard"),
             SQ("Ctrl+H bilan noto‘g‘ri yozilgan belgini hammasini bir yo‘la almashtirish mumkinmi?", "ha, «Заменить все» bilan", ["yo‘q, faqat qo‘lda", "faqat Excel da", "faqat bitta so‘zni"],
                "Replace All.", "easy")])

t10 = bilim("Hujjatni tekshirish va chop etish",
            "F7 — imlo va grammatika: imlo xatolari qizil to‘lqinli chiziq, grammatik — ko‘k (eski versiyalarda yashil) chiziq bilan ko‘rsatiladi. "
            "«Рецензирование»: imlo, izoh (примечание), tuzatishlarni yozib borish (Исправления), solishtirish, himoya. Ko‘rinishlar: Разметка "
            "страницы, Режим чтения, Веб-документ, Структура (hujjat tuzilishini — sarlavhalar darajasini ko‘rsatadi, qismlarni ko‘chirish oson), "
            "Черновик. Chop etish — Ctrl+P (nusxalar, sahifalar oralig‘i: 1-3, 5). Saqlash formatlari: .docx, .pdf (2007 SP2 dan), .rtf, .txt. "
            "Hujjat xossalari — Fayl → Сведения.",
            Q("Imlo xatolari qanday chiziq bilan ko‘rsatiladi?", ["qizil to‘lqinli chiziq", "yashil to‘g‘ri chiziq", "ko‘k qalin chiziq", "chiziq bilan ko‘rsatilmaydi"], 0,
              "To‘g‘ri: qizil to‘lqinli."),
            ["F7 — imlo; qizil — imlo, ko‘k/yashil — grammatika.", "«Структура» — sarlavhalar daraxti.", "Ctrl+P — chop; PDF ga saqlash mumkin."],
            [SQ("Imlo tekshirish tugmasi qaysi?", "F7 tugmasi", ["F5 tugmasi", "F12 tugmasi", "Ctrl+Shift+F7 tugmalari"], "Spelling."),
             SQ("Word da «Структура» rejimi nima?", "hujjat tuzilishini (sarlavhalar darajalarini) ko‘rsatadi, qismlarni ko‘chirish oson", ["jadval rejimi", "rasm tahrirlash rejimi", "chop etish rejimi"],
                "Outline view.", "medium"),
             SQ("Word hujjatini PDF formatida saqlash mumkinmi?", "ha, «Сохранить как» → PDF", ["yo‘q, hech qachon", "faqat Excel orqali", "faqat printer orqali"], "Save as PDF."),
             SQ("Hujjat xossalarini (muallif, hajm) qayerda ko‘rish mumkin?", "Fayl → Сведения", ["Главная → Абзац", "Вид → Масштаб", "Вставка → Объект"], "Info.", "medium"),
             SQ("Izoh (примечание) qaysi yorliqdan qo‘yiladi?", "Рецензирование", ["Ссылки", "Вставка", "Макет"], "Comment.", "medium"),
             SQ("Kiritilgan tuzatishlarni ko‘rsatib borish rejimi?", "Исправления (Track Changes)", ["Структура", "Черновик", "Режим чтения"], "Track changes.", "medium"),
             SQ("Faqat 1–3 va 5-sahifalarni chop etish uchun nima yoziladi?", "1-3, 5", ["1:3; 5", "1…3 va 5", "1,3-5"], "Sahifalar oralig‘i.", "medium"),
             SQ("Chop etish oynasi tugmalari?", "Ctrl+P", ["Ctrl+O", "Ctrl+S", "Ctrl+N"], "Print."),
             SQ("Grammatik xatolar (yangi versiyalarda) qanday belgilanadi?", "ko‘k qo‘sh chiziq", ["qizil to‘lqinli chiziq", "sariq fon", "qalin shrift"], "Grammar — blue.", "hard"),
             SQ("Ikki hujjat versiyasini solishtirish qayerda?", "Рецензирование → Сравнить", ["Вид → Рядом", "Главная → Найти", "Ссылки → Сравнить"], "Compare.", "hard"),
             SQ("Hujjatni parol bilan himoyalash qayerda?", "Fayl → Сведения → Защита документа", ["Главная → Шрифт", "Вставка → Пароль", "Вид → Защита"], "Protect document.", "medium")])

t12 = bilim("Maxsus belgilar",
            "Maxsus belgilar: Вставка → Символ yoki Alt + son kodi (raqamli klaviaturada). O‘zbek lotin yozuvi: o‘ va g‘ dagi tutuq belgisi (‘) — "
            "Alt+0145; urg‘u ham shu. ¿ — Alt+0191, © — Alt+0169 yoki Ctrl+Alt+C, ® — Ctrl+Alt+R, ™ — Ctrl+Alt+T, € — Ctrl+Alt+E, — (uzun tire) — "
            "Ctrl+Alt+minus. Belgi kodini harfga aylantirish: kod yozib Alt+X (masalan, 0332 Alt+X — ustiga chiziq). Ctrl+Shift+Probel — uzilmas probel.",
            Q("o‘ harfidagi tutuq belgisi (‘) qaysi kombinatsiya?", ["Alt+0145", "Alt+0191", "Ctrl+Alt+C", "Alt+0169"], 0, "To‘g‘ri: Alt+0145."),
            ["Alt + 4 xonali kod — raqamli klaviaturada.", "‘ — 0145, ¿ — 0191, © — 0169.", "Ctrl+Alt+C/R/T — ©, ®, ™."],
            [SQ("© belgisini qo‘yish tugmalari?", "Ctrl+Alt+C", ["Ctrl+Alt+R", "Ctrl+Alt+T", "Alt+0145"], "Copyright."),
             SQ("™ (tovar belgisi) tugmalari?", "Ctrl+Alt+T", ["Ctrl+Alt+C", "Ctrl+Alt+M", "Alt+0191"], "Trade mark."),
             SQ("® belgisi tugmalari?", "Ctrl+Alt+R", ["Ctrl+Alt+C", "Ctrl+Alt+T", "Ctrl+R"], "Registered."),
             SQ("Urg‘u belgisini klaviaturadan qanday chiqarish mumkin?", "Alt+0145", ["Alt+0191", "Ctrl+'", "Shift+0145"], "Alt-kod."),
             SQ("Belgi kodini belgiga aylantirish (kod yozilgandan keyin)?", "Alt+X", ["Ctrl+X", "Shift+X", "F4"], "Unicode toggle.", "hard"),
             SQ("Uzilmas probel tugmalari?", "Ctrl+Shift+Probel", ["Ctrl+Probel", "Alt+Probel", "Shift+Enter"], "Non-breaking space.", "hard"),
             SQ("€ belgisi tugmalari?", "Ctrl+Alt+E", ["Ctrl+Alt+R", "Alt+0128+Ctrl", "Shift+E"], "Euro.", "medium"),
             SQ("Maxsus belgilar jadvali qayerda?", "Вставка → Символ", ["Главная → Шрифт", "Вид → Символы", "Ссылки → Символ"], "Symbol."),
             SQ("Alt-kodlar qaysi klaviaturada teriladi?", "raqamli (o‘ng tomondagi) klaviaturada", ["F1–F12 tugmalarida", "harflar qatorida", "sichqonchada"], "Numpad.", "medium"),
             SQ("¿ (teskari so‘roq) belgisi kodi?", "Alt+0191", ["Alt+0145", "Alt+0169", "Alt+0174"], "Inverted question mark.", "medium"),
             SQ("Uzun tire (—) tugmalari?", "Ctrl+Alt+minus (raqamli klaviaturada)", ["Ctrl+minus", "Shift+minus", "Alt+minus"], "Em dash.", "hard")])

ATT = {
    # 63 / 18944 (Attestatsiya 2022-03)
    "6.1.01": A("Attestatsiya, 2022-mart", 0, SQ("Word 2007 da ribbon (lenta) tasmasi bormi?", "ha, menyu o‘rniga lenta bor", ["yo‘q, faqat menyu bor", "faqat Word 2003 da bor", "faqat Excel da bor"],
                                                  "Word 2007 dan lenta interfeysi.", "easy")),
    # 191 (Attestatsiya 2026)
    "6.1.02": A("Attestatsiya, 2026", 0, SQ("MS Word dasturida biror so‘z ustida sichqonchaning chap tugmasi 2 marta tez bosilganda … .", "shu so‘z belgilanadi",
                                            ["shu so‘z xususiyatlariga oid kontekst menyu paydo bo‘ladi", "shu so‘z turgan abzas to‘liq belgilanadi", "shu so‘z turgan qator belgilanadi"],
                                            "2 marta — so‘z, 3 marta — abzas; kontekst menyu — o‘ng tugma.", "easy")),
    # 600 (Attestatsiya 2022)
    "6.1.03": A("Attestatsiya, 2022", 0, SQ("MS Word dasturida matnni katta/kichik harflarga o‘tkazish tugmalari qaysi?", "Shift+F3", ["Ctrl+F3", "Alt+F3", "Ctrl+Shift+K"],
                                            "Shift+F3 registrni almashtiradi.", "easy")),
    # 18139 (Attestatsiya 2022-03)
    "6.1.04": A("Attestatsiya, 2022-mart", 0, SQ("Word da matnni chapga, o‘rtaga, o‘ngga qo‘yish va ikki tomondan tekislash tugmalari qaysilar?", "Ctrl+L, Ctrl+E, Ctrl+R, Ctrl+J",
                                                  ["Ctrl+L, Ctrl+C, Ctrl+R, Ctrl+J", "Ctrl+L, Ctrl+E, Ctrl+P, Ctrl+W", "Ctrl+A, Ctrl+E, Ctrl+R, Ctrl+T"], "L — Left, E — cEnter, R — Right, J — Justify.",
                                                  "medium")),
    # 154 (Attestatsiya 2022)
    "6.1.05": A("Attestatsiya, 2022", 0, SQ("MS Word. Kolontitullar sahifaning qaysi qismida joylashgan bo‘ladi?", "sahifaning yuqorisida va pastida",
                                            ["faqat sahifaning yuqorisida", "sahifaning ixtiyoriy qismida", "faqat sahifaning pastida"], "Yuqori va pastki kolontitul.", "easy")),
    # 153 (Attestatsiya 2022) — manba kaliti xato (Shift+Tab)
    "6.1.06": A("Attestatsiya, 2022", 0, SQ("MS Word. Jadvalga qator qo‘shish uchun (oxirgi katakda turib) klaviaturadagi qaysi tugmadan foydalaniladi?", "Tab tugmasi",
                                            ["Shift+Tab tugmalari", "Tab+Enter tugmalari", "Ctrl+Shift tugmalari"], "Oxirgi katakda Tab — yangi qator; Shift+Tab — oldingi katakka.", "medium")),
    # 75 (Attestatsiya 2022-03)
    "6.1.07": A("Attestatsiya, 2022-mart", 0, SQ("Word dan ekran tasvirini (skrinshot) qo‘yish buyrug‘i qayerda?", "Вставка → Иллюстрации → Снимок",
                                                  ["Главная → Буфер обмена → Вставить", "Вид → Окно → Снимок", "Рецензирование → Снимок"], "Screenshot — Вставка yorlig‘ida.", "medium")),
    "6.1.08": A("Attestatsiyaga o‘xshash savol", 0, SQ("Word da avtomatik mundarija qaysi yorliqdan qo‘yiladi?", "Ссылки → Оглавление", ["Вставка → Оглавление", "Главная → Стили",
                                                                                                                         "Вид → Структура"], "References.", "easy")),
    # 18222 (Attestatsiya 2022-10)
    "6.1.09": A("Attestatsiya, 2022-oktabr", 0, SQ("MS Word 2016. Oy, kun, yilni (joriy sanani) hosil qilish tezkor tugmalarini toping.", "Alt+Shift+D", ["Alt+Shift+T", "Ctrl+Shift+D", "Ctrl+D"],
                                                    "D — Date, T — Time.", "medium")),
    # 19141 (Attestatsiya 2022)
    "6.1.10": A("Attestatsiya, 2022", 0, SQ("Word da matndagi imlo xatolari qanday chiziq bilan ko‘rsatiladi?", "qizil to‘lqinli chiziq bilan", ["yashil to‘g‘ri chiziq bilan",
                                                                                                                                  "ko‘k qalin chiziq bilan", "sariq fon bilan"],
                                            "Imlo — qizil to‘lqinli; grammatika — ko‘k (yashil).", "easy")),
    # 19234 (Attestatsiya 2022)
    "6.1.11": A("Attestatsiya, 2022", 0, O("A1 = 7, B1 = 5, C1 = 13, D1 = 11. =MAX(A1:D1) + MIN(A1:D1) natijasi?", 18, ["MAX = 13, MIN = 5.", "13 + 5 = 18."], "easy")),
    # 18136 (Attestatsiya 2022-03)
    "6.1.12": A("Attestatsiya, 2022-mart", 0, SQ("Word da o‘ va g‘ harflaridagi tutuq belgisini qaysi tugmalar kombinatsiyasi chiqaradi?", "Alt+0145", ["Alt+0191", "Ctrl+Alt+C", "Alt+0169"],
                                                  "Alt+0145 — ‘ belgisi.", "easy")),
}

if __name__ == "__main__":
    yoz("6.1", [("6.1.01", [t01]), ("6.1.02", [t02]), ("6.1.03", [t03]), ("6.1.12", [t12]), ("6.1.04", [t04]), ("6.1.05", [t05]), ("6.1.06", [t06]),
                ("6.1.11", [t11]), ("6.1.07", [t07]), ("6.1.08", [t08]), ("6.1.09", [t09]), ("6.1.10", [t10])], ATT)

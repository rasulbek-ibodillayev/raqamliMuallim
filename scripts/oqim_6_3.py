"""6.3 «MS PowerPoint» dars oqimi: app/content/oqim/6.3.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 47 ta — namoyish va tugmalar 19, oyna/lenta 11, animatsiya 3).
Namoyishdagi slayd almashinuvi (F5, Shift+F5, PageDown …) va animatsiya vaqtlari kod bilan hisoblanadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_6_3.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402


def show(n, cur, keys):
    """Namoyish: n slayd, tahrirda cur-slayd; keys ketma-ketligi. Qaysi slaydda turadi."""
    s = None
    for k in keys:
        if k == "F5":
            s = 1
        elif k == "Shift+F5":
            s = cur
        elif s is not None and k in ("PageDown", "→", "N", "Enter", "Probel"):
            s = min(n, s + 1)
        elif s is not None and k in ("PageUp", "←", "P", "Backspace"):
            s = max(1, s - 1)
        elif s is not None and k == "Home":
            s = 1
        elif s is not None and k == "End":
            s = n
        elif s is not None and k.endswith("+Enter"):
            s = int(k.split("+")[0])
    return s


def q_show(n, cur, keys, d="medium"):
    s = show(n, cur, keys)
    return O(f"Taqdimotda {n} ta slayd (har birida o‘z raqami yozilgan). Tahrir rejimida {cur}-slayd tanlangan. Ketma-ket bosildi: {', '.join(keys)}. Ekranda qaysi slayd raqami turibdi?", s,
             ["F5 — boshidan, Shift+F5 — joriy slayddan; PageDown/→/N — keyingi, PageUp/←/P — oldingi; Home/End — birinchi/oxirgi; «raqam + Enter» — shu slayd.",
              f"Natija: {s}-slayd."], d)


t01 = bilim("PowerPoint oynasi va slaydlar",
            "PowerPoint — taqdimot dasturi; fayl .pptx. Oyna: lenta (Главная, Вставка, Конструктор/Дизайн, Переходы, Анимация, Слайд-шоу, Рецензирование, "
            "Вид), chapda slaydlar eskizlari, markazda slayd, pastda izohlar va holat satri. Yangi slayd — Ctrl+M (Главная → Создать слайд), nusxa — "
            "Ctrl+D, o‘chirish — Delete (eskizda). «Вид» yorlig‘ida — Обычный, Сортировщик слайдов, Страница заметок, Режим чтения, Образец слайдов.",
            Q("Yangi slayd qo‘shish tugmalari?", ["Ctrl+M", "Ctrl+N", "Ctrl+D", "Ctrl+S"], 0, "To‘g‘ri: Ctrl+M (Ctrl+N — yangi taqdimot)."),
            ["Ctrl+M — yangi slayd, Ctrl+D — nusxa, Ctrl+N — yangi fayl.", "Ko‘rinishlar — «Вид».", "Taqdimot fayli — .pptx."],
            [SQ("Joriy slayd nusxasini qo‘shish?", "Ctrl+D", ["Ctrl+M", "Ctrl+C", "Ctrl+N"], "Duplicate."),
             SQ("Yangi taqdimot fayli yaratish?", "Ctrl+N", ["Ctrl+M", "Ctrl+O", "Ctrl+D"], "New."),
             SQ("PowerPoint taqdimoti kengaytmasi?", "«.pptx» kengaytmasi", ["«.docx» kengaytmasi", "«.xlsx» kengaytmasi", "«.ppsx» (tahrir uchun)"], "Presentation."),
             SQ("Slaydlarni tartiblash uchun qulay ko‘rinish?", "Сортировщик слайдов", ["Страница заметок", "Режим чтения", "Обычный (faqat)"], "Slide sorter.", "medium"),
             SQ("«Обычный», «Сортировщик слайдов» buyruqlari qaysi yorliqda?", "Вид yorlig‘ida", ["Вставка yorlig‘ida", "Главная yorlig‘ida", "Рецензирование yorlig‘ida"], "View."),
             SQ("Ma’ruzachi izohlari qayerda yoziladi?", "slayd ostidagi izohlar maydonida", ["slayd sarlavhasida", "lentada", "holat satrida"], "Notes pane."),
             SQ("PowerPoint dan chiqish tugmalari?", "Alt+F4", ["Ctrl+W", "Esc", "F5"], "Close app."),
             SQ("Slaydlar eskizlari qayerda?", "oynaning chap qismida", ["o‘ng qismida", "lentada", "holat satrida"], "Thumbnails."),
             SQ("Kontekst menyu orqali yangi slayd?", "eskizlar sohasida o‘ng tugma → «Создать слайд»", ["slayd ichida 2 marta bosish", "Esc", "F2"], "New slide."),
             SQ("Slaydni o‘chirish?", "eskizni belgilab Delete", ["Ctrl+M", "F5", "Ctrl+D"], "Delete slide."),
             SQ("Slaydlar soni qayerda ko‘rinadi?", "holat satrida («Слайд 3 из 7»)", ["lentada", "sarlavhada", "izohlarda"], "Status bar.")])

t02 = bilim("Maket, mavzu va namuna slayd",
            "Maket (макет) — slayddagi joy egallovchilar tartibi: Титульный слайд, Заголовок и объект, Два объекта, Пустой слайд … (Главная → Макет). "
            "Mavzu (тема) — ranglar, shriftlar, effektlar to‘plami (Конструктор/Дизайн). Fon — «Формат фона». Namuna slayd (Образец слайдов, Вид) — "
            "barcha slaydlar uchun umumiy dizayn: logotip, shrift bir joyda o‘zgartiriladi. Slayd o‘lchami — 16:9 yoki 4:3 (Конструктор → Размер слайда).",
            Q("Barcha slaydlarga bir xil logotip qo‘yish uchun?", ["Образец слайдов (namuna slayd)", "har bir slaydga alohida", "Переходы", "Анимация"], 0, "To‘g‘ri: namuna slayd."),
            ["Maket — joylashuv; mavzu — rang/shrift.", "Namuna slayd — hamma slayd uchun.", "Slayd o‘lchami — 16:9/4:3."],
            [SQ("Birinchi (sarlavha) slayd maketi?", "Титульный слайд", ["Пустой слайд", "Два объекта", "Только заголовок"], "Title slide."),
             SQ("Mavzu (тема) nimalarni belgilaydi?", "ranglar, shriftlar va effektlar to‘plamini", ["animatsiya tezligini", "slaydlar sonini", "fayl formatini"], "Theme."),
             SQ("Mavzu qaysi yorliqda tanlanadi?", "Конструктор (Дизайн)", ["Главная", "Вставка", "Слайд-шоу"], "Design."),
             SQ("Namuna slayd qaysi yorliqda ochiladi?", "Вид → Образец слайдов", ["Главная → Макет", "Вставка → Образец", "Слайд-шоу → Образец"], "Slide Master.", "medium"),
             SQ("Slayd o‘lchamini 4:3 ga o‘zgartirish?", "Конструктор → Размер слайда", ["Вид → Масштаб", "Главная → Макет", "Файл → Сведения"], "Slide size.", "medium"),
             SQ("Slayd fonini rasm bilan to‘ldirish?", "«Формат фона» → Рисунок", ["Вставка → Колонтитул", "Анимация → Фон", "Переходы → Фон"], "Background."),
             SQ("Maketni o‘zgartirish qayerda?", "Главная → Макет", ["Вид → Макет", "Вставка → Таблица", "Рецензирование"], "Layout."),
             SQ("«Пустой слайд» maketida nima bo‘ladi?", "joy egallovchilar yo‘q", ["faqat sarlavha", "ikki ustun", "jadval"], "Blank."),
             SQ("Joy egallovchi (placeholder) nima?", "slayddagi matn yoki obyekt uchun ajratilgan ramka", ["animatsiya turi", "fayl formati", "slayd o‘tishi"], "Placeholder."),
             SQ("Faqat bitta slayd fonini o‘zgartirish mumkinmi?", "ha, «Формат фона» faqat shu slaydga", ["yo‘q, faqat hammasiga", "faqat namuna slaydda", "faqat Word da"], "Per-slide."),
             SQ("Slaydlarga sana va slayd raqamini qo‘yish?", "Вставка → Колонтитулы", ["Главная → Номер", "Вид → Номер", "Анимация → Номер"], "Header & Footer.", "medium")])

t03 = bilim("Obyektlarni joylashtirish",
            "«Вставка»: rasm, shakl, SmartArt, jadval, diagramma, matn maydoni (надпись), WordArt, video, audio, giperhavola, Действие (tugma bosilgandagi "
            "harakat). Obyektlarni tekislash va tartib — «Формат → Упорядочить» (oldinga/orqaga). Guruhlash — Ctrl+G. «Область выделения» — obyektlar "
            "ro‘yxati, nomini o‘zgartirish (2 marta bosish yoki F2). Format namunasi — Ctrl+Shift+C / V.",
            Q("Obyektlarni guruhlash tugmalari?", ["Ctrl+G", "Ctrl+M", "Ctrl+D", "Ctrl+U"], 0, "To‘g‘ri: Group."),
            ["Hammasi — «Вставка».", "Guruhlash — Ctrl+G; tartib — Упорядочить.", "Obyekt nomi — Область выделения (F2)."],
            [SQ("Slaydga video qo‘yish?", "Вставка → Видео", ["Анимация → Видео", "Переходы → Видео", "Вид → Видео"], "Video."),
             SQ("Slayddagi obyektni qayta nomlash?", "Область выделения → 2 marta bosish (F2)", ["Ctrl+R", "Esc", "Ctrl+D"], "Selection pane.", "medium"),
             SQ("Obyektni boshqa obyektlar ustiga chiqarish?", "Упорядочить → На передний план", ["Анимация → Вход", "Переходы → Сдвиг", "Вставка → Слой"], "Bring to front."),
             SQ("Matn maydoni (надпись) qo‘yish?", "Вставка → Надпись", ["Главная → Абзац", "Вид → Текст", "Дизайн → Текст"], "Text box."),
             SQ("Formatni nusxalash tugmalari?", "Ctrl+Shift+C", ["Ctrl+C", "Ctrl+Shift+V", "Alt+C"], "Copy formatting.", "medium"),
             SQ("Guruhni bo‘lish tugmalari?", "Ctrl+Shift+G", ["Ctrl+G", "Ctrl+U", "Alt+G"], "Ungroup.", "hard"),
             SQ("Slaydga audio qo‘yish?", "Вставка → Звук", ["Анимация → Звук", "Переходы → Звук (faqat)", "Вид → Звук"], "Audio."),
             SQ("Bir nechta obyektni chap chetlari bo‘yicha tekislash?", "Формат → Выровнять → По левому краю", ["Главная → Ctrl+L", "Вид → Сетка", "Анимация → Слева"], "Align left.", "medium"),
             SQ("Jadval qo‘yish?", "Вставка → Таблица", ["Главная → Таблица", "Вид → Таблица", "Дизайн → Таблица"], "Table."),
             SQ("Diagramma ma’lumotlari qayerda tahrirlanadi?", "ochiladigan Excel oynasida", ["slayd izohida", "holat satrida", "Word da"], "Chart data."),
             SQ("Obyekt fon rangini o‘rnatish?", "Формат → Заливка фигуры", ["Анимация → Цвет", "Вид → Цвет", "Переходы → Цвет"], "Shape fill.")])


def anim_total(items):
    return {k: sum(x for x in v) for k, v in items.items()}


t04 = tur("Animatsiya va o‘tishlar", "hisob", [
    T("Obyektga — animatsiya, slaydga — o‘tish",
      "Animatsiya (Анимация) — slayd ichidagi obyektlarga: Вход (kirish), Выделение (ajratish), Выход (chiqish), Пути перемещения. Parametrlar: "
      "boshlanishi (По щелчку — bosilganda, С предыдущим — oldingisi bilan birga, После предыдущего — undan keyin), davomiyligi va kechikish (задержка). "
      "Obyektning jami vaqti = kirish (kechikish + davomiylik) + chiqish (kechikish + davomiylik). O‘tishlar (Переходы) — slaydlar orasida: effekt, "
      "davomiylik, «По щелчку» yoki «После: 00:05» (avtomatik). «Область анимации» — ketma-ketlik."),
    Q("Kirish: davomiylik 2 s, kechikish 1 s; chiqish: 1,5 s. Jami vaqt?", ["4,5", "3,5", "2", "5"], 0, "To‘g‘ri: 1 + 2 + 1,5."),
], [M("Vaqt yig‘indisi", ["Har animatsiya uchun kechikish + davomiylik.", "Kirish va chiqishni qo‘shing.", "Eng uzunini solishtiring."])],
    [O("Shakl kirishi 2 s (kechikish 0,5 s), chiqishi 1,25 s (kechikish 0,25 s). Jami animatsiya vaqti (s)?", "4", ["0,5 + 2 + 0,25 + 1,25 = 4."], "medium"),
     O("«Square»: kirish 1,5 s, chiqish 2 s; «Star»: kirish 2,5 s, chiqish 0,75 s. Ikkalasidan eng uzun jami vaqt (s)?", "3,5", ["Square: 3,5; Star: 3,25.", "Eng uzuni 3,5."], "medium"),
     O("O‘tish davomiyligi 2 s, «После: 00:05». Bitta slayd ekranda o‘tish bilan birga taxminan necha soniya turadi?", 7, ["5 s ko‘rsatish + 2 s o‘tish.", "≈ 7 s."], "medium"),
     O("Taqdimotda 6 slayd, har biri avtomatik 5 s dan keyin almashadi, o‘tish 1 s. Butun namoyish (oxirgi slayd ham 5 s) necha soniya?", 6 * 5 + 5 * 1, ["6 · 5 = 30; 5 ta o‘tish · 1 = 5.", "35 s."], "hard"),
     SQ("Obyekt oldingi animatsiya tugagach o‘zi boshlanishi uchun?", "«После предыдущего»", ["«По щелчку»", "«С предыдущим»", "«Задержка 0»"], "After previous."),
     SQ("Ikki obyekt bir vaqtda paydo bo‘lishi uchun ikkinchisiga?", "«С предыдущим»", ["«После предыдущего»", "«По щелчку»", "«Выход»"], "With previous."),
     SQ("Slaydlar orasidagi effektlar qaysi yorliqda?", "Переходы", ["Анимация", "Слайд-шоу", "Вид"], "Transitions."),
     SQ("Obyektning ekrandan chiqib ketish animatsiyasi guruhi?", "Выход", ["Вход", "Выделение", "Пути перемещения"], "Exit."),
     SQ("Animatsiyalar ketma-ketligini ko‘rish va o‘zgartirish?", "Область анимации", ["Сортировщик слайдов", "Образец слайдов", "Область выделения"], "Animation pane.", "medium"),
     SQ("Ko‘rsatma: «slaydlar orasida 2 s o‘tish, 5 s dan keyin avtomatik almashish». To‘g‘ri sozlama?", "Длительность 02.00; «После: 00:05»", ["Длительность 05.00; «После: 00:02»",
                                                                                                                                        "Длительность 02.00; «По щелчку»", "Задержка 05.00; «По щелчку»"],
        "Davomiylik — o‘tish vaqti, «После» — avtomatik almashish.", "medium"),
     O("Uch obyekt «После предыдущего» bilan: 1 s, 1,5 s, 2 s (kechikishsiz). Oxirgisi tugashigacha necha soniya?", "4,5", ["1 + 1,5 + 2 = 4,5."], "easy")])

t05 = bilim("Giperhavolalar va boshqaruv tugmalari",
            "Giperhavola (Ctrl+K) — matn yoki obyektga: boshqa slaydga, faylga, veb-sahifaga, elektron pochtaga. Boshqaruv tugmalari (Вставка → Фигуры → "
            "Управляющие кнопки): oldinga, orqaga, boshiga, oxiriga, uyga; ularga «Действие» (Настройка действия) beriladi — bosilganda yoki ustiga "
            "kelganda. Interaktiv test va menyu-taqdimotlar shu bilan yasaladi. Havola faqat namoyish rejimida ishlaydi.",
            Q("Giperhavola qo‘yish tugmalari?", ["Ctrl+K", "Ctrl+H", "Ctrl+L", "Ctrl+G"], 0, "To‘g‘ri: Ctrl+K."),
            ["Ctrl+K — havola.", "Boshqaruv tugmalari — Фигуры ro‘yxati oxirida.", "Havolalar namoyishda ishlaydi."],
            [SQ("Boshqaruv tugmalari qayerda?", "Вставка → Фигуры → Управляющие кнопки", ["Анимация → Кнопки", "Переходы → Кнопки", "Вид → Кнопки"], "Action buttons."),
             SQ("Tugma bosilganda 5-slaydga o‘tish qanday sozlanadi?", "«Действие» → Перейти по гиперссылке → Слайд 5", ["Анимация → Вход", "Переходы → После 5", "Вид → Слайд 5"],
                "Action settings.", "medium"),
             SQ("Giperhavola qaysi rejimda ishlaydi?", "namoyish (Слайд-шоу) rejimida", ["faqat tahrirda", "hech qachon", "faqat chop etishda"], "Slide show."),
             SQ("Giperhavola nimaga bo‘lishi mumkin?", "slayd, fayl, veb-sahifa yoki elektron pochtaga", ["faqat veb-sahifaga", "faqat rasmga", "faqat birinchi slaydga"], "Targets."),
             SQ("«Действие» ustiga sichqoncha kelganda ishlashi mumkinmi?", "ha, «По наведении указателя» varianti bor", ["yo‘q", "faqat Word da", "faqat video uchun"], "Mouse over.", "medium"),
             SQ("Interaktiv test (to‘g‘ri javobga o‘tish) nimalar bilan yasaladi?", "giperhavolalar va boshqaruv tugmalari bilan", ["faqat animatsiya", "faqat o‘tishlar", "kolontitul"],
                "Navigation."),
             SQ("«Domoy» (uy) tugmasi odatda qayerga olib boradi?", "birinchi slaydga", ["oxirgi slaydga", "keyingi slaydga", "taqdimotni yopadi"], "Home."),
             SQ("Giperhavolani o‘chirish?", "o‘ng tugma → «Удалить гиперссылку»", ["Delete bilan butun slayd", "Ctrl+Z har doim", "F5"], "Remove link."),
             SQ("Boshqa taqdimot fayliga havola mumkinmi?", "ha, «файл» bo‘yicha", ["yo‘q", "faqat PDF ga", "faqat Excel ga"], "Link to file."),
             SQ("Havolali matn odatda qanday ko‘rinadi?", "rangli va tagiga chizilgan", ["qalin qizil", "yashirin", "kursiv kulrang"], "Link style."),
             SQ("Slayddagi rasmga havola berish mumkinmi?", "ha, istalgan obyektga", ["yo‘q, faqat matnga", "faqat jadvalga", "faqat videoga"], "Object link.")])

t06 = tur("Namoyish rejimi", "hisob", [
    T("F5 — boshidan, Shift+F5 — joriydan",
      "Namoyish: F5 — birinchi slayddan, Shift+F5 — joriy slayddan. Keyingi slayd: PageDown, →, ↓, N, Enter, Probel, sichqoncha bosish; oldingi: "
      "PageUp, ←, ↑, P, Backspace. Home — birinchi, End — oxirgi, «raqam + Enter» — shu raqamli slayd. Esc — namoyishni tugatish; B — qora ekran, "
      "W — oq ekran. Testda tez yo‘l: har bosishdan keyin slayd raqamini yozib boring (birinchidan oldinga va oxirgidan keyinga o‘tib bo‘lmaydi)."),
    Q("Namoyishni joriy slayddan boshlash?", ["Shift+F5", "F5", "Ctrl+F5", "Alt+F5"], 0, "To‘g‘ri: Shift+F5."),
], [M("Slayd raqamini yuritish", ["Boshlanish: F5 → 1, Shift+F5 → joriy.", "Har tugma: +1 yoki −1 (chegaralar ichida).", "Home/End/«raqam + Enter» — to‘g‘ridan."])],
    [q_show(7, 3, ["Shift+F5", "PageDown", "PageDown", "P"]), q_show(7, 3, ["F5", "→", "→", "End", "PageUp"]), q_show(10, 6, ["Shift+F5", "4+Enter", "N", "N"]),
     q_show(5, 2, ["F5", "←", "PageDown", "Home", "→"], "easy"), q_show(8, 8, ["Shift+F5", "PageDown", "P", "P"], "hard"),
     q_show(12, 5, ["Shift+F5", "Backspace", "Backspace", "9+Enter", "Enter"]),
     SQ("Namoyish vaqtida PageDown bosilsa?", "navbatdagi slaydga o‘tiladi", ["oldingi slaydga", "birinchi slaydga", "oxirgi slaydga"], "Next."),
     SQ("Namoyishni tugatish tugmasi?", "Esc tugmasi", ["F5 tugmasi", "Home tugmasi", "B tugmasi"], "End show."),
     SQ("Namoyishda ekranni vaqtincha qora qilish?", "B tugmasi", ["W tugmasi", "Esc tugmasi", "F5 tugmasi"], "Black screen.", "medium"),
     SQ("Namoyishni birinchi slayddan boshlash tugmasi?", "F5 tugmasi", ["Shift+F5 tugmalari", "Ctrl+F5 tugmalari", "F7 tugmasi"], "From beginning."),
     q_show(6, 4, ["Shift+F5", "End", "→", "Home", "PageDown", "PageDown"], "medium")])

t08 = bilim("Saqlash formatlari va tezkor tugmalar",
            "Formatlar: .pptx — taqdimot (tahrir), .ppsx (.pps) — namoyish (ochilganda darhol slayd-shou; tahrirlash uchun PowerPoint ichidan «Файл → Открыть»), "
            ".potx — shablon, .pdf, video (.mp4, .wmv — PowerPoint 2010 dan), rasm (.png, .jpg — har slayd). Tugmalar: Ctrl+S — saqlash, F12 — «Сохранить "
            "как», Ctrl+O — ochish, Ctrl+N — yangi, Ctrl+P — chop, Ctrl+W — yopish, Ctrl+Shift+C/V — format nusxa/qo‘yish. Shift+F12 ham saqlaydi; "
            "Ctrl+F12 — ochish oynasi (saqlash emas).",
            Q("Qaysi amal saqlash uchun emas?", ["Ctrl+F12 (ochish oynasi)", "Ctrl+S", "Shift+F12", "Файл → Сохранить"], 0, "To‘g‘ri: Ctrl+F12 — ochish."),
            [".pptx — tahrir, .ppsx — namoyish, .potx — shablon.", "Ctrl+S, Shift+F12 — saqlash; F12 — saqlash kabi.", "Video sifatida saqlash — 2010 versiyadan."],
            [SQ("Namoyish formati (ochilganda darhol slayd-shou)?", "«.ppsx» formati", ["«.pptx» formati", "«.potx» formati", "«.docx» formati"], "Show."),
             SQ("Shablon formati?", "«.potx» formati", ["«.ppsx» formati", "«.pptx» formati", "«.xlsx» formati"], "Template."),
             SQ("Taqdimotni video sifatida saqlash qaysi versiyadan bor?", "PowerPoint 2010", ["PowerPoint 2003", "PowerPoint 97", "faqat 2021"], "Save as video."),
             SQ(".pps faylni tahrirlash uchun qanday ochiladi?", "PowerPoint ichidan «Файл → Открыть» orqali", ["ikki marta bosish bilan", "Word orqali", "brauzerda"], "Open for edit.", "medium"),
             SQ("Saqlash, chop etish va yangi oyna tugmalari?", "Ctrl+S, Ctrl+P, Ctrl+N", ["Ctrl+S, Ctrl+O, Ctrl+M", "Ctrl+D, Ctrl+P, Ctrl+W", "Ctrl+N, Ctrl+P, Ctrl+S (teskari)"], "Save, Print, New."),
             SQ("Ctrl+Shift+C PowerPoint da nima qiladi?", "qo‘llangan formatni nusxalaydi", ["matnni nusxalaydi", "slaydni nusxalaydi", "yangi slayd qo‘shadi"], "Copy format.", "medium"),
             SQ("Taqdimotni yopish tugmalari?", "Ctrl+W", ["Alt+F4 (faqat slayd)", "Ctrl+Q", "Esc"], "Close."),
             SQ("Har bir slaydni rasm sifatida saqlash formati?", "PNG yoki JPEG", ["MP3", "TXT", "XLSX"], "Images."),
             SQ("Ilgari yaratilgan taqdimotni ochish?", "Ctrl+O", ["Ctrl+N", "Ctrl+M", "Ctrl+S"], "Open."),
             SQ("Taqdimotni PDF ga saqlash mumkinmi?", "ha, «Сохранить как» → PDF", ["yo‘q", "faqat chop etib", "faqat Word orqali"], "PDF."),
             SQ("«Сохранить как» oynasi tugmasi?", "F12 tugmasi", ["F5 tugmasi", "F7 tugmasi", "F2 tugmasi"], "Save As.")])

t07 = bilim("Taqdimot dizayni tamoyillari",
            "Yaxshi taqdimot: bir slaydda bitta g‘oya; matn qisqa (6×6 qoidasi — 6 qatorgacha, qatorda 6 so‘zgacha); shrift kamida 24 pt, sarlavha 32–44 pt; "
            "2–3 rang, kontrast (och fonda to‘q matn); shriftlar 1–2 xil; animatsiya kam va maqsadli; rasm va diagramma matndan yaxshiroq; slaydlar "
            "raqamlangan; oxirida xulosa. Taqdimot ma’ruzaga yordam beradi, uni almashtirmaydi.",
            Q("Slayddagi matn uchun eng kichik tavsiya etilgan shrift?", ["24 pt", "8 pt", "12 pt", "72 pt"], 0, "To‘g‘ri: uzoqdan o‘qilishi uchun."),
            ["Bitta slayd — bitta g‘oya.", "6×6 qoidasi; shrift ≥ 24 pt.", "Kontrast va kam animatsiya."],
            [SQ("6×6 qoidasi nima?", "slaydda 6 qatorgacha, qatorda 6 so‘zgacha", ["6 ta slayd, 6 daqiqa", "6 rang, 6 shrift", "6 ta animatsiya"], "Matn hajmi."),
             SQ("Qaysi rang juftligi o‘qilishi qiyin?", "sariq fonda oq matn", ["oq fonda qora matn", "to‘q ko‘k fonda oq matn", "och kulrangda qora matn"], "Kontrast past."),
             SQ("Taqdimotda nechta shrift ishlatish tavsiya etiladi?", "1–2 xil", ["5–6 xil", "har slaydda boshqa", "farqi yo‘q"], "Bir xillik."),
             SQ("Animatsiyadan qanday foydalanish kerak?", "kam va maqsadli", ["har obyektga turli animatsiya", "umuman ishlatmaslik shart", "faqat ovozli"], "Chalg‘itmaslik."),
             SQ("Slaydga butun ma’ruza matnini yozish to‘g‘rimi?", "yo‘q, faqat asosiy fikrlar", ["ha, to‘liq", "faqat birinchi slaydga", "faqat oxirgisiga"], "Tezislar."),
             SQ("Sarlavha uchun tavsiya etilgan shrift o‘lchami?", "32–44 pt", ["10–12 pt", "14–16 pt", "100 pt dan ortiq"], "Title size."),
             SQ("Ma’lumotni ko‘rgazmali berish uchun nimadan foydalanish yaxshi?", "diagramma va rasm", ["uzun jadval", "kichik shriftli matn", "ko‘p animatsiya"], "Vizual."),
             SQ("Taqdimot oxirida nima bo‘lishi tavsiya etiladi?", "xulosa yoki savollar slaydi", ["bo‘sh slayd", "eng uzun matn", "faqat animatsiya"], "Conclusion."),
             SQ("Fon va matn rangi qanday bo‘lishi kerak?", "kontrast (och fon — to‘q matn)", ["bir xil rangda", "ikkalasi ham to‘q", "ikkalasi ham och"], "Contrast."),
             SQ("Bir slaydga nechta asosiy g‘oya?", "bitta", ["beshta", "istalgancha", "uchta majburiy"], "One idea."),
             SQ("Slaydlarni raqamlash nima uchun foydali?", "savol-javobda kerakli slaydga tez qaytish uchun", ["fayl hajmini kamaytirish uchun", "animatsiya uchun", "foydasi yo‘q"], "Navigation.")])

ATT = {
    # 19491 (Attestatsiya 2024-10) — shart to'ldirilgan
    "6.3.01": A("Attestatsiya, 2024-oktabr", 0, q_show(7, 3, ["Shift+F5", "P", "PageDown", "PageDown"], "medium")),
    "6.3.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Barcha slaydlarda shriftni bir joyda o‘zgartirish uchun qaysi rejim ishlatiladi?", "Образец слайдов (namuna slayd)",
                                                       ["Сортировщик слайдов", "Режим чтения", "Страница заметок"], "Slide Master.", "medium")),
    # 19155 (Attestatsiya 2022)
    "6.3.03": A("Attestatsiya, 2022", 0, SQ("PowerPoint da slayddagi obyektni qayta nomlash qanday bajariladi?", "Область выделения da 2 marta bosib (F2)", ["Ctrl+R", "Анимация → Имя", "Esc"],
                                            "Selection pane — obyektlar ro‘yxati.", "medium")),
    # 18372 (Attestatsiya 2026-04) — rasmli; vaqtlar matnda
    "6.3.04": A("Attestatsiyaga o‘xshash savol", 0, O("«Star»: kirish 2 s (kechikish 0,5 s), chiqish 1 s; «Square»: kirish 1,5 s, chiqish 2,25 s (kechikish 0,25 s); «Circle»: kirish 1 s, chiqish 1 s. "
                                                      "Eng uzun jami animatsiya vaqti necha soniya?", 4, ["Star: 0,5 + 2 + 1 = 3,5; Square: 1,5 + 0,25 + 2,25 = 4; Circle: 2.", "Eng uzuni — Square, 4 s."],
                                                      "medium")),
    "6.3.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("PowerPoint da tanlangan matnga giperhavola qo‘yish tugmalari?", "Ctrl+K", ["Ctrl+H", "Ctrl+L", "Ctrl+M"], "Hyperlink.", "easy")),
    # 136 (Attestatsiya 2022)
    "6.3.06": A("Attestatsiya, 2022", 0, SQ("MS PowerPoint. Taqdimot namoyishi vaqtida klaviaturadagi Page Down tugmasi bosilsa nima sodir bo‘ladi?", "navbatdagi slaydga o‘tiladi",
                                            ["oldingi slaydga o‘tiladi", "birinchi slaydga o‘tiladi", "oxirgi slaydga o‘tiladi"], "PageDown — keyingi.", "easy")),
    "6.3.07": A("Attestatsiyaga o‘xshash savol", 0, SQ("Taqdimot slaydida matn hajmi bo‘yicha «6×6» qoidasi nimani anglatadi?", "6 qatorgacha, qatorda 6 so‘zgacha",
                                                       ["6 slayd, har biri 6 daqiqa", "6 rang va 6 shrift", "6 ta rasm va 6 ta jadval"], "Matnni qisqa tutish.", "easy")),
    # 157 (Attestatsiya 2022) — manba kaliti (Ctrl+S) xato; saqlash uchun emas — Ctrl+F12
    "6.3.08": A("Attestatsiya, 2022", 0, SQ("MS PowerPoint. Keltirilgan amallarning qaysi biri taqdimotni saqlash uchun mo‘ljallanmagan?", "Ctrl+F12 tugmalar birikmasi",
                                            ["Ctrl+S tugmalar birikmasi", "Shift+F12 tugmalar birikmasi", "Файл → Сохранить menyu amali"], "Ctrl+F12 — «Открыть» oynasi.", "medium")),
}

if __name__ == "__main__":
    yoz("6.3", [("6.3.01", [t01]), ("6.3.02", [t02]), ("6.3.03", [t03]), ("6.3.04", [t04]), ("6.3.05", [t05]), ("6.3.06", [t06]), ("6.3.08", [t08]), ("6.3.07", [t07])], ATT)

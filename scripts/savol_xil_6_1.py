"""6.1 MS Word — moslashtirish va ko'p javobli savollar (jadval formulalari hisoblanadi)."""
from math import prod
from statistics import mean

from savol_xil_yordam import K, KX, M, add

ROW = [12, 18, 30, 20]
FN = {"SUM": sum, "AVERAGE": lambda a: mean(a), "MAX": max, "MIN": min, "PRODUCT": prod, "COUNT": len}


def fmt(v):
    return str(int(v)) if float(v).is_integer() else str(v)


QS = {
    "6.1.01": [
        M(0, "Word oynasi elementini vazifasi bilan moslashtiring.", [
            ("lenta (Ribbon)", "yorliqlarga ajratilgan buyruqlar paneli"), ("tez kirish paneli", "saqlash, bekor qilish kabi doimiy tugmalar"),
            ("holat qatori", "sahifa raqami va so‘zlar soni ko‘rinadigan pastki qator"), ("chizg‘ich", "chekinish va tabulyatsiyani belgilash"),
            ("masshtab slayderi", "hujjatni kattalashtirish yoki kichraytirish")],
            ["Har element oynaning qayerida joylashganini eslang.", "Lenta — yuqorida, holat qatori — pastda."]),
        K(0, "Qaysi fayl kengaytmalari Word hujjatlariga tegishli? Barcha to‘g‘ri javoblarni belgilang.",
          [".docx", ".doc", ".dotx", ".xlsx", ".pptx"], [0, 1, 2],
          [".docx — hujjat, .doc — eski format, .dotx — shablon.", ".xlsx — Excel, .pptx — PowerPoint."], difficulty="easy"),
    ],
    "6.1.02": [
        M(0, "Sichqoncha amalini belgilanadigan matn bilan moslashtiring.", [
            ("so‘z ustida 2 marta bosish", "bitta so‘z"), ("abzas ichida 3 marta bosish", "butun abzas"),
            ("Ctrl bosib gap ustida bosish", "bitta gap"), ("chap hoshiyada 1 marta bosish", "bitta qator"),
            ("chap hoshiyada 3 marta bosish", "butun hujjat")],
            ["Ikki marta — so‘z, uch marta — abzas.", "Chap hoshiyadan: bir marta — qator, uch marta — hammasi."]),
        K(0, "Qaysi tugmalar butun hujjatni belgilaydi yoki matnni nusxalab joylashtiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["Ctrl+A — hammasini belgilash", "Ctrl+C — nusxa olish", "Ctrl+V — joylashtirish", "Ctrl+B — hammasini belgilash", "Ctrl+X — joylashtirish"],
          [0, 1, 2],
          ["A — all, C — copy, V — paste.", "Ctrl+B — qalin, Ctrl+X — kesib olish."], difficulty="easy"),
    ],
    "6.1.03": [
        M(0, "Tezkor tugmani shrift formati bilan moslashtiring.", [
            ("Ctrl+B", "qalin"), ("Ctrl+I", "kursiv"), ("Ctrl+U", "tagiga chizilgan"),
            ("Ctrl+Shift+=", "yuqori indeks (x²)"), ("Ctrl+=", "pastki indeks (H₂O)")],
            ["B — bold, I — italic, U — underline.", "Shift qo‘shilsa — yuqori indeks."]),
        K(0, "Qaysilari shrift (belgi) formatiga kiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["shrift o‘lchami", "shrift rangi", "shrift nomi (garniturasi)", "qatorlar oralig‘i", "abzas chekinishi"], [0, 1, 2],
          ["Shrift formati — belgilarning ko‘rinishi.", "Qatorlar oralig‘i va chekinish — abzas formati."]),
    ],
    "6.1.12": [
        M(0, "Tezkor tugmani qo‘yiladigan maxsus belgi bilan moslashtiring.", [
            ("Ctrl+Alt+C", "©"), ("Ctrl+Alt+R", "®"), ("Ctrl+Alt+T", "™"), ("Ctrl+Alt+E", "€")],
            ["C — copyright, R — registered, T — trademark, E — euro.", "Barchasi Ctrl+Alt bilan."]),
        K(0, "Maxsus belgilarni qanday qo‘yish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["Вставка → Символ", "tezkor tugmalar bilan (masalan, Ctrl+Alt+C)", "Alt bosib, raqamli klaviaturada kod terib",
           "Главная → Шрифт → Размер", "Макет → Поля"], [0, 1, 2],
          ["Belgi qo‘yish — Вставка lentasida.", "Shrift o‘lchami va hoshiyalar — boshqa vazifalar."]),
    ],
    "6.1.04": [
        M(0, "Tezkor tugmani abzas tekislash yoki ro‘yxat bilan moslashtiring.", [
            ("Ctrl+L", "chapga tekislash"), ("Ctrl+E", "markazga tekislash"), ("Ctrl+R", "o‘ngga tekislash"),
            ("Ctrl+J", "ikki tomondan (kenglik bo‘yicha) tekislash"), ("Ctrl+Shift+L", "markerli ro‘yxat")],
            ["L — left, R — right, E — center, J — justify.", "Ctrl+Shift+L — marker qo‘yadi."]),
        K(0, "Qaysilari abzas formatiga kiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["tekislash", "birinchi qator chekinishi", "abzasdan oldingi va keyingi interval", "shrift rangi", "kursiv"], [0, 1, 2],
          ["Abzas formati — matn bloki joylashuvi.", "Rang va kursiv — shrift formati."]),
    ],
    "6.1.05": [
        M(0, "Sahifa sozlamasini u joylashgan buyruq bilan moslashtiring.", [
            ("albom (gorizontal) holat", "Макет → Ориентация"), ("ikki ustunli matn", "Макет → Колонки"),
            ("hoshiyalar o‘lchami", "Макет → Поля"), ("sahifa raqami", "Вставка → Номер страницы"), ("yangi sahifadan boshlash", "Ctrl+Enter")],
            ["Sahifa parametrlari asosan Макет lentasida.", "Raqamlash — Вставка, sahifa uzilishi — Ctrl+Enter."]),
        K(0, "Макет (Разметка страницы) lentasida qaysi buyruqlar bor? Barcha to‘g‘ri javoblarni belgilang.",
          ["Поля", "Ориентация", "Размер", "Оглавление", "Сноска"], [0, 1, 2],
          ["Макет — sahifa o‘lchami va joylashuvi.", "Оглавление va Сноска — Ссылки lentasida."]),
    ],
    "6.1.06": [
        M(0, "Jadvaldagi amalni bajarish usuli bilan moslashtiring.", [
            ("keyingi katakka o‘tish", "Tab"), ("oldingi katakka o‘tish", "Shift+Tab"), ("oxirgi katakda yangi qator qo‘shish", "oxirgi katakda Tab"),
            ("kataklarni birlashtirish", "Объединить ячейки"), ("katakni bo‘lish", "Разделить ячейки")],
            ["Tab — oldinga, Shift+Tab — orqaga.", "Oxirgi katakda Tab yangi qator qo‘shadi."]),
        K(0, "Word da jadvalni qanday yaratish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["Вставка → Таблица", "Вставка → Таблица → Нарисовать таблицу", "matnni jadvalga aylantirish (Преобразовать в таблицу)",
           "Ctrl+T", "Главная → Шрифт"], [0, 1, 2],
          ["Jadval qo‘yish — Вставка lentasida.", "Ctrl+T va Шрифт — jadval yaratmaydi."]),
    ],
    "6.1.11": [
        M(0, f"Word jadvalining 1-qatori: {', '.join(f'{c}1 = {v}' for c, v in zip('ABCD', ROW))}. Keyingi katakka formula qo‘yildi. "
             "Formulani natija bilan moslashtiring.",
          [(f"={f}(LEFT)", fmt(FN[f](ROW))) for f in ("SUM", "AVERAGE", "MAX", "MIN", "COUNT")],
          ["LEFT — chapdagi barcha sonli kataklar.", f"Yig‘indi {sum(ROW)}, 4 ta son, o‘rtacha {fmt(mean(ROW))}."]),
        KX(0, "Word jadvali formulalarida qaysi argumentlar ishlatiladi? Barcha to‘g‘ri javoblarni belgilang.",
           [("ABOVE", True), ("LEFT", True), ("BELOW", True), ("UP", False), ("BEFORE", False)],
           ["Yo‘nalish argumentlari: ABOVE, BELOW, LEFT, RIGHT.", "UP va BEFORE — mavjud emas."]),
    ],
    "6.1.07": [
        M(0, "Obyektni qo‘yish buyrug‘i bilan moslashtiring.", [
            ("rasm", "Вставка → Рисунки"), ("geometrik shakl", "Вставка → Фигуры"), ("tuzilma sxemasi", "Вставка → SmartArt"),
            ("matematik formula", "Alt+="), ("dekorativ matn", "Вставка → WordArt")],
            ["Barcha obyektlar Вставка lentasida.", "Formula — Alt+= (Уравнение)."]),
        K(0, "Rasmni matnga nisbatan qanday joylashtirish mumkin («Обтекание текстом»)? Barcha to‘g‘ri javoblarni belgilang.",
          ["В тексте", "Вокруг рамки", "За текстом", "В колонке", "В таблице"], [0, 1, 2],
          ["Matn bilan o‘rash variantlari: в тексте, вокруг рамки, по контуру, за текстом, перед текстом…", "«В колонке» va «В таблице» — variant emas."]),
    ],
    "6.1.08": [
        M(0, "Amalni bajarish usuli bilan moslashtiring.", [
            ("mundarija qo‘yish", "Ссылки → Оглавление"), ("mundarijani yangilash", "F9 (Обновить таблицу)"),
            ("sahifa ostidagi izoh", "Ссылки → Вставить сноску"), ("sarlavhaga uslub berish", "Главная → Стили → Заголовок 1")],
            ["Mundarija sarlavha uslublaridan yig‘iladi.", "Ссылки — mundarija va izohlar."]),
        K(0, "Avtomatik mundarija to‘g‘ri tuzilishi uchun nima kerak? Barcha to‘g‘ri javoblarni belgilang.",
          ["sarlavhalarga «Заголовок 1, 2…» uslublari berilgan bo‘lishi", "hujjat o‘zgargach mundarijani yangilash",
           "Ссылки → Оглавление buyrug‘i", "har sarlavhani qalin qilish", "sahifalarni qo‘lda raqamlash"], [0, 1, 2],
          ["Word mundarijani uslublar asosida yaratadi.", "Qalin shrift yoki qo‘lda raqam yetarli emas."]),
    ],
    "6.1.09": [
        M(0, "Tezkor tugmani vazifasi bilan moslashtiring.", [
            ("Ctrl+F", "qidirish"), ("Ctrl+H", "almashtirish"), ("Ctrl+G", "sahifaga o‘tish"), ("Alt+Shift+D", "joriy sanani qo‘yish"),
            ("Alt+Shift+T", "joriy vaqtni qo‘yish")],
            ["F — find, H — replace, G — go to.", "Alt+Shift+D — date, Alt+Shift+T — time."]),
        K(0, "«Найти и заменить» oynasi nimalarga imkon beradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["so‘zni boshqasiga almashtirish", "barcha mos joylarni birdaniga almashtirish (Заменить все)", "formatni ham qidirish",
           "hujjatni chop etish", "imloni tekshirish"], [0, 1, 2],
          ["Найти и заменить — Ctrl+H.", "Chop etish — Ctrl+P, imlo — F7."]),
    ],
    "6.1.10": [
        M(0, "Tezkor tugmani vazifasi bilan moslashtiring.", [
            ("F7", "imloni tekshirish"), ("Ctrl+P", "chop etish"), ("Ctrl+S", "saqlash"), ("F12", "boshqa nom bilan saqlash"), ("Ctrl+Z", "amalni bekor qilish")],
            ["F7 — Правописание.", "F12 — «Сохранить как»."]),
        K(0, "Рецензирование lentasida qaysi buyruqlar bor? Barcha to‘g‘ri javoblarni belgilang.",
          ["Правописание", "Создать примечание", "Исправления (o‘zgarishlarni kuzatish)", "Оглавление", "Ориентация"], [0, 1, 2],
          ["Рецензирование — hujjatni tekshirish va tahrir izlari.", "Оглавление — Ссылки, Ориентация — Макет."]),
    ],
}

if __name__ == "__main__":
    add("6.1", QS)

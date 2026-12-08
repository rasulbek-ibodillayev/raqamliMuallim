"""6.2.1 «MS Excel» dars oqimi: app/content/oqim/6.2.1.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 97 ta — formula qiymati 29, ko'chirish/avtoto'ldirish 18, mantiqiy
ЕСЛИ 8, matematik 8, matn 9, havolalar 4). Formulalar shu skriptdagi kichik hisoblagich (xl) bilan hisoblanadi; nisbiy/mutlaq
havolalarni ko'chirish — shift(). Manbadagi buzuq savollar ishlatilmadi: 647 (ikki yechim), 699 (#REF!), 18084 (ajratuvchi).
Ishga tushirish: .venv/Scripts/python scripts/oqim_6_2_1.py
"""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, SQ, T, TB, bilim, tur, yoz  # noqa: E402

# ---------------- kichik Excel hisoblagichi ----------------
REF = re.compile(r"(\$?)([A-Z]{1,2})(\$?)(\d+)")


def col_n(c):
    n = 0
    for ch in c:
        n = n * 26 + ord(ch) - 64
    return n


def col_s(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def shift(formula, src, dst):
    """Formulani src katakdan dst katakka ko'chirish ($ — mutlaq)."""
    (sc, sr), (dc, dr) = [(col_n(m.group(2)), int(m.group(4))) for m in (REF.fullmatch(src), REF.fullmatch(dst))]
    dc_, dr_ = dc - sc, dr - sr

    def rep(m):
        c = m.group(2) if m.group(1) else col_s(col_n(m.group(2)) + dc_)
        r = m.group(4) if m.group(3) else str(int(m.group(4)) + dr_)
        return f"{m.group(1)}{c}{m.group(3)}{r}"
    return REF.sub(rep, formula)


FUN = {"СУММ": "SUM", "SUM": "SUM", "МАКС": "MAX", "MAX": "MAX", "МИН": "MIN", "MIN": "MIN", "СРЗНАЧ": "AVG", "AVERAGE": "AVG", "КОРЕНЬ": "SQRT",
       "ABS": "ABS", "ОСТАТ": "MOD", "ЦЕЛОЕ": "INT", "СТЕПЕНЬ": "POW", "ЗНАК": "SIGN", "ЕСЛИ": "IF", "И": "AND", "ИЛИ": "OR", "НЕ": "NOT",
       "ДЛСТР": "LEN", "ЛЕВСИМВ": "LEFT", "ПРАВСИМВ": "RIGHT", "ПСТР": "MID", "СЦЕПИТЬ": "CONCAT", "ОКРУГЛ": "ROUND", "СЧЁТ": "COUNT",
       "СЧЁТЕСЛИ": "COUNTIF", "СУММЕСЛИ": "SUMIF", "ФАКТР": "FACT", "НОК": "LCM", "НОД": "GCD", "ПРОИЗВЕД": "PROD", "ПРОПИСН": "UPPER"}


def _flat(a):
    out = []
    for x in a:
        out += _flat(x) if isinstance(x, list) else [x]
    return out


def _nums(a):
    return [x for x in _flat(a) if isinstance(x, (int, float)) and not isinstance(x, bool)]


def _crit(c):
    m = re.match(r"(<=|>=|<>|!=|==|<|>|=)?(.*)", c)
    op = {"!=": "<>", "==": "="}.get(m.group(1) or "=", m.group(1) or "=")
    try:
        v = float(m.group(2))
    except ValueError:                                   # matnli shart: "a’lo"
        v = m.group(2)
    return lambda x: (isinstance(x, (int, float)) or isinstance(v, str)) and {"<": lambda: x < v, ">": lambda: x > v, "<=": lambda: x <= v, ">=": lambda: x >= v,
                                                                           "=": lambda: x == v, "<>": lambda: x != v}[op]()


PYF = {"SUM": lambda *a: sum(_nums(a)), "MAX": lambda *a: max(_nums(a)), "MIN": lambda *a: min(_nums(a)), "AVG": lambda *a: sum(_nums(a)) / len(_nums(a)),
       "SQRT": math.sqrt, "ABS": abs, "MOD": lambda a, b: a - b * math.floor(a / b), "INT": math.floor, "POW": lambda a, b: a ** b,
       "SIGN": lambda a: (a > 0) - (a < 0), "IF": lambda c, a, b=False: a if c else b, "AND": lambda *a: all(_flat(a)), "OR": lambda *a: any(_flat(a)),
       "NOT": lambda a: not a, "LEN": lambda s: len(str(s)), "LEFT": lambda s, n=1: str(s)[:int(n)], "RIGHT": lambda s, n=1: str(s)[-int(n):],
       "MID": lambda s, i, n: str(s)[int(i) - 1:int(i) - 1 + int(n)], "CONCAT": lambda *a: "".join(str(x) for x in a),
       "ROUND": lambda x, n=0: float(round(x + (1e-9 if x >= 0 else -1e-9), int(n))), "COUNT": lambda *a: len(_nums(a)),
       "COUNTIF": lambda r, c: sum(1 for x in _flat(r) if _crit(c)(x)), "SUMIF": lambda r, c: sum(x for x in _flat(r) if _crit(c)(x)),
       "FACT": lambda n: math.factorial(int(n)), "LCM": lambda *a: math.lcm(*[int(x) for x in _nums(a)]), "GCD": lambda *a: math.gcd(*[int(x) for x in _nums(a)]),
       "PROD": lambda *a: math.prod(_nums(a)), "UPPER": lambda s: str(s).upper()}


def xl(formula, cells):
    """Excel formulasini hisoblaydi. cells: {'A1': 5, ...}; bo'sh katak — 0. Formula katakdagi formula bo'lishi ham mumkin."""
    f = formula.lstrip("=")
    parts, depth, q, cur = [], 0, False, ""
    for ch in f:                                          # yuqori darajadagi & — matnlarni ulash
        if ch == '"':
            q = not q
        elif not q and ch in "()":
            depth += 1 if ch == "(" else -1
        if ch == "&" and depth == 0 and not q:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if parts:
        return "".join(fmt(xl("=" + x, cells)) for x in parts + [cur])

    def _rc(ref):
        m = REF.fullmatch(ref)
        return col_n(m.group(2)), int(m.group(4))
    f = re.sub(r"(\$?[A-Z]{1,2}\$?\d+):(\$?[A-Z]{1,2}\$?\d+)", lambda m: "_rng({},{},{},{})".format(*_rc(m.group(1)), *_rc(m.group(2))), f)
    for ru, en in sorted(FUN.items(), key=lambda kv: -len(kv[0])):
        f = re.sub(rf"(?<![A-Za-zА-Яа-яЁё_]){ru}\(", f"_F['{en}'](", f)
    f = f.replace(";", ",").replace("<>", "!=").replace("^", "**")
    f = re.sub(r"(?<![<>!=])=(?!=)", "==", f)
    f = REF.sub(lambda m: f"_c('{m.group(2)}{m.group(4)}')", f)
    f = re.sub(r"(_c\('[A-Z]+\d+'\)|\d+(?:\.\d+)?)%", r"(\1/100)", f)

    def _c(k):
        v = cells.get(k, 0)
        return xl(v, cells) if isinstance(v, str) and v.startswith("=") else v

    def _rng(c1, r1, c2, r2):
        return [[_c(f"{col_s(c)}{r}") for c in range(c1, c2 + 1)] for r in range(r1, r2 + 1)]
    try:
        v = eval(f, {"_F": PYF, "_c": _c, "_rng": _rng, "__builtins__": {"str": str}})  # faqat shu skriptdagi formulalar
    except Exception as e:
        raise RuntimeError(f"{formula} → {f}: {e}") from e
    return v


def fmt(v):
    if isinstance(v, bool):
        return "ИСТИНА" if v else "ЛОЖЬ"
    if isinstance(v, float):
        return str(int(v)) if v.is_integer() else f"{v:g}".replace(".", ",")
    return str(v)


def cells_txt(cells):
    return ", ".join(f"{k} = {v}" for k, v in cells.items())


def XQ(formula, cells, d="medium", wrong=None, ask=None):
    """Formula natijasi: son — ochiq; matn/mantiqiy — yopiq."""
    v = fmt(xl(formula, cells))
    text = ask or f"MS Excel. {cells_txt(cells)}. {formula} formulasi natijasini aniqlang."
    st = ["Kataklar qiymatlarini formulaga qo‘yib, ichki funksiyalardan boshlab hisoblaymiz.", f"Natija: {v}."]
    if re.fullmatch(r"-?\d+(,\d+)?", v) or len(v) <= 3:
        return O(text, v, st, d, hint="Natijani kiriting")
    assert wrong and v not in wrong, (formula, v)
    return S(text, [v] + list(wrong), 0, st, d)


def COPYQ(formula, src, dst, cells, d="hard"):
    nf = shift(formula, src, dst)
    v = fmt(xl(nf, cells))
    return O(f"MS Excel. {cells_txt(cells)}. {src} katakdagi {formula} formulasi {dst} katakka nusxalandi. {dst} dagi qiymat nechaga teng?", v,
             [f"Ko‘chirish: ustun {col_n(REF.fullmatch(dst).group(2)) - col_n(REF.fullmatch(src).group(2)):+d}, qator {int(dst[1:] if dst[1].isdigit() else dst[2:]) - int(src[1:] if src[1].isdigit() else src[2:]):+d}; "
              "$ belgili qism o‘zgarmaydi.", f"Yangi formula: {nf}.", f"Qiymat: {v}."], d)


def COPYF(formula, src, dst, d="medium"):
    nf = shift(formula, src, dst)
    wrong = [w for w in dict.fromkeys([formula, shift(formula.replace("$", ""), src, dst), nf.replace("$", "")]) if w != nf][:3]
    k = 0
    while len(wrong) < 3:
        k += 1
        wrong.append(shift(formula, src, f"{col_s(col_n(REF.fullmatch(dst).group(2)) + k)}{REF.fullmatch(dst).group(4)}"))
        wrong = [w for w in dict.fromkeys(wrong) if w != nf]
    return SQ(f"MS Excel. {src} katakdagi «{formula}» formulasi {dst} katakka nusxalandi. {dst} dagi formula qanday bo‘ladi?", nf, wrong[:3],
              "Nisbiy havola ko‘chish masofasiga siljiydi, $ oldidagi qism (ustun yoki qator) qotib qoladi.", d)


# ================= darslar =================
t01 = bilim("Excel oynasi: kitob, varaq, katak",
            "Excel fayli — kitob (.xlsx), u varaqlardan (list) iborat; yangi kitobda Excel 2013+ — 1 ta varaq (2007/2010 — 3 ta). Ustunlar — harflar (A … "
            "XFD, 16 384 ta), qatorlar — raqamlar (1 048 576). Katak manzili — ustun + qator (B3). Diapazon A1:C4 — 3 ustun × 4 qator = 12 katak. "
            "Formulalar qatori (fx) — faol katak mazmuni. Katakni tahrirlash — F2 yoki 2 marta bosish. Varaqni qayta nomlash — yorlig‘ida o‘ng tugma → "
            "«Переименовать» (yoki 2 marta bosish).",
            Q("B2:C5 diapazonida nechta katak bor?", ["8", "6", "10", "4"], 0, "To‘g‘ri: 2 ustun × 4 qator = 8."),
            ["Diapazon kataklari = ustunlar soni × qatorlar soni.", "F2 — tahrirlash; fx — formulalar qatori.", "Kitob — .xlsx, varaqlar — pastdagi yorliqlar."],
            [O("A1:D3 diapazonida nechta katak bor?", 12, ["4 ustun × 3 qator = 12."], "easy"), O("C2:E10 diapazonida nechta katak bor?", 27, ["3 ustun × 9 qator = 27."], "medium"),
             SQ("Katakdagi ma’lumotni tahrirlash tugmasi?", "F2 tugmasi", ["F5 tugmasi", "F7 tugmasi", "F12 tugmasi"], "Edit cell — F2."),
             SQ("Excel 2016 da yangi kitob nechta varaq bilan ochiladi?", "1 ta varaq", ["3 ta varaq", "5 ta varaq", "varaqsiz"], "2013+ — 1 ta (2007/2010 — 3 ta).", "medium"),
             SQ("Excel fayli (2007+) kengaytmasi?", "«.xlsx» kengaytmasi", ["«.docx» kengaytmasi", "«.csv» kengaytmasi (asosiy)", "«.pptx» kengaytmasi"], "Workbook."),
             SQ("Varaqni qayta nomlash usuli?", "varaq yorlig‘ida o‘ng tugma → «Переименовать»", ["F2 bosish", "Ctrl+N", "Fayl → Сведения"], "Rename sheet."),
             SQ("Faol katak mazmuni qayerda ko‘rinadi?", "formulalar qatorida (fx)", ["holat satrida", "varaq yorlig‘ida", "lentada"], "Formula bar."),
             SQ("Katak manzili qanday yoziladi?", "ustun harfi va qator raqami (B3)", ["qator raqami va ustun harfi (3B)", "faqat raqam", "faqat harf"], "A1 uslubi."),
             O("A ustunidan Z ustunigacha nechta ustun?", 26, ["Lotin alifbosi — 26 harf."], "easy"),
             SQ("AA ustuni qaysi ustundan keyin keladi?", "Z ustunidan", ["A ustunidan", "AZ ustunidan", "B ustunidan"], "Z dan keyin AA, AB …", "medium"),
             SQ("Kitobga yangi varaq qo‘shish tugmalari?", "Shift+F11", ["Ctrl+N", "F11", "Alt+F1"], "New sheet.", "hard")])

t02 = bilim("Ma’lumot turlari va formatlar",
            "Katakka son, matn, sana/vaqt, formula (= bilan boshlanadi) kiritiladi. Son o‘ngga, matn chapga tekislanadi (standart). Formatlar (Ctrl+1 — "
            "«Формат ячеек»): Общий, Числовой (o‘nli xonalar), Денежный, Финансовый, Дата, Время, Процентный (0,25 → 25%), Дробный, Экспоненциальный, "
            "Текстовый. ##### — ustun tor, son sig‘madi. Sana — ichida son (1.1.1900 dan kunlar). CSV — vergul/nuqta-vergul bilan ajratilgan matn fayl.",
            Q("Katakda ##### ko‘rinsa bu nimani bildiradi?", ["ustun kengligi yetmaydi", "formula xato", "katak bo‘sh", "matn juda uzun"], 0, "To‘g‘ri: son sig‘madi."),
            ["Son — o‘ngga, matn — chapga.", "Ctrl+1 — Формат ячеек.", "Foiz formati qiymatni 100 ga ko‘paytirib ko‘rsatadi."],
            [O("0,25 qiymatli katakka «Процентный» format berildi. Katakda necha foiz ko‘rinadi (faqat sonni yozing)?", 25, ["Foiz formati: × 100.", "25%."], "easy"),
             SQ("«Формат ячеек» oynasi tugmalari?", "Ctrl+1", ["Ctrl+F", "Ctrl+P", "F4"], "Format Cells."),
             SQ("Formula nima bilan boshlanadi?", "= belgisi bilan", ["# belgisi bilan", "! belgisi bilan", "@ belgisi bilan"], "Formula — =."),
             SQ("Kiritilgan son katakda standart holda qanday tekislanadi?", "o‘ngga", ["chapga", "markazga", "kenglik bo‘yicha"], "Raqamlar — o‘ngga."),
             SQ("Pul (so‘m) ko‘rinishidagi format?", "«Денежный» (pul)", ["«Процентный»", "«Дата»", "«Текстовый»"], "Currency."),
             SQ("Excel sanani ichida qanday saqlaydi?", "son sifatida (kunlar tartib raqami)", ["matn sifatida", "rasm sifatida", "formula sifatida"], "Serial date.", "medium"),
             SQ("Son matn sifatida saqlanishi uchun qaysi format?", "«Текстовый»", ["«Общий»", "«Числовой»", "«Экспоненциальный»"], "Text format."),
             SQ("1 234 567 «Экспоненциальный» formatda qanday ko‘rinadi?", "1,23E+06", ["1234567", "1,23%", "12,3E+05"], "Scientific.", "hard"),
             SQ("Kasrdagi o‘nli xonalar sonini oshirish tugmasi qayerda?", "Главная → Число → «Увеличить разрядность»", ["Вставка → Таблица", "Вид → Масштаб", "Данные → Сортировка"],
                "Increase decimal.", "medium"),
             SQ("CSV fayl nima?", "qiymatlari vergul (yoki nuqta-vergul) bilan ajratilgan matn fayl", ["rasm fayli", "Excel makrosi", "arxiv"], "Comma-separated values.", "medium"),
             SQ("Kiritilgan matn katakda standart holda qanday tekislanadi?", "chapga", ["o‘ngga", "markazga", "yuqoriga"], "Matn — chapga.")])

t03 = tur("Formulalar va amallar", "hisob", [
    T("= ifoda",
      "Formula «=» bilan boshlanadi: =A1+B1*2. Amallar: + − * / ^ (daraja), % (foiz), & (matnlarni ulash); taqqoslash = <> < > <= >= natijasi "
      "ИСТИНА/ЛОЖЬ. Ustuvorlik: qavs → ^ → * / → + − → & → taqqoslash. Katakda natija, formulalar qatorida formula ko‘rinadi. Xatolar: #ДЕЛ/0! "
      "— nolga bo‘lish, #ИМЯ? — noma’lum nom, #ЗНАЧ! — noto‘g‘ri tur, #ССЫЛКА! — yo‘q katak."),
    Q("A1 = 4, B1 = 5. =A1+B1*2 = ?", ["14", "18", "13", "10"], 0, "To‘g‘ri: 5 · 2 = 10, 4 + 10 = 14."),
], [M("Hisoblash", ["Kataklar qiymatini qo‘ying.", "Ustuvorlik bo‘yicha hisoblang.", "Taqqoslash natijasi — ИСТИНА/ЛОЖЬ."])],
    [XQ("=(A1+B1)/C1-D1", {"A1": 16, "B1": 8, "C1": 3, "D1": 4}, "easy"), XQ("=A1+B1*2^2", {"A1": 4, "B1": 5}, "easy"), XQ("=(A1+B1)*C1/2", {"A1": 4, "B1": 6, "C1": 3}, "easy"),
     XQ("=A1*B1>C1*10", {"A1": 4, "B1": 5, "C1": 6}, "medium", wrong=["ИСТИНА", "20", "60"]), XQ("=A1^2-B1^2", {"A1": 7, "B1": 5}, "easy"),
     XQ("=A1/B1+C1%", {"A1": 50, "B1": 4, "C1": 50}, "medium"), XQ("=A1&B1", {"A1": 12, "B1": 34}, "medium", wrong=["46", "12+34", "#ЗНАЧ!"]),
     SQ("=A1/0 formulasi qanday xato beradi?", "#ДЕЛ/0!", ["#ИМЯ?", "#ЗНАЧ!", "#ССЫЛКА!"], "Nolga bo‘lish.", "easy"),
     SQ("Tomoni A1 va balandligi B1 bo‘lgan parallelogramm yuzini hisoblovchi formula?", "=A1*B1", ["=A1+B1", "=(A1+B1)*2", "=A1*B1/2"], "S = a · h.", "easy"),
     SQ("Noto‘g‘ri yozilgan funksiya nomi qanday xato beradi?", "#ИМЯ?", ["#ДЕЛ/0!", "#Н/Д", "#ЧИСЛО!"], "Name error.", "medium"),
     XQ("=(A1-B1)*(A1+B1)/C1", {"A1": 9, "B1": 3, "C1": 8}, "medium")])

t04 = tur("Nisbiy, mutlaq va aralash havolalar", "hisob", [
    T("$ — qotirish",
      "Havola turlari: nisbiy A1 (ko‘chirilganda ustun ham, qator ham siljiydi), mutlaq $A$1 (o‘zgarmaydi), aralash $A1 (ustun qotgan, qator siljiydi) "
      "va A$1 (qator qotgan). F4 — havola turini almashtirish. Ko‘chirishda: formula necha ustun o‘ngga/chapga va necha qator pastga/yuqoriga "
      "ko‘chsa, nisbiy qismlar shuncha siljiydi. Masalan, E14 dagi =B$6 → H28: ustun +3 (B → E), qator qotgan: =E$6."),
    TB("C3 dagi formula D5 ga ko‘chsa (+1 ustun, +2 qator)", ["C3 da", "D5 da"], [["=A1", "=B3"], ["=$A$1", "=$A$1"], ["=$A1", "=$A3"], ["=A$1", "=B$1"]]),
    Q("Mutlaq havola qaysi?", ["$B$2", "B2", "$B2", "B$2"], 0, "To‘g‘ri: ikkala qism qotgan."),
], [M("Siljitish", ["Ko‘chish masofasini toping: Δustun, Δqator.", "$ siz qismlarga Δ ni qo‘shing.", "$ li qismlarni o‘zgartirmang."])],
    [COPYF("=A1*$B$1", "C3", "C6", "easy"), COPYF("=$A2+B$1", "C2", "E5"), COPYF("=SUM(A1:A5)", "A6", "C6", "easy"),
     COPYF("=A$1*$A2", "B2", "D4", "hard"), COPYF("=B3*B1", "C3", "C6"), COPYF("=$C$2-D2", "E2", "E7", "easy"),
     SQ("Havola turini almashtirish (A1 → $A$1 → A$1 → $A1) tugmasi?", "F4 tugmasi", ["F2 tugmasi", "F9 tugmasi", "Ctrl+$ tugmalari"], "F4.", "easy"),
     SQ("Barcha ishchilar uchun bir xil soliq stavkasi B1 da. C3 ga =B3*B1 yozilib C6 gacha to‘ldirildi. Nima noto‘g‘ri?", "B1 mutlaq bo‘lishi kerak: =B3*$B$1",
        ["hammasi to‘g‘ri", "B3 mutlaq bo‘lishi kerak", "formula C1 ga yozilishi kerak"], "To‘ldirishda B1 → B2, B3 … siljib ketadi.", "medium"),
     COPYF("=A1+$A$1", "B1", "B4", "medium"), COPYF("=SUM($A1:C1)", "D1", "D3", "hard")])

t05 = tur("Formulani ko‘chirish va qiymat", "hisob", [
    T("Ko‘chir, keyin hisobla",
      "Savol «ko‘chirilgan formula qiymati nechaga teng» bo‘lsa: 1) ko‘chish masofasini toping; 2) nisbiy havolalarni siljiting ($ li qism — joyida); "
      "3) yangi formulani jadval qiymatlari bilan hisoblang (bo‘sh katak — 0). Matnli katak arifmetikada xato beradi, SUM da esa e’tiborga olinmaydi. "
      "Testda tez yo‘l: avval yangi formulani to‘liq yozib oling — xatoning asosiy manbai siljitishda."),
    Q("A1 = 2, A2 = 5, B1 = =A1*3. B1 ni B2 ga nusxalasa B2 = ?", ["15", "6", "10", "7"], 0, "To‘g‘ri: =A2*3 = 15."),
], [M("Ikki qadam", ["Yangi formulani yozing (siljitish).", "Qiymatlarni qo‘yib hisoblang."])],
    [COPYQ("=$B$1+$A2*B2", "D5", "C6", {"A1": 6, "B1": 0, "C1": 12, "A2": -2, "B2": 7, "C2": 5, "A3": 4, "B3": -9, "C3": 8}, "hard"),
     COPYQ("=$A$1+A2", "B1", "B4", {"A1": 1, "A2": 2, "A3": 3, "A4": 4, "A5": 5}, "medium"),
     COPYQ("=A1*2", "B1", "B3", {"A1": 4, "A2": 7, "A3": 9}, "easy"), COPYQ("=A1+B$1", "C2", "D3", {"A1": 3, "B1": 10, "B2": 5, "C1": 2, "C2": 8}, "medium"),
     COPYQ("=$A1*B1", "C1", "C2", {"A1": 2, "B1": 3, "A2": 4, "B2": 6}, "easy"), COPYQ("=SUM(A1:A3)", "B4", "C4", {"A1": 1, "A2": 2, "A3": 3, "B1": 10, "B2": 20, "B3": 30}, "medium"),
     COPYQ("=A$1+$B2", "C3", "D5", {"A1": 5, "B1": 6, "B2": 7, "B3": 8, "B4": 9, "C1": 1}, "hard"),
     COPYQ("=MAX(A1:B2)-A1", "C1", "C2", {"A1": 4, "B1": 9, "A2": 3, "B2": 11, "A3": 6, "B3": 2}, "medium"),
     COPYQ("=$A$1*B1", "C1", "C3", {"A1": 3, "B1": 2, "B2": 5, "B3": 7}, "easy"),
     SQ("Bo‘sh katakka havola arifmetik formulada qanday qiymat sifatida olinadi?", "nol (0) sifatida", ["#ЗНАЧ! xatosi sifatida", "bir (1) sifatida", "matn sifatida"], "Bo‘sh — 0.", "easy")])


def fill_ap(a1, b1, target):
    step = b1 - a1
    k = col_n(target.rstrip("0123456789")) - 1
    return a1 + step * k


t13 = tur("Avtoto‘ldirish va progressiya", "hisob", [
    T("Qadamni toping",
      "Ikki katak (A1 = 5, B1 = 6) belgilanib marker bilan tortilsa — arifmetik progressiya: qadam = B1 − A1; n-katak = A1 + (n − 1) · qadam. "
      "Ustun tartib raqami: A — 1, Z — 26, AA — 27, BA — 53. Bitta son tortilsa — nusxalanadi (Ctrl bilan — progressiya). Formula tortilsa — "
      "nisbiy havolalar siljiydi (FAKTR(A1) → FAKTR(B1) …). «Прогрессия» oynasi: qadam va chegaraviy qiymat — chegaradan oshmaguncha yoziladi."),
    Q("A1 = 2, B1 = 5 tortilsa E1 = ?", ["14", "11", "17", "20"], 0, "To‘g‘ri: qadam 3, E — 5-katak: 2 + 4 · 3 = 14."),
], [M("Formula", ["Qadam = 2-qiymat − 1-qiymat.", "Katak tartib raqami n (ustun harfidan).", "Qiymat = boshlang‘ich + (n − 1) · qadam."])],
    [O("A1 = 5, B1 = 6 belgilanib marker bilan BA1 gacha tortildi. BA1 dagi qiymat?", fill_ap(5, 6, "BA1"), ["Qadam 1; BA — 53-ustun.", f"5 + 52 · 1 = {fill_ap(5, 6, 'BA1')}."], "medium"),
     O("A1 = 2, B1 = 3 belgilanib AA1 gacha tortildi. AA1 = ?", fill_ap(2, 3, "AA1"), ["AA — 27-ustun.", f"2 + 26 = {fill_ap(2, 3, 'AA1')}."], "medium"),
     O("A1 = 4, B1 = 5 belgilanib BA1 gacha tortildi. BA1 = ?", fill_ap(4, 5, "BA1"), ["BA — 53-ustun.", "4 + 52 = 56."], "medium"),
     O("A1 = 1, A2 = ФАКТР(A1), B1 = 2, B2 = ФАКТР(B1). A1:B2 belgilanib F2 gacha tortildi. F2 = ?", math.factorial(6), ["1-qator: 1, 2, 3, … F1 = 6.", "F2 = ФАКТР(F1) = 720."], "hard"),
     O("A1 = 1, A2 = ФАКТР(A1), B1 = 2, B2 = ФАКТР(B1). A1:B2 belgilanib J2 gacha tortildi. J2 = ?", math.factorial(10), ["J1 = 10.", "J2 = 10! = 3 628 800."], "hard"),
     O("A1 = 1 dan boshlab qadam 3 bilan pastga to‘ldirildi (A1, A2, …). 70 soni qaysi qatorda?", (70 - 1) // 3 + 1, ["n-qator: 1 + (n − 1) · 3 = 70.", "n = 24."], "medium"),
     O("A1 = 1, qadam 2. 61 soni nechanchi qatorda?", (61 - 1) // 2 + 1, ["1 + (n − 1) · 2 = 61.", "n = 31."], "medium"),
     O("A1 = 1, «Прогрессия»: qadam 3, chegaraviy qiymat 100 (ustun bo‘yicha). Nechta katak to‘ldiriladi?", len(range(1, 101, 3)), ["1, 4, …, 100.", "34 ta."], "medium"),
     O("A1 = 10, B1 = 7 belgilanib F1 gacha tortildi. F1 = ?", fill_ap(10, 7, "F1"), ["Qadam −3; F — 6-katak.", "10 − 15 = −5."], "medium"),
     O("Z ustuni nechanchi ustun?", 26, ["A — 1, …, Z — 26."], "easy"),
     O("A1 = 3 (bitta katak) Ctrl bosilmasdan E1 gacha tortildi. E1 = ?", 3, ["Bitta son — nusxalanadi."], "easy")])

t06 = tur("Statistik funksiyalar", "hisob", [
    T("СУММ, СРЗНАЧ, МАКС, МИН, СЧЁТ",
      "СУММ (SUM) — yig‘indi, СРЗНАЧ (AVERAGE) — o‘rta arifmetik, МАКС (MAX), МИН (MIN), СЧЁТ (COUNT) — sonli kataklar soni, СЧЁТЗ — bo‘sh "
      "bo‘lmaganlar. Argumentlar nuqta-vergul bilan: =МАКС(19;20;23), diapazon — A1:B5. Matnli va bo‘sh kataklar СУММ, СРЗНАЧ, СЧЁТ da "
      "hisobga olinmaydi. Testda: СРЗНАЧ ning maxraji — faqat sonli kataklar soni."),
    Q("=МАКС(19;20;23) = ?", ["23", "19", "62", "20"], 0, "To‘g‘ri: eng kattasi."),
], [M("Funksiya", ["Argumentlardagi sonlarni yozing.", "Funksiyani qo‘llang.", "Matn va bo‘sh kataklarni tashlang."])],
    [XQ("=СРЗНАЧ(A1:A4)", {"A1": 10, "A2": 20, "A3": 30, "A4": 40}, "easy"),
     XQ("=СУММ(A1:B2)", {"A1": 3, "B1": 4, "A2": 5, "B2": 6}, "easy"), XQ("=МИН(A1:C1)+МАКС(A1:C1)", {"A1": 7, "B1": -2, "C1": 5}, "easy"),
     XQ("=СЧЁТ(A1:A5)", {"A1": 3, "A2": "olma", "A3": 5, "A4": "", "A5": 8}, "medium"), XQ("=СРЗНАЧ(A1:A4)", {"A1": 6, "A2": "matn", "A3": 9, "A4": 3}, "medium"),
     XQ("=СУММ(A1:A3)/СЧЁТ(A1:A3)", {"A1": 4, "A2": 8, "A3": 12}, "easy"), XQ("=МАКС(A1:B2)-МИН(A1:B2)", {"A1": 15, "B1": 3, "A2": 9, "B2": 21}, "easy"),
     XQ("=СУММ(A1:A3;10)", {"A1": 1, "A2": 2, "A3": 3}, "medium"),
     SQ("СРЗНАЧ funksiyasi nimani hisoblaydi?", "belgilangan kataklardagi sonlarning o‘rta arifmetigini", ["yig‘indini", "eng kattasini", "kataklar sonini"], "AVERAGE.", "easy"),
     XQ("=СРЗНАЧ(A1:C1)*СЧЁТ(A1:C1)", {"A1": 5, "B1": 7, "C1": 9}, "medium")])

t07 = tur("Mantiqiy funksiyalar: ЕСЛИ, И, ИЛИ", "hisob", [
    T("ЕСЛИ(shart; rost bo‘lsa; yolg‘on bo‘lsa)",
      "=ЕСЛИ(shart; A; B) — shart rost bo‘lsa A, aks holda B. И (AND) — hamma shart rost; ИЛИ (OR) — kamida bittasi; НЕ (NOT). Ichma-ich: "
      "=ЕСЛИ(B2<=150000; B2−10%*B2; ЕСЛИ(B2<=200000; B2−20%*B2; B2−30%*B2)) — birinchi rost shartdagi qiymat. Matnli natija qo‘shtirnoqda. "
      "Mantiqiy funksiya natijasi — ИСТИНА/ЛОЖЬ."),
    Q("=ЕСЛИ(5>3; \"ha\"; \"yo‘q\") = ?", ["ha", "yo‘q", "ИСТИНА", "5"], 0, "To‘g‘ri: shart rost."),
], [M("Ichkaridan", ["Ichki shartlarni (И/ИЛИ) hisoblang.", "ЕСЛИ tarmog‘ini tanlang.", "Ichma-ich ЕСЛИ da birinchi rost shartda to‘xtang."])],
    [XQ("=ЕСЛИ(B2<=150000;B2-10%*B2;ЕСЛИ(B2<=200000;B2-20%*B2;B2-30%*B2))", {"B2": 180000}, "medium"),
     XQ("=ЕСЛИ(B2<=150000;B2-10%*B2;ЕСЛИ(B2<=200000;B2-20%*B2;B2-30%*B2))", {"B2": 250000}, "medium",
        ask="MS Excel. B2 = 250000 (xarid summasi). C2 dagi chegirmali narx formulasi: =ЕСЛИ(B2<=150000;B2-10%*B2;ЕСЛИ(B2<=200000;B2-20%*B2;B2-30%*B2)). C2 = ?"),
     XQ("=ЕСЛИ(И(A1>0;B1>0);A1*B1;A1+B1)", {"A1": 4, "B1": -3}, "medium"), XQ("=ЕСЛИ(ИЛИ(A1>10;B1>10);1;0)", {"A1": 4, "B1": 12}, "easy"),
     XQ("=ИЛИ(A1>5;B1<0)", {"A1": 3, "B1": 2}, "easy", wrong=["ИСТИНА", "0", "#ЗНАЧ!"]), XQ("=И(A1>=0;A1<=10)", {"A1": 7}, "easy", wrong=["ЛОЖЬ", "7", "1"]),
     XQ("=ЕСЛИ(ОСТАТ(A1;2)=0;\"juft son\";\"toq son\")", {"A1": 17}, "easy", wrong=["juft son", "1", "ИСТИНА"]),
     XQ("=ЕСЛИ(ИЛИ(КОРЕНЬ(B1)=ОСТАТ(A1;C1);ЗНАК(D1)+1<0);\"Java\";\"Python\")", {"A1": 11, "B1": 9, "C1": 4, "D1": -5}, "hard", wrong=["Python", "ИСТИНА", "3"]),
     SQ("A1 (x) nuqta [B1; C1] kesmaga tegishli bo‘lsa «YES», aks holda «NO» chiqaruvchi formula?", "=ЕСЛИ(И(A1>=B1;A1<=C1);\"YES\";\"NO\")",
        ["=ЕСЛИ(ИЛИ(A1>=B1;A1<=C1);\"YES\";\"NO\")", "=ЕСЛИ(A1>=B1;\"YES\";\"NO\")", "=И(A1>B1;\"YES\")"], "Ikkala shart ham kerak — И.", "medium"),
     XQ("=ЕСЛИ(A1>B1;A1-B1;B1-A1)", {"A1": 6, "B1": 15}, "easy"),
     XQ("=ЕСЛИ(НЕ(A1>0);\"manfiy\";\"musbat\")", {"A1": -4}, "easy", wrong=["musbat", "ЛОЖЬ", "-4"])])

t08 = tur("Shartli hisoblash: СЧЁТЕСЛИ, СУММЕСЛИ", "hisob", [
    T("Shart bo‘yicha sanash va qo‘shish",
      "=СЧЁТЕСЛИ(diapazon; \"shart\") — shartga mos kataklar soni (\">5\", \"<=0\", \"<>3\", aniq qiymat). =СУММЕСЛИ(diapazon; \"shart\") — mos "
      "kataklar yig‘indisi (uchinchi argument bilan boshqa ustundan). Shart qo‘shtirnoqda yoziladi. Testda tez yo‘l: diapazondagi sonlarni "
      "yozib, shartga mosini belgilang."),
    Q("A1:A5 = 3, 8, 1, 9, 5. =СЧЁТЕСЛИ(A1:A5;\">4\") = ?", ["3", "2", "4", "22"], 0, "To‘g‘ri: 8, 9, 5."),
], [M("Belgilash", ["Diapazon qiymatlarini yozing.", "Shartga moslarini belgilang.", "Sanang yoki qo‘shing."])],
    [XQ("=СЧЁТЕСЛИ(A1:A5;\">4\")", {"A1": 3, "A2": 8, "A3": 1, "A4": 9, "A5": 5}, "easy"), XQ("=СУММЕСЛИ(A1:A5;\">4\")", {"A1": 3, "A2": 8, "A3": 1, "A4": 9, "A5": 5}, "easy"),
     XQ("=СЧЁТЕСЛИ(A1:B2;\"<7\")", {"A1": -4, "A2": -1, "B1": 8, "B2": 5}, "medium"), XQ("=СУММЕСЛИ(A1:A6;\"<0\")", {"A1": -2, "A2": 2, "A3": 1, "A4": 3, "A5": -4, "A6": 6}, "medium"),
     XQ("=СЧЁТЕСЛИ(A1:A6;\"<>2\")", {"A1": 2, "A2": 5, "A3": 2, "A4": 7, "A5": 2, "A6": 1}, "medium"),
     XQ("=СЧЁТЕСЛИ(A1:A4;\">=10\")*10", {"A1": 10, "A2": 9, "A3": 15, "A4": 10}, "medium"),
     XQ("=СУММЕСЛИ(A1:A5;\">=3\")-СЧЁТЕСЛИ(A1:A5;\">=3\")", {"A1": 1, "A2": 3, "A3": 5, "A4": 2, "A5": 4}, "hard"),
     XQ("=СЧЁТЕСЛИ(A1:C2;\"=0\")", {"A1": 0, "B1": 3, "C1": 0, "A2": 5, "B2": 0, "C2": 1}, "easy"),
     SQ("Faqat 5 dan katta sonlar yig‘indisi uchun qaysi formula?", "=СУММЕСЛИ(A1:A10;\">5\")", ["=СЧЁТЕСЛИ(A1:A10;\">5\")", "=СУММ(A1:A10>5)", "=ЕСЛИ(A1:A10>5)"], "SUMIF.", "easy"),
     SQ("Ro‘yxatda «a’lo» so‘zi necha marta uchrashini sanash?", "=СЧЁТЕСЛИ(B1:B30;\"a’lo\")", ["=СЧЁТ(B1:B30)", "=СУММ(B1:B30;\"a’lo\")", "=ДЛСТР(B1:B30)"], "Matn sharti.", "medium"),
     XQ("=СУММЕСЛИ(A1:A4;\"<>5\")", {"A1": 5, "A2": 6, "A3": 5, "A4": 4}, "medium")])

t09 = tur("Matematik funksiyalar", "hisob", [
    T("КОРЕНЬ, ABS, ЦЕЛОЕ, ОСТАТ, СТЕПЕНЬ, ЗНАК, ОКРУГЛ",
      "КОРЕНЬ(x) — kvadrat ildiz; ABS(x) — modul; ЦЕЛОЕ(x) — pastga butun (ЦЕЛОЕ(−6,985) = −7); ОСТАТ(a; b) — qoldiq (ishorasi b niki: ОСТАТ(−7; 3) = 2); "
      "СТЕПЕНЬ(a; n) — daraja; ЗНАК(x) — 1, 0 yoki −1; ОКРУГЛ(x; n) — n xonagacha yaxlitlash; ФАКТР — faktorial; НОД/НОК — EKUB/EKUK; ПРОИЗВЕД — "
      "ko‘paytma; LN, LOG10, SIN, COS (radianda). Testda: ЦЕЛОЕ manfiy sonda kattaroq modulga ketadi."),
    Q("=ЦЕЛОЕ(-6,985) = ?", ["-7", "-6", "7", "6"], 0, "To‘g‘ri: pastga (−∞ ga) yaxlitlash."),
], [M("Funksiyalar", ["Ichki funksiyalardan boshlang.", "ЦЕЛОЕ — pastga, ОКРУГЛ — eng yaqiniga.", "ОСТАТ — bo‘luvchi ishorasida."])],
    [XQ("=ЦЕЛОЕ(-6.985)+МАКС(15;25;3)", {}, "medium", ask="MS Excel. =ЦЕЛОЕ(-6,985)+МАКС(15;25;3) formulasi natijasi?"),
     XQ("=КОРЕНЬ(B2)+СУММ(B2:B3)-ABS(B1)", {"A1": -2, "B1": -1, "B2": 9, "B3": -4}, "easy"),
     XQ("=НОК(КОРЕНЬ(A2);ПРОИЗВЕД(B2;2);ЗНАК(C2))", {"A2": 25, "B2": 10, "C2": 45}, "medium"),
     XQ("=СТЕПЕНЬ(2*A2;B2-2)", {"A1": -7, "A2": -1, "B1": 7, "B2": 5}, "medium"), XQ("=ОСТАТ(-7;3)", {}, "hard", ask="MS Excel. =ОСТАТ(-7;3) natijasi?"),
     XQ("=ОКРУГЛ(A1;1)*10", {"A1": 3.46}, "medium"), XQ("=ЗНАК(A1)*ABS(B1)", {"A1": -12, "B1": -5}, "easy"),
     XQ("=ФАКТР(A1)/ФАКТР(A1-2)", {"A1": 6}, "medium"), XQ("=НОД(A1;B1)+НОК(A1;B1)", {"A1": 12, "B1": 18}, "medium"),
     XQ("=ЦЕЛОЕ(A1/B1)+ОСТАТ(A1;B1)", {"A1": 47, "B1": 5}, "easy"),
     SQ("Quyidagi ifodalardan qaysilari to‘g‘ri yozilgan: =COS(67), =LN(50)/LN(10), =SIN(COS(1))?", "hammasi to‘g‘ri", ["faqat =COS(67)", "faqat =LN(50)/LN(10)", "hech biri"],
        "Uchala formula ham sintaksis jihatdan to‘g‘ri.", "medium")])

t14 = tur("Matn funksiyalari", "hisob", [
    T("ДЛСТР, ЛЕВСИМВ, ПРАВСИМВ, ПСТР, СЦЕПИТЬ",
      "ДЛСТР(matn) — belgilar soni (probel ham); ЛЕВСИМВ(matn; n) — chapdan n belgi; ПРАВСИМВ(matn; n) — o‘ngdan n belgi; ПСТР(matn; i; n) — i-o‘rindan "
      "n belgi; СЦЕПИТЬ(…) yoki & — ulash; ПРОПИСН — katta harflar; СТРОЧН — kichik; ЗНАЧЕН — matnni songa; НАЙТИ(nima; qayerda) — o‘rni. "
      "Testda tez yo‘l: matn harflari ostiga 1 dan raqam yozing."),
    Q("=ПСТР(\"informatika\";3;4) = ?", ["form", "info", "nfor", "orma"], 0, "To‘g‘ri: 3-harfdan 4 ta: f-o-r-m."),
], [M("Raqamlash", ["Harflarni 1 dan raqamlang.", "Funksiya bo‘yicha belgilarni oling.", "Ulashni oxirida bajaring."])],
    [XQ("=ДЛСТР(A1)", {"A1": "Avtomexanik"}, "easy"), XQ("=ПСТР(A1;2;4)", {"A1": "Avtomexanik"}, "medium", wrong=["Avto", "tome", "vtomex"]),
     XQ("=ЛЕВСИМВ(A1;3)&ПРАВСИМВ(A1;2)", {"A1": "informatika"}, "medium", wrong=["infoka", "inf ka", "informa"]),
     XQ("=ДЛСТР(\"Axborot \")+ДЛСТР(ЛЕВСИМВ(\"Algoritm\";5))", {}, "medium", ask="MS Excel. =ДЛСТР(\"Axborot \")+ДЛСТР(ЛЕВСИМВ(\"Algoritm\";5)) natijasi?"),
     XQ("=ПРОПИСН(ЛЕВСИМВ(A1;4))", {"A1": "raqamli"}, "easy", wrong=["raqa", "RAQAMLI", "Raqa"]),
     XQ("=ДЛСТР(СЦЕПИТЬ(A1;B1))", {"A1": "Ali", "B1": "Valiyev"}, "easy"), XQ("=ПСТР(A1;ДЛСТР(A1)-2;3)", {"A1": "attestatsiya"}, "hard", wrong=["att", "siy", "tsiya"]),
     SQ("ДЛСТР funksiyasining vazifasi?", "matndagi belgilar sonini sanaydi", ["matnni katta harflarga o‘tkazadi", "matndan bo‘lak ajratadi", "matnlarni ulaydi"], "LEN.", "easy"),
     SQ("Matn ko‘rinishidagi sonni songa o‘tkazuvchi funksiya?", "ЗНАЧЕН (VALUE)", ["ТЕКСТ (TEXT)", "ДЛСТР (LEN)", "СЦЕПИТЬ (CONCATENATE)"], "VALUE.", "medium"),
     XQ("=ПРАВСИМВ(A1;3)&ЛЕВСИМВ(A1;1)", {"A1": "Toshkent"}, "medium", wrong=["Tosent", "kentT", "TentT"])])

t10 = tur("Formula qiymatini hisoblash (aralash)", "hisob", [
    T("Bog‘liq kataklar",
      "Murakkab savollarda katak boshqa katakdagi formulaga bog‘liq: avval bog‘liq kataklarni hisoblang (D2 = E1*2, E1 = D1+5 …), keyin so‘ralganini. "
      "«Qaysi formula 9 beradi» savolida har variantni hisoblang. Rus nomlari: ЕСЛИ (IF), СУММ (SUM), МАКС, МИН, КОРЕНЬ (SQRT), ОСТАТ (MOD), "
      "ЦЕЛОЕ (INT), СТЕПЕНЬ (POWER), СЧЁТЕСЛИ (COUNTIF), НОК (LCM). Testda tez yo‘l: avval eng oson variantlarni hisoblab chiqarib tashlang."),
    Q("D1 = 10, E1 = =D1+5, D2 = =E1*2. D2 = ?", ["30", "15", "20", "25"], 0, "To‘g‘ri: E1 = 15, D2 = 30."),
], [M("Bog‘liqlik zanjiri", ["So‘ralgan katak qaysi kataklarga bog‘liqligini yozing.", "Ularni pastdan yuqoriga hisoblang.", "Natijani tekshiring."])],
    [XQ("=КОРЕНЬ(D2-14)", {"D1": 10, "E1": "=D1+5", "D2": "=E1*2"}, "medium", ask="MS Excel. D1 = 10, E1 = =D1+5, D2 = =E1*2, F1 = =КОРЕНЬ(D2-14). F1 qiymati?"),
     SQ("A1 = −4, A2 = −1, B1 = 8, B2 = 5. Natijasi 9 bo‘ladigan formula?", "=МАКС(ABS(A1)+B2;A2+B1)", ["=СТЕПЕНЬ(B2;A1+1)", "=МИН(-A1-B2;A2-B1)", "=СЧЁТЕСЛИ(A1:B2;\"<7\")"],
        "МАКС(4 + 5; −1 + 8) = МАКС(9; 7) = 9; qolganlari 0,008; −9; 3.", "medium"),
     XQ("=МИН(ABS(A1)+B2;ABS(A2)+B1)", {"A1": -4, "A2": -1, "B1": 8, "B2": 5}, "easy"), XQ("=ABS(A1+B2)+A2+B1", {"A1": -4, "A2": -1, "B1": 8, "B2": 5}, "easy"),
     XQ("=СУММ(A1:C1)/C1/2", {"A1": 75, "B1": 50, "C1": 25}, "easy"), XQ("=ПСТР(C2;2;4)", {"C2": "Avtomexanik"}, "medium", wrong=["Avto", "tome", "mexa"]),
     XQ("=ЕСЛИ(C1-A1>B1-A1;5;7)", {"A1": 4, "B1": 5, "C1": 6}, "easy"), XQ("=ЕСЛИ(C1-A1>B1-A1;5;7)", {"A1": 100, "B1": 500, "C1": 1000}, "easy"),
     XQ("=МАКС(A1+B1;ABS(A2)+B2)", {"A1": -4, "A2": -1, "B1": 8, "B2": 5}, "easy"),
     XQ("=СУММ(A1:A3)*B1", {"A1": 2, "A2": "=A1*3", "A3": "=A2-1", "B1": "=A3/5"}, "hard"),
     XQ("=ЕСЛИ(A1>B1;СТЕПЕНЬ(A1;2);КОРЕНЬ(B1))", {"A1": 3, "B1": 16}, "easy")])

t11 = bilim("Saralash, filtr va shartli formatlash",
            "«Данные» yorlig‘i: Сортировка (A→Я o‘sish, Я→A kamayish; bir necha daraja — avval bir ustun, keyin boshqasi), Фильтр (Ctrl+Shift+L — "
            "ustun sarlavhasida tugma; mos kelmagan qatorlar yashiriladi, o‘chirilmaydi), Расширенный фильтр (shartlar oralig‘i bilan). Shartli "
            "formatlash — «Главная → Условное форматирование»: shart bajarilgan kataklarga rang (gistogramma, rang shkalasi, belgilar). Diagrammalar — "
            "«Вставка»: gistogramma, grafik, doiraviy (bitta qator ma’lumot ulushlari).",
            Q("Filtr qo‘llanganda mos kelmagan qatorlar nima bo‘ladi?", ["yashiriladi (o‘chirilmaydi)", "o‘chiriladi", "boshqa varaqqa ko‘chadi", "qizil bo‘ladi"], 0, "To‘g‘ri: vaqtincha yashiriladi."),
            ["Saralash/filtr — «Данные»; shartli formatlash — «Главная».", "Filtr qatorlarni yashiradi.", "Doiraviy diagramma — ulushlar."],
            [SQ("Filtrni yoqish tugmalari?", "Ctrl+Shift+L", ["Ctrl+F", "Ctrl+L", "Alt+F"], "AutoFilter."),
             SQ("Familiyalarni alifbo bo‘yicha tartiblash?", "Данные → Сортировка (А→Я)", ["Вставка → Таблица", "Вид → Порядок", "Формулы → Сортировка"], "Sort A–Z."),
             SQ("50 dan katta sonlarni qizil rangga bo‘yash?", "Условное форматирование (shartli formatlash)", ["Фильтр", "Сортировка", "Проверка данных"], "Conditional formatting."),
             SQ("Har bir mintaqaning umumiy savdodagi ulushini ko‘rsatish uchun qaysi diagramma?", "doiraviy diagramma", ["chiziqli grafik", "nuqtali diagramma", "gistogramma"],
                "Pie — ulushlar.", "medium"),
             SQ("Vaqt bo‘yicha o‘zgarishni ko‘rsatish uchun qulay diagramma?", "grafik (chiziqli)", ["doiraviy", "halqasimon", "piramida"], "Line chart.", "medium"),
             SQ("Ikki darajali saralash nima?", "avval bir ustun bo‘yicha, teng qiymatlarda ikkinchisi bo‘yicha", ["ikki marta bosish", "faqat raqamlarni", "ikki varaqni"],
                "Multi-level sort.", "medium"),
             SQ("Kirish qiymatini cheklash (masalan, faqat 1–5) qayerda?", "Данные → Проверка данных", ["Главная → Шрифт", "Вид → Сетка", "Вставка → Символ"], "Data validation.", "hard"),
             SQ("Diagramma qaysi yorliqdan qo‘yiladi?", "Вставка", ["Данные", "Формулы", "Рецензирование"], "Insert → Chart."),
             SQ("Kamayish tartibida saralash?", "Я→А (yoki «по убыванию»)", ["А→Я", "Фильтр", "Группировать"], "Descending."),
             SQ("Filtrda faqat «9-A» sinf o‘quvchilarini ko‘rsatish uchun nima qilinadi?", "«Sinf» ustuni filtrida faqat «9-A» belgilanadi", ["qolgan qatorlar o‘chiriladi",
                                                                                                                                    "saralash qilinadi", "shartli formatlash qo‘yiladi"],
                "Filtr — tanlash.", "easy"),
             SQ("Rang shkalasi (цветовая шкала) qaysi vositaga tegishli?", "shartli formatlash", ["filtr", "saralash", "diagramma"], "Color scales.", "medium")])

t12 = tur("Jadvalda sonlarni qayta ishlash", "hisob", [
    T("Amaliy jadvallar",
      "Amaliy masalalar: chegirma, soliq, oylik, ball, o‘rtacha. Foiz: B2 * 13% yoki B2 * 0,13; chegirmadan keyingi narx B2 − B2 * 10% = B2 * 0,9. "
      "Bir nechta ustundan natija: =СРЗНАЧ(B2:D2), =ОКРУГЛ(…;0). Shartli narx — ichma-ich ЕСЛИ. Testda tez yo‘l: formulani so‘z bilan ayting "
      "(«150 ming gacha 10% chegirma»), keyin hisoblang."),
    Q("Narx 200 000, chegirma 20%. To‘lanadigan summa?", ["160000", "180000", "40000", "196000"], 0, "To‘g‘ri: 200 000 · 0,8."),
], [M("Foiz", ["Foiz → kasr (13% = 0,13).", "Chegirma: summa · (1 − p).", "Soliq: summa · p."])],
    [XQ("=B2-10%*B2", {"B2": 120000}, "easy"), XQ("=B3*$B$1", {"B1": 0.13, "B3": 5000000}, "easy"),
     XQ("=ОКРУГЛ(СРЗНАЧ(B2:D2);0)", {"B2": 95, "C2": 88, "D2": 91}, "medium"), XQ("=ЕСЛИ(СРЗНАЧ(B2:D2)>=90;\"a’lo\";\"yaxshi\")", {"B2": 95, "C2": 88, "D2": 85}, "medium", wrong=["a’lo", "90", "ИСТИНА"]),
     XQ("=СУММ(B2:B4)*(1-C1)", {"B2": 30000, "B3": 45000, "B4": 25000, "C1": 0.15}, "medium"), XQ("=B2*C2+B3*C3", {"B2": 12000, "C2": 3, "B3": 8500, "C3": 2}, "easy"),
     XQ("=ЕСЛИ(B2>=1000000;B2*5%;0)", {"B2": 1200000}, "easy"), XQ("=ЦЕЛОЕ(B2/C2)", {"B2": 100000, "C2": 7500}, "medium"),
     XQ("=ЕСЛИ(B2<=150000;B2-10%*B2;ЕСЛИ(B2<=200000;B2-20%*B2;B2-30%*B2))", {"B2": 150000}, "medium"),
     XQ("=(B2-C2)/C2*100", {"B2": 54000, "C2": 45000}, "medium"),
     XQ("=ОКРУГЛ(B2*112%;-2)", {"B2": 23450}, "hard")])

ATT = {
    # 81 (Attestatsiya 2022-03)
    "6.2.1.01": A("Attestatsiya, 2022-mart", 0, O("MS Excel elektron jadvalida B2:C5 ifoda nechta katakni belgilaydi?", 8, ["2 ustun (B, C) × 4 qator (2–5).", "8 katak."], "easy")),
    "6.2.1.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Katakdagi 0,35 qiymati 35% ko‘rinishida chiqishi uchun qaysi format tanlanadi?", "«Процентный»", ["«Денежный»", "«Дробный»", "«Текстовый»"],
                                                         "Foiz formati ×100 qilib % qo‘shadi.", "easy")),
    # 19125 (Attestatsiya 2022)
    "6.2.1.03": A("Attestatsiya, 2022", 0, SQ("MS Excel. A1 katakda A (tomon), B1 katakda B (balandlik) natural sonlar. Parallelogramm yuzini to‘g‘ri hisoblaydigan formula?", "=A1*B1",
                                              ["=A1+B1", "=(A1+B1)*2", "=A1*B1/2"], "S = a · h.", "easy")),
    # 597 (Attestatsiya 2022)
    "6.2.1.04": A("Attestatsiya, 2022", 0, COPYF("=B$6", "E14", "H28", "medium")),
    # 18347 (Attestatsiya 2026-04)
    "6.2.1.05": A("Attestatsiya, 2026-aprel", 0, COPYQ("=SUM($A$1:$B$1)+$A$2*C2", "E5", "D4", {"A1": 6, "B1": 0, "C1": 12, "A2": -2, "B2": 7, "C2": 5}, "hard")),
    # 19244 (Attestatsiya 2022)
    "6.2.1.13": A("Attestatsiya, 2022", 0, O("A1 = 1 kiritilib, A ustuni bo‘ylab qadam 3 bilan arifmetik progressiya to‘ldirildi. 100 soni qaysi katakda (masalan, A10)?", "A34",
                                             ["n-katak: 1 + (n − 1) · 3 = 100.", "n = 34 — A34."], "medium", hint="Katak manzilini kiriting")),
    # 18870 (Attestatsiya 2022)
    "6.2.1.06": A("Attestatsiya, 2022", 0, O("MS Excel dasturida =МАКС(19;20;23) natijasi?", 23, ["Eng katta qiymat — 23."], "easy")),
    "6.2.1.07": A("Attestatsiyaga o‘xshash savol", 0, XQ("=ЕСЛИ(B2<=150000;B2-10%*B2;ЕСЛИ(B2<=200000;B2-20%*B2;B2-30%*B2))", {"B2": 190000}, "medium",
                                                          ask="MS Excel. «Korzinka» chegirmasi: C2 = =ЕСЛИ(B2<=150000;B2-10%*B2;ЕСЛИ(B2<=200000;B2-20%*B2;B2-30%*B2)). Xarid B2 = 190000. C2 = ?")),
    "6.2.1.08": A("Attestatsiyaga o‘xshash savol", 0, XQ("=СЧЁТЕСЛИ(A1:A6;\">0\")", {"A1": -2, "A2": 2, "A3": 1, "A4": 3, "A5": -4, "A6": 6}, "easy")),
    # 159 (Attestatsiya 2022)
    "6.2.1.09": A("Attestatsiya, 2022", 0, XQ("=КОРЕНЬ(B2)+СУММ(B2:B3)-ABS(B1)", {"A1": -2, "B1": -1, "B2": 9, "B3": -4}, "easy",
                                              ask="MS Excel. A1 = −2, B1 = −1, B2 = 9, B3 = −4. D1 dagi =КОРЕНЬ(B2)+СУММ(B2:B3)-ABS(B1) formulasi natijasi?")),
    # 637 (Attestatsiya 2022)
    "6.2.1.14": A("Attestatsiya, 2022", 0, XQ("=СЦЕПИТЬ(ПСТР(\"olimpiada\";5;3);\"n\";ПРАВСИМВ(\"kino\";3))", {}, "medium", wrong=["piakino", "limpnino", "pianin"],
                                              ask="Exceldagi =СЦЕПИТЬ(ПСТР(\"olimpiada\";5;3);\"n\";ПРАВСИМВ(\"kino\";3)) formulasi qiymatini toping.")),
    # 23764 / 19538 (Attestatsiya 2026-10)
    "6.2.1.10": A("Attestatsiya, 2026-oktabr", 0, SQ("A1 = −4, A2 = −1, B1 = 8, B2 = 5 bo‘lsin. Natijasi 9 ga teng bo‘ladigan formulani aniqlang.", "=МАКС(ABS(A1)+B2;A2+B1)",
                                                     ["=СТЕПЕНЬ(B2;A1+1)", "=МИН(-A1-B2;A2-B1)", "=СЧЁТЕСЛИ(A1:B2;\"<7\")"],
                                                     "МАКС(9; 7) = 9; СТЕПЕНЬ(5; −3) = 0,008; МИН(−1; −9) = −9; СЧЁТЕСЛИ = 3.", "medium")),
    "6.2.1.11": A("Attestatsiyaga o‘xshash savol", 0, SQ("Jadvalda faqat «Toshkent» shahridagi xaridorlar qatorlarini vaqtincha ko‘rsatish uchun nima qilinadi?", "Фильтр (filtr) qo‘llanadi",
                                                         ["Сортировка qilinadi", "boshqa qatorlar o‘chiriladi", "shartli formatlash qo‘yiladi"], "Filtr — yashiradi, o‘chirmaydi.", "easy")),
    "6.2.1.12": A("Attestatsiyaga o‘xshash savol", 0, XQ("=B3*$B$1", {"B1": 0.13, "B3": 3200000}, "easy",
                                                          ask="MS Excel. Soliq stavkasi B1 = 13% (0,13). B3 = 3200000 (oylik). C3 = =B3*$B$1. Soliq summasi?")),
}

if __name__ == "__main__":
    order = ["01", "02", "03", "04", "05", "13", "06", "07", "08", "09", "14", "10", "11", "12"]
    types = {"01": t01, "02": t02, "03": t03, "04": t04, "05": t05, "13": t13, "06": t06, "07": t07, "08": t08, "09": t09, "14": t14, "10": t10, "11": t11, "12": t12}
    yoz("6.2.1", [(f"6.2.1.{k}", [types[k]]) for k in order], ATT)

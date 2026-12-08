"""5.3.1c «Python: satrlar, ro'yxatlar, to'plamlar» dars oqimi: app/content/oqim/5.3.1c.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 31 ta — satr kesmalari 12, ro'yxat 13, to'plam 3). Natijalar
Python'da bajarib olinadi; set chiqishi tartibi Python'ning o'zida tekshiriladi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_3_1c.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, PY, Q, SQ, T, TB, code_q, tur, yoz  # noqa: E402

t01 = tur("Satrlar: indeks, kesma, metodlar", "hisob", [
    T("s[a:b:k]",
      "Satr indekslari 0 dan; manfiy indeks oxiridan (−1 — oxirgi). Kesma s[a:b] — a dan b − 1 gacha; s[a:] — a dan oxirigacha; s[::k] — k qadam; "
      "s[::-1] — teskari. len(s) — uzunlik. Metodlar: upper, lower, capitalize (birinchi harf katta), title (har so‘z), replace(a, b), find(x) "
      "(birinchi o‘rni yoki −1), count(x), split() — so‘zlarga, ' '.join(…). Satr o‘zgarmas: metod yangi satr qaytaradi. Testda tez yo‘l: "
      "indekslarni harflar ostiga yozib oling."),
    TB("'Telegram' indekslari", ["T", "e", "l", "e", "g", "r", "a", "m"], [["0", "1", "2", "3", "4", "5", "6", "7"], ["−8", "−7", "−6", "−5", "−4", "−3", "−2", "−1"]]),
    Q("a = 'biznes'; a[-4] = ?", ["z", "n", "i", "e"], 0, "To‘g‘ri: oxiridan 4-harf — z."),
], [M("Indekslar jadvali", ["Harflar ostiga musbat va manfiy indekslarni yozing.", "Kesma: boshlanish kiradi, oxiri kirmaydi.", "Qadam manfiy bo‘lsa — o‘ngdan chapga."])],
    [PY("a = 'tkinter'\nprint(a[3:])", wrong=["tki", "inter", "kinter"], d="easy"), PY("a = 'binafsha'\nprint(a[2::2])", d="medium"), PY("a = 'Telegram'\nprint(a[::-4])", d="medium"),
     PY("a = 'biznes'\nprint(a[-4])", d="easy"), PY("a = ' informatika'\nprint(len(a))", d="easy"),
     PY("s = 'aliyev'\nb = 'vali'\ns1 = s[3:7]\ns2 = s[0:3]\nb = b + s1\nprint(b + ' ' + s2)", wrong=["aliyev vali", "vali ali", "valiyev aliyev"], d="medium"),
     PY("logos = ['hp', 'acer', 'lenovo', 'dell']\nfor logo in logos:\n    print(logo.capitalize(), end=' ')", wrong=["HP ACER LENOVO DELL", "hp acer lenovo dell", "Hp acer lenovo dell"], d="easy"),
     PY("s = 'attestatsiya'\nprint(s.count('t'))", d="easy"), PY("s = 'informatika'\nprint(s.find('ma'))", d="medium"),
     PY("s = 'raqamli muallim'\nprint(s.title())", wrong=["RAQAMLI MUALLIM", "Raqamli muallim", "raqamli Muallim"], d="easy"),
     PY("s = 'python'\nprint(s[1:5:2] + s[-1])", d="hard")])

t02 = tur("Ro‘yxatlar", "hisob", [
    T("Ro‘yxat o‘zgaruvchan",
      "Ro‘yxat [ ] ichida, elementlar har xil turda bo‘lishi mumkin; indeks va kesma satrdagidek. Ro‘yxat o‘zgaruvchan: a[i] = x, a[i:j] = [...] "
      "(uzunlik o‘zgarishi mumkin), a[::-2] = [...] (elementlar soni teng bo‘lishi shart). Metodlar: append(x) — oxiriga, insert(i, x), pop(i) — "
      "indeks bo‘yicha o‘chiradi va qaytaradi (indekssiz — oxirgisini), remove(x) — qiymat bo‘yicha, del a[i], sort(), reverse(), index(x), count(x). "
      "b = a — bitta ro‘yxatga ikki nom; nusxa — a[:] yoki a.copy()."),
    Q("a = [1, 2, 3, 4, 5, 6]; a[2:5] = [8, 9, 10]. a = ?", ["[1, 2, 8, 9, 10, 6]", "[1, 2, 8, 9, 10]", "[8, 9, 10, 4, 5, 6]", "[1, 2, 3, 8, 9, 10]"], 0,
      "To‘g‘ri: 2, 3, 4-indekslar almashtirildi."),
], [M("Ro‘yxat amallari", ["Kesmaga qiymat berishda chegaralarni aniq toping.", "Metod ro‘yxatni o‘zgartiradimi yoki yangisini qaytaradimi — farqlang.", "Natijani element-element yozing."])],
    [PY("a = [1, 2, 3, 4, 5, 6]\na[3:5] = [7, 8, 9]\nprint(a)", wrong=["[1, 2, 3, 7, 8, 9]", "[1, 2, 7, 8, 9, 6]", "[1, 2, 3, 7, 8, 9, 5, 6]"], d="medium"),
     PY("logo = ['Hp', 'Acer', 'Lenovo', 'Dell', 'Samsung', 'LG']\nprint(logo[0:2])", wrong=["['Hp', 'Acer', 'Lenovo']", "['Acer', 'Lenovo']", "['Hp']"], d="easy"),
     PY("n = [0, 1, 2, 3]\nfor i in n:\n    if i < 4:\n        n.append(i + 3)\nprint(n)", wrong=["[0, 1, 2, 3, 3, 4, 5, 6]", "[0, 1, 2, 3]", "[3, 4, 5, 6]"], d="hard"),
     PY("for i in [1, 2, 3, 4][::-1]:\n    print(i, end='-')", wrong=["1-2-3-4-", "4-3-2-1", "4321"], d="easy"),
     PY("for i in [25, 30][::-2]:\n    print(i)", d="medium"),
     PY("a = [5, 3, 8]\na.append(1)\na.insert(0, 9)\nprint(a)", wrong=["[5, 3, 8, 1, 9]", "[9, 5, 3, 8]", "[1, 9, 5, 3, 8]"], d="easy"),
     PY("a = [10, 20, 30, 40]\nx = a.pop(1)\nprint(x + a[1])", d="medium"),
     PY("a = [3, 1, 3, 2, 3]\na.remove(3)\nprint(a)", wrong=["[1, 2]", "[3, 1, 3, 2]", "[1, 3, 2, 3, 3]"], d="medium"),
     PY("a = [4, 1, 3]\nb = a\nb.sort()\nprint(a)", wrong=["[4, 1, 3]", "[3, 1, 4]", "None"], d="hard"),
     code_q(SQ("pop() ro‘yxatdan elementni qanday o‘chiradi?", "indeks bo‘yicha (indekssiz — oxirgisini)", ["qiymat bo‘yicha", "faqat birinchisini", "hammasini"], "remove — qiymat, pop — indeks.", "easy"),
            "a = [10, 20, 30]\na.pop(0)"),
     PY("a = [1, 2, 3]\nprint(a * 2)", wrong=["[2, 4, 6]", "[1, 2, 3, 2]", "12"], d="easy")])

t03 = tur("Ro‘yxat bilan ishlash: funksiyalar va generatorlar", "hisob", [
    T("Ichki funksiyalar",
      "len, sum, min, max, sorted (yangi tartiblangan ro‘yxat), reversed, enumerate (indeks, qiymat), zip. Ro‘yxat generatori: [x * x for x in "
      "range(5)], shart bilan: [x for x in a if x % 2 == 0]. map(int, input().split()) — sonlar qatori. math moduli: floor — pastga yaxlitlash "
      "(eng yaqin kichik butun), ceil — yuqoriga, sqrt. Testda tez yo‘l: generatorni oddiy for ga aylantirib o‘qing."),
    Q("sum([x for x in range(5) if x % 2 == 0]) = ?", ["6", "10", "4", "9"], 0, "To‘g‘ri: 0 + 2 + 4."),
], [M("Generatorni ochish", ["[ifoda for x in to‘plam if shart] — shartga mos x lar uchun ifoda.", "Natija ro‘yxatini yozing.", "Ustidan funksiyani qo‘llang."])],
    [PY("print(sum([x * x for x in range(1, 5)]))", d="easy"), PY("a = [7, 2, 9, 4]\nprint(max(a) - min(a))", d="easy"),
     PY("a = [3, 8, 1, 6]\nprint(sorted(a)[1])", d="medium"), PY("print([x for x in range(10) if x % 3 == 0])", wrong=["[3, 6, 9]", "[0, 3, 6]", "[1, 4, 7]"], d="easy"),
     PY("import math\nprint(math.floor(-2.5) + math.ceil(2.1))", d="hard"), PY("a = [1, 2, 3]\nb = [4, 5, 6]\nprint(sum(x * y for x, y in zip(a, b)))", d="medium"),
     PY("s = 0\nfor i, x in enumerate([5, 6, 7]):\n    s += i * x\nprint(s)", d="medium"),
     PY("a = list(map(int, '3 1 4 1 5'.split()))\nprint(sum(a) // len(a))", d="medium"),
     code_q(SQ("Eng yaqin kichik butun songacha yaxlitlovchi funksiya qaysi?", "math.floor(x)", ["math.ceil(x)", "math.degrees(x)", "math.radians(x)"], "floor — «pol», pastga.", "easy"),
            "import math"),
     PY("a = [5, 2, 8]\nb = sorted(a, reverse=True)\nprint(b[0] * a[0])", d="medium"),
     code_q(SQ("Ro‘yxat qaysi qavs ichida yoziladi (quyidagilardan qaysi biri)?", "kvadrat qavs [ ]", ["oddiy qavs ( )", "figurali qavs { }", "burchak qavs < >"], "( ) — kortej, { } — to‘plam/lug‘at.", "easy"),
            "a = [1, 2, 3]")])

t04 = tur("Kortej, to‘plam va lug‘at", "hisob", [
    T("( ), { }, {k: v}",
      "Kortej (tuple) — ( ) ichida, o‘zgarmas. To‘plam (set) — { } ichida, takrorsiz va tartibsiz: add, update (bir nechta), remove, pop "
      "(ixtiyoriy elementni oladi — kichik butun sonlarda odatda eng kichigi), union (|), intersection (&), difference (−), issubset, issuperset "
      "(y ning hammasi x da bo‘lsa x.issuperset(y) — True). Lug‘at (dict) — {kalit: qiymat}: d[k], d.get(k, 0), keys, values, items. len — "
      "elementlar soni. Testda tez yo‘l: to‘plamda takrorlarni o‘chirib sanang."),
    Q("len({1, 2, 2, 3, 3, 3}) = ?", ["3", "6", "4", "1"], 0, "To‘g‘ri: takrorlar olib tashlanadi."),
], [M("Tur bo‘yicha", ["Qavs turiga qarab tuzilmani aniqlang.", "To‘plamda takror yo‘q; lug‘atda kalit takrorlansa oxirgisi qoladi.", "Metod natijasini yozing."])],
    [PY("a = {1, 2, 3, 5, 6, 9}\na.update([10, 11, 12])\nprint(len(a))", d="easy"),
     PY("a = {1, 2, 3, 5, 6, 9}\nb = {10, 11, 12, 13, 14}\nc = a.union(b)\nprint(len(c))", d="easy"),
     PY("a = {1, 2, 3, 4}\nb = {3, 4, 5}\nprint(sorted(a & b))", wrong=["[1, 2, 3, 4, 5]", "[1, 2]", "[5]"], d="easy"),
     PY("a = {1, 2, 3, 4}\nb = {3, 4, 5}\nprint(sorted(a - b))", wrong=["[5]", "[3, 4]", "[1, 2, 5]"], d="medium"),
     PY("d = {'a': 1, 'b': 2, 'a': 3}\nprint(d['a'] + len(d))", d="hard"),
     PY("d = {'olma': 5, 'nok': 3}\nprint(d.get('anor', 0) + d['nok'])", d="medium"),
     PY("t = (1, 2, 3)\nprint(t[1] * len(t))", d="easy"),
     PY("x = {1, 2, 3, 4}\ny = {2, 3}\nprint(x.issuperset(y))", wrong=["False", "{2, 3}", "None"], d="medium"),
     code_q(SQ("Dastur qanday xato beradi?", "TypeError (kortej o‘zgarmas)", ["NameError", "IndexError", "xato bermaydi"], "Kortej elementini o‘zgartirib bo‘lmaydi.", "medium"),
            "t = (1, 2, 3)\nt[0] = 10"),
     PY("s = 'mississippi'\nprint(len(set(s)))", d="easy"),
     PY("d = {}\nfor ch in 'banana':\n    d[ch] = d.get(ch, 0) + 1\nprint(d['a'] * 10 + d['n'])", d="medium")])

t05 = tur("Massivda qidiruv va saralash", "hisob", [
    T("Qidirish va tartiblash",
      "Chiziqli qidiruv: for i in range(len(a)): if a[i] == x — indeks; topilmasa −1 (yoki a.index(x) — xato beradi). Eng katta/kichik — "
      "boshlang‘ich m = a[0], sikl bilan solishtirish. Pufakcha saralash — qo‘shni elementlarni almashtirib, har o‘tishda eng kattasi oxiriga "
      "«suzib» chiqadi; tanlash saralashi — eng kichigini topib boshiga qo‘yadi. Python: a.sort() — joyida, sorted(a) — yangi ro‘yxat; key va "
      "reverse parametrlari. Testda tez yo‘l: bir o‘tishdan keyingi holatni yozing."),
    Q("[5, 1, 4, 2] pufakcha saralashning birinchi o‘tishidan keyin?", ["[1, 4, 2, 5]", "[1, 2, 4, 5]", "[1, 5, 4, 2]", "[5, 4, 2, 1]"], 0, "To‘g‘ri: 5 oxiriga suzadi."),
], [M("Kuzatish", ["Sikl ichidagi taqqoslashni har juftlikda bajaring.", "Almashtirishdan keyingi ro‘yxatni yozing.", "Kerakli o‘tishda to‘xtang."])],
    [PY("a = [5, 1, 4, 2]\nfor j in range(len(a) - 1):\n    if a[j] > a[j + 1]:\n        a[j], a[j + 1] = a[j + 1], a[j]\nprint(a)", wrong=["[1, 2, 4, 5]", "[1, 5, 4, 2]", "[5, 4, 2, 1]"], d="medium"),
     PY("a = [7, 3, 9, 3, 5]\nk = -1\nfor i in range(len(a)):\n    if a[i] == 3:\n        k = i\nprint(k)", d="medium"),
     PY("a = [7, 3, 9, 3, 5]\nprint(a.index(3))", d="easy"),
     PY("a = [4, 8, 1, 9, 2]\nm = 0\nfor i in range(1, len(a)):\n    if a[i] > a[m]:\n        m = i\nprint(m)", d="medium"),
     PY("a = ['olma', 'anor', 'nok']\na.sort()\nprint(a[0])", wrong=["olma", "nok", "['anor']"], d="easy"),
     PY("a = ['kitob', 'ot', 'daftar']\nprint(sorted(a, key=len)[0])", wrong=["kitob", "daftar", "2"], d="medium"),
     PY("a = [3, 1, 2]\nb = sorted(a)\nprint(a[0] + b[0])", d="easy"),
     PY("a = [9, 4, 1, 7]\nfor i in range(len(a)):\n    m = i\n    for j in range(i + 1, len(a)):\n        if a[j] < a[m]:\n            m = j\n    a[i], a[m] = a[m], a[i]\n    if i == 0:\n        print(a)",
        wrong=["[1, 4, 7, 9]", "[9, 4, 7, 1]", "[4, 9, 7, 1]"], d="hard"),
     PY("a = [2, 5, 8, 11, 14, 17]\nlo, hi, k = 0, len(a) - 1, 0\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    k += 1\n    if a[mid] == 14:\n        break\n    if a[mid] < 14:\n        lo = mid + 1\n    else:\n        hi = mid - 1\nprint(k)",
        d="hard"),
     PY("a = [5, 2, 9]\na.sort(reverse=True)\nprint(a)", wrong=["[2, 5, 9]", "[9, 2, 5]", "None"], d="easy"),
     PY("a = [3, 6, 2, 8, 6]\nprint(a.count(6) + a.index(8))", d="medium")])

ATT = {
    # 18302 (Attestatsiya 2026)
    "5.3.1c.01": A("Attestatsiya, 2026", 0, PY("salary = '1'\nsalary = salary + '0'\noutcomes = salary + str(50)\noutcomes = int(outcomes) - int(outcomes) / 100 * 10\nprint(float(outcomes), '$')",
                                               wrong=["450.0 $", "405.0 $", "945 $"], d="hard")),
    # 18273 (Attestatsiya 2022-10)
    "5.3.1c.02": A("Attestatsiya, 2022-oktabr", 0, PY("a = [1, 2, 3, 4, 5, 6, 7]\na[::-2] = [10, 20, 30, 40]\nprint(a)",
                                                      wrong=["[10, 2, 20, 4, 30, 6, 40]", "[1, 40, 3, 30, 5, 20, 7]", "[10, 20, 30, 40, 5, 6, 7]"], d="hard")),
    # 618 (Attestatsiya 2022)
    "5.3.1c.03": A("Attestatsiya, 2022", 0, SQ("Ma’lumotlar to‘plami quyidagi qavslardan qaysi biri ichida joylashsa ro‘yxat deyiladi?", "kvadrat qavs [ ] ichida",
                                               ["oddiy qavs ( ) ichida", "figurali qavs { } ichida", "burchak qavs < > ichida"], "list — [ ], tuple — ( ), set/dict — { }.", "easy")),
    # 18260 (Attestatsiya 2022-10)
    "5.3.1c.04": A("Attestatsiya, 2022-oktabr", 0, PY("a = {1, 2, 3, 5, 6, 9}\na.update([10, 11, 12])\nprint(a)",
                                                      wrong=["{1, 2, 3, 5, 6, 9}", "{10, 11, 12}", "{1, 2, 3, 5, 6, 9, [10, 11, 12]}"], d="easy")),
    "5.3.1c.05": A("Attestatsiyaga o‘xshash savol", 0, PY("a = [6, 2, 9, 1]\nfor j in range(len(a) - 1):\n    if a[j] > a[j + 1]:\n        a[j], a[j + 1] = a[j + 1], a[j]\nprint(a)",
                                                          wrong=["[1, 2, 6, 9]", "[2, 6, 1, 9, 9]", "[9, 6, 2, 1]"], d="medium")),
}

if __name__ == "__main__":
    yoz("5.3.1c", [(f"5.3.1c.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05], 1)], ATT)

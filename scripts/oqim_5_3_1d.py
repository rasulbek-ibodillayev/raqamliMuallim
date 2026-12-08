"""5.3.1d «Python: funksiyalar, rekursiya, modullar, fayllar» dars oqimi: app/content/oqim/5.3.1d.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 15 ta — funksiya natijasi 6, rekursiya 2, modullar 6). Natijalar
Python'da bajarib olinadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_3_1d.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, PY, Q, SQ, T, TB, code_q, run_py, tur, yoz  # noqa: E402

t01 = tur("Funksiyalar: def, return, lambda", "hisob", [
    T("Funksiya — nomlangan qism dastur",
      "def nom(parametrlar): … return qiymat — funksiya e’lon qilinadi; chaqirilganda tana bajariladi, return natijani qaytaradi (return siz — "
      "None). Standart qiymatli parametr: def f(a, b=5). lambda — bir qatorli funksiya: f = lambda p: p * 3. Funksiyalar zanjiri: x = d(x) — "
      "natija keyingisiga kiradi. Testda tez yo‘l: har chaqiruvni alohida hisoblab, natijani yozib boring."),
    Q("def r(q): return q * 2. x = 5; x = r(r(x)). x = ?", ["20", "10", "25", "15"], 0, "To‘g‘ri: 5 → 10 → 20."),
], [M("Chaqiruvlarni yoyish", ["Funksiya nima qaytarishini aniqlang.", "Chaqiruvlarni ichkaridan tashqariga (yoki ketma-ket) hisoblang.", "return siz funksiya — None."])],
    [PY("def r(q):\n    return q * 2\n\ndef s(q):\n    return q * 3\n\nx = 7\nx = r(x)\nx = s(x)\nx = r(x)\nprint(x)", d="easy"),
     PY("d = lambda p: p * 3\nt = lambda p: p * 5\nx = 2\nx = d(x)\nx = t(x)\nx = d(x)\nprint(x)", d="easy"),
     PY("def f(a, b=5):\n    return a * 10 + b\n\nprint(f(3) + f(1, 2))", d="medium"),
     PY("def mono(arr):\n    a = b = True\n    for i in range(1, len(arr)):\n        if arr[i] > arr[i - 1]:\n            b = False\n        elif arr[i] < arr[i - 1]:\n            a = False\n    return a or b\n\n"
        "print([mono([5, 5, 6]), mono([9, 4, 4]), mono([2, 7, 1])].count(True))", d="hard"),
     PY("def g(x):\n    print(x * 2)\n\nprint(g(4))", wrong=["8", "4\nNone", "None"], d="hard"),
     PY("def kv(n):\n    return [i * i for i in range(1, n + 1)]\n\nprint(sum(kv(4)))", d="medium"),
     PY("def f(x):\n    if x > 0:\n        return 'musbat'\n    return 'musbat emas'\n\nprint(f(0))", wrong=["musbat", "None", "0"], d="easy"),
     PY("def swap(a, b):\n    return b, a\n\nx, y = swap(3, 8)\nprint(x - y)", d="medium"),
     PY("h = lambda a, b: a if a > b else b\nprint(h(4, 9) + h(7, 2))", d="medium"),
     code_q(SQ("Python da def kalit so‘zi nima qiladi?", "funksiyani e’lon qiladi", ["o‘zgaruvchini o‘chiradi", "siklni boshlaydi", "modul yuklaydi"], "define — aniqlash.", "easy"), "def salom():\n    print('Salom')"),
     PY("def f(n):\n    s = 0\n    while n:\n        s += n % 10\n        n //= 10\n    return s\n\nprint(f(f(9876)))", d="hard")])

t02 = tur("Lokal va global o‘zgaruvchilar", "hisob", [
    T("Ko‘rinish sohasi",
      "Funksiya ichida qiymat berilgan o‘zgaruvchi — lokal: faqat shu funksiyada mavjud, tashqaridagi bir xil nomli o‘zgaruvchiga ta’sir qilmaydi. "
      "Tashqaridagi (global) o‘zgaruvchini funksiya ichida faqat o‘qish mumkin; o‘zgartirish uchun global x deb e’lon qilish kerak. Ro‘yxat "
      "kabi o‘zgaruvchan obyektlar funksiyaga uzatilsa, ular ichidan o‘zgartiriladi (append). Testda tez yo‘l: funksiya ichida «x =» bor-yo‘qligiga qarang."),
    Q("x = 5; def f(): x = 10. f() dan keyin print(x)?", ["5", "10", "None", "xato"], 0, "To‘g‘ri: ichidagi x — lokal."),
], [M("Soha", ["Funksiya ichida «nom =» bo‘lsa — lokal (global e’lon qilinmagan bo‘lsa).", "global bilan — tashqi o‘zgaradi.", "Ro‘yxat ichidan o‘zgartirilsa — tashqarida ham o‘zgaradi."])],
    [PY("x = 5\ndef f():\n    x = 10\nf()\nprint(x)", d="easy"), PY("x = 5\ndef f():\n    global x\n    x = 10\nf()\nprint(x)", d="easy"),
     PY("c = 0\ndef inc():\n    global c\n    c += 2\nfor _ in range(3):\n    inc()\nprint(c)", d="medium"),
     PY("a = [1, 2]\ndef add(l):\n    l.append(3)\nadd(a)\nprint(len(a))", d="medium"),
     PY("x = 3\ndef f(x):\n    x = x * 2\n    return x\ny = f(x)\nprint(x + y)", d="medium"),
     PY("n = 10\ndef g():\n    return n * 2\nn = 20\nprint(g())", d="hard"),
     code_q(SQ("Dastur qanday xato beradi?", "UnboundLocalError (lokal x qiymat berilmasdan ishlatilgan)", ["NameError", "xato yo‘q, 6 chiqadi", "SyntaxError"],
               "x += 1 — funksiyada x ni lokal qiladi, lekin u hali yo‘q.", "hard"), "x = 5\ndef f():\n    x += 1\n    return x\nprint(f())"),
     PY("def f():\n    y = 7\n    return y\nf()\nprint('y' in globals())", wrong=["True", "7", "None"], d="medium"),
     PY("s = 'a'\ndef f(s):\n    s += 'b'\n    return s\nprint(f(s) + s)", wrong=["ab", "abab", "aab b"], d="medium"),
     SQ("Funksiya ichida tashqi o‘zgaruvchini o‘zgartirish uchun qaysi kalit so‘z?", "global", ["local", "extern", "public"], "global x.", "easy"),
     PY("t = 0\ndef f(k):\n    global t\n    t += k\n    return t\nprint(f(2) + f(3))", d="hard")])

t03 = tur("Rekursiya", "hisob", [
    T("O‘zini chaqiruvchi funksiya",
      "Rekursiv funksiya o‘zini chaqiradi; albatta to‘xtash sharti (bazaviy holat) bo‘lishi kerak, aks holda chuqurlik cheklovidan xato. Misollar: "
      "faktorial f(n) = n · f(n − 1), f(0) = 1; Fibonachchi f(n) = f(n − 1) + f(n − 2). Hisoblash: kichik n dan boshlab jadval tuzing (pastdan "
      "yuqoriga) — f(1), f(2), … f(n). Testda tez yo‘l: chaqiruvlar daraxtini emas, jadvalni yozing."),
    TB("f(n) = 3·f(n−1) − f(n−2), f(n ≤ 2) = 1", ["n", "1", "2", "3", "4", "5", "6"], [["f(n)", "1", "1", "2", "5", "13", "34"]]),
    Q("def f(n): return 1 if n == 0 else n * f(n - 1). f(4) = ?", ["24", "10", "4", "16"], 0, "To‘g‘ri: 4! = 24."),
], [M("Jadval", ["Bazaviy qiymatlarni yozing.", "Formulani n = baza + 1, … bo‘yicha ketma-ket qo‘llang.", "Kerakli n gacha to‘ldiring."])],
    [PY("def f(n):\n    if n <= 2:\n        return 1\n    return 3 * f(n - 1) - f(n - 2)\nprint(f(8))", d="medium"),
     PY("def f(n):\n    return 1 if n == 0 else n * f(n - 1)\nprint(f(5))", d="easy"),
     PY("def fib(n):\n    return n if n < 2 else fib(n - 1) + fib(n - 2)\nprint(fib(10))", d="medium"),
     PY("def s(n):\n    return 0 if n == 0 else n % 10 + s(n // 10)\nprint(s(4096))", d="medium"),
     PY("def p(a, n):\n    return 1 if n == 0 else a * p(a, n - 1)\nprint(p(3, 4))", d="easy"),
     PY("def g(n):\n    if n < 1:\n        return\n    print(n, end='')\n    g(n - 2)\ng(7)", d="medium"),
     PY("def g(n):\n    if n < 1:\n        return\n    g(n - 2)\n    print(n, end='')\ng(7)", d="hard"),
     PY("def e(a, b):\n    return a if b == 0 else e(b, a % b)\nprint(e(84, 36))", d="medium"),
     PY("cnt = 0\ndef f(n):\n    global cnt\n    cnt += 1\n    if n > 1:\n        f(n - 1)\n        f(n - 1)\nf(4)\nprint(cnt)", d="hard"),
     SQ("Rekursiv funksiyada to‘xtash sharti bo‘lmasa nima bo‘ladi?", "RecursionError (rekursiya chuqurligi oshib ketadi)", ["dastur 0 qaytaradi", "funksiya bir marta bajariladi", "None qaytadi"],
        "Cheksiz chaqiruv.", "easy"),
     PY("def f(n):\n    return n if n <= 1 else f(n // 2) + f(n - 1)\nprint(f(6))", d="hard")])

t04 = tur("Rekursiv funksiya qiymati (jadval usuli)", "hisob", [
    T("Pastdan yuqoriga",
      "f(n) bir necha oldingi qiymatlarga bog‘liq bo‘lsa (f(n − 2), f(n − 3)), har birini qayta-qayta hisoblamang: bazaviy qiymatlardan boshlab jadval "
      "tuzing. Masalan, f(n) = 3·f(n − 2) − f(n − 3), f(n ≤ 3) = 2: f(4) = 3·2 − 2 = 4, f(5) = 3·2 − 2 = 4, f(6) = 3·4 − 2 = 10 … Shartli formulalarda "
      "(n juft/toq) har qatorda qaysi tarmoq ishlashini belgilang."),
    Q("f(n ≤ 1) = 1, f(n) = f(n − 1) + 2. f(5) = ?", ["9", "11", "7", "10"], 0, "To‘g‘ri: 1, 3, 5, 7, 9."),
], [M("Jadval", ["Bazaviy n larni yozing.", "Har n uchun formulani qo‘llang (kerakli oldingi qiymatlar jadvalda).", "So‘ralgan n gacha."])],
    [PY("def f(n):\n    if n <= 3:\n        return 2\n    return 3 * f(n - 2) - f(n - 3)\nprint(f(9))", d="hard"),
     PY("def f(n):\n    if n <= 1:\n        return 1\n    return f(n - 1) + 2\nprint(f(5))", d="easy"),
     PY("def f(n):\n    if n < 3:\n        return n\n    return f(n - 1) * f(n - 2)\nprint(f(6))", d="medium"),
     PY("def f(n):\n    if n == 1:\n        return 1\n    if n % 2 == 0:\n        return f(n // 2) + 1\n    return f(n - 1) * 2\nprint(f(13))", d="hard"),
     PY("def f(n):\n    if n <= 2:\n        return n\n    return f(n - 1) + f(n - 2) + f(n - 3) if n > 3 else 3\nprint(f(7))", d="hard"),
     PY("def F(n):\n    return 1 if n == 1 else F(n - 1) + n * n\nprint(F(5))", d="medium"),
     PY("def F(n):\n    if n > 10:\n        return n - 10\n    return F(n + 3) + F(n + 5)\nprint(F(8))", d="hard"),
     PY("def F(n):\n    return 3 if n <= 2 else F(n - 1) + 2 * F(n - 2)\nprint(F(6))", d="medium"),
     PY("def G(n):\n    return 0 if n == 0 else G(n // 3) * 10 + n % 3\nprint(G(25))", d="hard"),
     PY("def F(n):\n    return n if n < 10 else F(n // 10) + n % 10\nprint(F(98765))", d="medium"),
     PY("def F(a, b):\n    return a if b == 0 else F(a + 1, b - 1)\nprint(F(7, 5))", d="easy")])

t05 = tur("Modullar: math, random va boshqalar", "hisob", [
    T("import",
      "import math — math.sqrt, math.floor (eng yaqin kichik butun), math.ceil (eng yaqin katta butun), math.degrees (radiandan gradusga), "
      "math.radians (gradusdan radianga), math.pi, math.gcd; from math import sqrt — nomini to‘g‘ridan ishlatish. random: random.random() — [0.0; "
      "1.0) oraliqdagi tasodifiy son, randint(a, b) — a dan b gacha butun (b ham), choice(ro‘yxat). os — fayl va kataloglar, sys — interpretator, "
      "decimal — aniq o‘nli kasr, locale — sonlarni formatlash. % (mod) — qoldiq."),
    TB("math funksiyalari", ["Funksiya", "Vazifasi"], [["ceil(x)", "eng yaqin katta butun"], ["floor(x)", "eng yaqin kichik butun"], ["degrees(x)", "radian → gradus"],
                                                      ["radians(x)", "gradus → radian"]]),
    Q("math.ceil(4.1) = ?", ["5", "4", "4.1", "0"], 0, "To‘g‘ri: yuqoriga yaxlitlash."),
], [M("Modul vazifasi", ["Funksiya nomining inglizcha ma’nosini eslang (ceil — shift, floor — pol).", "Modul — soha: math, random, os, sys.", "Natijani hisoblang."])],
    [PY("import math\nprint(math.ceil(7.2) - math.floor(7.8))", d="easy"), PY("import math\nprint(int(math.degrees(math.pi)))", d="medium"),
     PY("from math import sqrt\nprint(int(sqrt(144)) + 2 ** 3)", d="easy"), PY("import math\nprint(math.floor(-3.5))", d="medium"),
     code_q(SQ("Moslikni toping: 1) radiandan gradusga 2) gradusdan radianga 3) eng yaqin katta butun 4) eng yaqin kichik butun; a) ceil b) floor c) degrees d) radians",
               "1-c, 2-d, 3-a, 4-b", ["1-d, 2-c, 3-a, 4-b", "1-c, 2-a, 3-b, 4-d", "1-d, 2-c, 3-b, 4-a"], "degrees — gradus, radians — radian; ceil — yuqoriga, floor — pastga.", "medium"),
            "import math"),
     SQ("[0.0; 1.0) oraliqdagi tasodifiy son qaysi funksiya bilan olinadi?", "random.random()", ["random.randint(0, 1)", "math.rand()", "random.choice(1)"], "random() — [0; 1).", "easy"),
     SQ("random.randint(1, 6) qanday qiymatlar qaytaradi?", "1 dan 6 gacha butun sonlar (6 ham)", ["1 dan 5 gacha", "0 dan 6 gacha haqiqiy", "faqat 1 yoki 6"], "Ikkala chegara kiradi.", "easy"),
     SQ("Fayl va kataloglar bilan ishlash uchun qaysi modul?", "os moduli", ["math moduli", "random moduli", "locale moduli"], "Operating system.", "easy"),
     SQ("O‘nli kasr sonlar ustida aniq amallar uchun qaysi modul?", "decimal", ["sys", "os", "random"], "Decimal arithmetic.", "medium"),
     PY("import math\nprint(math.gcd(48, 180) + 17 % 5)", d="medium"),
     SQ("«mod» (Python da %) qanday amal?", "bo‘lishdan qolgan qoldiq", ["butun bo‘linma", "daraja", "modul (absolyut qiymat)"], "17 % 5 = 2.", "easy")])

t06 = tur("Fayllar bilan ishlash", "hisob", [
    T("open, read, write",
      "f = open('fayl.txt', rejim): 'r' — o‘qish (standart), 'w' — yozish (fayl tozalanadi yoki yaratiladi), 'a' — oxiriga qo‘shish. f.read() — "
      "hammasi, f.readline() — bitta qator, f.readlines() — qatorlar ro‘yxati, for line in f — qatorlab. f.write(satr) — yozish (yangi qator uchun "
      "\\n). f.close() yoki with open(…) as f: — avtomatik yopish. Testda: 'w' eski mazmunni o‘chiradi, 'a' saqlab qo‘shadi."),
    Q("Faylni oxiriga qo‘shish rejimi qaysi?", ["'a'", "'w'", "'r'", "'x'"], 0, "To‘g‘ri: append."),
], [M("Rejim va metod", ["Rejimni aniqlang: r, w, a.", "Metod nima qaytarishini biling: read — satr, readlines — ro‘yxat.", "write dan keyin fayl mazmunini yozib boring."])],
    [PY("import os, tempfile\np = os.path.join(tempfile.gettempdir(), 'oqim_t1.txt')\nwith open(p, 'w') as f:\n    f.write('ab\\ncd\\n')\nwith open(p, 'a') as f:\n    f.write('ef\\n')\n"
        "with open(p) as f:\n    print(len(f.readlines()))", d="medium"),
     PY("import os, tempfile\np = os.path.join(tempfile.gettempdir(), 'oqim_t2.txt')\nwith open(p, 'w') as f:\n    f.write('salom')\nwith open(p, 'w') as f:\n    f.write('hi')\nwith open(p) as f:\n    print(f.read())",
        wrong=["salom", "salomhi", "hisalom"], d="medium"),
     PY("import os, tempfile\np = os.path.join(tempfile.gettempdir(), 'oqim_t3.txt')\nwith open(p, 'w') as f:\n    for i in range(1, 4):\n        f.write(str(i) + '\\n')\n"
        "with open(p) as f:\n    print(sum(int(x) for x in f))", d="medium"),
     SQ("open('a.txt', 'w') faylda avval matn bo‘lsa nima bo‘ladi?", "eski mazmun o‘chadi", ["matn oxiriga qo‘shiladi", "xato beradi", "fayl faqat o‘qiladi"], "w — qayta yozish.", "easy"),
     SQ("Faylni avtomatik yopish uchun qaysi konstruksiya?", "with open(...) as f:", ["for f in open:", "if open(...):", "def open(f):"], "Kontekst menejeri.", "easy"),
     SQ("f.readlines() nima qaytaradi?", "qatorlar ro‘yxatini", ["birinchi qatorni", "fayl hajmini", "fayl nomini"], "list of lines.", "easy"),
     SQ("Faylni faqat o‘qish uchun ochish rejimi qaysi?", "'r' rejimi", ["'w' rejimi", "'a' rejimi", "'wb' rejimi"], "read.", "easy"),
     PY("import os, tempfile\np = os.path.join(tempfile.gettempdir(), 'oqim_t4.txt')\nwith open(p, 'w') as f:\n    f.write('bir ikki uch\\nto‘rt')\nwith open(p, encoding='utf-8', errors='ignore') as f:\n"
        "    print(len(f.read().split()))", d="medium"),
     SQ("f.write('a') dan keyin yangi qatorga o‘tish uchun nima qo‘shish kerak?", "'\\n' belgisini", ["hech narsa — avtomatik o‘tadi", "f.newline()", "print()"], "write o‘zi yangi qator qo‘shmaydi.", "medium"),
     SQ("Mavjud bo‘lmagan faylni 'r' rejimida ochsa nima bo‘ladi?", "FileNotFoundError", ["bo‘sh fayl yaratiladi", "None qaytadi", "xato bo‘lmaydi"], "O‘qish uchun fayl bo‘lishi shart.", "medium"),
     PY("import os, tempfile\np = os.path.join(tempfile.gettempdir(), 'oqim_t5.txt')\nwith open(p, 'w') as f:\n    f.write('5\\n7\\n')\nwith open(p) as f:\n    a = int(f.readline())\n    b = int(f.readline())\nprint(a * b)",
        d="easy")])

ATT = {
    # 18373 (Attestatsiya 2026-04)
    "5.3.1d.01": A("Attestatsiya, 2026-aprel", 0, code_q(O("Dastur ishga tushirilgach nechta «True» qiymati ekranga chiqadi?",
                                                           run_py("def mono(arr):\n    a = b = True\n    for i in range(1, len(arr)):\n        if arr[i] > arr[i - 1]:\n            b = False\n"
                                                                  "        elif arr[i] < arr[i - 1]:\n            a = False\n    return a or b\n\nprint(mono([1, 2, 2, 3]))\nprint(mono([3, 2, 1]))\n"
                                                                  "print(mono([1, 3, 2, 4]))").count("True"),
                                                           ["mono — ro‘yxat monoton (o‘smaydigan yoki kamaymaydigan) bo‘lsa True.", "[1, 2, 2, 3] — True, [3, 2, 1] — True, [1, 3, 2, 4] — False.",
                                                            "Javob: 2."], "medium"),
                                                         "def mono(arr):\n    a = b = True\n    for i in range(1, len(arr)):\n        if arr[i] > arr[i - 1]:\n            b = False\n"
                                                         "        elif arr[i] < arr[i - 1]:\n            a = False\n    return a or b\n\narr1 = [1, 2, 2, 3]\narr2 = [3, 2, 1]\narr3 = [1, 3, 2, 4]\n"
                                                         "print(mono(arr1))\nprint(mono(arr2))\nprint(mono(arr3))")),
    "5.3.1d.02": A("Attestatsiyaga o‘xshash savol", 0, PY("x = 1\ndef f():\n    x = 100\n    return x\nprint(f() + x)", d="easy")),
    # 598 (Attestatsiya 2022)
    "5.3.1d.03": A("Attestatsiya, 2022", 0, PY("def f(n):\n    if n <= 2:\n        return 1\n    return 3 * f(n - 1) - f(n - 2)\nprint(f(7))", d="medium")),
    # 18240 (Attestatsiya 2022-10)
    "5.3.1d.04": A("Attestatsiya, 2022-oktabr", 0, PY("def f(n):\n    if n <= 3:\n        return 2\n    return 3 * f(n - 2) - f(n - 3)\nprint(f(8))", d="hard")),
    # 168/19356 (Attestatsiya 2022)
    "5.3.1d.05": A("Attestatsiya, 2022", 0, SQ("Python. Moslikni toping: 1) radiandan gradusga o‘tkazadi 2) gradusdan radianga o‘tkazadi 3) eng yaqin katta butun songacha yaxlitlaydi "
                                               "4) eng yaqin kichik butun songacha yaxlitlaydi; a) ceil(x) b) floor(x) c) degrees(x) d) radians(x)", "1-c, 2-d, 3-a, 4-b",
                                               ["1-d, 2-c, 3-a, 4-b", "1-c, 2-a, 3-b, 4-d", "1-d, 2-c, 3-b, 4-a"], "degrees — gradusga, radians — radianga; ceil — yuqoriga, floor — pastga.", "medium")),
    "5.3.1d.06": A("Attestatsiyaga o‘xshash savol", 0, SQ("open('natija.txt', 'a') qanday ishlaydi?", "faylni oxiriga yozish uchun ochadi (mavjud matn saqlanadi)",
                                                          ["faylni tozalab yozish uchun ochadi", "faqat o‘qish uchun ochadi", "faylni o‘chiradi"], "a — append.", "easy")),
}

if __name__ == "__main__":
    yoz("5.3.1d", [(f"5.3.1d.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06], 1)], ATT)

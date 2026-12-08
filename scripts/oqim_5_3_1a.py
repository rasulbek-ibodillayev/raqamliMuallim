"""5.3.1a «Python: kirish, turlar, shartlar» dars oqimi: app/content/oqim/5.3.1a.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 47 ta — turlar va amallar 22, elif/ichma-ich if 10, if 4, kirish 4).
Natijalar Python'da bajarib olinadi; buzuq manba matnlari (amal belgisi tushib qolgan) qayta tiklangan: 666 → 1 + 2 ** 3 * 4.
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_3_1a.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, PY, Q, S, SQ, T, TB, code_q, tur, yoz  # noqa: E402

t01 = tur("Python bilan tanishuv: print, input, o‘zgaruvchilar", "hisob", [
    T("Chiqarish va kiritish",
      "print(a, b) — qiymatlarni probel bilan, oxirida yangi qator chiqaradi; sep='' — ajratuvchi, end='' — oxiri. «\\n» — yangi qator, «\\t» — "
      "tabulyatsiya. input() doim satr qaytaradi — son uchun int(input()). Bir nechta o‘zgaruvchiga birdan: x = y = z = 5; a, b = 1, 2. "
      "print() o‘zi None qaytaradi: print(print(1)) avval 1, keyin None chiqaradi. Nom qoidalari: harf/_ bilan boshlanadi, probel, «-», kalit "
      "so‘zlar mumkin emas; katta-kichik harf farqlanadi."),
    Q("print('A', 'B', sep='-') natijasi?", ["A-B", "A B", "AB", "A-B-"], 0, "To‘g‘ri: sep — ajratuvchi."),
], [M("print qoidalari", ["Har print — yangi qator (end o‘zgartirilmasa).", "Vergul — probel (sep o‘zgartirilmasa).", "print(...) qiymati — None."])],
    [PY("print('A', 'B', 'C', sep='')", d="easy"), PY("print(1, 2, end=' ')\nprint(3)", wrong=["1 2\n3", "123", "1, 2, 3"], d="medium"),
     PY("x = y = z = 'Meva'\nprint(x)\nprint(z)", wrong=["Meva", "Meva Meva", "xz"], d="easy"),
     PY("print(print('ok'))", wrong=["ok", "ok\nok", "None"], d="hard"), PY("a, b = 3, 4\nprint(a, b, a * b)", wrong=["3 4", "12", "3, 4, 12"], d="easy"),
     code_q(SQ("Klaviaturadan butun son o‘qishning to‘g‘ri usuli qaysi?", "n = int(input())", ["n = input(int)", "n = int.input()", "input(n)"], "input() — satr, int() — songa.", "easy"), "n = ?"),
     SQ("Python da qaysi biri o‘zgaruvchi nomi bo‘la olmaydi?", "«my-var» nomi", ["«_son» nomi", "«son2» nomi", "«Son» nomi"], "«-» belgisi nomda bo‘lmaydi.", "medium"),
     PY("print('Salom' + '!' * 3)", wrong=["Salom!", "Salom !!!", "Salom3"], d="easy"),
     PY("x = 5\nX = 10\nprint(x + X)", d="easy"), PY("a = 'Ali'\nb = 'vali'\nprint(a + ' ' + b.capitalize())", wrong=["Ali vali", "AliVali", "ali Vali"], d="medium"),
     SQ("Python satrida yangi qatorga o‘tish uchun qaysi xizmatchi belgi yoziladi?", "teskari chiziq va n (\\n)", ["to‘g‘ri chiziq va n (/n)", "teskari chiziq va t (\\t)", "ikki teskari chiziq (\\\\)"],
        "\\n — new line, \\t — tab.", "easy")])

t02 = tur("Ma’lumot turlari va amallar", "hisob", [
    T("Tur va amal natijasi",
      "Sonli turlar: int, float, complex (complex(7, 14) → (7+14j)). Satr — str, mantiqiy — bool (True/False), ketma-ketliklar — list, tuple, "
      "range; lug‘at — dict ({1: 1.1}); to‘plam — set; binar — bytes, bytearray. type(x) — tur. Amallar: ** (daraja, o‘ngdan) > * / // % > "
      "+ −. // va % manfiy sonlarda: −7 // 2 = −4, −7 % 2 = 1 (qoldiq bo‘luvchi ishorasida). round(4.5) = 4 (juftga yaxlitlash). bool(0), "
      "bool(''), bool([]) — False, qolgani True. «a or b» — birinchi rost qiymat, «a and b» — birinchi yolg‘on yoki oxirgisi. is — bir xil obyekt."),
    TB("Tez jadval", ["Ifoda", "Natija"], [["19 // 4", "4"], ["-4 // 19", "-1"], ["-4 % 19", "15"], ["19 % -4", "-1"], ["2 ** 3 ** 2", "512"], ["print(2 or 3)", "2"],
                                           ["print(5 and 4)", "4"]]),
    Q("print(7 // 2 + 7 % 2) natijasi?", ["4", "3", "3.5", "1"], 0, "To‘g‘ri: 3 + 1 = 4."),
], [M("Ustuvorlik", ["** (o‘ngdan chapga).", "* / // % (chapdan o‘ngga).", "+ − va oxirida taqqoslash, not, and, or."]),
    M("Manfiy // va %", ["a // b — pastga (−∞ ga) yaxlitlangan bo‘linma.", "a % b = a − b · (a // b) — ishora b niki."])],
    [PY("print(50 // 4 % (5 + 2) * 4 + 32 // 6)", d="medium"), PY("print(-4 // 19)", d="hard"), PY("print(-4 % 19)", d="hard"), PY("print(19 % -4)", d="hard"),
     PY("print(int(round(4.56666) + 7 // 4))"), PY("x, y = 100, 50\nprint(x or y)", d="easy"), PY("print(5 and 4)", d="medium"), PY("print(0 or '' or 7)", d="medium"),
     PY("y = complex(7, 14)\nprint(y)", wrong=["7+14", "(7, 14)", "21"], d="medium"),
     code_q(SQ("{1: 1.1} qanday ma’lumot turi?", "lug‘at (dict)", ["ro‘yxat (list)", "to‘plam (set)", "kortej (tuple)"], "Kalit: qiymat — dict.", "easy"), "d = {1: 1.1}"),
     code_q(SQ("Qaysilari True: 1) bool(-10) 2) bool(0) 3) bool(10) 4) bool(1111) 5) bool('abc')?", "1, 3, 4, 5", ["1, 2, 3", "2, 4", "3, 4, 5"], "Faqat 0 (va bo‘sh qiymatlar) — False.", "medium"),
            "print(bool(-10), bool(0), bool(10), bool(1111), bool('abc'))"),
     PY("x = 10\ny = 3\nprint(x ** y)", d="easy"),
     SQ("Python da ma’lumot turini aniqlovchi funksiya qaysi?", "type()", ["typeof()", "tupe()", "kind()"], "type(x).", "easy"),
     SQ("bytes, bytearray, memoryview qanday tur?", "binar turlar", ["sonli turlar", "satr turlari", "mantiqiy turlar"], "Binary types.", "medium")])

t03 = tur("if operatori", "hisob", [
    T("Shart rost bo‘lsa",
      "if shart: — shart rost bo‘lsa, ostidagi (chekinish bilan yozilgan) qatorlar bajariladi; else: — aks holda. Shart oxirida «:» shart, tana "
      "4 probel chekinish bilan. Juftlik: n % 2 == 0. bool(qiymat) — 0, '', [] yolg‘on. Natijani topish: shartni hisoblab, faqat mos tarmoqni "
      "bajaring. Tuzoq: «els:» — sintaksis xatosi; «=» bilan taqqoslash (== o‘rniga) — xato."),
    Q("i = 16. if i % 2 == 0: print('juft') else: print('toq'). Natija?", ["juft", "toq", "16", "xato"], 0, "To‘g‘ri: 16 % 2 = 0."),
], [M("Shartni hisoblash", ["Shartdagi ifoda qiymatini toping.", "Rost — if tanasi, yolg‘on — else tanasi.", "Chekinishga qarab qaysi qator kimga tegishli ekanini aniqlang."])],
    [PY("i = 16\nif i % 2 == 0:\n    print('juft son')\nelse:\n    print('toq son')", wrong=["toq son", "16", "juft son\ntoq son"], d="easy"),
     PY("i = 4\nif i % 2 == 0:\n    print(bool(12))\nelse:\n    print(bool(0))", wrong=["False", "0", "12"], d="medium"),
     PY("x = 7\nif x > 5:\n    x = x - 5\nprint(x)", d="easy"), PY("x = 3\nif x > 5:\n    x = x - 5\nx = x * 2\nprint(x)", d="easy"),
     PY("a = 10\nb = 20\nif a > b:\n    print(a)\nelse:\n    print(b)", d="easy"), PY("s = 'informatika'\nif len(s) > 10:\n    print(len(s))\nelse:\n    print(0)", d="medium"),
     PY("x = 0\nif x:\n    print('bor')\nelse:\n    print('yo‘q')", wrong=["bor", "0", "False"], d="medium"),
     code_q(SQ("Dasturda qanday xato bor?", "«els» — noto‘g‘ri, «else» bo‘lishi kerak (SyntaxError)", ["xato yo‘q, «toq son» chiqadi", "xato yo‘q, «juft son» chiqadi", "NameError"],
               "Kalit so‘z — else.", "medium"), "i = 16\nif (i % 2 == 0):\n    print('juft son')\nels:\n    print('toq son')"),
     PY("n = -8\nif n < 0:\n    n = -n\nprint(n)", d="easy"), PY("a = 15\nif a % 3 == 0:\n    a = a // 3\nif a % 5 == 0:\n    a = a // 5\nprint(a)", d="medium"),
     SQ("Shartga qarab turli buyruqlarni bajaradigan Python operatori qaysi?", "if (shart operatori)", ["for", "def", "print"], "Tarmoqlanish — if.", "easy")])

t04 = tur("if–else va mantiqiy amallar", "hisob", [
    T("and, or, not",
      "Murakkab shart: and — ikkalasi rost; or — kamida bittasi; not — inkor. Ustuvorlik: not > and > or. Python and/or qiymat qaytaradi: "
      "«2 or 3» → 2 (birinchi rost), «5 and 4» → 4 (oxirgisi), «0 and 5» → 0. Shaxmat: shoh bir yurishda — abs(x1 − x2) ≤ 1 and abs(y1 − y2) ≤ 1; "
      "ruh (ladya) — x1 == x2 or y1 == y2; fil — abs(x1 − x2) == abs(y1 − y2); farzin — ruh or fil. Testda tez yo‘l: shartni bir-ikki "
      "nuqtada (aniq rost/yolg‘on bo‘ladigan) tekshiring."),
    Q("print(2 or 3)?", ["2", "3", "True", "5"], 0, "To‘g‘ri: or — birinchi rost qiymat."),
], [M("Shart yozish", ["Shartni so‘z bilan ayting.", "«va» — and, «yoki» — or, «emas» — not.", "Chegaraviy holatlarda tekshiring."])],
    [PY("print(0 and 5)", d="medium"), PY("print(not 5 > 3 or 2 > 1)", wrong=["False", "1", "None"], d="medium"),
     PY("a, b = 4, 9\nif a > 3 and b < 10:\n    print('ha')\nelse:\n    print('yo‘q')", wrong=["yo‘q", "ha\nyo‘q", "True"], d="easy"),
     code_q(SQ("Ruh (ladya) bir yurishda (x1, y1) dan (x2, y2) ga o‘ta oladimi — qaysi shart?", "x1 == x2 or y1 == y2",
               ["abs(x2 - x1) == abs(y2 - y1)", "x1 == x2 and y1 == y2", "abs(x1 - x2) <= 1 and abs(y1 - y2) <= 1"], "Ruh — bir qator yoki bir ustun bo‘ylab.", "medium"),
            "x1, y1, x2, y2 = map(int, input().split())\nres = ???\nprint(res)"),
     code_q(SQ("Fil bir yurishda o‘ta oladimi — qaysi shart?", "abs(x1 - x2) == abs(y1 - y2)", ["x1 == x2 or y1 == y2", "abs(x1 - x2) <= 1", "x1 + y1 == x2 + y2"], "Diagonal: farqlar teng.", "medium"),
            "res = ???"),
     PY("n = 2025\nprint(n % 4 == 0 and n % 100 != 0 or n % 400 == 0)", wrong=["True", "2025", "None"], d="hard"),
     PY("x = 7\nprint(x > 5 and x < 10)", wrong=["False", "7", "None"], d="easy"),
     code_q(SQ("Dastur qanday masalani yechadi?", "a sonida 3 raqami bor yoki yo‘qligini tekshiradi", ["a ning raqamlari soni 3 ekanini", "a 3 ga bo‘linishini", "a ning oxirgi raqami 3 ekanini"],
               "Raqamlar birma-bir tekshiriladi, 3 topilsa b = True.", "medium"),
            "a = int(input('n='))\nb = False\nwhile a > 0:\n    if a % 10 == 3:\n        b = True\n        break\n    a = a // 10\nif b:\n    print('Yes')\nelse:\n    print('No')"),
     PY("print(3 > 2 > 1)", wrong=["False", "1", "xato"], d="hard"), PY("a = ''\nprint(a or 'bo‘sh')", wrong=["''", "False", "None"], d="medium"),
     PY("x = 12\nif not x % 4:\n    print(x // 4)\nelse:\n    print(x % 4)", d="medium")])

t05 = tur("elif zanjiri", "hisob", [
    T("Birinchi rost shart",
      "if … elif … elif … else zanjirida shartlar yuqoridan tekshiriladi va faqat BIRINCHI rost shartning tanasi bajariladi, qolganlari "
      "o‘tkazib yuboriladi; hech biri rost bo‘lmasa — else. Alohida if lar esa har biri mustaqil tekshiriladi (bir nechtasi bajarilishi mumkin). "
      "Tuzoq: chekinishga qarang — print elif tanasimi yoki zanjirdan keyinmi. Testda tez yo‘l: shartlarni tartib bilan tekshirib, birinchi rostida to‘xtang."),
    Q("x = 15: if x > 20: A elif x > 10: B elif x > 5: C. Natija?", ["B", "C", "B va C", "A"], 0, "To‘g‘ri: birinchi rost — x > 10."),
], [M("Zanjir", ["Shartlarni yuqoridan pastga tekshiring.", "Birinchi rostning tanasini bajaring — qolganlari o‘tkaziladi.", "Alohida if — har biri alohida."])],
    [PY("a = 9\nb = 9\nif a > 15 and b < 8:\n    print('king')\nif a == b:\n    print('queen')\nelif a > 10 or b % 3 == 0:\n    print('rook')\n    print('bishop')\nelse:\n    print('king')",
        wrong=["queen\nrook\nbishop", "rook\nbishop", "queen\nking"], d="hard"),
     PY("a = 18\nif a < 6:\n    print('Pinocchio')\nelif a <= 12:\n    print('Tom Sawyer')\nelif a < 18:\n    print('Sherlock Holmes')\nelse:\n    print('Godfather')",
        wrong=["Sherlock Holmes", "Tom Sawyer", "Pinocchio"], d="medium"),
     PY("x, y, z = True, False, False\nif not x or y:\n    print(1)\nelif not x or not y and z:\n    print(2)\nelif x and y or not z:\n    print(3)\nelse:\n    print(4)", d="hard"),
     PY("ball = 78\nif ball >= 86:\n    print(5)\nelif ball >= 71:\n    print(4)\nelif ball >= 56:\n    print(3)\nelse:\n    print(2)", d="easy"),
     PY("x = 15\nif x > 20:\n    print('A')\nelif x > 10:\n    print('B')\nelif x > 5:\n    print('C')", wrong=["C", "B\nC", "A"], d="easy"),
     PY("n = 0\nif n > 0:\n    print('musbat')\nelif n < 0:\n    print('manfiy')\nelse:\n    print('nol')", wrong=["musbat", "manfiy", "0"], d="easy"),
     PY("a = 9\nif a > 5:\n    a -= 5\nelif a > 3:\n    a -= 3\nprint(a)", d="medium"),
     PY("a = 9\nif a > 5:\n    a -= 5\nif a > 3:\n    a -= 3\nprint(a)", d="medium"),
     PY("t = 25\nif t < 0:\n    s = 'sovuq'\nelif t < 20:\n    s = 'salqin'\nelif t < 30:\n    s = 'iliq'\nelse:\n    s = 'issiq'\nprint(s)", wrong=["salqin", "issiq", "sovuq"], d="easy"),
     PY("x = 10\nif x % 2 == 0:\n    x //= 2\nelif x % 5 == 0:\n    x //= 5\nprint(x)", d="medium"),
     PY("k = 3\nif k == 1:\n    print('bir')\nelif k == 2:\n    print('ikki')\nelif k == 3:\n    print('uch')\nelse:\n    print('ko‘p')", wrong=["ko‘p", "ikki", "bir"], d="easy")])

t06 = tur("Ichma-ich shartlar va natijani aniqlash", "hisob", [
    T("Chekinish — qaysi if ga tegishli",
      "Ichma-ich shartda ichki if faqat tashqi shart rost bo‘lganda tekshiriladi. Qaysi else/elif qaysi if ga tegishli ekanini chekinish "
      "(probellar soni) belgilaydi. Usul: tashqi shartni hisoblang → yolg‘on bo‘lsa uning else iga o‘ting; rost bo‘lsa ichki zanjirni tekshiring. "
      "Testda tez yo‘l: kodni chekinish bo‘yicha daraxt qilib chizing."),
    Q("a = 4, b = 5. if a > 0: if b < 0: X elif a > 4: Y else: Z. Qaysi bajariladi?", ["Z", "X", "Y", "hech biri"], 0, "To‘g‘ri: b < 0 yolg‘on, a > 4 yolg‘on → else."),
], [M("Daraxt", ["Tashqi shartni hisoblang.", "Rost bo‘lsa — ichki zanjir; yolg‘on — tashqi else.", "Chekinish bo‘yicha qaysi else qaysi if ga tegishli ekanini aniqlang."])],
    [PY("x = 0\na = 4\nb = 5\nif a > 0:\n    if b < 0:\n        x = x + 5\n    elif a > 5:\n        x = x + 4\n    else:\n        x = x + 3\nelse:\n    x = x + 2\nprint(x)", d="medium"),
     PY("x = 1\na = -4\nb = 5\nif a > 0:\n    if b < 0:\n        x = x + 5\n    else:\n        x = x + 3\nelse:\n    x = x + 2\nprint(x)", d="medium"),
     PY("x = 10\nif x > 5:\n    if x > 8:\n        x -= 8\n    x *= 3\nprint(x)", d="medium"),
     PY("a, b, c = 3, 7, 5\nif a > b:\n    if a > c:\n        m = a\n    else:\n        m = c\nelse:\n    if b > c:\n        m = b\n    else:\n        m = c\nprint(m)", d="medium"),
     PY("ict = ['python', 'paskal', 'java', 'delphi']\nprint(ict[-1])", wrong=["python", "java", "paskal"], d="easy"),
     PY("n = 15\nif n % 3 == 0:\n    if n % 5 == 0:\n        print('FizzBuzz')\n    else:\n        print('Fizz')\nelse:\n    print(n)", wrong=["Fizz", "15", "Buzz"], d="medium"),
     PY("x = 2\ny = 3\nif x > 1:\n    if y > 5:\n        print(x + y)\n    else:\n        print(x * y)\nelse:\n    print(x - y)", d="easy"),
     PY("a = 5\nif a > 3:\n    a += 1\n    if a > 5:\n        a += 10\nelse:\n    a -= 1\nprint(a)", d="medium"),
     PY("x = -3\nif x >= 0:\n    if x == 0:\n        r = 0\n    else:\n        r = 1\nelse:\n    r = -1\nprint(r)", d="easy"),
     PY("m = 7\nd = 14\nif m == 3:\n    print('bahor')\nelif m in (6, 7, 8):\n    if d < 15:\n        print('yoz boshi')\n    else:\n        print('yoz oxiri')\nelse:\n    print('boshqa')",
        wrong=["yoz oxiri", "bahor", "boshqa"], d="medium"),
     PY("x = 4\nif x % 2 == 0:\n    if x % 4 == 0:\n        x += 100\n    x += 1\nelse:\n    x += 2\nprint(x)", d="hard")])

ATT = {
    # 632 (Attestatsiya 2022)
    "5.3.1a.01": A("Attestatsiya, 2022", 0, PY("x = y = z = 'Meva ;'\nprint(x)\nprint(y)", wrong=["Meva ;", "Meva ; Meva ;", "x\ny"], d="easy")),
    # 666 (Attestatsiya 2022) — manbada ** tushib qolgan
    "5.3.1a.02": A("Attestatsiya, 2022", 0, PY("print(1 + 2 ** 3 * 4)", d="medium")),
    # 19274 (Attestatsiya 2022)
    "5.3.1a.03": A("Attestatsiya, 2022", 0, PY("i = 5\nif i % 2 == 0:\n    print(bool(12))\nelse:\n    print(bool(0))", wrong=["True", "12", "0"], d="medium")),
    # 18303 (Attestatsiya 2026)
    "5.3.1a.04": A("Attestatsiya, 2026", 0, code_q(SQ("Shaxmat taxtasi koordinatalari 1–8. «Shoh bir yurishda bir maydondan ikkinchisiga o‘ta oladi» jumlasini tekshirish uchun ??? o‘rniga "
                                                       "qaysi ifoda yoziladi?", "abs(x1 - x2) <= 1 and abs(y1 - y2) <= 1",
                                                       ["abs(x1 - x2) <= 1 or abs(y1 - y2) <= 1", "x1 == x2 or y1 == y2", "abs(x1 - x2) == abs(y1 - y2)"],
                                                       "Shoh har yo‘nalishda bittadan katak: ikkala farq ham ≤ 1.", "medium"),
                                                    "x1 = int(input('x1='))\ny1 = int(input('y1='))\nx2 = int(input('x2='))\ny2 = int(input('y2='))\nres = ???\nprint(res)")),
    # 19521/23772 (Attestatsiya 2026-10)
    "5.3.1a.05": A("Attestatsiya, 2026-oktabr", 0, PY("a = 12\nb = 6\nif a > 15 and b < 8:\n    print('king')\nif a == b:\n    print('quen')\nelif a > 10 or b % 3 == 0:\n    print('rook')\n"
                                                      "    print('bishop')\nelse:\n    print('king')", wrong=["rook", "king\nrook\nbishop", "queen\nbishop"], d="hard")),
    # 19134 (Attestatsiya 2022)
    "5.3.1a.06": A("Attestatsiya, 2022", 0, PY("x = 1\na = 4\nb = 5\nif a > 0:\n    if b < 0:\n        x = x + 5\n    elif a > 4:\n        x = x + 4\n    else:\n        x = x + 3\nelse:\n"
                                               "    x = x + 2\nprint(x)", d="medium")),
}

if __name__ == "__main__":
    yoz("5.3.1a", [(f"5.3.1a.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06], 1)], ATT)

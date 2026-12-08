"""5.1 «Dasturlash asoslari» dars oqimi: app/content/oqim/5.1.json.

Haqiqiy savollar (08.12 tahlili: 9 ta — tillar, kompilyator, dastur natijasi, satr/raqam masalalari). Dastur natijalari
Python'da bajarib olinadi (oqim_yordam.PY), kod savolda kod bloki (data.code) bo'lib ko'rinadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, PY, Q, S, SQ, T, TB, bilim, code_q, run_py, tur, yoz  # noqa: E402

t01 = bilim("Dasturlash tillari",
            "Dasturlash tili — algoritmni kompyuterga tushunarli ko‘rinishda yozish uchun sun’iy til. Past darajali: mashina kodi, assembler "
            "(protsessorga yaqin). Yuqori darajali: Python, C, C++, Java, Pascal, JavaScript (odamga yaqin). C — operatsion tizimlar (Unix, "
            "Linux yadrosi) yozilgan til; Pascal — o‘qitish uchun (N. Virt); Python — sodda sintaksis (G. van Rossum, 1991); JavaScript — "
            "veb-sahifalar; SQL — ma’lumotlar bazalari; HTML — dasturlash tili emas, belgilash tili. Birinchi dasturchi — Ada Lavleys.",
            Q("Operatsion tizimlarni yozish uchun yaratilgan til qaysi?", ["C", "HTML", "Pascal", "SQL"], 0, "To‘g‘ri: Unix C tilida yozilgan."),
            ["Til — maqsadi: C — tizim, Python — umumiy, JavaScript — veb, SQL — baza.", "Past daraja — assembler; yuqori daraja — qolganlari.", "HTML, CSS — belgilash/uslub tillari."],
            [SQ("Tarixdagi birinchi dasturchi kim hisoblanadi?", "Ada Lavleys", ["Charlz Bebbij", "Leonardo da Vinchi", "Al-Xorazmiy"], "Bebbij mashinasi uchun dastur yozgan."),
             SQ("Python tilini kim yaratgan?", "Gvido van Rossum", ["Niklaus Virt", "Dennis Ritchi", "Bill Geyts"], "1991-yil."),
             SQ("Pascal tili muallifi kim?", "Niklaus Virt", ["Gvido van Rossum", "Ada Lavleys", "Jeyms Gosling"], "O‘qitish uchun til."),
             SQ("Qaysi biri past darajali til?", "assembler", ["Python", "Java", "Pascal"], "Protsessor buyruqlariga yaqin."),
             SQ("Veb-sahifalarni interaktiv qilish uchun asosiy til qaysi?", "JavaScript", ["C", "Pascal", "SQL"], "Brauzerda ishlaydi."),
             SQ("Ma’lumotlar bazasiga so‘rov yozish uchun qaysi til ishlatiladi?", "SQL tili", ["HTML tili", "Pascal tili", "Assembler tili"], "Structured Query Language."),
             SQ("HTML qanday til?", "gipermatnni belgilash tili", ["yuqori darajali dasturlash tili", "mashina kodi", "operatsion tizim"], "Markup language.", "medium"),
             SQ("Qaysi til yuqori darajali?", "Python", ["mashina kodi", "assembler", "ikkilik kod"], "Odam tiliga yaqin."),
             SQ("Java tilining asosiy afzalligi qaysi?", "bir marta yozilgan dastur turli platformalarda ishlaydi", ["faqat Windows da ishlaydi", "faqat veb-sahifa uchun", "kompilyatsiya qilinmaydi"],
                "JVM — «write once, run anywhere».", "medium"),
             SQ("Mashina kodi nimadan iborat?", "ikkilik kodlardan (0 va 1)", ["inglizcha so‘zlardan", "rasmlardan", "o‘nlik sonlardan"], "Protsessor tushunadigan kod."),
             SQ("Dasturlash tili nima?", "algoritmni kompyuter tushunadigan ko‘rinishda yozish uchun sun’iy til", ["kompyuter qurilmasi", "operatsion tizim", "matn muharriri"], "Ta’rif.")])

t02 = bilim("Kompilyator va interpretator",
            "Translyator — dastur matnini mashina kodiga o‘giruvchi dastur; ikki turi bor. Kompilyator — butun dasturni to‘liq o‘qib, mashina kodiga "
            "tarjima qiladi va bitta bajariladigan faylga (.exe) yig‘adi; keyin dastur kompilyatorsiz tez ishlaydi (C, C++, Pascal). Interpretator — "
            "dasturni qatorma-qator tarjima qilib, darhol bajaradi; xato topilgan joyda to‘xtaydi; har ishga tushirishda interpretator kerak (Python, "
            "JavaScript). Testda: «to‘laligicha», «bajariladigan fayl» — kompilyator; «qatorma-qator» — interpretator.",
            Q("Butun dasturni tarjima qilib, bajariladigan fayl yaratadigan dastur?", ["kompilyator", "interpretator", "muharrir", "otladchik"], 0, "To‘g‘ri: kompilyator."),
            ["«Yaxlit fayl», «to‘liq tarjima» — kompilyator.", "«Qatorma-qator bajaradi» — interpretator.", "Ikkalasi — translyator."],
            [SQ("… dasturlash tilida yozilgan kodlarni to‘laligicha o‘qib, mashina kodiga tarjima qiladi va bajariladigan yaxlit faylga yig‘adi.", "kompilyator",
                ["interpretator", "matn muharriri", "operatsion tizim"], "To‘liq tarjima + fayl.", "medium"),
             SQ("Python dasturlari odatda qanday bajariladi?", "interpretator yordamida", ["faqat kompilyator bilan .exe ga", "BIOS orqali", "assembler bilan"], "Python — interpretatsiyalanadigan."),
             SQ("Dasturni qatorma-qator tarjima qilib bajaruvchi dastur?", "interpretator", ["kompilyator", "arxivator", "antivirus"], "Line by line."),
             SQ("Kompilyatsiya qilingan dasturning afzalligi?", "tezroq ishlaydi va translyatorsiz ishga tushadi", ["xatoni qatorma-qator ko‘rsatadi", "har doim ochiq kodli", "faqat Python da bo‘ladi"],
                "Tayyor mashina kodi.", "medium"),
             SQ("Translyator nima?", "dastur matnini mashina kodiga o‘giruvchi dastur", ["kompyuter qurilmasi", "fayl turi", "matn muharriri"], "Kompilyator yoki interpretator."),
             SQ("Interpretator xatoga duch kelsa nima bo‘ladi?", "shu qatorda to‘xtaydi, oldingi qatorlar bajarilgan bo‘ladi", ["butun dastur bajarilmaydi", "xatoni o‘zi tuzatadi", "kompyuter o‘chadi"],
                "Qatorma-qator.", "medium"),
             SQ("C++ dasturlari odatda qanday tarjima qilinadi?", "kompilyator bilan", ["interpretator bilan", "brauzer bilan", "tarjima qilinmaydi"], "C/C++ — kompilyatsiyalanadi."),
             SQ("Kompilyator natijasi qanday fayl?", "bajariladigan fayl (masalan, .exe)", ["matn fayl .txt", "rasm .png", "arxiv .zip"], "Executable."),
             SQ("JavaScript brauzerda qanday bajariladi?", "interpretator (JS dvigateli) yordamida", ["kompilyatsiya qilingan .exe sifatida", "BIOS orqali", "printer orqali"], "Brauzer dvigateli."),
             SQ("Qaysi biri translyator emas?", "matn muharriri", ["kompilyator", "interpretator", "assembler translyatori"], "Muharrir tarjima qilmaydi."),
             SQ("Kompilyatsiyadan keyin dastur matni o‘zgartirilsa nima qilish kerak?", "qayta kompilyatsiya qilish", ["hech narsa", "kompyuterni qayta yoqish", "faylni arxivlash"],
                "Yangi .exe kerak.", "medium")])

# ================= 5.1.03 — o'zgaruvchi, tur, qiymat =================
t03 = tur("O‘zgaruvchi, tur va qiymat berish", "hisob", [
    T("Nom — qiymat — tur",
      "O‘zgaruvchi — qiymat saqlanadigan nomlangan joy; qiymat berish: x = 5 (o‘ngdagi hisoblanib, chapdagiga yoziladi, eskisi o‘chadi). "
      "Python turlari: int (butun), float (haqiqiy, 2.5), str (satr, 'salom'), bool (True/False); type(x) turini beradi. Satr + satr — "
      "ulash, satr * n — takrorlash; int('12') — satrdan son. Nom harf yoki _ bilan boshlanadi, kalit so‘z (if, for) bo‘lmaydi. Testda tez "
      "yo‘l: har qatordan keyingi qiymatlarni yonma-yon yozing."),
    Q("x = 3; x = x * 2 + 1. x = ?", ["7", "3", "6", "8"], 0, "To‘g‘ri: 3 · 2 + 1 = 7."),
], [M("Jadval", ["Har qiymat berishdan keyin o‘zgaruvchi yangi qiymatini yozing.", "Turini aniqlang (int, float, str, bool).", "Oxirgi print ni bajaring."])],
    [PY("a = 5\nb = a\na = a + 3\nprint(b)", d="easy"), PY("x = '12'\ny = x * 2\nprint(y)"), PY("x = '3' + '4'\nprint(int(x) + 1)"),
     PY("a, b = 7, 2\na, b = b, a\nprint(a * 10 + b)"), PY("s = 'informatika'\nprint(len(s))", d="easy"),
     PY("x = 10\nx += 5\nx *= 2\nprint(x)", d="easy"),
     code_q(SQ("print(type(7 / 2)) qaysi turni chiqaradi?", "float (haqiqiy son)", ["int (butun son)", "str (satr)", "bool (mantiqiy)"], "/ amali doim float beradi.", "medium"), "print(type(7 / 2))"),
     SQ("Python da to‘g‘ri o‘zgaruvchi nomi qaysi?", "son_1", ["1son", "for", "son-1"], "Raqam bilan boshlanmaydi, kalit so‘z va «-» mumkin emas.", "easy"),
     PY("s = 'Aliyev Vali'\nf, i = s.split()\nprint(i + 'yev', f[:-3])", wrong=["Aliyev Vali", "Vali Aliyev", "Valiyev Aliyev"], d="hard"),
     PY("x = 7\ny = 2\nprint(x // y + x % y)"),
     PY("a = True\nb = 5\nprint(a + b)", d="medium")])

# ================= 5.1.04 — ifodalar =================
t04 = tur("Ifodalar va amallar", "hisob", [
    T("Amallar va ustuvorlik",
      "Arifmetik amallar: + − * / (haqiqiy bo‘lish), // (butun bo‘linma), % (qoldiq), ** (daraja). Ustuvorlik: ** → * / // % → + −; "
      "teng ustuvorlik — chapdan o‘ngga (** — o‘ngdan). Raqamlarni ajratish: n % 10 — oxirgi raqam, n // 10 % 10 — o‘nliklar, n // 100 % 10 — "
      "yuzliklar. Taqqoslash (==, !=, <, >=) va mantiqiy amallar (and, or, not) natijasi — True/False. Testda tez yo‘l: avval darajani, keyin "
      "ko‘paytirish-bo‘lishni hisoblang."),
    TB("Misollar", ["Ifoda", "Natija"], [["17 // 5", "3"], ["17 % 5", "2"], ["2 ** 3 ** 2", "512"], ["-7 // 2", "-4"]]),
    Q("2 + 3 * 4 ** 2 = ?", ["50", "400", "20", "56"], 0, "To‘g‘ri: 4² = 16, 3 · 16 = 48, 2 + 48 = 50."),
], [M("Ustuvorlik", ["Qavslar.", "** (o‘ngdan chapga).", "* / // % keyin + − (chapdan o‘ngga)."]),
    M("Raqam ajratish", ["Oxirgi raqam: n % 10.", "k-raqam: n // 10^(k−1) % 10.", "Raqamlar yig‘indisi — siklda % 10 va // 10."])],
    [PY("print(2 + 3 * 4 ** 2 - 10 // 3)"), PY("print(2 ** 3 ** 2)", d="hard"), PY("print(-7 // 2)", d="hard"), PY("print(17 % 5 * 3)", d="easy"),
     PY("n = 4827\nprint(n // 10 % 10)", d="medium"), PY("n = 4827\nprint(n // 100 % 10 + n % 10)"), PY("print(10 / 4)", d="easy"),
     code_q(SQ("print(5 > 3 and 2 > 4 or not False) natijasi?", "True", ["False", "None", "xato beradi"], "5 > 3 → True; 2 > 4 → False; True and False → False; not False → True; False or True → True.", "medium"),
            "print(5 > 3 and 2 > 4 or not False)"),
     code_q(SQ("Musbat butun n sonining o‘nliklar xonasidagi raqamini qaysi ifoda beradi?", "n // 10 % 10", ["n % 10", "n // 10", "n % 100"], "// 10 — oxirgi raqamni tashlaydi, % 10 — keyingisini oladi.", "easy"),
            "n = 4827  # o‘nliklar raqami — 2"),
     PY("print(round(7 / 3, 2))", d="medium"), PY("x = 15\nprint(x % 4 == 3)", wrong=["False", "3", "15"], d="easy")])

t05 = bilim("Dasturlash muhitlari",
            "Dasturlash muhiti (IDE) — dastur yozish, ishga tushirish va sozlash vositalari to‘plami: kod muharriri (rang bilan ajratish, avtoto‘ldirish), "
            "translyator, otladchik (debugger — to‘xtash nuqtalari, qadamlab bajarish), konsol. Python uchun: IDLE (Python bilan birga keladi), "
            "PyCharm, VS Code, Thonny, Jupyter Notebook (yacheykalarda), onlayn — Google Colab, Replit. Fayl kengaytmasi — .py; ishga tushirish — F5 (IDLE) yoki Run.",
            Q("Python bilan birga o‘rnatiladigan oddiy muhit qaysi?", ["IDLE", "PyCharm Professional", "Excel", "Paint"], 0, "To‘g‘ri: IDLE — standart."),
            ["IDE = muharrir + translyator + otladchik.", "Python muhitlari: IDLE, PyCharm, VS Code, Thonny, Jupyter, Colab.", "Python fayli — .py."],
            [SQ("Python dastur fayli qaysi kengaytmaga ega?", "«.py» kengaytmasi", ["«.exe» kengaytmasi", "«.pas» kengaytmasi", "«.docx» kengaytmasi"], "Python — .py."),
             SQ("IDE nima?", "integrallashgan dasturlash muhiti", ["operatsion tizim", "fayl formati", "kompyuter turi"], "Integrated Development Environment."),
             SQ("Otladchik (debugger) nima uchun kerak?", "dasturni qadamlab bajarib, xatolarni topish uchun", ["dasturni chop etish uchun", "fayllarni arxivlash uchun", "internetga ulanish uchun"],
                "Debugging."),
             SQ("Brauzerda ishlaydigan Python muhiti qaysi?", "Google Colab", ["IDLE", "Paint", "Notepad"], "Onlayn notebook."),
             SQ("Jupyter Notebook ning xususiyati?", "kod yacheykalarga bo‘linib, natija yonida ko‘rinadi", ["faqat Pascal uchun", "internet kerak emas va kod yozib bo‘lmaydi", "faqat rasm chizadi"],
                "Interaktiv yacheykalar.", "medium"),
             O("IDLE da dasturni ishga tushirish uchun qaysi funksional tugma bosiladi?", "F5", ["Run → Run Module — F5."], "easy", hint="Tugma nomini kiriting"),
             SQ("Kod muharririning foydali imkoniyati qaysi?", "sintaksisni rang bilan ajratish va avtoto‘ldirish", ["printer sozlash", "disk formatlash", "virus tozalash"], "Syntax highlighting."),
             SQ("Qaysi biri Python uchun IDE?", "PyCharm", ["Photoshop", "WinRAR", "PowerPoint"], "JetBrains PyCharm."),
             SQ("To‘xtash nuqtasi (breakpoint) nima?", "dastur bajarilishi to‘xtaydigan belgilangan qator", ["dasturning oxiri", "xato xabari", "fayl nomi"], "Otladka vositasi.", "medium"),
             SQ("Konsol (terminal) nima uchun?", "dastur natijasini ko‘rish va ma’lumot kiritish", ["rasm chizish", "musiqa tinglash", "disk formatlash"], "Kiritish/chiqarish oynasi."),
             SQ("Thonny muhiti kimlar uchun qulay?", "boshlovchi dasturchilar uchun", ["faqat professional serverlar uchun", "faqat dizaynerlar uchun", "faqat telefonlar uchun"], "O‘quv IDE.")])

# ================= 5.1.06 — xatolar =================
t06 = tur("Xatolar va dasturni sozlash", "hisob", [
    T("Uch turdagi xato",
      "Sintaksis xatosi — til qoidasi buzilgan (qavs yopilmagan, «:» unutilgan, noto‘g‘ri chekinish): dastur umuman ishga tushmaydi "
      "(SyntaxError, IndentationError). Bajarilish xatosi — ishlash paytida (nolga bo‘lish — ZeroDivisionError, aniqlanmagan nom — NameError, "
      "satr + son — TypeError, ro‘yxat chegarasidan chiqish — IndexError). Mantiqiy xato — dastur ishlaydi, lekin natija noto‘g‘ri (algoritm "
      "xato). Sozlash (otladka) — test misollari bilan tekshirish va tuzatish. Testda: ichma-ich if larda chekinishga qarab qaysi blokga tegishli ekanini aniqlang."),
    Q("print(10 / 0) qanday xato?", ["ZeroDivisionError", "SyntaxError", "NameError", "xato yo‘q"], 0, "To‘g‘ri: nolga bo‘lish — bajarilish xatosi."),
], [M("Xato turini aniqlash", ["Dastur ishga tushadimi? Yo‘q — sintaksis.", "Ishlash paytida to‘xtadimi — bajarilish xatosi (nomiga qarang).", "Ishladi, natija xato — mantiqiy."])],
    [PY("x = 1\na = 4\nb = 5\nif a > 0:\n    if b < 3:\n        x = 2\n    else:\n        x = a\nprint(x)", d="medium"),
     PY("x = 0\nfor i in range(5):\n    if i % 2 == 0:\n        continue\n    x += i\nprint(x)"),
     code_q(SQ("Dastur qanday xato beradi?", "NameError (aniqlanmagan nom)", ["SyntaxError", "ZeroDivisionError", "xato bermaydi"], "summa o‘zgaruvchisi yaratilmagan.", "medium"),
            "s = 5\nprint(summa)"),
     code_q(SQ("Dastur qanday xato beradi?", "TypeError (satr va son qo‘shilmaydi)", ["NameError", "IndexError", "xato bermaydi"], "'5' + 3 — tur mos emas.", "medium"), "x = '5' + 3\nprint(x)"),
     code_q(SQ("Dastur qanday xato beradi?", "SyntaxError (« : » yo‘q)", ["ZeroDivisionError", "TypeError", "xato bermaydi"], "if satri oxirida ikki nuqta shart.", "easy"),
            "x = 5\nif x > 3\n    print(x)"),
     code_q(SQ("Dastur qanday xato beradi?", "IndexError (indeks chegaradan tashqarida)", ["NameError", "SyntaxError", "xato bermaydi"], "Ro‘yxatda 3 element: indekslar 0, 1, 2.", "medium"),
            "a = [1, 2, 3]\nprint(a[3])"),
     SQ("Dastur ishlaydi, lekin natija noto‘g‘ri. Bu qanday xato?", "mantiqiy xato", ["sintaksis xatosi", "bajarilish xatosi", "xato emas"], "Algoritm xato.", "easy"),
     PY("s = 0\nfor i in range(1, 5):\n    s += i\nprint(s)", d="easy"),
     code_q(SQ("1 dan 10 gacha (10 ham) yig‘indini topish kerak edi, dastur 45 chiqardi. Xato qayerda?", "range(1, 10) — 10 kirmaydi, range(1, 11) bo‘lishi kerak",
               ["s = 0 noto‘g‘ri", "print noto‘g‘ri", "xato yo‘q"], "range oxiri kirmaydi — mantiqiy xato.", "medium"), "s = 0\nfor i in range(1, 10):\n    s += i\nprint(s)"),
     PY("x = 10\nif x > 5:\n    x -= 3\nif x > 5:\n    x -= 3\nprint(x)", d="easy"),
     code_q(SQ("Dastur qanday xato beradi?", "IndentationError (chekinish xatosi)", ["NameError", "TypeError", "xato bermaydi"], "if tanasi chekinish bilan yozilishi kerak.", "easy"),
            "x = 3\nif x > 1:\nprint(x)")])

ATT = {
    # 614 (Attestatsiya 2022)
    "5.1.01": A("Attestatsiya, 2022", 0, O("Kompyuter operatsion tizimlarini yozish uchun mo‘ljallangan til qaysi (bitta harf)?", "C",
                                           ["Unix va Linux yadrosi C tilida yozilgan.", "Javob: C."], "easy", hint="Til nomini kiriting")),
    # 613 (Attestatsiya 2022)
    "5.1.02": A("Attestatsiya, 2022", 0, SQ("Nuqtalar o‘rniga to‘g‘ri javobni qo‘ying. … dasturlash tilida yozilgan dastur kodlarini to‘laligicha o‘qib, mashina kodiga tarjima qiladi "
                                            "va tarjima natijalarini bajariladigan yaxlit bitta faylga yig‘adi.", "kompilyator", ["interpretator", "otladchik", "muharrir"],
                                            "To‘liq tarjima va bitta fayl — kompilyator.", "medium")),
    # 18113 (Attestatsiya 2022-03) — «Aliyev Vali» → «Valiyev Ali»
    "5.1.03": A("Attestatsiya, 2022-mart", 0, code_q(SQ("«Aliyev Vali» satrini «Valiyev Ali» ko‘rinishiga keltiradigan to‘g‘ri dastur qaysi?",
                                                         "f, i = s.split()\nprint(i + 'yev', f[:-3])", ["f, i = s.split()\nprint(f, i)", "f, i = s.split()\nprint(i, f)",
                                                                                                         "print(s[::-1])"],
                                                         "Familiya «Aliyev» dan ism — «Ali» (oxirgi 3 harfsiz), ismdan familiya — «Vali» + «yev».", "hard"), "s = 'Aliyev Vali'")),
    # 18114 (Attestatsiya 2022-03)
    "5.1.04": A("Attestatsiya, 2022-mart", 0, code_q(SQ("Musbat butun son berilgan. Uning o‘nliklar xonasidagi raqamini qaysi ifoda aniqlaydi?", "n // 10 % 10", ["n % 10", "n // 10", "n % 100 // 100"],
                                                         "// 10 oxirgi raqamni tashlaydi, % 10 — o‘nliklarni oladi.", "medium"), "n = int(input())")),
    "5.1.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("Dastur yozish, ishga tushirish va xatolarni qidirish vositalarini birlashtirgan dastur qanday ataladi?",
                                                       "integrallashgan dasturlash muhiti (IDE)", ["operatsion tizim", "kompyuter virusi", "matn hujjati"], "IDE.", "easy")),
    # 678/18570 (Attestatsiya 2022) — kod to'liq shaklda
    "5.1.06": A("Attestatsiya, 2022", 0, PY("x = 1\na = 4\nb = 5\nif a > 0:\n    if b > 3:\n        x = a\n    else:\n        x = b\nprint(x)", d="medium")),
}

if __name__ == "__main__":
    yoz("5.1", [(f"5.1.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06], 1)], ATT)

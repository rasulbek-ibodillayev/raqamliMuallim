"""5.1 Dasturlash asoslari — moslashtirish va ko'p javobli savollar (kod natijalari ishga tushirib olinadi)."""
from savol_kod import py
from savol_xil_yordam import K, KX, M, add

TYPES = ["print(type(7 / 2).__name__)", "print(type(7 // 2).__name__)", "print(type('7').__name__)",
         "print(type(7 > 2).__name__)", "print(type([7]).__name__)"]
EXPR = ["print(17 // 5)", "print(17 % 5)", "print(2 ** 5)", "print(17 / 5)", "print(-17 // 5)"]
LOGIC = ["print(5 > 3 and 2 > 4)", "print(5 > 3 or 2 > 4)", "print(not 5 > 3)", "print(5 > 3 and not 2 > 4)",
         "print(3 == 3.0)", "print('a' < 'b' < 'c')"]
ERRS = [("print(x)", "NameError"), ("print(1 / 0)", "ZeroDivisionError"), ("print(int('abc'))", "ValueError"),
        ("print('5' + 5)", "TypeError"), ("a = [1, 2]\nprint(a[5])", "IndexError")]
for c, e in ERRS:
    assert py(c) == e, (c, py(c))

QS = {
    "5.1.01": [
        M(0, "Dasturlash tilini u ko‘proq ishlatiladigan soha bilan moslashtiring.", [
            ("Python", "ma’lumotlar tahlili va sun’iy intellekt"), ("JavaScript", "veb-sahifalarni jonlantirish (brauzerda)"),
            ("SQL", "ma’lumotlar bazasiga so‘rovlar"), ("Assembler", "mashina buyruqlariga yaqin past darajali dasturlash"),
            ("Scratch", "bolalarga bloklar bilan dasturlashni o‘rgatish")],
            ["Har til qaysi vazifalar uchun yaratilganini eslang.", "SQL — bazalar, JavaScript — brauzer, Assembler — past daraja."]),
        K(0, "Qaysilari yuqori darajali dasturlash tillari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Python", "Java", "Pascal", "mashina kodi", "Assembler"], [0, 1, 2],
          ["Yuqori darajali til inson tiliga yaqin.", "Mashina kodi va Assembler — past darajali."], difficulty="easy"),
    ],
    "5.1.02": [
        M(0, "Tarjimon turini tavsifi bilan moslashtiring.", [
            ("kompilyator", "butun dasturni oldindan mashina kodiga o‘girib, bajariladigan fayl yaratadi"),
            ("interpretator", "dasturni satrma-satr o‘qib, darhol bajaradi"),
            ("assembler (tarjimon)", "assembler tilidagi buyruqlarni mashina kodiga o‘giradi")],
            ["Tarjima qachon va qanday bo‘lakda bajarilishiga qarang.", "Kompilyator — hammasini oldindan, interpretator — satrma-satr."]),
        K(0, "Interpretator haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["dasturni satrma-satr bajaradi", "Python odatda interpretator bilan ishlaydi", "xato satrga yetganda dastur to‘xtaydi",
           "alohida .exe fayl yaratadi", "dasturni faqat bir marta tarjima qilib saqlab qo‘yadi"], [0, 1, 2],
          ["Interpretator kodni o‘qish bilan birga bajaradi.", ".exe yaratish — kompilyatorning ishi."]),
    ],
    "5.1.03": [
        M(0, "Python kodini u chiqaradigan tur nomi bilan moslashtiring.", [(c, py(c)) for c in TYPES],
          ["/ — har doim float, // — butun bo‘lish (int).", "Taqqoslash natijasi — bool, qo‘shtirnoq — str, kvadrat qavs — list."]),
        KX(0, "Qaysi o‘zgaruvchi nomlari Python da to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("summa_1", True), ("_x", True), ("Ism", True), ("1son", False), ("for", False), ("my-var", False)],
           ["Nom harf yoki _ bilan boshlanadi, faqat harf, raqam va _ dan iborat.", "for — kalit so‘z, «-» belgisi mumkin emas."]),
    ],
    "5.1.04": [
        M(0, "Python kodini natijasi bilan moslashtiring.", [(c, py(c)) for c in EXPR],
          ["// — butun qism (pastga yaxlitlash), % — qoldiq, ** — daraja.", "-17 // 5 = -4, chunki pastga yaxlitlanadi."]),
        KX(0, "Qaysi kodlar True chiqaradi? Barcha to‘g‘ri javoblarni belgilang.", [(c, py(c) == "True") for c in LOGIC],
           ["Avval taqqoslashlar, keyin not, and, or.", "; ".join(f"{c[6:-1]} → {py(c)}" for c in LOGIC) + "."]),
    ],
    "5.1.05": [
        M(0, "Dasturlash muhitini (IDE yoki muharrirni) ta’rifi bilan moslashtiring.", [
            ("IDLE", "Python bilan birga o‘rnatiladigan sodda muhit"), ("PyCharm", "Python uchun to‘liq IDE (JetBrains)"),
            ("Visual Studio Code", "kengaytmalar bilan ko‘p tilni qo‘llovchi muharrir"),
            ("Jupyter Notebook", "kodni katakchalarda bajaradigan interaktiv daftar")],
            ["Har muhit kim tomonidan va nima uchun ishlatilishini eslang.", "Jupyter — katakchalar, IDLE — Python bilan keladi."]),
        K(0, "IDE (integratsiyalashgan muhit) odatda nimalarni o‘z ichiga oladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["kod muharriri", "tarjimon yoki kompilyatorni ishga tushirish", "otladchik (debugger)", "antivirus", "matn protsessori (Word)"],
          [0, 1, 2],
          ["IDE — dasturchi uchun barcha kerakli vositalar bir joyda.", "Antivirus va Word — boshqa dasturlar."]),
    ],
    "5.1.06": [
        M(0, "Python kodini u beradigan xato bilan moslashtiring.", [(c.replace("\n", "; "), e) for c, e in ERRS],
          ["Xato nomi uning sababini bildiradi.", "Name — nom yo‘q; ZeroDivision — 0 ga bo‘lish; Type — tur mos emas; Index — indeks yo‘q."]),
        K(0, "Qaysilari sintaktik xato (SyntaxError) beradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["print('salom'", "if x > 0 print(x)", "x = = 5", "print(1 / 0)", "print(y)"], [0, 1, 2],
          ["Sintaktik xato — kod yozilish qoidasining buzilishi (ishga tushmasdan aniqlanadi).",
           "1 / 0 va noma’lum y — bajarilish paytidagi xatolar."]),
    ],
}

for _c in ["print('salom'", "if x > 0 print(x)", "x = = 5"]:
    assert py(_c) == "SyntaxError", _c

if __name__ == "__main__":
    add("5.1", QS)

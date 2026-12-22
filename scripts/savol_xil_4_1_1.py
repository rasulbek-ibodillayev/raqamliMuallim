"""4.1.1 Modellashtirish — moslashtirish va ko'p javobli savollar."""
from itertools import permutations

from savol_xil_yordam import K, KX, M, add

# 04: mantiqiy jumboq — yagona yechim dastur bilan tekshiriladi
PEOPLE = ("Ali", "Vali", "Soli", "Gani")
JOBS = ("shifokor", "muhandis", "o‘qituvchi", "dasturchi")
RULES = [("Ali shifokor ham, dasturchi ham emas", lambda p: p["Ali"] not in ("shifokor", "dasturchi")),
         ("Vali o‘qituvchi", lambda p: p["Vali"] == "o‘qituvchi"),
         ("Soli dasturchi emas", lambda p: p["Soli"] != "dasturchi")]
SOLS = [dict(zip(PEOPLE, perm)) for perm in permutations(JOBS) if all(f(dict(zip(PEOPLE, perm))) for _t, f in RULES)]
assert len(SOLS) == 1, SOLS
SOL = SOLS[0]

DIST = {("A", "B"): 5, ("A", "C"): 3, ("B", "C"): 4, ("B", "D"): 2, ("C", "D"): 7}


def d(a, b):
    return DIST.get((a, b)) or DIST.get((b, a))


ROUTES = ["A–B–D", "A–C–D", "A–C–B–D", "A–B–C–D"]
LEN = {r: sum(d(x, y) for x, y in zip(r.split("–"), r.split("–")[1:])) for r in ROUTES}
assert len(set(LEN.values())) == len(LEN)
TABLE = "; ".join(f"{a}–{b} = {v} km" for (a, b), v in DIST.items())

QS = {
    "4.1.1.01": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("model", "originalning muhim xossalarini aks ettiruvchi soddalashtirilgan o‘rinbosar"),
            ("original (prototip)", "model yaratilayotgan real obyekt"),
            ("modellashtirish", "model yaratish va u orqali obyektni o‘rganish"),
            ("formallashtirish", "modelni rasmiy til (formula, jadval, dastur) bilan ifodalash")],
            ["Har atama nimani bildirishini ajrating.", "Original — real obyekt; model — uning o‘rinbosari; modellashtirish — jarayon."]),
        K(0, "Qaysilari model bo‘la oladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["globus", "shahar xaritasi", "samolyot maketi", "haqiqiy samolyot", "Oy (osmondagi)"], [0, 1, 2],
          ["Model — real obyektning o‘rinbosari.", "Haqiqiy samolyot va Oy — originallar."], difficulty="easy"),
    ],
    "4.1.1.02": [
        M(0, "Modelni turi bilan moslashtiring.", [
            ("binoning maketi", "moddiy (natura) model"), ("fizik formula", "matematik model"),
            ("obyektning og‘zaki tavsifi", "verbal (so‘zli) model"), ("dars jadvali", "jadvalli model"),
            ("metro sxemasi", "grafik model")],
            ["Model qanday ko‘rinishda ifodalanganiga qarang.", "Maket — moddiy, formula — matematik, so‘z — verbal."]),
        K(0, "Qaysilari axborot (nomoddiy) modellar? Barcha to‘g‘ri javoblarni belgilang.",
          ["formula", "chizma", "jadval", "o‘yinchoq mashina", "anatomik mulyaj"], [0, 1, 2],
          ["Axborot modeli — belgilar, rasmlar, formulalar bilan ifodalanadi.", "O‘yinchoq va mulyaj — moddiy modellar."]),
    ],
    "4.1.1.03": [
        M(0, "Masala yechish bosqichini tartib raqami bilan moslashtiring.", [
            ("masalaning qo‘yilishi", "1"), ("matematik model tuzish", "2"), ("algoritm tuzish", "3"),
            ("dastur yozish", "4"), ("sinash va sozlash (otladka)", "5")],
            ["Avval nima qilish kerakligini aniqlang, so‘ng modelni, keyin algoritmni.", "Dastur yozilgach — sinash."]),
        K(0, "Sinash va sozlash (otladka) bosqichida nima qilinadi? Barcha to‘g‘ri javoblarni belgilang.",
          ["dastur test ma’lumotlarida ishga tushiriladi", "xatolar topiladi", "xatolar tuzatiladi",
           "masala sharti tuziladi", "matematik model tanlanadi"], [0, 1, 2],
          ["Otladka — tayyor dasturni tekshirish.", "Masala sharti va model — oldingi bosqichlar."]),
    ],
    "4.1.1.04": [
        M(0, f"{len(PEOPLE)} kishi — {', '.join(PEOPLE)} — har biri boshqa kasb egasi ({', '.join(JOBS)}). "
             f"Shartlar: {'; '.join(t for t, _f in RULES)}. Kishini uning kasbi bilan moslashtiring.",
          [(p, SOL[p]) for p in PEOPLE],
          ["Jadval tuzing: qatorlar — kishilar, ustunlar — kasblar; shartga zid kataklarni chizing.",
           "Har qatorda va ustunda bittadan mos katak qolguncha davom eting."]),
        KX(0, f"Shaharlar orasidagi yo‘llar: {TABLE}. Qaysi yo‘nalishlarning uzunligi 10 km dan oshmaydi? "
              "Barcha to‘g‘ri javoblarni belgilang.", [(r, LEN[r] <= 10) for r in ROUTES],
           ["Har yo‘nalish uchun qirralar uzunliklarini qo‘shing.",
            "; ".join(f"{r} = {LEN[r]}" for r in ROUTES) + "."]),
    ],
    "4.1.1.05": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("kompyuter eksperimenti", "kompyuter modelida tajriba o‘tkazish"),
            ("model adekvatligi", "model real obyektga yetarli darajada mosligi"),
            ("imitatsion model", "jarayonni vaqt bo‘yicha qadamma-qadam takrorlash"),
            ("parametr", "modelda o‘zgartirib ko‘riladigan kattalik")],
            ["Har atamaning mohiyatini eslang.", "Adekvatlik — mos kelish; imitatsiya — jarayonni takrorlash."]),
        K(0, "Kompyuter eksperimentining afzalliklari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["xavfli tajribalarni xavfsiz o‘tkazish mumkin", "arzonroq", "parametrlarni tez o‘zgartirib ko‘rish mumkin",
           "natija har doim real tajribadan aniqroq", "model tuzish shart emas"], [0, 1, 2],
          ["Kompyuter eksperimenti modelga tayanadi.", "Model soddalashtirilgan, shuning uchun natija har doim aniqroq emas."]),
    ],
}

if __name__ == "__main__":
    add("4.1.1", QS)

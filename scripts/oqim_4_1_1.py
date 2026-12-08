"""4.1.1 «Modellashtirish» dars oqimi: app/content/oqim/4.1.1.json.

Mavzu bo'yicha haqiqiy savol bitta (19238 — qutilar jumbog'i, shart to'liq emas); qolgan darslar «Attestatsiyaga o'xshash
savol» bilan. Bilim turlari qisqa; 4.1.1.04 (jadvalli modellar) — jumboqlar to'liq sanab chiqish bilan yechiladi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_4_1_1.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

t01 = bilim("Model va modellashtirish",
            "Model — real obyekt (original) ning o‘rganish maqsadi uchun muhim xossalarini aks ettiruvchi soddalashtirilgan o‘rinbosari. "
            "Modellashtirish — model yaratish va u orqali originalni o‘rganish. Bitta obyektning maqsadga qarab turli modellari bo‘ladi "
            "(odamning bo‘yi-vazni jadvali — shifokor uchun, portreti — rassom uchun). Model hech qachon originalning hamma xossalarini "
            "aks ettirmaydi. Misollar: globus — Yer modeli, xarita, chizma, formula, maket.",
            Q("Globus nimaning modeli?", ["Yer sharining", "Quyoshning", "Oyning", "osmonning"], 0, "To‘g‘ri: globus — Yerning moddiy modeli."),
            ["«O‘rinbosar, soddalashtirilgan nusxa» — model.", "Original — o‘rganilayotgan real obyekt.", "Model maqsadga bog‘liq va originalning faqat muhim xossalarini oladi."],
            [SQ("Model nima?", "originalning muhim xossalarini aks ettiruvchi soddalashtirilgan o‘rinbosar", ["originalning aynan nusxasi", "faqat kompyuter dasturi", "har qanday rasm"],
                "Model — soddalashtirilgan o‘rinbosar."),
             SQ("Modellashtirish deganda nima tushuniladi?", "model yaratish va u orqali obyektni o‘rganish", ["obyektni buzib tashlash", "faqat chizma chizish", "dastur yozish"],
                "Model qurish + tadqiq qilish."),
             SQ("O‘rganilayotgan real obyekt qanday ataladi?", "original", ["model", "maket", "nusxa"], "Original — asl obyekt."),
             SQ("Bitta obyektning nechta modeli bo‘lishi mumkin?", "maqsadga qarab bir nechta", ["faqat bitta", "faqat ikkita", "umuman bo‘lmaydi"], "Maqsad — model tanlovi."),
             SQ("Qaysi biri model emas?", "haqiqiy daraxt", ["daraxt rasmi", "daraxt maketi", "daraxtning botanik tavsifi"], "Haqiqiy daraxt — original."),
             SQ("Xarita qaysi obyektning modeli?", "joy (hudud) ning", ["ob-havoning", "kitobning", "odamning"], "Xarita — hudud modeli."),
             SQ("Model originalning hamma xossalarini aks ettiradimi?", "yo‘q, faqat maqsad uchun muhimlarini", ["ha, hammasini", "faqat rangini", "faqat o‘lchamini"], "Soddalashtirish."),
             SQ("Samolyot maketi qanday model?", "moddiy (natural) model", ["axborot modeli", "matematik model", "so‘zli model"], "Maket — moddiy."),
             SQ("s = v · t formulasi qanday model?", "matematik (axborot) model", ["moddiy model", "maket", "original"], "Formula — matematik model."),
             SQ("Modelni yaratishdan asosiy maqsad nima?", "originalni o‘rganish, bashorat qilish yoki boshqarish", ["originalni yo‘q qilish", "faqat bezatish", "vaqt o‘tkazish"],
                "Model — bilish vositasi."),
             SQ("Shifokor uchun bemorning qaysi modeli muhim?", "tahlillar va o‘lchovlar jadvali", ["portreti", "kiyimining rangi", "ovozi yozuvi"], "Maqsadga mos model.")])

t02 = bilim("Model turlari",
            "Tabiatiga ko‘ra: moddiy (natural — maket, globus, qo‘g‘irchoq) va axborot (obyekt haqidagi ma’lumot — tavsif, jadval, formula, "
            "chizma, dastur). Axborot modellari ifodalanishiga ko‘ra: verbal (so‘zli), grafik (chizma, xarita, graf, diagramma), jadvalli, "
            "matematik (formula), kompyuter modeli. Vaqtga bog‘liqligiga ko‘ra: statik (bir paytdagi holat) va dinamik (vaqt bo‘yicha o‘zgarish). "
            "Imitatsion model — jarayonni kompyuterda takrorlab sinash.",
            Q("Jadval ko‘rinishidagi dars jadvali qanday model?", ["axborot (jadvalli) model", "moddiy model", "natural model", "dinamik maket"], 0,
              "To‘g‘ri: jadval — axborot modeli."),
            ["Qo‘l bilan ushlab bo‘ladimi — moddiy; ma’lumot — axborot.", "Ko‘rinish: so‘z, rasm/graf, jadval, formula.", "Vaqt bo‘yicha o‘zgaradimi — dinamik, yo‘q — statik."],
            [SQ("Qaysi model moddiy?", "binoning maketi", ["binoning chizmasi", "bino haqidagi matn", "bino hisob-kitobi formulasi"], "Maket — moddiy."),
             SQ("Qaysi model verbal (so‘zli)?", "obyektning og‘zaki yoki yozma tavsifi", ["chizma", "formula", "maket"], "Verbal — so‘z bilan."),
             SQ("Graf qanday model?", "grafik axborot modeli", ["moddiy model", "verbal model", "natural model"], "Graf — grafik."),
             SQ("Ob-havo xaritasi qanday model?", "grafik axborot modeli", ["moddiy model", "statik maket", "verbal model"], "Xarita — grafik."),
             SQ("Vaqt bo‘yicha o‘zgarishni aks ettiruvchi model qanday ataladi?", "dinamik", ["statik", "moddiy", "verbal"], "Dinamik — vaqtga bog‘liq."),
             SQ("Sinf o‘quvchilarining bo‘y uzunliklari jadvali qanday model?", "statik jadvalli model", ["dinamik moddiy model", "verbal dinamik model", "maket"],
                "Bir paytdagi holat — statik.", "medium"),
             SQ("Kompyuterda jarayonni takrorlab sinash uchun qaysi model ishlatiladi?", "imitatsion model", ["verbal model", "moddiy maket", "globus"], "Imitatsiya — takrorlash."),
             SQ("Qaysi model matematik?", "y = 2x + 3 formulasi", ["avtomobil o‘yinchog‘i", "she’r", "rasm"], "Formula — matematik."),
             SQ("Qo‘g‘irchoq odamning qanday modeli?", "moddiy model", ["axborot modeli", "matematik model", "jadvalli model"], "Ushlab bo‘ladi — moddiy."),
             SQ("Diagramma qaysi turga kiradi?", "grafik axborot modeli", ["verbal model", "moddiy model", "imitatsion maket"], "Diagramma — grafik."),
             SQ("Kompyuter o‘yinidagi uchish simulyatori qanday model?", "kompyuter (imitatsion) modeli", ["moddiy maket", "verbal tavsif", "statik jadval"], "Simulyator — imitatsiya.")])

t03 = bilim("Masala yechish bosqichlari",
            "Kompyuterda masala yechish bosqichlari: 1) masalaning qo‘yilishi (nima berilgan, nima topiladi); 2) model qurish (matematik yoki "
            "axborot modeli); 3) algoritm tuzish; 4) dasturlash (algoritmni dasturlash tilida yozish); 5) sinash va sozlash (testlash, "
            "xatolarni tuzatish — otladka); 6) natijalarni tahlil qilish. Natija noto‘g‘ri chiqsa — oldingi bosqichlarga qaytiladi (model yoki algoritm aniqlanadi).",
            Q("Model qurilgandan keyingi bosqich qaysi?", ["algoritm tuzish", "natijani tahlil qilish", "masalani qo‘yish", "kompyuterni yoqish"], 0, "To‘g‘ri: model → algoritm → dastur."),
            ["Tartibni eslang: qo‘yilish → model → algoritm → dastur → sinash → tahlil.", "«Xatolarni tuzatish» — sinash (otladka) bosqichi.", "Natija yomon bo‘lsa — modelga qaytish."],
            [SQ("Masala yechishning birinchi bosqichi qaysi?", "masalaning qo‘yilishi", ["dasturlash", "algoritm tuzish", "natija tahlili"], "Avval nima berilgan va nima topilishini aniqlaymiz."),
             SQ("Dastur xatolarini topish va tuzatish bosqichi qanday ataladi?", "sinash va sozlash (otladka)", ["modellashtirish", "masalaning qo‘yilishi", "algoritmlash"], "Testlash."),
             SQ("Algoritmni dasturlash tilida yozish qaysi bosqich?", "dasturlash", ["model qurish", "natija tahlili", "masala qo‘yilishi"], "Kodlash."),
             SQ("Bosqichlar to‘g‘ri tartibda berilgan qatorni toping.", "qo‘yilish, model, algoritm, dastur, sinash, tahlil", ["algoritm, model, dastur, qo‘yilish, tahlil, sinash",
                                                                                                                         "dastur, algoritm, model, sinash, qo‘yilish, tahlil",
                                                                                                                         "model, qo‘yilish, dastur, algoritm, tahlil, sinash"], "Mantiqiy ketma-ketlik.", "medium"),
             SQ("Natijalar real holatga mos kelmasa nima qilinadi?", "model yoki algoritm qayta ko‘rib chiqiladi", ["natija o‘zgartirib yoziladi", "kompyuter almashtiriladi",
                                                                                                                 "masala tashlab yuboriladi"], "Oldingi bosqichga qaytish."),
             SQ("Test (sinov) ma’lumotlari nima uchun kerak?", "dastur to‘g‘ri ishlashini tekshirish uchun", ["dasturni chiroyli qilish uchun", "kompyuterni tezlatish uchun",
                                                                                                           "faylni arxivlash uchun"], "Javobi oldindan ma’lum misollar."),
             SQ("«Nima berilgan va nimani topish kerak» qaysi bosqichda aniqlanadi?", "masalaning qo‘yilishida", ["dasturlashda", "sinashda", "tahlilda"], "Shart tahlili."),
             SQ("Algoritm tuzishdan oldin qaysi bosqich bajariladi?", "model qurish", ["dasturlash", "sinash", "natija tahlili"], "Model → algoritm."),
             SQ("Natijalar tahlili qaysi bosqichdan keyin?", "sinash va sozlashdan keyin", ["masala qo‘yilishidan oldin", "model qurishdan oldin", "dasturlashdan oldin"], "Oxirgi bosqich."),
             SQ("Otladka so‘zining ma’nosi qaysi?", "dasturni sozlash, xatolarni tuzatish", ["dasturni o‘chirish", "dasturni sotish", "model chizish"], "Debugging."),
             SQ("Qaysi bosqichda matematik formula yoki jadval tuziladi?", "model qurishda", ["dasturlashda", "sinashda", "tahlilda"], "Model — formula/jadval.")])

# ================= 4.1.1.04 — jadvalli modellar: jumboqlar =================


def puzzle(people, things, rules, ask_person, d="medium", how=""):
    sols = [dict(zip(people, p)) for p in itertools.permutations(things) if all(r(dict(zip(people, p))) for r, _ in rules)]
    assert len(sols) == 1, sols
    s = sols[0]
    right = s[ask_person]
    return SQ(f"{how}Shartlar: " + "; ".join(t for _, t in rules) + f". {ask_person} — qaysi?", right, [x for x in things if x != right][:3],
              "Jadval tuzamiz (qatorlar — " + ", ".join(people) + "; ustunlar — variantlar) va shartlarga zid kataklarni o‘chiramiz. Yagona yechim: "
              + ", ".join(f"{k} — {v}" for k, v in s.items()) + ".", d)


def pos_puzzle(items, rules, ask, d="medium"):
    """items qatorda 1..n o'rinda; rules — o'rinlar haqida."""
    n = len(items)
    sols = [dict(zip(items, p)) for p in itertools.permutations(range(1, n + 1)) if all(r(dict(zip(items, p))) for r, _ in rules)]
    assert len(sols) == 1, sols
    s = sols[0]
    return O(f"{n} ta qutiga chapdan o‘ngga 1 dan {n} gacha raqam berilgan; har birida bittadan narsa: {', '.join(items)}. Shartlar: "
             + "; ".join(t for _, t in rules) + f". {ask} nechanchi qutida?", s[ask],
             ["Barcha joylashuvlarni shartlar bilan tekshiramiz.", "Yagona joylashuv: " + ", ".join(f"{k} — {v}" for k, v in sorted(s.items(), key=lambda x: x[1])) + "."], d)


def q_cost(table, start, end, d="medium"):
    names = list(table)
    best = None
    for k in range(0, len(names) - 1):
        for mid in itertools.permutations([x for x in names if x not in (start, end)], k):
            path = [start, *mid, end]
            if all(table[a].get(b) for a, b in zip(path, path[1:])):
                c = sum(table[a][b] for a, b in zip(path, path[1:]))
                if best is None or c < best[0]:
                    best = (c, path)
    rows = "; ".join(f"{a}–{b}: {w}" for a in names for b, w in table[a].items() if a < b)
    return O(f"Jadvalda shaharlar orasidagi yo‘llar uzunligi (km) berilgan (bo‘sh juftlik — yo‘l yo‘q): {rows}. {start} dan {end} ga eng qisqa yo‘l uzunligi?", best[0],
             ["Mumkin yo‘nalishlarni sanab, uzunliklarini qo‘shamiz.", f"Eng qisqasi: {'–'.join(best[1])} = {best[0]} km."], d)


def sym(edges):
    t = {}
    for (a, b), w in edges.items():
        t.setdefault(a, {})[b] = w
        t.setdefault(b, {})[a] = w
    return dict(sorted(t.items()))


t04 = tur("Jadvalli modellar: mantiqiy jumboqlar va masofalar jadvali", "hisob", [
    T("Jadval — eng qulay model",
      "Moslik jumbog‘ida (kim qaysi kasbda, qaysi narsa qaysi qutida) jadval tuzing: qatorlar — kishilar, ustunlar — variantlar. Har "
      "shartga zid katakka «−» qo‘ying; qatorda bitta bo‘sh katak qolsa — u javob, ustunning boshqa kataklari «−». Masofalar jadvalida "
      "(qatorda ham, ustunda ham shaharlar) katak — ikki shahar orasidagi yo‘l; eng qisqa yo‘l uchun oraliq shaharlar orqali yo‘llarni ham "
      "qo‘shib solishtiring. Testda tez yo‘l: eng ko‘p cheklangan qatordan boshlang."),
    TB("Moslik jadvali (namuna)", ["", "Qizil", "Sariq", "Yashil"], [["Kitob", "−", "+", "−"], ["Daftar", "−", "−", "+"], ["Qalam", "+", "−", "−"]]),
    Q("A–B: 5, B–C: 3, A–C: 10. A dan C ga eng qisqa yo‘l?", ["8", "10", "5", "13"], 0, "To‘g‘ri: A–B–C = 5 + 3 = 8 < 10."),
], [M("Moslik jadvali", ["Jadval tuzing.", "Har shart bo‘yicha zid kataklarni o‘chiring.", "Yagona qolgan katak — javob."]),
    M("Masofalar", ["To‘g‘ridan yo‘l uzunligini yozing.", "Bitta va ikkita oraliq shahar orqali yo‘llarni hisoblang.", "Eng kichigini tanlang."])],
    [puzzle(["Ali", "Vali", "Soli"], ["shifokor", "muhandis", "o‘qituvchi"],
            [(lambda s: s["Ali"] != "shifokor", "Ali shifokor emas"), (lambda s: s["Vali"] not in ("shifokor", "muhandis"), "Vali shifokor ham, muhandis ham emas")], "Ali"),
     puzzle(["Kitob", "Daftar", "Qalam"], ["qizil quti", "sariq quti", "yashil quti"],
            [(lambda s: s["Kitob"] != "qizil quti", "kitob qizil qutida emas"), (lambda s: s["Qalam"] == "qizil quti", "qalam qizil qutida"),
             (lambda s: s["Daftar"] != "sariq quti", "daftar sariq qutida emas")], "Kitob", "easy"),
     puzzle(["Anvar", "Bobur", "Doston", "Elyor"], ["futbol", "shaxmat", "suzish", "tennis"],
            [(lambda s: s["Anvar"] not in ("futbol", "shaxmat"), "Anvar futbol va shaxmat bilan shug‘ullanmaydi"), (lambda s: s["Bobur"] == "shaxmat", "Bobur — shaxmatchi"),
             (lambda s: s["Doston"] not in ("futbol", "tennis"), "Doston futbol va tennis o‘ynamaydi")], "Elyor", "hard"),
     pos_puzzle(["kitob", "daftar", "qalam"], [(lambda s: s["kitob"] > 1, "kitob 1-qutida emas"), (lambda s: s["qalam"] > s["kitob"], "qalam kitobdan o‘ngda")], "daftar"),
     pos_puzzle(["olma", "nok", "anor", "uzum"], [(lambda s: s["olma"] == 2, "olma 2-qutida"), (lambda s: s["uzum"] < s["olma"], "uzum olmadan chapda"),
                                                  (lambda s: s["anor"] != 4, "anor oxirgi qutida emas")], "nok", "medium"),
     q_cost(sym({("A", "B"): 4, ("B", "C"): 3, ("A", "C"): 9, ("C", "D"): 2, ("B", "D"): 7}), "A", "D"),
     q_cost(sym({("A", "B"): 2, ("A", "C"): 5, ("B", "C"): 1, ("C", "D"): 4, ("B", "E"): 8, ("D", "E"): 1}), "A", "E", "hard"),
     q_cost(sym({("A", "B"): 6, ("A", "C"): 2, ("C", "B"): 3, ("B", "D"): 2, ("C", "D"): 7}), "A", "D"),
     puzzle(["Lola", "Malika", "Nigora"], ["informatika", "fizika", "kimyo"],
            [(lambda s: s["Lola"] != "fizika", "Lola fizika o‘qituvchisi emas"), (lambda s: s["Malika"] == "kimyo", "Malika — kimyo o‘qituvchisi")], "Lola", "easy"),
     q_cost(sym({("A", "B"): 3, ("B", "C"): 3, ("C", "D"): 3, ("A", "D"): 10, ("A", "C"): 7}), "A", "D", "easy"),
     pos_puzzle(["qizil", "sariq", "yashil"], [(lambda s: s["sariq"] == 1 or s["sariq"] == 3, "sariq quti chetda"), (lambda s: s["qizil"] < s["yashil"], "qizil yashildan chapda"),
                                              (lambda s: s["yashil"] != 3, "yashil oxirida emas")], "sariq")])

t05 = bilim("Kompyuter eksperimenti",
            "Kompyuter eksperimenti — real tajriba o‘rniga kompyuter modelida sinov o‘tkazish: xavfli, qimmat yoki imkonsiz tajribalar "
            "(yadro reaktori, avtohalokat, iqlim o‘zgarishi) uchun. Bosqichlari: model va dastur tayyorlash → test → parametrlarni o‘zgartirib "
            "tajribalar seriyasi → natijalarni tahlil. Model adekvat (realga mos) bo‘lishi kerak — tekshirish uchun natijalar real ma’lumotlar "
            "bilan solishtiriladi. Elektron jadvallarda «agar … bo‘lsa» tahlili ham kompyuter eksperimenti.",
            Q("Kompyuter eksperimenti qachon ayniqsa foydali?", ["real tajriba xavfli yoki qimmat bo‘lganda", "har doim keraksiz", "faqat o‘yin uchun", "faqat matn yozishda"], 0,
              "To‘g‘ri: xavfsiz va arzon sinov."),
            ["«Model ustida sinov» — kompyuter eksperimenti.", "Adekvatlik — model realga mosligi.", "Parametr o‘zgartirib natijani kuzatish — tajribalar seriyasi."],
            [SQ("Kompyuter eksperimenti nima?", "kompyuter modelida tajriba o‘tkazish", ["kompyuterni sindirish", "faqat dasturni yozish", "kompyuterni yig‘ish"], "Model ustida sinov."),
             SQ("Model adekvatligi nimani bildiradi?", "model real obyektga yetarli darajada mosligini", ["modelning rangini", "model hajmini", "dastur tezligini"], "Adekvat — mos."),
             SQ("Qaysi tajribani kompyuterda o‘tkazish maqsadga muvofiq?", "avtomobil to‘qnashuvini sinash", ["ruchkani yozib ko‘rish", "olma ta’mini bilish", "gulni hidlash"],
                "Xavfli va qimmat sinov."),
             SQ("Tajribalar seriyasida nima o‘zgartiriladi?", "model parametrlari", ["kompyuter rangi", "dastur nomi", "monitor o‘lchami"], "Parametr → natija."),
             SQ("Model natijalari real ma’lumotlardan keskin farq qilsa, bu nimani bildiradi?", "model adekvat emas", ["model ideal", "kompyuter buzilgan", "tajriba shart emas"],
                "Modelni aniqlashtirish kerak.", "medium"),
             SQ("Elektron jadvalda parametrni o‘zgartirib natijani kuzatish nima?", "kompyuter eksperimenti", ["formatlash", "arxivlash", "chop etish"], "«Agar … bo‘lsa» tahlili."),
             SQ("Kompyuter eksperimentining afzalligi qaysi?", "xavfsiz, tez va arzon", ["har doim aniq real natija", "kompyuter kerak emas", "model kerak emas"], "Asosiy afzallik."),
             SQ("Iqlim o‘zgarishini o‘rganish uchun qaysi usul qulay?", "kompyuter modellashtirish", ["natural tajriba", "qo‘lda chizish", "so‘rovnoma"], "Global jarayon — kompyuter modeli."),
             SQ("Kompyuter eksperimentidan oldin nima tayyorlanadi?", "model va dastur", ["printer", "maket", "qog‘oz"], "Model + dastur."),
             SQ("Imitatsion modellashtirishda nima qilinadi?", "jarayon kompyuterda qadam-baqadam takrorlanadi", ["obyekt yo‘q qilinadi", "faqat rasm chiziladi", "model kerak emas"],
                "Imitatsiya — takrorlash.", "medium"),
             SQ("Kompyuter eksperimenti natijalari qanday tahlil qilinadi?", "jadval va grafiklar ko‘rinishida", ["faqat og‘zaki", "umuman tahlil qilinmaydi", "faqat musiqa bilan"],
                "Natija — jadval/grafik.")])

ATT = {
    "4.1.1.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Qaysi juftlikda «original — model» to‘g‘ri berilgan?", "Yer — globus", ["globus — Yer", "maket — bino", "formula — harakat"],
                                                         "Avval original, keyin uning modeli.", "easy")),
    "4.1.1.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Qaysi model moddiy emas?", "harakat tenglamasi", ["kema maketi", "globus", "anatomik mulyaj"], "Tenglama — axborot modeli.")),
    "4.1.1.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("Kompyuterda masala yechishda «algoritm tuzish» qaysi bosqichdan keyin keladi?", "model qurishdan keyin",
                                                         ["dasturlashdan keyin", "sinashdan keyin", "natija tahlilidan keyin"], "Qo‘yilish → model → algoritm → dastur.")),
    # 19238 (Attestatsiya 2022) — shart to'ldirilgan
    "4.1.1.04": A("Attestatsiyaga o‘xshash savol", 0, pos_puzzle(["kitob", "daftar", "yozuv quroli"],
                                                                 [(lambda s: s["kitob"] > 1, "kitob 1-qutidan o‘ngda"), (lambda s: s["yozuv quroli"] > s["kitob"], "yozuv quroli kitobdan o‘ngda")],
                                                                 "kitob", "easy")),
    "4.1.1.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("Yadro reaktorida avariya oqibatlarini o‘rganish uchun qaysi usul to‘g‘ri?", "kompyuter eksperimenti",
                                                         ["real avariya uyushtirish", "faqat kitob o‘qish", "so‘rovnoma o‘tkazish"], "Xavfli tajriba — kompyuter modelida.")),
}

if __name__ == "__main__":
    yoz("4.1.1", [(f"4.1.1.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05], 1)], ATT)

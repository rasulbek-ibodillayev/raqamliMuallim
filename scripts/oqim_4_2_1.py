"""4.2.1 «Algoritmlar» dars oqimi: app/content/oqim/4.2.1.json.

Haqiqiy savol bitta (18352 — algoritm xossalari, 2026-04); qolganlari «Attestatsiyaga o'xshash savol». Ijrochi dasturlari,
dasturlar soni (dinamik dasturlash), ikkilik qidiruv va saralash qadamlari kod bilan hisoblanadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_4_2_1.py
"""
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

t01 = bilim("Algoritm va ijrochi",
            "Algoritm — maqsadga erishish uchun ijrochi bajaradigan aniq ko‘rsatmalar ketma-ketligi. Ijrochi — buyruqlarni bajaruvchi (odam, "
            "robot, kompyuter). Ijrochining buyruqlar tizimi (IBT) — u tushunadigan buyruqlar to‘plami; ijrochi faqat shu buyruqlarni "
            "bajaradi. Formal ijrochi buyruqni mazmunini tushunmasdan, aynan bajaradi (kompyuter). Muhit — ijrochi ishlaydigan sharoit. "
            "Algoritm so‘zi al-Xorazmiy nomidan kelib chiqqan.",
            Q("«Algoritm» so‘zi kimning nomidan kelib chiqqan?", ["Muhammad al-Xorazmiy", "Abu Rayhon Beruniy", "Ibn Sino", "Mirzo Ulug‘bek"], 0, "To‘g‘ri: al-Xorazmiy — Algoritmi."),
            ["«Ko‘rsatmalar ketma-ketligi» — algoritm.", "«Bajaruvchi» — ijrochi; «tushunadigan buyruqlari» — IBT.", "Formal ijro — mazmunni tushunmasdan."],
            [SQ("Ijrochining buyruqlar tizimi (IBT) nima?", "ijrochi bajara oladigan buyruqlar to‘plami", ["ijrochining rangi", "dastur nomi", "kompyuter turi"], "IBT — command set."),
             SQ("Qaysi biri ijrochi bo‘la oladi?", "robot", ["blok-sxema", "algoritm", "jadval"], "Ijrochi — bajaruvchi."),
             SQ("Kompyuter qanday ijrochi?", "formal ijrochi", ["noformal ijrochi", "ijrochi emas", "faqat inson boshqaradigan"], "Buyruqni aynan bajaradi."),
             SQ("Algoritm nima?", "maqsadga erishish uchun aniq ko‘rsatmalar ketma-ketligi", ["kompyuter qurilmasi", "fayl turi", "dasturlash tili"], "Ta’rif."),
             SQ("Ijrochiga IBT da yo‘q buyruq berilsa nima bo‘ladi?", "ijrochi uni bajara olmaydi (xato)", ["o‘zi o‘ylab bajaradi", "buyruqni o‘zgartiradi", "keyingisini o‘tkazib yuboradi"],
                "Faqat IBT dagi buyruqlar."),
             SQ("Ijrochi ishlaydigan sharoit qanday ataladi?", "muhit", ["dastur", "algoritm", "natija"], "Muhit — maydon, jadval va h.k."),
             SQ("Qaysi biri algoritm emas?", "tasodifiy harakatlar ro‘yxati", ["taom tayyorlash retsepti", "dastur", "ko‘paytirish qoidasi"], "Algoritm — aniq ketma-ketlik."),
             SQ("Dastur nima?", "dasturlash tilida yozilgan algoritm", ["ijrochining o‘zi", "kompyuter qurilmasi", "fayl kengaytmasi"], "Dastur — kompyuter uchun algoritm."),
             SQ("Formal ijro nimani bildiradi?", "buyruqlarni mazmunini tushunmasdan aynan bajarish", ["buyruqlarni o‘zgartirib bajarish", "bajarmaslik", "faqat bittasini bajarish"],
                "Formal — mexanik bajarish.", "medium"),
             SQ("Al-Xorazmiy qaysi sohada mashhur?", "matematika va astronomiya", ["tibbiyot", "she’riyat", "me’morchilik"], "«Al-jabr» — algebra."),
             SQ("Algoritm natijasi kim uchun?", "qo‘yilgan maqsad — masala yechimi uchun", ["faqat kompyuter uchun", "hech kim uchun", "faqat dasturchi uchun"], "Maqsad — natija.")])

t02 = bilim("Algoritm xossalari",
            "Algoritm xossalari: diskretlik — chekli sondagi alohida (oddiy) qadamlardan iborat; tushunarlilik — faqat ijrochi IBT dagi "
            "buyruqlar; aniqlik (determinizm) — har qadam bir ma’noli, bir xil boshlang‘ich ma’lumotda natija bir xil; natijaviylik — chekli "
            "qadamda natija beradi; ommaviylik — bir turdagi masalalar sinfi uchun yaroqli (har xil boshlang‘ich ma’lumotlar bilan). Bir "
            "masalaning bir nechta algoritmi bo‘lishi mumkin.",
            Q("«Chekli sondagi oddiy qadamlardan iborat» — qaysi xossa?", ["diskretlik", "ommaviylik", "natijaviylik", "tushunarlilik"], 0, "To‘g‘ri: diskret — alohida qadamlar."),
            ["Kalit so‘z: qadamlar — diskretlik; IBT — tushunarlilik; bir ma’noli — aniqlik.", "«Chekli vaqtda natija» — natijaviylik; «masalalar sinfi» — ommaviylik.",
             "Algoritm yagona bo‘lishi shart emas."],
            [SQ("«Algoritm bir turdagi masalalar sinfi uchun yaroqli» — qaysi xossa?", "ommaviylik", ["diskretlik", "aniqlik", "tushunarlilik"], "Har xil boshlang‘ich ma’lumotlar."),
             SQ("«Har bir buyruq ijrochi IBT da bo‘lishi kerak» — qaysi xossa?", "tushunarlilik", ["natijaviylik", "ommaviylik", "diskretlik"], "Ijrochi tushunadi."),
             SQ("«Chekli qadamdan keyin natija olinadi» — qaysi xossa?", "natijaviylik", ["aniqlik", "diskretlik", "ommaviylik"], "Natija — chekli vaqtda."),
             SQ("«Har bir qadam bir ma’noli, natija bir xil» — qaysi xossa?", "aniqlik (determinizm)", ["ommaviylik", "diskretlik", "natijaviylik"], "Determinizm."),
             SQ("Bitta masalaning nechta algoritmi bo‘lishi mumkin?", "bir nechta", ["faqat bitta", "hech qancha", "faqat ikkita"], "Yechim usullari turli bo‘ladi."),
             SQ("Cheksiz takrorlanadigan sikl qaysi xossani buzadi?", "natijaviylik", ["diskretlik", "tushunarlilik", "ommaviylik"], "Natija hech qachon olinmaydi.", "medium"),
             SQ("«Bir oz tuz qo‘shing» ko‘rsatmasi qaysi xossani buzadi?", "aniqlik", ["diskretlik", "ommaviylik", "natijaviylik"], "«Bir oz» — noaniq.", "medium"),
             SQ("Faqat 2 + 3 ni hisoblaydigan algoritm qaysi xossaga ega emas?", "ommaviylik", ["diskretlik", "aniqlik", "natijaviylik"], "Bitta masala uchun, sinf uchun emas.", "medium"),
             SQ("Algoritm xossalari to‘g‘ri sanalgan qator?", "diskretlik, tushunarlilik, aniqlik, natijaviylik, ommaviylik", ["tezlik, chiroylilik, qisqalik", "rang, hajm, shakl",
                                                                                                                       "faqat diskretlik va tezlik"], "Besh xossa.", "medium"),
             SQ("Robotga «Bir oz yur» buyrug‘i berildi, IBT da faqat «1 qadam yur» bor. Qaysi xossa buzilgan?", "tushunarlilik", ["ommaviylik", "natijaviylik", "diskretlik"],
                "Buyruq IBT da yo‘q.", "hard"),
             SQ("Diskretlik xossasi nimani anglatadi?", "algoritm chekli sondagi oddiy ko‘rsatmalardan iborat", ["algoritm har doim tez ishlaydi", "algoritm yagona",
                                                                                                             "algoritm faqat kompyuterda bajariladi"], "Alohida qadamlar.")])

t03 = bilim("Algoritmni tasvirlash usullari",
            "Algoritm tasvirlanadi: so‘zli (tabiiy tilda), formula, jadval, blok-sxema (grafik) va dastur ko‘rinishida. Blok-sxema shakllari: "
            "oval (aylana to‘rtburchak) — boshlanish/tugash; to‘g‘ri to‘rtburchak — amal (jarayon); romb — shart (tarmoqlanish, ikki chiqish: "
            "ha/yo‘q); parallelogramm — ma’lumot kiritish/chiqarish; oltiburchak — sikl (parametrli takrorlash). Bloklar strelkalar bilan "
            "ulanadi, yo‘nalish — tepadan pastga.",
            Q("Blok-sxemada shart qaysi shakl bilan tasvirlanadi?", ["romb", "oval", "parallelogramm", "to‘g‘ri to‘rtburchak"], 0, "To‘g‘ri: romb — ikki chiqishli shart."),
            ["Oval — boshi/oxiri; to‘rtburchak — amal; romb — shart.", "Parallelogramm — kiritish/chiqarish; oltiburchak — sikl.", "So‘zli, formula, jadval, blok-sxema, dastur — tasvirlash usullari."],
            [SQ("Blok-sxemada ma’lumot kiritish qaysi shakl bilan tasvirlanadi?", "parallelogramm", ["romb", "oval", "oltiburchak"], "Kiritish/chiqarish — parallelogramm."),
             SQ("Blok-sxemaning boshlanishi va tugashi qaysi shakl bilan?", "oval", ["romb", "to‘g‘ri to‘rtburchak", "parallelogramm"], "Terminator — oval."),
             SQ("«x = x + 1» amali blok-sxemada qaysi shaklda?", "to‘g‘ri to‘rtburchak", ["romb", "oval", "parallelogramm"], "Amal — to‘rtburchak."),
             SQ("Romb shaklidan nechta chiqish bo‘ladi?", "ikkita (ha va yo‘q)", ["bitta", "uchta", "chiqish yo‘q"], "Shart — ikki yo‘l."),
             SQ("Parametrli sikl blok-sxemada qaysi shakl bilan?", "oltiburchak", ["romb", "oval", "parallelogramm"], "Sikl boshi — oltiburchak.", "medium"),
             SQ("Algoritmni grafik tasvirlash usuli qaysi?", "blok-sxema", ["so‘zli tavsif", "formula", "dastur matni"], "Grafik — blok-sxema."),
             SQ("Taom retsepti qaysi usulda yozilgan algoritm?", "so‘zli", ["blok-sxema", "dastur", "formula"], "Tabiiy til."),
             SQ("Python tilidagi kod algoritmning qaysi tasviri?", "dastur", ["blok-sxema", "so‘zli", "jadval"], "Dasturlash tili."),
             SQ("Natijani ekranga chiqarish blok-sxemada qaysi shaklda?", "parallelogramm", ["oval", "romb", "oltiburchak"], "Chiqarish — parallelogramm."),
             SQ("Algoritmni tasvirlash usullari to‘g‘ri sanalgan qator?", "so‘zli, formula, jadval, blok-sxema, dastur", ["faqat dastur", "rasm, musiqa, video", "faqat blok-sxema"],
                "Beshta usul.", "medium"),
             SQ("Blok-sxemada bloklar qanday ulanadi?", "strelkali chiziqlar bilan", ["ranglar bilan", "raqamlar bilan", "ulanmaydi"], "Yo‘nalish — strelka.")])

t04 = bilim("Algoritm turlari",
            "Chiziqli algoritm — buyruqlar shartsiz, yozilgan tartibda bir martadan bajariladi. Tarmoqlanuvchi — shartga qarab u yoki bu "
            "yo‘l tanlanadi (to‘liq: agar … aks holda …; qisqa: faqat agar …). Takrorlanuvchi (sikl) — bir guruh amallar bir necha marta "
            "bajariladi: parametrli (necha marta — ma’lum), shartli (shart rost ekan / shart rost bo‘lguncha). Murakkab algoritmlarda turlar "
            "birlashadi. Testda: «shartsiz, ketma-ket» — chiziqli; «agar» — tarmoqlanuvchi; «takrorlanadi» — sikl.",
            Q("Kvadrat yuzini S = a · a formula bilan hisoblash algoritmi qanday?", ["chiziqli", "tarmoqlanuvchi", "takrorlanuvchi", "rekursiv"], 0, "To‘g‘ri: shart va takror yo‘q."),
            ["Shart bormi — tarmoqlanuvchi.", "Takror bormi — sikl.", "Ikkalasi ham yo‘q — chiziqli."],
            [SQ("Barcha ko‘rsatmalari shartsiz, ketma-ket bir marta bajariladigan algoritm?", "chiziqli", ["takrorlanuvchi", "tarmoqlanuvchi", "parametrli sikl"], "Chiziqli."),
             SQ("Kvadrat tenglama ildizlarini diskriminant ishorasiga qarab topish algoritmi?", "tarmoqlanuvchi", ["chiziqli", "takrorlanuvchi", "rekursiv"], "D > 0, D = 0, D < 0."),
             SQ("1 dan 100 gacha sonlar yig‘indisini qo‘shib borib topish algoritmi?", "takrorlanuvchi (sikl)", ["chiziqli", "tarmoqlanuvchi", "hech qaysi"], "Qo‘shish 100 marta."),
             SQ("«Yomg‘ir yog‘sa, soyabon ol» qaysi turga misol?", "tarmoqlanuvchi (qisqa)", ["chiziqli", "takrorlanuvchi", "parametrli sikl"], "Faqat «agar» qismi."),
             SQ("«Choynak qaynaguncha kut» qaysi turga misol?", "shartli takrorlanuvchi", ["chiziqli", "parametrli sikl", "tarmoqlanuvchi"], "Shart bajarilguncha takror.", "medium"),
             SQ("Takrorlanishlar soni oldindan ma’lum bo‘lgan sikl qanday ataladi?", "parametrli (sanoqli) sikl", ["shartli sikl", "cheksiz sikl", "tarmoqlanish"], "for — parametrli."),
             SQ("Mulohaza: «Shartsiz, ketma-ket bajariladigan jarayon takrorlanuvchi algoritmga misol». To‘g‘rimi?", "noto‘g‘ri — bu chiziqli algoritm", ["to‘g‘ri", "faqat Python da to‘g‘ri",
                                                                                                                                                    "ba’zan to‘g‘ri"], "Takror yo‘q — chiziqli.", "medium"),
             SQ("To‘liq tarmoqlanish qanday yoziladi?", "agar shart, u holda A, aks holda B", ["agar shart, u holda A", "takrorla N marta", "A; B; C"], "Ikki tarmoq."),
             SQ("Python dagi while qanday sikl?", "shartli sikl", ["parametrli sikl", "tarmoqlanish", "chiziqli"], "while — shart rost ekan."),
             SQ("Python dagi for i in range(10) qanday sikl?", "parametrli sikl", ["shartli sikl", "tarmoqlanish", "cheksiz sikl"], "Takrorlar soni ma’lum."),
             SQ("Sonning juft yoki toqligini aniqlash algoritmi qaysi turga kiradi?", "tarmoqlanuvchi", ["chiziqli", "takrorlanuvchi", "parametrli sikl"], "Shartga qarab javob.")])

# ================= 4.2.1.05 — sonni o'zgartiruvchi ijrochi =================


def run(start, prog, cmds):
    x = start
    for c in prog:
        x = cmds[c][1](x)
    return x


def cmd_txt(cmds):
    return ", ".join(f"{k} — {v[0]}" for k, v in cmds.items())


C_A = {"1": ("1 qo‘sh", lambda x: x + 1), "2": ("2 ga ko‘paytir", lambda x: x * 2)}
C_B = {"1": ("3 ayir", lambda x: x - 3), "2": ("kvadratga ko‘tar", lambda x: x * x)}
C_C = {"1": ("2 qo‘sh", lambda x: x + 2), "2": ("3 ga ko‘paytir", lambda x: x * 3)}


def q_run(start, prog, cmds, d="easy"):
    x, st = start, []
    for c in prog:
        y = cmds[c][1](x)
        st.append(f"{c}: {x} → {y}")
        x = y
    return O(f"Ijrochi buyruqlari: {cmd_txt(cmds)}. {start} sonidan boshlab {prog} dasturi bajarildi. Natija?", x, ["; ".join(st) + ".", f"Natija: {x}."], d)


def shortest_prog(start, end, cmds, limit=12):
    from collections import deque
    q, seen = deque([(start, "")]), {start}
    while q:
        x, p = q.popleft()
        if x == end:
            return p
        if len(p) >= limit:
            continue
        for k in sorted(cmds):
            y = cmds[k][1](x)
            if y not in seen and abs(y) < 10 ** 5:
                seen.add(y)
                q.append((y, p + k))


def q_prog(start, end, cmds, d="medium"):
    p = shortest_prog(start, end, cmds)
    return O(f"Ijrochi buyruqlari: {cmd_txt(cmds)}. {start} ni {end} ga aylantiradigan eng qisqa dasturdagi buyruqlar soni?", len(p),
             ["Oxiridan teskari yurish qulay: oxirgi sonni teskari amallar bilan kichraytiramiz.", f"Eng qisqa dastur: {p} ({len(p)} ta buyruq)."], d)


t05 = tur("Sonni o‘zgartiruvchi ijrochi", "hisob", [
    T("Buyruqma-buyruq bajaring",
      "Ijrochining ikki-uch buyrug‘i bor (masalan, 1 — 1 qo‘sh, 2 — 2 ga ko‘paytir). Dastur — buyruq raqamlari ketma-ketligi: 12211 — "
      "avval 1, keyin 2, 2, 1, 1. Natijani topish uchun har buyruqdan keyin sonni yozib boring. Eng qisqa dasturni topish uchun "
      "oxiridan teskari yuring: juft bo‘lsa 2 ga bo‘lish, aks holda 1 ayirish (teskari amallar). Testda tez yo‘l: teskari yurishda "
      "ko‘paytirishni teskarisi — bo‘lish — sonni tezroq kichraytiradi."),
    Q("1 — 1 qo‘sh, 2 — 2 ga ko‘paytir. 3 dan 212 dasturi: natija?", ["14", "12", "16", "9"], 0, "To‘g‘ri: 3 → 6 → 7 → 14."),
], [M("To‘g‘ri ijro", ["Boshlang‘ich sonni yozing.", "Har buyruqni ketma-ket qo‘llang.", "Oxirgi son — natija."]),
    M("Teskari yurish", ["Oxirgi sondan boshlang.", "Teskari amal: bo‘lish (bo‘linsa) yoki ayirish.", "Boshlang‘ich songa yetguncha davom eting; qadamlar soni — javob."])],
    [q_run(3, "21212", C_A), q_run(5, "11221", C_A), q_run(10, "1212", C_B, "medium"), q_run(2, "2121", C_C), q_run(1, "22122", C_A, "medium"),
     q_prog(3, 25, C_A), q_prog(1, 50, C_A, "hard"), q_prog(2, 30, C_C), q_prog(4, 33, C_A),
     O("Ijrochi buyruqlari: 1 — 1 qo‘sh, 2 — 2 ga ko‘paytir. 5 dan boshlab 4 ta buyruqli dastur natijasi 26 bo‘ldi. Dasturni yozing.", "2121",
       ["Teskari: 26 → 13 (÷2) → 12 (−1) → 6 (÷2) → 5 (−1).", "Teskari tartibda: 2, 1, 2, 1 → dastur 2121."], "hard", hint="Buyruq raqamlarini kiriting, masalan 1212"),
     q_run(7, "1122", C_B, "hard")])

# ================= 4.2.1.06 — qidiruv va saralash =================


def binsearch_steps(arr, x):
    lo, hi, steps, trace = 0, len(arr) - 1, 0, []
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1
        trace.append(arr[mid])
        if arr[mid] == x:
            return steps, trace
        if arr[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    return steps, trace


def bubble_swaps(arr):
    a, swaps = list(arr), 0
    for i in range(len(a)):
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
    return swaps


def q_bin(arr, x, d="medium"):
    n, tr = binsearch_steps(arr, x)
    return O(f"Tartiblangan massiv: {', '.join(map(str, arr))}. Ikkilik qidiruv (o‘rta element: (chap + o‘ng) // 2) bilan {x} izlanadi. Nechta taqqoslashdan keyin topiladi?", n,
             [f"Taqqoslangan o‘rta elementlar: {', '.join(map(str, tr))}.", f"Javob: {n}."], d)


def q_bub(arr, d="medium"):
    s = bubble_swaps(arr)
    return O(f"Pufakcha usuli bilan o‘sish tartibida saralashda {', '.join(map(str, arr))} massivida nechta o‘rin almashtirish bajariladi?", s,
             ["Har almashtirish bitta «noto‘g‘ri juftlik»ni (chapdagi katta) tuzatadi.", f"Inversiyalar soni: {s}."], d)


t06 = tur("Qidiruv va saralash algoritmlari", "hisob", [
    T("Ketma-ket va ikkilik qidiruv, saralash",
      "Ketma-ket qidiruv — elementlarni birma-bir tekshiradi (eng yomoni n ta taqqoslash). Ikkilik qidiruv faqat tartiblangan massivda: "
      "o‘rtadagini tekshirib, qidiruv sohasini ikki marta qisqartiradi — eng ko‘pi bilan ⌈log₂(n + 1)⌉ taqqoslash (1000 ta elementga 10). "
      "Pufakcha saralash qo‘shni elementlarni solishtirib almashtiradi; almashtirishlar soni = inversiyalar soni (chapdagi katta, o‘ngdagi "
      "kichik juftliklar). Testda tez yo‘l: ikkilik qidiruvda har qadamda qolgan elementlar sonini yarimlang."),
    Q("1023 ta tartiblangan elementda ikkilik qidiruv ko‘pi bilan nechta taqqoslash?", ["10", "1023", "512", "11"], 0, "To‘g‘ri: 2¹⁰ = 1024 → 10."),
], [M("Ikkilik qidiruv", ["O‘rta indeksni toping.", "Qidirilayotgan son kichik bo‘lsa — chap yarim, katta — o‘ng yarim.", "Taqqoslashlarni sanang."]),
    M("Inversiyalar", ["Har element uchun o‘ngida undan kichiklarni sanang.", "Yig‘indi — pufakcha almashtirishlar soni."])],
    [q_bin([2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 23), q_bin([1, 3, 5, 7, 9, 11, 13, 15, 17], 15), q_bin([4, 8, 15, 16, 23, 42, 50], 4, "easy"),
     q_bin(list(range(10, 160, 10)), 130, "hard"), q_bub([5, 1, 4, 2, 8]), q_bub([3, 2, 1], "easy"), q_bub([4, 3, 2, 1, 5], "medium"), q_bub([1, 5, 2, 6, 3, 7, 4], "hard"),
     O("Ketma-ket qidiruvda 50 ta elementli massivda yo‘q son izlansa nechta taqqoslash bajariladi?", 50, ["Hamma element tekshiriladi.", "50 ta."], "easy"),
     O("2000 ta tartiblangan elementda ikkilik qidiruv ko‘pi bilan nechta taqqoslash bajaradi?", 11, ["2¹⁰ = 1024 < 2001 ≤ 2048 = 2¹¹.", "Javob: 11."], "medium"),
     SQ("Ikkilik qidiruvni qanday massivda qo‘llash mumkin?", "tartiblangan massivda", ["istalgan massivda", "faqat juft uzunlikdagi", "faqat manfiy sonlardan iborat"],
        "Yarimlash tartibga tayanadi.", "easy")])

# ================= 4.2.1.07 — dasturlar soni =================


def count_progs(start, end, cmds, must=None, avoid=None):
    @lru_cache(None)
    def f(x, ok):
        if avoid is not None and x == avoid:
            return 0
        ok = ok or (must is not None and x == must)
        if x == end:
            return 1 if (must is None or ok) else 0
        if x > end:
            return 0
        return sum(f(c[1](x), ok) for c in cmds.values())
    return f(start, False)


def q_count(start, end, cmds, must=None, avoid=None, d="medium"):
    n = count_progs(start, end, cmds, must, avoid)
    extra = (f" Hisoblash jarayonida {must} soni uchrashi kerak." if must else "") + (f" Hisoblash jarayonida {avoid} soni uchramasligi kerak." if avoid else "")
    return O(f"Ijrochi buyruqlari: {cmd_txt(cmds)}. {start} ni {end} ga aylantiradigan nechta dastur bor?{extra}", n,
             [f"N(x) — x dan {end} gacha dasturlar soni; N({end}) = 1, N(x) = buyruqlar natijalari bo‘yicha N lar yig‘indisi.",
              f"Oxiridan boshlab hisoblaymiz: N({start}) = {n}."], d)


t07 = tur("Hisoblovchi ijrochi: dasturlar soni", "hisob", [
    T("Jadval: oxiridan boshlab",
      "«Nechta dastur bor» savolida N(x) — x dan maqsadgacha dasturlar soni. Maqsadda N = 1, undan oshib ketgan son — 0. Qolganlari: "
      "N(x) = N(x + 1) + N(2x) (buyruqlarga mos). Jadvalni maqsaddan boshlang‘ich songa qarab to‘ldiring. «X orqali o‘tadigan» — "
      "N(start → X) · N(X → end); «X dan o‘tmaydigan» — X katagini 0 qilib hisoblang. Testda tez yo‘l: ko‘paytirish buyrug‘i maqsaddan "
      "oshib ketsa, faqat qo‘shish qoladi — N(x) = N(x + 1)."),
    TB("1 qo‘sh, 2 ga ko‘paytir; 3 → 8", ["x", "8", "7", "6", "5", "4", "3"], [["N(x)", "1", "1", "1", "1", "2 (5 va 8)", "3 (4 va 6)"]]),
    Q("1 qo‘sh, 2 ga ko‘paytir. 6 dan 8 ga nechta dastur?", ["1", "2", "3", "0"], 0, "To‘g‘ri: faqat 11 (6 · 2 = 12 > 8)."),
], [M("Dinamik jadval", ["Maqsad katagiga 1 yozing.", "Pastga qarab: N(x) = Σ N(buyruq(x)) (oshib ketsa 0).", "Boshlang‘ich son katagi — javob."])],
    [q_count(3, 8, C_A, d="easy"), q_count(2, 12, C_A), q_count(1, 15, C_A, d="hard"), q_count(2, 20, C_A, must=10, d="hard"), q_count(1, 16, C_A, avoid=8, d="hard"),
     q_count(1, 13, C_C), q_count(2, 26, C_C, d="hard"), q_count(4, 14, C_A), q_count(3, 18, C_A, must=9, d="hard"),
     q_count(1, 10, {"1": ("1 qo‘sh", lambda x: x + 1), "2": ("2 qo‘sh", lambda x: x + 2)}, d="medium"),
     q_count(5, 22, C_A, avoid=11, d="hard")])

ATT = {
    "4.2.1.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("Ijrochi bajara oladigan barcha buyruqlar to‘plami qanday ataladi?", "ijrochining buyruqlar tizimi (IBT)",
                                                         ["algoritm", "dastur", "muhit"], "IBT — ijrochi tushunadigan buyruqlar.")),
    # 18352 (Attestatsiya 2026-04)
    "4.2.1.02": A("Attestatsiya, 2026-aprel", 0, SQ("Mulohazalardan faqat rostlarini toping: 1) Masala yechimiga olib boruvchi algoritm yagona bo‘lmasligi mumkin; 2) Diskretlik xossasi "
                                                    "algoritmni chekli sondagi oddiy ko‘rsatmalar shaklida ifodalash kerakligini anglatadi; 3) Barcha ko‘rsatmalari shartsiz, faqat ketma-ket "
                                                    "bajariladigan jarayonlar takrorlanuvchi algoritmga misol bo‘ladi.", "1 va 2", ["faqat 3", "faqat 1", "2 va 3"],
                                                    "3-mulohaza noto‘g‘ri: shartsiz ketma-ket bajarilish — chiziqli algoritm.", "medium")),
    "4.2.1.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("Blok-sxemada «a > b?» sharti qaysi shakl ichiga yoziladi?", "romb", ["oval", "parallelogramm", "to‘g‘ri to‘rtburchak"],
                                                         "Shart — romb.")),
    "4.2.1.04": A("Attestatsiyaga o‘xshash savol", 0, SQ("Massivdagi barcha sonlar yig‘indisini topish algoritmi qaysi turga kiradi?", "takrorlanuvchi (sikl)",
                                                         ["chiziqli", "tarmoqlanuvchi", "hech qaysi"], "Har element uchun qo‘shish takrorlanadi.")),
    "4.2.1.05": A("Attestatsiyaga o‘xshash savol", 0, q_run(4, "12121", C_A)),
    "4.2.1.06": A("Attestatsiyaga o‘xshash savol", 0, q_bin([3, 7, 11, 19, 24, 31, 40, 52, 60, 77, 85], 60)),
    "4.2.1.07": A("Attestatsiyaga o‘xshash savol", 0, q_count(2, 10, C_A)),
}

if __name__ == "__main__":
    yoz("4.2.1", [(f"4.2.1.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07], 1)], ATT)

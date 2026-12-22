"""4.2.1 Algoritmlar — moslashtirish va ko'p javobli savollar (ijrochi natijalari hisoblanadi)."""
from functools import lru_cache

from savol_xil_yordam import K, KX, M, add

EX = "Ijrochi buyruqlari: 1 — 1 qo‘sh, 2 — 2 ga ko‘paytir."


def run(start, prog):
    x = start
    for c in prog:
        x = x + 1 if c == "1" else x * 2
    return x


PROGS = ["1212", "2121", "2211", "1122", "2112"]
assert len({run(3, p) for p in PROGS}) == len(PROGS)


@lru_cache(None)
def count(a, b):
    if a == b:
        return 1
    if a > b:
        return 0
    return count(a + 1, b) + count(a * 2, b)


TARGETS = [(2, 6), (2, 8), (3, 10), (1, 9)]
assert len({count(a, b) for a, b in TARGETS}) == len(TARGETS)


def binsearch(arr, x):
    lo, hi, n = 0, len(arr) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        n += 1
        if arr[mid] == x:
            return n
        lo, hi = (mid + 1, hi) if arr[mid] < x else (lo, mid - 1)
    return n


ARR = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
FIND = [16, 5, 2, 23, 56]


def bubble_passes(a):
    a, n = list(a), 0
    for i in range(len(a)):
        sw = False
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1], sw = a[j + 1], a[j], True
        n += 1
        if not sw:
            break
    return n


QS = {
    "4.2.1.01": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("algoritm", "maqsadga olib boruvchi aniq ko‘rsatmalar ketma-ketligi"),
            ("ijrochi", "algoritmni bajaruvchi (inson, robot, kompyuter)"),
            ("ijrochining buyruqlar tizimi (IBT)", "ijrochi bajara oladigan buyruqlar to‘plami"),
            ("dastur", "kompyuter tushunadigan tilda yozilgan algoritm")],
            ["Har atamaning mohiyatini ajrating.", "Algoritm — ko‘rsatmalar, ijrochi — bajaruvchi, IBT — buyruqlar to‘plami."], difficulty="easy"),
        K(0, "Qaysilari ijrochi bo‘la oladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["robot", "kompyuter", "inson", "blok-sxema", "algoritm"], [0, 1, 2],
          ["Ijrochi — buyruqlarni bajaradigan obyekt.", "Blok-sxema va algoritm — bajariladigan narsa, ijrochi emas."], difficulty="easy"),
    ],
    "4.2.1.02": [
        M(0, "Algoritm xossasini tavsifi bilan moslashtiring.", [
            ("diskretlik", "algoritm alohida qadamlardan iborat"), ("tushunarlilik", "har buyruq ijrochining IBT sida bor"),
            ("aniqlik (determinanlik)", "har qadam bir xil talqin qilinadi"), ("natijaviylik", "chekli qadamdan keyin natija olinadi"),
            ("ommaviylik", "bir turdagi masalalar sinfi uchun yaroqli")],
            ["Har xossa nomidan uning ma’nosini chiqaring.", "Diskret — bo‘laklar; natijaviylik — natija; ommaviylik — ko‘p masala."]),
        K(0, "Qaysilari algoritm xossalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["diskretlik", "natijaviylik", "ommaviylik", "tezkorlik", "chiroylilik"], [0, 1, 2],
          ["Algoritmning beshta asosiy xossasini eslang.", "Tezkorlik va chiroylilik — xossa emas."], difficulty="easy"),
    ],
    "4.2.1.03": [
        M(0, "Blok-sxema shaklini vazifasi bilan moslashtiring.", [
            ("oval", "boshlanish va tugash"), ("parallelogramm", "ma’lumot kiritish yoki chiqarish"),
            ("to‘g‘ri to‘rtburchak", "hisoblash (amal bajarish)"), ("romb", "shart tekshirish"),
            ("oltiburchak", "parametrli takrorlash (sikl)")],
            ["Har shakl blok-sxemada nima uchun ishlatilishini eslang.", "Romb — shart, parallelogramm — kiritish/chiqarish."], difficulty="easy"),
        K(0, "Algoritmni qaysi usullarda tasvirlash mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["so‘zli (tabiiy tilda)", "blok-sxema", "dasturlash tilida", "faqat rasm bilan", "faqat formulalar bilan"], [0, 1, 2],
          ["Algoritmni tasvirlashning asosiy uch usulini eslang.", "So‘z, blok-sxema, dastur."]),
    ],
    "4.2.1.04": [
        M(0, "Algoritmni turi bilan moslashtiring.", [
            ("to‘g‘ri to‘rtburchak yuzini hisoblash", "chiziqli"), ("kvadrat tenglamani diskriminant ishorasiga qarab yechish", "tarmoqlanuvchi"),
            ("1 dan 100 gacha sonlar yig‘indisi", "takrorlanuvchi (siklik)")],
            ["Shart bor-yo‘qligi va takror bor-yo‘qligiga qarang.", "Shartsiz — chiziqli; shart — tarmoqlanuvchi; takror — siklik."]),
        K(0, "Qaysi masalalar takrorlanuvchi algoritm bilan yechiladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["n! ni hisoblash", "massiv elementlari yig‘indisi", "sonning raqamlari yig‘indisi", "uchburchak perimetri", "ikki sonni almashtirish"],
          [0, 1, 2],
          ["Bir xil amal ko‘p marta bajariladimi — shunga qarang.", "Perimetr va almashtirish — chiziqli."]),
    ],
    "4.2.1.05": [
        M(0, f"{EX} 3 sonidan boshlab dastur bajarildi. Dasturni natija bilan moslashtiring.",
          [(p, str(run(3, p))) for p in PROGS],
          ["Buyruqlarni chapdan o‘ngga birma-bir bajaring.", "Masalan, 1212: 3 → 4 → 8 → 9 → 18."]),
        KX(0, f"{EX} 2 sonidan boshlab qaysi dasturlar 10 ni beradi? Barcha to‘g‘ri javoblarni belgilang.",
           [(p, run(2, p) == 10) for p in ["212", "1112", "2211", "1211", "122"]],
           ["Har dasturni 2 dan boshlab bajaring.", "; ".join(f"{p} → {run(2, p)}" for p in ["212", "1112", "2211", "1211", "122"]) + "."]),
    ],
    "4.2.1.06": [
        M(0, f"Tartiblangan massiv: {', '.join(map(str, ARR))}. Ikkilik qidiruv (o‘rta element: (chap + o‘ng) // 2). "
             "Izlanayotgan sonni taqqoslashlar soni bilan moslashtiring.",
          [(str(x), str(binsearch(ARR, x))) for x in (16, 5, 23, 91)],
          ["Har qadamda o‘rta elementni tanlab, yarmini tashlang.", "Birinchi o‘rta — 16 (indeks 4)."]),
        K(0, "Qaysi tasdiqlar ikkilik qidiruv haqida to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["faqat tartiblangan massivda ishlaydi", "har qadamda izlash oralig‘i ikki baravar qisqaradi",
           "1024 elementli massivda ko‘pi bilan 11 ta taqqoslash kerak", "massivni tartiblash shart emas",
           "har doim chiziqli qidiruvdan sekin"], [0, 1, 2],
          ["Ikkilik qidiruv oraliqni teng ikkiga bo‘ladi.", "2¹⁰ = 1024, shuning uchun ≈ 10–11 qadam."]),
    ],
    "4.2.1.07": [
        M(0, f"{EX} Boshlang‘ich va oxirgi sonni ularni bog‘lovchi turli dasturlar soni bilan moslashtiring.",
          [(f"{a} → {b}", str(count(a, b))) for a, b in TARGETS],
          ["N(x) = N(x − 1) + N(x / 2) (x juft bo‘lsa) — oxiridan boshlab hisoblang.", "Boshlang‘ich sondan katta sonlar uchun yig‘ib boring."]),
        KX(0, f"{EX} 2 ni 8 ga aylantiradigan dasturlarni belgilang. Barcha to‘g‘ri javoblarni belgilang.",
           [(p, run(2, p) == 8) for p in ["22", "1111112", "1121", "112", "212"]],
           ["Har dasturni 2 dan boshlab bajaring.", "; ".join(f"{p} → {run(2, p)}" for p in ["22", "1111112", "1121", "112", "212"]) + "."]),
    ],
}

if __name__ == "__main__":
    add("4.2.1", QS)

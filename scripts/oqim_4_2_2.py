"""4.2.2 «Blok-sxemalar» dars oqimi: app/content/oqim/4.2.2.json.

Haqiqiy savollarning ko'pi rasmli blok-sxema; ular qadamlar ro'yxati (matnli blok-sxema) bilan beriladi. Natijalar shu
qadamlarni Python'da bajarib hisoblanadi. Manbadagi kalit xatosi: 182 («tarmoqlanuvchi jarayon qaysi blok») — to'g'risi romb
(manbada to'g'ri to'rtburchak).
Ishga tushirish: .venv/Scripts/python scripts/oqim_4_2_2.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

t01 = bilim("Blok-sxema elementlari",
            "Blok-sxema bloklari: oval — «Boshlash»/«Tamom»; parallelogramm — kiritish/chiqarish; to‘g‘ri to‘rtburchak — amal (o‘zlashtirish, "
            "hisoblash); romb — shart (tarmoqlanish), undan «ha» va «yo‘q» chiqishlari; oltiburchak — parametrli sikl boshi; to‘rtburchak "
            "yon chiziqlar bilan — oldindan aniqlangan jarayon (qism dastur). Bloklar strelkalar bilan ulanadi. Tarmoqlanuvchi jarayon — romb.",
            Q("Tarmoqlanuvchi jarayonni qaysi blok ifodalaydi?", ["romb", "to‘g‘ri to‘rtburchak", "parallelogramm", "oval"], 0, "To‘g‘ri: shart — romb."),
            ["Oval — chegara; parallelogramm — kiritish/chiqarish.", "To‘rtburchak — amal; romb — shart; oltiburchak — sikl.", "Shart blokining ikki chiqishi bor."],
            [SQ("«S := S + i» amali qaysi blokda yoziladi?", "to‘g‘ri to‘rtburchak", ["romb", "oval", "parallelogramm"], "Amal — to‘rtburchak."),
             SQ("«a, b ni kiriting» qaysi blokda?", "parallelogramm", ["romb", "oval", "oltiburchak"], "Kiritish — parallelogramm."),
             SQ("«Tamom» qaysi blokda?", "oval", ["romb", "parallelogramm", "to‘g‘ri to‘rtburchak"], "Boshlash/tugash — oval."),
             SQ("«i = 1 dan 10 gacha» sikl boshi qaysi blokda?", "oltiburchak", ["romb", "oval", "parallelogramm"], "Parametrli sikl — oltiburchak.", "medium"),
             SQ("Romb blokidan nechta chiqish bor?", "ikkita (ha / yo‘q)", ["bitta", "uchta", "to‘rtta"], "Shart — ikki tarmoq."),
             SQ("«x > 0?» savoli qaysi blokda?", "romb", ["to‘g‘ri to‘rtburchak", "parallelogramm", "oval"], "Shart — romb."),
             SQ("Natijani chop etish qaysi blokda?", "parallelogramm", ["romb", "oval", "oltiburchak"], "Chiqarish — parallelogramm."),
             SQ("Qism dasturga murojaat qanday blok bilan?", "yon chiziqli to‘g‘ri to‘rtburchak", ["romb", "oval", "parallelogramm"], "Oldindan aniqlangan jarayon.", "hard"),
             SQ("Blok-sxemada bajarilish yo‘nalishi nima bilan ko‘rsatiladi?", "strelkalar bilan", ["ranglar bilan", "raqamlar bilan", "ko‘rsatilmaydi"], "Strelka — oqim."),
             SQ("Har bir blok-sxemada nechta «Boshlash» bloki bo‘ladi?", "bitta", ["ikkita", "istalgancha", "umuman bo‘lmaydi"], "Bitta kirish nuqtasi."),
             SQ("Chiziqli algoritm blok-sxemasida qaysi blok bo‘lmaydi?", "romb (shart)", ["oval", "to‘g‘ri to‘rtburchak", "parallelogramm"], "Chiziqli — shartsiz.", "medium")])


def steps(lines):
    return " ".join(f"{i + 1}) {s}" for i, s in enumerate(lines))


def q_trace(lines, fn, ask="Natijani toping.", d="medium", why=None):
    v = fn()
    return O(f"Blok-sxema qadamlari: {steps(lines)}. {ask}", v, why or ["Qadamlarni ketma-ket bajarib, o‘zgaruvchilar jadvalini yuritamiz.", f"Natija: {v}."], d)


def q_task(lines, right, wrong, why, d="medium"):
    return SQ(f"Blok-sxema qadamlari: {steps(lines)}. Blok-sxema qanday vazifani bajaradi?", right, wrong, why, d)


def loop_sum(a, b, step=1, f=lambda i: i, op="+"):
    s = 0 if op == "+" else 1
    i = a
    while i <= b:
        s = s + f(i) if op == "+" else s * f(i)
        i += step
    return s


t02 = tur("Chiziqli blok-sxemalar", "hisob", [
    T("Qiymatlar jadvali",
      "Chiziqli blok-sxemada amallar yuqoridan pastga bir martadan bajariladi. Har o‘zlashtirishdan («:=») keyin o‘zgaruvchining yangi "
      "qiymatini jadvalga yozing — eski qiymat o‘chadi. Tuzoq: a := a + b; b := a − b; a := a − b — qiymatlar almashadi. Testda tez yo‘l: "
      "oraliq qiymatlarni kichik jadvalda yozing, xayolda saqlamang."),
    TB("Misol: a := 5; b := a · 2; a := b − a", ["Qadam", "a", "b"], [["1", "5", "—"], ["2", "5", "10"], ["3", "5", "10"]]),
    Q("x := 3; x := x · x; x := x + 1. Natija?", ["10", "7", "9", "16"], 0, "To‘g‘ri: 3 → 9 → 10."),
], [M("Jadval", ["Har o‘zgaruvchi uchun ustun oching.", "Har qadamda yangi qiymatni yozing.", "Oxirgi qiymatni chiqaring."])],
    [q_trace(["a := 7", "b := a · 3", "a := b − a", "a ni chiqar"], lambda: 7 * 3 - 7, d="easy"),
     q_trace(["a := 5, b := 8", "a := a + b", "b := a − b", "a := a − b", "a ni chiqar"], lambda: 8),
     q_trace(["x := 12", "y := x div 5", "z := x mod 5", "x := y · 10 + z", "x ni chiqar"], lambda: (12 // 5) * 10 + 12 % 5, d="medium",
             why=["div — butun bo‘linma, mod — qoldiq: y = 2, z = 2.", "x = 2 · 10 + 2 = 22."]),
     q_trace(["n := 345", "s := n mod 10 + (n div 10) mod 10 + n div 100", "s ni chiqar"], lambda: 5 + 4 + 3, d="medium"),
     q_trace(["a := 2", "a := a · a", "a := a · a", "a := a · a", "a ni chiqar"], lambda: 256),
     q_trace(["x := 10", "y := x / 4", "y ni chiqar"], lambda: "2,5", d="easy"),
     q_trace(["a := 9, b := 4", "c := a mod b", "a := b", "b := c", "a + b ni chiqar"], lambda: 4 + 1),
     q_trace(["r := 5", "S := 3 · r · r", "S ni chiqar (π ≈ 3)"], lambda: 75, d="easy"),
     q_task(["a, b kiritilsin", "c := a", "a := b", "b := c", "a, b chiqarilsin"], "a va b qiymatlarini almashtiradi", ["a ni ikkiga ko‘paytiradi", "a va b yig‘indisini topadi",
                                                                                                                 "hech narsani o‘zgartirmaydi"], "Uchinchi o‘zgaruvchi orqali almashtirish."),
     q_trace(["t := 3725", "soat := t div 3600", "daq := (t mod 3600) div 60", "daq ni chiqar"], lambda: (3725 % 3600) // 60, d="hard"),
     q_task(["a, b kiritilsin", "S := a · b", "P := 2 · (a + b)", "S, P chiqarilsin"], "to‘g‘ri to‘rtburchak yuzi va perimetrini hisoblaydi",
            ["kvadrat yuzini hisoblaydi", "a va b ni almashtiradi", "a dan b gacha sonlar yig‘indisini topadi"], "S = ab, P = 2(a + b).", "easy")])

t03 = tur("Tarmoqlanuvchi blok-sxemalar", "hisob", [
    T("Shartga qarab yo‘l",
      "Romb blokida shart tekshiriladi: rost bo‘lsa «ha» tarmog‘i, aks holda «yo‘q» tarmog‘i bajariladi. Vazifani aniqlash uchun har "
      "tarmoqni so‘z bilan ayting: «agar x < 0 bo‘lsa 2 qo‘shadi, aks holda 2 ayiradi». Natijani topishda berilgan qiymatni shartga qo‘yib, "
      "faqat bitta tarmoqni bajaring. Testda tez yo‘l: shartning chegara qiymatini (x = 0) alohida tekshiring."),
    Q("x := 4; agar x > 5 bo‘lsa x := x − 5, aks holda x := x + 5. Natija?", ["9", "−1", "4", "5"], 0, "To‘g‘ri: 4 > 5 yolg‘on — yo‘q tarmog‘i: 9."),
], [M("Tarmoq tanlash", ["Shartni berilgan qiymat bilan tekshiring.", "Faqat mos tarmoq amallarini bajaring.", "Chiqarilgan qiymatni yozing."])],
    [q_task(["x kiritilsin", "agar x < 0 bo‘lsa x := x + 2, aks holda x := x − 2", "x chiqarilsin"], "kiritilgan son manfiy bo‘lsa 2 ga oshiradi, aks holda 2 ga kamaytiradi",
            ["son musbat bo‘lsa 2 ga oshiradi, aks holda 2 ga kamaytiradi", "sonni avval 2 ga oshirib, so‘ng 2 ga kamaytiradi", "sonni avval 2 ga kamaytirib, so‘ng 2 ga oshiradi"],
            "x < 0 — manfiy, «ha» tarmog‘i: +2."),
     q_trace(["x := 5", "agar x mod 2 = 0 bo‘lsa y := x div 2, aks holda y := 3 · x + 1", "y ni chiqar"], lambda: 16, d="easy"),
     q_trace(["a := 7, b := 12", "agar a > b bo‘lsa m := a, aks holda m := b", "m ni chiqar"], lambda: 12, d="easy"),
     q_task(["a, b kiritilsin", "agar a > b bo‘lsa m := a, aks holda m := b", "m chiqarilsin"], "ikki sondan kattasini topadi", ["ikki sondan kichigini topadi",
                                                                                                                              "sonlarni almashtiradi", "sonlar yig‘indisini topadi"],
            "Katta son m ga yoziladi."),
     q_trace(["x := −3", "agar x < 0 bo‘lsa x := −x", "x ni chiqar"], lambda: 3, d="easy", why=["−3 < 0 — rost: x = 3.", "Natija: 3 (modul)."]),
     q_task(["x kiritilsin", "agar x < 0 bo‘lsa x := −x", "x chiqarilsin"], "sonning modulini (absolyut qiymatini) topadi", ["sonni manfiyga aylantiradi", "sonni kvadratga ko‘taradi",
                                                                                                                        "sonni 2 ga bo‘ladi"], "Manfiy bo‘lsa ishorasi almashadi."),
     q_trace(["a := 3, b := −11, c := −4", "D := b · b − 4 · a · c", "agar D < 0 bo‘lsa «ildiz yo‘q» chiqar, aks holda x1 := (−b + √D) / (2a) ni chiqar"],
             lambda: int((11 + math.isqrt(121 + 48)) / 6), d="hard",
             why=["D = 121 + 48 = 169, √D = 13.", "x1 = (11 + 13) / 6 = 4."]),
     q_trace(["a := 1, b := −2023, c := 2022", "D := b · b − 4 · a · c", "x2 := (−b − √D) / (2a)", "x2 ni chiqar"], lambda: 1, d="hard",
             why=["D = 2023² − 4 · 2022 = 2021², √D = 2021.", "x2 = (2023 − 2021) / 2 = 1."]),
     q_trace(["n := 47", "agar n mod 3 = 0 bo‘lsa k := 1, aks holda agar n mod 3 = 1 bo‘lsa k := 2, aks holda k := 3", "k ni chiqar"], lambda: 3, d="medium",
             why=["47 mod 3 = 2.", "Ikkala shart ham yolg‘on — k = 3."]),
     q_trace(["x := 5", "agar x > 3 bo‘lsa x := x + 1", "agar x > 5 bo‘lsa x := x · 2", "x ni chiqar"], lambda: 12, d="medium",
             why=["5 > 3: x = 6.", "6 > 5: x = 12."]),
     q_trace(["ball := 78", "agar ball ≥ 86 bo‘lsa baho := 5, aks holda agar ball ≥ 71 bo‘lsa baho := 4, aks holda baho := 3", "baho ni chiqar"], lambda: 4, d="easy")])


def prod_even():
    p, i = 1, 2
    while i <= 10:
        p *= i
        i += 2
    return p


t04 = tur("Takrorlanuvchi blok-sxemalar", "hisob", [
    T("Sikl jadvali",
      "Takrorlanuvchi blok-sxemada romb sharti rost ekan sikl tanasi qayta bajariladi. Kuzatish uchun jadval tuzing: har aylanishda "
      "sanagich (i) va yig‘uvchi (S yoki P) qiymatini yozing; shart yolg‘on bo‘lganda chiqing. Yig‘indi S := 0 dan, ko‘paytma P := 1 dan "
      "boshlanadi. Aylanishlar soni: i := a; i ≤ b; i := i + k → (b − a) div k + 1. Testda tez yo‘l: sanagich qadamini va oxirgi qiymatini "
      "aniqlang — qaysi sonlar qatnashishini darhol ko‘rasiz."),
    TB("S := 0; i := 1; i ≤ 4 ekan: S := S + i; i := i + 1", ["Aylanish", "i", "S"], [["1", "1", "1"], ["2", "2", "3"], ["3", "3", "6"], ["4", "4", "10"]]),
    Q("S := 0; i := 2 dan 6 gacha, qadam 2: S := S + i. S = ?", ["12", "20", "6", "8"], 0, "To‘g‘ri: 2 + 4 + 6 = 12."),
], [M("Jadval", ["Boshlang‘ich qiymatlarni yozing.", "Har aylanishda shart, tana, sanagich o‘zgarishini yozing.", "Shart yolg‘on bo‘lganda chiqing."])],
    [q_trace(["S := 0, i := 1", "i ≤ 5 ekan: S := S + i · i; i := i + 1", "S ni chiqar"], lambda: loop_sum(1, 5, f=lambda i: i * i)),
     q_trace(["P := 1, i := 2", "i ≤ 10 ekan: P := P · i; i := i + 2", "P ni chiqar"], prod_even, d="medium"),
     q_task(["S := 0, i := 2", "i ≤ 10 ekan: S := S + i; i := i + 2", "S chiqarilsin"], "2 dan 10 gacha juft sonlar yig‘indisini chop etadi",
            ["2 dan 10 gacha juft sonlar ko‘paytmasini chop etadi", "1 dan 9 gacha sonlar ko‘paytmasini chop etadi", "2 dan 10 gacha barcha sonlar yig‘indisini chop etadi"],
            "S yig‘indi, i 2 dan 2 qadam bilan."),
     q_trace(["k := 0, n := 100", "n > 1 ekan: n := n div 2; k := k + 1", "k ni chiqar"], lambda: 6, d="medium",
             why=["100 → 50 → 25 → 12 → 6 → 3 → 1.", "6 ta bo‘lish: k = 6."]),
     q_trace(["n := 7, f := 1", "i := 1 dan n gacha: f := f · i", "f ni chiqar"], lambda: math.factorial(7), d="easy"),
     q_task(["n kiritilsin", "f := 1, i := 1", "i ≤ n ekan: f := f · i; i := i + 1", "f chiqarilsin"], "n ning faktorialini hisoblaydi",
            ["1 dan n gacha yig‘indini hisoblaydi", "1 · 2 · … · (n + 1) ni hisoblaydi", "1 · 2 · … · (n − 1) ni hisoblaydi"], "f — ko‘paytma, i 1 dan n gacha."),
     q_trace(["s := 0, n := 2026", "n > 0 ekan: s := s + n mod 10; n := n div 10", "s ni chiqar"], lambda: 2 + 0 + 2 + 6, d="medium"),
     q_trace(["a := 1, b := 1", "i := 1 dan 6 gacha: c := a + b; a := b; b := c", "b ni chiqar"], lambda: 21, d="hard",
             why=["Fibonachchi: 1, 1, 2, 3, 5, 8, 13, 21.", "6 aylanishdan keyin b = 21."]),
     O("i := 3 dan 30 gacha, qadam 3 bo‘lgan sikl necha marta bajariladi?", (30 - 3) // 3 + 1, ["(30 − 3) div 3 + 1 = 10."], "easy"),
     q_trace(["S := 0, i := 10", "i > 0 ekan: S := S + i; i := i − 3", "S ni chiqar"], lambda: 10 + 7 + 4 + 1, d="medium"),
     q_trace(["x := 1", "x < 100 ekan: x := x · 3", "x ni chiqar"], lambda: 243, d="medium")])


def euclid_sub(a, b):
    while a != b:
        if a > b:
            a -= b
        else:
            b -= a
    return a


t05 = tur("Blok-sxemani kuzatish (ijro etish)", "hisob", [
    T("Qo‘lda ijro",
      "Murakkab blok-sxemani kuzatishda sikl va shartlar aralash keladi. Usul: o‘zgaruvchilar jadvali + har qadamda qaysi blokda turganingizni "
      "belgilang. Ko‘p uchraydiganlar: Yevklid algoritmi (katta sondan kichigini ayirib, tenglashguncha — EKUB), raqamlar yig‘indisi (mod 10, "
      "div 10), faktorial, kvadrat tenglama (diskriminant). Testda tez yo‘l: algoritm tanish bo‘lsa (masalan, EKUB), natijani formuladan "
      "toping va kuzatish bilan tasdiqlang."),
    Q("Yevklid algoritmi nimani topadi?", ["ikki sonning eng katta umumiy bo‘luvchisini", "eng kichik umumiy karralini", "kvadrat ildizni", "sonlar yig‘indisini"], 0,
      "To‘g‘ri: EKUB."),
], [M("Tanish algoritm", ["Blok-sxema tanish algoritmmi (EKUB, faktorial, raqamlar yig‘indisi)?", "Natijani formuladan toping.", "1–2 aylanishni kuzatib tasdiqlang."])],
    [q_trace(["a := 36, b := 84", "a ≠ b ekan: agar a > b bo‘lsa a := a − b, aks holda b := b − a", "a ni chiqar"], lambda: euclid_sub(36, 84), d="medium",
             why=["Ayirishli Yevklid — EKUB.", "EKUB(36, 84) = 12."]),
     q_trace(["a := 36, b := 144", "a ≠ b ekan: agar a > b bo‘lsa a := a − b, aks holda b := b − a", "a ni chiqar"], lambda: euclid_sub(36, 144), d="easy"),
     q_trace(["a := 48, b := 18", "b ≠ 0 ekan: r := a mod b; a := b; b := r", "a ni chiqar"], lambda: math.gcd(48, 18), d="medium"),
     q_trace(["n := 6, s := 0", "i := 1 dan n gacha: agar n mod i = 0 bo‘lsa s := s + i", "s ni chiqar"], lambda: 1 + 2 + 3 + 6, d="medium"),
     q_trace(["n := 5913, k := 0", "n > 0 ekan: k := k + 1; n := n div 10", "k ni chiqar"], lambda: 4, d="easy"),
     q_trace(["n := 12345, r := 0", "n > 0 ekan: r := r · 10 + n mod 10; n := n div 10", "r ni chiqar"], lambda: 54321, d="medium"),
     q_trace(["x := 5", "agar x > 3 bo‘lsa x := x + 1, aks holda x := x + 2", "x := x · 1", "x ni chiqar"], lambda: 6, d="easy"),
     q_trace(["m := 0", "x ning qiymatlari 3, 9, 2, 7, 5 ketma-ket olinadi: agar x > m bo‘lsa m := x", "m ni chiqar"], lambda: 9, d="easy"),
     q_trace(["k := 0", "i := 1 dan 20 gacha: agar i mod 3 = 0 yoki i mod 5 = 0 bo‘lsa k := k + 1", "k ni chiqar"], lambda: sum(1 for i in range(1, 21) if i % 3 == 0 or i % 5 == 0), d="medium"),
     q_task(["a, b kiritilsin", "b ≠ 0 ekan: r := a mod b; a := b; b := r", "a chiqarilsin"], "ikki sonning EKUB ini topadi", ["ikki sonning EKUK ini topadi", "a ni b ga bo‘lgandagi qoldiqni",
                                                                                                                         "a va b yig‘indisini"], "Qoldiqli Yevklid algoritmi."),
     q_trace(["n := 10, s := 0", "n > 0 ekan: s := s + n; n := n − 2", "s ni chiqar"], lambda: 10 + 8 + 6 + 4 + 2, d="easy")])


def sq_sum(a, b):
    return sum(i * i for i in range(a, b + 1))


t06 = tur("Yetishmayotgan shart yoki amalni topish", "hisob", [
    T("Variantni qo‘yib ijro eting",
      "«?» o‘rniga qaysi shart yoki amal qo‘yilsa vazifa bajariladi — har variantni o‘rniga qo‘yib, kichik misolda ijro eting. Sikl sharti "
      "chegarani belgilaydi: «b ham kiradi» — i ≤ b; «kirmaydi» — i < b. Yig‘indi uchun S := S + …, ko‘paytma uchun P := P · … . Testda tez "
      "yo‘l: a = 1, b = 2 kabi juda kichik qiymat bilan tekshiring — noto‘g‘ri variant darhol ko‘rinadi."),
    Q("i := 1 dan b gacha (b ham kiradi) takrorlash uchun «i ? b» o‘rniga?", ["i ≤ b", "i < b", "i > b", "i = b"], 0, "To‘g‘ri: b kiradi — ≤."),
], [M("Kichik misol", ["Kichik qiymatlar tanlang (a = 1, b = 2).", "Har variantni qo‘yib ijro eting.", "Kutilgan natija chiqqan variant — javob."])],
    [SQ("S := 0; i := a; [?] ekan: S := S + i · i; i := i + 1. a dan b gacha (b kiradi) kvadratlar yig‘indisi uchun «?» o‘rniga qaysi shart?", "i ≤ b", ["i < b", "i · i < b", "a > b"],
        "a = 1, b = 2: i ≤ b da 1 + 4 = 5 ✓; i < b da faqat 1.", "medium"),
     SQ("P := 1; i := 1; i ≤ n ekan: [?]; i := i + 1. n! uchun «?» o‘rniga?", "P := P · i", ["P := P + i", "P := i", "P := P · n"], "Faktorial — ko‘paytma.", "easy"),
     SQ("S := 0; n > 0 ekan: S := S + n mod 10; [?]. Raqamlar yig‘indisi uchun «?» o‘rniga?", "n := n div 10", ["n := n mod 10", "n := n − 1", "n := n · 10"], "Oxirgi raqamni tashlash.", "medium"),
     SQ("k := 0; i := 1 dan 100 gacha: agar [?] bo‘lsa k := k + 1. 7 ga karrali sonlar soni uchun?", "i mod 7 = 0", ["i div 7 = 0", "i mod 7 = 1", "i = 7"], "Karrali — qoldiq 0."),
     SQ("m := a; agar [?] bo‘lsa m := b. Ikki sondan kattasini topish uchun?", "b > m", ["b < m", "b = m", "a > b"], "b kattaroq bo‘lsa m ni almashtiramiz.", "easy"),
     SQ("S := 0; i := 2; i ≤ 20 ekan: S := S + i; [?]. Faqat juft sonlar yig‘indisi uchun?", "i := i + 2", ["i := i + 1", "i := i · 2", "i := i − 2"], "Juftdan juftga — 2 qadam.", "easy"),
     SQ("b ≠ 0 ekan: r := a mod b; a := b; [?]. EKUB uchun?", "b := r", ["a := r", "r := b", "b := a"], "Qoldiq keyingi bo‘luvchi.", "hard"),
     O("S := 0; i := 3 dan 6 gacha: S := S + i · i. S = ?", sq_sum(3, 6), ["9 + 16 + 25 + 36 = 86."], "easy"),
     SQ("x := 1; [?] ekan: x := x · 2. 1000 dan oshmagan eng katta 2 ning darajasini topish uchun shart?", "x · 2 ≤ 1000", ["x ≤ 1000", "x < 2", "x · 2 > 1000"],
        "Keyingi qadam chegaradan oshmasa davom.", "hard"),
     SQ("Yevklid algoritmi qanday masalani yechadi?", "ikki natural sonning eng katta umumiy bo‘luvchisini topish", ["eng kichik umumiy karralini topish", "kvadrat tenglama ildizlarini topish",
                                                                                                                 "n ta sondan eng kattasini topish"], "EKUB.", "easy"),
     SQ("S := 0; i := 1; i ≤ 10 ekan: [?]; i := i + 1. 1 dan 10 gacha sonlar yig‘indisi uchun?", "S := S + i", ["S := S · i", "S := i", "S := S + 1"], "Yig‘uvchi.", "easy")])

t07 = tur("Blok-sxema va dastur", "hisob", [
    T("Blok ↔ operator",
      "Blok-sxema dasturga to‘g‘ridan o‘giriladi: parallelogramm — input()/print(); to‘g‘ri to‘rtburchak — o‘zlashtirish (x = …); romb — "
      "if/else yoki while sharti; oltiburchak — for. Romb pastga qaytuvchi strelka bilan — sikl (while), qaytmasa — tarmoqlanish (if). "
      "Testda tez yo‘l: qaytuvchi strelka bormi — shunga qarab if va while ni ajrating."),
    Q("Romb blokidan strelka yuqoriga, oldingi blokka qaytadi. Bu qaysi operator?", ["while", "if", "print", "input"], 0, "To‘g‘ri: qaytish — sikl."),
], [M("Moslash", ["Kiritish/chiqarish bloklarini input/print ga moslang.", "Qaytuvchi strelkali romb — while, qaytmaydigan — if.", "Oltiburchak — for."])],
    [SQ("Blok-sxemadagi parallelogramm «x ni kiriting» Python da qanday yoziladi?", "x = int(input())", ["print(x)", "x = x + 1", "if x:"], "Kiritish — input."),
     SQ("Romb «x > 0?», «ha» — print(x), «yo‘q» — print(-x), qaytish yo‘q. Mos Python kodi?", "if x > 0: print(x) else: print(-x)", ["while x > 0: print(x)", "for x in range(0): print(x)",
                                                                                                                                    "print(x > 0)"], "Qaytish yo‘q — if/else.", "medium"),
     SQ("Oltiburchak «i = 1 dan 5 gacha» Python da?", "for i in range(1, 6):", ["for i in range(1, 5):", "while i < 5:", "if i == 5:"], "range oxiri kirmaydi — 6.", "medium"),
     O("for i in range(2, 11, 2) sikli necha marta bajariladi?", len(range(2, 11, 2)), ["2, 4, 6, 8, 10.", "5 marta."], "easy"),
     O("s = 0\nfor i in range(1, 5): s += i\nprint(s) natijasi?", sum(range(1, 5)), ["1 + 2 + 3 + 4 = 10."], "easy"),
     O("x = 7\nif x % 2 == 0: x //= 2\nelse: x = 3 * x + 1\nprint(x) natijasi?", 22, ["7 toq — else: 3 · 7 + 1 = 22."], "easy"),
     O("n = 1\nwhile n < 50: n *= 3\nprint(n) natijasi?", 81, ["1 → 3 → 9 → 27 → 81.", "81 ≥ 50 — chiqish."], "medium"),
     SQ("«S := 0; i := 1; i ≤ n ekan: S := S + i; i := i + 1» qaysi kodga mos?", "s = 0\ni = 1\nwhile i <= n: s += i; i += 1", ["s = 0\nif i <= n: s += i", "s = n * i", "for i in range(n): s = i"],
        "Qaytuvchi sikl — while.", "medium"),
     O("p = 1\nfor i in range(1, 6): p *= i\nprint(p) natijasi?", math.factorial(5), ["1 · 2 · 3 · 4 · 5 = 120."], "easy"),
     O("a, b = 15, 6\nwhile b: a, b = b, a % b\nprint(a) natijasi?", math.gcd(15, 6), ["EKUB(15, 6) = 3."], "medium"),
     SQ("Blok-sxemadagi «Tamom» Python dasturida nimaga mos?", "dastur oxiri (alohida operator shart emas)", ["print()", "input()", "while True:"], "Oval — chegaralar.", "easy")])

ATT = {
    # 182 (Attestatsiya 2024-04) — manba kaliti xato (to'g'ri to'rtburchak), to'g'risi romb
    "4.2.2.01": A("Attestatsiya, 2024-aprel", 0, SQ("Algoritm blok-sxemasining qaysi bloki tarmoqlanuvchi jarayonni ifodalaydi?", "romb", ["to‘g‘ri to‘rtburchak", "parallelogramm", "kvadrat"],
                                                    "Shart (tarmoqlanish) — romb; to‘rtburchak — amal.")),
    # 18298 (Attestatsiya 2026) — rasmli blok-sxemaning matnli shakli
    "4.2.2.02": A("Attestatsiyaga o‘xshash savol", 0, q_task(["P := 1, i := 2", "i ≤ 10 ekan: P := P · i; i := i + 2", "P chiqarilsin"],
                                                             "2 dan 10 gacha juft sonlar ko‘paytmasini chop etadi", ["2 dan 10 gacha juft sonlar yig‘indisini chop etadi",
                                                                                                                     "1 dan 9 gacha sonlar ko‘paytmasini chop etadi",
                                                                                                                     "2 dan 10 gacha barcha sonlar ko‘paytmasini chop etadi"],
                                                             "P — ko‘paytma, i 2 dan 2 qadam bilan 10 gacha.")),
    # 17971 (Attestatsiya 2024-04) — matnli shakl
    "4.2.2.03": A("Attestatsiyaga o‘xshash savol", 0, q_trace(["x := −7", "agar x < 0 bo‘lsa x := x + 2, aks holda x := x − 2", "x ni chiqar"], lambda: -5, d="easy",
                                                              why=["−7 < 0 — «ha» tarmog‘i.", "x = −7 + 2 = −5."])),
    "4.2.2.04": A("Attestatsiyaga o‘xshash savol", 0, q_trace(["S := 0, i := 1", "i ≤ 9 ekan: S := S + i; i := i + 2", "S ni chiqar"], lambda: 1 + 3 + 5 + 7 + 9)),
    # 17900 (Attestatsiya 2024-05) shakli — ayirishli Yevklid
    "4.2.2.05": A("Attestatsiyaga o‘xshash savol", 0, q_trace(["A := 36, B := 90", "A ≠ B ekan: agar A > B bo‘lsa A := A − B, aks holda B := B − A", "A ni chiqar"],
                                                              lambda: euclid_sub(36, 90), why=["Ayirishli Yevklid — EKUB.", "EKUB(36, 90) = 18."])),
    # 23766/19527 (Attestatsiya 2026-10)
    "4.2.2.06": A("Attestatsiya, 2026-oktabr", 0, SQ("Blok-sxema: S := 0; i := a; [?] shart rost ekan: S := S + i · i; i := i + 1; S chiqariladi. «?» o‘rniga qanday shart qo‘yilsa, a dan b gacha "
                                                     "(b ham kiradi) butun sonlar kvadratlari yig‘indisi hisoblanadi?", "i ≤ b", ["a > b", "i · i < b", "i · i ≥ b"],
                                                     "Sanagich i b gacha (b ham) yurishi kerak.", "medium")),
    "4.2.2.07": A("Attestatsiyaga o‘xshash savol", 0, O("s = 0\nfor i in range(1, 11, 3): s += i\nprint(s) natijasi?", sum(range(1, 11, 3)), ["i: 1, 4, 7, 10.", "s = 22."], "easy")),
}

if __name__ == "__main__":
    yoz("4.2.2", [(f"4.2.2.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07], 1)], ATT)

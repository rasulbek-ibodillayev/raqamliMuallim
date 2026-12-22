"""4.2.1 Algoritm tushunchasi va xossalari — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Algoritm va ijrochi", """
**Algoritm** — qo‘yilgan masalani yechish uchun ijrochi bajarishi kerak bo‘lgan aniq ko‘rsatmalarning chekli ketma-ketligi. So‘z IX asr olimi **Muhammad al-Xorazmiy** nomining lotincha yozilishidan («Algoritmi») kelib chiqqan.

**Ijrochi** — algoritmni bajaruvchi: inson, robot, kompyuter, Toshbaqa va boshqalar.

**Ijrochining buyruqlar tizimi (IBT)** — ijrochi bajara oladigan **barcha buyruqlar to‘plami**. Algoritm faqat IBT dagi buyruqlardan tuzilishi kerak.
"""),
    T("Ijrochi turlari", """
- **Formal ijrochi** — buyruqni ma’nosini tushunmasdan, aniq bajaradi (kompyuter, robot).
- **Norasmiy ijrochi** — inson: buyruqni o‘z tajribasi bilan talqin qilishi mumkin.

Ijrochining **muhiti** — u ishlaydigan joy (Robot uchun katakli maydon, Toshbaqa uchun ekran).
"""),
    C("Attestatsiyada diqqat", """
«Ijrochi bajara oladigan barcha buyruqlar to‘plami» — **IBT**. Algoritm emas, dastur emas.
"""),
]

D02 = [
    TB("Algoritm xossalari", ["Xossa", "Ma’nosi"], [
        ["Diskretlik", "algoritm alohida, ketma-ket bajariladigan oddiy qadamlardan iborat"],
        ["Tushunarlilik", "har bir buyruq ijrochining IBT sida bo‘lishi kerak"],
        ["Aniqlik (determinanlik)", "har bir qadam bir ma’noli; bir xil boshlang‘ich ma’lumotlarda natija bir xil"],
        ["Natijaviylik (cheklilik)", "chekli qadamdan keyin natijaga olib keladi"],
        ["Ommaviylik", "bir turdagi masalalar sinfi uchun yaroqli (har xil boshlang‘ich ma’lumotlar bilan)"],
    ]),
    T("Mulohazalarni tekshirish", """
- «Bitta masalani yechadigan algoritm yagona bo‘lmasligi mumkin» — **rost** (masalan, saralashning ko‘p usullari bor).
- «Diskretlik — algoritmni chekli sondagi oddiy ko‘rsatmalar shaklida ifodalash» — **rost**.
- «Algoritm faqat kompyuter uchun tuziladi» — yolg‘on (oshpazlik retsepti ham algoritm).
"""),
    C("Attestatsiyada diqqat", """
**Ommaviylik** — «masalalar sinfi uchun», **tushunarlilik** — «IBT da bo‘lishi», **natijaviylik** — «chekli qadamda natija». Kalit so‘zlar bo‘yicha ajrating.
"""),
]

D03 = [
    T("Algoritmni tasvirlash usullari", """
1. **So‘zli (og‘zaki)** — oddiy tilda qadamlar ketma-ketligi.
2. **Formulali** — matematik formulalar bilan.
3. **Jadvalli** — jadval ko‘rinishida.
4. **Grafik (blok-sxema)** — geometrik shakllar va strelkalar bilan.
5. **Psevdokod** — dasturlash tiliga o‘xshash, lekin erkin yozuv.
6. **Dastur** — dasturlash tilida.
"""),
    TB("Blok-sxema shakllari", ["Shakl", "Vazifasi"], [
        ["Oval (aylana chekkali)", "boshlanish va tugash"],
        ["Parallelogramm", "ma’lumot kiritish va chiqarish"],
        ["To‘g‘ri to‘rtburchak", "amal bajarish, hisoblash (S := S + i)"],
        ["Romb", "shart tekshirish (tarmoqlanish), ikki chiqish: ha / yo‘q"],
        ["Oltiburchak", "parametrli sikl (takrorlash)"],
        ["Yon chiziqli to‘rtburchak", "yordamchi algoritm (protsedura)"],
    ]),
    C("Attestatsiyada diqqat", """
Shart (a > b?) — **romb**, kiritish/chiqarish — **parallelogramm**, boshlanish/tugash — **oval**. Romb ichidagi shart va to‘rtburchak ichidagi amalni chalkashtirmang.
"""),
]

D04 = [
    T("Algoritm turlari", """
- **Chiziqli** — barcha ko‘rsatmalar shartsiz, ketma-ket, bir martadan bajariladi. Masalan, to‘g‘ri to‘rtburchak yuzini hisoblash.
- **Tarmoqlanuvchi** — shartga qarab turli yo‘llardan biri bajariladi. Masalan, kvadrat tenglama ildizlarini diskriminant ishorasiga qarab topish.
- **Takrorlanuvchi (sikl)** — ko‘rsatmalar guruhi bir necha marta takrorlanadi. Masalan, massiv elementlari yig‘indisi.
"""),
    MM("Uch asosiy tuzilma", """
flowchart LR
  subgraph L["Chiziqli"]
    L1["1-amal"] --> L2["2-amal"] --> L3["3-amal"]
  end
  subgraph T["Tarmoqlanuvchi"]
    T1{"shart?"} -- ha --> T2["A"]
    T1 -- yo‘q --> T3["B"]
  end
  subgraph S["Sikl"]
    S1{"davom?"} -- ha --> S2["tana"]
    S2 --> S1
  end
""", "Algoritmning uch asosiy tuzilmasi: chiziqli (amallar ketma-ket), tarmoqlanuvchi (shart bo‘yicha A yoki B), sikl (shart rost ekan tana takrorlanadi)"),
    C("Attestatsiyada diqqat", """
Masalada «har bir element uchun», «n marta», «yig‘indisi» so‘zlari bo‘lsa — **sikl**; «agar … bo‘lsa» — **tarmoqlanish**. Murakkab algoritmlar odatda uchala tuzilmani aralash ishlatadi.
"""),
]

D05 = [
    T("Sonni o‘zgartiruvchi ijrochi", """
Ijrochining buyruqlari raqamlangan bo‘ladi, masalan: **1 — 1 qo‘sh**, **2 — 2 ga ko‘paytir**. Dastur — buyruq raqamlari ketma-ketligi: 1212.

Dasturni bajarish uchun buyruqlarni **chapdan o‘ngga** navbat bilan qo‘llang va har qadam natijasini yozib boring.
"""),
    T("Misol", """
3 sonidan 1212 dasturi:
1. buyruq 1: 3 + 1 = 4
2. buyruq 2: 4 · 2 = 8
3. buyruq 1: 8 + 1 = 9
4. buyruq 2: 9 · 2 = **18**

Teskari masala (sonni berilgan songa aylantiruvchi dastur): oxiridan boshlang — juft bo‘lsa 2 ga bo‘ling, toq bo‘lsa 1 ayiring.
"""),
    SB("python", """
son, dastur = 3, "1212"
for b in dastur:
    son = son + 1 if b == "1" else son * 2
    print("buyruq", b, "→", son)
""", "Dasturni bajarish", "Boshqa son va dastur bilan sinab ko‘ring."),
    C("Attestatsiyada diqqat", """
Buyruqlar tartibi muhim: 12 va 21 har xil natija beradi (3 → 8 va 3 → 7). Har qadamni yozib boring.
"""),
]

D06 = [
    T("Chiziqli va ikkilik qidiruv", """
- **Chiziqli qidiruv** — elementlarni boshidan bittalab tekshirish. Istalgan massivda ishlaydi, eng yomon holda n ta taqqoslash.
- **Ikkilik (binar) qidiruv** — faqat **saralangan** massivda. Har qadamda o‘rta element olinadi: izlanayotgan son undan katta bo‘lsa — o‘ng yarmida, kichik bo‘lsa — chap yarmida qidiruv davom etadi. Murakkabligi **O(log n)**: 1000 elementda ~10 taqqoslash.
"""),
    T("Misol: taqqoslashlarni sanash", """
Massiv (indekslar 0 dan): 1, 4, 9, 15, 20, 26, 33, 41, 50. Izlanadi 41, o‘rta = (chap + o‘ng) // 2.
1. chap = 0, o‘ng = 8 → o‘rta 4 (20): 41 > 20 → chap = 5.
2. chap = 5, o‘ng = 8 → o‘rta 6 (33): 41 > 33 → chap = 7.
3. chap = 7, o‘ng = 8 → o‘rta 7 (41): topildi. Jami **3** taqqoslash.
"""),
    T("Saralash", """
**Pufakchali saralash** — qo‘shni elementlarni solishtirib, kerak bo‘lsa almashtiradi; har o‘tishda eng katta element oxirga «suzib chiqadi». **Tanlash bilan saralash** — har safar eng kichik elementni topib, oldinga qo‘yadi.
"""),
    SB("python", """
a = [1, 4, 9, 15, 20, 26, 33, 41, 50]
x, chap, ong, qadam = 41, 0, len(a) - 1, 0
while chap <= ong:
    orta = (chap + ong) // 2
    qadam += 1
    print(qadam, "-qadam: o‘rta", orta, "→", a[orta])
    if a[orta] == x: break
    if a[orta] < x: chap = orta + 1
    else: ong = orta - 1
""", "Ikkilik qidiruv", "x ni o‘zgartiring va taqqoslashlar sonini kuzating."),
    C("Attestatsiyada diqqat", """
O‘rta indeks **butun bo‘lish** (//) bilan topiladi va indekslar **0 dan** sanaladi. Ikkilik qidiruv saralanmagan massivda ishlamaydi.
"""),
]

D07 = [
    T("Nechta dastur bor?", """
«a sonini b ga aylantiradigan nechta dastur bor?» savolini **dinamik usulda** yechamiz: K(n) — a dan n ga olib boruvchi dasturlar soni.

Buyruqlar «+1» va «×2» bo‘lsa:
- K(a) = 1;
- K(n) = K(n − 1) + K(n / 2), bunda ikkinchi qo‘shiluvchi faqat n juft va n / 2 ≥ a bo‘lsa olinadi.
"""),
    TB("Misol: 3 → 9", ["n", "3", "4", "5", "6", "7", "8", "9"], [
        ["K(n)", "1", "1", "1", "1 + 1 = 2", "2", "2 + 1 = 3", "3"],
    ]),
    T("Hisoblash", """
- K(6) = K(5) + K(3) = 1 + 1 = 2
- K(8) = K(7) + K(4) = 2 + 1 = 3
- K(9) = K(8) = **3** (9 toq — faqat +1 orqali)

Shart qo‘shilsa («trayektoriyada 6 bo‘lsin»), yo‘lni ikkiga bo‘ling: (a → 6) va (6 → b) dasturlar soni ko‘paytiriladi.
"""),
    SB("python", """
a, b = 3, 9
K = {a: 1}
for n in range(a + 1, b + 1):
    K[n] = K[n - 1] + (K[n // 2] if n % 2 == 0 and n // 2 >= a else 0)
print(K)
""", "Dasturlar sonini hisoblash", "a, b ni o‘zgartiring yoki yangi buyruq qo‘shing (+2)."),
    C("Attestatsiyada diqqat", """
Jadvalni **a dan boshlab** to‘ldiring; a dan kichik sonlardan kelish mumkin emas. ×2 dan kelish faqat **juft** sonlar uchun.
"""),
]

if __name__ == "__main__":
    yoz("4.2.1", [("4.2.1.01", D01), ("4.2.1.02", D02), ("4.2.1.03", D03), ("4.2.1.04", D04),
                  ("4.2.1.05", D05), ("4.2.1.06", D06), ("4.2.1.07", D07)])

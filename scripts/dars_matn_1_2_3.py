"""1.2.3 Kodlash va kombinatorika — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Tekis va notekis kodlar", """
- **Tekis (bir tekis) kod** — barcha belgilarning kodlari bir xil uzunlikda. Masalan, ASCII da har belgi 8 bit. Dekodlash oson: xabar 8 tadan bo‘linadi.
- **Notekis kod** — kodlar har xil uzunlikda (Morze alifbosi). Ko‘p uchraydigan belgilarga qisqa kod berilsa, xabar qisqaradi.
"""),
    TB("ASCII: tayanch kodlar", ["Belgi", "O‘nlik kod", "Ikkilik kod"], [
        ["probel", "32", "00100000"], ["0", "48", "00110000"], ["A", "65", "01000001"],
        ["Z", "90", "01011010"], ["a", "97", "01100001"], ["z", "122", "01111010"],
    ]),
    T("Kodni hisoblash", """
Tayanch koddan sanab boring: «D» = 65 + 3 = **68**; «L» = 65 + 11 = 76 = 01001100. Kichik harf katta harfdan **32** ga katta: «e» = 69 + 32 = 101 = 01100101.

**Misol.** «Lenovo»: L 01001100, e 01100101, n 01101110, o 01101111, v 01110110, o 01101111.
"""),
    SB("python", """
soz = "Lenovo"
for b in soz:
    print(b, ord(b), format(ord(b), "08b"))
""", "Belgilarning ASCII kodi", "O‘z ismingizni yozib ko‘ring."),
    C("Attestatsiyada diqqat", """
Katta va kichik harf kodlari **har xil** (A = 65, a = 97). Variantlarni tez tekshirish: kichik harf kodlari 011 bilan, katta harflarniki 010 bilan boshlanadi.
"""),
]

D02 = [
    T("Notekis kodni dekodlash", """
Notekis kodda xabar chapdan o‘ngga o‘qiladi: har qadamda boshidan qaysi kod mos kelishi tekshiriladi.

**Misol.** A — 0, B — 10, C — 110, D — 111. Xabar 100111:
1. «1» — kod emas, «10» — **B**.
2. «0» — **A**.
3. «1», «11», «111» — **D**.
Javob: **BAD**.
"""),
    T("«Qaysi xabar to‘g‘ri kodlangan?»", """
Har bir xabarni oxirigacha ochishga harakat qiling. Agar biror joyda hech bir kod mos kelmasa yoki oxirida ortiqcha bitlar qolsa — xabar noto‘g‘ri.

Kodlar prefiks bo‘lmasa (masalan, D — 010 va E — 0110 ikkalasi ham 01 bilan boshlanadi), bir necha yo‘lni sinash kerak bo‘ladi: har bir tarmoqni oxirigacha tekshiring.
"""),
    SB("python", """
kod = {"0": "A", "10": "B", "110": "C", "111": "D"}
xabar = "100111"
natija, bufer = "", ""
for bit in xabar:
    bufer += bit
    if bufer in kod:
        natija += kod[bufer]
        bufer = ""
print(natija if not bufer else "xato: ortiqcha bitlar " + bufer)
""", "Dekodlash", "xabarni o‘zgartiring; noto‘g‘ri xabar bering va natijani kuzating."),
    C("Attestatsiyada diqqat", """
Bitta mos kelgan kod bilan to‘xtamang — xabar **oxirigacha** qoldiqsiz ochilishi kerak.
"""),
]

D03 = [
    T("Fano sharti", """
**Fano sharti:** hech bir kod boshqa kodning **boshi (prefiksi)** bo‘lmasligi kerak. Bunday kodlar **prefiks kodlar** deyiladi va ular ajratuvchisiz ham bir qiymatli dekodlanadi.

Tekshirish: har bir juft kodni olib, qisqasi uzunining boshida turganmi — qarang.
"""),
    TB("Misollar", ["Kodlar", "Fano sharti", "Sababi"], [
        ["0, 10, 110, 111", "bajariladi", "hech biri boshqasining boshi emas"],
        ["01, 10, 11, 000", "bajariladi", "ikki xonalilar uch xonalining boshi emas"],
        ["0, 01, 11", "bajarilmaydi", "0 — 01 ning boshi"],
        ["10, 11, 101", "bajarilmaydi", "10 — 101 ning boshi"],
    ]),
    MM("Prefiks kod daraxti", """
flowchart TD
  R(("•")) -- "0" --> A["A = 0"]
  R -- "1" --> N1(("•"))
  N1 -- "0" --> B["B = 10"]
  N1 -- "1" --> N2(("•"))
  N2 -- "0" --> Cc["C = 110"]
  N2 -- "1" --> D["D = 111"]
""", "Prefiks kod daraxti: chap shox 0, o‘ng shox 1; kodlar faqat barglarda turadi: A=0, B=10, C=110, D=111"),
    C("Attestatsiyada diqqat", """
Prefiks kod daraxtida kodlar faqat **barglarda** turadi. Agar bir kod boshqa kodga olib boruvchi yo‘lda (ichki tugunda) tursa — Fano sharti buzilgan.
"""),
]

D04 = [
    T("Yangi harf uchun eng qisqa kod", """
Mavjud kodlarni daraxtga joylang va **bo‘sh (band qilinmagan) shoxni** qidiring. Yangi kod:
- mavjud kodlardan birortasi bilan **boshlanmasligi**,
- o‘zi ham mavjud kodlardan birortasining **boshi bo‘lmasligi** kerak.
"""),
    T("Misol", """
A — 0, B — 100, C — 101. D uchun eng qisqa kod?
- Uzunlik 1: «0» band, «1» — B va C ning boshi. Yo‘q.
- Uzunlik 2: «10» — B ning boshi; «11» — hech biri bilan to‘qnashmaydi. ✓

Javob: D = 11, uzunligi **2**.
"""),
    C("Attestatsiyada diqqat", """
Bir xonali kodlardan boshlab tekshiring va har bir nomzodni **ikki tomonlama** solishtiring: u boshqasining boshi emasmi va boshqasi uning boshi emasmi.
"""),
]

D05 = [
    T("Tekis kod uchun minimal bitlar", """
N ta har xil belgini bir xil uzunlikdagi ikkilik kod bilan kodlash uchun kerakli bitlar: **2ⁱ ≥ N** bo‘ladigan eng kichik i.

So‘zni kodlashda faqat **so‘zdagi har xil harflar** sanaladi. So‘z kodining uzunligi = harflar soni (takrorlar bilan) × i.
"""),
    T("Misollar", """
**MATEMATIKA:** har xil harflar M, A, T, E, I, K — 6 ta → 3 bit. So‘zda 10 harf → **30 bit**.

**INFORMATIKA:** har xil harflar A, F, I, K, M, N, O, R, T — 9 ta → **4 bit**. Alifbo tartibida 0 dan raqamlansa: A = 0, F = 1, I = 2, K = 3, M = 4, N = 5, O = 6, R = 7, T = 8 → T kodi **1000**.
"""),
    SB("python", """
import math
soz = "INFORMATIKA"
harflar = sorted(set(soz))
i = math.ceil(math.log2(len(harflar)))
for n, h in enumerate(harflar):
    print(h, format(n, f"0{i}b"))
print("bit:", i, "| so‘z kodi:", len(soz) * i, "bit")
""", "Tekis kod tuzish", "Boshqa so‘zni yozib ko‘ring."),
    C("Attestatsiyada diqqat", """
Harflarni **takrorlarsiz** sanang (A uch marta uchrasa ham — bitta harf). Lekin so‘z kodining uzunligini hisoblashda **barcha** harflar, takrorlari bilan, olinadi.
"""),
]

D06 = [
    T("Ko‘paytirish qoidasi", """
Agar har bir o‘ringa m ta belgidan biri qo‘yilishi mumkin bo‘lsa va o‘rinlar n ta bo‘lsa, turli so‘zlar (kodlar) soni:

**N = mⁿ**

- «+» va «−» dan 6 xonali kod: 2⁶ = **64**.
- Nuqta va tiredan 5 uzunlikdagi signal: 2⁵ = **32**.
- 3 rangli chiroq 4 marta yonadi: 3⁴ = **81**.
"""),
    T("Har o‘rinda har xil tanlov bo‘lsa", """
O‘rinlarda tanlovlar soni har xil bo‘lsa, ular ko‘paytiriladi: N = m₁ · m₂ · … · mₙ.

**Misol.** Avtomobil raqami: 2 harf (26 tadan) va 3 raqam (10 tadan) → 26 · 26 · 10 · 10 · 10 = 676 000.
"""),
    C("Attestatsiyada diqqat", """
Asos — **belgilar soni**, daraja — **o‘rinlar soni**: 3 rang, 4 o‘rin → 3⁴ = 81 (4³ = 64 emas).
"""),
]

D07 = [
    T("Takrorlanmaydigan elementlar", """
Elementlar **takrorlanmasa**, har keyingi o‘rinda tanlov bittaga kamayadi:

N = m · (m − 1) · (m − 2) · …  (n ta ko‘paytuvchi)

- 1, 2, 3 dan raqamlari takrorlanmaydigan 2 xonali son: 3 · 2 = **6**.
- A, B, C, D, E dan 3 harfli so‘z: 5 · 4 · 3 = **60**.
"""),
    T("Cheklovli o‘rinlar", """
Avval **cheklangan o‘rinni** to‘ldiring. Raqamlari takrorlanmaydigan uch xonali sonlar: birinchi raqam 0 bo‘lolmaydi → 9 ta tanlov; ikkinchi — qolgan 9 ta (0 ham kiradi); uchinchi — 8 ta. N = 9 · 9 · 8 = **648**.

Shart «A harfi aniq bir marta qatnashsin» kabi bo‘lsa — A ning o‘rnini tanlang, qolgan o‘rinlarni boshqa harflar bilan to‘ldiring va ko‘paytiring.
"""),
    SB("python", """
from itertools import permutations
sonlar = [p for p in permutations("0123456789", 3) if p[0] != "0"]
print(len(sonlar), "ta;", "".join(sonlar[0]), "...", "".join(sonlar[-1]))
""", "Sanab tekshirish", "Shartni o‘zgartiring, masalan juft sonlarni sanang."),
    C("Attestatsiyada diqqat", """
Son masalasida **birinchi raqam 0 bo‘la olmaydi** — buni hisobga olmaslik eng ko‘p xatoga sabab bo‘ladi.
"""),
]

D08 = [
    T("Uzunligi oraliqdagi kodlar", """
Kod uzunligi bir nechta qiymat olishi mumkin bo‘lsa, har bir uzunlik uchun alohida hisoblab, **qo‘shiladi** (qo‘shish qoidasi).

«+» va «−» dan uzunligi 2 dan 6 gacha kodlar: 2² + 2³ + 2⁴ + 2⁵ + 2⁶ = 4 + 8 + 16 + 32 + 64 = **124**.
"""),
    T("Tez hisoblash formulasi", """
2¹ + 2² + … + 2ⁿ = **2ⁿ⁺¹ − 2**.

Morze alifbosi, uzunlik 1 dan 5 gacha: 2⁶ − 2 = **62**. Uzunlik 1 dan 4 gacha: 2⁵ − 2 = **30**.

Oraliq 1 dan boshlanmasa, kerakmas qismni ayiring: 2 dan 6 gacha = (2⁷ − 2) − 2¹ = 126 − 2 = 124.
"""),
    C("Attestatsiyada diqqat", """
«Kamida 2 ta, ko‘pi bilan 6 ta» — **ikkala chegara ham kiradi**. Uzunlik oraliqda bo‘lsa — ko‘paytirmaysiz, **qo‘shasiz**.
"""),
]

D09 = [
    T("Juftlik biti", """
Uzatishda xatoni aniqlashning eng sodda usuli — **juftlik (paritet) biti**. Kod oxiriga bitta bit qo‘shiladi, shunday qilib birlar soni **juft** bo‘lsin.

- 1101 da birlar 3 ta (toq) → juftlik biti **1** → 11011.
- 1001 da birlar 2 ta (juft) → juftlik biti **0**.

Qabul qiluvchi birlarni sanaydi: toq chiqsa — xato bor. Bu usul **bitta** bitdagi xatoni aniqlaydi, lekin tuzata olmaydi.
"""),
    T("XOR va xatoni tuzatuvchi kodlar", """
**XOR (⊕)** amali ikki bitdan faqat bittasi 1 bo‘lsa 1 beradi. Juftlik biti — barcha bitlarning XOR i.

Xatoni **tuzatish** uchun ko‘proq qo‘shimcha bitlar kerak (masalan, Xemming kodi yoki har bir bitni 3 marta takrorlash: 0 → 000, 1 → 111; qabul qilingan 010 ko‘pchilik bo‘yicha 0 deb tuzatiladi).

**Misol.** Baytlar 11000011, 10101010, 01110011, 00111100 — birlar: 4, 4, **5**, 4 → xato **01110011** da.
"""),
    SB("python", """
baytlar = ["11000011", "10101010", "01110011", "00111100"]
for b in baytlar:
    print(b, "birlar:", b.count("1"), "→", "xato" if b.count("1") % 2 else "ok")
""", "Juftlikni tekshirish", "Bitta bitni o‘zgartirib, natijani kuzating."),
    C("Attestatsiyada diqqat", """
Juftlik biti **ikkita** bit bir vaqtda buzilsa, xatoni sezmaydi — birlar soni yana juft bo‘lib qoladi.
"""),
]

if __name__ == "__main__":
    yoz("1.2.3", [("1.2.3.01", D01), ("1.2.3.02", D02), ("1.2.3.03", D03), ("1.2.3.04", D04), ("1.2.3.05", D05),
                  ("1.2.3.06", D06), ("1.2.3.07", D07), ("1.2.3.08", D08), ("1.2.3.09", D09)])

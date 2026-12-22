"""1.2.1a Sanoq sistemalari — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Sanoq sistemasi nima", """
**Sanoq sistemasi** — sonlarni belgilar (raqamlar) yordamida yozish va ular ustida amal bajarish qoidalari majmui.

- **Nopozitsion** sistemada raqamning qiymati turgan joyiga bog‘liq emas. Masalan, rim raqamlarida X har doim 10 ni bildiradi: XXX = 30.
- **Pozitsion** sistemada raqamning qiymati uning **o‘rniga (razryadiga)** bog‘liq: 333 sonida birinchi 3 — uch yuz, oxirgisi — uch.

Pozitsion sistemaning **asosi** (q) — undagi raqamlar soni. q asosli sistemada 0 dan q − 1 gacha bo‘lgan raqamlar ishlatiladi: ikkilikda 0 va 1, sakkizlikda 0…7, o‘n oltilikda 0…9 va A(10), B(11), C(12), D(13), E(14), F(15).
"""),
    T("Son qaysi sistemada yozilishi mumkin", """
Sondagi **eng katta raqam** asosdan kichik bo‘lishi shart. Demak, sonni yozish mumkin bo‘lgan eng kichik asos = eng katta raqam + 1.

**Misol.** 14362: eng katta raqam 6, demak eng kichik asos **7**. 2A7 da A = 10 bor, demak eng kichik asos **11**.

**Eng katta k xonali son** q asosda barcha raqamlari q − 1 bo‘lgan son: q asosda eng katta uch xonali son 666₇ = 7³ − 1 = 342. Umumiy qoida: q asosdagi eng katta k xonali son = qᵏ − 1, eng kichigi = qᵏ⁻¹.
"""),
    T("Misol: attestatsiya masalasi", """
«14362 ni yozish mumkin bo‘lgan eng kichik asosdagi eng katta uch xonali son x. x ning ikkilik yozuvi necha xonali?»

1. Eng katta raqam 6 → asos 7.
2. x = 666₇ = 7³ − 1 = 342.
3. 2⁸ = 256 ≤ 342 < 512 = 2⁹, demak ikkilikda **9 xonali**.

Xonalar sonini topish qoidasi: 2ᵏ⁻¹ ≤ N < 2ᵏ bo‘lsa, N ikkilikda k xonali.
"""),
    C("Attestatsiyada diqqat", """
Asos eng katta raqamdan **bitta katta**: 7 raqami bor sonning asosi kamida 8. O‘n oltilik harflarni son qiymatiga aylantirishni unutmang: F = 15, demak F qatnashgan son faqat 16 va undan katta asosda yoziladi.
"""),
]

D02 = [
    T("Sonning yoyilgan shakli", """
Pozitsion sistemada har bir razryad asosning darajasiga mos keladi: o‘ngdan birinchi razryad — q⁰, keyingisi — q¹, q², … Sonning **yoyilgan shakli** — har bir raqamni o‘z razryadi og‘irligiga ko‘paytirib qo‘shish:

aₙ…a₁a₀ (q) = aₙ·qⁿ + … + a₁·q¹ + a₀·q⁰

Bu yig‘indini hisoblasak, son **o‘nlik sanoq sistemasiga** o‘tadi. Shuning uchun yoyish — istalgan asosdan o‘nlikka o‘tkazishning asosiy usuli.
"""),
    T("Misollar", """
**1011₂** = 1·2³ + 0·2² + 1·2¹ + 1·2⁰ = 8 + 0 + 2 + 1 = **11**.

**213₈** = 2·8² + 1·8¹ + 3·8⁰ = 128 + 8 + 3 = **139**.

**2F₁₆** = 2·16 + 15 = **47**.

Kasr qismi bo‘lsa, verguldan keyingi razryadlar manfiy darajalar oladi: 0,1₂ = 1·2⁻¹ = 0,5.
"""),
    SB("python", """
son, asos = "1201", 3
natija = 0
for i, r in enumerate(reversed(son)):
    natija += int(r, 16) * asos ** i       # raqam × asos^razryad
    print(r, "×", asos, "^", i)
print("o‘nlikda:", natija, "| tekshiruv:", int(son, asos))
""", "Yoyilgan shaklni hisoblash", "son va asosni o‘zgartiring (asos 2…16)."),
    C("Attestatsiyada diqqat", """
Darajalar **o‘ngdan, noldan** boshlab sanaladi: oxirgi raqam doim q⁰ = 1 ga ko‘paytiriladi. «Yoyish natijasida qaysi sistemadagi son hosil bo‘ladi?» — **o‘nlik**.
"""),
]

D03 = [
    T("Ikkilik sanoq sistemasi", """
Ikkilik sistemada faqat ikki raqam bor: **0** va **1**. Kompyuter barcha axborotni shu ko‘rinishda saqlaydi. Razryad og‘irliklari — 2 ning darajalari: 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024.

**Ikkilikdan o‘nlikka:** 1 turgan razryadlarning og‘irliklarini qo‘shing. 101101₂ = 32 + 8 + 4 + 1 = **45**.
"""),
    T("O‘nlikdan ikkilikka: ketma-ket bo‘lish", """
Sonni 2 ga ketma-ket bo‘lib, qoldiqlarni yozib boring; bo‘linma 0 bo‘lganda to‘xtating. Qoldiqlar **pastdan yuqoriga** o‘qiladi.

**Misol.** 37: 37:2 = 18 (1), 18:2 = 9 (0), 9:2 = 4 (1), 4:2 = 2 (0), 2:2 = 1 (0), 1:2 = 0 (1). Pastdan o‘qiymiz: **100101₂**.

Tezroq usul — 2 ning darajalariga ajratish: 37 = 32 + 4 + 1 → 32, 4 va 1 razryadlariga 1, qolganiga 0: 100101.
"""),
    T("Misol: so‘z masalasi", """
«Pol 18 × 50 m. Bir idish bo‘yoq 1010000₂ m² ga yetadi. Nechta idish kerak?»

1. Maydon: 18 · 50 = 900 m².
2. 1010000₂ = 64 + 16 = 80 m².
3. 900 : 80 = 11,25 → kamida **12** idish. Agar 6 ta idish bor bo‘lsa, yana **6** ta kerak.

So‘z masalalarida avval hamma sonni o‘nlikka o‘tkazing, hisoblang va savol nimani so‘rayotganini qayta o‘qing.
"""),
    SB("python", """
n = 37
print(bin(n), "→", bin(n)[2:])        # o‘nlik → ikkilik
print(int("100101", 2))              # ikkilik → o‘nlik
qoldiqlar = []
while n > 0:
    qoldiqlar.append(n % 2); n //= 2
print("qoldiqlar (pastdan yuqoriga o‘qing):", qoldiqlar[::-1])
""", "Ikkilikka o‘tkazish", "n ni o‘zgartirib, qoldiqlar ketma-ketligini kuzating."),
    C("Attestatsiyada diqqat", """
Qoldiqlar **teskari tartibda** yoziladi — eng ko‘p uchraydigan xato ularni yuqoridan o‘qish. Tekshirish: javobni qaytadan o‘nlikka yoyib ko‘ring.
"""),
]

D04 = [
    T("Ikkilikda qo‘shish", """
Ikkilikda qo‘shish ustun bilan, o‘ngdan chapga bajariladi. Qoidalar:

- 0 + 0 = 0
- 0 + 1 = 1 + 0 = 1
- 1 + 1 = 10 (0 yoziladi, 1 keyingi razryadga o‘tadi)
- 1 + 1 + 1 = 11 (1 yoziladi, 1 o‘tadi)

**Misol.** 1011₂ + 110₂: 1+0 = 1; 1+1 = 10 → 0, 1 o‘tadi; 0+1+1 = 10 → 0, 1 o‘tadi; 1+1 = 10. Javob: **10001₂** (11 + 6 = 17 ✓).
"""),
    T("Ayirish va ko‘paytirish", """
Ayirishda 0 − 1 bo‘lsa, chapdagi razryaddan **qarz** olinadi: qarz olingan joyda 10₂ = 2 bo‘ladi, ya’ni 10 − 1 = 1.

**Misol.** 101011₂ − 10101₂ = 43 − 21 = 22 = **10110₂**.

Ko‘paytirish oddiy: 1·1 = 1, qolgani 0. Ikkilik sonni 2 ga ko‘paytirish — oxiriga **0 qo‘shish** (10₂ · 101₂ = 1010₂), 2ᵏ ga ko‘paytirish — k ta nol qo‘shish.
"""),
    T("Ishonchli usul: o‘nlik orqali", """
Attestatsiyada vaqtni tejash va xatoni kamaytirish uchun ko‘pincha shunday qilinadi:
1. Ikkala sonni o‘nlikka o‘tkazing.
2. Amalni o‘nlikda bajaring.
3. Natijani ikkilikka qaytaring.

**Misol.** Sinfda 10011₂ qiz va 1101₂ o‘g‘il bor, ustoz ham qo‘shiladi. Jami: 19 + 13 + 1 = 33 = **100001₂**. So‘z masalasida kim qo‘shilishi yoki ayrilishini diqqat bilan o‘qing.
"""),
    SB("python", """
a, b = "1011", "110"
x, y = int(a, 2), int(b, 2)
print(a, "+", b, "=", bin(x + y)[2:], f"({x} + {y} = {x + y})")
print(a, "-", b, "=", bin(x - y)[2:], f"({x} - {y} = {x - y})")
print(a, "*", b, "=", bin(x * y)[2:], f"({x} * {y} = {x * y})")
""", "Ikkilikda amallar", "a va b ni o‘zgartiring; ustun bilan o‘zingiz bajarib, natijani solishtiring."),
    C("Attestatsiyada diqqat", """
1 + 1 = **10**, 1 + 1 + 1 = **11** — o‘tkazmani unutmang. Natija variantlarini tez tekshirish: javobni o‘nlikka o‘tkazib, o‘nlikdagi natija bilan solishtiring.
"""),
]

D05 = [
    T("Sakkizlik sistema va triadalar", """
Sakkizlik sistemada raqamlar 0…7. Asosiy xossa: 8 = 2³, shuning uchun **har bir sakkizlik raqam aniq 3 ta ikkilik raqamga (triadaga)** mos keladi.

- **Sakkizlikdan ikkilikka:** har bir raqamni 3 xonali ikkilik kodga almashtiring.
- **Ikkilikdan sakkizlikka:** sonni **o‘ngdan** 3 tadan guruhlang (chap chetdagi guruh to‘lmasa, oldiga 0 qo‘shiladi), har guruhni raqamga almashtiring.
"""),
    TB("Triadalar jadvali", ["8 lik", "0", "1", "2", "3", "4", "5", "6", "7"],
       [["2 lik", "000", "001", "010", "011", "100", "101", "110", "111"]]),
    T("Misollar", """
**5050₈** → 5 = 101, 0 = 000, 5 = 101, 0 = 000 → **101000101000₂**.

**17₈** → 001 111 → oldingi nollar tashlanadi: **1111₂**.

**1101011₂** → o‘ngdan guruhlaymiz: 1 | 101 | 011 → 001 101 011 → **153₈**.
"""),
    C("Attestatsiyada diqqat", """
Har bir raqam **aynan 3 xona** bilan yoziladi: 0 → 000, 2 → 010 (faqat «10» emas!). Guruhlash har doim **o‘ngdan** boshlanadi; chapdan guruhlash — eng ko‘p uchraydigan xato.
"""),
]

D06 = [
    T("Sakkizlikda qo‘shish", """
Sakkizlikda qo‘shish o‘nlikdagidek ustun bilan bajariladi, faqat razryad yig‘indisi **8 ga yetsa**, 8 ayriladi va keyingi razryadga 1 o‘tadi.

**Misol.** 345₈ + 27₈:
1. 5 + 7 = 12 → 12 − 8 = 4, 1 o‘tadi.
2. 4 + 2 + 1 = 7 → 7.
3. 3 → 3.
Javob: **374₈**.

**Tekshirish:** 345₈ = 229, 27₈ = 23, 229 + 23 = 252 = 3·64 + 7·8 + 4 = 374₈ ✓.
"""),
    T("Sakkizlikda ayirish", """
Ayirishda yuqoridagi raqam kichik bo‘lsa, chapdagi razryaddan qarz olinadi va bu razryadga **8** qo‘shiladi.

**Misol.** 52₈ − 17₈: 2 < 7 → qarz: 2 + 8 − 7 = 3; 5 − 1 − 1 = 3. Javob: **33₈** (42 − 15 = 27 = 33₈ ✓).
"""),
    SB("python", """
a, b = "345", "27"
s = int(a, 8) + int(b, 8)
print(a, "+", b, "=", oct(s)[2:], "(8 lik)", "| o‘nlikda:", s)
d = int(a, 8) - int(b, 8)
print(a, "-", b, "=", oct(d)[2:], "(8 lik)")
""", "Sakkizlikda amallar", "Boshqa sonlar bilan sinab ko‘ring: avval qo‘lda, keyin kod bilan."),
    C("Attestatsiyada diqqat", """
Sakkizlikda **8 va 9 raqamlari yo‘q**. Javob variantida 8 yoki 9 qatnashgan bo‘lsa — u darhol noto‘g‘ri.
"""),
]

D07 = [
    T("O‘n oltilik sistema", """
O‘n oltilik sistemada 16 ta raqam bor: 0…9 va A, B, C, D, E, F (10…15). U dasturlashda qisqa yozuv uchun keng ishlatiladi: ranglar (#FF8800), xotira manzillari.

16 = 2⁴, shuning uchun har bir o‘n oltilik raqam **4 ta ikkilik raqamga (tetradaga)** mos keladi. Ikkilikdan o‘n oltilikka o‘tishda son **o‘ngdan 4 tadan** guruhlanadi.
"""),
    TB("Tetradalar (harfli raqamlar)", ["16 lik", "10 lik", "2 lik"],
       [["8", "8", "1000"], ["9", "9", "1001"], ["A", "10", "1010"], ["B", "11", "1011"], ["C", "12", "1100"],
        ["D", "13", "1101"], ["E", "14", "1110"], ["F", "15", "1111"]]),
    T("O‘nlikka o‘tkazish va misollar", """
**7E6₁₆** = 7·16² + 14·16 + 6 = 1792 + 224 + 6 = **2022**.

**FA4₁₆** → F = 1111, A = 1010, 4 = 0100 → **111110100100₂**.

**10111010₂** → 1011 | 1010 → **BA₁₆**.

O‘nlikdan o‘n oltilikka — 16 ga ketma-ket bo‘lish: 300 : 16 = 18 (12 = C), 18 : 16 = 1 (2), 1 → **12C₁₆**.
"""),
    SB("python", """
print(hex(2022), int("7E6", 16))
s = "FA4"
print(" ".join(bin(int(r, 16))[2:].zfill(4) for r in s))   # har raqam — 4 bit
print(int("10111010", 2), hex(int("10111010", 2)))
""", "O‘n oltilik bilan ishlash", "s ga boshqa son yozing va tetradalarni jadval bilan solishtiring."),
    C("Attestatsiyada diqqat", """
Harflarni son sifatida hisoblang: **E = 14**, ko‘pincha 15 deb xato qilinadi. Tetradada 4 = **0100** — oldingi nollarni tashlab yubormang (faqat sonning eng chap boshidagi nollar tashlanadi).
"""),
]

D08 = [
    T("O‘n oltilikda qo‘shish", """
Razryad yig‘indisi **16 ga yetsa**, 16 ayriladi va keyingi razryadga 1 o‘tadi. Hisoblashni harflarning son qiymatlari bilan bajaring.

**Misol.** A5₁₆ + 1B₁₆: 5 + 11 = 16 → 0, 1 o‘tadi; 10 + 1 + 1 = 12 = C. Javob: **C0₁₆**.

**Misol.** 1F₁₆ + 1 = 15 + 1 = 16 → 0, 1 o‘tadi → **20₁₆**.
"""),
    T("O‘n oltilikda ayirish", """
Yuqoridagi raqam kichik bo‘lsa, chapdan qarz olinadi va razryadga **16** qo‘shiladi.

**Misol.** D035₁₆ − BCD₁₆ (ustunlarni tekislaymiz: D035 − 0BCD):
1. 5 − D(13): qarz → 21 − 13 = 8.
2. 3 − 1 − C(12): 2 − 12 → qarz → 18 − 12 = 6.
3. 0 − 1 − B(11): qarz → 15 − 11 = 4.
4. D(13) − 1 − 0 = 12 = C.
Javob: **C468₁₆**.
"""),
    SB("python", """
a, b = "D035", "BCD"
print(a, "-", b, "=", hex(int(a, 16) - int(b, 16))[2:].upper())
print("A5 + 1B =", hex(0xA5 + 0x1B)[2:].upper())
""", "O‘n oltilikda amallar", "Boshqa sonlarni yozing; natijani avval qo‘lda hisoblang."),
    C("Attestatsiyada diqqat", """
Qarz olinganda razryadga **16** qo‘shiladi (o‘nlikdagidek 10 emas). Shubha bo‘lsa — ikkala sonni o‘nlikka o‘tkazib, natijani tekshiring.
"""),
]

D09 = [
    MM("O‘tkazish yo‘llari", """
flowchart TD
  Q["q asosli son"] -- "yoyilgan shakl" --> D["O‘nlik son"]
  D -- "q ga ketma-ket bo‘lish" --> Q
  B["Ikkilik son"] -- "3 tadan guruh" --> O["Sakkizlik"]
  B -- "4 tadan guruh" --> H["O‘n oltilik"]
  O -- "har raqam → 3 bit" --> B
  H -- "har raqam → 4 bit" --> B
""", "Sanoq sistemalari orasida o‘tkazish: q asosdan o‘nlikka yoyish, o‘nlikdan q asosga bo‘lish; ikkilik, sakkizlik va o‘n oltilik orasida 3 va 4 bitli guruhlar"),
    T("Har xil asosli sonlar bilan ifoda", """
Ifodada turli asosdagi sonlar bo‘lsa, eng ishonchli yo‘l — **hammasini o‘nlikka o‘tkazish**, hisoblash, keyin natijani kerakli asosga qaytarish.

**Misol.** 11₁₆ − 111₈ + 1110111₂ = 17 − 73 + 119 = **63**.

**Misol.** «8B₁₆ + 25₈ dan nechta son kichik?» 8B₁₆ = 139, 25₈ = 21, yig‘indi 160. Variantlarni o‘nlikka o‘tkazib, 160 bilan solishtiramiz.
"""),
    T("O‘nlikdan istalgan asosga", """
O‘nlikdan q asosga — sonni **q ga ketma-ket bo‘lish**, qoldiqlarni pastdan yuqoriga o‘qish. Qoldiq 9 dan katta bo‘lsa, harf bilan yoziladi.

**Misol.** 100 ni 3 likka: 100:3 = 33 (1), 33:3 = 11 (0), 11:3 = 3 (2), 3:3 = 1 (0), 1:3 = 0 (1) → **10201₃**.

Ikkilik ↔ sakkizlik ↔ o‘n oltilik orasida o‘nlikdan o‘tmasdan, ikkilik orqali (guruhlar bilan) o‘tish tezroq: 2F₁₆ = 0010 1111₂ = 101 111₂ = 57₈.
"""),
    SB("python", """
def asosga(n, q):
    raqam = "0123456789ABCDEF"
    s = ""
    while n > 0:
        s = raqam[n % q] + s
        n //= q
    return s or "0"

ifoda = int("11", 16) - int("111", 8) + int("1110111", 2)
print("natija:", ifoda, "| 3 likda:", asosga(ifoda, 3), "| 16 likda:", asosga(ifoda, 16))
""", "Istalgan asosga o‘tkazish", "ifodani o‘zgartiring yoki asosga() ni boshqa asos bilan chaqiring."),
    C("Attestatsiyada diqqat", """
Ifodadagi har bir sonning **asosiga** qarang — 111₈ va 111₂ butunlay boshqa sonlar (73 va 7). Hisoblashdan oldin har birini alohida o‘nlikka o‘tkazib yozib qo‘ying.
"""),
]

if __name__ == "__main__":
    yoz("1.2.1a", [("1.2.1a.01", D01), ("1.2.1a.02", D02), ("1.2.1a.03", D03), ("1.2.1a.04", D04), ("1.2.1a.05", D05),
                   ("1.2.1a.06", D06), ("1.2.1a.07", D07), ("1.2.1a.08", D08), ("1.2.1a.09", D09)])

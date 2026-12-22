"""4.1.2 Graflar va jadvallar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Graf", """
**Graf** — **uchlar** (nuqtalar) va ularni tutashtiruvchi **qirralar** (chiziqlar) to‘plami. Graf shaharlar va yo‘llar, do‘stlar va tanishlik, kompyuterlar va tarmoq kabi bog‘lanishlarni tasvirlaydi.

- **Uchning darajasi** — undan chiqadigan qirralar soni.
- **Yo‘nalishli graf** — qirralar strelka (bir tomonlama yo‘l).
- **Vaznli graf** — qirralarga son (masofa, narx) yozilgan.
- **To‘liq graf** — har bir uch qolgan barcha uchlar bilan tutashgan.
"""),
    T("Ikkita muhim formula", """
**1. Darajalar yig‘indisi = 2 × qirralar soni**, chunki har bir qirra ikki uchga tegishli.
Darajalar 4, 3, 3, 2, 2 → yig‘indi 14 → qirralar **7**.

**2. To‘liq grafdagi qirralar:** n(n − 1) / 2.
4 uchli to‘liq graf: 4 · 3 / 2 = **6**; 7 uchli: 7 · 6 / 2 = **21**.
"""),
    C("Attestatsiyada diqqat", """
Darajalar yig‘indisi doim **juft** bo‘ladi. To‘liq graf formulasida 2 ga bo‘lishni unutmang — har bir qirra ikki marta sanalmasin.
"""),
]

D02 = [
    T("Grafni jadval bilan berish", """
Graf **qo‘shnilik jadvali (matritsasi)** bilan beriladi: satr va ustunlarda uchlar, kesishgan katakda — ular orasidagi qirra (vazn yoki 1). Yo‘nalishsiz grafda jadval **diagonalga nisbatan simmetrik**.

Uchning darajasi — uning satridagi **to‘ldirilgan kataklar** soni.
"""),
    TB("Misol: qo‘shnilik jadvali", ["", "A", "B", "C", "D"], [
        ["A", "", "4", "2", ""], ["B", "4", "", "1", "5"], ["C", "2", "1", "", "8"], ["D", "", "5", "8", ""],
    ]),
    T("Jadvalni o‘qish", """
Yuqoridagi jadvalda: A — B va C bilan (daraja 2), B — A, C, D bilan (daraja 3), C — A, B, D (daraja 3), D — B, C (daraja 2).

Ro‘yxat ko‘rinishida berilsa (A–B: 4; A–C: 2; …), uchning darajasi — shu harf qatnashgan **juftliklar soni**.
"""),
    C("Attestatsiyada diqqat", """
Ro‘yxatda uchni ikkala tomonda ham qidiring: «B–D» va «D–E» — ikkalasi ham D ning qirrasi.
"""),
]

D03 = [
    T("Eng qisqa yo‘l", """
Vaznli grafda A dan D ga eng qisqa yo‘lni topish uchun **barcha mumkin bo‘lgan yo‘llarni** solishtirish yoki bosqichma-bosqich eng kichik masofalarni yangilab borish (Deykstra usuli) kerak.

To‘g‘ridan-to‘g‘ri yo‘l har doim eng qisqasi emas!
"""),
    MM("Misol graf", """
flowchart LR
  A((A)) -- 7 --- B((B))
  A -- 3 --- C((C))
  C -- 2 --- B
  B -- 2 --- D((D))
  C -- 8 --- D
""", "Vaznli graf: A–B 7, A–C 3, C–B 2, B–D 2, C–D 8"),
    T("Yechim", """
A dan D ga yo‘llar:
- A → B → D: 7 + 2 = 9
- A → C → D: 3 + 8 = 11
- A → C → B → D: 3 + 2 + 2 = **7** ← eng qisqa

Deykstra g‘oyasi: har qadamda boshlanishdan eng yaqin hali qayta ishlanmagan uchni olib, uning qo‘shnilariga masofani yangilang.
"""),
    C("Attestatsiyada diqqat", """
Oraliq uch orqali aylanib o‘tish ko‘pincha qisqaroq bo‘ladi — hamma yo‘lni yozib chiqing. Yo‘lda bir uchdan ikki marta o‘tish foydasiz.
"""),
]

D04 = [
    T("Yo‘nalishli grafdagi yo‘llar soni", """
Bir tomonlama yo‘llar berilsa, A dan F ga nechta yo‘l borligini **dinamik usulda** hisoblash qulay:

**Uchga yo‘llar soni = unga kiruvchi strelkalar boshidagi uchlarga yo‘llar sonining yig‘indisi.**

Boshlang‘ich uch uchun yo‘llar soni 1. Uchlarni shunday tartibda hisoblang: har biriga kiruvchi barcha uchlar oldinroq hisoblangan bo‘lsin.
"""),
    T("Misol", """
Yo‘llar: A→B, A→C, B→C, B→D, C→D, C→E, D→E.
- A = 1
- B = A = 1
- C = A + B = 2
- D = B + C = 3
- E = C + D = **5**
"""),
    SB("python", """
yollar = [("A","B"), ("A","C"), ("B","C"), ("B","D"), ("C","D"), ("C","E"), ("D","E")]
soni = {"A": 1}
for uch in "BCDE":
    soni[uch] = sum(soni[a] for a, b in yollar if b == uch)
    print(uch, "=", soni[uch])
""", "Yo‘llar sonini hisoblash", "Yo‘llarni o‘zgartiring; uchlar tartibi to‘g‘ri bo‘lishi kerak."),
    C("Attestatsiyada diqqat", """
Faqat uchga **kiruvchi** strelkalarni qo‘shing, chiquvchilarni emas. Biror shaharga albatta kirish (yoki kirmaslik) sharti bo‘lsa, yo‘lni ikki qismga ajratib ko‘paytiring.
"""),
]

D05 = [
    T("Daraxt", """
**Daraxt** — sikllarsiz bog‘langan graf: istalgan ikki uch orasida **aynan bitta** yo‘l bor. Ierarxik tuzilmalar daraxt shaklida bo‘ladi: papkalar tizimi, oila shajarasi, tashkilot tuzilmasi.

- **Ildiz** — eng yuqoridagi uch.
- **Barglar** — farzandi yo‘q uchlar.
- **Sath** — ildizdan masofa.
"""),
    T("Formulalar", """
**Qirralar soni = uchlar soni − 1.**
18 uchli daraxt → 17 qirra; 25 qirrali daraxt → 26 uch.

**To‘liq ikkilik daraxt** (har bir ichki uchda 2 ta farzand), k sath: uchlar soni = 2ᵏ − 1.
3 sath → 7 uch; 5 sath → 31 uch. Oxirgi sathdagi barglar — 2ᵏ⁻¹.
"""),
    C("Attestatsiyada diqqat", """
Daraxtda qirralar doim uchlardan **bitta kam**. Sathlarni ildizdan 1 dan boshlab sanang (agar shart boshqacha demasa).
"""),
]

D06 = [
    T("Yutuq strategiyasi", """
Ikki o‘yinchili o‘yinlarda har bir holat **yutuq (W)** yoki **yutqiziq (L)** bo‘ladi:
- Holat **W**, agar kamida bitta yurish raqibni **L** holatga olib borsa.
- Holat **L**, agar barcha yurishlar raqibni **W** holatga olib borsa.

Tahlil **oxiridan** boshlanadi: o‘yinni bir yurishda tugatish mumkin bo‘lgan holatlar — W.
"""),
    T("Misol: +1 yoki ×2, 12 ga yetgan yutadi", """
- S ≥ 6: ×2 bilan darhol 12 ga yetiladi → **W**.
- S = 5: yurishlar → 6 (W) yoki 10 (W) → **L**.
- S = 4: → 5 (L) bor → **W**.
- S = 3: → 4 (W) yoki 6 (W) → **L**.
- S = 2: → 3 (L) → **W**.
- S = 1: → 2 (W) → **L**.

L holatlarda **ikkinchi** o‘yinchi yutadi: S = 1, 3, 5.
"""),
    SB("python", """
N = 12
holat = {}
for s in range(N - 1, 0, -1):
    yurish = [s + 1, s * 2]
    holat[s] = "W" if any(y >= N or holat.get(y) == "L" for y in yurish) else "L"
print({s: holat[s] for s in sorted(holat)})
""", "Holatlarni hisoblash", "N va yurishlarni o‘zgartiring (masalan, +1, +2)."),
    C("Attestatsiyada diqqat", """
Savol kim yutishini so‘raydi: **birinchi** o‘yinchi W holatlarda, **ikkinchi** o‘yinchi L holatlarda yutadi. Tahlilni katta S dan kichikka qarab olib boring.
"""),
]

if __name__ == "__main__":
    yoz("4.1.2", [("4.1.2.01", D01), ("4.1.2.02", D02), ("4.1.2.03", D03), ("4.1.2.04", D04),
                  ("4.1.2.05", D05), ("4.1.2.06", D06)])

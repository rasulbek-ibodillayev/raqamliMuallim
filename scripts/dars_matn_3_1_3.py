"""3.1.3 Mantiqiy sxemalar — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Mantiqiy elementlar (ventillar)", """
Kompyuterning barcha qurilmalari eng oddiy elektron sxemalar — **mantiqiy elementlardan (ventillardan)** tuziladi. Har bir element bitta mantiqiy amalni bajaradi: kirishlarga 0 yoki 1 (signal yo‘q/bor) beriladi, chiqishda natija hosil bo‘ladi.
"""),
    TB("Asosiy elementlar", ["Element", "Amal", "Chiqish 1 bo‘ladi, agar…"], [
        ["EMAS (NOT, inverter)", "¬A", "kirish 0 bo‘lsa"],
        ["VA (AND, kon’yunktor)", "A ∧ B", "barcha kirishlar 1 bo‘lsa"],
        ["YOKI (OR, diz’yunktor)", "A ∨ B", "kamida bitta kirish 1 bo‘lsa"],
        ["Istisno YOKI (XOR)", "A ⊕ B", "kirishlar har xil bo‘lsa"],
        ["VA-EMAS (NAND)", "¬(A ∧ B)", "kamida bitta kirish 0 bo‘lsa"],
        ["YOKI-EMAS (NOR)", "¬(A ∨ B)", "barcha kirishlar 0 bo‘lsa"],
    ]),
    T("Sxemadagi belgilar", """
Sxemalarda elementlar to‘rtburchak ichida belgi bilan chiziladi: **&** — VA, **1** — YOKI, **=1** — XOR; chiqishdagi kichik **doiracha** — inkor (EMAS).
"""),
    C("Attestatsiyada diqqat", """
YOKI elementi **faqat** barcha kirishlar 0 bo‘lganda 0 beradi; VA elementi faqat barcha kirishlar 1 bo‘lganda 1 beradi. «Kirishlar har xil bo‘lsa 1» — **XOR**.
"""),
]

D02 = [
    T("Sxema natijasini hisoblash", """
Signal sxemada **chapdan o‘ngga** (kirishdan chiqishga) o‘tadi. Har bir elementning chiqishini navbat bilan hisoblang:

1. Faqat kirishlarga bog‘langan elementlardan boshlang.
2. Natijani keyingi element kirishiga uzating.
3. Oxirgi element chiqishi — sxema natijasi.
"""),
    MM("Namuna sxema", """
flowchart LR
  A(["A"]) --> N1["1: EMAS"]
  A --> V2["2: VA"]
  B(["B"]) --> V2
  N1 --> Y3["3: YOKI"]
  V2 --> Y3
  Y3 --> F(["F"])
""", "Sxema: A EMAS elementiga, A va B VA elementiga, ikkala chiqish YOKI elementiga; YOKI chiqishi F"),
    T("Misol", """
Yuqoridagi sxema: F = ¬A ∨ (A ∧ B). A = 1, B = 0 bo‘lsin:
1. EMAS: ¬1 = 0.
2. VA: 1 ∧ 0 = 0.
3. YOKI: 0 ∨ 0 = **0**.

Barcha holatlarni tekshirsak: A = 0 → ¬A = 1 → F = 1 (2 holat); A = 1, B = 1 → F = 1; faqat **A = 1, B = 0** da F = 0. Demak «yolg‘on» holatlar soni — **1**.
"""),
    C("Attestatsiyada diqqat", """
Har bir element chiqishini sxemaning **yoniga yozib** boring — xotirada saqlashga urinish xatoga olib keladi.
"""),
]

D03 = [
    T("Sxemadan ifoda yozish", """
Sxemadan formula yozish uchun har bir elementning ifodasini kirishlaridan boshlab tuzing va keyingi elementga **qavs ichida** uzating.

**Misol.** 1-element YOKI (A, B) → A ∨ B; 2-element EMAS (C) → ¬C; 3-element VA (1, 2) → **(A ∨ B) ∧ ¬C**.
"""),
    MM("(A ∨ B) ∧ ¬C", """
flowchart LR
  A(["A"]) --> Y1["1: YOKI"]
  B(["B"]) --> Y1
  C(["C"]) --> N2["2: EMAS"]
  Y1 --> V3["3: VA"]
  N2 --> V3
  V3 --> F(["F"])
""", "Sxema: A va B YOKI elementiga, C EMAS elementiga, ikkala chiqish VA elementiga, natija F = (A ∨ B) ∧ ¬C"),
    T("XOR ni asosiy elementlardan yig‘ish", """
F = (A ∨ B) ∧ ¬(A ∧ B) sxemasi: A va B YOKI elementiga hamda VA elementiga beriladi, VA chiqishi inkor qilinadi, so‘ng ikkala natija VA elementida birlashadi. Bu ifoda **XOR** ga teng: kirishlar har xil bo‘lsa 1.
"""),
    C("Attestatsiyada diqqat", """
Oxirgi element **asosiy amal** bo‘ladi: u VA bo‘lsa — formula (…) ∧ (…) ko‘rinishida. Qavslarni to‘g‘ri qo‘yish — javobni tanlashning kaliti.
"""),
]

D04 = [
    T("Ifodadan sxema qurish", """
Har bir mantiqiy amal — alohida element (inkor ham). Kerakli elementlar soni = ifodadagi **amallar soni**.

**Misol.** (A ∧ ¬B) ∨ ¬C: ¬B (1), ∧ (2), ¬C (3), ∨ (4) → **4** element.

**Misol.** (A ∨ B) ∧ ¬(A ∧ B): ∨, ∧, ¬, ∧ → **4** element.

Qurish tartibi — amallar ustuvorligi bo‘yicha: avval inkorlar va qavs ichidagilar, oxirida asosiy amal.
"""),
    SB("python", """
ifoda = "(A ∧ ¬B) ∨ ¬C"
amallar = sum(ifoda.count(b) for b in "¬∧∨→⊕")
print("elementlar soni:", amallar)
""", "Elementlarni sanash", "Boshqa ifoda yozing; har bir belgi bitta element."),
    C("Attestatsiyada diqqat", """
**Inkor ham alohida element** — uni sanashni unutish eng ko‘p uchraydigan xato. Bitta o‘zgaruvchi ikki joyda ishlatilsa ham, u kirish — element emas.
"""),
]

D05 = [
    T("Yarim summator", """
Kompyuter qo‘shishni mantiqiy elementlar yordamida bajaradi. **Yarim summator** ikkita bitni qo‘shadi:
- **S (yig‘indi)** = A ⊕ B
- **P (ko‘chirish, keyingi razryadga)** = A ∧ B

1 + 1 = 10₂ → S = 0, P = 1.
"""),
    TB("Yarim summator", ["A", "B", "S", "P"], [["0", "0", "0", "0"], ["0", "1", "1", "0"], ["1", "0", "1", "0"], ["1", "1", "0", "1"]]),
    T("To‘liq summator", """
**To‘liq summator** uchta bitni qo‘shadi: A, B va oldingi razryaddan kelgan ko‘chirish C:
- S = A ⊕ B ⊕ C — birlar soni **toq** bo‘lsa 1;
- P = 1, agar kamida **ikkita** kirish 1 bo‘lsa.

A = 1, B = 1, C = 1: 1 + 1 + 1 = 11₂ → S = **1**, P = 1. A = 1, B = 0, C = 1 → 10₂ → S = 0, P = **1**.
"""),
    C("Attestatsiyada diqqat", """
Yig‘indi biti — **XOR** (birlar soni toq bo‘lsa 1), ko‘chirish — VA (yarim summatorda) yoki «kamida ikkita 1» (to‘liq summatorda).
"""),
]

if __name__ == "__main__":
    yoz("3.1.3", [("3.1.3.01", D01), ("3.1.3.02", D02), ("3.1.3.03", D03), ("3.1.3.04", D04), ("3.1.3.05", D05)])

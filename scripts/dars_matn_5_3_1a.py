"""5.3.1a Python: asoslar va tarmoqlanish — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, MM, T, TB, yoz

D01 = [
    T("print va input", """
**print()** — ekranga chiqaradi. Bir nechta qiymat vergul bilan berilsa, ular orasiga **probel** qo‘yiladi. Ikki maxsus parametr:
- **sep** — qiymatlar orasidagi ajratuvchi (standart: probel);
- **end** — oxiriga qo‘shiladigan belgi (standart: yangi qator \\n).

**input()** — klaviaturadan satr o‘qiydi; son kerak bo‘lsa, **int(input())** yoki float(input()).
"""),
    KOD("sep va end", """
print("A", "B", "C", sep="")
print(1, 2, 3, sep="-", end=";")
print("tamom")
print("Olma", end=" ;\\n")
""", natija="ABC\n1-2-3;tamom\nOlma ;"),
    T("Kodni o‘qish", """
- sep="" — qiymatlar orasida hech narsa yo‘q: ABC.
- end=";" — yangi qatorga o‘tilmaydi, shuning uchun keyingi print shu qatorda davom etadi.
- end=" ;\\n" — oxiriga « ;» va yangi qator qo‘shiladi.
"""),
    C("Attestatsiyada diqqat", """
**end** yangi qatorni almashtiradi: end="" bo‘lsa, keyingi print **shu qatorda** davom etadi. input() har doim **satr** qaytaradi: input() + input() — satrlarni ulaydi.
"""),
]

D02 = [
    TB("Turlar va o‘zgartirish", ["Ifoda", "Natija", "Izoh"], [
        ["int('25')", "25", "satr → butun son"], ["int(7.9)", "7", "kasr qism tashlanadi (yaxlitlanmaydi)"],
        ["float('2.5')", "2.5", "satr → haqiqiy son"], ["str(12) + '3'", "'123'", "satrlar ulanadi"],
        ["'3' * 3", "'333'", "satr takrorlanadi"], ["bool(0), bool('')", "False", "0 va bo‘sh satr — False"],
        ["round(2.5), round(3.5)", "2, 4", "juft songa yaxlitlash"],
    ]),
    KOD("Amallar", """
a = 17
b = 5
print(a // b, a % b, a / b)
print(a // b * b + a % b)
print(-a // b, abs(-a) % b)
print(str(a) + str(b), a + b)
""", natija="3 2 3.4\n17\n-4 2\n175 22"),
    C("Attestatsiyada diqqat", """
**a // b * b + a % b = a** — har doim. int() **kasrni tashlaydi** (int(-2.7) = −2), // esa **pastga** yaxlitlaydi (−17 // 5 = −4).
"""),
]

D03 = [
    T("if operatori", """
**if** shart rost bo‘lsa, unga tegishli blok bajariladi. Blok **chekinish (4 ta probel)** bilan belgilanadi; shartdan keyin **ikki nuqta** majburiy.

Taqqoslash amallari: ==, !=, <, >, <=, >=. Natija — True yoki False. Diqqat: **=** — qiymat berish, **==** — tenglikni tekshirish.
"""),
    KOD("Chekinish muhim", """
x = 4
y = 0
if x > 5:
    y = y + 10
    x = x * 2
y = y + x
print(x, y)
""", natija="4 4"),
    T("Kuzatish", """
x = 4 → 4 > 5 yolg‘on → chekinishdagi **ikkala** qator ham bajarilmaydi. y = y + x qatori chekinishsiz — u **har doim** bajariladi: y = 4. Natija: **4 4**.
"""),
    C("Attestatsiyada diqqat", """
Qaysi qator if ichida ekanini **chekinish** bo‘yicha aniqlang. Taqqoslash natijasini chop etish mumkin: print(3 > 5) → **False**.
"""),
]

D04 = [
    T("if–else va mantiqiy amallar", """
**else** — shart yolg‘on bo‘lganda bajariladigan blok. Shartlarni birlashtirish:
- **and** — ikkalasi ham rost;
- **or** — kamida bittasi rost;
- **not** — inkor.

Python’da ketma-ket taqqoslash mumkin: **1 <= x <= 8** (1 <= x and x <= 8).
"""),
    T("Shaxmat masalalari", """
Koordinatalar (x1, y1) va (x2, y2), 1–8:
- **Ruh (ladya)**: x1 == x2 or y1 == y2
- **Fil**: abs(x1 − x2) == abs(y1 − y2)
- **Farzin**: ruh **yoki** fil sharti
- **Shoh**: abs(x1 − x2) <= 1 and abs(y1 − y2) <= 1
- **Ot**: (abs(dx), abs(dy)) — (1, 2) yoki (2, 1)
"""),
    KOD("Fil va ruh", """
x1, y1, x2, y2 = 2, 3, 5, 6
if abs(x1 - x2) == abs(y1 - y2):
    print("fil")
else:
    print("fil emas")
print(x1 == x2 or y1 == y2)
""", natija="fil\nFalse"),
    C("Attestatsiyada diqqat", """
Bo‘sh bo‘lmagan satr, noldan farqli son — **True**; 0, "", [] — **False**. Shoh sharti — **and** bilan (ikkala yo‘nalishda ham ko‘pi bilan 1 katak).
"""),
]

D05 = [
    T("elif zanjiri", """
Ko‘p tarmoqli tanlov uchun **if – elif – else**. Shartlar **yuqoridan pastga** tekshiriladi va **birinchi rost** shartning bloki bajariladi; qolganlari tekshirilmaydi.

if x > 10: …  elif x > 5: …  else: …  — x = 7 bo‘lsa, faqat **elif** bloki bajariladi.
"""),
    KOD("Tartib muhim", """
for ball in [95, 72, 40]:
    if ball >= 60:
        print(ball, "o‘tdi")
    elif ball >= 90:
        print(ball, "a’lo")
    else:
        print(ball, "yiqildi")
""", natija="95 o‘tdi\n72 o‘tdi\n40 yiqildi"),
    T("Nega 95 «a’lo» emas?", """
95 >= 60 — birinchi shart rost, shuning uchun elif umuman tekshirilmaydi. To‘g‘ri tartib — eng **qat’iy** shartdan boshlash: avval >= 90, keyin >= 60.

Alohida if lar zanjiri esa boshqacha ishlaydi: har bir if mustaqil tekshiriladi va bir nechta blok bajarilishi mumkin.
"""),
    C("Attestatsiyada diqqat", """
**elif** — faqat bitta tarmoq; ketma-ket **if** lar — bir nechta tarmoq. Kodni o‘qishda ikkalasini farqlang.
"""),
]

D06 = [
    T("Ichma-ich shartlar", """
if ichida yana if bo‘lishi mumkin. Ichki shart faqat tashqi shart rost bo‘lganda tekshiriladi. Kuzatishda **chekinishlar** darajasiga qarang.
"""),
    MM("Misol: ichma-ich if", """
flowchart TD
  A{"a > b?"} -- ha --> B{"a > c?"}
  A -- yo‘q --> E{"b > c?"}
  B -- ha --> R1["m = a"]
  B -- yo‘q --> R2["m = c"]
  E -- ha --> R3["m = b"]
  E -- yo‘q --> R4["m = c"]
""", "Uch sonning kattasini topish: a > b bo‘lsa a va c solishtiriladi, aks holda b va c"),
    KOD("Uch sonning kattasi", """
a, b, c = 3, 9, 5
if a > b:
    if a > c:
        m = a
    else:
        m = c
else:
    if b > c:
        m = b
    else:
        m = c
print(m, max(a, b, c))
""", natija="9 9"),
    C("Attestatsiyada diqqat", """
**else** qaysi if ga tegishli ekanini chekinish belgilaydi. Kuzatishda har bir shartning qiymatini (True/False) yozib boring.
"""),
]

if __name__ == "__main__":
    yoz("5.3.1a", [("5.3.1a.01", D01), ("5.3.1a.02", D02), ("5.3.1a.03", D03), ("5.3.1a.04", D04),
                   ("5.3.1a.05", D05), ("5.3.1a.06", D06)])

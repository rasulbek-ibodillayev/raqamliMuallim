"""5.3.1d Python: funksiyalar va modullar — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, T, TB, yoz

D01 = [
    T("Funksiya", """
**Funksiya** — nomlangan, qayta ishlatiladigan kod bo‘lagi. **def** bilan e’lon qilinadi, **return** bilan natija qaytaradi:

def yuz(a, b):
    return a * b

- a, b — **parametrlar**; chaqirishda beriladigan qiymatlar — **argumentlar**.
- return bo‘lmasa, funksiya **None** qaytaradi.
- return bajarilgach funksiya darhol tugaydi.
- **lambda** — bir qatorli funksiya: kv = lambda x: x * x.
"""),
    KOD("Funksiyalar", """
def tekshir(n):
    if n % 3 == 0:
        return True
    return False

natijalar = [tekshir(x) for x in [4, 9, 12, 7]]
print(natijalar.count(True))
kv = lambda x: x * x
print(kv(5) + kv(2))
def salom():
    print("salom")
print(salom())
""", natija="2\n29\nsalom\nNone"),
    C("Attestatsiyada diqqat", """
print(f()) funksiya return qilmasa **None** chiqaradi. return dan keyingi qatorlar bajarilmaydi.
"""),
]

D02 = [
    T("Lokal va global o‘zgaruvchilar", """
- **Lokal** o‘zgaruvchi — funksiya ichida yaratilgan; faqat shu funksiya ichida ko‘rinadi.
- **Global** o‘zgaruvchi — funksiyadan tashqarida yaratilgan; funksiya ichida **o‘qish** mumkin.
- Funksiya ichida global o‘zgaruvchini **o‘zgartirish** uchun **global** kalit so‘zi kerak. Aks holda funksiya ichidagi qiymat berish yangi lokal o‘zgaruvchi yaratadi.
"""),
    KOD("global va lokal", """
x = 10
def f():
    x = 5
    return x
def g():
    global x
    x = x + 1
print(f(), x)
g()
g()
print(x)
""", natija="5 10\n12"),
    C("Attestatsiyada diqqat", """
global siz funksiya ichidagi x = 5 tashqaridagi x ni **o‘zgartirmaydi**. global bilan esa har chaqiruv tashqi qiymatni o‘zgartiradi.
"""),
]

D03 = [
    T("Rekursiya", """
**Rekursiya** — funksiyaning o‘zini o‘zi chaqirishi. Ikki qismi bo‘lishi shart:
1. **Bazaviy shart** — rekursiyani to‘xtatadi (masalan, n <= 1 bo‘lsa 1 qaytar).
2. **Rekursiv qadam** — masalani kichikroq masalaga keltiradi.

Bazaviy shart bo‘lmasa, funksiya cheksiz chaqiriladi va **RecursionError** (stek to‘lishi) yuz beradi.
"""),
    KOD("Faktorial va Fibonachchi", """
def fakt(n):
    if n <= 1:
        return 1
    return n * fakt(n - 1)

def fib(n):
    if n <= 2:
        return 1
    return fib(n - 1) + fib(n - 2)

print(fakt(5), fib(10))
""", natija="120 55"),
    C("Attestatsiyada diqqat", """
Fibonachchida bazaviy qiymatlar qanday berilganiga qarang: f(1) = f(2) = 1 yoki f(0) = 0, f(1) = 1 — natija bir pog‘onaga siljiydi.
"""),
]

D04 = [
    T("Rekursiv funksiyani hisoblash: jadval usuli", """
Rekursiv funksiya qiymatini topishda chaqiruvlar daraxtini chizish shart emas. **Pastdan yuqoriga** jadval to‘ldiring: bazaviy qiymatlardan boshlab, har bir keyingi n uchun formulani qo‘llang.

**Misol.** f(n) = f(n − 1) + 2 · f(n − 2), f(1) = 1, f(2) = 2:
"""),
    TB("Jadval", ["n", "1", "2", "3", "4", "5", "6"], [["f(n)", "1", "2", "2 + 2 = 4", "4 + 4 = 8", "8 + 8 = 16", "16 + 16 = 32"]]),
    KOD("Tekshirish", """
def f(n):
    if n == 1:
        return 1
    if n == 2:
        return 2
    return f(n - 1) + 2 * f(n - 2)
print([f(n) for n in range(1, 7)])
""", natija="[1, 2, 4, 8, 16, 32]"),
    C("Attestatsiyada diqqat", """
Juft va toq n uchun har xil formula bo‘lsa (if n % 2 == 0 …), jadvalni ehtiyotkorlik bilan to‘ldiring — har bir n uchun qaysi tarmoq ishlashini alohida aniqlang.
"""),
]

D05 = [
    T("Modullar", """
**Modul** — tayyor funksiyalar to‘plami. Ulanish usullari:
- import math → math.sqrt(16)
- from math import sqrt, pi → sqrt(16)
- import random as r → r.randint(1, 6)
"""),
    TB("math moduli", ["Funksiya", "Vazifa", "Misol"], [
        ["sqrt(x)", "kvadrat ildiz", "sqrt(25) = 5.0"], ["ceil(x)", "yuqoriga (kattaroq butun songa) yaxlitlash", "ceil(2.1) = 3"],
        ["floor(x)", "pastga (kichikroq butun songa) yaxlitlash", "floor(2.9) = 2"], ["degrees(x)", "radiandan gradusga", "degrees(pi) = 180.0"],
        ["radians(x)", "gradusdan radianga", "radians(180) = 3.14…"], ["gcd(a, b)", "EKUB", "gcd(12, 18) = 6"],
        ["factorial(n)", "n!", "factorial(5) = 120"], ["pi", "π soni", "3.141592…"],
    ]),
    KOD("math misollari", """
import math
print(math.ceil(-2.5), math.floor(-2.5), int(-2.5))
print(math.gcd(24, 36), math.factorial(4), int(math.sqrt(50)))
""", natija="-2 -3 -2\n12 24 7"),
    C("Attestatsiyada diqqat", """
Manfiy sonlarda: **ceil(−2.5) = −2**, **floor(−2.5) = −3**. random.randint(a, b) — **b ham kiradi**, randrange(a, b) — kirmaydi.
"""),
]

D06 = [
    TB("Faylni ochish rejimlari", ["Rejim", "Vazifa"], [
        ["'r'", "o‘qish (fayl bo‘lishi shart)"],
        ["'w'", "yozish: fayl yangidan yaratiladi, eski matn o‘chadi"],
        ["'a'", "oxiriga qo‘shish: mavjud matn saqlanadi"],
        ["'r+'", "o‘qish va yozish"],
    ]),
    T("Fayl bilan ishlash", """
with open('fayl.txt', 'r', encoding='utf-8') as f:
    matn = f.read()

- **read()** — butun faylni bitta satr sifatida;
- **readline()** — bitta qator; **readlines()** — qatorlar ro‘yxati;
- **write(s)** — satr yozish (yangi qator uchun '\\n' qo‘shish kerak).

**with** bloki tugaganda fayl avtomatik yopiladi.
"""),
    C("Attestatsiyada diqqat", """
**'w'** eski matnni **o‘chiradi**, **'a'** esa oxiriga qo‘shadi. write() satr qabul qiladi: f.write(5) xato beradi, f.write(str(5)) to‘g‘ri.
"""),
]

if __name__ == "__main__":
    yoz("5.3.1d", [("5.3.1d.01", D01), ("5.3.1d.02", D02), ("5.3.1d.03", D03), ("5.3.1d.04", D04),
                   ("5.3.1d.05", D05), ("5.3.1d.06", D06)])

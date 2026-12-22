"""5.1 Dasturlash asoslari — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, MM, T, TB, yoz

D01 = [
    T("Dasturlash tili", """
**Dastur** — kompyuter bajarishi uchun dasturlash tilida yozilgan algoritm. **Dasturlash tili** — dastur yozish uchun sun’iy til: aniq lug‘at (kalit so‘zlar) va yozish qoidalari (sintaksis) bor.

- **Quyi darajali tillar** (mashina kodi, assembler) — protsessor buyruqlariga yaqin, tez, lekin yozish qiyin.
- **Yuqori darajali tillar** (Python, C, Java, JavaScript) — inson tiliga yaqin, o‘qish va yozish oson.
"""),
    TB("Mashhur tillar", ["Til", "Muallif, yil", "Asosiy qo‘llanilishi"], [
        ["Fortran", "J. Bekus, 1957", "ilmiy hisoblashlar (birinchi yuqori darajali tillardan)"],
        ["Pascal", "N. Virt, 1970", "o‘qitish"],
        ["C", "D. Ritchi, 1972", "operatsion tizimlar (UNIX), tizimli dasturlar"],
        ["C++", "B. Straustrup, 1983", "o‘yinlar, katta dasturlar"],
        ["Python", "Gvido van Rossum, 1991", "AI, ma’lumotlar tahlili, avtomatlashtirish, o‘qitish"],
        ["Java", "J. Gosling, 1995", "Android ilovalari, korporativ tizimlar"],
        ["JavaScript", "B. Eyx, 1995", "veb-sahifalar"],
    ]),
    T("Tarixdan", """
**Ada Lavleys** (XIX asr) — Charlz Bebbijning analitik mashinasi uchun dastur yozgan, **birinchi dasturchi** hisoblanadi; Ada tili uning nomi bilan atalgan.
"""),
    C("Attestatsiyada diqqat", """
Operatsion tizimlar yozish uchun yaratilgan til — **C** (UNIX shu tilda yozilgan). Python muallifi — **Gvido van Rossum**.
"""),
]

D02 = [
    T("Translyatorlar", """
Kompyuter faqat **mashina kodini** tushunadi. Yuqori darajali tildagi dasturni mashina kodiga **translyator** o‘giradi. Uning ikki turi bor:

- **Kompilyator** — dasturni **to‘laligicha** o‘qib, mashina kodiga tarjima qiladi va bajariladigan **yaxlit faylga** (.exe) yig‘adi. Keyin dastur translyatorsiz ishlaydi. C, C++, Pascal.
- **Interpretator** — dasturni **qatorma-qator** tarjima qilib, darhol bajaradi; alohida fayl yaratmaydi. Python, JavaScript.
"""),
    MM("Kompilyator va interpretator", """
flowchart TD
  K1["Dastur matni"] --> K2["Kompilyator"] --> K3["Bajariladigan fayl (.exe)"] --> K4["Ishga tushirish"]
  I1["Dastur matni"] --> I2["Interpretator:<br/>qator → tarjima → bajarish"] --> I3["Natija"]
""", "Kompilyator dastur matnini bajariladigan faylga o‘giradi, interpretator esa qatorma-qator tarjima qilib darhol bajaradi"),
    C("Attestatsiyada diqqat", """
«To‘laligicha o‘qib, **yaxlit faylga** yig‘adi» — **kompilyator**. «Qatorma-qator bajaradi» — **interpretator**. Python dasturlari odatda interpretator bilan bajariladi.
"""),
]

D03 = [
    T("O‘zgaruvchi va qiymat berish", """
**O‘zgaruvchi** — xotiradagi nomlangan joy, unda qiymat saqlanadi. Python’da qiymat **=** belgisi bilan beriladi (o‘zlashtirish): o‘ng tomon hisoblanadi va natija chapdagi nomga yoziladi.

O‘zgaruvchi nomi harf yoki _ bilan boshlanadi, harf, raqam va _ dan iborat; katta-kichik harf farqlanadi (son va Son — har xil). Kalit so‘zlar (if, for, print emas!) nom bo‘la olmaydi.
"""),
    TB("Asosiy turlar", ["Tur", "Misol", "Izoh"], [
        ["int", "5, -12", "butun son"], ["float", "3.14, 2.0", "haqiqiy son (nuqta bilan)"],
        ["str", "'salom', \"12\"", "satr (qo‘shtirnoq ichida)"], ["bool", "True, False", "mantiqiy"],
    ]),
    KOD("Satr va sonlar", """
a = "12"
b = 12
print(a * 2)        # satr takrorlanadi
print(b * 2)        # son ko‘paytiriladi
f, i = "Karimov Bek".split()
print(i, f)
""", natija="1212\n24\nBek Karimov"),
    C("Attestatsiyada diqqat", """
"12" va 12 — har xil turlar: "12" * 2 = "1212", 12 * 2 = 24. **split()** satrni probellar bo‘yicha bo‘laklarga ajratadi; s[:-3] — oxirgi 3 belgisiz satr.
"""),
]

D04 = [
    TB("Arifmetik amallar", ["Amal", "Ma’nosi", "Misol"], [
        ["+  -  *", "qo‘shish, ayirish, ko‘paytirish", "7 * 3 = 21"],
        ["/", "bo‘lish (natija doim float)", "7 / 2 = 3.5"],
        ["//", "butun bo‘lish", "7 // 2 = 3"],
        ["%", "qoldiq", "7 % 2 = 1"],
        ["**", "daraja", "2 ** 5 = 32"],
    ]),
    T("Raqamlarni ajratish", """
Butun sonning raqamlarini // va % bilan ajratish attestatsiyada juda ko‘p uchraydi:
- **n % 10** — birliklar raqami;
- **n // 10 % 10** — o‘nliklar raqami;
- **n // 100 % 10** — yuzliklar raqami;
- **n // 10** — oxirgi raqamsiz son.

Ustuvorlik: ** → *, /, //, % → +, −. Teng ustuvorlikdagi amallar chapdan o‘ngga (** dan tashqari — u o‘ngdan chapga).
"""),
    KOD("Raqamlar", """
n = 4827
print(n % 10, n // 10 % 10, n // 100 % 10, n // 1000)
print(2 ** 3 ** 2, (2 ** 3) ** 2)
print(-7 // 2, -7 % 2)
""", natija="7 2 8 4\n512 64\n-4 1"),
    C("Attestatsiyada diqqat", """
**2 ** 3 ** 2 = 2 ** 9 = 512** (daraja o‘ngdan chapga). Manfiy sonda // **pastga** yaxlitlaydi: −7 // 2 = −4, −7 % 2 = 1.
"""),
]

D05 = [
    T("Dasturlash muhiti", """
**IDE (Integrated Development Environment)** — integrallashgan dasturlash muhiti: dastur yozish (muharrir), ishga tushirish, xatolarni qidirish (otladchik) vositalarini bitta dasturda birlashtiradi.

Python uchun: **IDLE** (Python bilan birga o‘rnatiladi), **PyCharm**, **VS Code**, **Thonny**; onlayn — Replit, Google Colab.
"""),
    TB("Dastur fayllari kengaytmalari", ["Til", "Kengaytma"], [
        ["Python", ".py"], ["C / C++", ".c / .cpp"], ["Java", ".java"], ["JavaScript", ".js"], ["Pascal", ".pas"], ["Scratch", ".sb3"],
    ]),
    C("Attestatsiyada diqqat", """
«Yozish, ishga tushirish va xatolarni qidirishni birlashtirgan dastur» — **IDE**. Python fayli — **.py**.
"""),
]

D06 = [
    T("Xato turlari", """
- **Sintaktik xato** — til qoidasi buzilgan (qavs yopilmagan, ikki nuqta tushib qolgan). Dastur umuman ishlamaydi: SyntaxError.
- **Bajarilish vaqtidagi xato** — dastur ishlab turib to‘xtaydi: nolga bo‘lish (ZeroDivisionError), noma’lum o‘zgaruvchi (NameError), turlar mos emas (TypeError).
- **Mantiqiy xato** — dastur ishlaydi, lekin **natija noto‘g‘ri** (formula xato, shart teskari). Eng qiyin topiladigan xato.

**Otladka (sozlash)** — xatolarni topish va tuzatish.
"""),
    KOD("Kuzatish: natijani qadam-baqadam toping", """
x = 10
y = x // 3
x = x - y * 2
y = y + x
print(x, y)
""", natija="4 7"),
    T("Kodni kuzatish usuli", """
Har qatordan keyin o‘zgaruvchilar qiymatini yozing:
1. x = 10
2. y = 10 // 3 = 3
3. x = 10 − 3 · 2 = 4
4. y = 3 + 4 = 7
Natija: **4 7**.
"""),
    C("Attestatsiyada diqqat", """
O‘zgaruvchining **joriy** qiymatidan foydalaning: 3-qatordan keyin x endi 10 emas, 4. Jadval bilan kuzatish xatoni deyarli yo‘q qiladi.
"""),
]

if __name__ == "__main__":
    yoz("5.1", [("5.1.01", D01), ("5.1.02", D02), ("5.1.03", D03), ("5.1.04", D04), ("5.1.05", D05), ("5.1.06", D06)])

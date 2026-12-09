"""Dars oqimiga ko'rgazmali bloklar (09.12): kod muhiti (sandbox), sxema (mermaid → SVG), jadvallar va ikkinchi yechish usuli.

Mavzu skriptlari (scripts/oqim_<mavzu>.py) faqat matn, savol va usullarni yozadi; bu skript tayyor JSON ga
ko'rgazmali bloklarni qo'shadi. Takror ishga tushirish xavfsiz: avval `data.viz` belgili bloklar olib tashlanadi,
so'ng qayta qo'yiladi. Sxema SVG si faqat Mermaid matni o'zgarganda qayta chiziladi (mmdc, ai_service/diagrams.py).
Bloklar darsning birinchi turidagi birinchi matn blokidan keyin qo'yiladi (o'qish → ko'rish → sinab ko'rish).

    python scripts/oqim_vizual.py            # hammasi
    python scripts/oqim_vizual.py 5.3.2 7.1  # tanlangan mavzular
Kod muhiti namunalari savollar kodini takrorlamaydi — o'quvchi savol javobini muhitda «ko'chirib» olmasin.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OQIM = ROOT / "app" / "content" / "oqim"


def SB(lang, code, title="Sinab ko‘ring", izoh=""):
    d = {"lang": lang, "code": code.strip("\n") + "\n", "title": title, "viz": 1}
    if izoh:
        d["izoh"] = izoh
    return {"kind": "sandbox", "data": d}


def MM(title, code, alt=""):
    return {"kind": "mermaid", "data": {"title": title, "code": code.strip() + "\n", "alt": alt or title, "viz": 1}}


def TB(title, head, rows):
    return {"kind": "table", "data": {"title": title, "head": head, "rows": rows, "viz": 1}}


PY_IZOH = "Kodni o‘zgartirib, natija qanday o‘zgarishini kuzating. print() bilan natija chiqariladi."
JS_IZOH = "Kodni o‘zgartirib ko‘ring. Natija console.log() bilan chiqariladi."
HTML_IZOH = "Kodni o‘zgartirib, «Ishga tushirish» tugmasini bosing — sahifa pastda ko‘rinadi (xavfsizlik uchun bu yerda skriptlar ishlamaydi)."
SQL_IZOH = "Har ishga tushirishda yangi baza yaratiladi: avval jadval tuziladi, keyin so‘rov bajariladi."

SQL_BAZA = """CREATE TABLE teachers (id INTEGER PRIMARY KEY, name TEXT, category TEXT, experience INTEGER);
INSERT INTO teachers VALUES
 (1, 'Aliyev', 'professor', 22), (2, 'Karimova', 'dotsent', 12),
 (3, 'Rasulov', 'katta o‘qituvchi', 8), (4, 'Nazarova', 'professor', 17),
 (5, 'Toshev', 'assistent', 3);
CREATE TABLE classes (id INTEGER PRIMARY KEY, title TEXT, teacher_id INTEGER);
INSERT INTO classes VALUES (1, '9-A', 2), (2, '10-B', 1), (3, '11-V', 4), (4, '8-G', 2);
"""

SANDBOX = {
    # 5.1 — dasturlash asoslari (Python)
    "5.1.03": SB("python", """
narx = 1200
soni = 3
jami = narx * soni
print("Jami:", jami)
soni = soni + 2          # qiymat qayta beriladi
print("Yangi soni:", soni, "| jami o‘zgarmadi:", jami)
print(type(narx), type(2.5), type("matn"))
""", izoh=PY_IZOH),
    "5.1.04": SB("python", """
print(7 + 2 * 3)      # avval ko‘paytirish
print((7 + 2) * 3)    # qavs birinchi
print(2 ** 3 ** 2)    # daraja o‘ngdan chapga
print(17 // 5, 17 % 5, 17 / 5)
""", izoh=PY_IZOH),
    "5.1.06": SB("python", """
# Xatoni toping va tuzating: dastur 1 dan 5 gacha sonlar yig‘indisini chiqarishi kerak
s = 0
for i in range(1, 5):
    s = s + i
print(s)   # kutilgan natija: 15
""", izoh="Mantiqiy xato: dastur ishlaydi, lekin natija noto‘g‘ri. Tuzatib, qayta ishga tushiring."),
    # 5.3.1a
    "5.3.1a.01": SB("python", """
ism = "Dilnoza"
yosh = 16
print("Salom,", ism)
print(ism, "ning yoshi", yosh, sep=" | ")
print("A", "B", end="!")
print(" keyingi qator")
""", izoh=PY_IZOH),
    "5.3.1a.02": SB("python", """
a, b = 23, 5
print(a / b, a // b, a % b)
print(int("12") + 3, str(12) + "3")
print(round(3.756, 1), abs(-8), 2 ** 10)
""", izoh=PY_IZOH),
    "5.3.1a.03": SB("python", """
ball = 74
if ball >= 60:
    print("O‘tdi")
print("Tekshiruv tugadi")   # bu qator har doim bajariladi
""", izoh=PY_IZOH),
    "5.3.1a.04": SB("python", """
x = 7
if x % 2 == 0 and x > 0:
    print("musbat juft")
else:
    print("juft musbat emas")
print(3 or 0, 0 or "bo‘sh", not 0, 2 and 9)
""", izoh=PY_IZOH),
    "5.3.1a.05": SB("python", """
ball = 83
if ball >= 86:
    baho = 5
elif ball >= 71:
    baho = 4
elif ball >= 55:
    baho = 3
else:
    baho = 2
print("Baho:", baho)
""", izoh=PY_IZOH),
    "5.3.1a.06": SB("python", """
a, b = 3, -2
if a > 0:
    if b > 0:
        print("ikkalasi musbat")
    else:
        print("faqat a musbat")
else:
    print("a musbat emas")
""", izoh=PY_IZOH),
    # 5.3.1b
    "5.3.1b.01": SB("python", """
for i in range(2, 12, 4):
    print(i, end=" ")
print()
print(list(range(5)), list(range(10, 0, -3)))
""", izoh=PY_IZOH),
    "5.3.1b.02": SB("python", """
n = 1
qadam = 0
while n < 100:
    n = n * 3
    qadam += 1
print("n =", n, "| qadamlar:", qadam)
""", izoh=PY_IZOH),
    "5.3.1b.03": SB("python", """
for i in range(1, 10):
    if i % 4 == 0:
        continue      # 4 va 8 tashlab ketiladi
    if i == 7:
        break         # 7 da sikl to‘xtaydi
    print(i, end=" ")
else:
    print("break bo‘lmadi")
""", izoh=PY_IZOH),
    "5.3.1b.04": SB("python", """
for i in range(1, 4):
    qator = ""
    for j in range(1, 4):
        qator += str(i * j) + " "
    print(qator)
""", izoh="Ichki sikl tashqi siklning har qadamida to‘liq aylanadi. Kodni o‘zgartirib ko‘ring."),
    "5.3.1b.05": SB("python", """
s, k = 0, 0
for i in range(3, 15, 3):
    s += i
    k += 1
    print("i =", i, "s =", s, "k =", k)   # kuzatish jadvali
""", izoh="Har qadamda o‘zgaruvchilar qiymati chiqariladi — qo‘lda tuzgan jadvalingiz bilan solishtiring."),
    "5.3.1b.06": SB("python", """
n = 2024
yig = 0
while n > 0:
    yig += n % 10     # oxirgi raqam
    n //= 10          # oxirgi raqamni olib tashlash
print("Raqamlar yig‘indisi:", yig)
""", izoh=PY_IZOH),
    # 5.3.1c
    "5.3.1c.01": SB("python", """
s = "informatika"
print(s[0], s[-1], s[2:5], s[::-1])
print(s.upper(), s.count("a"), s.find("m"), len(s))
""", izoh=PY_IZOH),
    "5.3.1c.02": SB("python", """
a = [10, 20, 30]
a.append(40)
a.insert(1, 15)
a.remove(30)
print(a, len(a), a[-2])
""", izoh=PY_IZOH),
    "5.3.1c.03": SB("python", """
a = [3, 8, 1, 6]
print(max(a), min(a), sum(a), sorted(a))
juftlar = [x for x in range(1, 11) if x % 2 == 0]
print(juftlar)
""", izoh=PY_IZOH),
    "5.3.1c.04": SB("python", """
t = (1, 2, 3)
s = {3, 1, 3, 2, 1}          # takrorlar olib tashlanadi
d = {"olma": 5, "nok": 2}
d["uzum"] = 7
print(t[1], s, len(s))
print(d, d.get("nok"), list(d.keys()))
""", izoh=PY_IZOH),
    "5.3.1c.05": SB("python", """
a = [7, 3, 9, 1]
for i in range(len(a)):
    for j in range(len(a) - 1 - i):
        if a[j] > a[j + 1]:
            a[j], a[j + 1] = a[j + 1], a[j]
    print(i + 1, "-o‘tish:", a)
""", izoh="Pufakchali saralash: har o‘tishdan keyin ro‘yxat holatini kuzating."),
    # 5.3.1d
    "5.3.1d.01": SB("python", """
def kvadrat(x):
    return x * x

kub = lambda x: x ** 3
print(kvadrat(4), kub(2), kvadrat(kub(2)))
""", izoh=PY_IZOH),
    "5.3.1d.02": SB("python", """
k = 1
def oshir():
    global k
    k = k + 10
    m = 5          # lokal: funksiyadan tashqarida ko‘rinmaydi
    return m
oshir()
print(k)
""", izoh=PY_IZOH),
    "5.3.1d.03": SB("python", """
def fakt(n):
    if n <= 1:          # to‘xtash sharti
        return 1
    return n * fakt(n - 1)
print(fakt(5))
""", izoh=PY_IZOH),
    "5.3.1d.04": SB("python", """
def f(n):
    if n <= 1:
        return 1
    return f(n - 1) + 2 * f(n - 2)
for n in range(0, 7):
    print("f(", n, ") =", f(n))
""", izoh="Jadval usuli: kichik n dan boshlab qiymatlarni ketma-ket hisoblang va natija bilan solishtiring."),
    "5.3.1d.05": SB("python", """
import math, random
print(math.sqrt(49), math.pi, math.factorial(5))
print(math.ceil(2.1), math.floor(2.9), math.gcd(12, 18))
print(random.randint(1, 6))   # har safar boshqacha
""", izoh=PY_IZOH),
    "5.3.1d.06": SB("python", """
with open("ballar.txt", "w") as f:
    f.write("85\\n72\\n90\\n")
with open("ballar.txt") as f:
    ballar = [int(q) for q in f]
print(ballar, "o‘rtacha:", sum(ballar) / len(ballar))
""", izoh="Fayl muhitning vaqtinchalik xotirasida yaratiladi va sahifa yopilganda o‘chadi."),
    # 5.3.2 — JavaScript
    "5.3.2.01": SB("js", """
console.log("Salom, JavaScript!");
let yil = 2026;
console.log("Yil:", yil, typeof yil);
""", izoh=JS_IZOH),
    "5.3.2.02": SB("js", """
let a = "7", b = 2;
console.log(a + b, a - b, a * b);
console.log(typeof a, typeof b, typeof true, typeof undefined);
console.log(7 == "7", 7 === "7");
""", izoh=JS_IZOH),
    "5.3.2.03": SB("js", """
console.log(17 % 5, 2 ** 4, 10 / 4);
let x = 5;
x += 3; x *= 2;
console.log(x, x++ , x, ++x);
console.log(true && "ha", 0 || "zaxira", !1);
""", izoh=JS_IZOH),
    "5.3.2.04": SB("js", """
let kun = 3, nom;
switch (kun) {
  case 1: nom = "Dushanba"; break;
  case 3: nom = "Chorshanba"; break;
  default: nom = "Boshqa kun";
}
console.log(nom, kun > 5 ? "dam olish" : "ish kuni");
""", izoh=JS_IZOH),
    "5.3.2.05": SB("js", """
let s = 0;
for (let i = 2; i <= 10; i += 2) s += i;
console.log("Juftlar yig‘indisi:", s);
let n = 1;
while (n < 50) n *= 3;
console.log("n =", n);
""", izoh=JS_IZOH),
    "5.3.2.06": SB("js", """
let a = 1, b = 1;
for (let i = 0; i < 5; i++) {
  [a, b] = [b, a + b];
  console.log("qadam", i + 1, "a =", a, "b =", b);
}
""", izoh="Har qadamda qiymatlar chiqariladi — kuzatish jadvalini tekshiring."),
    "5.3.2.07": SB("js", """
let a = [5, 2, 8];
a.push(1);
console.log(a, a.length, a.indexOf(8));
function kvadrat(x) { return x * x; }
console.log(a.map(kvadrat), a.filter(x => x > 2));
""", izoh=JS_IZOH),
    "5.3.2.08": SB("js", """
// Brauzerda: tugma.addEventListener("click", bosildi) — hodisa ro‘y berganda funksiya chaqiriladi.
// Bu yerda hodisani taqlid qilamiz (DOM o‘rniga oddiy obyekt):
let k = 0;
function bosildi(hodisa) {
  k++;
  console.log(hodisa.type, "→", hodisa.target, "| bosishlar:", k);
}
bosildi({type: "click", target: "button#tugma"});
bosildi({type: "click", target: "button#tugma"});
""", izoh="Hodisa ishlovchisi — oddiy funksiya: brauzer uni hodisa obyekti bilan chaqiradi."),
    # 7.1 — SQL
    "7.1.03": SB("sql", SQL_BAZA + """
-- Jadvaldagi barcha yozuvlar (qatorlar) va maydonlar (ustunlar)
SELECT * FROM teachers;
""", izoh=SQL_IZOH),
    "7.1.07": SB("sql", SQL_BAZA + """
SELECT name, experience FROM teachers
WHERE category = 'dotsent' OR experience BETWEEN 5 AND 10;
""", izoh=SQL_IZOH),
    "7.1.08": SB("sql", SQL_BAZA + """
SELECT category, COUNT(*) AS soni, AVG(experience) AS ortacha
FROM teachers GROUP BY category ORDER BY soni DESC;
""", izoh=SQL_IZOH),
    "7.1.09": SB("sql", SQL_BAZA + """
SELECT classes.title, teachers.name
FROM classes JOIN teachers ON classes.teacher_id = teachers.id
ORDER BY classes.title;
""", izoh=SQL_IZOH),
    "7.1.10": SB("sql", SQL_BAZA + """
INSERT INTO teachers VALUES (6, 'Yusupova', 'dotsent', 9);
UPDATE teachers SET experience = experience + 1 WHERE category = 'assistent';
DELETE FROM teachers WHERE id = 3;
SELECT * FROM teachers;
""", izoh=SQL_IZOH),
    # 10.1 — HTML
    "10.1.01": SB("html", """
<!DOCTYPE html>
<html>
<head><title>Mening sahifam</title></head>
<body>
  <h1>Salom!</h1>
  <p>Bu mening birinchi veb-sahifam.</p>
</body>
</html>
""", izoh=HTML_IZOH),
    "10.1.02": SB("html", """
<p><b>qalin</b>, <i>kursiv</i>, <u>tagi chizilgan</u>, <s>o‘chirilgan</s></p>
<p>H<sub>2</sub>O va x<sup>2</sup></p>
<p><font color="red" size="5">katta qizil</font> matn</p>
""", izoh=HTML_IZOH),
    "10.1.03": SB("html", """
<h1>1-darajali sarlavha</h1>
<h3>3-darajali sarlavha</h3>
<p>Abzats matni.<br>Yangi qator.</p>
<ol type="A" start="3"><li>birinchi</li><li>ikkinchi</li></ol>
<ul><li>belgili ro‘yxat</li></ul>
""", izoh=HTML_IZOH),
    "10.1.04": SB("html", """
<a href="https://uz.wikipedia.org" target="_blank">Vikipediya (yangi oynada)</a><br>
<a href="#oxiri">Sahifa oxiriga</a>
<p style="margin-top:400px" id="oxiri">Sahifa oxiri</p>
""", izoh=HTML_IZOH),
    "10.1.05": SB("html", """
<img src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='80'%3E%3Crect width='120' height='80' fill='%2368a'/%3E%3C/svg%3E"
     alt="rasm" width="120" height="80" title="Sichqonchani olib keling">
<p>alt — rasm ochilmasa chiqadigan matn, width/height — o‘lcham.</p>
""", izoh=HTML_IZOH),
    "10.1.06": SB("html", """
<table border="1" cellpadding="6">
  <tr><th colspan="2">Birlashgan sarlavha</th></tr>
  <tr><td rowspan="2">ikki qator</td><td>A</td></tr>
  <tr><td>B</td></tr>
</table>
""", izoh=HTML_IZOH),
    "10.1.07": SB("html", """
<form>
  <label>Ism: <input type="text" placeholder="Ismingiz"></label><br>
  <label><input type="radio" name="s"> 9-sinf</label>
  <label><input type="radio" name="s"> 10-sinf</label><br>
  <label><input type="checkbox"> Roziman</label><br>
  <select><option>Toshkent</option><option>Samarqand</option></select>
  <button type="button">Yuborish</button>
</form>
""", izoh=HTML_IZOH),
    "10.1.08": SB("html", """
<header><h2>Sayt nomi</h2></header>
<nav><a href="#">Bosh sahifa</a> | <a href="#">Bog‘lanish</a></nav>
<main><article><h3>Maqola</h3><p>Asosiy mazmun.</p></article></main>
<footer><small>© 2026</small></footer>
""", izoh=HTML_IZOH),
    "10.1.09": SB("html", """
<table border="1" width="300">
  <tr><td width="100">100</td><td>qolgan kenglik</td></tr>
</table>
<p><b><i>ichma-ich</i> teglar</b> va <mark>ajratilgan</mark> matn</p>
""", izoh=HTML_IZOH),
    # 10.2 — CSS
    "10.2.01": SB("html", """
<style>
  p { color: navy; }           /* ichki (style tegi) */
</style>
<p>Ichki uslub</p>
<p style="color: crimson">Satr ichidagi uslub (ustun turadi)</p>
""", izoh=HTML_IZOH),
    "10.2.02": SB("html", """
<style>
  p { color: gray; }
  .muhim { color: green; font-weight: bold; }
  #yagona { color: red; }
</style>
<p>teg selektori</p>
<p class="muhim">sinf selektori (.muhim)</p>
<p id="yagona" class="muhim">id selektori (#yagona)</p>
""", izoh=HTML_IZOH),
    "10.2.03": SB("html", """
<style>
  div p { color: blue; }        /* div ichidagi barcha p */
  div > span { color: red; }    /* faqat bevosita farzand */
  h3 + p { font-style: italic; }/* h3 dan keyingi qo‘shni p */
  a:hover { color: orange; }
</style>
<div><p>div ichidagi p</p><span>farzand span</span></div>
<h3>Sarlavha</h3><p>qo‘shni p</p>
<a href="#">ustiga olib keling</a>
""", izoh=HTML_IZOH),
    "10.2.04": SB("html", """
<style>
  p { color: gray; }
  .qizil { color: red; }
  #yashil { color: green; }
  p.qizil { color: purple; }   /* teg + sinf: .qizil dan kuchliroq */
</style>
<p class="qizil">sinfli abzats</p>
<p id="yashil" class="qizil">id ustun turadi</p>
<div style="color: teal"><p>p uchun qoida bor — meros olinmaydi</p><span>span meros oladi</span></div>
""", izoh=HTML_IZOH),
    "10.2.05": SB("html", """
<style>
  h2 { color: #2a6; font-family: Georgia, serif; text-align: center; }
  p { font-size: 18px; line-height: 1.6; text-decoration: underline; text-transform: uppercase; }
</style>
<h2>Sarlavha</h2>
<p>matn xossalari</p>
""", izoh=HTML_IZOH),
    "10.2.06": SB("html", """
<style>
  .quti { width: 120px; padding: 10px; border: 5px solid #36c; margin: 20px; background: #def; }
  .quti2 { box-sizing: border-box; }
</style>
<div class="quti">content-box: 120 + 2·10 + 2·5 = 150px</div>
<div class="quti quti2">border-box: jami 120px</div>
""", izoh="Kenglik qanday hisoblanishini solishtiring: padding va border qo‘shiladimi?"),
    "10.2.07": SB("html", """
<style>
  .ota { position: relative; height: 90px; background: #eee; }
  .bola { position: absolute; right: 10px; bottom: 10px; background: #fc6; padding: 4px; }
  span.blok { display: block; background: #cfc; }
  .yon { float: left; width: 60px; background: #ccf; margin-right: 8px; }
</style>
<div class="ota">relative ota<div class="bola">absolute bola</div></div>
<span class="blok">display: block bo‘lgan span</span>
<p><span class="yon">float</span>Matn float qilingan element atrofidan oqib o‘tadi.</p>
""", izoh=HTML_IZOH),
    "10.2.08": SB("html", """
<style>
  .panjara { display: flex; flex-wrap: wrap; gap: 8px; }
  .panjara div { flex: 1 1 140px; background: #def; padding: 10px; }
  @media (max-width: 400px) { .panjara div { background: #fdc; } }
</style>
<div class="panjara"><div>1</div><div>2</div><div>3</div></div>
<p>Oyna torayganda bloklar yangi qatorga o‘tadi; 400px dan torda rang o‘zgaradi.</p>
""", izoh=HTML_IZOH),
}

DIAGRAMS = {
    "2.2.1.01": MM("Dasturiy ta’minot sinflari", """
flowchart TD
  DT["Dasturiy ta’minot"] --> T["Tizimli"]
  DT --> A["Amaliy"]
  DT --> I["Instrumental"]
  T --> T1["Operatsion tizim"]
  T --> T2["Drayverlar"]
  T --> T3["Xizmatchi dasturlar"]
  A --> A1["Umumiy: matn, jadval, brauzer"]
  A --> A2["Maxsus: buxgalteriya, CAD"]
  I --> I1["Dasturlash tillari va muhitlari"]
"""),
    "3.1.2.01": MM("Rostlik jadvalini tuzish tartibi", """
flowchart TD
  A["O‘zgaruvchilar soni n"] --> B["Qatorlar soni 2ⁿ"]
  B --> C["Ustunlar: amallar bajarilish tartibida"]
  C --> D["Har qatorni hisoblash"]
  D --> E["Oxirgi ustun — ifoda qiymati"]
"""),
    "4.2.3.03": MM("Toshbaqa buyruqlari", """
flowchart TD
  FD["FD n — oldinga n qadam"] --> RT["RT α — o‘ngga α° burilish"]
  RT --> LT["LT α — chapga α° burilish"]
  LT --> PU["PU / PD — qalamni ko‘tarish / tushirish"]
"""),
    "5.2.03": MM("Scratch: hodisa, sikl va shart", """
flowchart TD
  H["🏁 bosilganda"] --> S["10 marta takrorla"]
  S --> Q{"agar chetga tegsa"}
  Q -- ha --> B["burilish"]
  Q -- yo‘q --> M["10 qadam yur"]
  B --> S
  M --> S
"""),
    "5.3.2.08": MM("Hodisa qanday ishlaydi", """
flowchart TD
  U["Foydalanuvchi tugmani bosadi"] --> E["click hodisasi"]
  E --> L["addEventListener funksiyasi"]
  L --> D["DOM o‘zgaradi: matn, rang, element"]
"""),
    "6.1.08": MM("Avtomatik mundarija", """
flowchart TD
  A["Sarlavhalarga Заголовок 1/2 (Heading) uslubi"] --> B["Ссылки → Оглавление"]
  B --> C["Mundarija tayyor"]
  C --> D["Matn o‘zgarsa — «Обновить таблицу»"]
"""),
    "6.2.2.01": MM("Diagramma turini tanlash", """
flowchart TD
  Q{"Nimani ko‘rsatish kerak?"} --> U["Butunning ulushlari"] --> D["Doiraviy"]
  Q --> V["Vaqt bo‘yicha o‘zgarish"] --> G["Grafik (chiziqli)"]
  Q --> S["Qiymatlarni solishtirish"] --> H["Gistogramma / chiziqli bar"]
  Q --> B["Ikki kattalik bog‘liqligi"] --> N["Nuqtali"]
"""),
    "6.3.04": MM("Animatsiya effektlari guruhlari", """
flowchart LR
  A["Animatsiya"] --> K["Kirish (yashil)"]
  A --> J["Ajratish (sariq)"]
  A --> C["Chiqish (qizil)"]
  A --> Y["Harakat yo‘llari"]
"""),
    "7.1.05": MM("Bog‘langan jadvallar (birga-ko‘p)", """
erDiagram
  TEACHERS ||--o{ CLASSES : "rahbarlik qiladi"
  TEACHERS {
    int id PK
    string name
    string category
  }
  CLASSES {
    int id PK
    string title
    int teacher_id FK
  }
"""),
    "8.1.01": MM("Kompyuter grafikasi turlari", """
flowchart TD
  G["Kompyuter grafikasi"] --> R["Rastrli: piksellar"]
  G --> V["Vektorli: obyektlar, formulalar"]
  G --> F["Fraktal: takrorlanuvchi formula"]
  R --> R1["BMP, JPG, PNG, GIF"]
  V --> V1["SVG, CDR, AI, WMF"]
"""),
    "9.1.1.03": MM("Tarmoq topologiyalari", """
flowchart LR
  subgraph Yulduz
    H((Kommutator)) --- Y1[PC1]
    H --- Y2[PC2]
    H --- Y3[PC3]
  end
  subgraph Halqa
    H1[PC1] --- H2[PC2]
    H1 --- H3[PC3]
    H2 --- H4[PC4]
    H3 --- H4
  end
  subgraph Shina
    S1[PC1] --- S2[PC2] --- S3[PC3]
  end
"""),
    "9.2.1.01": MM("Domen nomidan sahifagacha", """
flowchart TD
  B["Brauzer: kun.uz"] --> D["DNS server"]
  D -- "IP manzil" --> B
  B -- "HTTP(S) so‘rov" --> S["Veb-server"]
  S -- "HTML sahifa" --> B
"""),
    "9.2.2.03": MM("Ikki bosqichli autentifikatsiya", """
sequenceDiagram
  participant F as Foydalanuvchi
  participant S as Sayt
  participant T as Telefon
  F->>S: login va parol
  S->>T: bir martalik kod (SMS yoki ilova)
  T-->>F: 6 xonali kod
  F->>S: kodni kiritadi
  S-->>F: kirishga ruxsat
"""),
    "11.2.01": MM("Elektron davlat xizmati", """
flowchart TD
  F["Fuqaro"] --> P["Portal: my.gov.uz"]
  P --> I["OneID orqali kirish"]
  I --> A["Ariza va hujjatlar"]
  A --> D["Davlat idorasi"]
  D --> N["Natija shaxsiy kabinetda"]
"""),
    "12.0.09": MM("Vaziyatga mos tizim", """
flowchart TD
  Q{"Maqsad nima?"} --> A["Auditoriya bilan ijtimoiy tarmoqda ishlash"] --> SMM["SMM"]
  Q --> B["Sayt yaratish va yuritish"] --> CMS["CMS: WordPress, Joomla"]
  Q --> C["O‘quv kursini tashkil etish"] --> LMS["LMS: Moodle"]
  Q --> D["Ommaviy ochiq onlayn kurs"] --> MOOC["MOOC: Coursera, edX"]
  Q --> E["Masofadan buyurtma bajarish"] --> FR["Freelance: Upwork"]
"""),
}

TABLES = {
    "3.1.2.01": TB("Asosiy amallar rostlik jadvali", ["A", "B", "¬A", "A ∧ B", "A ∨ B", "A → B", "A ↔ B"],
                   [["0", "0", "1", "0", "0", "1", "1"], ["0", "1", "1", "0", "1", "1", "0"],
                    ["1", "0", "0", "0", "1", "0", "0"], ["1", "1", "0", "1", "1", "1", "1"]]),
    "4.2.3.04": TB("REPEAT n [FD a RT 360/n] — muntazam ko‘pburchak", ["n (tomonlar)", "Burilish 360/n", "Shakl"],
                   [["3", "120°", "uchburchak"], ["4", "90°", "kvadrat"], ["5", "72°", "beshburchak"],
                    ["6", "60°", "oltiburchak"], ["8", "45°", "sakkizburchak"], ["10", "36°", "o‘nburchak"]]),
    "6.1.09": TB("Word tezkor tugmalari", ["Tugma", "Vazifasi"],
                 [["Ctrl+B / I / U", "qalin / kursiv / tagiga chizilgan"], ["Ctrl+L / E / R / J", "chapga / markazga / o‘ngga / eni bo‘yicha"],
                  ["Ctrl+F / Ctrl+H", "qidirish / almashtirish"], ["Ctrl+Z / Ctrl+Y", "bekor qilish / qaytarish"],
                  ["Ctrl+A", "hammasini belgilash"], ["Ctrl+Enter", "yangi sahifa"], ["Ctrl+P", "chop etish"]]),
    "6.3.06": TB("Namoyish rejimi tugmalari", ["Tugma", "Vazifasi"],
                 [["F5", "boshidan namoyish"], ["Shift+F5", "joriy slayddan namoyish"], ["Esc", "namoyishni tugatish"],
                  ["N, →, Probel", "keyingi slayd"], ["P, ←, Backspace", "oldingi slayd"],
                  ["raqam + Enter", "shu raqamli slaydga o‘tish"], ["B / W", "qora / oq ekran"]]),
    "8.1.03": TB("Rang modellari", ["Model", "Tarkibi", "Qayerda"],
                 [["RGB", "Red, Green, Blue — qo‘shiluvchi (additiv)", "ekran, monitor"],
                  ["CMYK", "Cyan, Magenta, Yellow, Key (qora) — ayiriluvchi", "bosma, printer"],
                  ["HSB", "rang toni, to‘yinganlik, yorqinlik", "rang tanlash oynalari"],
                  ["Lab", "yorqinlik + ikki rang o‘qi", "modellar orasida o‘tkazish"]]),
    "8.2.05": TB("Paint.NET asboblari", ["Asbob", "Vazifasi"],
                 [["To‘rtburchak tanlash, Lasso", "sohani belgilash"], ["Sehrli tayoqcha", "o‘xshash rangli sohani tanlash"],
                  ["Siljitish", "tanlangan qismni ko‘chirish"], ["Bo‘yoq chelagi", "yopiq sohani rang bilan to‘ldirish"],
                  ["Gradient", "rangdan rangga silliq o‘tish"], ["Mo‘yqalam, Qalam", "erkin chizish"],
                  ["O‘chirg‘ich", "rasmni o‘chirish (shaffof)"], ["Pipetka", "rasmdan rang olish"],
                  ["Shtamp (Clone Stamp)", "bir joyni boshqa joyga nusxalash"], ["Matn", "yozuv qo‘shish"]]),
    "8.3.01": TB("Photoshop asboblari va tugmalari", ["Tugma", "Asbob / amal"],
                 [["V", "Move — siljitish"], ["M", "Marquee — to‘rtburchak/oval tanlash"], ["L", "Lasso"],
                  ["W", "Quick Selection / Magic Wand"], ["C", "Crop — qirqish"], ["I", "Eyedropper — pipetka"],
                  ["J", "Healing Brush — retush"], ["B", "Brush — mo‘yqalam"], ["S", "Clone Stamp"], ["E", "Eraser"],
                  ["T", "Type — matn"], ["Ctrl+J", "qatlam nusxasi"], ["Ctrl+T", "erkin o‘zgartirish"]]),
    "9.1.1.06": TB("OSI modelining 7 sathi", ["№", "Sath", "Misol"],
                   [["7", "Amaliy (Application)", "HTTP, FTP, SMTP, DNS"], ["6", "Taqdimot (Presentation)", "shifrlash, siqish"],
                    ["5", "Seans (Session)", "seansni boshqarish"], ["4", "Transport", "TCP, UDP"],
                    ["3", "Tarmoq (Network)", "IP, marshrutizator"], ["2", "Kanal (Data Link)", "Ethernet, kommutator, MAC"],
                    ["1", "Fizik (Physical)", "kabel, signal, hub"]]),
    "9.2.1.02": TB("URL qismlari: https://www.example.uz:443/papka/sahifa.html?q=1#bob", ["Qism", "Misol", "Vazifasi"],
                   [["Protokol", "https://", "ma’lumot almashish qoidasi"], ["Domen", "www.example.uz", "server nomi"],
                    ["Port", ":443", "xizmat raqami (ko‘pincha yoziladi)"], ["Yo‘l", "/papka/sahifa.html", "serverdagi fayl"],
                    ["So‘rov", "?q=1", "parametrlar"], ["Fragment", "#bob", "sahifa ichidagi joy"]]),
    "12.0.02": TB("SMM statistika ko‘rsatkichlari", ["Ko‘rsatkich", "Ma’nosi"],
                  [["Qamrov (reach)", "postni ko‘rgan noyob foydalanuvchilar"], ["Ko‘rishlar (impressions)", "jami ko‘rsatilish soni"],
                   ["ER (jalb qilish)", "(layk + izoh + ulashish) / obunachilar × 100%"], ["CTR", "bosishlar / ko‘rishlar × 100%"]]),
}


def U(nom, *qadamlar):
    return {"nom": nom, "qadamlar": list(qadamlar), "q2": 1}


# Ikkinchi yechish usuli (09.12): bitta usulli «hisob» turlariga haqiqiy muqobil yo'l — o'quvchi o'ziga qulayini tanlaydi
# yoki javobni ikkinchi usul bilan tekshiradi. Kalit: «dars/tur indeksi».
USULLAR = {
    "1.2.1a.05/0": U("O‘nlik orqali", "Sonni o‘nlikka o‘tkazing (yoyilgan shakl).", "O‘nlikdan kerakli asosga ketma-ket bo‘lib o‘tkazing.", "Triadalar bilan topilgan javobni shu bilan tekshiring."),
    "1.2.1a.06/0": U("Ustunda to‘g‘ridan-to‘g‘ri", "Sonlarni ustun qilib yozing.", "Qo‘shishda xona yig‘indisi ≥ 8 bo‘lsa — 8 ni ayirib, keyingi xonaga 1 o‘tkazing.", "Ayirishda yetmasa — keyingi xonadan 1 oling (u 8 ga teng)."),
    "1.2.1a.07/0": U("O‘nlik orqali", "16 lik sonni o‘nlikka o‘tkazing (1, 16, 256 …).", "O‘nlikdan 2 ga yoki 8 ga ketma-ket bo‘ling.", "Tetradalar bilan olingan javobni solishtiring."),
    "1.2.1a.07/1": U("Ikkilik orqali", "16 lik raqamlarni tetradalarga yozing.", "Ikkilik sonni ikkining darajalari bilan o‘nlikka o‘tkazing.", "Teskari yo‘nalishda: o‘nlik → ikkilik → tetradalar → 16 lik."),
    "1.2.1a.08/0": U("Ustunda to‘g‘ridan-to‘g‘ri", "Sonlarni ustun qilib yozing (A = 10 … F = 15).", "Xona yig‘indisi ≥ 16 bo‘lsa — 16 ni ayirib, keyingi xonaga 1 o‘tkazing.", "Ayirishda yetmasa — keyingi xonadan 1 oling (u 16 ga teng)."),
    "1.2.1a.09/0": U("Bitta asosga keltirish", "Asoslar 2, 8, 16 bo‘lsa — hammasini ikkilikka o‘tkazing (triada, tetrada).", "Amalni ikkilikda bajaring.", "Javobni so‘ralgan asosga guruhlab o‘tkazing."),
    "1.2.1a.09/1": U("Darajalarni ayirish", "Asosning darajalarini yozing (masalan, 3: 1, 3, 9, 27, 81).", "Sondan eng katta darajani necha marta ayirish mumkinligini toping — bu raqam.", "Qoldiq bilan keyingi darajaga o‘ting."),
    "1.2.1b.01/0": U("Bir asosga keltirib taqqoslash", "Asoslar 2, 8, 16 bo‘lsa — hammasini ikkilikka o‘tkazing.", "Xonalar sonini solishtiring: ko‘p xonali katta.", "Teng bo‘lsa — chapdan birinchi farqli xonaga qarang."),
    "1.2.1b.02/0": U("Variantlarni tekshirish", "Har variantni berilgan asosga o‘tkazing.", "Shartni (xonalar soni, oxirgi raqam) tekshiring.", "Shartga mos eng kichigini tanlang."),
    "1.2.1b.02/2": U("Shu asosda hisoblash", "Amallarni berilgan asosda ustunda bajaring.", "O‘tkazish qoidasi: xona yig‘indisi asosdan oshsa — keyingi xonaga 1.", "Javobni o‘nlik orqali tekshiring."),
    "1.2.1b.03/0": U("Ikkining manfiy darajalari", "Kasr qismni 0,5; 0,25; 0,125 … yig‘indisi ko‘rinishida yozing.", "Har qatnashgan daraja o‘rniga 1, qolganiga 0 qo‘ying.", "Butun qism bilan vergul orqali ulang."),
    "1.2.1b.05/0": U("Sonni o‘tkazib ko‘rish", "Sonni (yoki kichikroq o‘xshash sonni) berilgan asosga o‘tkazing.", "Yozuvdagi raqamlarni sanang yoki oxirgisini o‘qing.", "Qonuniyatni katta songa qo‘llang."),
    "1.2.2.01/0": U("Logarifm bilan", "i = log₂N ni hisoblang.", "Butun chiqmasa — yuqoriga yaxlitlang.", "Tekshirish: 2^i ≥ N va 2^(i−1) < N."),
    "1.2.2.01/1": U("Birma-bir ko‘paytirish yoki bo‘lish", "Kichik birlikka o‘tishda ko‘paytiring: bayt → bit ·8, Kbayt → bayt ·1024.", "Katta birlikka o‘tishda shu sonlarga bo‘ling.", "Har qadamda birlikni yozib boring."),
    "1.2.2.02/0": U("Darajalar bilan", "K va i ni ikkining darajalari ko‘rinishida yozing (masalan, 64 = 2⁶).", "Ko‘paytirishda darajalarni qo‘shing.", "Kbayt = 2¹³ bit, Mbayt = 2²³ bit — daraja ayirib o‘tkazing."),
    "1.2.2.03/0": U("Darajalar bilan", "Hajmni bitda ikkining darajasi ko‘rinishida yozing (1 Kbayt = 2¹³ bit).", "Ma’lum kattalikning darajasini ayiring.", "Qolgan daraja — noma’lum (N so‘ralsa — 2^i)."),
    "1.2.2.05/1": U("Bitta formula", "V = (eni·dpi/2,54) · (bo‘yi·dpi/2,54) · i ni yozing.", "Avval sonlarni soddalashtiring (2,54 qisqarsa — qisqartiring).", "Oxirida birlikka o‘tkazing."),
    "1.2.2.06/0": U("Ranglar sonidan", "Ma’lum ranglar sonini 2 ning darajasi bilan yozing: 256 = 2⁸ → 8 bit.", "Jami bitdan ma’lum tashkil etuvchilar bitini ayiring.", "Qolgani — so‘ralgan tashkil etuvchi."),
    "1.2.2.09/0": U("Proporsiya", "Bir xil tezlikda hajm vaqtga proporsional: V₁ / t₁ = V₂ / t₂.", "Noma’lumni proporsiyadan toping.", "Birliklar ikkala tomonda bir xil bo‘lsin."),
    "1.2.2.10/0": U("Baytlarda", "Bitta yozuv bitlarini 8 ga bo‘lib, yuqoriga yaxlitlang (butun bayt).", "Yozuvlar soniga ko‘paytiring.", "Kbayt so‘ralsa — 1024 ga bo‘ling."),
    "1.2.3.01/0": U("Kodlar jadvalidan sanash", "Ma’lum belgi kodidan boshlab alifbo bo‘yicha sanang.", "Ikkilikka o‘tkazishda 64, 32, 16 … darajalarni ayiring.", "Natijani 8 xonaga to‘ldiring."),
    "1.2.3.02/0": U("Variantlarni kodlab tekshirish", "Har variantdagi so‘zni jadval bo‘yicha kodlang.", "Hosil bo‘lgan bitlar ketma-ketligini xabar bilan solishtiring.", "To‘liq mos kelgani — javob."),
    "1.2.3.03/0": U("Kod daraxti", "Har kodni ikkilik daraxtga joylang (0 — chapga, 1 — o‘ngga).", "Fano sharti: kod faqat bargda tursin.", "Kod boshqa kod yo‘lida tursa — shart buzilgan."),
    "1.2.3.04/0": U("Uzunliklarni sinash", "Eng qisqa uzunlikdan boshlab yangi kod yozib ko‘ring.", "Har yangi kod mavjud kodlarning boshi emasligini va ular uning boshi emasligini tekshiring.", "Birinchi mos kelgani — eng qisqasi."),
    "1.2.3.05/0": U("Logarifm bilan", "Turli belgilar soni N ni toping.", "i = log₂N, butun bo‘lmasa yuqoriga yaxlitlang.", "Jami: belgilar · i (so‘ralsa)."),
    "1.2.3.06/0": U("Daraxt bilan sanash", "Birinchi o‘rin uchun tarmoqlarni chizing.", "Har tarmoqdan keyingi o‘rin tanlovlarini chizing.", "Barglar soni — javob (kichik sonlarda tekshirish uchun qulay)."),
    "1.2.3.08/0": U("Geometrik progressiya", "m^a + m^(a+1) + … + m^b — progressiya.", "Yig‘indi = (m^(b+1) − m^a) / (m − 1).", "m = 2 da: 2^(b+1) − 2^a."),
    "10.1.02/0": U("Teglar daraxti", "Kodni ichma-ich bloklarga ajrating.", "Har matn qaysi teglar ichida ekanini daraxtdan o‘qing.", "Formatni yig‘ing: tashqi teglar ichkilariga ham ta’sir qiladi."),
    "10.1.03/0": U("Ro‘yxatni yozib chiqish", "start dan boshlab bandlarni ketma-ket raqamlang.", "Raqamni type bo‘yicha belgiga aylantiring (3 → c, C, iii, III).", "So‘ralgan bandni o‘qing."),
    "10.1.06/0": U("Panjara chizish", "Jadvalni qog‘ozda katakchalarga chizing.", "colspan — o‘ngga, rowspan — pastga kataklarni birlashtiring.", "Natijani sanang yoki kenglikni hisoblang."),
    "10.1.09/0": U("Brauzer kabi chizish", "Kodni yuqoridan pastga o‘qib, ekranda ko‘rinishini chizing.", "Blokli teglar yangi qatordan, satr ichidagilar shu qatorda.", "So‘ralganini chizmadan sanang."),
    "10.2.06/0": U("Qatlamlab chizish", "Content qutisini chizing va o‘lchamini yozing.", "Uning atrofiga padding, border, margin qatlamlarini qo‘shing.", "So‘ralgan chegaragacha bo‘lgan kengliklarni qo‘shing."),
    "11.1.04/0": U("Ikki qatorli alifbo", "Alifboni yozing, ostiga kalit qadar siljitilgan alifboni yozing.", "Shifrlashda yuqoridan pastga, ochishda pastdan yuqoriga o‘qing.", "Har harfni jadvaldan almashtiring."),
    "11.1.05/0": U("d ni tanlab topish", "φ ni hisoblang.", "d = 1, 2, 3 … qo‘yib, e·d mod φ = 1 bo‘lganini toping (yoki e·d = k·φ + 1).", "Kichik sonlarda darajani qadam-baqadam mod n bilan hisoblang."),
    "2.1.09/0": U("Vaqt chizig‘i", "Vaqt o‘qini chizing.", "Har jarayonni oldingilari tugagach boshlanadigan kesma qilib joylang.", "Eng o‘ngdagi uch — javob."),
    "2.2.2.03/0": U("Daraxt chizish", "Yo‘l qismlarini yuqoridan pastga daraxt qilib chizing.", "Har papka — tugun, fayl — barg.", "So‘ralgan daraja yoki papkani daraxtdan o‘qing."),
    "2.2.2.04/0": U("Oxiridan almashtirish", "Eski yo‘ldagi papka nomini yangi nom bilan almashtiring.", "Ko‘chirishda faqat papka qismini almashtiring, fayl nomi o‘zgarmaydi.", "Ortiqcha yoki tushib qolgan \\ ni tekshiring."),
    "2.2.2.06/0": U("Maskani tuzish", "Kerakli fayllarning umumiy qismlarini ajrating.", "Farqli bitta belgi — ?, farqli istalgan qism — *.", "Tuzilgan maskani ortiqcha fayllarda tekshiring."),
    "3.1.1.02/0": U("Arifmetika bilan", "A ∧ B = min(A, B) yoki A · B.", "A ∨ B = max(A, B).", "¬A = 1 − A."),
    "3.1.1.03/0": U("Asosiy amallarga keltirish", "A → B = ¬A ∨ B.", "A ↔ B = (A ∧ B) ∨ (¬A ∧ ¬B).", "A ⊕ B = ¬(A ↔ B); natijani ∧, ∨, ¬ bilan hisoblang."),
    "3.1.1.04/0": U("To‘liq qavslash", "Ustuvorlik bo‘yicha qavs qo‘ying: ¬ → ∧ → ∨ → → → ↔.", "Ichki qavslardan boshlab 0/1 ni hisoblang.", "Har oraliq natijani qavs ustiga yozing."),
    "3.1.1.07/0": U("Rostlik jadvali bilan", "Berilgan ifoda va variantlar uchun barcha qatorlarni hisoblang.", "Ustunlari bir xil variant — teng kuchli.", "Ikki o‘zgaruvchida 4 qator kifoya."),
    "3.1.1.08/0": U("Diagrammada sanash", "Eyler–Venn doiralarini chizing.", "Kesishmadan boshlab har bo‘lakka sonini yozing.", "So‘ralgan sohani bo‘laklar yig‘indisidan toping."),
    "3.1.2.01/0": U("Qisqa yo‘l: rost qatorlar", "Ifoda qachon 1 bo‘lishini shartdan toping (masalan, ∧ — hammasi 1).", "Faqat shu qatorlarga 1 yozing.", "Qolgan qatorlar — 0."),
    "3.1.2.02/0": U("To‘liq jadval", "Kerakli qatorlarni yozing.", "Har variant uchun ustun hisoblang.", "Berilgan jadval bilan to‘liq mos variant — javob."),
    "3.1.2.03/0": U("Soddalashtirish", "Ikkala ifodani qonunlar bilan soddalashtiring (→, De Morgan).", "Bir xil shaklga kelsa — teng kuchli.", "Shubha bo‘lsa — bitta qatorni jadvalda tekshiring."),
    "3.1.2.04/0": U("Qatorlardan formula", "F = 1 qatorlarni oling.", "Har biri uchun ∧ yozing (0 li o‘zgaruvchi — inkor bilan).", "Ularni ∨ bilan ulab, variantlar bilan solishtiring."),
    "3.1.2.05/0": U("To‘g‘ridan sanash", "Ifoda 1 bo‘ladigan shartni yozing.", "Har o‘zgaruvchi uchun tanlovlar sonini toping.", "Kombinatsiyalarni ko‘paytiring yoki qatorlarni bevosita sanang."),
    "3.1.2.06/0": U("Variantlarni qo‘yish", "Har o‘zgaruvchilar tartibini jadval bo‘lagiga qo‘yib ko‘ring.", "Har qatorda F ni hisoblang.", "Barcha qatorda mos kelgan tartib — javob."),
    "3.1.3.03/0": U("Chiqishdan orqaga", "Oxirgi elementdan boshlang: uning amali — tashqi amal.", "Har kirish simini oldingi elementga qadar kuzating.", "Formulani tashqaridan ichkariga yozing."),
    "3.1.3.04/0": U("Sxemani chizib sanash", "Ifoda daraxtini chizing: barg — o‘zgaruvchi, tugun — amal.", "Har tugun — bitta element.", "Inkorlarni ham sanang."),
    "3.1.3.05/0": U("Ikkilik qo‘shish", "Kirishlarni ikkilik raqamlar deb qo‘shing.", "Natijaning kichik xonasi — S.", "Katta xonasi (o‘tkazish) — P."),
    "4.1.2.01/0": U("Chizib sanash", "Grafni chizing.", "Har uchdan chiqqan qirralarni sanang.", "Qirralarni bittadan belgilab sanang."),
    "4.1.2.02/0": U("Noyob qo‘shnilar bo‘yicha", "Grafda o‘ziga xos uchni toping (masalan, yagona eng katta darajali).", "Matritsadagi mos qatorni toping.", "Uning qo‘shnilari orqali qolganlarini moslang."),
    "4.1.2.03/0": U("Yo‘llarni sanab chiqish", "Boshdan oxirgacha barcha yo‘llarni yozing (kichik graf uchun).", "Har yo‘l uzunligini qo‘shing.", "Eng kichigi — javob."),
    "4.1.2.04/0": U("Oxiridan sanash", "Oxirgi shahardan boshlang.", "Har shahar uchun: undan chiqib oxiriga boradigan yo‘llar soni.", "Boshlang‘ich shahar qiymati — javob."),
    "4.1.2.05/0": U("Sathlab chizish", "Daraxtni sath bo‘yicha chizing.", "Har sathdagi uchlarni sanang.", "Kerakli yig‘indini qo‘shing."),
    "4.1.2.06/0": U("Kichik pozitsiyalardan jadval", "Pozitsiyalarni kichikdan kattaga jadvalga yozing.", "Har biri uchun: yutqazishliga yurish bo‘lsa — yutuqli.", "Kerakli pozitsiya qiymatini o‘qing."),
    "4.2.1.07/0": U("Oldinga sanash", "Boshlang‘ich son katagiga 1 yozing.", "Har katakdan buyruqlar bilan boradigan kataklarga sonini qo‘shing.", "Maqsad katagidagi son — javob."),
    "4.2.2.02/0": U("Formula yig‘ish", "Har amalni oldingi ifodaga qo‘yib, bitta formula tuzing.", "Soddalashtiring.", "Kiritilgan qiymatni qo‘ying."),
    "4.2.2.03/0": U("Variantlarni qo‘yish", "Har variant qiymatini blok-sxemaga qo‘ying.", "Qaysi tarmoq ishlashini aniqlang.", "Kerakli natijani bergan variant — javob."),
    "4.2.2.04/0": U("Qonuniyatni topish", "2–3 aylanishni bajaring.", "O‘zgaruvchi qanday o‘zgarishini (har safar +k, ·k) aniqlang.", "Aylanishlar sonidan natijani formula bilan toping."),
    "4.2.2.05/0": U("To‘liq kuzatish jadvali", "Har o‘zgaruvchi uchun ustun oching.", "Har blokdan keyin qiymatlarni yozing.", "Chiqish blokidagi qiymat — javob."),
    "4.2.2.06/0": U("Teskari fikrlash", "Kerakli natijadan orqaga yuring.", "Bo‘sh joyda qanday amal yoki shart bo‘lishi kerakligini toping.", "Variantlar ichidan shunisini tanlang."),
    "4.2.2.07/0": U("Dasturdan blok-sxemaga", "Dastur qatorlarini birma-bir blokka aylantiring.", "if/while — romb, hisob — to‘rtburchak.", "Hosil bo‘lgan sxemani variantlar bilan solishtiring."),
    "4.2.3.02/0": U("Katakma-katak chizish", "Robot yo‘lini katakli qog‘ozda chizing.", "Har buyruqdan keyingi katakni belgilang.", "Oxirgi katak koordinatasi — javob."),
    "4.2.3.03/0": U("Chizma bilan", "Toshbaqa yo‘lini qog‘ozda chizing.", "Har buyruqdan keyin yo‘nalish strelkasini qo‘ying.", "Shaklni chizmadan aniqlang."),
    "4.2.3.04/0": U("Burilishlar yig‘indisi", "Yopiq shaklda jami burilish 360°.", "Har burilish α bo‘lsa, n = 360 / α.", "Uzunlik — n · a."),
    "4.2.3.05/0": U("Bir qadamni chizish", "Ichki REPEAT chizgan bitta shaklni chizing.", "Tashqi burilishdan keyin keyingi nusxani chizing.", "Nusxalar sonini 360 / burilish bilan tekshiring."),
    "4.2.3.06/0": U("Katakli qog‘ozda", "Shaklni katakli qog‘ozda chizing.", "Ichkidagi va chegaradagi nuqtalarni bevosita sanang.", "Formuladan chiqqan javob bilan solishtiring."),
    "5.1.03/0": U("Dasturni ishga tushirish", "Kodni «Kod muhiti»ga yozing.", "Har qiymat berishdan keyin print qo‘shing.", "Chiqqan natijani o‘z jadvalingiz bilan solishtiring."),
    "5.1.06/0": U("Xabar bo‘yicha", "Xato xabarining oxirgi qatorini o‘qing (SyntaxError, NameError …).", "Ko‘rsatilgan qator raqamiga qarang.", "Xato nomidan turini aniqlang."),
    "5.2.02/0": U("Bitta formula", "Takrorlanadigan siljishni ko‘paytiring: x = x₀ + n · dx.", "Yo‘nalish o‘zgarmasa — hammasini bir yo‘la qo‘shing.", "Natijani bir aylanishni kuzatib tekshiring."),
    "5.2.03/0": U("Teskari sanash", "Takrorlash tugash shartini yozing.", "Har aylanishda o‘zgaruvchi qancha o‘zgarishini toping.", "Aylanishlar sonini bo‘lish bilan hisoblang."),
    "5.2.04/0": U("Formula bilan", "«n marta o‘zgartir k ga» — jami n · k.", "Boshlang‘ich qiymatga qo‘shing.", "Ichma-ich amallarda formulani bir yo‘la yozing."),
    "5.2.05/0": U("Burilishlardan shakl", "Burilish burchagi va takrorlar sonidan ko‘pburchakni aniqlang (90° · 4 — kvadrat).", "Uzunlik — tomon · takrorlar.", "Qalam ko‘tarilgan qismlarni ayiring."),
    "5.2.06/0": U("Ichki chaqiruvlarni yoyish", "Blok ichida boshqa blok chaqirilsa — uni ham qiymatlari bilan yozing.", "Pastdan yuqoriga hisoblang.", "Natijani bitta chaqiruvni kuzatib tekshiring."),
    "5.2.07/0": U("Bitta aylanishni chizish", "Ichki siklning bitta to‘liq bajarilishini chizing.", "Tashqi burilishdan keyingi nusxani qo‘shing.", "Shakl takrorlanishini 360 / burilish bilan tekshiring."),
    "5.3.1a.01/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing va ishga tushiring.", "sep va end qiymatlarini o‘zgartirib, farqni ko‘ring.", "Natijani o‘z javobingiz bilan solishtiring."),
    "5.3.1a.03/0": U("Qiymatlarni qo‘yish", "Shartga berilgan qiymatlarni qo‘ying.", "Natija True yoki False ekanini yozing.", "Faqat mos tarmoqning print larini chiqaring."),
    "5.3.1a.04/0": U("Chegaraviy qiymatlar", "Shart chegarasidagi qiymatlarni oling (masalan, 9, 10, 11).", "Har biri uchun shartni hisoblang.", "and — ikkalasi ham, or — kamida bittasi rost."),
    "5.3.1a.05/0": U("Oraliqlar o‘qi", "Shartlarni son o‘qida oraliqlarga ajrating.", "Berilgan qiymat qaysi oraliqqa tushishini toping.", "Shu oraliq tanasi — natija."),
    "5.3.1a.06/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "Shartlar oldiga print qo‘yib, qaysi tarmoq ishlaganini ko‘ring.", "Chekinishni o‘zgartirib, natija qanday o‘zgarishini kuzating."),
    "5.3.1b.01/0": U("Formula bilan", "range(a, b, k) qiymatlar soni: ⌈(b − a) / k⌉.", "Arifmetik progressiya yig‘indisi: (birinchi + oxirgi) · soni / 2.", "Kichik misolda kuzatib tekshiring."),
    "5.3.1b.02/0": U("Aylanishlar sonini hisoblash", "Har aylanishda o‘zgarishni toping (+k yoki ·k).", "Shart yolg‘on bo‘ladigan birinchi qiymatni hisoblang.", "Natijani 1–2 aylanishni kuzatib tekshiring."),
    "5.3.1b.03/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "Har aylanish boshida print(i) qo‘shing.", "Qaysi aylanishda break ishlaganini ko‘ring."),
    "5.3.1b.04/0": U("Ko‘paytirish", "Ichki sikl tashqi qiymatga bog‘liq bo‘lmasa: jami = tashqi · ichki.", "Bog‘liq bo‘lsa — 1 + 2 + … ko‘rinishida yig‘indi.", "Kichik n da kuzatib tekshiring."),
    "5.3.1b.05/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "Sikl ichiga print qo‘yib, har aylanishni ko‘ring.", "O‘z jadvalingiz bilan solishtiring."),
    "5.3.1b.06/0": U("Kichik son bilan sinash", "Algoritmga kichik son qo‘ying (masalan, 12).", "Natijani qo‘lda hisoblang.", "Algoritm nima hisoblashini aniqlab, berilgan songa qo‘llang."),
    "5.3.1c.01/0": U("Muhitda tekshirish", "Satrni «Kod muhiti»da yozing.", "Kesma va metodlarni print bilan chiqaring.", "Indekslar jadvali bilan solishtiring."),
    "5.3.1c.02/0": U("Muhitda tekshirish", "Ro‘yxat va amallarni «Kod muhiti»ga yozing.", "Har amaldan keyin print(a) qo‘shing.", "O‘zgarishlarni qadam-baqadam kuzating."),
    "5.3.1c.03/0": U("Oddiy siklga aylantirish", "Generatorni for sikl + if + append ko‘rinishida yozing.", "Siklni qo‘lda bajaring.", "Natija ro‘yxatiga funksiyani qo‘llang."),
    "5.3.1c.04/0": U("Muhitda tekshirish", "Tuzilmani «Kod muhiti»ga yozing.", "type() va len() bilan tekshiring.", "Metoddan keyin print bilan natijani ko‘ring."),
    "5.3.1c.05/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "Har o‘tishdan keyin print(a) qo‘shing.", "So‘ralgan o‘tishdagi holatni o‘qing."),
    "5.3.1d.01/0": U("Funksiyani formulaga almashtirish", "Har funksiyani matematik formula sifatida yozing (r(q) = 2q).", "Ketma-ket chaqiruvni formulalar kompozitsiyasi qiling.", "Qiymatni bir yo‘la hisoblang."),
    "5.3.1d.02/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "Funksiya ichida va tashqarisida print(x) qo‘shing.", "Qaysi x o‘zgarganini ko‘ring."),
    "5.3.1d.03/0": U("Chaqiruvlar daraxti", "f(n) ni chaqiradigan f larni daraxt qilib yozing.", "Barglardan (bazaviy holat) yuqoriga qiymat qaytaring.", "Takrorlanadigan chaqiruvlarni bir marta hisoblang."),
    "5.3.1d.04/0": U("Chaqiruvlar daraxti", "f(n) dan boshlab chaqiruvlar daraxtini chizing.", "Bazaviy qiymatlardan yuqoriga hisoblang.", "Natijani jadval usuli bilan tekshiring."),
    "5.3.1d.05/0": U("Muhitda tekshirish", "import qilib, funksiyani «Kod muhiti»da chaqiring.", "Bir nechta qiymatda natijani ko‘ring (manfiy son ham).", "Qoidani shu natijalardan chiqaring."),
    "5.3.1d.06/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing (fayl vaqtinchalik yaratiladi).", "Har yozishdan keyin faylni o‘qib, print qiling.", "Rejim (w — ustidan, a — oxiriga) farqini ko‘ring."),
    "5.3.2.02/0": U("Muhitda tekshirish", "Ifodani «Kod muhiti»da console.log bilan chiqaring.", "typeof bilan turini ko‘ring.", "Natijani qoidalar bilan solishtiring."),
    "5.3.2.03/0": U("Qavs qo‘yish", "Ustuvorlik bo‘yicha ifodaga qavslar qo‘ying.", "Ichki qavslardan hisoblang.", "x++ / ++x ni alohida qatorga ajratib yozing."),
    "5.3.2.04/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "break larni olib tashlab, farqni kuzating.", "Natijani o‘z javobingiz bilan solishtiring."),
    "5.3.2.05/0": U("Formula bilan", "i ning qiymatlarini progressiya deb yozing.", "Aylanishlar soni va yig‘indini formuladan toping.", "Muhitda console.log bilan tekshiring."),
    "5.3.2.06/0": U("Muhitda tekshirish", "Kodni «Kod muhiti»ga yozing.", "Sikl ichiga console.log qo‘shib har aylanishni ko‘ring.", "Jadvalingiz bilan solishtiring."),
    "5.3.2.07/0": U("Muhitda tekshirish", "Massiv amallarini «Kod muhiti»ga yozing.", "Har amaldan keyin console.log(a) qo‘shing.", "Natijani qadam-baqadam kuzating."),
    "6.1.11/0": U("Kataklarni nomlash", "Jadval kataklarini A1, B1 … deb belgilang.", "Formulani katak nomlari bilan yozing.", "Qiymatlarni qo‘yib hisoblang."),
    "6.2.1.03/0": U("Qavslab hisoblash", "Formulaga ustuvorlik bo‘yicha qavs qo‘ying: ^ → * / → + − → taqqoslash.", "Ichkaridan tashqariga hisoblang.", "Natija turini aniqlang (son yoki ИСТИНА/ЛОЖЬ)."),
    "6.2.1.04/0": U("Qaysi qism «qotgan»", "$ oldidagi qism (ustun yoki qator) — o‘zgarmaydi.", "Ko‘chirishda faqat ustun bo‘yicha surilsa — qator o‘zgarmaydi va aksincha.", "Yangi manzilni yozing."),
    "6.2.1.05/0": U("Nisbiy joylashuv", "Formuladagi har havola formula katagidan qanchaga uzoqligini yozing (masalan, 2 chapda, 1 yuqorida).", "Yangi katakdan shu masofadagi kataklarni toping ($ lilar joyida).", "Qiymatlarni qo‘yib hisoblang."),
    "6.2.1.13/0": U("Ketma-ket yozish", "Birinchi ikki qiymatdan qadamni toping.", "Kerakli katakkacha qiymatlarni ketma-ket yozing.", "Formula bilan tekshiring."),
    "6.2.1.06/0": U("Ta’rif bo‘yicha", "СУММ — yig‘indi, СРЗНАЧ — yig‘indi / sonlar soni.", "СЧЁТ — faqat sonli kataklar, СЧЁТЗ — bo‘sh bo‘lmaganlar.", "МАКС/МИН — tartiblab, chetidagisi."),
    "6.2.1.07/0": U("Jadval bilan", "Har shart uchun rost/yolg‘onni jadvalga yozing.", "И — hammasi rost, ИЛИ — kamida bittasi.", "ЕСЛИ natijasini jadvaldan o‘qing."),
    "6.2.1.08/0": U("Filtrlab o‘ylash", "Shartga mos qatorlarni alohida ro‘yxatga yozing.", "СЧЁТЕСЛИ — ro‘yxat uzunligi.", "СУММЕСЛИ — ro‘yxatdagi mos qiymatlar yig‘indisi."),
    "6.2.1.09/0": U("Son o‘qida", "Sonni o‘qda belgilang.", "ЦЕЛОЕ — chapdagi butun, ОКРУГЛ — yaqinidagi.", "ОСТАТ(a; b) = a − b · ЦЕЛОЕ(a / b)."),
    "6.2.1.14/0": U("Funksiyani so‘z bilan aytish", "ЛЕВСИМВ — chapdan n ta, ПРАВСИМВ — o‘ngdan n ta, ПСТР — o‘rtadan.", "ДЛСТР — uzunlik, СЦЕПИТЬ yoki & — ulash.", "Har funksiyani alohida qo‘llab, natijani yig‘ing."),
    "6.2.1.10/0": U("Formulani yoyish", "So‘ralgan katak formulasiga ichki kataklar formulalarini qo‘ying.", "Bitta ifoda hosil qiling.", "Qiymatlarni qo‘yib hisoblang."),
    "6.2.1.12/0": U("Proporsiya", "Summa — 100%, noma’lum — p%.", "Proporsiya tuzing va noma’lumni toping.", "Chegirma va soliq ketma-ket bo‘lsa — har birini alohida."),
    "6.2.2.03/0": U("Burchakdan qiymatga", "Sektor burchagini 360 ga bo‘ling — ulush.", "Ulushni jamiga ko‘paytiring.", "Mos qatorni jadvaldan toping."),
    "6.2.2.04/0": U("Diagrammadan tekshirish", "Eng katta sektor yoki ustun — eng katta formula natijasi.", "Variantlardagi tartibni natijalar tartibi bilan solishtiring.", "Mos kelmaganini chiqarib tashlang."),
    "6.3.04/0": U("Vaqt chizig‘i", "Animatsiyalarni vaqt o‘qida kesma qilib chizing.", "«Oldingisi bilan» — bir vaqtda, «Oldingisidan keyin» — ketma-ket.", "Oxirgi kesma oxiri — umumiy vaqt."),
    "6.3.06/0": U("Jadval yuritish", "Ustunlar: bosilgan tugma, slayd raqami.", "Har tugmadan keyin raqamni yozing.", "Oxirgi qator — javob."),
    "7.1.03/0": U("Jadvalni chizish", "Jadvalni qog‘ozda chizing.", "Qatorlarni (yozuvlar) va ustunlarni (maydonlar) sanang.", "Sarlavha qatorini yozuvlarga qo‘shmang."),
    "7.1.07/0": U("Teskari shart", "Shartga mos kelmaydigan qatorlarni o‘chiring.", "Qolganlari — natija.", "NOT bo‘lsa — shartni teskarisiga almashtirib hisoblang."),
    "7.1.08/0": U("Muhitda tekshirish", "Jadval va so‘rovni «Kod muhiti» (SQL) ga yozing.", "So‘rovni qismlab ishga tushiring: avval WHERE, keyin GROUP BY.", "Natijani qo‘lda hisoblaganingiz bilan solishtiring."),
    "7.1.09/0": U("Birlashgan jadval", "Ikki jadvalni kalit bo‘yicha bitta katta jadvalga yozing.", "Shartni shu jadvalga qo‘llang.", "Kerakli ustunlarni oling."),
    "7.1.10/0": U("Muhitda tekshirish", "Jadval va buyruqlarni «Kod muhiti» (SQL) ga yozing.", "Har buyruqdan keyin SELECT * qo‘shing.", "O‘zgarishlarni kuzating."),
    "8.1.04/0": U("Bitta formula", "V = (eni · dpi) · (bo‘yi · dpi) · i, o‘lchamlar dyuymda.", "Sonlarni ikkining darajalariga keltirib soddalashtiring.", "Birlikka o‘tkazing."),
    "9.1.1.07/0": U("Darajalar bilan", "Hajm va tezlikni ikkining darajalari ko‘rinishida yozing.", "Bo‘lishda darajalarni ayiring.", "Natijani sekunddan kerakli birlikka o‘tkazing."),
    "9.1.2.02/0": U("Darajalarni ayirish", "128, 64, 32, 16, 8, 4, 2, 1 ni yozing.", "Oktetdan eng katta darajani ayirib, o‘rniga 1 yozing.", "Qolgan xonalar — 0."),
    "9.1.2.03/0": U("Ikkilikda yozish", "Maskani 32 ta bit qilib yozing: n ta 1, qolgani 0.", "8 tadan bo‘ling.", "Har oktetni o‘nlikka o‘tkazing."),
    "9.1.2.04/0": U("Blok o‘lchami", "Maska okteti 255 dan farqli bo‘lsa: blok = 256 − oktet.", "IP oktetidan oshmaydigan, blokka karrali eng katta son — tarmoq okteti.", "Tugun raqami — farq."),
    "9.1.2.05/0": U("Blok o‘lchami", "Maskaning birinchi to‘liq bo‘lmagan oktetidan blok = 256 − oktet.", "Keyingi nol oktetlar uchun 256 ga ko‘paytiring.", "Kompyuterlar uchun 2 ni ayiring."),
    "9.1.2.06/0": U("Variantlarni yig‘ish", "Har variant tartibida bo‘laklarni ulang.", "Hosil bo‘lgan manzilda 4 ta oktet va har biri 0–255 ekanini tekshiring.", "Faqat bittasi to‘g‘ri bo‘ladi."),
    "9.2.1.02/0": U("Variantlarni yig‘ish", "Har variantdagi tartibda bo‘laklarni ulang.", "protokol://server/yo‘l/fayl shakliga mosligini tekshiring.", "Mos kelgani — javob."),
    "9.2.1.05/0": U("Eyler–Venn diagrammasi", "Ikki doira chizing: A va B.", "Kesishmaga & so‘rov sonini yozing.", "Qolgan bo‘laklarni ayirib toping, | — hammasi yig‘indisi."),
}


def _strip(blocks):
    return [b for b in blocks if not (b.get("data") or {}).get("viz")]


def _place(blocks, new):
    i = next((k + 1 for k, b in enumerate(blocks) if b.get("kind") in ("text", "callout")), 0)
    return blocks[:i] + new + blocks[i:]


def _svg(block, old):
    code = block["data"]["code"]
    prev = old.get(code)
    if prev:
        return prev
    sys.path.insert(0, str(ROOT))
    from ai_service import diagrams
    svg = diagrams.render(code)
    svg = re.sub(r">\s+<", "><", svg)                 # bo'sh joylar — xotira tejaladi
    return svg


def apply(doc: dict) -> dict:
    """doc — oqim JSON (yoz() natijasi). Ko'rgazmali bloklarni qayta qo'yadi; doc ni o'zgartirib qaytaradi."""
    old = {b["data"]["code"]: b["data"]["svg"] for l in doc["darslar"] for t in l["turlar"] for b in t["nazariya"]
           if b.get("kind") == "mermaid" and (b.get("data") or {}).get("svg")}
    for lesson in doc["darslar"]:
        for i, tt in enumerate(lesson["turlar"]):
            tt["usullar"] = [m for m in tt["usullar"] if not m.get("q2")]
            extra = USULLAR.get(f"{lesson['kod']}/{i}")
            if extra and len(tt["usullar"]) == 1:
                tt["usullar"].append(extra)
        t = lesson["turlar"][0]
        t["nazariya"] = _strip(t["nazariya"])
        for other in lesson["turlar"][1:]:
            other["nazariya"] = _strip(other["nazariya"])
        new = []
        code = lesson["kod"]
        if code in DIAGRAMS:
            b = json.loads(json.dumps(DIAGRAMS[code]))
            b["data"]["svg"] = _svg(b, old)
            new.append(b)
        if code in TABLES:
            new.append(TABLES[code])
        if code in SANDBOX:
            new.append(SANDBOX[code])
        if new:
            t["nazariya"] = _place(t["nazariya"], new)
    return doc


def main(argv):
    want = set(argv)
    known = {c.rsplit(".", 1)[0] for c in (*SANDBOX, *DIAGRAMS, *TABLES, *(k.split("/")[0] for k in USULLAR))}
    for f in sorted(OQIM.glob("*.json")):
        topic = f.stem
        if want and topic not in want or not want and topic not in known:
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))
        codes = {l["kod"] for l in doc["darslar"]}
        missing = [c for c in (*SANDBOX, *DIAGRAMS, *TABLES) if c.rsplit(".", 1)[0] == topic and c not in codes]
        if missing:
            print(topic, "— katalogda yo'q darslar:", missing)
        apply(doc)
        f.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        n = sum(1 for l in doc["darslar"] for t in l["turlar"] for b in t["nazariya"] if (b.get("data") or {}).get("viz"))
        print(f.name, "ko'rgazmali bloklar:", n)


if __name__ == "__main__":
    main(sys.argv[1:])

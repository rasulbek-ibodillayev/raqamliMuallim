"""5.3.2 JavaScript — dars matni (20.12)."""
from dars_matn_yordam import C, KOD, MM, T, TB, yoz

D01 = [
    T("JavaScript", """
**JavaScript (JS)** — veb-sahifalarni interaktiv qiluvchi dasturlash tili: tugmalar, formalar, animatsiyalar. 1995-yilda Brendan Eyx yaratgan. Brauzerda ishlaydi, Node.js yordamida serverda ham.

HTML sahifaga ulash: **<script>** tegi ichida yoki <script src="app.js"></script>.
"""),
    TB("Natijani chiqarish", ["Buyruq", "Qayerga"], [
        ["console.log(x)", "brauzer konsoliga (F12 → Console)"], ["alert('Salom')", "xabar oynasi"],
        ["document.write('…')", "sahifaning o‘ziga"], ["prompt('Ismingiz?')", "foydalanuvchidan qiymat so‘rash"],
        ["confirm('Rozimisiz?')", "OK/Cancel oynasi, true/false qaytaradi"],
    ]),
    C("Attestatsiyada diqqat", """
Konsolga chiqarish — **console.log()**, xabar oynasi — **alert()**. JavaScript va Java — butunlay boshqa tillar.
"""),
]

D02 = [
    T("O‘zgaruvchilar va turlar", """
- **let** — o‘zgaruvchi (qiymatini o‘zgartirish mumkin);
- **const** — o‘zgarmas;
- **var** — eski usul.

Turlar: number (butun va kasr bitta tur), string, boolean, undefined, null, object.

Muhim: **+** satr bilan ishlatilsa, **ulaydi**; boshqa arifmetik amallar (−, *, /) satrni songa aylantiradi.
"""),
    KOD("Turlarning aralashishi", """
console.log("5" + 3, "5" - 3, "5" * "2");
console.log(1 + 2 + "3", "1" + 2 + 3);
console.log(typeof 4.5, typeof "4", Number("7") + 1);
""", lang="js", natija="53 2 10\n33 123\nnumber string 8"),
    C("Attestatsiyada diqqat", """
Ifoda **chapdan o‘ngga** hisoblanadi: 1 + 2 + "3" = "33" (avval 3, keyin satr), "1" + 2 + 3 = "123".
"""),
]

D03 = [
    TB("Operatorlar", ["Operator", "Ma’nosi", "Misol"], [
        ["%", "qoldiq", "17 % 5 = 2"], ["**", "daraja", "2 ** 4 = 16"],
        ["++ / --", "1 ga oshirish / kamaytirish", "x++"], ["+=, -=, *=", "qisqa yozuv", "x += 3"],
        ["== va ===", "teng (tur aylantiriladi) / qat’iy teng", "5 == '5' true; 5 === '5' false"],
        ["&&, ||, !", "VA, YOKI, EMAS", "true && false = false"],
    ]),
    T("Butun bo‘lish", """
JS da butun bo‘lish operatori yo‘q: 7 / 2 = 3.5. Butun qism uchun **Math.floor(7 / 2)** = 3 yoki **Math.trunc**. Manfiy sonlarda: Math.floor(−3.5) = −4, Math.trunc(−3.5) = −3.

**x++** (postfiks) — avval eski qiymat ishlatiladi, keyin oshadi; **++x** (prefiks) — avval oshadi.
"""),
    KOD("Operatorlar", """
let x = 5;
let y = x++ + ++x;
console.log(x, y);
console.log(-17 % 5, Math.floor(-17 / 5), 5 == "5", 5 === "5");
""", lang="js", natija="7 12\n-2 -4 true false"),
    C("Attestatsiyada diqqat", """
JS da manfiy sonning qoldig‘i **manfiy**: −17 % 5 = −2 (Python’da 3). x++ + ++x: 5 + 7 = 12.
"""),
]

D04 = [
    T("if/else va switch", """
**if (shart) { … } else if (…) { … } else { … }** — shart qavs ichida, blok figurali qavslarda.

**switch** qiymatni case lar bilan **qat’iy** (===) solishtiradi. **break** bo‘lmasa, keyingi case lar ham bajariladi («tushib ketish»).
"""),
    KOD("break siz switch", """
let k = 2, s = "";
switch (k) {
  case 1: s += "a";
  case 2: s += "b";
  case 3: s += "c"; break;
  case 4: s += "d";
}
console.log(s);
""", lang="js", natija="bc"),
    T("Tushuntirish", """
k = 2 → case 2 dan boshlanadi: «b» qo‘shiladi; break yo‘q — case 3 ham bajariladi: «c»; keyin break. Natija: **bc**.
"""),
    C("Attestatsiyada diqqat", """
switch da break bo‘lmasa, mos case dan **keyingi barcha** case lar break uchraguncha bajariladi. default ham shu qoidaga bo‘ysunadi.
"""),
]

D05 = [
    T("Sikllar", """
- **for (let i = 0; i < n; i++) { … }** — boshlang‘ich qiymat; shart; qadam.
- **while (shart) { … }** — shart rost ekan.
- **do { … } while (shart)** — tana **kamida bir marta** bajariladi.
- for (const x of massiv) — massiv elementlari bo‘yicha.
"""),
    KOD("for va do-while", """
let s = "";
for (let i = 7; i > 0; i -= 3) s += i + ";";
console.log(s);
let n = 10, k = 0;
do { k++; n -= 4; } while (n > 0);
console.log(k, n);
""", lang="js", natija="7;4;1;\n3 -2"),
    C("Attestatsiyada diqqat", """
Son satrga qo‘shilganda ulanadi: i + ";" → "7;". do-while shart yolg‘on bo‘lsa ham **bir marta** bajariladi.
"""),
]

D06 = [
    T("Dastur natijasini kuzatish", """
Murakkab dasturlarda har bir o‘zgaruvchi uchun ustun ochib, **kuzatish jadvali** tuzing. Har bir siklning har aylanishini alohida qatorga yozing.

Eslatma: let bilan e’lon qilingan o‘zgaruvchi faqat o‘z blokida ({ } ichida) ko‘rinadi.
"""),
    KOD("Kuzatish uchun misol", """
let a = 3, b = 10, c = 0;
while (a < b) {
  a += 2;
  b -= 1;
  c++;
}
console.log(a, b, c);
""", lang="js", natija="9 7 3"),
    TB("Kuzatish jadvali", ["Aylanish", "a", "b", "c", "a < b?"], [
        ["boshida", "3", "10", "0", "ha"], ["1", "5", "9", "1", "ha"], ["2", "7", "8", "2", "ha"], ["3", "9", "7", "3", "yo‘q"],
    ]),
    C("Attestatsiyada diqqat", """
Shart har aylanish **oldidan** tekshiriladi. Oxirgi qatordagi qiymatlar — dastur natijasi.
"""),
]

D07 = [
    T("Massivlar", """
Massiv — [ ] ichidagi elementlar. **length** — elementlar soni. Metodlar: push (oxiriga qo‘shish), pop (oxiridan olish), shift/unshift (boshidan), indexOf (indeks; topilmasa −1), includes, slice, join, map, filter, reduce.

**Funksiya**: function f(a, b) { return a + b; } yoki strelkali: const f = (a, b) => a + b;
"""),
    KOD("Massiv va funksiya", """
const a = [4, 7, 1, 9];
a.push(5);
console.log(a.length, a.indexOf(9), a.indexOf(3));
const kv = a.filter(x => x % 2).map(x => x * x);
console.log(kv.join(","), a.reduce((s, x) => s + x, 0));
""", lang="js", natija="5 3 -1\n49,1,81,25 26"),
    C("Attestatsiyada diqqat", """
**length** — xossa, qavssiz (a.length). Topilmagan element indeksi **−1**. filter(x => x % 2) — toq sonlarni qoldiradi (qoldiq 1 — rost).
"""),
]

D08 = [
    T("DOM", """
**DOM (Document Object Model)** — sahifa elementlarining **obyektlar daraxti**. JS orqali elementni topib, uning matni, uslubi va atributlarini o‘zgartirish mumkin.

- document.getElementById('id') — id bo‘yicha;
- document.querySelector('.klass') — CSS selektor bo‘yicha;
- el.textContent = 'Salom' — matnni o‘zgartirish; el.innerHTML — HTML bilan;
- el.style.color = 'red' — uslub.
"""),
    TB("Hodisalar", ["Hodisa", "Qachon"], [
        ["onclick", "bosilganda"], ["oninput / onchange", "maydon qiymati o‘zgarganda"],
        ["onmouseover", "sichqoncha ustiga kelganda"], ["onload", "sahifa yuklanganda"], ["onsubmit", "forma yuborilganda"],
    ]),
    MM("Tugma bosilganda", """
flowchart LR
  U["Foydalanuvchi tugmani bosadi"] --> H["onclick hodisasi"] --> F["JS funksiyasi"] --> D["DOM o‘zgaradi:<br/>matn, rang, element"]
""", "Hodisa jarayoni: foydalanuvchi bosadi, onclick hodisasi JS funksiyasini chaqiradi, funksiya DOM ni o‘zgartiradi"),
    C("Attestatsiyada diqqat", """
id bo‘yicha topish — get**Element**ById (birlikda, «s» siz). Matnni o‘zgartirish: **.textContent** yoki .innerHTML, = belgisi bilan.
"""),
]

if __name__ == "__main__":
    yoz("5.3.2", [("5.3.2.01", D01), ("5.3.2.02", D02), ("5.3.2.03", D03), ("5.3.2.04", D04), ("5.3.2.05", D05),
                  ("5.3.2.06", D06), ("5.3.2.07", D07), ("5.3.2.08", D08)])

"""5.3.2 «JavaScript asoslari» dars oqimi: app/content/oqim/5.3.2.json.

Haqiqiy savollar (08.12 tahlili: 7 ta — sikl va satr 2, while kuzatish 2, massiv/funksiya 2, ~ amali). Natijalar Node.js'da
bajarib olinadi (oqim_yordam.JS), kod savolda JavaScript kod bloki bo'lib ko'rinadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_3_2.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, JS, M, O, Q, SQ, T, TB, bilim, code_q, tur, yoz  # noqa: E402


def jq(q, code):
    return code_q(q, code, "javascript")


t01 = bilim("JavaScript bilan tanishuv",
            "JavaScript (JS) — veb-sahifalarni interaktiv qiladigan til; brauzerda (va Node.js da serverda) interpretator bilan bajariladi. HTML ga "
            "<script> tegi bilan ulanadi (ichida yoki src=\"fayl.js\"). Natija chiqarish: console.log() — konsolga, alert() — oyna, document.write() — "
            "sahifaga. Izoh: // bir qatorli, /* … */ ko‘p qatorli. Buyruqlar oxirida «;» (ixtiyoriy, lekin tavsiya). Katta-kichik harf farqlanadi. "
            "Java bilan aloqasi yo‘q — boshqa til.",
            Q("JavaScript kodini HTML ga qaysi teg bilan ulanadi?", ["<script>", "<style>", "<link>", "<js>"], 0, "To‘g‘ri: <script>."),
            ["Chiqarish: console.log — konsol, alert — oyna.", "<script> — JS, <style> — CSS.", "Izoh: // va /* */."],
            [SQ("Konsolga natija chiqaruvchi buyruq qaysi?", "console.log()", ["print()", "echo()", "cout <<"], "JS da console.log."),
             SQ("Brauzerda xabar oynasini chiqaruvchi funksiya?", "alert()", ["console.log()", "prompt.write()", "msg()"], "alert — ogohlantirish oynasi."),
             SQ("JavaScript da bir qatorli izoh qanday yoziladi?", "// izoh", ["# izoh", "<!-- izoh", "-- izoh"], "// — JS, # — Python."),
             SQ("JavaScript qayerda bajariladi?", "brauzerda (va Node.js muhitida)", ["faqat printerda", "faqat Excel da", "faqat BIOS da"], "Brauzer dvigateli."),
             SQ("JavaScript va Java bir xil tilmi?", "yo‘q, ular turli tillar", ["ha, bir xil", "JavaScript — Java ning yangi versiyasi", "Java — JavaScript ning qisqasi"], "Nomi o‘xshash, xolos.", "easy"),
             SQ("Tashqi JS faylni ulash qaysi yozuv?", "<script src=\"app.js\"></script>", ["<link href=\"app.js\">", "<style src=\"app.js\">", "<js file=\"app.js\">"], "src atributi.", "medium"),
             SQ("JS da katta-kichik harf farqlanadimi?", "ha (Name va name — har xil)", ["yo‘q", "faqat satrlarda", "faqat funksiyalarda"], "Case-sensitive."),
             SQ("Foydalanuvchidan matn so‘raydigan oyna funksiyasi?", "prompt()", ["alert()", "confirm.log()", "input()"], "prompt — kiritish.", "medium"),
             SQ("Ko‘p qatorli izoh qanday yoziladi?", "/* izoh */", ["// izoh //", "<!-- izoh -->", "## izoh ##"], "/* … */."),
             SQ("Sahifaga to‘g‘ridan yozuvchi usul qaysi?", "document.write()", ["console.log()", "alert()", "window.print()"], "document — sahifa obyekti.", "medium"),
             SQ("Node.js nima?", "JavaScript ni brauzerdan tashqarida (serverda) bajaruvchi muhit", ["brauzer turi", "CSS kutubxonasi", "ma’lumotlar bazasi"], "Server JS.", "medium")])

t02 = tur("O‘zgaruvchilar va turlar", "hisob", [
    T("let, const, var",
      "O‘zgaruvchi e’loni: let (o‘zgaradi, blok ichida), const (o‘zgarmas), var (eski, funksiya ichida). Turlar: number (butun va kasr bir tur), "
      "string, boolean, undefined (qiymat berilmagan), null, object, array. typeof x — tur nomi. Satr + son = satr («5» + 3 = «53»), lekin «5» − 3 = 2, "
      "«5» * 2 = 10. == turni moslab solishtiradi («5» == 5 — true), === tur bilan (false). Number(«12») — son, String(5) — satr."),
    Q("console.log('5' + 3) natijasi?", ["53", "8", "xato", "'5'3"], 0, "To‘g‘ri: + satr bilan — ulash."),
], [M("Tur o‘zgarishi", ["+ da bitta satr bo‘lsa — ulash.", "−, *, / — songa aylantiradi.", "=== — tur ham teng bo‘lishi kerak."])],
    [JS("console.log('5' + 3)", d="easy"), JS("console.log('5' - 3)", d="easy"), JS("console.log('5' * '4')", d="medium"), JS("console.log(typeof 3.14)", wrong=["float", "double", "int"], d="easy"),
     JS("console.log('5' == 5, '5' === 5)", wrong=["true true", "false true", "false false"], d="medium"), JS("let x;\nconsole.log(typeof x)", wrong=["null", "number", "object"], d="medium"),
     JS("console.log(1 + 2 + '3')", d="medium"), JS("console.log('1' + 2 + 3)", d="medium"), JS("console.log(Number('12') + 8)", d="easy"),
     jq(SQ("Dastur qanday natija beradi?", "TypeError (const qayta o‘zgartirilmaydi)", ["10", "20", "undefined"], "const — o‘zgarmas.", "medium"), "const a = 10;\na = 20;\nconsole.log(a);"),
     JS("console.log(typeof [1, 2])", wrong=["array", "list", "number"], d="hard")])

t03 = tur("Operatorlar", "hisob", [
    T("Arifmetik, taqqoslash, mantiqiy, bitli",
      "+ − * / % ** (daraja); / — har doim kasr bo‘lishi mumkin (7 / 2 = 3.5), butun qism — Math.floor(7 / 2) yoki Math.trunc. ++ va −−: x++ — avval "
      "qiymat, keyin oshirish; ++x — avval oshirish. Taqqoslash: ===, !==, <, >=. Mantiqiy: && (va), || (yoki), ! (inkor). Bitli: & | ^ ~ << >>; "
      "~x = −x − 1 (~18 = −19). Qisqa yozuv: x += 3. Testda: x++ va ++x farqiga e’tibor bering."),
    Q("console.log(7 % 3 + 2 ** 3) = ?", ["9", "17", "10", "8"], 0, "To‘g‘ri: 1 + 8."),
], [M("Ustuvorlik", ["** → * / % → + −.", "Taqqoslash → && → ||.", "x++ — eski qiymat qaytadi."])],
    [JS("console.log(7 % 3 + 2 ** 3)", d="easy"), JS("console.log(~25)", d="medium"), JS("console.log(7 / 2)", d="easy"), JS("console.log(Math.floor(7 / 2))", d="easy"),
     JS("let x = 5;\nlet y = x++ + ++x;\nconsole.log(y)", d="hard"), JS("let a = 10;\na += 5;\na *= 2;\nconsole.log(a)", d="easy"), JS("console.log(6 & 3, 6 | 3)", wrong=["2 6", "7 2", "3 6"], d="medium"),
     JS("console.log(true && false || !false)", wrong=["false", "1", "undefined"], d="medium"), JS("console.log(5 > 3 > 1)", wrong=["true", "1", "undefined"], d="hard"),
     JS("console.log(2 ** 3 ** 2)", d="medium"), JS("console.log(-7 % 3)", d="hard")])

t04 = tur("if/else va switch", "hisob", [
    T("Shartlar",
      "if (shart) { … } else if (…) { … } else { … } — Python elif kabi birinchi rost tarmoq. Ternar: shart ? a : b. switch (x) { case 1: … break; "
      "default: … } — x qiymati case bilan === bo‘yicha solishtiriladi; break bo‘lmasa keyingi case lar ham bajariladi («tushib ketish»). Rost "
      "bo‘lmagan qiymatlar: 0, '', null, undefined, NaN, false. Testda: switch da break yo‘qligiga qarang."),
    Q("let x = 2; switch(x){case 1: s='a'; case 2: s='b'; case 3: s='c';} s = ?", ["c", "b", "a", "undefined"], 0, "To‘g‘ri: break yo‘q — 3-case gacha tushadi."),
], [M("Tarmoq tanlash", ["Shartlarni yuqoridan tekshiring.", "switch: mos case dan boshlab break gacha bajariladi.", "Ternar: shart rost — birinchi qiymat."])],
    [JS("let x = 2, s = '';\nswitch (x) {\n  case 1: s += 'a';\n  case 2: s += 'b';\n  case 3: s += 'c';\n}\nconsole.log(s)", d="medium"),
     JS("let x = 2, s = '';\nswitch (x) {\n  case 1: s += 'a'; break;\n  case 2: s += 'b'; break;\n  default: s += 'z';\n}\nconsole.log(s)", d="easy"),
     JS("let b = 78;\nlet h = b >= 86 ? 5 : b >= 71 ? 4 : 3;\nconsole.log(h)", d="easy"),
     JS("let n = 0;\nif (n) {\n  console.log('bor');\n} else {\n  console.log('yo‘q');\n}", wrong=["bor", "0", "false"], d="easy"),
     JS("let a = 12, b = 6;\nif (a > 15 && b < 8) console.log('king');\nif (a === b) console.log('queen');\nelse if (a > 10 || b % 3 === 0) console.log('rook');\nelse console.log('pawn');", wrong=["king", "queen", "pawn"], d="medium"),
     JS("let t = 25, s;\nif (t < 0) s = 'sovuq';\nelse if (t < 20) s = 'salqin';\nelse if (t < 30) s = 'iliq';\nelse s = 'issiq';\nconsole.log(s)", wrong=["salqin", "issiq", "sovuq"], d="easy"),
     JS("let x = '5';\nswitch (x) {\n  case 5: console.log('son'); break;\n  case '5': console.log('satr'); break;\n}", wrong=["son", "son satr", "undefined"], d="hard"),
     JS("let x = 7;\nconsole.log(x % 2 === 0 ? 'juft' : 'toq')", wrong=["juft", "7", "true"], d="easy"),
     JS("let k = 3, r = '';\nswitch (k) {\n  case 3: r += 'x';\n  case 4: r += 'y'; break;\n  case 5: r += 'z';\n}\nconsole.log(r)", d="medium"),
     JS("let s = '';\nconsole.log(s ? 'to‘la' : 'bo‘sh')", wrong=["to‘la", "''", "false"], d="easy"),
     JS("let a = 5;\nif (a > 3) { a++; if (a > 5) a += 10; } else a--;\nconsole.log(a)", d="medium")])

t05 = tur("for va while sikllari", "hisob", [
    T("Sikllar",
      "for (let i = 0; i < n; i++) { … } — boshlang‘ich; shart; qadam. while (shart) { … }, do { … } while (shart) — kamida bir marta. break — "
      "chiqish, continue — keyingi aylanish. for (const x of massiv) — elementlar, for (const k in obyekt) — kalitlar. Satr ham massivdek: s[i], "
      "s.length. Testda tez yo‘l: Python dagi range ga o‘xshatib yozing: for (i = 2; i <= 10; i += 2) — 2, 4, …, 10 (10 ham)."),
    Q("for (let i = 1; i <= 4; i++) s += i; (s = 0) s = ?", ["10", "6", "4", "15"], 0, "To‘g‘ri: 1 + 2 + 3 + 4."),
], [M("Aylanishlar", ["i ning qiymatlarini yozing (shart <= bo‘lsa chegara kiradi).", "Har aylanishda tanani bajaring.", "break/continue ga e’tibor bering."])],
    [JS("let s = 0;\nfor (let i = 1; i <= 10; i += 3) s += i;\nconsole.log(s)", d="easy"),
     JS("let out = '';\nfor (let n = 3; n > -5; n -= 2) out += n + ';';\nconsole.log(out)", wrong=["3;1;-1;-3;-5;", "3;1;-1;", "1;-1;-3;"], d="medium"),
     JS("const a = 'Sinfda 2026-yil 15 nafar o‘quvchi 38 ball oldi';\nlet s = '';\nfor (let i = 0; i < a.length; i++) {\n  const t = a[i];\n  if (t >= '0' && t <= '9') {\n"
        "    const son = Number(t);\n    if (son === 0) continue;\n    if (son % 2 === 0) s = s + t;\n    else s = t + s;\n  }\n}\nconsole.log(s)", d="hard"),
     JS("let x = 90;\nwhile (x < 100) x += 3;\nconsole.log(x)", d="easy"), JS("let i = 0;\ndo { i += 5; } while (i < 3);\nconsole.log(i)", d="medium"),
     JS("let s = 0;\nfor (let i = 0; i < 10; i++) {\n  if (i % 3 === 0) continue;\n  s += i;\n}\nconsole.log(s)", d="medium"),
     JS("let k = 0;\nfor (let i = 0; i < 4; i++)\n  for (let j = 0; j < i; j++) k++;\nconsole.log(k)", d="medium"),
     JS("let n = 2026, s = 0;\nwhile (n > 0) { s += n % 10; n = Math.floor(n / 10); }\nconsole.log(s)", d="medium"),
     JS("let p = 1;\nfor (const x of [2, 3, 4]) p *= x;\nconsole.log(p)", d="easy"),
     JS("let i = 0;\nwhile (true) { i++; if (i * i > 50) break; }\nconsole.log(i)", d="medium"),
     JS("let s = '';\nfor (const ch of 'olma') s = ch + s;\nconsole.log(s)", wrong=["olma", "amlo ", "OLMA"], d="easy")])

t06 = tur("Dastur natijasini kuzatish", "hisob", [
    T("O‘zgaruvchilar jadvali",
      "Murakkab sikl va shartlar aralashgan dasturda har aylanish uchun barcha o‘zgaruvchilarni jadvalga yozing. Shart sikl boshida tekshiriladi — "
      "sikl ichida o‘zgaruvchi chegaradan o‘tsa ham aylanish oxirigacha bajariladi. Bir nechta if ketma-ket — har biri alohida tekshiriladi. "
      "console.log(a, b, c) — probel bilan. Testda tez yo‘l: variantlarni oxirgi o‘zgaruvchi bo‘yicha solishtirib, keraksizlarini tashlang."),
    Q("let n = 1; while (n < 10) n *= 3; n = ?", ["27", "9", "10", "3"], 0, "To‘g‘ri: 1 → 3 → 9 → 27."),
], [M("Jadval", ["Ustunlar: aylanish, har o‘zgaruvchi.", "Shartni aylanish boshida tekshiring.", "Oxirgi qatordagi qiymatlar — javob."])],
    [JS("let k = 0, s = 0, n = 10;\nwhile (n < 40) {\n  n += k + 3;\n  if (n % 4 === 0) { s += n; k += 2; }\n  else { s -= k; k += 1; }\n  if (s > 30) n -= 5;\n}\nconsole.log(n, s, k)",
        wrong=["40 20 7", "36 26 6", "41 26 6"], d="hard"),
     JS("let a = 1, b = 1;\nfor (let i = 0; i < 5; i++) { const c = a + b; a = b; b = c; }\nconsole.log(b)", d="medium"),
     JS("let x = 100, c = 0;\nwhile (x > 1) { x = Math.floor(x / 3); c++; }\nconsole.log(c)", d="medium"),
     JS("let s = 0, i = 1;\nwhile (s < 20) { s += i; i += 2; }\nconsole.log(s, i)", wrong=["16 9", "20 9", "25 9"], d="medium"),
     JS("let a = 3, b = 8;\nfor (let i = 0; i < 3; i++) { const t = a; a = b - a; b = t + b; }\nconsole.log(a, b)", wrong=["3 8", "5 11", "8 3"], d="hard"),
     JS("let m = 0;\nfor (const v of [4, -2, 9, 0, 7]) if (v > m) m = v;\nconsole.log(m)", d="easy"),
     JS("let n = 12, d = 0;\nfor (let i = 1; i <= n; i++) if (n % i === 0) d++;\nconsole.log(d)", d="easy"),
     JS("let s = '';\nfor (let i = 1; i <= 3; i++) s += String(i).repeat(i);\nconsole.log(s)", d="medium"),
     JS("let x = 0;\nfor (let i = 0; i < 5; i++) { if (i === 3) break; x += i * 2; }\nconsole.log(x)", d="easy"),
     JS("let a = [1, 2, 3, 4, 5], s = 0;\nfor (let i = a.length - 1; i >= 0; i -= 2) s += a[i];\nconsole.log(s)", d="medium"),
     JS("let t = 50;\nwhile (t > 0) { t -= 7; if (t % 2 === 0) t -= 1; }\nconsole.log(t)", d="hard")])

t07 = tur("Massivlar va funksiyalar", "hisob", [
    T("Massiv metodlari va funksiya",
      "Massiv: let a = [3, 5, 7]; a.length; a.push(x) — oxiriga, a.pop() — oxirgisini olib tashlaydi, a.shift()/unshift — boshidan; a.indexOf(x), "
      "a.includes(x), a.join('-'), a.slice(1, 3) (yangi massiv), a.splice (joyida o‘zgartiradi), a.reverse(), a.sort() (standart — satr sifatida: "
      "[10, 9, 1].sort() → [1, 10, 9]). Funksiya: function f(n, m = 5) { return … } yoki const f = (x) => x * 2. Parametrga qiymat berilmasa — "
      "standart qiymat."),
    Q("let a = [3, 5, 7]; a.push(9); a.length = ?", ["4", "3", "9", "24"], 0, "To‘g‘ri: oxiriga bitta qo‘shildi."),
], [M("Massiv", ["push/pop — oxiri, shift/unshift — boshi.", "slice — nusxa, splice — o‘zgartiradi.", "Funksiyada standart parametrni hisobga oling."])],
    [JS("let a = [4, 5, 9];\na.push(a[0]);\na.pop();\na[1] = a[1] * 2;\nlet s = 0;\nfor (let i = 0; i < a.length; i++) {\n  if (a[i] % 2 === 0) s += a[i];\n  else s -= a[i];\n}\nconsole.log(s)", d="medium"),
     JS("function my_fun(n, m = 5) {\n  let a = 0;\n  if (m > n) a = 3 * m + n;\n  else a = 2 * n + m;\n  return a;\n}\nconst x = my_fun(8, 6);\nconst y = my_fun(7);\nconsole.log(3 * x + 4 * y)", d="hard"),
     JS("console.log([10, 9, 1].sort())", wrong=["[ 1, 9, 10 ]", "[ 10, 9, 1 ]", "[ 9, 10, 1 ]"], d="hard"),
     JS("const a = [1, 2, 3, 4, 5];\nconsole.log(a.slice(1, 3).join('-'))", wrong=["1-2-3", "2-3-4", "2,3"], d="medium"),
     JS("const f = x => x * x + 1;\nconsole.log(f(f(2)))", d="medium"), JS("const a = [4, 8, 15, 16];\nconsole.log(a.indexOf(15) + a.length)", d="easy"),
     JS("const a = [1, 2, 3];\nconst b = a;\nb.push(4);\nconsole.log(a.length)", d="hard"), JS("console.log([1, 2, 3, 4].filter(x => x % 2 === 0).reduce((s, x) => s + x, 0))", d="medium"),
     JS("function f(n) { return n <= 1 ? 1 : n * f(n - 1); }\nconsole.log(f(5))", d="easy"), JS("console.log([5, 1, 4].map(x => x * 2))", wrong=["[ 5, 1, 4 ]", "[ 10, 2, 8, 0 ]", "[ 2, 10, 8 ]"], d="easy"),
     JS("let a = [1, 2, 3, 4, 5];\na.splice(1, 2);\nconsole.log(a.length)", d="medium")])

t08 = bilim("DOM va hodisalar",
            "DOM (Document Object Model) — sahifa elementlarining daraxti; JS u orqali sahifani o‘zgartiradi. Element topish: document.getElementById('id'), "
            "querySelector('.klass'), querySelectorAll. O‘zgartirish: el.innerHTML / textContent (mazmun), el.style.color (uslub), el.value (forma maydoni), "
            "classList.add. Hodisalar: onclick, onchange, onmouseover, onload; addEventListener('click', f). Hodisa — foydalanuvchi harakati "
            "(bosish, yozish, sichqoncha) yoki sahifa yuklanishi.",
            Q("id bo‘yicha element topuvchi metod?", ["document.getElementById()", "document.getByName()", "window.find()", "console.get()"], 0, "To‘g‘ri: getElementById."),
            ["Topish: getElementById, querySelector.", "O‘zgartirish: innerHTML, textContent, style, value.", "Hodisa: onclick, addEventListener."],
            [SQ("DOM nima?", "sahifa elementlarining obyektlar daraxti", ["ma’lumotlar bazasi", "CSS fayli", "brauzer nomi"], "Document Object Model."),
             SQ("Tugma bosilganda ishlaydigan hodisa?", "onclick", ["onload", "onchange", "onmouseover"], "click — bosish."),
             SQ("Element matnini o‘zgartirish xususiyati?", "textContent (yoki innerHTML)", ["style", "id", "length"], "Mazmun."),
             SQ("Element rangini qizil qilish?", "el.style.color = 'red'", ["el.color = 'red'", "el.text = 'red'", "el.class = 'red'"], "style orqali."),
             SQ("Sahifa to‘liq yuklanganda ishlaydigan hodisa?", "onload", ["onclick", "onkeydown", "onblur"], "load — yuklanish."),
             SQ("CSS selektor bo‘yicha birinchi elementni topuvchi metod?", "document.querySelector()", ["document.getElementById()", "document.write()", "alert()"], "querySelector('.k').", "medium"),
             SQ("Forma maydonidagi kiritilgan qiymat qaysi xususiyatda?", "value", ["innerHTML", "style", "id"], "input.value."),
             SQ("Hodisa tinglovchisini qo‘shish metodi?", "addEventListener()", ["addEvent()", "listen()", "onEvent()"], "el.addEventListener('click', f).", "medium"),
             SQ("Sichqoncha element ustiga kelganda qaysi hodisa?", "onmouseover", ["onclick", "onload", "onsubmit"], "mouse over."),
             SQ("Elementga CSS klass qo‘shish?", "el.classList.add('klass')", ["el.class += 'klass'", "el.style.add('klass')", "el.addClass('klass')"], "classList.", "medium"),
             SQ("innerHTML va textContent farqi?", "innerHTML HTML teglarni ham talqin qiladi, textContent — faqat matn", ["farqi yo‘q", "textContent rasm qo‘yadi", "innerHTML faqat raqam oladi"],
                "HTML vs matn.", "hard")])

ATT = {
    "5.3.2.01": A("Attestatsiyaga o‘xshash savol", 0, SQ("JavaScript da natijani brauzer konsoliga chiqaruvchi buyruq qaysi?", "console.log()", ["print()", "document.close()", "echo()"],
                                                         "console.log — konsol.", "easy")),
    "5.3.2.02": A("Attestatsiyaga o‘xshash savol", 0, JS("console.log('7' + 2 - 1)", d="medium")),
    # 18109 (Attestatsiya 2022-03)
    "5.3.2.03": A("Attestatsiya, 2022-mart", 0, JS("console.log(~18)", d="medium")),
    "5.3.2.04": A("Attestatsiyaga o‘xshash savol", 0, JS("let x = 1, s = '';\nswitch (x) {\n  case 1: s += 'a';\n  case 2: s += 'b'; break;\n  case 3: s += 'c';\n}\nconsole.log(s)", d="medium")),
    # 19513 (Attestatsiya 2026-10)
    "5.3.2.05": A("Attestatsiya, 2026-oktabr", 0, JS("const a = 'Assalomu alaykum 609 nafar edik yana 132 nafarga oshdik';\nlet s = '';\nfor (let i = 0; i < a.length; i++) {\n  const text = a[i];\n"
                                                     "  if (text >= '0' && text <= '9') {\n    const son = Number(text);\n    if (son === 0) { continue; }\n    if (son % 2 === 0) { s = s + text; }\n"
                                                     "    else { s = text + s; }\n  }\n}\nconsole.log(s)", d="hard")),
    # 19529 (Attestatsiya 2026-10)
    "5.3.2.06": A("Attestatsiya, 2026-oktabr", 0, JS("let k = 0;\nlet s = 0;\nlet n = 7;\nwhile (n < 40) {\n  n += k + 3;\n  if (n % 4 === 0) {\n    s += n;\n    k += 2;\n  } else {\n    s -= k;\n    k += 1;\n  }\n"
                                                     "  if (s > 30) {\n    n -= 5;\n  }\n}\nconsole.log(n, s, k);", wrong=["40 20 7", "36 26 6", "41 26 6"], d="hard")),
    # 18341 (Attestatsiya 2026-04)
    "5.3.2.07": A("Attestatsiya, 2026-aprel", 0, JS("let a = [3, 5, 7];\na.push(a[0]);\na.pop();\na[1] = a[1] * 2;\nlet s = 0;\nfor (let i = 0; i < a.length; i++) {\n  if (a[i] % 2 === 0) {\n    s += a[i];\n"
                                                    "  } else {\n    s -= a[i];\n  }\n}\nconsole.log(s);", d="medium")),
    "5.3.2.08": A("Attestatsiyaga o‘xshash savol", 0, SQ("id=\"natija\" bo‘lgan element matnini «Salom» ga o‘zgartiruvchi to‘g‘ri kod qaysi?",
                                                         "document.getElementById('natija').textContent = 'Salom'", ["document.natija = 'Salom'", "getElementById('natija') = 'Salom'",
                                                                                                                      "document.write('natija', 'Salom')"], "Elementni topib, textContent ga yozamiz.", "medium")),
}

if __name__ == "__main__":
    yoz("5.3.2", [(f"5.3.2.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06, t07, t08], 1)], ATT)

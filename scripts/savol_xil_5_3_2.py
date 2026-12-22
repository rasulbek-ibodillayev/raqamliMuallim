"""5.3.2 JavaScript — moslashtirish va ko'p javobli savollar (natijalar node bilan ishga tushirib olinadi)."""
from savol_kod import KC, js, one
from savol_xil_yordam import K, KX, M, add


def mj(text, codes, hint):
    return M(0, text, [(c, one(js(c))) for c in codes], hint)


def kj(text, codes, want, hint):
    return KX(0, text, [(c, js(c) == want) for c in codes], hint)


SW = ("let d = 3, s = '';\nswitch (d) {\n  case 1: s += 'a';\n  case 3: s += 'b';\n  case 4: s += 'c'; break;\n"
      "  default: s += 'd';\n}\nconsole.log(s);")
LP = "let s = 0;\nfor (let i = 1; i <= 10; i += 3) {\n  s += i;\n}\nconsole.log(s);"
TR = "let a = 5, b = 2;\na = a + b;\nb = a - b;\na = a - b;\nconsole.log(a, b);"

QS = {
    "5.3.2.01": [
        M(0, "JavaScript buyrug‘ini vazifasi bilan moslashtiring.", [
            ("console.log()", "konsolga natija chiqaradi"), ("alert()", "xabar oynasini ko‘rsatadi"),
            ("prompt()", "foydalanuvchidan qiymat so‘raydi"), ("document.write()", "sahifaga matn yozadi")],
            ["Har buyruq natijani qayerga chiqarishini eslang.", "log — konsol, alert — oyna, prompt — so‘rov."], difficulty="easy"),
        K(0, "JavaScript haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["brauzerda bajariladi", "Node.js da serverda ham ishlaydi", "HTML sahifaga <script> tegi bilan ulanadi",
           "Java tilining yangi versiyasi", "faqat kompilyatsiyadan keyin ishlaydi"], [0, 1, 2],
          ["JavaScript va Java — boshqa-boshqa tillar.", "JS interpretator (brauzer dvigateli) bilan bajariladi."]),
    ],
    "5.3.2.02": [
        mj("typeof bilan yozilgan kodni natijasi bilan moslashtiring.",
           ["console.log(typeof 5)", "console.log(typeof '5')", "console.log(typeof true)", "console.log(typeof undefined)",
            "console.log(typeof [1, 2])"],
           ["typeof tur nomini satr ko‘rinishida qaytaradi.", "Massiv uchun typeof — 'object'."]),
        K(0, "O‘zgaruvchi e’lon qilish kalit so‘zlari haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["const bilan e’lon qilingan o‘zgaruvchiga qayta qiymat berib bo‘lmaydi", "let blok ichida ko‘rinadi",
           "var eski usul, funksiya darajasida ko‘rinadi", "let bilan e’lon qilingan o‘zgaruvchi o‘zgarmas", "const qiymatsiz e’lon qilinishi mumkin"],
          [0, 1, 2],
          ["const — o‘zgarmas, let — o‘zgaruvchan, blok ichida.", "const e’lon qilinganda darhol qiymat oladi."]),
    ],
    "5.3.2.03": [
        mj("Operatorli kodni natijasi bilan moslashtiring.",
           ["console.log('5' + 3)", "console.log('5' - 3)", "console.log(7 % 3)", "console.log(2 ** 4)", "console.log('5' * '2')"],
           ["+ satr bilan birlashtiradi, boshqa arifmetik amallar songa aylantiradi.", "'5' + 3 = '53', '5' − 3 = 2."]),
        kj("Qaysi kodlar true chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["console.log(5 == '5')", "console.log(null == undefined)", "console.log(3 > 2 && 2 > 1)", "console.log(5 === '5')",
            "console.log(!true)"], "true",
           ["== turni o‘zgartirib taqqoslaydi, === tur bilan birga.", "null == undefined — true; 5 === '5' — false."]),
    ],
    "5.3.2.04": [
        M(0, "switch dagi d qiymatini natija bilan moslashtiring (case 1: 'a'; case 3: 'b'; case 4: 'c', break; default: 'd').",
          [(f"d = {d}", js(SW.replace("let d = 3", f"let d = {d}"))) for d in (1, 3, 4, 7)],
          ["break bo‘lmasa, keyingi case lar ham bajariladi («tushib ketish»).", "d = 1 → abc, d = 3 → bc, d = 4 → c, boshqa → d."]),
        kj("Qaysi kodlar «ha» chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["console.log(0 ? 'yo‘q' : 'ha')", "console.log('' ? 'yo‘q' : 'ha')", "console.log([] ? 'ha' : 'yo‘q')", "console.log(1 ? 'yo‘q' : 'ha')",
            "console.log(null ? 'ha' : 'yo‘q')"], "ha",
           ["0, '', null, undefined, NaN — yolg‘on qiymatlar.", "Bo‘sh massiv [] — rost qiymat."]),
    ],
    "5.3.2.05": [
        mj("Siklli kodni natijasi bilan moslashtiring.",
           ["let s = ''; for (let i = 0; i < 4; i++) s += i; console.log(s)",
            "let s = ''; for (let i = 3; i > 0; i--) s += i; console.log(s)",
            "let i = 1, s = 0; while (i < 50) { s++; i *= 3; } console.log(s)",
            "let s = 0; for (let i = 1; i <= 5; i++) { if (i % 2) continue; s += i; } console.log(s)",
            "let k = 0; do { k++; } while (k < 0); console.log(k)"],
           ["for (boshlash; shart; qadam); continue — keyingi aylanishga o‘tadi.", "do…while kamida bir marta bajariladi."]),
        KC(0, "Dastur haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", LP,
           [(f"natija {js(LP)}", True), ("sikl 4 marta bajariladi", True), ("i qiymatlari 1, 4, 7, 10", True),
            ("natija 55", js(LP) == "55"), ("sikl 10 marta bajariladi", False)],
           ["i 1 dan boshlab 3 ga oshadi: 1, 4, 7, 10.", "Yig‘indi 1 + 4 + 7 + 10 = 22."], lang="javascript"),
    ],
    "5.3.2.06": [
        M(0, "Dasturni kuzating: let a = 5, b = 2; a = a + b; b = a - b; a = a - b. Qadamni a, b qiymatlari bilan moslashtiring.",
          [("a = a + b dan keyin", "a = 7, b = 2"), ("b = a - b dan keyin", "a = 7, b = 5"),
           ("a = a - b dan keyin", "a = {}, b = {}".format(*js(TR).split()))],
          ["Har qadamda faqat chap tomondagi o‘zgaruvchi o‘zgaradi.", "Yangi qiymat keyingi qadamda ishlatiladi."]),
        KC(0, "Dastur natijasi haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.", TR,
           [(f"ekranga «{js(TR)}» chiqadi", True), ("a va b qiymatlari almashadi", js(TR) == "2 5"),
            ("qo‘shimcha o‘zgaruvchi ishlatilmaydi", True), ("ekranga «5 2» chiqadi", js(TR) == "5 2"), ("b o‘zgarmaydi", False)],
           ["Qadamlarni ketma-ket bajaring: 7, 2 → 7, 5 → 2, 5.", "Uchinchi o‘zgaruvchisiz almashtirish usuli."], lang="javascript"),
    ],
    "5.3.2.07": [
        mj("Massiv metodli kodni natijasi bilan moslashtiring.",
           ["console.log([1, 2, 3].map(x => x * 2).join(','))", "console.log([5, 8, 1, 6].filter(x => x > 4).join(','))",
            "console.log([1, 2, 3, 4].reduce((s, x) => s + x, 0))", "console.log([3, 1, 2].length)", "console.log([4, 9, 2].indexOf(9))"],
           ["map — har elementni o‘zgartiradi, filter — saralaydi, reduce — yig‘adi.", "indexOf — o‘rni (0 dan)."]),
        kj("Qaysi kodlar 10 chiqaradi? Barcha to‘g‘ri javoblarni belgilang.",
           ["function f(a, b) { return a * b; } console.log(f(2, 5))", "const f = x => x + 5; console.log(f(5))",
            "console.log([1, 2, 3, 4].reduce((s, x) => s + x))", "console.log([10, 20].pop())", "console.log('1' + 0 - 0 + '')"], "10",
           ["Har funksiyani berilgan argumentlar bilan bajaring.", "pop() oxirgi elementni (20) qaytaradi."]),
    ],
    "5.3.2.08": [
        M(0, "DOM metodini yoki xossasini vazifasi bilan moslashtiring.", [
            ("document.getElementById('x')", "id bo‘yicha bitta elementni topadi"),
            ("document.querySelectorAll('.k')", "CSS selektor bo‘yicha barcha elementlarni topadi"),
            ("el.textContent = 'Salom'", "element matnini o‘zgartiradi"),
            ("el.addEventListener('click', f)", "bosilganda f funksiyasini chaqiradi"),
            ("document.createElement('p')", "yangi element yaratadi")],
            ["DOM — sahifa elementlari daraxti.", "get/query — topish, textContent — matn, addEventListener — hodisa."]),
        K(0, "Qaysilari brauzer hodisalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["click", "keydown", "submit", "print", "return"], [0, 1, 2],
          ["Hodisa — foydalanuvchi yoki brauzer harakati.", "print va return — hodisa nomi emas."]),
    ],
}

if __name__ == "__main__":
    add("5.3.2", QS)

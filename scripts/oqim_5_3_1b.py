"""5.3.1b «Python: sikllar» dars oqimi: app/content/oqim/5.3.1b.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 21 ta — while natijasi 5, break/else 3, ichma-ich 3, for/range 2).
Natijalar Python'da bajarib olinadi (oqim_yordam.PY).
Ishga tushirish: .venv/Scripts/python scripts/oqim_5_3_1b.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, PY, Q, SQ, T, TB, code_q, run_py, tur, yoz  # noqa: E402


def SUM(code, d="medium"):
    """Ekranga chiqqan sonlar yig'indisi (bir nechta qator)."""
    out = run_py(code).split()
    s = sum(int(x) for x in out)
    from oqim_yordam import O
    return code_q(O("Dastur ekranga chiqargan sonlar yig‘indisini toping.", s, [f"Chiqadigan sonlar: {', '.join(out)}.", f"Yig‘indi: {s}."], d), code)


t01 = tur("for sikli va range", "hisob", [
    T("range(a, b, k)",
      "for i in range(n) — i = 0, 1, …, n − 1; range(a, b) — a dan b − 1 gacha; range(a, b, k) — k qadam bilan (b kirmaydi), manfiy k — "
      "kamayish. Aylanishlar soni: (b − a + k − 1) // k (k > 0). for x in ro‘yxat/satr — har element. Yig‘indi s = 0 dan, ko‘paytma p = 1 dan. "
      "Testda tez yo‘l: range dagi sonlarni yozib chiqing — oxirgisi b dan kichik."),
    TB("range misollari", ["Ifoda", "Qiymatlar"], [["range(5)", "0 1 2 3 4"], ["range(2, 8, 2)", "2 4 6"], ["range(10, 0, -3)", "10 7 4 1"]]),
    Q("len(range(3, 20, 4)) = ?", ["5", "4", "17", "6"], 0, "To‘g‘ri: 3, 7, 11, 15, 19."),
], [M("Qiymatlarni yozish", ["range qiymatlarini ketma-ket yozing (oxirgisi kirmaydi).", "Har aylanishda o‘zgaruvchilarni yangilang.", "print joyiga qarang (sikl ichida/tashqarisida)."])],
    [PY("s = 0\nfor i in range(1, 11, 3):\n    s += i\nprint(s)", d="easy"), PY("p = 1\nfor i in range(2, 9, 2):\n    p *= i\nprint(p)"),
     PY("for i in range(10, 0, -3):\n    print(i, end=' ')", wrong=["10 7 4", "10 7 4 1 -2", "9 6 3"], d="medium"),
     PY("print(len(range(5, 50, 5)))", d="easy"), PY("s = ''\nfor ch in 'python':\n    s = ch + s\nprint(s)", wrong=["python", "PYTHON", "nohtypp"], d="medium"),
     PY("k = 0\nfor i in range(100):\n    if i % 7 == 0:\n        k += 1\nprint(k)", d="medium"),
     PY("a = [10, 20, 30, 40, 50, 60]\nx = 0\ny = len(a) - 1\nfor i in range(len(a)):\n    if i % 2 < 1:\n        print(a[x], end=' ')\n        x += 1\n    else:\n        print(a[y], end=' ')\n        y -= 1",
        wrong=["10 20 60 50 40 30", "10 30 50 60 40 20", "60 10 50 20 40 30"], d="hard"),
     PY("def demo(n):\n    a = n\n    b = a // 100\n    a = a - b * 100\n    c = a // 10\n    a = a % 10\n    return a + b + c\n\ns = 0\nfor i in range(10, 120, 20):\n    s = s + demo(i)\nprint(s)", d="hard"),
     PY("s = 0\nfor i in range(5):\n    s += i * i\nprint(s)", d="easy"), PY("for i in range(3):\n    print(i)\nprint(i)", wrong=["0\n1\n2", "0\n1\n2\n3", "3"], d="medium"),
     SQ("range(1, 10, 2) qaysi sonlarni beradi?", "1, 3, 5, 7, 9", ["1, 3, 5, 7, 9, 11", "2, 4, 6, 8", "1, 2, …, 10"], "10 kirmaydi, qadam 2.", "easy")])

t02 = tur("while sikli", "hisob", [
    T("Shart rost ekan",
      "while shart: — shart rost ekan tana takrorlanadi; tanada shartdagi o‘zgaruvchi o‘zgarishi kerak, aks holda cheksiz sikl. Natijani "
      "topish: har aylanishdan oldin shartni tekshiring. Masalan, x = 90; while x < 100: x += 3 → 93, 96, 99, 102 — 102 da shart yolg‘on, "
      "chiqadi: 102. Raqamlar bilan ishlash: while n > 0: n % 10 — oxirgi raqam, n //= 10. Testda tez yo‘l: «nechta qadamdan keyin "
      "chegaradan o‘tadi» ni ayirib bo‘lish bilan toping."),
    Q("x = 85; while x < 100: x += 4. x = ?", ["101", "97", "100", "99"], 0, "To‘g‘ri: 85 → 89 → 93 → 97 → 101."),
], [M("Shart oldidan", ["Shartni tekshiring.", "Rost — tanani bajaring, qiymatlarni yangilang.", "Yolg‘on — sikldan keyingi qatorga o‘ting."])],
    [PY("x = 85\nwhile x < 100:\n    x += 4\nprint(x)", d="easy"), PY("n = 2026\ns = 0\nwhile n > 0:\n    s += n % 10\n    n //= 10\nprint(s)"),
     PY("n = 1\nk = 0\nwhile n < 1000:\n    n *= 2\n    k += 1\nprint(k)"), PY("a, b = 48, 36\nwhile b:\n    a, b = b, a % b\nprint(a)"),
     PY("l = [0, 1, 2]\nfor i in l:\n    if i < 4:\n        l.append(i + 3)\nprint(l)", wrong=["[0, 1, 2, 3, 4, 5]", "[0, 1, 2]", "[3, 4, 5, 6]"], d="hard"),
     PY("x = 100\nwhile x > 10:\n    x //= 3\nprint(x)", d="medium"), PY("n = 12345\nr = 0\nwhile n:\n    r = r * 10 + n % 10\n    n //= 10\nprint(r)"),
     PY("i = 0\nwhile i < 10:\n    i += 3\n    print(i, end=' ')", wrong=["3 6 9", "0 3 6 9", "3 6 9 12 15"], d="medium"),
     PY("s = 0\ni = 1\nwhile s < 20:\n    s += i\n    i += 1\nprint(i)", d="hard"),
     code_q(SQ("Bu sikl necha marta bajariladi?", "cheksiz (i o‘zgarmaydi)", ["5 marta", "0 marta", "1 marta"], "Tana i ni o‘zgartirmaydi — shart doim rost.", "medium"),
            "i = 0\nwhile i < 5:\n    print(i)"),
     PY("x = 7\nc = 0\nwhile x != 1:\n    x = x // 2 if x % 2 == 0 else 3 * x + 1\n    c += 1\nprint(c)", d="hard")])

t03 = tur("break, continue va sikl else", "hisob", [
    T("Sikldan chiqish va o‘tkazib yuborish",
      "break — siklni darhol tugatadi; continue — joriy aylanishning qolgan qismini o‘tkazib, keyingisiga o‘tadi. Sikldagi else — sikl break "
      "siz tugaganda bajariladi (break bo‘lsa bajarilmaydi): tub sonni tekshirishda qulay. while True: … break — shart bilan chiqish. Testda "
      "tez yo‘l: break qaysi aylanishda ishlashini toping — undan keyingi hech narsa bajarilmaydi."),
    Q("for i in range(10): if i == 4: break; print(i) — nechta son chiqadi?", ["4", "5", "10", "3"], 0, "To‘g‘ri: 0, 1, 2, 3."),
], [M("Kuzatish", ["Har aylanishda break/continue shartini tekshiring.", "break — sikl tugaydi (else ham bajarilmaydi).", "continue — keyingi aylanishga."])],
    [SUM("i = 4\nwhile True:\n    if i % 3 == 0:\n        break\n    print(i)\n    i += 2", "medium"),
     PY("a = [1, 8, 7, 16, 4, 9, 2]\nc = 0\nfor i in range(len(a) - 1):\n    if (a[i] + a[i + 1]) % 2 == 0:\n        print(i)\n        c += 1\n        break\nif c == 0:\n    print(0)", d="medium"),
     SUM("for i in range(10):\n    if i % 3 == 0:\n        continue\n    print(i)", "medium"),
     PY("for n in range(2, 10):\n    if n % 4 == 0:\n        print(n)\n        break\nelse:\n    print('yo‘q')", d="medium"),
     PY("for n in range(5, 8):\n    if n % 4 == 0:\n        break\nelse:\n    print('topilmadi')\nprint(n)", wrong=["7", "8", "topilmadi\n8"], d="hard"),
     PY("s = 0\nfor i in range(1, 20):\n    if i % 5 == 0:\n        break\n    s += i\nprint(s)", d="easy"),
     PY("k = 0\nfor ch in 'attestatsiya':\n    if ch == 'a':\n        continue\n    k += 1\nprint(k)", d="medium"),
     code_q(SQ("a = [1, 4, 5, x, 3, 4, 9]. Dastur 0 chiqarishi uchun x o‘rnida quyidagilardan qaysi biri bo‘lishi kerak?", "8", ["3", "7", "ixtiyoriy butun son"],
               "1+4 toq, 4+5 toq; 5+x toq bo‘lishi uchun x juft; x+3 toq bo‘lishi uchun x juft; 3+4, 4+9 toq — x = 8.", "hard"),
            "a = [1, 4, 5, x, 3, 4, 9]\nc = 0\nfor i in range(len(a) - 1):\n    if (a[i] + a[i + 1]) % 2 == 0:\n        print(a[i + 1])\n        c += 1\n        break\nif c == 0:\n    print(0)"),
     PY("n = 29\nfor d in range(2, n):\n    if n % d == 0:\n        print('murakkab')\n        break\nelse:\n    print('tub')", wrong=["murakkab", "29", "tub\nmurakkab"], d="medium"),
     SUM("i = 0\nwhile i < 10:\n    i += 1\n    if i % 2:\n        continue\n    print(i)", "medium"),
     SQ("Sikldagi else qachon bajariladi?", "sikl break siz oxirigacha tugaganda", ["har aylanishda", "break bo‘lganda", "hech qachon"], "for/while … else.", "medium")])

t04 = tur("Ichma-ich sikllar", "hisob", [
    T("Ichki sikl har tashqi aylanishda to‘liq",
      "Ichma-ich siklda ichki sikl tashqi siklning har aylanishida boshidan oxirigacha bajariladi: tashqi n, ichki m — tana n · m marta. "
      "Ichki range tashqi o‘zgaruvchiga bog‘liq bo‘lsa (range(i)) — aylanishlarni qo‘shib chiqing: 0 + 1 + … + (n − 1). Ro‘yxat ko‘paytirish "
      "tuzog‘i: [[0] * m] * n — n ta bir xil ro‘yxatga havola; bittasini o‘zgartirsangiz hammasi o‘zgaradi. Testda tez yo‘l: ichki tananing "
      "bajarilishlar sonini formula bilan toping."),
    Q("for i in range(3): for j in range(4): k += 1. k = ?", ["12", "7", "3", "4"], 0, "To‘g‘ri: 3 · 4."),
], [M("Hisoblash", ["Tashqi aylanishlar sonini toping.", "Har biri uchun ichki aylanishlarni yozing.", "Yig‘indi — tana bajarilishlari."])],
    [PY("n, m = 3, 2\na = [[0] * m] * n\na[1][1] = 9\nprint(a[2][1])", d="hard"),
     PY("s = 0\nfor i in range(1, 11):\n    for j in range(1, 11):\n        s += 1\nprint(s)", d="easy"),
     PY("k = 0\nfor i in range(5):\n    for j in range(i):\n        k += 1\nprint(k)", d="medium"),
     PY("a = []\nfor i in range(2, 10):\n    for j in range(2, i):\n        if i % j == 0:\n            break\n    else:\n        a.append(i)\nprint(a)", wrong=["[2, 3, 5, 7, 9]", "[3, 5, 7]", "[2, 4, 6, 8]"], d="hard"),
     PY("for i in range(1, 4):\n    print('*' * i)", wrong=["***", "*\n*\n*", "***\n**\n*"], d="easy"),
     PY("s = 0\nfor i in range(1, 4):\n    for j in range(1, 4):\n        s += i * j\nprint(s)", d="medium"),
     PY("c = 0\nfor a in range(1, 10):\n    for b in range(a, 10):\n        if a + b == 10:\n            c += 1\nprint(c)", d="hard"),
     PY("m = [[1, 2, 3], [4, 5, 6]]\ns = 0\nfor row in m:\n    for x in row:\n        s += x\nprint(s)", d="easy"),
     PY("m = [[0] * 3 for _ in range(2)]\nm[0][0] = 7\nprint(m[1][0])", d="hard"),
     PY("k = 0\nfor i in range(3):\n    for j in range(3):\n        if i == j:\n            continue\n        k += 1\nprint(k)", d="medium"),
     PY("s = ''\nfor i in range(2):\n    for ch in 'ab':\n        s += ch\nprint(s)", wrong=["ab", "aabb", "abab ab"], d="easy")])

t05 = tur("Sikl natijasini kuzatish", "hisob", [
    T("Kuzatuv jadvali",
      "Murakkab siklni kuzatish: har aylanish uchun jadvalga i va barcha o‘zgaruvchilarni yozing. Ro‘yxat bilan: append — oxiriga qo‘shadi, "
      "a[i:j] = [...] — bo‘lakni almashtiradi (uzunlik o‘zgarishi mumkin), a[::-1] — teskari. Sikl ichida ro‘yxatni o‘zgartirish natijani "
      "kutilmagan qiladi — qadam-baqadam yuring. Testda tez yo‘l: variantlarni birinchi 2–3 element bo‘yicha solishtiring."),
    Q("a = [1, 2, 3, 4, 5]; a[2:4] = [7, 8, 9]. a = ?", ["[1, 2, 7, 8, 9, 5]", "[1, 2, 7, 8, 9]", "[7, 8, 9, 4, 5]", "[1, 2, 3, 7, 8, 9]"], 0,
      "To‘g‘ri: 2- va 3-indeksdagi elementlar o‘rniga uchta yangi."),
], [M("Jadval", ["Har aylanishda o‘zgaruvchilar va ro‘yxatni yozing.", "Ro‘yxat amallarini aniq bajaring.", "Variantlarni boshidan solishtiring."])],
    [PY("a = [1, 2, 3, 4, 5]\na[2:4] = [7, 8, 9]\nprint(a)", wrong=["[1, 2, 7, 8, 9]", "[7, 8, 9, 4, 5]", "[1, 2, 3, 7, 8, 9]"], d="medium"),
     PY("a = []\nn = 8\nfor i in range(2, n):\n    for j in range(2, i):\n        if i % j == 0:\n            break\n        else:\n            a.append(i)\nprint(a)",
        wrong=["[2, 3, 5, 7]", "[3, 5, 7]", "[3, 5, 5, 5, 7, 7, 7, 7]"], d="hard"),
     PY("a = [3, 1, 4, 1, 5]\nfor i in range(len(a)):\n    a[i] = a[i] * i\nprint(a)", wrong=["[3, 1, 4, 1, 5]", "[0, 1, 2, 3, 4]", "[3, 2, 12, 4, 25]"], d="medium"),
     PY("s = 0\nfor x in [5, -3, 8, -1, 0, 4]:\n    if x > 0:\n        s += x\nprint(s)", d="easy"),
     PY("a = [2, 7, 1, 8, 2, 8]\nm = a[0]\nfor x in a:\n    if x > m:\n        m = x\nprint(m)", d="easy"),
     PY("f = [1, 1]\nfor i in range(6):\n    f.append(f[-1] + f[-2])\nprint(f[-1])", d="medium"),
     PY("w = 'attestatsiya'\nd = {}\nfor ch in w:\n    d[ch] = d.get(ch, 0) + 1\nprint(d['t'])", d="medium"),
     PY("a = [1, 2, 3]\nb = a\nb.append(4)\nprint(len(a))", d="hard"),
     PY("x = 1\nfor i in range(1, 6):\n    x = x * 2 + i\nprint(x)", d="medium"),
     PY("s = 'informatika'\nr = ''\nfor i in range(0, len(s), 2):\n    r += s[i]\nprint(r)", wrong=["nomtk", "informatika", "ifrak"], d="medium"),
     PY("a = [5, 3, 8, 1]\nfor i in range(len(a) - 1):\n    if a[i] > a[i + 1]:\n        a[i], a[i + 1] = a[i + 1], a[i]\nprint(a)", wrong=["[1, 3, 5, 8]", "[5, 3, 8, 1]", "[3, 5, 8, 1]"], d="hard")])

t06 = tur("Sonlar bilan algoritmlar", "hisob", [
    T("Bo‘luvchilar, raqamlar, tub sonlar",
      "Ko‘p uchraydigan algoritmlar: bo‘luvchilar (for i in range(1, n + 1): if n % i == 0), ularning yig‘indisi yoki soni; tub son — "
      "bo‘luvchilari faqat 1 va o‘zi (2 dan √n gacha tekshirish yetarli); raqamlar yig‘indisi/ko‘paytmasi (n % 10, n // 10); teskari son; "
      "EKUB — Yevklid (a, b = b, a % b); mukammal son — o‘zidan kichik bo‘luvchilari yig‘indisi o‘ziga teng (6, 28). Testda: dastur nima "
      "qilishini bilish — kalit qatorlarni (n % i == 0, s += i) taniy olish."),
    Q("12 ning natural bo‘luvchilari soni?", ["6", "4", "12", "5"], 0, "To‘g‘ri: 1, 2, 3, 4, 6, 12."),
], [M("Algoritmni tanish", ["n % i == 0 — bo‘luvchi tekshiruvi.", "n % 10 va n // 10 — raqamlar bilan ishlash.", "a, b = b, a % b — EKUB."])],
    [code_q(SQ("Dastur nimani hisoblaydi?", "a sonining natural bo‘luvchilari yig‘indisini", ["a ning raqamlari yig‘indisini", "1 dan a gacha sonlar yig‘indisini", "a ning bo‘luvchilari sonini"],
               "a % i == 0 bo‘lganda s ga i qo‘shiladi.", "easy"), "a = int(input('a= '))\ns = 0\nfor i in range(1, a + 1):\n    if a % i == 0:\n        s = s + i\nprint(s)"),
     PY("n = 36\nk = 0\nfor i in range(1, n + 1):\n    if n % i == 0:\n        k += 1\nprint(k)", d="easy"),
     PY("c = 0\nfor n in range(2, 30):\n    if all(n % d for d in range(2, n)):\n        c += 1\nprint(c)", d="medium"),
     SUM("for n in range(2, 30):\n    if sum(d for d in range(1, n) if n % d == 0) == n:\n        print(n)", "medium"),
     PY("n = 360\np = 1\nwhile n:\n    if n % 10:\n        p *= n % 10\n    n //= 10\nprint(p)", d="medium"),
     PY("import math\nprint(math.gcd(84, 126))", d="easy"), PY("a, b = 12, 18\nprint(a * b // __import__('math').gcd(a, b))", d="medium"),
     PY("n = 100\nwhile n % 2 == 0:\n    n //= 2\nprint(n)", d="easy"),
     PY("x = 1234\nprint(sum(int(c) for c in str(x)))", d="easy"),
     code_q(SQ("Dastur nimani chiqaradi?", "n tub bo‘lsa True, aks holda False", ["n juft bo‘lsa True", "n ning bo‘luvchilari sonini", "n ning eng katta bo‘luvchisini"],
               "2 dan √n gacha bo‘luvchi topilmasa — tub.", "medium"),
            "n = int(input())\nprint(n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1)))"),
     PY("s = 0\nfor i in range(1, 101):\n    if i % 3 == 0 or i % 5 == 0:\n        s += i\nprint(s)", d="hard")])

ATT = {
    # 17919 (Attestatsiya 2024-05)
    "5.3.1b.01": A("Attestatsiya, 2024-may", 0, PY("a = [1, 2, 3, 4, 5]\nx = 0\ny = len(a) - 1\nfor i in range(len(a)):\n    if i % 2 < 1:\n        print(a[x], end=' ')\n        x += 1\n"
                                                   "    else:\n        print(a[y], end=' ')\n        y -= 1", wrong=["1 2 5 4 3", "2 4 5 3 1", "1 3 5 4 2"], d="hard")),
    # 19128 / 572 (Attestatsiya 2022)
    "5.3.1b.02": A("Attestatsiya, 2022", 0, PY("x = 90\nwhile x < 100:\n    x += 3\nprint(x)", d="easy")),
    # 18375 (Attestatsiya 2026-04)
    "5.3.1b.03": A("Attestatsiya, 2026-aprel", 0, SUM("i = 2\nwhile True:\n    if i % 3 == 0:\n        break\n    print(i)\n    i += 2", "medium")),
    # 19205 (Attestatsiya 2022)
    "5.3.1b.04": A("Attestatsiya, 2022", 0, PY("n = 5\nm = 4\na = [[0] * m] * n\na[0][0] = 4\nprint(a[1][0])", d="hard")),
    # 18279 (Attestatsiya 2022-10)
    "5.3.1b.05": A("Attestatsiya, 2022-oktabr", 0, PY("a = []\nn = 10\nfor i in range(2, n):\n    for j in range(2, i):\n        if i % j == 0:\n            break\n        else:\n            a.append(i)\nprint(a)",
                                                      wrong=["[2, 3, 5, 7]", "[3, 5, 7, 9]", "[1, 1, 1, 1, 1, 1, 1, 1]"], d="hard")),
    # 18235 (Attestatsiya 2022-10)
    "5.3.1b.06": A("Attestatsiya, 2022-oktabr", 0, PY("a = 12\ns = 0\nfor i in range(1, a + 1):\n    if a % i == 0:\n        s = s + i\nprint(s)", d="easy")),
}

if __name__ == "__main__":
    yoz("5.3.1b", [(f"5.3.1b.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06], 1)], ATT)

"""Bankni testologik tuzatish (22.12): xato kalitlar, izohsiz savollar, nuqsonli AI qoralamalari, qisqa javobli yopiq
savollarni ochiqqa o'tkazish, tipi yo'q savollarga tip biriktirish. Qayta ishga tushirsa bo'ladi: tuzatilganiga tegmaydi.

    .venv/Scripts/python scripts/bank_tuzatish.py --tekshir   # faqat hisobot
    .venv/Scripts/python scripts/bank_tuzatish.py             # DATABASE_URL (yoki .env) dagi bazaga yozadi

Qoralamalar tasdiqlanmaydi: tuzatilgani «Tekshiruvda» qoladi, yaroqsizi arxivga olinadi (ekspert qaytara oladi).
"""
import contextlib
import io
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ILDIZ))
sys.stdout.reconfigure(encoding="utf-8")
for qator in (ILDIZ / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in qator and not qator.lstrip().startswith("#"):
        k, v = qator.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"'))
os.environ["FLASK_RUN_FROM_CLI"] = "true"

# Tasdiqlangan savollar: izoh va matn tuzatishlari
TASDIQ = {
    2: dict(exp="x = 5 bo‘lgani uchun x > 3 sharti rost: if tarmog‘i bajariladi va x * 2 = 10 chiqadi. else tarmog‘i bajarilmaydi."),
    3: dict(exp="7 > 10 — yolg‘on, keyingi shart 7 > 5 — rost, shuning uchun elif tarmog‘i bajariladi, else tekshirilmaydi."),
    5: dict(exp="Funksiya o‘zini to‘xtovsiz chaqiradi; Python chaqiruvlar chuqurligini (odatda 1000) cheklaydi va RecursionError beradi."),
    6: dict(exp="Ikkilik qidiruv saralangan massivda ishlaydi, har qadamda oraliqni ikkiga bo‘ladi, shuning uchun murakkabligi O(log n)."),
    7: dict(exp="101101₂ = 32 + 8 + 4 + 1 = 45."),
    8: dict(exp="1101₂ = 1·8 + 1·4 + 0·2 + 1·1 = 13."),
    9: dict(exp="2F₁₆ = 2·16 + 15 = 47."),
    11: dict(exp="Klaviatura, sichqoncha va skaner ma’lumotni kompyuterga kiritadi; monitor va printer — chiqarish qurilmalari."),
    12: dict(exp="DNS (Domain Name System) domen nomini (masalan, edu.uz) unga mos IP-manzilga o‘giradi."),
    13: dict(exp="HTTP — gipermatn uzatish, DNS — domen nomini IP-manzilga o‘girish, IP — qurilma manzili, FTP — fayl uzatish."),
    14: dict(exp="(A ∨ B) ∧ ¬(A ∧ B) — istisno qiluvchi YOKI (XOR): faqat A va B qiymatlari har xil bo‘lganda 1."),
    15: dict(exp="OR elementi A ∨ B ni, NAND elementi ¬(A ∧ B) ni beradi; ular AND da birlashadi: F = (A ∨ B) ∧ ¬(A ∧ B)."),
    16: dict(exp="De Morgan qonuni: ¬(A ∧ B) = ¬A ∨ ¬B — inkor qavs ichiga kirganda ∧ amali ∨ ga almashadi."),
    17: dict(exp="A ustunda 1 dan katta qiymatlar 2- va 3-qatorda; B ustundagi mos sonlar yig‘indisi 20 + 30 = 50."),
    18: dict(exp="Birlamchi kalit (Primary Key) har bir yozuvni takrorlanmas tarzda aniqlaydi va bo‘sh (NULL) bo‘lmaydi."),
    4845: dict(accept=["42"]),
    4859: dict(exp="60₈ = 48, 120₇ = 49 + 14 = 63 → x = 63 − 48 = 15 = 2·6 + 3 = 23₆."),
    5166: dict(opts=["1,2,3", "1,3", "2,3", "faqat 2"]),
    5266: dict(text="PowerPoint dasturidagi From Beginning buyrug‘ining vazifasini ko‘rsating."),
    5279: dict(text="PowerPoint dasturida On Mouse Click buyrug‘i qanday vazifani bajaradi?"),
    5359: dict(sub=("arvixlangan", "arxivlangan")),
}

# Qoralamalar: noto'g'ri kalit, shart yoki izoh. k — kalit(lar), v — ochiq javob, r — moslashtirishning o'ng ustuni
QORALAMA = {
    19: dict(exp="10 + 6 = 16 = 10000₂."), 20: dict(exp="3A₁₆ = 3·16 + 10 = 58."), 21: dict(exp="FF₁₆ = 15·16 + 15 = 255."),
    22: dict(exp="HTTP — gipermatn, DNS — domen nomini IP ga o‘girish, FTP — fayl uzatish protokoli."),
    23: dict(exp="De Morgan qonuni: ¬(A ∨ B) = ¬A ∧ ¬B."),
    5447: dict(k=[2, 3], text="Quyidagi sonlardan qaysi birlarining ikkilik yozuvida aniq uchta «1» raqami qatnashadi?",
               exp="5 = 101₂ va 9 = 1001₂ — ikkitadan; 11 = 1011₂ va 14 = 1110₂ — uchtadan «1»."),
    5453: dict(v="69", exp="2A₁₆ = 42, 1B₁₆ = 27; 42 + 27 = 69."),
    5467: dict(k=[0, 3], exp="Tovushni harf bilan yozish va axborotni 0 va 1 ga o‘tkazish — kodlash. Belgini tushunish — dekodlash."),
    5493: dict(r=["27", "23", "19"], exp="123₄ = 16 + 8 + 3 = 27; 212₃ = 18 + 3 + 2 = 23; 34₅ = 15 + 4 = 19."),
    5497: dict(v="65", exp="1101₂ = 13, 101₂ = 5; 13 · 5 = 65."),
    5502: dict(r=["10₁₀", "16₁₀", "40₁₀"], exp="12₈ = 8 + 2 = 10; 20₈ = 16; 50₈ = 40."),
    5505: dict(k=[0, 1, 3], exp="39 + 29 = 68 = 104₈; 67 − 37 = 30 = 36₈; 42 − 14 = 28 = 34₈. 50 + 15 = 65 = 101₈, sakkizlikda 8 raqami yo‘q."),
    5507: dict(left=["25₈ + 37₈", "71₈ − 24₈", "44₈ + 27₈"], r=["64₈", "45₈", "73₈"],
               exp="21 + 31 = 52 = 64₈; 57 − 20 = 37 = 45₈; 36 + 23 = 59 = 73₈."),
    5519: dict(r=["38₁₀", "28₁₀", "39₁₀"], exp="123₅ = 25 + 10 + 3 = 38; 34₈ = 24 + 4 = 28; 213₄ = 32 + 4 + 3 = 39."),
    5522: dict(k=[0], exp="12₈ = 10, 20₈ = 16; chegaralar kiradi: 16 − 10 + 1 = 7 ta."),
    5523: dict(k=[0, 1], exp="5₈ = 5, 15₈ = 13: 5 < x < 13. 10₈ = 8 va 12 — mos; D₁₆ = 13, 15₈ = 13, 11₁₆ = 17 — mos emas."),
    5524: dict(v="272", exp="100₈ = 64, 110₈ = 72. Toq sonlar: 65 + 67 + 69 + 71 = 272."),
    5525: dict(r=["2 ta", "3 ta", "6 ta"], exp="5…6 — 2 ta; 33₅ = 18, 40₅ = 20 — 3 ta; 15₁₆ = 21, 1A₁₆ = 26 — 6 ta."),
    5526: dict(k=[0], opts=["14", "15", "13", "16"], exp="3 raqami qatnashgan eng kichigi 13₈ = 11, A qatnashgani 1A₁₆ = 26. Orasida 26 − 11 − 1 = 14 ta son."),
    5527: dict(k=[0], opts=["111", "93", "105", "90"], exp="10₁₆ = 16, 15₁₆ = 21: 16 + 17 + 18 + 19 + 20 + 21 = 111."),
    5534: dict(k=[0], text="Agar 34ₓ = 25₁₀ tenglik berilgan bo‘lsa, x asosning qiymatini toping.", exp="3x + 4 = 25 → 3x = 21 → x = 7."),
    5536: dict(k=[0, 2, 3], exp="26₈ = 22, 52₈ = 42, 15₈ = 13 — to‘g‘ri; 41₇ = 29, 31 emas."),
    5544: dict(k=[1], exp="a & b = 100100₂ = 36, a ^ b = 010011₂ = 19; 36 | 19 = 110111₂ = 55 (bu a | b ga teng)."),
    5546: dict(v="112", text="Python tilida a = 22 va b = 10 berilgan. (a ^ b) << 2 ifodaning o‘nlik qiymatini yozing.",
               exp="10110₂ ^ 01010₂ = 11100₂ = 28; 28 << 2 = 28 · 4 = 112."),
    5566: dict(k=[1], exp="i = 4 bit; 512 · 8 = 4096 bit; 4096 : 4 = 1024 ta belgi."),
    5567: dict(v="65536", exp="1536 · 8 : 768 = 16 bit; K = 2¹⁶ = 65536."),
    5570: dict(k=[1], opts=["6", "1", "12", "4"], text="64 ta belgili alifboda yozilgan matn hajmi 768 bayt. Har sahifada 64 qator, har qatorda 16 belgi bo‘lsa, matn necha sahifadan iborat?",
               exp="i = 6 bit; 768 · 8 : 6 = 1024 belgi; 64 · 16 = 1024 → 1 sahifa."),
    5574: dict(k=[0], exp="512 · 256 · 8 bit = 131072 bayt = 128 KB."),
    5575: dict(sub_opt=(3, "100x100 o'lchamli shunday tasvir hajmi 5000 baytni tashkil qiladi"),
               exp="16 = 2⁴ → i = 4 bit. 100 · 100 · 4 = 40000 bit = 5000 bayt. KB ga o‘tishda 8 · 1024 ga bo‘linadi."),
    5576: dict(v="117", exp="65536 = 2¹⁶; 200 · 300 · 16 : 8 = 120000 bayt; 120000 : 1024 ≈ 117,19 → 117."),
    5586: dict(k=[1], exp="11025 · 8 · 10 = 882000 bit; 882000 : 8 = 110250 bayt."),
    5588: dict(v="882000", text="Stereo (k = 2) audiofaylning diskretlash chastotasi 22050 Hz, kodlash chuqurligi 16 bit, davomiyligi 10 sekund. Fayl hajmini baytda hisoblang.",
               exp="22050 · 16 · 2 · 10 = 7056000 bit; : 8 = 882000 bayt."),
    5590: dict(k=[2], opts=["35", "45.5", "44.8", "36.2"], exp="700 · 1024 = 716800 bayt; 8000 · 2 = 16000 bayt/s; 716800 : 16000 = 44,8 s."),
    5592: dict(k=[0], opts=["117.19 MB", "58.59 MB", "234.38 MB", "11.72 MB"], exp="640 · 480 · 2 = 614400 bayt; 200 kadr: 122880000 bayt : 1048576 ≈ 117,19 MB."),
    5594: dict(v="691.65", accept=["691,65"], text="Video o‘lchami 800×600 piksel, 256 xil rang, 25 kadr/sekund, davomiyligi 1 daqiqa, audio yo‘lagi 5 MB. Umumiy hajm necha MB? (yuzdan birgacha yaxlitlang)",
               exp="800 · 600 · 1 bayt · 1500 kadr = 720000000 bayt ≈ 686,65 MB; + 5 MB = 691,65 MB."),
    5597: dict(k=[0], opts=["92 160 000 bayt", "9 216 000 bayt", "73 728 000 bayt", "46 080 000 bayt"], exp="320 · 240 · 2 = 153600 bayt; 600 kadr: 92 160 000 bayt."),
    5602: dict(k=[3], text="Modem 32000 bit/s tezlikda ishlashi kerak edi, nosozlik sababli tezlik 25% ga kamaydi. 120 000 bayt hajmli fayl necha soniyada tortib olinadi?",
               exp="32000 · 0,75 = 24000 bit/s; 120000 · 8 : 24000 = 40 s."),
    5603: dict(k=[0], opts=["102.4 soniya", "409.6 soniya", "25.6 soniya", "51.2 soniya"], exp="5 · 1024 · 1024 · 8 : 4 = 10485760 bit; : 102400 = 102,4 s."),
    5604: dict(k=[3], exp="26 + 10 = 36 belgi; 2⁵ = 32 < 36 ≤ 64 = 2⁶ → 6 bit."),
    5607: dict(v="80", exp="26 belgi → 5 bit; 5 · 5 = 25 bit → 4 bayt; 20 · 4 = 80 bayt."),
    5612: dict(k=[0], opts=["ABBD", "ABCD", "ABBC", "ADCA"], exp="101 010 010 11? emas — 101|010|011 bo‘linishi."),
    5620: dict(exp="1, 3 va 4-to‘plamlarda hech bir kod boshqasining boshlanishi emas; 1, 01, 001 ham prefiks shartini buzmaydi."),
    5642: dict(k=[1], exp="4 xil harf: 4 · 3 · 2 = 24 ta."),
    5643: dict(k=[0], opts=["12 ta", "20 ta", "15 ta", "25 ta"], exp="MAKTAB so‘zida 5 xil harf (A takrorlanadi). M dan keyin 4 · 3 = 12 ta."),
    5647: dict(k=[0], exp="Birinchi A, oxirgi M; o‘rtadagi 2 o‘ringa 6 harfdan: 6 · 5 = 30 ta."),
    5652: dict(text="Kodlash uchun «+» va «−» belgilari ishlatiladi, kod uzunligi kamida 4 ta, ko‘pi bilan 7 ta. Jami nechta kod tuzish mumkin?"),
    5653: dict(text="Alifboda faqat bitta belgi («+») bor va kod uzunligi 2 dan 4 gacha bo‘lsa, jami nechta kod tuzish mumkin?"),
    5676: dict(k=[1], exp="x = 4, 5, 6, 7; yig‘indisi 22."),
    5696: dict(sub=("Sinabdagi", "Sinfdagi")),
    5754: dict(sub=("Quyidagi tuzoq savol: ", "")), 5802: dict(sub=("Tuzoq savol: ", "")), 5513: dict(sub=("Tuzoq savol: ", "")),
    5635: dict(sub=("Tuzoq savol: ", "")), 6293: dict(sub=("Tuzoq savol: ", "")), 6304: dict(sub=("Tuzoq savol: ", "")),
    6907: dict(sub=("Tuzoq savol: ", "")), 6222: dict(sub=("Dasturiy ta'minot litsenziyalari bo'yicha tuzoq savol: ", "")),
    6665: dict(sub=(" (Tuzoq savol)", "")), 5459: dict(sub=("darsda keltirilgan", "to‘g‘ri ko‘rsatilgan")),
    6046: dict(sub=("darsdagi tub son tekshiruvi qoidasiga ko'ra ", "")),
    5795: dict(v="8", exp="X-A-B-C-Y = 2 + 1 + 2 + 3 = 8 — eng qisqasi (X-A-C-Y = 9, X-A-B-Y = 10)."),
    5796: dict(r=["9", "7", "8"], exp="3 + 2 + 4 = 9; 2 + 1 + 3 + 1 = 7; 5 + 3 = 8."),
    5831: dict(k=[3], exp="2·2+1 = 5; 5·2+0 = 10; 10·2+1 = 21; 21·2+1 = 43."),
    5835: dict(k=[0], opts=["26", "27", "25", "29"], exp="1 → 1·2+1 = 3 → 3·2+0 = 6 → 6·2+1 = 13 → 13·2+0 = 26."),
    5843: dict(v="3", exp="Usullar soni: 2 — 1; 3 — 1; 4 — 2; 5 — 2; 6 — (5 dan) 2 + (3 dan) 1 = 3 ta."),
    5871: dict(k=[1], code="a = 10\nb = 2\nwhile a >= b:\n    a = a - 3\n    b = b + 1", text="Quyidagi kodda sikl necha marta bajariladi?",
               exp="(10, 2) → (7, 3) → (4, 4) → (1, 5); 1 ≥ 5 yolg‘on. Sikl 3 marta bajarildi."),
    5878: dict(text="Dastur natijasini toping.", code="x = 5\ny = 20\nif x < y:\n    y = y // x\nx = x * 2\nprint(y)", py=1),
    5880: dict(text="Dastur ekranga nimani chiqaradi?", code="s = 0\nn = 1\nwhile n <= 4:\n    s = s + n\n    n = n + 1\nprint(s)", py=1),
    5883: dict(text="Quyidagi dastur qanday vazifani bajaradi?", code="a = int(input())\nif a > 0:\n    a = a * 2\nelse:\n    a = a - 3\nprint(a)"),
    5931: dict(k=[0], exp="3 · 2 = 6; 18 // 4 = 4; 14 − 6 + 4 = 12."),
    5956: dict(k=[0], exp="10 + 4 − 7 = 7."), 5959: dict(v="22", exp="«Informatika» — 11 harf; 11 + 11 = 22."),
    5988: dict(text="Python dasturi natijasini yozing.", code="# Dastur kodi\nx = 10\nx = x + 5\nprint(x)", py=1),
    5990: dict(k=[1], exp="17 = 5 · 3 + 2, qoldiq 2."),
    5992: dict(text="Dastur ekranga nimani chiqaradi?", code="x = 13\ny = 4\nprint(x // y + x % y)", py=1, exp="13 // 4 = 3, 13 % 4 = 1; 3 + 1 = 4."),
    5998: dict(text="Dastur ishga tushganda ekranga nima chiqadi?", code='x = 5\ny = 12\nif x > 3 and y < 10:\n    print("A")\nelif x == 5 or y % 4 == 0:\n    print("B")\n    print("C")\nelse:\n    print("D")', py=1),
    6000: dict(text="Dastur ekranga qaysi raqamni chiqaradi?", code="a = 8\nb = 4\nif not (a > 5) or b == 4:\n    if a % 2 == 0 and b > 5:\n        print(1)\n    else:\n        print(2)\nelse:\n    print(3)", py=1),
    6001: dict(text="Dastur natijasini aniqlang.", code="x = False\ny = True\nz = True\nprint(x or y and not z or x)", py=1),
    6002: dict(text="Dastur natijasini aniqlang.", code='x = 14\ny = 7\nif x % 2 == 0 and y % 2 == 0:\n    print("Python")\nelif x > 10 and y < 10:\n    print("Java")\nelse:\n    print("C++")', py=1),
    6014: dict(text="Dastur natijasini aniqlang.", code="i = 4\nif i > 2:\n    if i == 4:\n        print(bool(10))\n    else:\n        print(bool(0))\nelse:\n    print(bool(5))", py=1),
    6028: dict(text="Dastur ekranga nechta son chiqaradi?", code="for i in range(1, 8):\n    if i % 5 == 0:\n        break\n    if i % 2 == 0:\n        continue\n    print(i)"),
    6030: dict(text="Dastur natijasini toping.", code="x = 0\nfor i in range(5):\n    if i == 3:\n        break\n    x += i\nelse:\n    x += 10\nprint(x)", py=1),
    6034: dict(text="Dastur ekranga qaysi sonlarni chiqaradi?", code="n = 2\nfor i in range(1, n + 1):\n    for j in range(1, n + 1):\n        print(i * j, end=' ')"),
    6037: dict(k=[1], exp="x = 1 + (1 + 2 + 3 + 4) = 11."),
    6056: dict(text="Dastur natijasini aniqlang.", code="a = [10, 20, 30, 40, 50]\na.insert(1, 15)\na.pop()\nprint(a)", py=1),
    6058: dict(v="5", text="Dastur ekranga nimani chiqaradi?", code="ls = [2, 4, 6, 8, 10]\nls[::2] = [1, 3, 5]\nprint(ls[-1])", py=1, exp="0, 2, 4-indekslarga 1, 3, 5 yoziladi: [1, 4, 3, 8, 5]; oxirgisi 5."),
    6064: dict(text="Dastur ekranga nimani chiqaradi?", code="a = [2, 4, 6, 8]\nres = sum([x for x in a if x > 4])\nprint(res)", py=1),
    6082: dict(text="Dastur ekranga nimani chiqaradi?", code="f = lambda x, y=2: x * y\nprint(f(3, 4))", py=1),
    6084: dict(text="Dastur natijasini aniqlang.", code="def hisob(a, b=3):\n    return a + b\n\nprint(hisob(5))", py=1),
    6086: dict(text="Dastur natijasini aniqlang.", code="x = 10\n\ndef test():\n    x = 20\n    print(x, end=' ')\n\ntest()\nprint(x)", py=1),
    6088: dict(text="Dastur ekranga nimani chiqaradi?", code="a = 4\n\ndef modify():\n    global a\n    a = a + 6\n\nmodify()\nprint(a)", py=1),
    6090: dict(text="Quyidagi kodda qanday xatolik yuz beradi va nima uchun?", code="def compute():\n    print(num)\n    num = 15\n\ncompute()"),
    6093: dict(text="f(3) qiymatini toping.", code="def f(n):\n    if n <= 1:\n        return 1\n    return n * f(n - 1)\n\nprint(f(3))", py=1),
    6094: dict(text="fib(4) hisoblanganda fib(1) necha marta chaqiriladi?", code="def fib(n):\n    if n == 0:\n        return 0\n    if n == 1:\n        return 1\n    return fib(n - 1) + fib(n - 2)"),
    6095: dict(text="Faktorialni hisoblash funksiyasida xatoga yo‘l qo‘yildi. Uni chaqirganda qanday xatolik yuzaga keladi?", code="def fact(n):\n    return n * fact(n - 1)"),
    6105: dict(text="Dastur ekranga nimani chiqaradi?", code="import os\nprint(os.getcwd())"),
    6113: dict(text="Foydalanuvchi Cancel tugmasini bossa, konsolga nima chiqadi?", lang="javascript", code="let son = prompt('Son kiriting', '10');\nif (son === null) {\n  console.log(0);\n} else {\n  console.log(Number(son) + 5);\n}"),
    6122: dict(v="102", accept=['"102"'], exp="c = 8 % 3 = 2; c + a = 10 (son); 10 + \"2\" — matnlar birlashadi: \"102\"."),
    6136: dict(k=[0], opts=["n = 15, k = 4, s = 24", "n = 13, k = 3, s = 9", "n = 15, k = 2, s = 24", "n = 9, k = 2, s = 9"],
               exp="1-qadam: n = 9, s = 9, k = 2. 2-qadam: n = 9 + 2 + 4 = 15, s = 24, k = 4."),
    6138: dict(text="Sikl tugagach n qiymati nechaga teng bo‘ladi?", lang="javascript", code="let n = 5, k = 1, s = 2;\nwhile (n < 20) {\n  n += k + 2;\n  break;\n}"),
    6141: dict(v="9", exp="map: [1, 2, 3, 4]; filter: [2, 3, 4]; reduce: 2 + 3 + 4 = 9."),
    6146: dict(v="118", text="Konsolga nima chiqadi?", lang="javascript", code="function calc(n, m = 4) {\n  let res = 0;\n  if (m > n) {\n    res = 2 * m + n;\n  } else {\n    res = 3 * n + m;\n  }\n  return res;\n}\nlet x = calc(7, 5);\nlet y = calc(6);\nlet z = 2 * x + 3 * y;\nconsole.log(z);",
               exp="calc(7, 5) = 21 + 5 = 26; calc(6) = 18 + 4 = 22; z = 52 + 66 = 118."),
    6215: dict(), 6240: dict(v="\\", accept=["\\\\"], text="Windows’da to‘liq yo‘lda papkalarni bir-biridan ajratuvchi belgini yozing.",
               exp="Windows’da papkalar teskari chiziq (\\) bilan ajratiladi: C:\\Users\\Ali."),
    6250: dict(k=[0, 1, 2, 4], exp="* bo‘sh ham bo‘lishi mumkin, shuning uchun test2.pas ham mos. test.pas da «?» o‘rnida belgi yo‘q."),
    6257: dict(v="1", exp="a dan keyin aniq 2 ta belgi, so‘ng 1.dat: faqat abc1.dat mos keladi."),
    6338: dict(k=[1], exp="8 − 4·2 + 6/2 = 8 − 8 + 3 = 3."),
    6352: dict(k=[3], exp="C1 → B2: qator +1, ustun −1; formula =$A2+A$1 = 4 + 2 = 6."),
    6376: dict(k=[2], exp="7 dan kichigi: 2, 6, 4 — 3 ta; 5 dan kattasi: 6, 8, 10 — 3 ta; 3 − 3 = 0."),
    6393: dict(k=[0], exp="−12 / 5 = −2,4; eng yaqin butun son −2."),
    6398: dict(k=[1], exp="60 dan kattalari: 82 va 91 — 2 ta. 60 > 60 yolg‘on."),
    6444: dict(k=[1], text="Slayddagi matnga ikki animatsiya berilgan: 2 sekundlik va 1,5 sekundlik. Ikkinchisi With Previous (birinchisi bilan birga) bo‘lsa, jami necha sekund davom etadi?",
               exp="Bir vaqtda boshlanadi, shuning uchun jami vaqt eng uzuniga teng — 2 sekund."),
    6460: dict(r_sub=("Matnni katta harflarga o'tkazish", "Shrift sozlamalari oynasini ochish"), exp="Ctrl+W — faylni yopish, Ctrl+Shift+F — Shrift oynasi, Ctrl+Shift+C — formatni nusxalash."),
    6499: dict(k=[1], exp="BETWEEN chegaralarni ham oladi: 75 va 60 mos — 2 ta yozuv."),
    6501: dict(v="1", exp="110000 dan qimmatlari: Fizika, Ingliz tili, Kimyo; nomida «a» bori faqat Fizika — 1 ta."),
    6539: dict(k=[0], opts=["480000", "2400", "600", "240000"], exp="3 · 200 = 600, 4 · 200 = 800; 600 · 800 = 480000 piksel."),
    6552: dict(opts=["F8 tugmasi", "«C» tugmachasi", "Tab tugmasi", "F12 tugmasi"]),
    6631: dict(v="1", accept=["bir", "bitta"], text="OSI modelining yuqori uch pog‘onasi (Ilova, Taqdimot, Seans) TCP/IP modelining nechta qatlamiga mos keladi?",
               exp="Ular TCP/IP modelidagi bitta — Ilova (Application) qatlamiga mos keladi."),
    6632: dict(k=[0], exp="16 · 8 = 128 Mbit; 128 : 16 = 8 sekund."),
    6635: dict(left=["Hajmi 5 MB, tezlik 10 Mbit/s", "Hajmi 20 MB, tezlik 8 Mbit/s", "Hajmi 30 MB, tezlik 10 Mbit/s"], r=["4 sekund", "20 sekund", "24 sekund"],
               exp="5·8/10 = 4; 20·8/8 = 20; 30·8/10 = 24 sekund."),
    6643: dict(exp="01011000₂ = 64 + 16 + 8 = 88."),
    6647: dict(k=[1], exp="35 = 32 + 2 + 1 = 00100011₂: 3 ta «1» va 5 ta «0»."),
    6655: dict(k=[0, 1, 3], exp="240 = 11110000₂ → maska 28 ta «1». 77 AND 240 = 64, host ID = 77 − 64 = 13. AND tarmoq manzilini beradi."),
    6659: dict(exp="Blok hajmi 256 − 224 = 32: tarmoq oralig‘i 192.168.32.0 … 31. 35 bu oraliqqa kirmaydi."),
    6671: dict(exp="Oktetlar a, b, c, d tartibida yoziladi: 192.168.1.5."),
    6673: dict(k=[0], sub_opt=(1, "2001:db8:ab::734"), exp="«::» faqat bir marta — birinchi eng uzun nollar guruhi o‘rniga yoziladi: 2001:db8::ab:0:0:734."),
    6714: dict(sub=("turi matnda qanday nom bilan atalgan", "turi qanday ataladi")),
    6761: dict(exp="<table> — jadval, <tr> — qator, <th> — sarlavha katagi. <cell> tegi yo‘q, rowspan esa teg emas, atribut."),
    6800: dict(k=[1, 2, 3], exp="div > p faqat bevosita bolalarni tanlaydi; h1 + p — keyingi qo‘shni, ul ~ li — keyingi ukalar, div p — barcha avlodlar."),
    6811: dict(k=[0, 1], exp="text-align — tekislash, text-decoration — bezash; font-size va font-family shriftga tegishli, color-background xossasi yo‘q."),
    6846: dict(sub_opt_text=("Vijener shahrida", "Vijener shifrida")),
}
QORALAMA[5612]["exp"] = "101 → A, 010 → B, 010 → B, 011 → D: ABBD."
QORALAMA[5612]["sub"] = ("101010011", "101010010011")
JS_MATN = {6148: ("17428", ["17428", "74218", "82147", "74128"])}

# Shartining o'zi yaroqsiz (ziddiyatli, bir necha javobli, bahsli yoki berilganlari yo'q) — arxivga
ARXIV = {5461, 5569, 5624, 5578, 5584, 5596, 5611, 5645, 5669, 5675, 5686, 5720, 5731, 5743, 5745, 5797, 5833, 5836, 5837, 5893, 5902, 5916,
         5925, 5927, 6117, 6406, 6424, 6489, 6503, 6506, 6559, 6565, 6592, 6604, 6629, 6640, 6666, 6705, 6731, 6860, 6906}
ARXIV.discard(5569)         # 4 — to'g'ri

# Importda matni «<», «≤», «,» belgisidan keyin uzilib qolgan savollar (3.1.1.09): formulaning qolgan qismi.
# (davomi, kutilgan javob, tekshiruv, "min"/"max"/"soni") — javob to'liq tekshirib chiqiladi
def _i(a, b):
    return (not a) or b


_X, _R = range(1, 2001), range(121)
_DEL = " formula rost qiymatga ega bo‘ladi (ya’ni x ning har qanday musbat butun qiymatida 1 ga teng)?"
_XY = " (x va y — ixtiyoriy manfiy bo‘lmagan butun sonlar)"


def _kv(n, qat, m, qat2, k):
    """((x < n) → (x² < A)) ∧ ((y² < A) → (y ≤ k)); qat — A² bilan qat'iy solishtirishmi."""
    return lambda A: all(x * x < A if qat else x * x <= A for x in range(m + 1)) and all(_i(y * y < A if qat2 else y * y <= A, y <= k) for y in _R)


UZILGAN = {
    5139: (" A) ∧ (¬ДЕЛ(x, A) → (ДЕЛ(x, 15) → ¬ДЕЛ(x, 20)))" + _DEL, 30, "max", lambda A: 90 % A == 0 and all(_i(x % A, _i(x % 15 == 0, x % 20)) for x in _X)),
    5140: (" A) ∧ (¬ДЕЛ(x, A) → (ДЕЛ(x, 18) → ¬ДЕЛ(x, 24)))" + _DEL, 24, "max", lambda A: 120 % A == 0 and all(_i(x % A, _i(x % 18 == 0, x % 24)) for x in _X)),
    5141: (" A) ∧ (ДЕЛ(x, 28) → (¬ДЕЛ(x, A) → ¬ДЕЛ(x, 21)))" + _DEL, 14, "max", lambda A: 70 % A == 0 and all(_i(x % 28 == 0, _i(x % A, x % 21)) for x in _X)),
    5142: (" A) ∧ (ДЕЛ(x, 36) → (¬ДЕЛ(x, A) → ¬ДЕЛ(x, 45)))" + _DEL, 60, "max", lambda A: 120 % A == 0 and all(_i(x % 36 == 0, _i(x % A, x % 45)) for x in _X)),
    5145: (" A) ∨ (y < 30) ∨ (x < 30)" + _XY, 119, "max", lambda A: all(x + 3 * y > A or y < 30 or x < 30 for x in _R for y in _R)),
    5146: (" A) ∨ (x < y) ∨ (x ≥ 8)" + _XY, 50, "min", lambda A: all(x * y < A or x < y or x >= 8 for x in _R for y in _R)),
    5147: (" A) ∨ (x ≥ y) ∨ (y ≥ 13)" + _XY, 81, "min", lambda A: all(4 * x + 3 * y < A or x >= y or y >= 13 for x in _R for y in _R)),
    5148: (" A) ∨ (x > y) ∨ (y > 24)" + _XY, 121, "min", lambda A: all(2 * x + 3 * y < A or x > y or y > 24 for x in _R for y in _R)),
    5149: (" A) ∨ (x > y) ∨ (y > 13)" + _XY, 92, "min", lambda A: all(4 * x + 3 * y < A or x > y or y > 13 for x in _R for y in _R)),
    5150: (" A) ∨ (x ≥ y) ∨ (y > 6)" + _XY, 58, "min", lambda A: all(3 * x + 7 * y < A or x >= y or y > 6 for x in _R for y in _R)),
    5151: (" A) ∨ (y > x) ∨ (x > 60)" + _XY, 181, "min", lambda A: all(x + 2 * y < A or y > x or x > 60 for x in _R for y in _R)),
    5153: (" A) → (y ≤ 9))" + _XY, 99, "max", _kv(9, False, 9, False, 9)),
    5154: (" A) ∨ (x < y) ∨ (x ≥ 12)" + _XY, 122, "min", lambda A: all(x * y < A or x < y or x >= 12 for x in _R for y in _R)),
    5155: (" A) → (y ≤ 8))" + _XY, 55, "soni", _kv(5, True, 5, False, 8)),
    5156: (" A) → (y ≤ 10))" + _XY, 121, "max", _kv(9, True, 9, True, 10)),
    5157: (" A) → (y ≤ 13))" + _XY, 170, "min", _kv(13, True, 13, False, 13)),
    5158: (" A) → (y ≤ 15))" + _XY, 4, "min", _kv(3, False, 2, True, 15)),
    5159: (" A) → (y ≤ 12))" + _XY, 101, "min", _kv(11, True, 10, True, 12)),
    5160: (" A) → (y ≤ 6))" + _XY, 26, "min", _kv(5, True, 5, False, 6)),
    5161: (" A) → (y ≤ 9))" + _XY, 64, "min", _kv(9, False, 8, True, 9)),
    5162: (" A) → (y ≤ 13))" + _XY, 195, "max", _kv(13, False, 12, False, 13)),
    5163: (" A) → (y ≤ 15))" + _XY, 256, "max", _kv(3, False, 2, True, 15)),
    5164: (" A) → (y ≤ 11))" + _XY, 144, "max", _kv(11, False, 11, True, 11)),
}

# Javobi berilgan variantlarga bog'liq (yoki yozilishi bahsli) — yopiq qoladi
YOPIQ = {4822, 4922, 4931, 5078, 5093, 5200, 5248, 5250, 5251, 5252, 5253, 6528, 7045, 7093, 7133}
IMLO = [("butub son", "butun son"), ("suratga suratga", "suratga"), ("maksimal maksimal", "maksimal"), ("maksimal eng katta", "eng katta"), ("arvixlash", "arxivlash"),
        ("toping? a)240", "toping."), ("toping? a)19", "toping."), ("nomalanadi", "nomlanadi"), ("eng kami bilan", "kami bilan")]

# Bu skript faqat shu qoralamalar bor bazada ishlaydi: id'lar tasodifan boshqa savolga to'g'ri kelmasin
LANGAR = {5447: "Quyidagi sonlardan qaysi birlarining", 6652: "Tarmoq maskalarini ularning", 5279: "PowerPoint dasturi"}


def ishla(kod: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(kod, {"__name__": "__main__"})   # noqa: S102 — o'zimiz yozgan kichik kodlar
    return buf.getvalue().strip()


def yangi(q, d: dict) -> dict:
    """Savol + tuzatish → save payload."""
    data, ans, text = dict(q.data or {}), dict(q.answer or {}), d.get("text", q.text)
    if "sub" in d:
        text = text.replace(*d["sub"])
        text = text[:1].upper() + text[1:]
    if "opts" in d:
        data["options"] = d["opts"]
    if "sub_opt" in d:
        data["options"] = [d["sub_opt"][1] if i == d["sub_opt"][0] else o for i, o in enumerate(data["options"])]
    if "sub_opt_text" in d:
        data["options"] = [o.replace(*d["sub_opt_text"]) for o in data["options"]]
    if "left" in d:
        data["left"] = d["left"]
    if "r" in d:
        data["right"], ans["pairs"] = d["r"], list(range(len(d["r"])))
    if "r_sub" in d:
        data["right"] = [o.replace(*d["r_sub"]) for o in data["right"]]
    if "k" in d:
        ans = {"keys": d["k"]}
    if "v" in d:
        ans = {"value": d["v"]}
    if "accept" in d:
        ans["accept"] = d["accept"]
    if "code" in d:
        data["code"], data["lang"] = d["code"], d.get("lang", "python")
    return dict(subtopic_id=q.subtopic_id, type=q.type, difficulty=q.difficulty, text=text, data=data, answer=ans,
                explanation=d.get("exp", q.explanation), time_limit_s=q.time_limit_s)


# ---------------- Tipni o'xshashlik bo'yicha tanlash ----------------

def sozlar(text: str) -> Counter:
    s = re.sub(r"\d+", "0", re.sub(r"[‘’'ʻ`]", "", text.lower()))
    c = Counter()
    for w in re.findall(r"\w+|[^\w\s]", s):
        c[w] += 1
        if len(w) > 4:
            for i in range(len(w) - 3):
                c[w[i:i + 4]] += .4
    return c


def savol_sozlari(q) -> Counter:
    d = q.data or {}
    return sozlar(" ".join([q.text, str(d.get("code") or ""), str(d.get("lang") or ""),
                            *(str(x) for k in ("options", "variants", "left", "right") for x in d.get(k) or []), str(q.explanation or "")[:200]]))


def main(yoz: bool) -> None:
    from sqlalchemy import func, select

    from app import create_app
    from app.extensions import db
    from app.models import ProblemType, Question, User
    from app.services import question_bank as qb, typed_answer as ta

    with create_app().app_context():
        for i, bosh in LANGAR.items():
            q = db.session.get(Question, i)
            if q is None or not q.text.startswith(bosh):
                sys.exit(f"Baza boshqa: #{i} kutilgan savol emas")
        kim = db.session.scalar(select(User.id).where(User.role == "admin").order_by(User.id))
        n = Counter()

        def saqla(q, p):
            qb.save(p, kim, q.id, q.status, commit=False)

        for manba, holat in ((TASDIQ, "approved"), (QORALAMA, "review")):
            for i, d in manba.items():
                q = db.session.get(Question, i)
                if q is None or q.status != holat:
                    n["o‘tkazildi"] += 1
                    continue
                if q.type == "open" and (q.data or {}).get("variants"):      # avval ochiqqa o'tkazilgan
                    continue
                p = yangi(q, d)
                if d.get("py"):
                    chiq = ishla(d["code"])
                    togri = p["data"]["options"][p["answer"]["keys"][0]] if q.type == "single" else p["answer"]["value"]
                    if " ".join(chiq.split()) != togri:
                        sys.exit(f"#{i}: kod {chiq!r} chiqardi, javob {togri!r}")
                saqla(q, p)
                n["tuzatildi"] += 1
        for i, (v, opts) in JS_MATN.items():
            q = db.session.get(Question, i)
            if q.status == "review" and q.type == "single":
                kod = ('const a = "704 nafar o‘quvchiga yana 218 nafari qo‘shildi";\nlet s = "";\nfor (const t of a) {\n  if (t >= "0" && t <= "9") {\n'
                       '    const son = Number(t);\n    if (son === 0) continue;\n    if (son % 2 === 0) s = s + t;\n    else s = t + s;\n  }\n}\nconsole.log(s);')
                saqla(q, yangi(q, dict(text="Konsolga nima chiqadi?", lang="javascript", code=kod, opts=opts, k=[0],
                                       exp="7 → «7»; 0 tashlanadi; 4 → «74»; 2 → «742»; 1 (toq) → «1742»; 8 → «17428».")))
                n["tuzatildi"] += 1

        def matn(q, text, **data):
            saqla(q, dict(subtopic_id=q.subtopic_id, type=q.type, difficulty=q.difficulty, text=text, data={**(q.data or {}), **data}, answer=q.answer,
                          explanation=q.explanation, time_limit_s=q.time_limit_s))

        for i, (davom, javob, tur, f) in UZILGAN.items():
            q = db.session.get(Question, i)
            if q is None or not re.search(r"[<>≤,]$", q.text.strip()):
                continue
            mos = [A for A in range(1, 401) if f(A)]
            hisob = {"min": min, "max": max, "soni": len}[tur](mos)
            bank = q.answer["value"] if q.type == "open" else q.data["options"][q.answer["keys"][0]]
            if not (str(hisob) == str(javob) == bank):
                sys.exit(f"#{i}: hisob {hisob}, kutilgan {javob}, bankda {bank}")
            matn(q, q.text.strip() + davom)
            n["uzilgan matn tiklandi"] += 1
        for i in sorted(YOPIQ):
            q = db.session.get(Question, i)
            if q.type == "single" and (q.data or {}).get("typed") is not False:
                matn(q, q.text, typed=False)
                n["yopiq qoladi"] += 1
        for eski, yangisi in IMLO:
            for q in db.session.scalars(select(Question).where(Question.status.in_(("approved", "review")), Question.text.contains(eski))).all():
                matn(q, q.text.replace(eski, yangisi))
                n["imlo"] += 1
        q = db.session.get(Question, 6361)
        if len(q.data["options"]) == 5:
            matn(q, "Qaysi funksiyalar diapazondagi faqat sonli kataklar bilan ishlaydi (matnli kataklarni hisobga olmaydi)? Barcha to‘g‘ri javoblarni belgilang.",
                 options=[*q.data["options"], "COUNTA", "CONCATENATE"])
            n["tuzatildi"] += 1

        # Yaroqsiz qoralamalar va uzun matnli ochiq qoralamalar (javobi 3 belgidan uzun — yozilishi bahsli)
        for q in db.session.scalars(select(Question).where(Question.status == "review").order_by(Question.id)):
            uzun = q.type == "open" and not ta._NUMBER.match(str(q.answer.get("value", ""))) and len(str(q.answer.get("value", "")).strip()) > ta.MAX_LEN
            if q.source == "ai" and (q.id in ARXIV or uzun):
                q.status = "archived"
                qb.audit(kim, "archive", q.id, {"note": "22.12 testologik tekshiruv"})
                n["arxiv (uzun javob)" if uzun else "arxiv (yaroqsiz)"] += 1

        # Javobi son yoki 3 belgigacha bo'lgan yopiq savollar → ochiq (variantlari attestatsiya testi uchun data.variants da)
        for q in db.session.scalars(select(Question).where(Question.type == "single", Question.status.in_(("approved", "review"))).order_by(Question.id)):
            if (q.sig or "").startswith("oqim:"):
                continue                       # dars savollari JSON'dan yuklanadi
            snap = {"type": q.type, "text": q.text, "data": q.data, "answer": q.answer}
            new = ta.to_open(snap)
            if new["type"] == "open":
                p = dict(subtopic_id=q.subtopic_id, type="open", difficulty=q.difficulty, text=q.text, data=new["data"], answer=new["answer"],
                         explanation=q.explanation, time_limit_s=q.time_limit_s)
                saqla(q, p)
                n["ochiqqa o‘tdi"] += 1

        # Tip: darsdagi tasdiqlangan savollarga o'xshashligi bo'yicha (nazoratda 82% aniq; ekspert o'zgartira oladi)
        tiplar = defaultdict(list)
        for p in db.session.scalars(select(ProblemType).order_by(ProblemType.position)):
            tiplar[p.subtopic_id].append(p)
        namuna = db.session.scalars(select(Question).where(Question.status == "approved", Question.ptype_id.is_not(None))).all()
        docs = {q.id: savol_sozlari(q) for q in namuna}
        df = Counter()
        for c in docs.values():
            df.update(c.keys())

        def vektor(c):
            r = {k: (1 + math.log(x) if x >= 1 else x) * math.log((len(docs) + 1) / (df[k] + .5)) for k, x in c.items()}
            z = math.sqrt(sum(x * x for x in r.values())) or 1
            return {k: x / z for k, x in r.items()}

        def yaqin(a, b):
            return sum(x * b.get(k, 0) for k, x in a.items())

        vek, tipda = {i: vektor(c) for i, c in docs.items()}, defaultdict(list)
        for q in namuna:
            tipda[q.ptype_id].append(q.id)
        tip_v = {p.id: vektor(sozlar(f"{p.title} {(p.theory or '')[:600]}")) for ps in tiplar.values() for p in ps}
        for q in db.session.scalars(select(Question).where(Question.status.in_(("approved", "review")), Question.ptype_id.is_(None))):
            if (q.sig or "").startswith(("oqim:", "y2:")):        # dars boshidagi attestatsiya savoli va attestatsiya Y2 — ataylab tipsiz
                continue
            ps, v = tiplar.get(q.subtopic_id) or [], vektor(savol_sozlari(q))
            if not ps:
                n["tipsiz dars"] += 1
                continue

            def ball(p, v=v):
                s = sorted((yaqin(v, vek[i]) for i in tipda[p.id]), reverse=True)[:3]
                return (sum(s) / len(s) if s else 0) + .5 * yaqin(v, tip_v[p.id])

            q.ptype_id = max(ps, key=ball).id
            n["tip biriktirildi"] += 1
        db.session.flush()
        print(dict(n))
        print("holat:", db.session.execute(select(Question.status, Question.type, func.count()).group_by(Question.status, Question.type).order_by(Question.status)).all())
        db.session.commit() if yoz else db.session.rollback()


main("--tekshir" not in sys.argv)

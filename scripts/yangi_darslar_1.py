"""Yangi darslar, 1-qism (22.12): attestatsiyada tushgan, spetsifikatsiyada alohida dars bo'lmagan mavzular.
3.1.1.10 mantiqiy boshqotirmalar, 4.2.1.08 optimal vaqt va matnli masalalar, 5.1.07 Pascal kodini o'qish."""
from dars_matn_yordam import C, KOD, T, TB
from yangi_darslar_yordam import att, dars, kop, mos, q, tip

PM = "from itertools import permutations as P\nfor a, v, s in P((3, 4, 5)):\n    if {}:\n        print({})"


def ball(shart, chiq):
    return PM.format(shart, chiq)


# ---------------- 3.1.1.10 ----------------
dars("3.1.1.10", "Mantiqiy boshqotirmalar", 3, "rost va yolg‘on mulohazali masalalar, yarmi rost gaplar, moslik jadvali, joylashuv", ["jadval", "misol"],
     att(q("h", "Abbos, Xurshid va Zilola yangi o‘quvchi haqida gapirishdi. Abbos: «Ismi Otabek, ko‘zlari moviy». Xurshid: «Ismi Oybek, ko‘zlari qora». "
           "Zilola: «Ismi butunlay boshqacha, ko‘zlari qora emas». Har birining gapidan faqat yarmi rost. To‘g‘ri ta’rifni toping.",
           "Ismi Oybek, ko‘zlari moviy", ["Ismi Otabek, ko‘zlari qora", "Ismi boshqacha, ko‘zlari qora", "Ismi boshqacha, ko‘zlari moviy"],
           ["Ismi Otabek deb faraz qilsak: Xurshidning ismi yolg‘on, demak ko‘zi qora; lekin Zilolaning ikkala gapi ham yolg‘on chiqadi — ziddiyat.",
            "Ismi Oybek bo‘lsa: ko‘zi qora emas (Xurshid), moviy (Abbos), Zilolada ham bittasi rost — hammasi mos."]),
         manba="Attestatsiya savoli"),
     [tip("Nechta mulohaza rost: ballar va o‘rinlar", "hisob",
          ("Farazni tekshirish", "Shart «faqat bittasi rost» yoki «faqat bittasi yolg‘on» desa, har bir ehtimolni jadvalga yozib tekshiramiz. n kishi va n xil qiymat bo‘lsa, "
           "n! ta joylashuv bor (3 kishi — 6 ta). Har joylashuvda rost mulohazalarni sanaymiz va shartga mos kelganini qoldiramiz.\n\n"
           "Tez yo‘l: avval eng «kuchli» mulohazadan boshlang («Soli 4 ball olgan» — bitta qiymatni aniq belgilaydi)."),
          ("3 kishi 3 xil ball olgan. Nechta joylashuvni tekshirish yetarli?", ["6 ta", "3 ta", "9 ta", "27 ta"], "3! = 3 · 2 · 1 = 6."),
          ["Hamma ehtimolni (odatda 6 ta) ustunlarga yozing.", "Har ustunda rost mulohazalarni sanang.", "Shartdagi songa teng ustunni tanlang va qo‘shimcha shartni tekshiring."],
          [q("e", "Ali, Vali va Soli 3, 4 va 5 ball olishgan (har xil). «Ali 5 ball olgan» — rost, «Vali 3 ball olmagan» — rost. Soli necha ball olgan?", 3,
             None, ["Ali — 5. Qolganlari 3 va 4; Vali 3 olmagan → Vali 4.", "Soliga 3 qoladi."], tekshir=ball("a == 5 and v != 3", "s")),
           q("e", "Uch do‘st poygada 1-, 2- va 3-o‘rinni egalladi. Aziz birinchi emas, Bek uchinchi emas va birinchi emas. Aziz nechanchi o‘rinda?", 3, None,
             ["Bek na 1, na 3 → Bek 2-o‘rinda.", "Aziz birinchi emas → 3-o‘rin."]),
           q("m", "Ali, Vali va Soli 3 xil ball olishdi: 3, 4 yoki 5. Mulohazalardan faqat bittasi rost: «Ali 5 ball olmagan», «Vali 4 ball olmagan», «Soli 4 ball olgan». Soli necha ball olgan?", 5, None,
             ["«Soli 4 olgan» rost bo‘lsa, «Vali 4 olmagan» ham rost — ikkita rost, ziddiyat. Demak Soli 4 olmagan.",
              "«Vali 4 olmagan» rost bo‘lsa, 4 ni Ali olgan va «Ali 5 olmagan» ham rost — ziddiyat. Demak Vali 4, Ali 5 olmagan → Ali 3, Soli 5."],
             tekshir=ball("(a != 5) + (v != 4) + (s == 4) == 1", "s")),
           q("m", "Ali, Vali va Soli 3 xil ball olishdi: 3, 4 yoki 5. Mulohazalardan faqat bittasi rost: «Ali 3 ball olgan», «Vali 5 ball olgan», «Soli 4 ball olmagan». Soli 3 ball olmagani ma’lum. Ali necha ball olgan?", 4, None,
             ["Soli 3 olmagan → 4 yoki 5. Soli 4 bo‘lsa: qolganlar 3 va 5 — ikkala mulohaza birga rost yoki birga yolg‘on, bitta chiqmaydi.",
              "Soli 5 → «4 olmagan» rost, qolganlari yolg‘on: Ali 3 emas → Ali 4, Vali 3."],
             tekshir=ball("s != 3 and (a == 3) + (v == 5) + (s != 4) == 1", "a")),
           q("h", "Ali, Vali va Soli 3 xil ball olishdi: 3, 4 yoki 5. Mulohazalardan faqat bittasi yolg‘on: «Ali 3 ball olmagan», «Vali 3 ball olgan», «Soli 4 ball olgan». Soli necha ball olgan?", 5, None,
             ["Vali 3 bo‘lmasa, qolgan ikkisi rost bo‘lishi kerak: Ali 3 emas, Soli 4 — unda 3 ball hech kimga qolmaydi. Demak Vali 3.",
              "Vali 3 bo‘lgani uchun «Ali 3 olmagan» ham rost → yolg‘oni «Soli 4 olgan»: Soli 5, Ali 4."],
             tekshir=ball("(a != 3) + (v == 3) + (s == 4) == 2", "s")),
           q("h", "To‘rt o‘quvchi (A, B, C, D) 1–4-o‘rinlarni oldi. A: «Men 1-man». B: «Men 1- yoki 2-man». C: «Men 4-man». D: «Men 1-man». Faqat bittasi yolg‘on gapirgan. B nechanchi o‘rinda?", 2, None,
             ["A va D bir vaqtda birinchi bo‘lolmaydi — bittasi aynan shu yolg‘onchi. Demak B va C rost gapirgan.", "1-o‘rin A yoki D da, B ga 2-o‘rin qoladi."],
             tekshir="from itertools import permutations as P\nprint(*{b for a, b, c, d in P((1, 2, 3, 4)) if (a == 1) + (b <= 2) + (c == 4) + (d == 1) == 3})"),
           ]),
      tip("Yarmi rost gaplar va moslik jadvali", "hisob",
          ("Jadval usuli", "«Gapining yarmi rost» — ikki tasdiqdan aynan bittasi rost (XOR). Bitta tasdiqni rost deb olamiz, undan zanjir bo‘ylab qolganlarini chiqaramiz; "
           "ziddiyat chiqsa — faraz noto‘g‘ri.\n\nKim — nima (kasb, rang, shahar) masalasida jadval tuzing: mos bo‘lsa «+», bo‘lmasa «−». Bitta «+» qo‘yilsa, o‘sha qator va ustunning qolgan kataklari «−»."),
          ("«Ismi Otabek, ko‘zi moviy» gapining yarmi rost. Ismi Otabek bo‘lsa, ko‘zi haqida nima deyish mumkin?",
           ["ko‘zi moviy emas", "ko‘zi moviy", "aniqlab bo‘lmaydi", "ko‘zi qora"], "Ikki tasdiqdan aynan bittasi rost: ism rost — ko‘z rangi yolg‘on."),
          ["Bitta tasdiqni rost deb faraz qiling.", "Har kishining ikkinchi tasdig‘ini teskarisiga aylantirib boring.", "Ziddiyat chiqmagan faraz — javob."],
          [q("e", "Uch opa-singilning gullari: atirgul, lola, nargis. Nodira lola ekmagan, Madina lola ham, nargis ham ekmagan. Lolani kim ekkan? (Uchinchisi — Zuhra)", "Zuhra ekkan",
             ["Nodira ekkan", "Madina ekkan", "aniqlab bo‘lmaydi"], ["Madinaga faqat atirgul qoladi.", "Nodira lola ekmagan → nargis; lola — Zuhrada."]),
           q("e", "Aziz, Botir va Doston — shifokor, o‘qituvchi, dasturchi. Aziz shifokor emas va o‘qituvchi emas. Botir shifokor emas. Dostonning kasbi nima?", "shifokor",
             ["dasturchi", "o‘qituvchi", "aniqlab bo‘lmaydi"], ["Aziz — dasturchi. Botirga o‘qituvchi qoladi.", "Doston — shifokor."]),
           q("m", "Mashina haqida: 1-guvoh: «Oq Nexia edi». 2-guvoh: «Qora Cobalt edi». 3-guvoh: «Cobalt edi, rangi kulrang». Har birining gapidan faqat yarmi rost. Qanday mashina?", "oq Cobalt",
             ["oq Nexia", "qora Nexia", "qora Cobalt"], ["Cobalt bo‘lsa: 2-guvohda rang yolg‘on (qora emas), 3-guvohda kulrang yolg‘on → oq.", "1-guvoh: oq — rost, Nexia — yolg‘on. Mos."],
             tekshir="for r in ('oq', 'qora', 'kulrang'):\n    for m in ('Nexia', 'Cobalt'):\n        if ((r == 'oq') + (m == 'Nexia'), (r == 'qora') + (m == 'Cobalt'), (m == 'Cobalt') + (r == 'kulrang')) == (1, 1, 1): print(r, m)"),
           q("m", "Turnirda 3 jamoa qatnashdi. Uch taxmin: «Paxtakor 1-, Nasaf 2-o‘rin»; «Navbahor 1-, Nasaf 3-o‘rin»; «Navbahor 2-, Nasaf 1-o‘rin». Har taxminning aynan yarmi rost chiqdi. Nasaf nechanchi o‘rinda?", 3, None,
             ["Paxtakor 1 deb faraz qilamiz: Nasaf 2 emas → Nasaf 3, Navbahor 2.", "2-taxmin: Navbahor 1 — yolg‘on, Nasaf 3 — rost. 3-taxmin: Navbahor 2 — rost, Nasaf 1 — yolg‘on. Hammasi mos."],
             tekshir="from itertools import permutations as P\nprint(*[n for p, n, b in P((1, 2, 3)) if (p == 1) + (n == 2) == 1 and (b == 1) + (n == 3) == 1 and (b == 2) + (n == 1) == 1])"),
           q("h", "Uch quti: birida oltin bor. 1-qutida: «Oltin shu yerda». 2-qutida: «Oltin bu yerda emas». 3-qutida: «Oltin 1-qutida emas». Yozuvlardan faqat bittasi rost. Oltin nechanchi qutida?", 2, None,
             ["1- va 3-yozuv bir-birining inkori: aynan bittasi rost.", "Demak 2-yozuv yolg‘on: oltin 2-qutida."],
             tekshir="print(*[k for k in (1, 2, 3) if (k == 1) + (k != 2) + (k != 1) == 1])"),
           q("h", "Bir kishi: «Men yoki sherigim yolg‘onchimiz», dedi. Rostgo‘y doim rost, yolg‘onchi doim yolg‘on gapiradi. Ular kim?", "gapirgan rostgo‘y, sherigi yolg‘onchi",
             ["ikkalasi ham rostgo‘y", "ikkalasi ham yolg‘onchi", "gapirgan yolg‘onchi, sherigi rostgo‘y"],
             ["Gapirgan yolg‘onchi bo‘lsa, gapi rost bo‘lib qoladi — ziddiyat. Demak u rostgo‘y.", "Gapi rost va o‘zi yolg‘onchi emas → sherigi yolg‘onchi."]),
           mos("m", "Shart iborasini rost mulohazalar soni bilan moslashtiring (3 ta mulohaza berilgan).",
               [("faqat bittasi rost", "1 ta"), ("faqat bittasi yolg‘on", "2 ta"), ("hammasi yolg‘on", "0 ta"), ("birortasi ham yolg‘on emas", "3 ta")],
               "3 ta mulohazadan bittasi yolg‘on bo‘lsa, 2 tasi rost."),
           ])],
     [T("Mantiqiy boshqotirma nima", "Bunday savollarda formula emas, **mulohazalarning rost yoki yolg‘onligi** beriladi. Vazifa — hamma shartni bir vaqtda qanoatlantiradigan yagona holatni topish. "
        "Attestatsiyada uch xil ko‘rinishda uchraydi:\n\n- **«faqat bittasi rost»** (yoki yolg‘on): ballar, o‘rinlar;\n- **«gapining yarmi rost»**: ikki tasdiqdan aynan bittasi rost;\n- **moslik**: kim — qaysi kasb, rang, shahar."),
      T("Misol: faqat bittasi rost", "Ali, Vali va Soli 3, 4, 5 ball olishgan (har xil). «Ali 5 olmagan», «Vali 4 olmagan», «Soli 4 olgan» mulohazalaridan faqat bittasi rost. Oltita ehtimolni jadvalda tekshiramiz."),
      TB("Oltita ehtimol", ["Ali", "Vali", "Soli", "Ali ≠ 5", "Vali ≠ 4", "Soli = 4", "Rostlari"],
         [[3, 4, 5, "rost", "yolg‘on", "yolg‘on", "1 — mos"], [3, 5, 4, "rost", "rost", "rost", 3], [4, 3, 5, "rost", "rost", "yolg‘on", 2],
          [4, 5, 3, "rost", "rost", "yolg‘on", 2], [5, 3, 4, "yolg‘on", "rost", "rost", 2], [5, 4, 3, "yolg‘on", "yolg‘on", "yolg‘on", 0]]),
      T("Yarmi rost gaplar", "«Ismi Otabek, ko‘zlari moviy» gapining yarmi rost — demak, yo ismi Otabek va ko‘zi moviy **emas**, yo ismi boshqa va ko‘zi **moviy**.\n\n"
        "1. Birinchi kishining birinchi tasdig‘ini rost deb faraz qiling.\n2. Zanjir bo‘ylab qolgan tasdiqlarni toping.\n3. Ziddiyat chiqsa — farazni almashtiring."),
      KOD("Hamma holatni dastur bilan tekshirish", "from itertools import permutations\n\nfor ali, vali, soli in permutations((3, 4, 5)):\n    rost = (ali != 5) + (vali != 4) + (soli == 4)\n    if rost == 1:\n        print(ali, vali, soli)", natija="3 4 5"),
      C("Attestatsiyada diqqat", "**«Faqat bittasi yolg‘on»** — qolganlari rost degani. Ikki mulohaza bir-birining inkori bo‘lsa, ulardan **aynan bittasi** rost — shundan boshlash yechimni qisqartiradi.")],
     manba="A", dolzarblik=0.02)

# ---------------- 4.2.1.08 ----------------
KOPRIK = ("from itertools import combinations as C\nfrom functools import lru_cache\nT = {}\nn = len(T)\n@lru_cache(None)\ndef f(s, chap):\n    if not s and not chap: return 0\n"
          "    if chap:\n        return min(max(T[i] for i in j) + f(tuple(x for x in s if x not in j), False) for j in C(s, 2))\n"
          "    o = [i for i in range(n) if i not in s]\n    return min(T[i] + f(tuple(sorted(s + (i,))), True) for i in o) if s else 0\nprint(f(tuple(range(n)), True))")


dars("4.2.1.08", "Optimal vaqt va matnli masalalar", 3, "ko‘prikdan o‘tish, parallel ish, eng kam vaqt; yosh, miqdor va aqliy tenglamalar", ["jadval", "misol"],
     att(q("h", "To‘rt kishi tunda ko‘prikdan o‘tishi kerak: Ali 1, Vali 2, Hasan 3, Husan 4 daqiqada o‘tadi. Bitta fonar bor, ko‘prik ikki kishini ko‘taradi, juftlik sekinrog‘ining tezligida yuradi. Eng kamida necha daqiqada o‘tishadi?", 11, None,
           ["1 va 2 o‘tadi (2), 1 qaytadi (1), 3 va 4 o‘tadi (4), 2 qaytadi (2), 1 va 2 o‘tadi (2).", "2 + 1 + 4 + 2 + 2 = 11 daqiqa."], tekshir=KOPRIK.format("(1, 2, 3, 4)")),
         manba="Attestatsiya savoli"),
     [tip("Eng kam vaqtni topish", "hisob",
          ("Vaqtni tejash", "Ko‘prik: ikkita eng tezi fonarni tashiydi, ikkita eng sekini birga o‘tadi. t1 ≤ t2 ≤ t3 ≤ t4 uchun ikki usuldan kichigi:\n\n"
           "- t2 + t1 + t4 + t2 + t2;\n- t4 + t1 + t3 + t1 + t2.\n\nParallel ish: bir vaqtda bajariladigan amallar uchun eng uzuni, ketma-ketlari uchun yig‘indi olinadi. m ta joyga n ta tomon: ⌈n / m⌉ marta."),
          ("Ovqat 20 daqiqa pishadi, shu vaqtda 5 daqiqada salat tayyorlanadi. Jami necha daqiqa?", ["20", "25", "15", "5"], "Ishlar parallel — eng uzuni olinadi."),
          ["Qaysi ishlar parallel, qaysilari ketma-ket ekanini ajrating.", "Parallel — eng kattasi, ketma-ket — yig‘indi.", "Ko‘prikda ikkala usulni hisoblab, kichigini oling."],
          [q("e", "Choy 7 daqiqada qaynaydi, shu paytda 4 daqiqada buterbrod tayyorlanadi, keyin 10 daqiqa nonushta qilinadi. Eng kamida necha daqiqa kerak?", 17, None, ["7 va 4 parallel → 7.", "7 + 10 = 17."]),
           q("e", "Uch kishi ko‘prikdan 1, 2 va 5 daqiqada o‘tadi. Fonar bitta, bir vaqtda ikki kishi o‘ta oladi. Eng kam vaqt necha daqiqa?", 8, None,
             ["1 va 2 (2), 1 qaytadi (1), 1 va 5 (5).", "2 + 1 + 5 = 8."], tekshir=KOPRIK.format("(1, 2, 5)")),
           q("m", "Tovaga bir vaqtda 2 ta non sig‘adi, har tomoni 1 daqiqada qizaradi. 3 ta nonning ikkala tomonini qizartirish uchun eng kamida necha daqiqa kerak?", 3, None,
             ["Jami 3 · 2 = 6 tomon, bir daqiqada 2 ta tomon.", "6 : 2 = 3 daqiqa (1A 2A, 1B 3A, 2B 3B)."]),
           q("m", "To‘rt kishi ko‘prikdan 1, 2, 5 va 10 daqiqada o‘tadi (fonar bitta, ko‘prik ikki kishilik). Eng kam vaqt necha daqiqa?", 17, None,
             ["1-usul: 2 + 1 + 10 + 2 + 2 = 17.", "2-usul: 10 + 1 + 5 + 1 + 2 = 19. Kichigi 17."], tekshir=KOPRIK.format("(1, 2, 5, 10)")),
           q("m", "A ish 3 soat, B ish 4 soat davom etadi, C ish 2 soat bo‘lib, A va B tugagandan keyin boshlanadi. A va B parallel bajarilsa, loyiha necha soatda tugaydi?", 6, None, ["max(3, 4) = 4.", "4 + 2 = 6 soat."]),
           q("h", "To‘rt kishi ko‘prikdan 1, 4, 5 va 6 daqiqada o‘tadi (fonar bitta, ko‘prik ikki kishilik). Eng kam vaqt necha daqiqa?", 17, None,
             ["1-usul: 4 + 1 + 6 + 4 + 4 = 19.", "2-usul: 6 + 1 + 5 + 1 + 4 = 17. Kichigi 17."], tekshir=KOPRIK.format("(1, 4, 5, 6)")),
           q("h", "9 ta tangadan biri soxta va yengil. Pallali tarozida uni kafolatli topish uchun eng kamida necha marta tortish kerak?", 2, None,
             ["Har tortish 3 xil natija beradi: 3ᵏ ≥ 9.", "3² = 9 → 2 marta (3/3/3, keyin 1/1/1)."]),
           ]),
      tip("Yosh, miqdor va aqliy tenglamalar", "hisob",
          ("Farq o‘zgarmaydi", "Yosh masalasida ikki kishi yoshining ayirmasi hech qachon o‘zgarmaydi. «Ota + bola = S1, ota + bobo = S2» bo‘lsa, bobo − bola = S2 − S1; bola n yoshga to‘lganda bobo n + (S2 − S1) yoshda.\n\n"
           "Boshlar va oyoqlar: hammasi ikki oyoqli desak, ortiqcha oyoqlar : 2 — to‘rt oyoqlilar soni."),
          ("Otasi o‘g‘lidan 26 yosh katta. 10 yildan keyin necha yosh katta bo‘ladi?", ["26", "36", "16", "52"], "Yoshlar ayirmasi o‘zgarmaydi."),
          ["Noma’lumni belgilang va shartlarni tenglama qilib yozing.", "Tenglamalarni bir-biridan ayiring — umumiy noma’lum qisqaradi.", "Javobni shartga qo‘yib tekshiring."],
          [q("e", "Aka 14, uka 9 yoshda. Uka 20 yoshga to‘lganda aka necha yoshda bo‘ladi?", 25, None, ["Farq 14 − 9 = 5.", "20 + 5 = 25."]),
           q("e", "Hovlida tovuq va qo‘ylar bor: 10 bosh, 28 oyoq. Qo‘ylar nechta?", 4, None, ["Hammasi tovuq bo‘lsa 20 oyoq; ortiqcha 8.", "8 : 2 = 4 ta qo‘y."], tekshir="print(*[k for k in range(11) if 4 * k + 2 * (10 - k) == 28])"),
           q("m", "Ota va bola yoshlari yig‘indisi 38, ota va bobo yoshlari yig‘indisi 81. Bola 10 yoshga to‘lganda bobo necha yoshda bo‘ladi?", 53, None,
             ["(ota + bobo) − (ota + bola) = bobo − bola = 81 − 38 = 43.", "10 + 43 = 53."], tekshir="print(*{10 + (81 - (38 - b)) - b for b in range(1, 11)})"),
           q("m", "Ona 34, qizi 10 yoshda. Necha yildan keyin ona qizidan 3 marta katta bo‘ladi?", 2, None, ["34 + x = 3(10 + x) → 34 + x = 30 + 3x.", "x = 2."], tekshir="print(*[x for x in range(60) if 34 + x == 3 * (10 + x)])"),
           q("m", "Shilliqqurt 10 metrli ustunga kunduzi 3 m ko‘tariladi, kechasi 2 m tushadi. U nechanchi kuni tepaga yetadi?", 8, None, ["Har sutkada +1 m; 7 sutkadan keyin 7 m.", "8-kuni 7 + 3 = 10 m."],
             tekshir="h = k = 0\nwhile True:\n    k += 1; h += 3\n    if h >= 10: break\n    h -= 2\nprint(k)"),
           q("h", "Uch o‘g‘il yoshlarining ko‘paytmasi 36. Yoshlar yig‘indisi aytilganda ham javobni topib bo‘lmadi. «Kichigi yolg‘iz» (eng kichigi bitta) degan ma’lumot yetarli bo‘ldi. Katta o‘g‘il necha yoshda?", 6, None,
             ["Yig‘indi bilan ham aniqlanmagan — ikki variantning yig‘indisi bir xil: 1, 6, 6 va 2, 2, 9 (13).", "Eng kichigi bitta bo‘lgani 1, 6, 6 → kattasi 6."],
             tekshir="from collections import defaultdict as D\nd = D(list)\nfor a in range(1, 37):\n    for b in range(a, 37):\n        for c in range(b, 37):\n            if a * b * c == 36: d[a + b + c].append((a, b, c))\nprint(*[t[2] for v in d.values() if len(v) > 1 for t in v if t[0] < t[1]])"),
           q("h", "Ikki xil quti bor: 5 kg va 8 kg. Jami 12 quti, og‘irligi 75 kg. 8 kg li qutilar nechta?", 5, None, ["Hammasi 5 kg: 60 kg, ortiqcha 15.", "15 : 3 = 5 ta."], tekshir="print(*[k for k in range(13) if 8 * k + 5 * (12 - k) == 75])"),
           ])],
     [T("Optimal reja", "Bu masalalarda **eng kam vaqt** yoki **eng kam qadam** so‘raladi. Ikki qoida yetadi:\n\n- **parallel** bajariladigan ishlarning vaqti — eng uzunining vaqti;\n- **ketma-ket** ishlar vaqti qo‘shiladi."),
      T("Ko‘prik masalasi", "To‘rt kishi 1, 2, 5 va 10 daqiqada o‘tadi, fonar bitta, ko‘prik ikki kishilik. Eng tezi hammani bittadan olib o‘tishi — eng yaxshi yo‘l emas. Ikki eng sekini **birga** o‘tsa, 5 daqiqa «yashirinadi»."),
      TB("1, 2, 5, 10 uchun eng yaxshi reja", ["Qadam", "Kim", "Vaqt", "Jami"], [[1, "1 va 2 o‘tadi", 2, 2], [2, "1 qaytadi", 1, 3], [3, "5 va 10 o‘tadi", 10, 13], [4, "2 qaytadi", 2, 15], [5, "1 va 2 o‘tadi", 2, 17]]),
      T("Yosh masalalari", "**Ayirma o‘zgarmaydi.** Ota + bola = 38, ota + bobo = 81 bo‘lsa, birini ikkinchisidan ayiramiz: bobo − bola = 43. Demak bola 10 yoshda bo‘lganda bobo 53 yoshda. Otaning yoshini topish shart emas."),
      T("Boshlar va oyoqlar", "10 bosh, 28 oyoq. Hammasi tovuq bo‘lsa — 20 oyoq. Ortiqcha 8 oyoqni qo‘ylar beradi, har biri +2: 8 : 2 = **4 ta qo‘y**."),
      C("Attestatsiyada diqqat", "Ko‘prikda **ikkala usulni ham** hisoblang: 1, 4, 5, 6 uchun oddiy tashish (17) tezroq, 1, 2, 5, 10 uchun esa sekinlar birga o‘tgani (17) tezroq.")],
     manba="A", dolzarblik=0.02)

# ---------------- 5.1.07 ----------------
P = dict(til="pascal")
dars("5.1.07", "Pascal kodini o‘qish", 3, "Pascal dastur tuzilishi, write/read, :=, div va mod, if, for, while, repeat, massiv; kod natijasini aniqlash", ["kod", "jadval"],
     att(q("m", "Dasturda write amali necha marta bajariladi?", 5, None, ["I = 0, 1, 2, 3, 4 da write bajariladi.", "I = 4 da Exit — sikldan chiqiladi: 5 marta."],
           kod="for I := 0 to 6 do\nbegin\n  write('MLA');\n  if I = 4 then Exit;\nend;", tekshir="n = 0\nfor i in range(7):\n    n += 1\n    if i == 4: break\nprint(n)", **P), manba="Attestatsiya savoli"),
     [tip("Pascal dasturi natijasi", "hisob",
          ("Pythondan farqi", "O‘zlashtirish — :=, solishtirish — =. begin … end — blok. a div b — butun bo‘linma, a mod b — qoldiq, a / b — doim haqiqiy son. for i := 1 to 5 — 5 ham kiradi; downto — kamayish. "
           "while — shart rost bo‘lguncha ishlaydi; repeat … until shart — shart rost bo‘lganda to‘xtaydi (kamida 1 marta bajariladi). begin yozilmasa, siklga faqat bitta amal kiradi."),
          ("for i := 1 to 5 do sikli necha marta takrorlanadi?", ["5", "4", "6", "1"], "Pascalda oxirgi chegara ham kiradi."),
          ["begin–end chegarasini toping: siklda nechta amal bor.", "Qiymatlar jadvalini tuzing.", "for da oxirgi qiymat kirishini, repeat da shart teskari ekanini unutmang."],
          [q("e", "Dastur natijasini yozing.", 5, None, ["17 div 5 = 3, 17 mod 5 = 2.", "3 + 2 = 5."], kod="var a: integer;\nbegin\n  a := 17;\n  writeln(a div 5 + a mod 5);\nend.", tekshir="print(17 // 5 + 17 % 5)", **P),
           q("e", "Dastur natijasini yozing.", 15, None, ["i = 1, 2, 3, 4, 5.", "Yig‘indi 15."], kod="var i, s: integer;\nbegin\n  s := 0;\n  for i := 1 to 5 do\n    s := s + i;\n  writeln(s);\nend.", tekshir="print(sum(range(1, 6)))", **P),
           q("m", "Dastur natijasini yozing.", 24, None, ["i = 4, 3, 2, 1.", "p = 4 · 3 · 2 · 1 = 24."], kod="var i, p: integer;\nbegin\n  p := 1;\n  for i := 4 downto 1 do\n    p := p * i;\n  writeln(p);\nend.", tekshir="print(4 * 3 * 2)", **P),
           q("m", "Dastur natijasini yozing.", 11, None, ["repeat x = 2, 5, 8, 11 bo‘lguncha davom etadi.", "11 > 10 — rost, to‘xtaydi."], kod="var x: integer;\nbegin\n  x := 2;\n  repeat\n    x := x + 3;\n  until x > 10;\n  writeln(x);\nend.", tekshir="x = 2\nwhile True:\n    x += 3\n    if x > 10: break\nprint(x)", **P),
           q("m", "Dastur natijasini yozing.", 14, None, ["while: 254 → raqamlar 4, 5, 2.", "s = 11; keyin s + 3 = 14."], kod="var n, s: integer;\nbegin\n  n := 254; s := 0;\n  while n > 0 do\n  begin\n    s := s + n mod 10;\n    n := n div 10;\n  end;\n  writeln(s + 3);\nend.", tekshir="print(2 + 5 + 4 + 3)", **P),
           q("h", "Dastur natijasini yozing.", 7, None, ["begin yo‘q: siklga faqat s := s + 2 kiradi (3 marta) → s = 6.", "s := s + 1 sikldan keyin bir marta → 7."], kod="var i, s: integer;\nbegin\n  s := 0;\n  for i := 1 to 3 do\n    s := s + 2;\n    s := s + 1;\n  writeln(s);\nend.", tekshir="s = 0\nfor i in range(3): s += 2\ns += 1\nprint(s)", **P),
           q("h", "Dastur natijasini yozing.", 9, None, ["Massiv: 1, 4, 9, 16, 25. 3 ga bo‘linadigani faqat 9.", "s = 9."], kod="var a: array[1..5] of integer;\n    i, s: integer;\nbegin\n  s := 0;\n  for i := 1 to 5 do\n  begin\n    a[i] := i * i;\n    if a[i] mod 3 = 0 then s := s + a[i];\n  end;\n  writeln(s);\nend.", tekshir="print(sum(i * i for i in range(1, 6) if i * i % 3 == 0))", **P),
           ]),
      tip("Pascal yozilishi va dastur vazifasi", "bilim",
          ("Asosiy yozuvlar", "write — chiqarish, writeln — chiqarib yangi qatorga o‘tish; read, readln — kiritish. Funksiyalar: sqr(x) = x², sqrt(x) = √x, abs(x), trunc(x) — butun qismi, round(x) — yaxlitlash. "
           "Daraja amali (^, **) yo‘q: x³ — x*x*x yoki exp(3*ln(x)). Solishtirish: =, <>, <, <=. Mantiqiy: and, or, not. Matn bitta tirnoqda: 'salom'. Dastur end. bilan (nuqta) tugaydi; else dan oldin ; qo‘yilmaydi."),
          ("Pascalda «teng emas» qanday yoziladi?", ["<>", "!=", "=!", "><"], "!= — Python, C++ va JavaScript yozuvi."),
          ["Daraja, != yoki ** ko‘rinsa — bu Pascal emas.", "sqr va sqrt ni farqlang: kvadrat va ildiz.", "Dastur vazifasini kichik misolda bajarib ko‘ring."],
          [q("e", "Pascal tilida ma’lumotni ekranga chiqarish uchun qaysi operator ishlatiladi?", "write", ["print", "cout", "input"], "print — Python, cout — C++."),
           q("e", "Pascalda o‘zgaruvchiga qiymat berish qanday yoziladi?", "x := 5", ["x == 5", "let x = 5", "5 -> x"], ":= — o‘zlashtirish, = — solishtirish."),
           q("m", "Pascalda x² ni hisoblaydigan funksiya qaysi?", "sqr(x)", ["sqrt(x)", "abs(x)", "pow2(x)"], "sqr — square, sqrt — square root."),
           q("m", "Pascalda qaysi ifoda to‘g‘ri yozilgan?", "sqr(p) + 3 * x", ["(a + p*b) / c^2", "cos(x^2) - d", "a % b + sin(w)"], "^ va % amallari Pascalda bu ma’noda ishlatilmaydi."),
           mos("m", "Pascal yozuvini Python yozuvi bilan moslashtiring.", [("a div b", "a // b"), ("a mod b", "a % b"), ("a <> b", "a != b"), ("a := b", "a = b")], "div — butun bo‘linma, mod — qoldiq, <> — teng emas, := — o‘zlashtirish."),
           q("h", "Dasturning ushbu qismi qanday ish bajaradi?", "M ning 3 ga karrali elementlaridan L massiv tuzadi", ["M massivning hamma elementini 3 ga bo‘ladi", "M da 3 ga teng elementlarni sanaydi", "M massivni o‘sish tartibida saralaydi"],
             ["b butun bo‘lsa (int(b) = b), M[k] 3 ga qoldiqsiz bo‘linadi.", "Shunday elementning o‘zi L ga yoziladi."], kod="i := 1;\nfor k := 1 to n do\nbegin\n  b := M[k] / 3;\n  if int(b) = b then\n  begin\n    L[i] := M[k];\n    i := i + 1;\n  end;\nend;", **P),
           kop("h", "Pascal haqida qaysi tasdiqlar to‘g‘ri?", ["repeat sikli kamida bir marta bajariladi", "for siklida oxirgi qiymat ham kiradi", "7 / 2 natijasi haqiqiy son"], ["while sikli kamida bir marta bajariladi", "else dan oldin nuqta-vergul qo‘yiladi"],
               "while sharti boshida tekshiriladi — bir marta ham bajarilmasligi mumkin; else dan oldin ; xato."),
           ])],
     [T("Nega Pascal", "Attestatsiyada asosiy til — Python, lekin ayrim savollarda **Pascal** kodi beriladi. Yozishni emas, **o‘qishni** bilish yetarli: tuzilishi Pythonnikiga o‘xshash, farqi — belgilarda."),
      KOD("Pascal dasturi tuzilishi", "program Misol;\nvar i, s: integer;      { o‘zgaruvchilar }\nbegin\n  s := 0;\n  for i := 1 to 5 do    { 5 ham kiradi }\n    s := s + i;\n  writeln(s);           { 15 }\nend.", lang="pascal"),
      TB("Pascal va Python", ["Vazifa", "Pascal", "Python"], [["o‘zlashtirish", "x := 5", "x = 5"], ["tenglik", "x = 5", "x == 5"], ["teng emas", "<>", "!="], ["butun bo‘linma", "a div b", "a // b"], ["qoldiq", "a mod b", "a % b"],
                                                               ["kvadrat, ildiz", "sqr(x), sqrt(x)", "x * x, math.sqrt(x)"], ["chiqarish", "writeln(x)", "print(x)"], ["blok", "begin … end", "chekinish"], ["takrorlash", "for i := 1 to n do", "for i in range(1, n + 1)"]]),
      T("Sikllar", "- **for i := a to b do** — a dan b gacha (b ham kiradi), **downto** — kamayish;\n- **while shart do** — shart boshida tekshiriladi, bajarilmasligi ham mumkin;\n- **repeat … until shart** — kamida bir marta bajariladi, shart **rost bo‘lganda to‘xtaydi**."),
      C("Attestatsiyada diqqat", "**begin–end** bo‘lmasa, siklga faqat **birinchi** amal kiradi — qatorning chekinishi hech narsani anglatmaydi. Yana bir tuzoq: 7 / 2 = 3.5, 7 div 2 = 3.")],
     manba="A", dolzarblik=0.02)

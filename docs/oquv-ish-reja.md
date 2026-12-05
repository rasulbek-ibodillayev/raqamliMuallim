# O'qituvchini tayyorlash ish rejasi (informatika)

Sana: 2026-12-03. Asos: Informatika va AT spetsifikatsiyasi-2025 (`ai_service/spetsifikatsiya/2025.json`), attestatsiyada
tushgan savollar (bazada 2022–2026-10; 2024+ sessiyalarda mavzuga bog'langan fan savollari — 188 ta, 2026 kuz rasmlaridan oldin), FIPI EGE-2027 va OGE topshiriq turlari
([oge-ege-manba-tahlili.md](oge-ege-manba-tahlili.md)), qamrov ([qamrov-hisoboti.md](qamrov-hisoboti.md)).
Doira: faqat informatika (pedagogika va metodika — yo'q).

## 1. Maqsad va tartib

Reja ikki maqsadga, shu tartibda xizmat qiladi:

1. **Attestatsiya (birinchi o'rin).** O'qituvchi spetsifikatsiyadagi 12 bo'limning har biridan testda keladigan savolni
   yecha oladi — nafaqat oldin tushgan savolni, balki shu mavzudagi *yangi* savolni ham. Shuning uchun reja savollarni
   yodlashga emas, **topshiriq turini yechish usuliga** qurilgan.
2. **Universal o'qituvchi (ikkinchi o'rin).** Maktab informatikasining xalqaro darajasi (EGE/OGE bazaviy va yuqori
   daraja): o'qituvchi o'quvchini olimpiada va xalqaro imtihon turidagi masalaga tayyorlay oladi. Bu qism attestatsiya
   tayyorgarligini to'sib qo'ymaydi — ixtiyoriy «chuqurlashtirish» bosqichi.

Manbalar ierarxiyasi — qaror shunday qabul qilinadi:

| Daraja | Manba | Nima beradi | Qoidasi |
|---|---|---|---|
| 1 | Spetsifikatsiya-2025 | *Nima* o'qitiladi: bo'lim, mavzu, daraja (bilish / qo'llash), testdagi savollar soni | Spetsifikatsiyada yo'q mavzu attestatsiya qismiga kirmaydi |
| 2 | Attestatsiyada tushgan savollar | *Qanday* so'raladi: savol shakli, qiyinligi, yangi trendlar | Yangi sessiya kelsa — tahlil va reja yangilanadi (6-bo'lim) |
| 3 | EGE/OGE (FIPI rasmiy) | Mavzuni *qanchalik chuqur* bilish kerak; kelajakda tushishi mumkin bo'lgan turlar | Faqat topshiriq turi; matn, son va rasm olinmaydi |

## 2. 2026 kuz sessiyasidan xulosalar (14 rasm, `attestatsiya 2026 kuz`)

Bazaga qo'shildi (`Attestatsiya 2026 kuz (rasmlar).pdf`, sessiya 2026-10, kalitsiz — 13e yechish va ekspertizadan o'tadi).

| № | Mavzu | Savol shakli | Nimasi yangi |
|---|---|---|---|
| 1 | 1.2.2 | Teskari masala: alifbo (32 belgi) va hajmdan belgilar soni | Ikki qadamli hisob (i = log₂N, keyin bo'lish) |
| 2 | 9.1.1 | Uchta mulohaza: rost / yolg'on | Ta'riflar almashtirilgan (LAN↔WAN) — tushunchani farqlash |
| 3 | 1.2.2 | Rasm hajmi (256×128, 16 rang) | Klassik EGE 7 |
| 4 | 2.2.2 | Moslashtirish: Windows 11 qidiruv sintaksisi (`*.pdf`, `test*`, `date:`, `name:`) | Zamonaviy OT versiyasi, qidiruv operatorlari |
| 5 | 2.1 | 6 ta tavsifdan sistemali blok ichidagilarni tanlash | «Qaysilari» — bir nechta tushunchani tekshiradi |
| 6 | 6.2.1 | 4 ta formula, qaysi biri 9 ga teng | Rus tilidagi funksiya nomlari (СТЕПЕНЬ, СЧЁТЕСЛИ, МАКС), manfiy sonlar |
| 7 | 4.2.3 | LOGO: shakldan buyruqni topish | Ichma-ich REPEAT, qavslar o'rni |
| 8 | 4.2.2 | Blok-sxemada «?» shartini topish | Teskari masala: vazifadan shartga |
| 9 | 1.2.2 | Rang tashkil etuvchilari bitlari | Rasm hajmi + RGB taqsimoti (EGE 7 murakkablashgan) |
| 10 | 10.2 | HTML + CSS: matn rangi | Qo'shni selektor (`span+h1+p`), tanlov ustuvorligi |
| 12 | 5.2 | Scratch: o'z bloki (`define Shape n`) bilan shakl | Parametrli blok, ichma-ich sikl |
| 13 | 12.x | Maktab vaziyati → CMS/SMM/LMS/MOOC moslashtirish | Hayotiy vaziyat, bo'limni bir savolda tekshirish |
| 14 | 5.3.2 | JavaScript `while` + `if/else` natijasi | Kuzatish jadvali (trace) talab qiladi |
| 15 | 5.3.1 | Python `if / elif` natijasi | Ikkita alohida `if` zanjiri — tuzoq |

**Trend (2024 → 2026-10).** Fan savollarida (1) *hisoblanadigan* topshiriqlar ulushi o'smoqda (hajm, kod natijasi,
formula), (2) bitta savol bir nechta tushunchani tekshiradi (moslashtirish, «qaysilari», rost/yolg'on), (3) teskari
masalalar paydo bo'ldi (natijadan shart/buyruqni topish), (4) dasturlar zamonaviy (Windows 11, rus lokalidagi Excel),
(5) vaziyat maktab hayotidan olinadi. Demak, tayyorgarlik — har mavzuda *to'g'ri masala + teskari masala + tuzoq*.

## 3. Ustuvorlik: testda kutilgan savollar

Bo'lim testdagi savollar soni (spetsifikatsiya) bo'lim ichida 2024+ attestatsiya ulushiga qarab barglarga taqsimlandi
(silliqlash bilan: uchramagan mavzu ham 0 bo'lmaydi). Bu son saytda kichik mavzu **vazni** (`subtopics.weight`,
13g) va 35 savollik sinov testi taqsimoti uchun ishlatiladi.

> Hal qilindi (2026-12-04): PDF jadvalida X bo'limga «4» yozilgan, lekin topshiriq qatorlari 3 ta; qatorlar jami 35.
> X = 3. Saytda bo'lim kvotasi `sections.quota`, darsga bo'linishi — dolzarblik bo'yicha (13g). Quyidagi jadval
> 36 bilan hisoblangan, nisbatlari o'zgarmaydi.

| Ustuvorlik | Barglar (kutilgan savol) |
|---|---|
| **A — har testda 1–3 savol** | 7.1 SQL (3.0), 10.1 HTML (2.8), 1.2.1 sanoq (2.6), 6.2.1 Excel formulalar (2.3), 5.3.1 Python (2.2), 3.1.2 rostlik jadvali (1.8), 3.1.1 mantiqiy ifoda (1.7), 5.2 Scratch (1.7), 4.2.2 blok-sxema (1.4) |
| **B — deyarli har testda 1** | 1.2.2 hajm (1.2), 10.2 CSS (1.2), 6.1 Word (1.1), 2.2.2 fayl maskalari (1.0), 4.2.3 ijrochilar (1.0), 5.3.2 JavaScript (0.9), 1.2.3 kodlash (0.8), 6.2.2 diagramma (0.8), 6.3 PowerPoint (0.8), 9.1.2 IP (0.8), 11.1 xavfsizlik (0.7) |
| **C — ba'zi testlarda** | 2.1, 8.2 (0.6); 9.2.1, 3.1.3 (0.5); 2.2.1, 9.2.2, 12.1 (0.4); 1.1, 4.1.2, 9.1.1, 11.2, 12.2 (0.3); 4.2.1, 5.1, 8.1, 8.3, 12.4 (0.2); 4.1.1, 12.3, 12.5 (0.1) |

A va B — umumiy vaqtning ~75%. C — qisqa dars, lekin tashlab ketilmaydi (bo'lim savoli shulardan kelishi mumkin).

## 4. Rejaning tuzilishi: 4 bosqich, 40 barg

O'qish tartibi spetsifikatsiya tartibi emas, **bog'liqlik** tartibi (oldingisi keyingisiga asos). Sayt rejasi
(`plan.py`) ham shu tartibda tuziladi (`topic_prerequisites`).

| Bosqich | Barglar | Kutilgan savol | Vaqt (taxm.) |
|---|---|---|---|
| I. Hisob yadrosi | 1.1, 1.2.1, 1.2.2, 1.2.3, 3.1.1, 3.1.2, 3.1.3 | ~9 | 14 soat |
| II. Algoritm va dasturlash | 4.1.1, 4.1.2, 4.2.1, 4.2.2, 4.2.3, 5.1, 5.2, 5.3.1, 5.3.2 | ~8 | 18 soat |
| III. Amaliy dasturlar va ma'lumotlar | 2.1, 2.2.1, 2.2.2, 6.1, 6.2.1, 6.2.2, 6.3, 7.1, 8.1, 8.2, 8.3 | ~11 | 16 soat |
| IV. Tarmoq, veb, raqamli muhit | 9.1.1, 9.1.2, 9.2.1, 9.2.2, 10.1, 10.2, 11.1, 11.2, 12.1–12.5 | ~8 | 12 soat |
| V. Chuqurlashtirish (ixtiyoriy, universal) | EGE/OGE turlari (5-bo'limdagi «U» qatorlari) | — | 20 soat |

Har bosqich oxirida oraliq sinov (bosqich barglaridan, attestatsiya shaklida). I–IV tugagach — yakuniy diagnostika
(35 savol, 3-bo'lim taqsimoti bilan).

## 5. Barglar bo'yicha reja

Belgilar: **M** — attestatsiya minimumi (shu daraja bilan test savoli yechiladi); **T** — attestatsiyada uchragan savol
shakllari (shulardan tashqari yangi shaklga ham tayyorlaydi); **U** — universal chuqurlashtirish (EGE/OGE);
**Q** — tizimdagi qo'llab-quvvatlash (generator, AI savol, namuna).

### I. Hisob yadrosi

**1.1 Informatika va axborot olami** (C, 0.3)
- M: axborot turlari va xossalari, axborot jarayonlari, raqamli texnologiyalar atamalari.
- T: ta'rifni tanlash, mulohaza rost/yolg'on.
- U: axborot miqdori (Xartli formulasi) — 1.2.2 ga ko'prik.

**1.2.1 Sanoq sistemalari: o'tkazish va arifmetika** (A, 2.6)
- M: 2, 8, 10, 16 sistemalari orasida o'tkazish (triada/tetrada usuli), qo'shish va ayirish, taqqoslash, oraliqdagi
  sonlar soni, so'z masalasi (turli sistemadagi sonlar yig'indisi).
- T: «yig'indisi eng kichik ikki son», «nechta son oraliqda», so'z masalasi (olma, qatnashchilar).
- U: EGE 14 (ifoda qiymatining yozuvidagi raqamlar soni, noma'lum asos), OGE 10.
- Q: generator — o'tkazish, taqqoslash, arifmetika; teskari masala (asosni topish) qo'shiladi.

**1.2.2 Axborot hajmi: matn, rasm, tovush, video** (B, 1.2)
- M: i = ⌈log₂N⌉, matn hajmi, rasm (piksel × rang chuqurligi), tovush (chastota × chuqurlik × kanal × vaqt), birliklar
  (KB = 1024 bayt).
- T: rasm hajmi; *teskari* — hajmdan belgilar soni; RGB tashkil etuvchilar bitlari (2026-10).
- U: EGE 7 (rasm/tovush, siqish koeffitsiyenti, uzatish vaqti), EGE 11 (parol/ID hajmi).
- Q: generator — 3 tur; yangi: «tashkil etuvchilar bitlari», «hajmdan belgilar soni».

**1.2.3 Kodlash va kombinatorika** (B, 0.8)
- M: Fano sharti, prefiks kod, dekodlash, minimal bit soni, N harfdan k uzunlikdagi so'zlar soni.
- T: kodlar soni («+ va − dan 2…6 xonali»), Fano.
- U: EGE 4 (eng qisqa kod uzunligi), EGE 8 (shartli so'zlar soni).

**3.1.1 Mantiqiy amallar va ifoda qiymati** (A, 1.7) · **3.1.2 Rostlik jadvali** (A, 1.8) · **3.1.3 Mantiqiy sxemalar** (C, 0.5)
- M: ∧ ∨ ¬ → ↔ ⊕ va bajarilish tartibi, ifoda qiymati, rostlik jadvali tuzish, teng kuchli ifodalar (De Morgan),
  ventillardan ifoda.
- T: «A=YOLG'ON, B=ROST — qaysi ifodalar bir xil qiymatli», jadval bo'lagidan ifodani topish, sxema natijasi.
- U: EGE 2 (jadval bo'lagi va o'zgaruvchilarni moslash), EGE 15 (A parametr, sonlar o'qi oraliqlari), OGE 3.
- Q: generator — rostlik jadvali, ifoda qiymati; sxema — 2-navbat (rasm).

### II. Algoritm va dasturlash

**4.1.1 Modellar va masala yechish bosqichlari** (C, 0.1) · **4.1.2 Graflar va jadvallar** (C, 0.3)
- M: model turlari, masala yechish bosqichlari; vaznli jadval ↔ graf, eng qisqa yo'l.
- U: EGE 1 (graf va jadvalni moslash), OGE 4 va 9 (yo'llar soni), EGE 23, EGE 19–21 (o'yin strategiyasi).
- Q: ⚠ kalitli savol kam (13) — generator (jadval/graf, yo'llar soni) 2-navbatda.

**4.2.1 Algoritm tushunchasi va xossalari** (C, 0.2) · **4.2.2 Blok-sxemalar** (A, 1.4) · **4.2.3 Ijrochilar** (B, 1.0)
- M: algoritm xossalari va turlari; blok-sxema elementlari, chiziqli/tarmoqlanuvchi/takrorlanuvchi; Robot, Toshbaqa
  (LOGO: FD, RT/LT, REPEAT, ichma-ich REPEAT).
- T: blok-sxema natijasi; *teskari* — «?» o'rniga shart (2026-10); LOGO shakldan buyruq; Toshbaqa perimetri.
- U: EGE 5 (sonni o'zgartiruvchi algoritm), EGE 6 (Toshbaqa, nuqtalar soni), EGE 12 (Muharrir/Robot), OGE 5, 15.
- Q: generator — blok-sxema va LOGO 2-navbat (chizma); hozirgi saytda LOGO chizish bor (7d).

**5.1 Dasturlash asoslari** (C, 0.2)
- M: dasturlash tillari turlari, kompilyator/interpretator, o'zgaruvchi, ma'lumot turlari.

**5.2 Scratch dasturlash muhiti** (A, 1.7)
- M: bloklar turlari, hodisalar, sikl va shart, qalam (pen), o'z bloki (`define`) parametr bilan.
- T: bloklar natijasi (son), qalam shakli; parametrli blok bilan shakl (2026-10).
- Q: saytda Scratch bloklari ko'rinishi bor (7d); savol shabloni — 4 tur.

**5.3.1 Python** (A, 2.2) · **5.3.2 JavaScript** (B, 0.9)
- M: `if/elif/else` (ketma-ket `if` va `elif` farqi), `for`/`range`, `while`, ro'yxat va satr, funksiya, rekursiya;
  JS: `let`, `while`, `%`, `===`, `console.log`.
- T: «dastur natijasi» — kuzatish jadvali bilan (2026-10: JS 6 iteratsiya, Python ikki `if` zanjiri).
- U: OGE 6 (nechta YES), EGE 16 (rekursiv funksiya), EGE 17 (ketma-ketlik shartlari).
- Q: generator — Python natijasi bor; JS natijasi qo'shiladi (⚠ JS kalitli savol 12 ta). Javob haqiqiy bajarishdan.

### III. Amaliy dasturlar va ma'lumotlar

**2.1 Kompyuterning texnik ta'minoti** (C, 0.6) · **2.2.1 Dasturiy ta'minot va OT** (C, 0.4) · **2.2.2 Fayl yo'li va maskalar** (B, 1.0)
- M: sistemali blok tarkibi va tashqi qurilmalar, xotira turlari; DT sinflari, OT; to'liq va nisbiy yo'l, `*` va `?`,
  Windows qidiruv operatorlari (`*.ext`, `name:`, `date:`, `kind:`).
- T: «qaysi tavsiflar sistemali blok ichida» (2026-10), maska bo'yicha fayllar, qidiruv yozuvlarini moslashtirish.
- U: OGE 11–12 (fayllarda qidirish), EGE 22 (parallel jarayonlar vaqti).

**6.1 Word** (B, 1.1) · **6.2.1 Excel: formulalar, funksiyalar, havolalar** (A, 2.3) · **6.2.2 Diagrammalar** (B, 0.8) · **6.3 PowerPoint** (B, 0.8)
- M: Word formatlash va tugmalar; Excel nisbiy/mutlaq/aralash havola, ko'chirishda o'zgarish, funksiyalar —
  **o'zbek/ingliz va rus nomlari bilan** (СУММ, СРЗНАЧ, МИН, МАКС, СЧЁТ, СЧЁТЕСЛИ, ЕСЛИ, СТЕПЕНЬ, ABS, ОКРУГЛ),
  manfiy sonlar bilan hisob; diagramma ↔ jadval; PowerPoint o'tishlar, animatsiya, namuna slayd.
- T: formula qiymati (4 formuladan tanlash), ko'chirilgan formula, diagrammani jadvalga moslash, tugma vazifasi.
- U: EGE 9 (jadvalda sonlarni qayta ishlash), OGE 14.
- Q: Excel oynasi va generator bor; rus nomli funksiyalar varianti qo'shiladi.

**7.1 Ma'lumotlar bazasi va SQL** (A, 3.0 — eng yuqori vazn)
- M: jadval, yozuv, maydon, kalit (birlamchi/tashqi), bog'lanish turlari; SQL: SELECT, WHERE, ORDER BY, COUNT/SUM,
  JOIN natijasi.
- U: EGE 3 (bog'langan jadvallarda qidirish).
- Q: ⚠ vazn yuqori, attestatsiyada uchragan shakl kam — generator «SELECT natijasi» birinchi navbatga.

**8.1 Grafika asoslari** (C) · **8.2 Paint** (C, 0.6) · **8.3 Photoshop** (C)
- M: rastr va vektor, rang modellari, formatlar; Paint/Paint.NET asboblari; Photoshop qatlam, tanlash.
- T: asbob vazifasi (tugma rasmi), format tanlash.

### IV. Tarmoq, veb, raqamli muhit

**9.1.1 Tarmoqlar** (C, 0.3) · **9.1.2 IP va niqob** (B, 0.8) · **9.2.1 Internet xizmatlari va qidiruv** (C, 0.5) · **9.2.2 Internet xavflari va huquq** (C, 0.4)
- M: LAN/MAN/WAN, topologiyalar, qurilmalar; IP, niqob, tarmoq manzili, qurilmalar soni; URL tuzilishi, qidiruv
  so'rovlari (AND/OR); fishing, farming, vishing, smishing; litsenziyalar.
- T: rost/yolg'on mulohazalar (2026-10), tarmoq manzili, firibgarlik turini aniqlash.
- U: EGE 13 (niqob, manzillar soni), OGE 7 (URL bo'laklardan), OGE 8 (Eyler doiralari).
- Q: generator — IP/niqob, qidiruv so'rovi bor.

**10.1 HTML** (A, 2.8) · **10.2 CSS** (B, 1.2)
- M: teglar va atributlar, jadval, ro'yxat, havola, forma; CSS selektorlari (sinf, avlod, `+`, `>`), ustuvorlik,
  `color`, `font`, `margin/padding`, box model.
- T: kod → ekranda ko'rinish; qo'shni selektor bilan rang (2026-10).
- Q: saytda HTML/CSS natija oynasi bor (7d); ⚠ CSS kalitli savol 8 ta — AI savol tuzish shu yerda kerak.

**11.1 Axborot xavfsizligi va shifrlash** (B, 0.7) · **11.2 Elektron hukumat** (C, 0.3)
- M: tahdid turlari, antivirus, parol siyosati, simmetrik/asimmetrik shifr, ERI; davlat xizmatlari portallari.

**12.1–12.5 SMM, CMS, LMS, MOOC, Web-freelance** (C, jami 1.0)
- M: har tizimning vazifasi va misollari (WordPress, Moodle, Coursera, Upwork…), farqlari.
- T: maktab vaziyatidan to'rt ehtiyojni moslashtirish (2026-10) — bitta savol butun bo'limni tekshiradi.

## 6. Reja qanday yangilanadi (kelajakdagi savollar uchun)

1. Yangi sessiya savollari `manbalar/attestatsiya_savollari/` ga tushadi → `python -m ai_service indeks` (OCR, mavzu)
   → `yechish` (13e: ikki model, ekspert) → bankka va AI uchun namuna sifatida.
2. Har sessiyadan keyin 2-bo'lim jadvali va 3-bo'lim vaznlari qayta hisoblanadi (`mavzu --qamrov`).
3. Yangi savol *shakli* paydo bo'lsa (masalan teskari masala), u shu bargning **T** qatoriga va AI savol tuzish
   (13f) shakllar katalogiga qo'shiladi — o'qituvchi yangi shaklni ham mashq qiladi.
4. Spetsifikatsiya yangi versiyasi kelsa — `spetsifikatsiya <pdf> <versiya>` → katalog → `flask katalog-yuklash`.

## 7. Saytdagi amalga oshirish

| Reja elementi | Tizimda | Bosqich |
|---|---|---|
| 40 barg, 4 bosqich, bog'liqlik tartibi | `subtopics.code`, `topic_prerequisites`, `plan.py` | ✅ mavzular; tartib — 13g |
| Kutilgan savol vazni | `subtopics.weight` ← 3-bo'lim; 35 savollik test taqsimoti | 13g |
| **M** — nazariya | konspekt (40 ta yozilgan, ekspert tasdig'i bilan ko'rsatiladi) + dars bloklari | 13e |
| **T** — haqiqiy savollar | eski savollar ekspertizadan → bank (dolzarblik vazni bilan, 2026-10 eng yuqori) | 13e, 13g |
| Yangi savol (yodlash emas) | generator (15 + 2-navbat), AI savol (usul + few-shot: 2026 kuz namunalari) | 13c, 13f |
| Yechish usuli | ekspert tasdiqlagan usullar bazasi (RAG ustuvor manbasi) | 13e |
| **U** — universal | «Chuqurlashtirish» bloki: EGE/OGE turlari generatorda, attestatsiya foiziga kirmaydi | 13f dan keyin |
| Bosqich oraliq sinovlari | mavjud oraliq sinov, bosqich barglaridan | 13g |

## 8. Dars darajasidagi o'qitish (2026-12-03)

Har bosh mavzu kichik darslarga bo'linadi va soddadan murakkabga o'qitiladi. To'liq ro'yxat:
[darslar-katalogi.md](darslar-katalogi.md) (manba — `ai_service/spetsifikatsiya/darslar-2025.json`):
**40 bosh mavzu, 294 dars** (① tushuncha 101, ② qo'llash 103, ③ murakkab 71, ④ chuqurlashtirish 19; 2026-12-03 kech: +8 dars attestatsiya bo'shliqlaridan).
Katta barglar bir nechta bosh mavzuga bo'lindi (1.2.1 → 1.2.1a/b, Python → 5.3.1a–d), 12-bo'limning kichik
barglari bitta bosh mavzuga (12.0) birlashtirildi. Har darsda: kod (`1.2.1a.03`), daraja, mazmun, tushuntirish
usullari, attestatsiya/EGE belgisi, spetsifikatsiya bargi.

**Saytda:** bo'lim → bosh mavzu (`topics`, 40) → dars (`subtopics`, 294). Mavzu progressi, dars testi va mavzu
testi mavjud mexanizm bilan ishlaydi; savollar va generatorlar darsga bog'lanadi.

### 8.1. Har dars tuzilishi (10–15 daqiqa)

| № | Qism | Blok turi (mavjud) | Izoh |
|---|---|---|---|
| 1 | Maqsad va kirish savoli | `callout` | Nima o'rganiladi; oldingi darsni eslatuvchi bitta savol |
| 2 | Asosiy tushuntirish | `text`, `formula` | Qisqa abzaslar, bitta yangi tushuncha |
| 3 | Ko'rgazma | `table`, `mermaid`, `image`, `video` | Usullar katalogdagi `usullar` bo'yicha: jadval, sxema, rasm |
| 4 | Ishlangan misollar | `example` | Kamida 2 ta: oddiy va attestatsiya shaklida, qadam-baqadam |
| 5 | Interaktiv mashq | `quiz`, simulyator | ② darajadan boshlab: o'zi bajarib ko'radi, darhol tekshiriladi |
| 6 | Tipik xatolar va tuzoqlar | `callout` | Masalan KB = 1000, `elif` va ketma-ket `if`, ±1 chegarasi |
| 7 | Xulosa | `text` | 3 band; o'qituvchi rejimida ovoz bilan |
| 8 | Dars testi | test | 3–5 savol: generator va bank; kamida bittasi teskari masala yoki tuzoq |

«Tushunmadim» — mavjud 3 xil qayta tushuntirish (o'xshatish → qadam-baqadam → savol-javob).

### 8.2. O'zlashtirishni tekshirish

- **Dars testi.** ≥ 70% — keyingi dars ochiladi; 70–89% — o'tadi, takrorlash tavsiya etiladi; < 70% — dars
  boshqa usulda qayta tushuntiriladi va testni yangi savollar bilan qayta topshiradi (savol takrorlanmaydi —
  generator va bank).
- **Mavzu testi.** Bosh mavzu oxirida: har darsdan 1–2 savol, ③ daraja ustun.
- **Oraliq sinov** — har bosqich oxirida; **yakuniy diagnostika** — 35 savol (3-bo'lim taqsimoti).
- **Boshlang'ich diagnostika** — har mavzudan bosqichda bitta savol (oson → o'rta → qiyin, xato — mavzu to'xtaydi);
  uchala bosqich to'g'ri — mavzu rejadan chiqadi, aks holda to'g'ri javob berilgan darslar chiqadi (testlarda qoladi).
- **Takrorlash.** O'tilgan dars savoli 1, 3 va 7 kundan keyin kunlik testga qo'shiladi (`review_schedule`).
- **④ daraja** — «Chuqurlashtirish»: ixtiyoriy, attestatsiya tayyorligi foiziga kirmaydi.

### 8.3. Mazmunni tayyorlash

1. Katalog bazaga: `topics` = bosh mavzu, `subtopics` = dars (kod bilan); mavjud savollar va generatorlar mos
   darsga ko'chadi.
2. Eski savollar darsga bog'lanadi (AI xizmati, dars mazmuni bo'yicha) — dars testi uchun bank.
3. AI dars qoralamasini 8.1 shabloni bo'yicha yozadi: darslik parchalari (RAG), mavzu konspekti, attestatsiya
   namunalari; tunda, limitga sig'adigan tezlikda (~294 so'rov).
4. Ekspert «Mavzular va darslar» muharririda ko'rib tasdiqlaydi — faqat tasdiqlangan dars saytda chiqadi.
5. Shablon generatorlari darslarga bog'lanadi; yetishmagan turlar — 13f.

### 8.4. Qo'shimcha takliflar

1. **Kirish testi (tezkor o'tish).** Bosh mavzu boshida 5–8 savol: ≥ 90% bo'lsa darslar o'zlashtirilgan deb
   belgilanadi — biladigan o'qituvchi vaqt yo'qotmaydi.
2. **Interaktiv simulyatorlar** (ustuvorlik bilan): sanoq sistemasi o'tkazgichi (bosqichlari ko'rinadi), rostlik
   jadvali quruvchi, Python/JS kuzatish (trace) jadvali, IP va niqob hisoblagichi, Eyler doiralari, SQL mini-jadval.
   Bor: LOGO toshbaqasi, Excel oynasi, HTML/CSS oynasi, Scratch bloklari.
3. **«Yechish usullari» kartasi** — har bosh mavzuga bir sahifa: formulalar, algoritmlar, tuzoqlar (test oldidan
   takrorlash uchun).
4. **Xatolar analitikasi dars darajasida** — qaysi darsga qaytish kerakligi aniq ko'rinadi.
5. **Dars kodi savolga** — har yangi attestatsiya savoli darsga bog'lanadi; savol ko'p tushayotgan dars
   rejada yuqoriroq vaznga ega bo'ladi (13g).

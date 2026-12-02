# OGE/EGE topshiriq turlari — attestatsiya mavzulari va shablonlar uchun manba

Sana: 2026-12-01. Maqsad: spetsifikatsiya-2025 mavzularini aniqlashtirish, qo'shimcha kichik mavzular va
13c shablon generatori uchun topshiriq turlarini tanlash.

## 1. Manbalar va qoida

| Manba | Holati |
|---|---|
| FIPI, EGE informatika 2027: demo, kodifikator, spetsifikatsiya (`doc.fipi.ru/ege/demoversii-specifikacii-kodifikatory/2027/inf_11_2027.zip`) | O'qildi, «Обобщённый план» jadvali quyida |
| FIPI, OGE informatika 2027 (`.../oge/.../2027/inf_9_2027.zip`) | Yuklab bo'lmadi (server javob bermadi). OGE ro'yxati 2020–2026 tuzilishidan, 2027 fayli bilan **tekshirilmagan** |
| Bazadagi haqiqiy attestatsiya savollari: 2024-04, 2024-05, 2026-04, 2026-10 | 155 ta savol qo'lda tasniflandi |

**Qoida.** OGE/EGE faqat **topshiriq turi va mavzu namunasi**. Ularning matni, sonlari va rasmlari bazaga
olinmaydi. «Решу ЕГЭ» (sdamgia) va shunga o'xshash saytlar ishlatilmaydi. Namuna kerak bo'lsa, faqat FIPI
rasmiy materiallari. Savollarni generator yangidan tuzadi, kalitni dastur hisoblaydi.

## 2. Attestatsiya 2024–2026: 155 savol nimadan iborat

| Guruh | Soni | Ulushi | OGE/EGE o'xshashi | Savol id (namuna) |
|---|---|---|---|---|
| Pedagogika, metodika, kasbiy standart | 32 | 21% | — (mahalliy) | 122, 207–223, 538–552 |
| Algoritm, blok-sxema, ijrochi (Robot, Toshbaqa/LOGO, shaxmat) | 14 | 9% | EGE 5, 6, 12, 23; OGE 5, 15 | 113, 184, 504, 529, 531, 1685, 1694 |
| HTML/CSS | 13 | 8% | — (mahalliy) | 123–125, 201, 511, 516, 533, 1686, 1702 |
| Xavfsizlik, huquq, tarmoq nazariyasi, SMM/MOOC | 11 | 7% | qisman | 204, 499, 505, 1681, 1692, 1696, 1701 |
| Sanoq sistemalari | 9 | 6% | EGE 14; OGE 10 | 112, 114, 177, 180, 510, 1676–1678 |
| Python/JS: «dastur natijasi» | 9 | 6% | OGE 6 (qisman EGE 16–17) | 132, 187, 503, 535, 537, 1675, 1691 |
| Mantiq: rostlik jadvali, ifoda qiymati | 8 | 5% | EGE 2, 15; OGE 3 | 121, 181, 183, 512, 526, 1684, 1688 |
| Kodlash va axborot hajmi (Fano, audio, rasm, bit) | 7 | 5% | EGE 4, 7, 8, 11; OGE 1, 2 | 173, 175, 530, 1680, 1690, 1699 |
| Excel formulalari va ko'chirish | 7 | 5% | EGE 9; OGE 14 | 129, 193, 509, 518, 1679, 1700 |
| Scratch | 7 | 5% | — (mahalliy) | 119, 120, 186, 508, 523, 1682, 1687 |
| Word, PowerPoint | 7 | 5% | — | 117, 130, 174, 185, 534, 1693 |
| IP-manzil, tarmoq niqobi | 6 | 4% | EGE 13; OGE 7 (bo'laklardan tiklash) | 127, 197, 203, 500, 513, 1674 |
| Grafik va media (Paint.NET, Pencil2D, Movavi) | 6 | 4% | — | 128, 196, 198, 205, 521, 525 |
| Kompyuter qurilmalari, OT | 6 | 4% | — | 116, 176, 179, 501, 502, 1697 |
| Ma'lumotlar bazasi, SQL | 4 | 3% | EGE 3 | 195, 522, 536, 1703 |
| Fayl yo'li va maskalar | 4 | 3% | OGE 11–12 | 115, 118, 178, 1695 |
| Diagrammani jadvalga moslash | 2 | 1% | OGE (eski) va EGE 1 uslubi | 194, 520 |
| Qidiruv so'rovlari (AND/OR) | 2 | 1% | OGE 8 | 126, 200 |

**Xulosa.** Fan savollarining (123 ta) taxminan **58%** (72 ta) OGE/EGE turlariga to'g'ridan-to'g'ri
o'xshaydi. Ularning ko'pchiligida javobni dastur hisoblay oladi. Qolgani mahalliy: HTML/CSS, Scratch, Office,
grafik muharrirlar, pedagogika. 2026-10 sessiyasida hisoblanadigan savollar ulushi yanada oshgan.

## 3. EGE 2027 rejasi (FIPI, rasmiy) va spetsifikatsiya-2025 mavzulari

Daraja: B — bazaviy, P — yuqori, V — yuqori murakkab. «Kompyuter» — maxsus dastur yoki fayl kerak.

| № | Topshiriq turi | Daraja | Kompyuter | Bizning mavzu | Attestatsiyada | Generator |
|---|---|---|---|---|---|---|
| 1 | Graf va jadvalni moslash (yo'llar xaritasi) | B | yo'q | Modellar va graflar | uchramadi | ha |
| 2 | Rostlik jadvali va mantiqiy sxema | B | yo'q | Mantiq asoslari | 5 ta | **ha** |
| 3 | Bog'langan jadvallarda qidirish | B | ha | Ma'lumotlar bazasi va SQL | 2 ta (522, 536) | ha (SQL) |
| 4 | Kodlash, Fano sharti | B | yo'q | Sanoq sistemalari va kodlash | 2 ta | **ha** |
| 5 | Oddiy algoritmni bajarish (sonni ikkilikda o'zgartirish) | B | yo'q | Algoritm turlari | bor | ha |
| 6 | Ijrochi: Toshbaqa | B | yo'q | Algoritm turlari | 2 ta (529, 1685) | rasm kerak |
| 7 | Rasm va tovush hajmi | B | yo'q | Sanoq sistemalari va kodlash | 3 ta | **ha** |
| 8 | Kombinatorika: so'zlar, kodlar soni | B | yo'q | Sanoq sistemalari va kodlash | 1 ta (1680) | **ha** |
| 9 | Elektron jadvalda sonlarni qayta ishlash | B | ha | MS Excel | 7 ta (formula) | ha (formula qiymati) |
| 10 | Matn protsessorida qidirish | B | ha | MS Word | — | yo'q |
| 11 | Xabar hajmi (parol, ID) | P | yo'q | Sanoq sistemalari va kodlash | 1 ta (530) | **ha** |
| 12 | Ijrochi: Muharrir/Robot, sikl | P | yo'q | Algoritm turlari | 2 ta | ha |
| 13 | Tarmoq niqobi | P | yo'q | Tarmoqlar va IP-manzillash | 3 ta | **ha** |
| 14 | Pozitsion sanoq sistemalari | P | yo'q | Sanoq sistemalari va kodlash | 9 ta | **ha** |
| 15 | Mantiq qonunlari (oraliq, bo'linish, A parametr) | P | yo'q | Mantiq asoslari | qisman | ha |
| 16 | Rekursiv funksiya qiymati | P | ha | Python va JavaScript | — | ha |
| 17 | Sonlar ketma-ketligini qayta ishlash dasturi | P | ha | Dasturlash asoslari | — | qisqa trace shaklida |
| 18 | Jadvalda dinamik dasturlash (Robot) | P | ha | MS Excel | — | yo'q (fayl) |
| 19–21 | O'yin nazariyasi (yutish strategiyasi) | B/P/V | yo'q | Modellar va graflar | — | keyinroq |
| 22 | Parallel jarayonlar vaqti | P | ha | Kompyuterning texnik ta'minoti | — | ha (kichik jadval) |
| 23 | Ijrochi dasturlari soni (graf yo'llari) | P | yo'q | Modellar va graflar | — | ha |
| 24–27 | Fayl bilan katta dasturlar | V | ha | Dasturlash | — | **yo'q** (test formatiga to'g'ri kelmaydi) |

OGE (2020–2026 tuzilishi, 2027 fayli bilan tekshirilmagan): 1 matn hajmi, 2 xabarni dekodlash,
3 mantiqiy ifoda rostligi, 4 jadvaldan eng qisqa yo'l, 5 hisoblovchi ijrochi, 6 dastur natijasi
(«nechta YES»), 7 URL/IP ni bo'laklardan tiklash, 8 qidiruv so'rovlari (Eyler doiralari), 9 grafdagi yo'llar
soni, 10 sanoq sistemalarida taqqoslash, 11–12 fayllarda qidirish va maska, 13 taqdimot/matn,
14 elektron jadval, 15 Robot yoki dastur.

## 4. Spetsifikatsiya bo'yicha qo'shimcha kichik mavzular (taklif)

Spetsifikatsiya-2025 dagi 26 mavzu keng. Mavzuga bog'lash va generator uchun quyidagi kichik mavzular
kerak. Ular attestatsiyada haqiqatan uchragan yoki EGE'da bazaviy daraja.

| Spetsifikatsiya mavzusi | Kichik mavzular (yangi) |
|---|---|
| Sanoq sistemalari va kodlash | sanoq sistemalari orasida o'tkazish va arifmetika; Fano kodi va dekodlash; rasm, tovush va matn hajmi; minimal bit soni; kodlar va so'zlar kombinatorikasi |
| Mantiq asoslari va sxemalar | rostlik jadvali fragmenti; ifoda qiymati; teng kuchli ifodalar; mantiqiy sxema |
| Modellar va graflar | jadval va graf mosligi; eng qisqa yo'l; yo'llar soni; o'yin strategiyasi (keyinroq) |
| Algoritm turlari va tasvirlash | blok-sxema natijasi va vazifasi; ijrochilar: Robot, Toshbaqa, hisoblovchi; algoritm xossalari |
| Python va JavaScript | dastur natijasi (sikl, ro'yxat, satr); rekursiya; shart operatorlari |
| MS Excel | nisbiy va mutlaq havola bilan ko'chirish; funksiya qiymati (IF, ROUND, SUM); diagrammani jadvalga moslash |
| Ma'lumotlar bazasi va SQL | SELECT natijasi; bog'langan jadvallar bo'yicha so'rov |
| Kompyuter tarmoqlari va IP-manzillash | tarmoq niqobi va manzili; «oq» va lokal IP; IP ni bo'laklardan tiklash; ikkilikdan o'nlikka |
| Internet xizmatlari va xavfsizlik | qidiruv so'rovlari (AND/OR, natija soni); fishing, farming, vishing, smishing |
| Kompyuterning dasturiy ta'minoti | fayl yo'li va maskalar (`*`, `?`) |

## 5. Shablon generatori uchun ustuvorlik (13c)

Birinchi navbat: attestatsiyada ko'p uchraydi, javobi aniq hisoblanadi, rasm kerak emas.

1. Sanoq sistemalari: o'tkazish, taqqoslash, oraliqdagi sonlar soni, so'z masalasi (9 ta savol).
2. Mantiq: rostlik jadvali fragmenti → mos ifoda; ifoda qiymati (8).
3. Axborot hajmi: rasm, tovush, minimal bit, kodlar soni (7).
4. IP: tarmoq niqobi va manzili, bo'laklardan tiklash, «oq» IP (6).
5. Excel: formulani ko'chirish va qiymati (7).
6. Python/JS: kichik dastur natijasi. Kod generator shablonidan tuziladi, javob haqiqiy bajarishdan olinadi (9).
7. Fano kodi va dekodlash, fayl maskalari, qidiruv so'rovlari.

Ikkinchi navbat (rasm yoki sxema chizish kerak): blok-sxema, Robot, Toshbaqa, diagrammalar, graflar.

**Noto'g'ri variantlar** odatiy xatolardan yasaladi: raqamlar tartibi teskari, ±1 (chegara kiradimi),
bit va bayt aralashishi, KB=1000, mutlaq havola siljitilgan, `and`/`or` almashgan. Har bir shablonda
variantlar bir-biridan farqli va to'g'ri javobga teng emasligi tekshiriladi.

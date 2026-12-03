# Darslar katalogi (spetsifikatsiya-2025)

Avtomatik: `ai_service/spetsifikatsiya/darslar-2025.json` dan. Tuzilish va qoidalar — [oquv-ish-reja.md](oquv-ish-reja.md), 8-bo'lim.

Jami: **40 bosh mavzu, 286 dars** — 1-daraja 96, 2-daraja 100, 3-daraja 71, 4-daraja (chuqurlashtirish) 19.

Daraja: ① tushuncha, ② qo'llash, ③ murakkab (attestatsiya), ④ chuqurlashtirish. Belgi: **A** — attestatsiyada uchragan, **E** — EGE/OGE turi.

## I. Hisob yadrosi

### 1.1 Informatika va axborot olami (7 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Informatika fani va uning tarkibi | ① | informatika predmeti, axborot texnologiyalari, raqamli texnologiyalar, informatikaning bo'limlari | sxema | A |
| 02 | Axborot va ma'lumot: turlari va xossalari | ① | axborot va ma'lumot farqi; matnli, grafik, tovushli, video axborot; to'liqlik, ishonchlilik, dolzarblik, tushunarlilik | jadval | A |
| 03 | Axborot jarayonlari | ① | yig'ish, saqlash, uzatish, qayta ishlash, himoyalash; manba — aloqa kanali — qabul qiluvchi, shovqin | sxema | A |
| 04 | Axborotni kodlash va tasvirlash | ① | kod va kodlash, signal: uzluksiz va diskret, raqamlashtirish, nega ikkilik kod | rasm | A |
| 05 | Axborot o'lchov birliklari | ② | bit, bayt, KB, MB, GB, TB; 1024 va 1000 (KiB va kB); birliklarni o'tkazish | jadval, interaktiv | AE |
| 06 | Axborot miqdori: N = 2^i | ③ | teng ehtimolli hodisalar, savollar soni, Xartli formulasi, ⌈log2 N⌉ | misol | AE |
| 07 | Axborotlashgan jamiyat | ① | raqamli savodxonlik, raqamli iqtisodiyot, sun'iy intellekt va katta ma'lumotlar haqida tushuncha | matn |  |

### 1.2.1a Sanoq sistemalari (9 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Sanoq sistemasi haqida tushuncha | ① | sanoq sistemasi, nopozitsion (rim raqamlari) va pozitsion sistemalar, asos, raqamlar alifbosi, razryad | matn, jadval | A |
| 02 | Sonning yoyilgan shakli | ① | razryad vazni, asos darajalari, ixtiyoriy asosdagi sonni o'nlikka o'tkazish | misol, interaktiv | AE |
| 03 | Ikkilik sanoq sistemasi | ① | 2 ning darajalari jadvali, 2 → 10 va 10 → 2 (ketma-ket bo'lish va daraja ayirish usullari) | jadval, interaktiv | AE |
| 04 | Ikkilik sanoq sistemasi ustida amallar | ② | qo'shish, ayirish (qarz olish), ko'paytirish va bo'lish ustun usulida, tekshirish | misol, interaktiv | AE |
| 05 | Sakkizlik sanoq sistemasi | ① | 8 → 10, 10 → 8, triadalar: 2 ↔ 8 | jadval, misol | AE |
| 06 | Sakkizlik sanoq sistemasi ustida amallar | ② | qo'shish va ayirish, ikkilik orqali tekshirish | misol | A |
| 07 | O'n oltilik sanoq sistemasi | ① | A–F raqamlari, 16 ↔ 10, tetradalar: 2 ↔ 16, 8 ↔ 16 ikkilik orqali; HEX ranglar va xotira manzillari | jadval, interaktiv | AE |
| 08 | O'n oltilik sanoq sistemasi ustida amallar | ② | qo'shish va ayirish, ko'chirish (16 ga yetganda) | misol | A |
| 09 | Bir sanoq sistemasidan boshqasiga o'tish | ② | ixtiyoriy asoslar (3, 5, 7, …), o'nlik orqali o'tish, 2^k asoslar orasida guruhlash, umumiy sxema | sxema, interaktiv | AE |

### 1.2.1b Sanoq sistemalari: murakkab masalalar va kompyuter arifmetikasi (8 dars · oldin: 1.2.1a)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Turli sistemadagi sonlarni taqqoslash | ③ | bitta sistemaga keltirish, eng katta/kichik son, yig'indisi eng kichik ikki son | misol | AE |
| 02 | Oraliqdagi sonlar va so'z masalalari | ③ | a < x < b shartini qanoatlantiruvchi sonlar soni, «olma» va «qatnashchilar» masalalari | misol | AE |
| 03 | Kasr sonlarni o'tkazish | ③ | 10 → 2 kasr qismi (ko'paytirish usuli), cheksiz davriy kasr, 2 → 10 kasr | misol | E |
| 04 | Noma'lum asosni topish | ③ | x asosda yozilgan son, oxirgi raqamdan asos, tenglama tuzish | misol | E |
| 05 | Sanoq sistemasidagi yozuv xossalari | ④ | raqamlar soni, oxirgi raqamlar, 2^n ± 1 kabi sonlarning ikkilik yozuvi, ifoda yozuvidagi birlar soni | misol | E |
| 06 | Bitwise (razryadli) amallar | ④ | AND, OR, XOR, NOT, chapga/o'ngga siljitish, niqob, Python va JavaScript'dagi amallar (&, ∣, ^, ~, <<, >>) | kod, jadval, interaktiv | E |
| 07 | Sanoq sistemalaridagi manfiy sonlar | ④ | to'g'ri, teskari va qo'shimcha kod, 8 bitli diapazon (−128…127), toshib ketish | jadval, misol | E |
| 08 | Haqiqiy sonlarning kompyuterda tasvirlanishi | ④ | suzuvchi nuqta g'oyasi, mantissa va tartib, 0.1 + 0.2 ≠ 0.3 sababi | matn, kod |  |

### 1.2.2 Axborot hajmi: matn, rasm, tovush, video (10 dars · oldin: 1.2.1a)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Alifbo quvvati va belgining axborot vazni | ① | N = 2^i, i = ⌈log2 N⌉, minimal bitlar soni | jadval, interaktiv | AE |
| 02 | Matnli axborot hajmi | ② | I = K · i, kodlash jadvallari: ASCII, Windows-1251, Unicode (UTF-8, UTF-16) | misol | AE |
| 03 | Matn hajmi bo'yicha teskari masalalar | ③ | hajmdan belgilar soni, alifbo quvvatini topish, sahifa/qator/belgi masalalari | misol | AE |
| 04 | Grafik axborotni kodlash | ① | piksel, ekran o'lchami, rang chuqurligi, palitra, RGB modeli | rasm, interaktiv | AE |
| 05 | Rastr tasvir hajmi | ② | V = W · H · i, palitra ↔ chuqurlik, natijani KB/MB ga o'tkazish | misol, interaktiv | AE |
| 06 | Rang tashkil etuvchilari va HEX ranglar | ③ | RGB bitlarini taqsimlash, #RRGGBB, rang chuqurligidan ranglar soni | misol | AE |
| 07 | Tovush axborotini kodlash | ② | diskretlash chastotasi, kodlash chuqurligi, kanallar soni, V = f · i · k · t | sxema, misol | AE |
| 08 | Video axborot hajmi | ③ | kadr hajmi × kadrlar tezligi × vaqt + tovush yo'lagi | misol | E |
| 09 | Uzatish tezligi va vaqti | ③ | bit/s, Kbit/s, uzatish vaqti, siqish koeffitsiyenti, ikki kanal orqali | misol | AE |
| 10 | Parol va identifikatorlar hajmi | ④ | belgi bitlari, har bir obyekt butun baytlarda, ko'p obyektli masala | misol | E |

### 1.2.3 Kodlash va kombinatorika (9 dars · oldin: 1.2.2)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Bir tekis va notekis kodlar | ① | kod uzunligi, kodlash jadvali, Morze kodi misoli | matn, jadval | A |
| 02 | Kodni dekodlash | ② | ketma-ketlikni bir qiymatli o'qish, noaniqlik qachon paydo bo'ladi | misol | AE |
| 03 | Fano sharti va prefiks kodlar | ② | prefiks tushunchasi, Fano sharti, kod daraxti | sxema | AE |
| 04 | Eng qisqa kodni topish | ③ | kod daraxtidan bo'sh shoxni topish, umumiy uzunlikni minimallashtirish | sxema, misol | E |
| 05 | Minimal bitlar soni | ② | N ta obyektni kodlash uchun ⌈log2 N⌉, bir nechta xususiyatli obyekt | misol | AE |
| 06 | Kombinatorika: ko'paytirish qoidasi | ② | N harfdan k uzunlikdagi so'zlar soni N^k, kod kombinatsiyalari | misol, jadval | AE |
| 07 | Shartli so'zlar soni | ③ | takrorlanmaydigan harflar, belgilangan harf bilan boshlanadigan so'zlar, o'rin almashtirish | misol | E |
| 08 | Uzunligi oraliqdagi kodlar soni | ③ | 2^2 + … + 2^6 kabi yig'indilar, «+ va − belgilaridan» masalalar | misol | A |
| 09 | Xatolarni aniqlovchi va tuzatuvchi kodlar | ④ | juftlik biti, takrorlash kodi, Xemming g'oyasi | misol |  |

### 3.1.1 Mantiqiy amallar va ifoda qiymati (9 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Mulohaza va mantiqiy qiymatlar | ① | mulohaza, rost va yolg'on, oddiy va murakkab mulohazalar | matn | A |
| 02 | Inkor, kon'yunksiya, diz'yunksiya | ① | NOT, AND, OR — belgilar, ma'nosi, jadvali | jadval | AE |
| 03 | Implikatsiya, ekvivalentlik, XOR | ② | → , ↔ , ⊕ — ma'nosi va jadvali, hayotiy misollar | jadval | AE |
| 04 | Amallar ustuvorligi va ifoda qiymati | ② | qavslar, ¬ ∧ ∨ → ↔ tartibi, berilgan qiymatlarda hisoblash | interaktiv | AE |
| 05 | Sonli shartli mantiqiy ifodalar | ② | (x > 5) ∧ ¬(x < 10) kabi ifodalar, eng katta/kichik x | misol | AE |
| 06 | Mantiq qonunlari | ③ | De Morgan, distributivlik, yutilish, ikki karra inkor, implikatsiyani almashtirish | jadval | AE |
| 07 | Ifodalarni soddalashtirish | ③ | qonunlar yordamida qisqartirish, teng kuchlilikni ko'rsatish | misol | E |
| 08 | Eyler–Venn diagrammalari | ③ | to'plamlar va mantiqiy amallar, qidiruv so'rovlari natijalari soni | sxema | E |
| 09 | Parametrli mantiqiy masalalar | ④ | A to'plami/oralig'i, bo'linish predikati, «ifoda doim rost» shartlari | misol | E |

### 3.1.2 Rostlik jadvali (6 dars · oldin: 3.1.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Rostlik jadvalini tuzish | ① | 2^n qator, o'zgaruvchilar tartibi, ustunlar ketma-ketligi | interaktiv | AE |
| 02 | Murakkab ifoda uchun rostlik jadvali | ② | oraliq ustunlar bilan bosqichma-bosqich hisoblash | jadval, interaktiv | AE |
| 03 | Teng kuchli ifodalarni jadval bilan tekshirish | ② | ikki ifoda jadvalini solishtirish | jadval | A |
| 04 | Jadvaldan ifodani aniqlash | ③ | berilgan ustunga mos ifodani variantlardan topish, MDNF g'oyasi | misol | AE |
| 05 | Ifoda rost bo'ladigan to'plamlar soni | ③ | jadvalsiz sanash usullari | misol | E |
| 06 | Jadval bo'lagi va o'zgaruvchilarni moslash | ④ | to'liq bo'lmagan jadvaldan ustunlarni o'zgaruvchilarga moslash | misol | E |

### 3.1.3 Mantiqiy sxemalar (5 dars · oldin: 3.1.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Mantiqiy elementlar (ventillar) | ① | NOT, AND, OR, NAND, NOR, XOR belgilanishi | rasm | A |
| 02 | Sxema natijasini hisoblash | ② | kirishlardan chiqishgacha qiymatlarni kuzatish | sxema, interaktiv | A |
| 03 | Sxemadan ifoda yozish | ② | sxemani o'ngdan chapga o'qish, qavslar | sxema | A |
| 04 | Ifodadan sxema qurish | ③ | elementlar soni, sxemani soddalashtirish | sxema | A |
| 05 | Yarim summator va summator | ④ | ikkilik qo'shishning mantiqiy sxemasi, trigger g'oyasi | sxema |  |

## II. Algoritm va dasturlash

### 4.1.1 Modellar va masala yechish bosqichlari (5 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Model va modellashtirish | ① | obyekt, model, modellashtirish maqsadlari | matn | A |
| 02 | Model turlari | ① | natural va axborot modellar; og'zaki, jadvalli, grafik, matematik, kompyuter modellari | jadval | A |
| 03 | Masala yechish bosqichlari | ① | qo'yilish, model, algoritm, dastur, sinov, tahlil | sxema | A |
| 04 | Jadvalli va grafikli modellar | ② | ma'lumotni jadval va grafikka aylantirish, o'qish | jadval | A |
| 05 | Kompyuter eksperimenti | ② | imitatsion model, parametrlarni o'zgartirish, natija tahlili | misol |  |

### 4.1.2 Graflar va jadvallar (6 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Graf tushunchasi | ① | uch, qirra, vaznli va yo'naltirilgan graf, daraxt | sxema | AE |
| 02 | Graf va jadval | ② | qo'shnilik/vazn jadvali, jadvaldan graf chizish, uchlarni moslash | sxema, jadval | AE |
| 03 | Eng qisqa yo'l | ③ | vaznli grafda eng qisqa yo'lni topish, jadvaldan hisoblash | sxema, misol | E |
| 04 | Grafdagi yo'llar soni | ③ | yo'naltirilgan grafda A dan B gacha yo'llarni sanash usuli | sxema, misol | E |
| 05 | Daraxtlar va ierarxik tuzilmalar | ② | ildiz, barg, daraja; papkalar, oila shajarasi | sxema | A |
| 06 | O'yin nazariyasi: yutuq strategiyasi | ④ | ikki o'yinchili o'yin, yutuvchi va yutqazuvchi pozitsiyalar | jadval | E |

### 4.2.1 Algoritm tushunchasi va xossalari (7 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Algoritm va ijrochi | ① | algoritm tushunchasi, ijrochi, buyruqlar tizimi | matn | A |
| 02 | Algoritm xossalari | ① | diskretlik, tushunarlilik, aniqlik, natijaviylik, ommaviylik | jadval | A |
| 03 | Algoritmni tasvirlash usullari | ① | so'zli, blok-sxema, psevdokod, dastur | sxema | A |
| 04 | Algoritm turlari | ① | chiziqli, tarmoqlanuvchi, takrorlanuvchi, yordamchi algoritm | sxema | A |
| 05 | Sonni o'zgartiruvchi algoritmlar | ③ | ikkilik yozuvga raqam qo'shish, natijani topish va teskari masala | misol | E |
| 06 | Qidiruv va saralash algoritmlari | ③ | chiziqli va ikkilik qidiruv, pufakcha va tanlash saralash, qadamlar soni | interaktiv | AE |
| 07 | Hisoblovchi ijrochi: dasturlar soni | ④ | buyruqlar bilan sondan songa o'tish usullari soni | jadval | E |

### 4.2.2 Blok-sxemalar (7 dars · oldin: 4.2.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Blok-sxema elementlari | ① | boshlash/tugash, kiritish/chiqarish, jarayon, shart, sikl bloklari | rasm | A |
| 02 | Chiziqli blok-sxemalar | ① | ketma-ket amallar, natijani hisoblash | sxema | A |
| 03 | Tarmoqlanuvchi blok-sxemalar | ② | to'liq va qisqa shart, ichma-ich shart | sxema | A |
| 04 | Takrorlanuvchi blok-sxemalar | ② | sharti oldin va keyin tekshiriladigan sikl, sanagichli sikl | sxema | A |
| 05 | Blok-sxemani kuzatish | ③ | trace jadvali, sikl necha marta bajarilishi, natija | jadval, interaktiv | A |
| 06 | Yetishmayotgan shart yoki amalni topish | ③ | vazifadan blok-sxemaning «?» qismini tiklash | sxema | A |
| 07 | Blok-sxema va dastur | ③ | blok-sxemani Python kodiga va aksincha o'girish | kod | A |

### 4.2.3 Ijrochilar: Robot, Toshbaqa, chizuvchi (7 dars · oldin: 4.2.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Ijrochi va buyruqlar tizimi | ① | ijrochining muhiti, buyruqlari, rad etish holatlari | matn | A |
| 02 | Robot ijrochisi | ② | harakat buyruqlari, devor shartlari, sikl bilan labirint | interaktiv | AE |
| 03 | Toshbaqa (LOGO): asosiy buyruqlar | ① | FD, BK, RT, LT, PU, PD, CS | interaktiv | A |
| 04 | LOGO: REPEAT va muntazam ko'pburchaklar | ② | burchak = 360 / n, aylana, yulduz | interaktiv | A |
| 05 | Ichma-ich REPEAT va shakldan buyruqni topish | ③ | qavslar o'rni, burilish takrorlanishi | interaktiv | A |
| 06 | Toshbaqa: perimetr, yuz va nuqtalar soni | ④ | chizilgan shakl ichidagi butun nuqtalar | misol | E |
| 07 | Chizuvchi va Muharrir ijrochilari | ④ | koordinata bo'yicha siljish, satrni almashtirish sikli | misol | E |

### 5.1 Dasturlash asoslari (6 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Dasturlash tillari | ① | past va yuqori darajali tillar, avlodlar, mashhur tillar | jadval | A |
| 02 | Kompilyator va interpretator | ① | dastur bajarilishi, farqlari, misollar | sxema | A |
| 03 | O'zgaruvchi, tur va qiymat berish | ① | identifikator qoidalari, butun, haqiqiy, satr, mantiqiy turlar | kod | A |
| 04 | Ifodalar va amallar | ② | arifmetik amallar, butun bo'lish va qoldiq, ustuvorlik | kod, interaktiv | A |
| 05 | Dasturlash muhitlari | ① | IDE, muharrir, onlayn muhitlar | rasm |  |
| 06 | Xatolar va dasturni sozlash | ② | sintaksis, bajarilish va mantiqiy xatolar, test qilish | kod | A |

### 5.2 Scratch dasturlash muhiti (8 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Scratch muhiti | ① | sahna, spraytlar, bloklar toifalari, loyiha | rasm | A |
| 02 | Harakat va ko'rinish bloklari | ① | koordinatalar, yo'nalish, kostyum, gapirish | rasm | A |
| 03 | Hodisalar, sikl va shart | ② | bayroqcha, takrorla, agar…aks holda | rasm | A |
| 04 | O'zgaruvchilar va hisoblash | ② | o'zgaruvchi yaratish, o'zgartirish, natijani topish | rasm, misol | A |
| 05 | Qalam bilan chizish | ② | qalamni tushirish, rang, qalinlik, ko'pburchak | interaktiv | A |
| 06 | O'z bloklari va parametrlar | ③ | «Mening bloklarim», parametrli blok, chaqirish | rasm | A |
| 07 | Ichma-ich sikl va shaklni aniqlash | ③ | bloklardan chiziladigan shaklni topish | misol | A |
| 08 | Xabarlar va klonlar | ③ | spraytlar o'zaro ishlashi, o'yin loyihasi | rasm | A |

### 5.3.1a Python: asoslar va tarmoqlanish (6 dars · oldin: 5.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Python bilan tanishuv | ① | print, input, izohlar, kod yozish qoidalari | kod | A |
| 02 | Ma'lumot turlari va amallar | ① | int, float, str, bool; //, %, **; turlarni o'zgartirish | kod, interaktiv | A |
| 03 | if operatori | ① | shart, solishtirish amallari, chekinish | kod | A |
| 04 | if–else va mantiqiy amallar | ② | and, or, not, murakkab shartlar | kod | A |
| 05 | elif zanjiri | ② | elif va ketma-ket if farqi (tuzoq), tartibning ahamiyati | kod, jadval | A |
| 06 | Ichma-ich shartlar va natijani aniqlash | ③ | ichma-ich if, dastur natijasini kuzatish | kod, interaktiv | A |

### 5.3.1b Python: sikllar (6 dars · oldin: 5.3.1a)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | for sikli va range | ① | range(start, stop, step), yig'indi va ko'paytma | kod | AE |
| 02 | while sikli | ② | shartli sikl, cheksiz sikl xavfi | kod | AE |
| 03 | break, continue va else | ③ | sikldan chiqish, o'tkazib yuborish | kod | A |
| 04 | Ichma-ich sikllar | ③ | jadval chiqarish, juftliklar soni | kod | AE |
| 05 | Sikl natijasini kuzatish | ③ | trace jadvali, nechta marta, oxirgi qiymat | jadval, interaktiv | AE |
| 06 | Sonlar bilan algoritmlar | ③ | raqamlar yig'indisi, teskari son, EKUB (Evklid), tub son | kod | E |

### 5.3.1c Python: satrlar va to'plamlar (5 dars · oldin: 5.3.1b)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Satrlar | ② | indeks, kesma, len, metodlar (upper, find, replace, split) | kod | A |
| 02 | Ro'yxatlar | ② | yaratish, indeks, kesma, append, insert, remove | kod | A |
| 03 | Ro'yxat bilan ishlash | ③ | sum, min, max, sorted, list comprehension | kod | A |
| 04 | Kortej, to'plam va lug'at | ③ | tuple, set, dict — farqi va qo'llanishi | kod, jadval | A |
| 05 | Massivda qidiruv va saralash | ③ | eng katta element, sanash, pufakcha saralash | kod, interaktiv | E |

### 5.3.1d Python: funksiyalar va modullar (6 dars · oldin: 5.3.1c)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Funksiyalar | ② | def, parametr, return, standart qiymat | kod | A |
| 02 | Lokal va global o'zgaruvchilar | ③ | ko'rinish sohasi, global kalit so'zi | kod | A |
| 03 | Rekursiya | ③ | rekursiya tushunchasi, faktorial, Fibonachchi, chaqiruvlar daraxti | kod, sxema | AE |
| 04 | Rekursiv funksiya qiymati | ④ | F(n) ni hisoblash, chaqiruvlar soni | jadval | E |
| 05 | Modullar | ② | math, random, os, sys va boshqalar — vazifalari | kod, jadval | A |
| 06 | Fayllar bilan ishlash | ④ | open, read, write, with | kod | E |

### 5.3.2 JavaScript (8 dars · oldin: 5.3.1b)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | JavaScript bilan tanishuv | ① | sahifaga ulash, console.log, alert, prompt | kod | A |
| 02 | O'zgaruvchilar va turlar | ① | let, const, var; number, string, boolean | kod | A |
| 03 | Operatorlar | ② | %, ===, ==, satrlarni birlashtirish (+), turlar aralashishi | kod, interaktiv | A |
| 04 | if/else va switch | ② | shart operatorlari | kod | A |
| 05 | for va while sikllari | ② | sanagichli va shartli sikl | kod | A |
| 06 | Dastur natijasini kuzatish | ③ | sikl ichida shart, trace jadvali | jadval, interaktiv | A |
| 07 | Massivlar va funksiyalar | ③ | massiv metodlari, function va arrow function | kod | A |
| 08 | DOM va hodisalar | ③ | getElementById, innerHTML, onclick | kod | A |

## III. Amaliy dasturlar va ma'lumotlar

### 2.1 Kompyuterning texnik ta'minoti (9 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Kompyuter arxitekturasi | ① | fon Neyman tamoyillari, magistral, protsessor — xotira — qurilmalar | sxema | A |
| 02 | Sistemali blok tarkibi | ① | ona plata, protsessor, operativ xotira, video karta, disklar, ta'minot bloki | rasm | A |
| 03 | Protsessor va uning xarakteristikalari | ② | takt chastotasi, yadrolar, kesh xotira, razryadlilik | jadval | A |
| 04 | Xotira turlari | ② | ROM va RAM, kesh, tashqi xotira: HDD, SSD, flesh; hajm va tezlik taqqoslash | jadval | A |
| 05 | Kiritish qurilmalari | ① | klaviatura, sichqoncha, skaner, mikrofon, veb-kamera, sensorli ekran | rasm | A |
| 06 | Chiqarish qurilmalari | ① | monitor turlari va xarakteristikalari, printer turlari, karnay, proyektor | rasm | A |
| 07 | Portlar va interfeyslar | ② | USB, HDMI, DisplayPort, Ethernet, Wi-Fi, Bluetooth | rasm | A |
| 08 | Qurilmani tavsifidan aniqlash | ③ | «qaysi tavsiflar sistemali blok ichida» kabi vaziyatli savollar | misol | A |
| 09 | Parallel jarayonlar va bajarilish vaqti | ④ | jarayonlar bog'liqligi jadvali, minimal umumiy vaqt | jadval | E |

### 2.2.1 Dasturiy ta'minot va operatsion tizimlar (7 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Dasturiy ta'minot sinflari | ① | tizimli, amaliy va instrumental dasturlar, misollar | sxema | A |
| 02 | Operatsion tizim: vazifalari va turlari | ① | Windows, Linux, macOS, Android, iOS; OT yuklanishi | jadval | A |
| 03 | Windows interfeysi | ① | ish stoli, Pusk menyusi, oynalar, vazifalar paneli, sozlamalar | rasm | A |
| 04 | Disklar va fayl tizimlari | ② | NTFS, FAT32, exFAT, formatlash, disk bo'limlari | jadval | A |
| 05 | Xizmatchi dasturlar | ① | arxivatorlar, antiviruslar, disk tozalash va defragmentatsiya | matn | A |
| 06 | Dasturiy ta'minot litsenziyalari | ② | tijorat, shareware, freeware, ochiq kodli (GPL) | jadval | A |
| 07 | Tezkor tugmalar | ② | Ctrl+C/V/X/Z, Alt+Tab, Win+D/E/L, Ctrl+Shift+Esc | jadval | A |

### 2.2.2 Fayl yo'li va fayl nomi maskalari (7 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Fayl va papka | ① | fayl nomi va kengaytmasi, nomlash qoidalari | matn | A |
| 02 | Fayl turlari va kengaytmalar | ① | matn, rasm, audio, video, arxiv, dastur kengaytmalari | jadval | A |
| 03 | Papkalar daraxti va to'liq yo'l | ② | disk, ildiz, ichki papkalar, to'liq yo'lni yozish | sxema | AE |
| 04 | Fayl ko'chirilganda yo'l | ③ | ko'chirish va nusxalashdan keyingi yo'lni topish, nisbiy yo'l | sxema | AE |
| 05 | Fayl nomi maskalari | ② | * va ? belgilari, maskaga mos fayllarni tanlash | interaktiv | AE |
| 06 | Maskalar bo'yicha murakkab masalalar | ③ | bir nechta maska, mos fayllar soni, maskani tuzish | misol | AE |
| 07 | Windows'da qidiruv operatorlari | ③ | *.ext, name:, date:, kind:, size: — qidiruv yozuvini natija bilan moslashtirish | jadval | A |

### 6.1 MS Word matn protsessori (10 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Word oynasi | ① | lenta, yorliqlar, tez kirish paneli, holat satri, tugmalar | rasm | A |
| 02 | Matn kiritish va tahrirlash | ① | belgilash usullari, nusxalash, ko'chirish, bekor qilish | interaktiv | A |
| 03 | Shriftni formatlash | ① | shrift, o'lcham, uslub, rang, indeks va daraja | rasm | A |
| 04 | Abzatsni formatlash va ro'yxatlar | ② | tekislash, chekinish, interval, markerli va raqamli ro'yxat | rasm | A |
| 05 | Sahifa parametrlari | ② | hoshiyalar, yo'nalish, kolontitul, sahifa raqami, bo'limlar | rasm | A |
| 06 | Jadvallar | ② | jadval qo'shish, kataklarni birlashtirish, chegara va to'ldirish | rasm | A |
| 07 | Rasm, shakl, SmartArt va formula | ② | joylashtirish, matn bilan o'rash | rasm | A |
| 08 | Uslublar va mundarija | ③ | sarlavha uslublari, avtomatik mundarija, izohlar | rasm | A |
| 09 | Qidirish, almashtirish va tezkor tugmalar | ② | Ctrl+F/H, maxsus belgilar bilan qidirish | jadval | AE |
| 10 | Hujjatni tekshirish va chop etish | ② | imlo, sharh, tuzatishlarni kuzatish, PDF ga saqlash | rasm | A |

### 6.2.1 MS Excel: formulalar, funksiyalar va havolalar (12 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Excel oynasi | ① | katak, manzil, diapazon, varaq, formula satri | rasm, interaktiv | A |
| 02 | Ma'lumot turlari va formatlar | ① | son, matn, sana, foiz, pul formati | jadval | A |
| 03 | Formulalar | ① | = belgisi, arifmetik amallar, ustuvorlik | interaktiv | A |
| 04 | Nisbiy, mutlaq va aralash havolalar | ② | A1, $A$1, $A1, A$1 | jadval | AE |
| 05 | Formulani ko'chirish | ③ | ko'chirilganda havolaning o'zgarishi, natijani hisoblash | interaktiv | AE |
| 06 | Statistik funksiyalar | ② | СУММ/SUM, СРЗНАЧ/AVERAGE, МИН, МАКС, СЧЁТ/COUNT | jadval | A |
| 07 | Mantiqiy funksiyalar | ③ | ЕСЛИ/IF, И/AND, ИЛИ/OR, ichma-ich ЕСЛИ | misol | A |
| 08 | Shartli funksiyalar | ③ | СЧЁТЕСЛИ/COUNTIF, СУММЕСЛИ/SUMIF, shart yozish ("<7") | misol | A |
| 09 | Matematik funksiyalar | ③ | СТЕПЕНЬ/POWER, ABS, ОКРУГЛ/ROUND, ЦЕЛОЕ/INT, ОСТАТ/MOD, КОРЕНЬ/SQRT | jadval | A |
| 10 | Formula qiymatini hisoblash | ③ | manfiy sonlar, aralash funksiyalar, variantlardan to'g'risini topish | misol, interaktiv | A |
| 11 | Saralash, filtr va shartli formatlash | ② | bir va bir nechta ustun bo'yicha | rasm | A |
| 12 | Jadvalda sonlarni qayta ishlash | ④ | katta jadvalda shartli hisoblashlar | misol | E |

### 6.2.2 MS Excel: diagrammalar (4 dars · oldin: 6.2.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Diagramma turlari | ① | ustunli, chiziqli, doiraviy, nuqtali — qachon qaysi biri | rasm | A |
| 02 | Diagramma yaratish va tahrirlash | ② | ma'lumot diapazoni, sarlavha, legenda, o'qlar | rasm | A |
| 03 | Diagrammani jadvalga moslash | ③ | doiraviy diagramma ulushlari va katak qiymatlari | misol | AE |
| 04 | Formula natijasidan diagramma | ③ | formulalarni hisoblab, mos diagrammani tanlash | misol | AE |

### 6.3 MS PowerPoint taqdimotlar (7 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | PowerPoint oynasi | ① | slaydlar paneli, rejimlar, lenta | rasm | A |
| 02 | Maket, mavzu va namuna slayd | ② | slayd maketlari, dizayn, Slide Master | rasm | A |
| 03 | Obyektlarni joylashtirish | ① | matn, rasm, jadval, diagramma, audio va video | rasm | A |
| 04 | Animatsiya va o'tishlar | ② | kirish, ajratish, chiqish, harakat yo'li; o'tish effektlari | rasm | A |
| 05 | Giperhavolalar va boshqaruv tugmalari | ② | slaydga, faylga, saytga havola | rasm | A |
| 06 | Namoyish rejimi | ② | F5, Shift+F5, ma'ruzachi rejimi, vaqtni sozlash | jadval | A |
| 07 | Taqdimot dizayni tamoyillari | ② | kontrast, shrift, «bitta slayd — bitta fikr» | rasm |  |

### 7.1 Ma'lumotlar bazasi va SQL (11 dars · oldin: 3.1.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Ma'lumotlar bazasi va MBBT | ① | ma'lumotlar bazasi, MBBT, misollar (Access, MySQL, PostgreSQL) | matn | A |
| 02 | Ma'lumotlar modellari | ① | ierarxik, tarmoq, relyatsion modellar | sxema | A |
| 03 | Jadval, yozuv va maydon | ① | maydon turlari, yozuv, jadval tuzilmasi | jadval | A |
| 04 | Kalitlar | ② | birlamchi va tashqi kalit, noyoblik | jadval | A |
| 05 | Jadvallar orasidagi bog'lanishlar | ② | 1:1, 1:N, N:M, bog'lanish sxemasi | sxema | AE |
| 06 | MS Access obyektlari | ① | jadval, so'rov, forma, hisobot, makros | rasm | A |
| 07 | SQL: SELECT va WHERE | ② | ustunlarni tanlash, shartlar, AND/OR, LIKE, BETWEEN | kod, interaktiv | AE |
| 08 | SQL: saralash va guruhlash | ③ | ORDER BY, COUNT, SUM, AVG, MIN, MAX, GROUP BY | kod, interaktiv | AE |
| 09 | Bog'langan jadvallarda qidirish | ③ | JOIN, ikki jadval bo'yicha so'rov natijasi | jadval, kod | AE |
| 10 | Ma'lumotlarni o'zgartirish | ③ | INSERT, UPDATE, DELETE, CREATE TABLE | kod | A |
| 11 | Normallashtirish | ④ | takrorlanishni yo'qotish, 1–3 normal shakl g'oyasi | jadval |  |

### 8.1 Kompyuter grafikasi asoslari (5 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Grafika turlari | ① | rastr, vektor, fraktal, 3D — afzallik va kamchiliklar | jadval, rasm | A |
| 02 | Grafik fayl formatlari | ① | BMP, JPG, PNG, GIF, SVG, PSD, CDR | jadval | A |
| 03 | Rang modellari | ② | RGB, CMYK, HSB; ekran va chop etish | rasm | A |
| 04 | Ruxsat va sifat | ② | dpi, ppi, siqish, o'lchamni o'zgartirish | misol | A |
| 05 | Grafik dasturlar | ① | Paint, Paint.NET, GIMP, Inkscape, Pencil2D, Photoshop, CorelDRAW | jadval | A |

### 8.2 Paint grafik muharriri (5 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Paint oynasi va asboblar | ① | asboblar paneli, palitra, holat satri | rasm | A |
| 02 | Shakllar, rang va cho'tka | ① | shakl chizish, to'ldirish, konturlar | rasm | A |
| 03 | Tanlash va o'zgartirish | ② | belgilash, nusxalash, burish, o'lcham, qiyshaytirish | rasm | A |
| 04 | Matn va qatlamlar | ② | Paint'da matn, Paint.NET qatlamlari | rasm | A |
| 05 | Asbob vazifasini aniqlash | ② | tugma rasmidan asbobni topish | rasm | A |

### 8.3 Adobe Photoshop (5 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Photoshop interfeysi | ① | asboblar paneli, palitralar, hujjat oynasi | rasm | A |
| 02 | Qatlamlar | ② | qatlam yaratish, tartib, shaffoflik, uslublar | rasm | A |
| 03 | Tanlash asboblari va niqoblar | ② | lasso, sehrli tayoqcha, niqob | rasm | A |
| 04 | Rangni tuzatish va filtrlar | ② | yorqinlik, kontrast, darajalar, filtrlar | rasm | A |
| 05 | Retush va kompozitsiya | ③ | shtamp, tiklovchi cho'tka, kollaj | rasm | A |

## IV. Tarmoq, veb, raqamli muhit

### 9.1.1 Kompyuter tarmoqlari (7 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Kompyuter tarmog'i | ① | tarmoq tushunchasi, server va mijoz, resurslarni bo'lishish | sxema | A |
| 02 | Tarmoq turlari | ① | LAN, MAN, WAN — ta'riflari va farqlari | jadval | A |
| 03 | Tarmoq topologiyalari | ① | shina, yulduz, halqa, to'r | sxema | A |
| 04 | Tarmoq qurilmalari | ② | kommutator, marshrutizator, modem, kirish nuqtasi, tarmoq kartasi | rasm | A |
| 05 | Simli va simsiz texnologiyalar | ② | Ethernet, Wi-Fi, Bluetooth, 4G/5G, optik tola | jadval | A |
| 06 | Protokollar va modellar | ③ | TCP/IP va OSI modellari, HTTP(S), FTP, SMTP, POP3, DNS | jadval | A |
| 07 | Uzatish tezligi va vaqti | ③ | Mbit/s, fayl uzatish vaqti | misol | AE |

### 9.1.2 IP-manzil va tarmoq maskasi (7 dars · oldin: 1.2.1a, 9.1.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | IP-manzil tuzilishi | ① | IPv4, to'rt oktet, to'g'ri va noto'g'ri manzillar | jadval | AE |
| 02 | IP-manzilni ikkilikka o'tkazish | ② | oktetlarni 8 bitli ikkilik yozuvga | interaktiv | AE |
| 03 | Tarmoq maskasi | ② | maska, prefiks (/24), maskadagi birlar soni | jadval | AE |
| 04 | Tarmoq manzili va tugun raqami | ③ | IP AND maska, tugun raqamini topish | misol, interaktiv | AE |
| 05 | Tarmoqdagi manzillar soni | ③ | 2^(32−prefiks), foydalanish mumkin bo'lgan manzillar | misol | E |
| 06 | Manzilni bo'laklardan tiklash | ③ | IP va URL bo'laklarini to'g'ri tartibga qo'yish | misol | E |
| 07 | Xususiy va ommaviy IP, DNS, IPv6 | ② | lokal manzillar, domen nomlari, IPv6 g'oyasi | jadval | A |

### 9.2.1 Internet xizmatlari va qidiruv (6 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Internet va uning xizmatlari | ① | WWW, elektron pochta, bulut, messenjerlar | matn | A |
| 02 | URL tuzilishi | ② | protokol, domen, yo'l, fayl, parametrlar | sxema | AE |
| 03 | Brauzerlar va qidiruv tizimlari | ① | brauzer imkoniyatlari, qidiruv tizimi qanday ishlaydi | rasm | A |
| 04 | Qidiruv so'rovlari tili | ② | AND, OR, qo'shtirnoq, minus, site: | jadval | AE |
| 05 | Qidiruv natijalari soni | ③ | Eyler doiralari bilan sahifalar sonini topish | sxema | E |
| 06 | Onlayn hamkorlik xizmatlari | ① | Google Docs, Drive, video aloqa | rasm | A |

### 9.2.2 Internet xavflari va mualliflik huquqi (5 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Internetdagi xavflar | ① | zararli saytlar, spam, shaxsiy ma'lumot sizishi | matn | A |
| 02 | Ijtimoiy muhandislik | ② | fishing, farming, vishing, smishing — farqlari va himoya | jadval | A |
| 03 | Xavfsiz parol va ikki bosqichli autentifikatsiya | ② | kuchli parol, 2FA, parol menejeri | misol | A |
| 04 | Mualliflik huquqi | ② | mualliflik huquqi, Creative Commons, plagiat | jadval | A |
| 05 | Raqamli etika va bolalar xavfsizligi | ① | kiberbulling, raqamli iz, ota-ona nazorati | matn |  |

### 10.1 HTML va veb-sahifalar (10 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Veb-sahifa va HTML hujjat | ① | sayt, sahifa, brauzer; <!DOCTYPE>, html, head, body | kod | A |
| 02 | Teglar va atributlar | ① | juft va yakka teglar, atribut yozish, matnni formatlash (b, i, u, sub, sup) | kod, interaktiv | A |
| 03 | Sarlavha, abzats va ro'yxatlar | ① | h1–h6, p, br, ul, ol, li | kod, interaktiv | A |
| 04 | Giperhavolalar | ② | a, href, target, sahifa ichidagi havola | kod | A |
| 05 | Rasm va multimedia | ② | img, src, alt, width; audio, video | kod | A |
| 06 | Jadvallar | ③ | table, tr, td, th, colspan, rowspan | kod, interaktiv | A |
| 07 | Formalar | ② | form, input turlari, select, textarea, button | kod | A |
| 08 | Semantik teglar | ② | header, nav, main, section, article, footer | kod | A |
| 09 | Kod natijasini aniqlash | ③ | HTML kodidan ekrandagi ko'rinishni topish | interaktiv | A |
| 10 | Saytni nashr qilish | ② | domen, hosting, fayllar tuzilmasi | sxema | A |

### 10.2 Veb-dizayn va CSS (8 dars · oldin: 10.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | CSS ni ulash | ① | style atributi, <style>, tashqi fayl | kod | A |
| 02 | Selektorlar: teg, sinf, id | ① | .class, #id, guruhlash | kod, interaktiv | A |
| 03 | Murakkab selektorlar | ③ | avlod, bola (>), qo'shni (+), umumiy qo'shni (~) | kod, interaktiv | A |
| 04 | Kaskad, meros va ustuvorlik | ③ | specificity, !important, qoidalar tartibi | jadval | A |
| 05 | Rang, shrift va matn xossalari | ① | color, font-*, text-* | kod | A |
| 06 | Box model | ② | margin, padding, border, width | sxema | A |
| 07 | Joylashuv | ③ | display, position, flexbox | kod, interaktiv | A |
| 08 | Moslashuvchan dizayn | ④ | media so'rovlar, mobil birinchi | kod |  |

### 11.1 Axborot xavfsizligi va shifrlash (7 dars · oldin: 9.1.1)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Axborot xavfsizligi | ① | konfidensiallik, yaxlitlik, foydalanuvchanlik; tahdid turlari | sxema | A |
| 02 | Zararli dasturlar va antiviruslar | ① | virus, qurt, troyan, ransomware; antivirus usullari | jadval | A |
| 03 | Autentifikatsiya | ② | parol, biometriya, ikki bosqichli tekshiruv | jadval | A |
| 04 | Klassik shifrlar | ② | Sezar va Vijener shifrlari, shifrlash va ochish | interaktiv | A |
| 05 | Simmetrik va asimmetrik shifrlash | ③ | kalit tushunchasi, ochiq va yopiq kalit, HTTPS | sxema | A |
| 06 | Elektron raqamli imzo | ② | ERI vazifasi, qanday ishlaydi | sxema | A |
| 07 | Zaxira nusxa | ① | zaxiralash strategiyasi, bulutga saqlash | matn |  |

### 11.2 Elektron hukumat va raqamli iqtisodiyot (5 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | Elektron hukumat | ① | tushuncha, maqsadlari, O'zbekistondagi tizimlar | matn | A |
| 02 | Davlat xizmatlari portallari | ① | my.gov.uz va boshqa xizmatlar | rasm | A |
| 03 | Raqamli iqtisodiyot va elektron to'lovlar | ① | elektron tijorat, to'lov tizimlari | matn | A |
| 04 | Elektron hujjat aylanishi | ② | elektron hujjat, ERI bilan imzolash | sxema | A |
| 05 | Shaxsga doir ma'lumotlar | ② | qonunchilik, ma'lumotlarni himoyalash | matn | A |

### 12.0 SMM, CMS, LMS, MOOC va Web-freelance (9 dars)

| № | Dars | Daraja | Mazmuni | Usullar | Belgi |
|---|---|---|---|---|---|
| 01 | SMM tushunchasi va platformalar | ① | ijtimoiy tarmoqlar, auditoriya, kontent turlari | jadval | A |
| 02 | Kontent rejasi va statistika | ② | post rejasi, faollik ko'rsatkichlari, maktab sahifasi | misol | A |
| 03 | CMS tushunchasi | ① | WordPress, Joomla, Drupal; sahifa, plagin, mavzu | jadval | A |
| 04 | CMS da sayt yuritish | ② | administrator paneli, sahifa va yangilik qo'shish | rasm | A |
| 05 | LMS tushunchasi | ① | Moodle, Google Classroom; kurs, topshiriq, baholash | jadval | A |
| 06 | LMS da kurs tashkil etish | ② | material, test, natijalar jurnali | rasm | A |
| 07 | MOOC platformalari | ① | Coursera, edX, Stepik, Khan Academy; sertifikat | jadval | A |
| 08 | Web-freelance | ① | Upwork, Fiverr, Kwork; portfolio, buyurtma, xavfsiz to'lov | jadval | A |
| 09 | Vaziyatga mos tizimni tanlash | ③ | maktab ehtiyojlarini CMS, SMM, LMS, MOOC ga moslashtirish | misol | A |

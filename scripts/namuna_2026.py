"""Namunaviy attestatsiya savollari (18.12, foydalanuvchi fayllari «Demo 2026 kuz», «Demo test», «ikkinchi darajali»).

Fayllarda faqat skrinshotlar (kalitsiz): savollar qo'lda o'qilgan va yechilgan; kod savollari shu skriptda bajarib
tekshiriladi (python, node). Rasm kerak savollar uchun skrinshotdan savol qismi kesib olinadi (app/static/img/namuna/).
Natija — app/content/namuna_2026.json; `flask namuna-yuklash` savollarni darslarga «tasdiqlanmagan» holda qo'shadi
(ekspert dars sahifasida tasdiqlaydi yoki o'chiradi).

    python scripts/namuna_2026.py <rasmlar papkasi>   # papkada a/, b/, c/ — docx dagi rasmlar tartib bilan (01.png …)
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "app" / "content" / "namuna_2026.json"
IMG = ROOT / "app" / "static" / "img" / "namuna"
V = ["1-variant", "2-variant", "3-variant", "4-variant"]       # variantlari rasmda bo'lgan savollar

# (id, dars, matn, variantlar, to'g'ri indeks, yechim qadamlari, qo'shimcha)
# qo'shimcha: img=True — skrinshotdan savol rasmi; code/lang — dastur kodi (tekshiriladi); d — qiyinlik
ITEMS = [
 ("a01", "6.2.1.07", "MS Excel. A1 = −4, B1 = 5, B2 = 6. =ЕСЛИ(И(A1+B2<A2*B1; A1*A2<0); A1*B2−15+A2; A1*B1+5−A2) formula natijasi −30 bo‘lishi uchun A2 katakka qaysi qiymat kiritilishi kerak?",
  ["7", "5", "8", "9"], 3, ["Shart rost bo‘lsa: A1*B2 − 15 + A2 = −24 − 15 + A2 = −30 → A2 = 9.", "Tekshirish: 2 < 9·5 va −4·9 < 0 — shart rost.", "Yolg‘on tarmoq: −20 + 5 − A2 = −30 → A2 = 15 (variantlarda yo‘q)."], {}),
 ("a02", "5.3.1b.05", "Python. Dastur natijasini toping.", ["63 12", "76 13", "75 13", "66 14"], None,
  ["Har aylanishda i % k, i % 2 ni tekshiring va s, k ni jadvalga yozing.", "k faqat i % k == 0 bo‘lganda oshadi.", "Oxirgi qiymatlarni chiqaring."],
  {"code": "s = 0\nk = 2\nfor i in range(1, 13):\n    if i % k == 0:\n        s += i\n        k += 1\n    elif i % 2 == 1:\n        s -= k\n    else:\n        s += 1\nprint(s, k)", "lang": "python"}),
 ("a03", "3.1.1.06", "p∧(q∨r) va (p∧q)∨(p∧r) ifodalari orasidagi munosabat qanday (distributivlik qonuni)?",
  ["Hech qachon teng emas", "Faqat p = 1 bo‘lganda teng", "Faqat q = r bo‘lganda teng", "Har doim teng kuchli"], 3,
  ["Distributivlik qonuni: p∧(q∨r) = (p∧q)∨(p∧r).", "Qonun barcha qiymatlarda bajariladi — ifodalar teng kuchli."], {}),
 ("a04", "4.2.3.02", "Robot belgilangan nuqtadan bayroqcha turgan katakkacha harakatni amalga oshirishi uchun to‘g‘ri algoritm yozilgan qatorni belgilang (qora chiziqlar — devor, robot devorga tekkanda keyingi amalni bajaradi).",
  ["repeat until: if path ahead → move forward, else → turn left", "repeat until: if path ahead → move forward, else → if path to the right → turn right",
   "repeat: if path to the left → turn left, else → move forward", "repeat: if path to the left → turn left, else → if path to the right → turn right"], 0,
  ["Robot yo‘lagi oxirigacha to‘g‘ri yuradi, devorga yetganda chapga buriladi.", "Burilishlar faqat chapga: o‘ng tomonga burish kerak emas.", "1-algoritm robotni bayroqqacha olib boradi."], {"img": True}),
 ("a05", "10.2.05", "Rasmda brauzer oynasidagi veb-sahifa ko‘rinishi va uning HTML kodi berilgan. HTML ga mos CSS kodni toping.", V, 3,
  ["Sarlavha foni och binafsha (#e6e6ff), matn to‘q ko‘k (#000066), shrift Georgia.", "Rasm o‘ngda (float: right), 95×140.", "4-variantdagi barcha xossalar mos."], {"img": True, "d": "hard"}),
 ("a06", "6.2.1.03", "MS Excel. D4 katakchasida =XABX1+B2 formula bor. Jadvaldagi ma’lumotlardan foydalanib D4 dagi natijani toping.",
  ["#ССЫЛКА! (#REF!)", "#ЧИСЛО! (#NUM!)", "#ИМЯ? (#NAME?)", "#ЗНАЧ! (#VALUE!)"], 2,
  ["Excel ustun nomi ko‘pi bilan 3 harf (XFD gacha): XABX — katak manzili emas.", "Tanilmagan nom — #ИМЯ? (#NAME?)."], {"img": True}),
 ("a07", "10.1.03", "<ol start=\"2\" type=\"a\"> ichida <b><i>…</i></b> va <li> teglari berilgan. Fragmentning brauzerdagi ko‘rinishi qaysi?", V, 0,
  ["<li> bo‘lmagan qatorlar (qalin/kursiv) raqamlanmaydi.", "type=\"a\" — kichik harflar, start=\"2\" — «b» dan boshlanadi.", "Bandlar: b, c, keyin d, e."], {"img": True}),
 ("a08", "1.2.2.06", "RGB tizimida har bir rang kanali 8 bit bilan kodlansa, bitta piksel necha bit (bayt) bilan ifodalanadi va necha xil rang hosil qilish mumkin?",
  ["32 bit, 4 bayt, 4 294 967 296 rang", "16 bit, 2 bayt, 65 536 rang", "24 bit, 3 bayt, 16 777 216 rang", "24 bit, 4 bayt, 16 777 216 rang"], 2,
  ["3 kanal × 8 bit = 24 bit = 3 bayt.", "Ranglar soni 2²⁴ = 16 777 216."], {}),
 ("a09", "3.1.1.03", "F = (A→B)∧(B→C)∧A. F = 1 bo‘lishi uchun A, B, C qiymatlari qanday bo‘lishi kerak?", ["1, 0, 1", "0, 1, 1", "1, 1, 1", "1, 1, 0"], 2,
  ["A = 1 bo‘lishi shart.", "A→B rost → B = 1; B→C rost → C = 1."], {}),
 ("a10", "1.2.1a.09", "101101₂ ni sakkizlik va o‘n oltilik sanoq sistemasiga o‘tkazing: 101101₂ = ?₈ = ?₁₆", ["45₈ = 2B₁₆", "55₈ = 2D₁₆", "65₈ = 2D₁₆", "50₈ = 5B₁₆"], 1,
  ["Triadalar: 101|101 → 5 5 → 55₈.", "Tetradalar: 0010|1101 → 2 D → 2D₁₆."], {}),
 ("a11", "1.1.02", "Qaysi ta’rif «axborot» tushunchasini «ma’lumot» va «bilim»dan aniq farqlab beradi?",
  ["Axborot — ma’lum bir manbadan qabul qiluvchi uchun mazmun kasb etadigan ma’lumotlar to‘plami", "Axborot — inson ongida shakllangan, tizimlashtirilgan nazariy qarashlar majmui",
   "Axborot — har qanday belgilar ketma-ketligi, tushunarliligi va foydaliligi muhim emas", "Axborot — kompyuter xotirasidagi har qanday raqamli fayllar majmui"], 0,
  ["Ma’lumot — qayd etilgan belgilar; bilim — tizimlashtirilgan tushunchalar.", "Axborot — qabul qiluvchi uchun mazmunga ega bo‘lgan ma’lumot."], {}),
 ("a12", "5.3.2.06", "JavaScript. Dastur natijasini aniqlang.", ["****a@gmail.com", "***********.com", "*****@gmail.com", "a***a@gmail.com"], None,
  ["name = \"aziza\", domen = \"@gmail.com\".", "first = \"a\", last = \"a\", covert = \"***\" (5 − 2 ta).", "Natija: a***a@gmail.com."],
  {"code": "let email = \"aziza@gmail.com\";\nlet at = email.indexOf(\"@\");\nlet name = email.substring(0, at);\nlet domen = email.substring(at);\nlet first = name.charAt(0);\nlet last = name.charAt(name.length - 1);\nlet covert = \"*\".repeat(name.length - 2);\nlet Nname = first.concat(covert, last);\nlet result = Nname.concat(domen);\nconsole.log(result);", "lang": "javascript"}),
 ("a13", "4.2.3.05", "Toshbaqa grafikasi asosida yaratilgan dastur natijasi rasmda (boshlang‘ich holat qizil strelka). Dasturga mos kodni toping.",
  ["REPEAT 4 [REPEAT 5 [FORWARD 50 LEFT 90] FORWARD 50 RIGHT 90]", "REPEAT 5 [REPEAT 4 [FORWARD 50 LEFT 90] FORWARD 50 RIGHT 45]",
   "REPEAT 4 [REPEAT 4 [FORWARD 50 LEFT 90] FORWARD 50 RIGHT 90]", "REPEAT 3 [REPEAT 4 [FORWARD 50 LEFT 90] FORWARD 50 RIGHT 95]"], 2,
  ["Ichki REPEAT 4 [FD 50 LT 90] — kvadrat.", "FD 50 RT 90 — keyingi kvadrat boshiga o‘tish; 4 marta — xoch shakli."], {"img": True, "d": "hard"}),
 ("a14", "9.1.1.04", "A) Kompyuterlar router orqali bog‘langan: router xabarni IP manzilga qarab kerakli tarmoqqa yo‘naltiradi. B) Kompyuterlar hub orqali bog‘langan: hub xabarni faqat B kompyuter ulangan portga uzatadi. Mulohazalar qiymatini toping.",
  ["A — rost, B — yolg‘on", "A — yolg‘on, B — yolg‘on", "A — rost, B — rost", "A — yolg‘on, B — rost"], 0,
  ["Router marshrutlaydi — A rost.", "Hub xabarni barcha portlarga tarqatadi — B yolg‘on."], {}),
 ("a15", "9.1.1.07", "Internet orqali 15 MB hajmdagi fayl 2 Mbit/s tezlikda uzatilmoqda. Faylni to‘liq yuklab olish uchun qancha vaqt ketadi?", ["60 soniya", "30 soniya", "7,5 soniya", "15 soniya"], 0,
  ["15 MB = 15 · 8 = 120 Mbit.", "t = 120 : 2 = 60 s."], {}),
 ("a16", "8.3.05", "Photoshop dasturida rasm a ga tahrirlash amallari qo‘llanilgandan so‘ng rasm b holatga keldi. Qanday uskunalar va amallar qo‘llanilgan?",
  ["Stamp tool — rang; Layer style → Frame — ramka; Ctrl+C — tasvir nusxasi", "Paint Bucket tool — rang; Layer style → Stroke — ramka; Alt + Move tool — tasvir nusxasi",
   "Fill tool — rang; Layer style → Line — ramka; Alt + Selection — tasvir nusxasi", "Color Picker tool — rang; Layer style → Shadow — ramka; Alt + Crop — tasvir nusxasi"], 1,
  ["Fon rangi — Paint Bucket (bo‘yoq chelagi).", "Ramka — Layer Style → Stroke.", "Alt bosib Move asbobi bilan sudrash — nusxa."], {"img": True}),
 ("a17", "6.1.07", "MS Word. Rasm va matn rasmdagidek joylashishi uchun Wrap Text buyrug‘ining qaysi parametri qo‘llanilgan (rasm uchun)?", ["Tight", "In Front of Text", "Behind Text", "Top and Bottom"], 2,
  ["Matn rasm ustida ko‘rinmoqda.", "Rasm matn ortida — Behind Text."], {"img": True}),
 ("a18", "10.1.06", "Berilgan HTML jadval fragmentining (rowspan bilan) brauzerdagi ko‘rinishi qaysi javobda to‘g‘ri?", V, 2,
  ["<th> — qalin va markazda.", "248 ikki qatorni, Rowling ikki qatorni birlashtiradi.", "3-variant mos."], {"img": True, "d": "hard"}),
 ("a19", "1.2.1a.09", "Mulohazalardan faqat bittasi yolg‘on: 1) 10000₂ = 16₁₀; 2) 20₈ = 16₁₀; 3) 10₁₆ = 10₁₀; 4) 1111₂ = F₁₆. Qaysi mulohaza yolg‘on?", ["2", "4", "3", "1"], 2,
  ["10000₂ = 16, 20₈ = 16, 1111₂ = 15 = F₁₆.", "10₁₆ = 16 ≠ 10 — 3-mulohaza yolg‘on."], {}),
 ("a20", "3.1.3.02", "Sxemada A, B, C kirishlariga A = 1, B = 0, C = 1 berilgan. Sxemaning Y chiqish qiymatini aniqlang (Y = (A∧B) ∨ (B∧C) ∨ (A∧C)).", ["Y = 1", "Y aniqlanmagan, chunki B = 0", "Y = 0", "−1"], 0,
  ["A∧B = 0, B∧C = 0, A∧C = 1.", "OR: 0 ∨ 0 ∨ 1 = 1."], {"img": True}),
 ("a21", "11.1.01", "«Maktab tarmog‘ida o‘quvchilarning zararli va keraksiz saytlarga kirishini cheklash, faqat ruxsat etilgan saytlarni ochishga imkon beruvchi hamda shubhali internet ulanishlarini bloklaydigan himoya tizimi o‘rnatildi.» Vaziyat qaysi atamaga mos?",
  ["VPN", "Antivirus", "Fayervol", "Proksi-server"], 2, ["Tarmoq ulanishlarini qoidalar bo‘yicha ruxsat etish va bloklash — fayervol (tarmoqlararo ekran)."], {}),
 ("a22", "6.3.03", "PowerPoint dasturida «Запись экрана» funksiyasi bilan ishlash ketma-ketligini ko‘rsating.", V, 2,
  ["Вставка → Запись экрана.", "Выбрать область — yoziladigan sohani tanlash, Звук — ovoz.", "Записать."], {"img": True}),
 ("a23", "9.2.2.01", "Brauzerda https://maktab.uz sayti ochildi, keyin foydalanuvchi havola orqali http://maktab-uz.info sahifasiga o‘tib shaxsiy ma’lumotlarni jo‘natdi. Qaysi mulohaza yolg‘on?",
  ["http orqali yuborilgan ma’lumotlar HTTPS dagidek shifrlangan ulanish orqali uzatilmaydi.", "Ikkinchi manzil birinchi saytning rasmiy sahifasi ekanini faqat nomi o‘xshashligi asosida aniq aytish mumkin.",
   "HTTPS mavjudligi ham saytning mutlaqo ishonchli ekanini kafolatlamaydi; u asosan ulanishning himoyalanganligini ta’minlaydi.", "Birinchi manzildagi https protokoli ma’lumotlarni shifrlangan kanal orqali uzatishni ta’minlaydi."], 1,
  ["Nomi o‘xshash domen — fishingning odatiy belgisi.", "Domen nomi o‘xshashligi rasmiylikni isbotlamaydi — 2-mulohaza yolg‘on."], {}),
 ("a24", "12.0.09", "Qaysi vaziyat tushunchalarning to‘g‘ri qo‘llanilganini ko‘rsatadi?",
  ["SMM — dasturlash muhiti; CMS — videokonferensiya platformasi", "CMS — ijtimoiy tarmoqlarda auditoriya bilan ishlash; SMM — sayt tarkibini boshqarish",
   "MOOC — faqat bitta tashkilot xodimlari uchun yopiq kurs; LMS — qidiruv tizimi", "LMS — o‘quv jarayonini boshqarish; CMS — web-kontentni boshqarish"], 3,
  ["LMS — Learning Management System, CMS — Content Management System."], {}),
 ("a25", "2.1.03", "Kompyuterning quyidagi qurilmalaridan qaysi biri markaziy protsessor (CPU) tarkibiga kirmaydi?", ["Registrlar", "Arifmetik-mantiqiy qurilma", "Boshqarish qurilmasi", "Operativ xotira"], 3,
  ["CPU tarkibi: ALU, boshqarish qurilmasi, registrlar (kesh).", "Operativ xotira — alohida qurilma."], {}),
 ("a26", "4.2.2.05", "Blok-sxema asosida A = 16, B = 36 kiritilganda algoritm qanday qiymat chiqaradi (A ≠ B bo‘lguncha kattasidan kichigi ayiriladi)?", ["144", "4", "20", "8"], 1,
  ["16, 36 → 16, 20 → 16, 4 → 12, 4 → 8, 4 → 4, 4.", "Bu EKUB algoritmi: EKUB(16, 36) = 4."], {"img": True}),
 ("a27", "5.2.07", "Scratch dasturi (rasmda) natijasini toping: repeat 6 [repeat 2 [move 80, turn 90], repeat 2 [move 40, turn 90], turn 60].", V, 0,
  ["Bir aylanish: 80, 80, 40, 40 — yopilmagan to‘rtburchak; oxirgi nuqta boshidan siljigan.", "turn 60 × 6 = 360° — 6 ta bo‘lak doira bo‘ylab joylashadi."], {"img": True, "d": "hard"}),
 ("a28", "10.2.04", ".box{color:red} .box p{color:blue} .box span{color:green} .box p+span{color:orange}. HTML: <div class=\"box\"><p>A</p><span>B</span></div>. A va B qanday rangda ko‘rinadi?",
  ["A — qizil, B — yashil", "A — ko‘k, B — yashil", "A — ko‘k, B — olovrang", "A — qizil, B — olovrang"], 2,
  ["A: .box p — ko‘k.", "B: .box p+span (1 sinf + 2 teg) .box span dan kuchliroq — olovrang."], {}),
 ("a29", "5.2.04", "Scratch. Dastur ishga tushirilib 875 kiritilgach, ans o‘zgaruvchisi qiymati nechiga teng bo‘ladi (y mod 10 = 0 bo‘lguncha: ans += y mod 10, y = floor(y/10))?", ["785", "20", "15", "5"], 1,
  ["y = 875: ans = 5, y = 87.", "ans = 12, y = 8; ans = 20, y = 0 — to‘xtaydi."], {"img": True}),
 ("a30", "4.2.1.05", "Algoritm nimani hisoblaydi? S := 0; FOR i := 1 TO n DO IF n MOD i = 0 THEN S := S + 1; OUTPUT S", ["n gacha bo‘lgan juft sonlar sonini", "n sonining raqamlari yig‘indisini", "n sonining bo‘luvchilari sonini", "n sonining faktorialini"], 2,
  ["n MOD i = 0 — i son n ning bo‘luvchisi.", "S har bo‘luvchida 1 ga oshadi — bo‘luvchilar soni."], {}),
 ("a31", "5.3.2.04", "JavaScript. Dastur natijasini aniqlang.", ["[6, 3, 2, 1, 4, 5]", "[1, 2, 30, 8, 10, 30]", "[1, 4, 30, 8, 5, 60]", "[2, 4, 6, 1, 3, 5]"], None,
  ["switch(true): birinchi rost case bajariladi.", "3 ga karrali — ×10, juft — ×2, qolgani o‘zi."],
  {"code": "let arr = [1, 2, 3, 4, 5, 6];\nlet natija = [];\nfor (let i = 0; i < arr.length; i++) {\n  let son = arr[i];\n  let qiymat;\n  switch (true) {\n    case son % 3 === 0:\n      qiymat = son * 10;\n      break;\n    case son % 2 === 0:\n      qiymat = son * 2;\n      break;\n    default:\n      qiymat = son;\n  }\n  natija[i] = qiymat;\n}\nconsole.log(natija);", "lang": "javascript"}),
 ("a32", "7.1.07", "Access. «teachers» jadvali (rasmda). SELECT TOP 3 * FROM teachers WHERE fullName LIKE \"*a*a*\" AND category <> \"assistant\"; Natija haqida qaysi fikr noto‘g‘ri?",
  ["Natijada «second category» bo‘lgan ustoz chiqmaydi", "Natijada faqat ayol o‘qituvchilar haqida ma’lumot hosil bo‘ladi", "Natijada «assistant» bo‘lgan ustoz chiqmaydi", "Natijada faqat erkak o‘qituvchilar haqida ma’lumot hosil bo‘ladi"], 3,
  ["Shartga mos birinchi 3 yozuv: G‘ulomova, Badalova, Kasimova.", "Uchalasi ham ayol — «faqat erkak» fikri noto‘g‘ri."], {"img": True}),
 ("a33", "6.1.06", "Word dasturida rasm 1 dagi jadval rasm 2 ko‘rinishiga keldi. Qanday o‘zgartirishlar qo‘llanilgan?",
  ["1-qator ajratilib Ctrl+B va Ctrl+E; so‘zlar Ctrl bosib 2 marta bosilib ajratilgan va «Заливка» bilan rang berilgan", "1-qator ajratilib Ctrl+B va Ctrl+J; so‘zlar Shift bosib ajratilgan va «Заливка» bilan rang berilgan",
   "1-qator ajratilib Ctrl+A va Ctrl+E; so‘zlar Alt bosib o‘ng tugma bilan ajratilgan va «Выделение цветом» bilan rang berilgan", "1-qator ajratilib Ctrl+G va Ctrl+E; so‘zlar Ctrl bosib ajratilgan va «Выделение цветом» bilan rang berilgan"], 0,
  ["Sarlavha qalin (Ctrl+B) va markazda (Ctrl+E).", "Bir nechta so‘zni ajratish — Ctrl bosib turib.", "Katak foni — Заливка."], {"img": True}),
 ("a34", "2.2.1.01", "Antivirus, MS Excel, drayverlar dasturi, brauzer, Photoshop — qaysilari tizimli, qaysilari amaliy dastur?",
  ["Barchasi amaliy dasturlar", "Tizimli: MS Excel, Photoshop; Amaliy: Antivirus, drayverlar", "Brauzer va Antivirus faqat tizimli, qolganlari amaliy emas", "Tizimli: Antivirus, drayverlar; Amaliy: MS Excel, Brauzer, Photoshop"], 3,
  ["Drayver va antivirus (xizmatchi dastur) — tizimli.", "Excel, brauzer, Photoshop — amaliy."], {}),
 ("a35", "7.1.07", "Access. «Book» jadvaliga rasmda berilgan so‘rov (BookSubject <> \"Novel\", BookStatus = \"Available\", Author Not Like \"*e*\") yozildi. Ekranga qaysi ma’lumotlar chiqadi?", V, 3,
  ["Novel emas va Available: His Dark Materials, LOTR, Harry Potter, Pride and Prejudice.", "Muallifda «e» bo‘lmaganlar: Philip Pullman, Rowling."], {"img": True, "d": "hard"}),

 ("b01", "5.2.01", "Scratch dasturida rasmda ko‘rsatilgan bo‘lim (tugma)ning vazifasi nima?", ["sahna uchun fon tanlash", "spraytni olib tashlash", "spraytni tanlash", "sahna uchun o‘rnatilgan fonni olib tashlash"], 0,
  ["Pastki o‘ngdagi tugma — «Choose a Backdrop» (fon tanlash)."], {"img": True}),
 ("b02", "6.2.1.04", "MS Excel. A1:A5 ga 1, 2, 3, 4, 5 va B1 ga =$A$1+A2 kiritilgan. B1 dagi formula B5 gacha avtoto‘ldirilsa, B5 qiymati?", ["6", "7", "1", "5"], 2,
  ["$A$1 — mutlaq (o‘zgarmaydi), A2 — nisbiy: B5 da A6 bo‘ladi.", "B5 = A1 + A6 = 1 + 0 = 1."], {}),
 ("b03", "6.1.03", "MS Word da matn qismining rangi, shrift o‘lchami, turi kabi formatini ko‘chirish uchun qaysi buyruq qo‘llaniladi?", ["Цвет выделения текста", "Формат по образцу", "Цвет текста", "Копировать"], 1,
  ["Formatni boshqa matnga o‘tkazish — «Формат по образцу» (cho‘tka)."], {}),
 ("b04", "2.2.1.02", "Operatsion tizimlar va ma’lumotlarni moslang: 1) Android 2) Windows 3) MS DOS 4) iOS. a) 1980-yillarda Microsoft disk OT, CLI; b) Apple Macintosh uchun grafik OT; c) Apple mobil OT (2007-yildan); d) Microsoft shaxsiy kompyuterlar uchun ko‘p masalali GUI OT; e) Linux asosidagi ochiq kodli mobil OT.",
  ["1 – b, 2 – c, 3 – a, 4 – e", "1 – a, 2 – d, 3 – e, 4 – c", "1 – e, 2 – d, 3 – a, 4 – c", "1 – c, 2 – a, 3 – d, 4 – b"], 2,
  ["Android — Linux asosida (e); Windows — d; MS DOS — a; iOS — c."], {}),
 ("b05", "3.1.1.04", "A = YOLG‘ON, B = ROST. Qaysi ifodalar bir xil qiymatga ega? 1) (B ∧ ¬B) ∧ A; 2) ¬(A ∨ B ∧ A); 3) (¬A ∧ B) ∨ (A ∧ B)", ["1, 2", "1, 3", "1, 2, 3", "2, 3"], 3,
  ["1) 0 ∧ 0 = 0.", "2) B∧A = 0, A ∨ 0 = 0, inkor — 1.", "3) 1 ∨ 0 = 1 — 2 va 3 teng."], {}),
 ("b06", "10.2.03", "CSS fragmentini ta’riflang: img{opacity:0.5;} img:hover{opacity:1;}",
  ["50% shaffoflikdagi rasm ustiga sichqoncha kelganda to‘liq ko‘rinadi (shaffofligi yo‘qoladi)", "rasm 0.5 sekundda shaffofligini 100% dan 50% gacha kamaytiradi",
   "rasm 0.5 sekundda shaffofligini 50% dan 100% gacha oshiradi", "100% ko‘rinadigan rasm ustiga sichqoncha kelganda 50% gacha xiralashadi"], 0,
  ["opacity: 0.5 — yarim shaffof.", ":hover — kursor ustida bo‘lganda opacity: 1."], {}),
 ("b07", "1.2.2.02", "Darslik 150 betdan iborat, har betda 32 satr, har satrda 64 belgi. Darslikning axborot hajmini toping (Kbayt).", ["360", "270", "330", "300"], 3,
  ["K = 150 · 32 · 64 = 307 200 belgi = 307 200 bayt.", "307 200 : 1024 = 300 Kbayt."], {}),
 ("b08", "3.1.1.02", "A = «Olma foydali», B = «Olma shirin». Qaysi ifoda «Olma ham foydali, ham shirin» natijasini beradi?", ["A ∧ ¬B", "A ∧ B", "A ∨ B", "¬A ∨ B"], 1,
  ["«Ham … ham …» — kon’yunksiya (∧)."], {}),
 ("b09", "3.1.1.01", "Qaysilari mulohaza bo‘la oladi? 1. Telefonni zaryadga ulang. 2. Suv 100°C da qaynaydi. 3. Har bir to‘g‘ri burchakli uchburchakning katetlari teng bo‘ladi.", ["1, 2, 3", "faqat 3", "1, 3", "2, 3"], 3,
  ["Mulohaza — rost yoki yolg‘on bo‘la oladigan darak gap.", "1 — buyruq; 2 rost, 3 yolg‘on mulohaza."], {}),
 ("b10", "5.2.07", "Scratch: repeat 3 [repeat 5 [move 100, turn 144], turn 120]. Mushukcha qanday shaklni chizadi?", V, 0,
  ["repeat 5 [move 100, turn 144] — besh qirrali yulduz.", "turn 120 × 3 — uchta yulduz."], {"img": True}),
 ("b11", "6.1.09", "MS Word: 1) abzasni belgilash uchun so‘z ustida 2 marta bosish; 2) Backspace kursordan o‘ngdagi belgini o‘chiradi; 3) ikki tomon bo‘yicha tekislash Ctrl+K; 4) Delete kursordan chapdagi belgini o‘chiradi. To‘g‘ri/noto‘g‘ri?",
  ["1 – to‘g‘ri, 2 – to‘g‘ri, 3 – to‘g‘ri, 4 – to‘g‘ri", "1 – to‘g‘ri, 2 – noto‘g‘ri, 3 – to‘g‘ri, 4 – noto‘g‘ri", "1 – noto‘g‘ri, 2 – noto‘g‘ri, 3 – noto‘g‘ri, 4 – noto‘g‘ri", "1 – noto‘g‘ri, 2 – to‘g‘ri, 3 – noto‘g‘ri, 4 – to‘g‘ri"], 2,
  ["2 marta bosish — so‘z, abzas — 3 marta.", "Backspace — chapdagi, Delete — o‘ngdagi belgi.", "Ikki tomonga tekislash — Ctrl+J."], {}),
 ("b12", "1.2.1b.01", "Sonlarni kamayish tartibida joylashtiring: 1) 10011100₂ 2) 222₈ 3) 148₁₀ 4) 9F₁₆", ["2, 4, 1, 3", "2, 1, 3, 4", "3, 2, 4, 1", "4, 1, 3, 2"], 3,
  ["10011100₂ = 156, 222₈ = 146, 9F₁₆ = 159.", "159 > 156 > 148 > 146 → 4, 1, 3, 2."], {}),
 ("b13", "9.1.2.03", "A kompyuterning IP manzili 192.168.10.45/24. U bilan bir tarmoqdagi B kompyuterning tarmoq maskasini toping.", ["255.255.255.224", "255.255.0.0", "255.255.255.128", "255.255.255.0"], 3,
  ["/24 — 24 ta bir: 255.255.255.0.", "Bir tarmoqdagi kompyuterlarning maskasi bir xil."], {}),
 ("b14", "5.3.1a.06", "Python. x qanday bo‘lganda dastur natijasi 12 bo‘ladi?", ["5", "−1", "2", "−3"], 3,
  ["b ≤ 10: uchala if ham bajariladi: x + 6 + 5 + 4 = x + 15.", "x + 15 = 12 → x = −3."],
  {"code": "x = int(input(\"x=\"))\na = 7\nb = 8\nif b <= 10:\n    if a > 0:\n        x = x + 6\n    if a >= 5:\n        x = x + 5\n    if a < 10:\n        x = x + 4\nelif b >= 5:\n    x = x + 3\nprint(x)", "lang": "python", "stdin": "-3", "want": "12"}),
 ("b15", "10.1.03", "HTML. Tartiblanmagan ro‘yxat hosil qilish uchun qaysi teg ishlatiladi?", ["<list>", "<dl>", "<ul>", "<ol>"], 2, ["<ul> — unordered list (belgili), <ol> — tartiblangan."], {}),
 ("b16", "10.1.09", "Rasmdagi ko‘rinish qaysi HTML kod bilan hosil bo‘ladi?",
  ["<p style=\"font-size:24px; text-align:justify\">About London</p><p style=\"font-size:20px\">London is the capital of <a href=\"england.html\">England.</a></p>",
   "<p style=\"font-size:20px; text-align:justify\">About London</p><p style=\"font-size:24px\">London is the capital of <a src=\"england.html\">England.</a></p>",
   "<p style=\"font-size:20px; text-align:left\">About London</p><p style=\"font-size:20px\">London is the capital of <a href=\"england.html\">England.</a></p>",
   "<p style=\"font-size:24px; text-align:right\">About London</p><p style=\"font-size:24px\">London is the capital of <a src=\"england.html\">England.</a></p>"], 0,
  ["Sarlavha matni kattaroq (24px), chapda.", "Havola — href (src emas)."], {"img": True}),
 ("b17", "9.2.2.02", "Firibgarlar telefon qo‘ng‘iroqlari orqali shaxsiy ma’lumotlarni olishga urinishadi. Bu qanday ataladi?", ["Farming (pharming)", "Smishing (SMiShing)", "Vishing (vishing)", "Rutkit (rootkit)"], 2,
  ["Voice + phishing = vishing; SMS orqali — smishing."], {}),
 ("b18", "2.2.2.03", "Fayl C:\\Program Files\\PostgreSQL\\school.sql. Moslang: 1) C: 2) Program Files 3) PostgreSQL 4) school.sql; a) joriy katalog b) diskning bosh katalogi c) fayl nomi d) bosh katalog osti e) faylning xususiy nomi",
  ["1–b, 2–a, 3–d, 4–e", "1–b, 2–d, 3–e, 4–c", "1–b, 2–d, 3–a, 4–c", "1–a, 2–b, 3–d, 4–e"], 2,
  ["C: — bosh katalog; Program Files — uning osti.", "PostgreSQL — fayl turgan joriy katalog; school.sql — fayl nomi."], {}),
 ("b19", "8.1.02", "1) JPEG, PNG, TIFF — grafik formatlar. 2) RGB da (255, 255, 255) — oq rang. 3) Barcha GIF fayllar animatsion. 4) HSB (HSV) — rang to‘yinganligi va qiymatini anglatib, nomi uch komponent bosh harflaridan olingan. To‘g‘ri/noto‘g‘ri?",
  ["1 – to‘g‘ri, 2 – to‘g‘ri, 3 – noto‘g‘ri, 4 – noto‘g‘ri", "1 – noto‘g‘ri, 2 – to‘g‘ri, 3 – to‘g‘ri, 4 – noto‘g‘ri", "1 – to‘g‘ri, 2 – to‘g‘ri, 3 – noto‘g‘ri, 4 – to‘g‘ri", "1 – noto‘g‘ri, 2 – noto‘g‘ri, 3 – to‘g‘ri, 4 – noto‘g‘ri"], 2,
  ["GIF statik ham bo‘ladi — 3 noto‘g‘ri.", "HSB: Hue, Saturation, Brightness — 4 to‘g‘ri."], {}),
 ("b20", "5.3.2.05", "JavaScript. n = 5 kiritilganda dastur qanday natija chiqaradi? (if ichida i = 3 — tenglashtirish!)", ["13", "6", "10", "14"], 1,
  ["i = 1: s = 1 + 5 = 6; if (i = 3) — i ga 3 beriladi, qiymat rost → continue.", "i++ → 4, n-- → 4: 4 < 4 yolg‘on — sikl tugaydi; s = 6."],
  {"code": "var n = 5;\nvar s = 1;\nfor (var i = 1; i < n; i++, n--) {\n  s = s + n;\n  if (i = 3) {\n    continue;\n  }\n  s = s + i;\n}\nconsole.log(s);", "lang": "javascript"}),
 ("b21", "7.1.07", "«teachers» jadvali (rasmda). SELECT * FROM teachers WHERE NOT salary > 6600000 LIMIT 3; Natijada full_name qiymatlari qanday?",
  ["Akbarov Botir / Rahimov Farhod / Jamilov Valijon", "Akbarov Botir / Rahimov Farhod / Qurbonova Kamola", "Ashurov Umid / Usmonova Xadicha / Rasulov Begzod", "Ashurov Umid / Usmonova Xadicha / Qurbonova Kamola"], 1,
  ["NOT salary > 6600000 — maosh ≤ 6 600 000.", "Tartib bo‘yicha birinchi 3 tasi: Akbarov (6,2 mln), Rahimov (5,2 mln), Qurbonova (6,6 mln)."], {"img": True}),
 ("b22", "5.3.1b.05", "Python. Dastur natijasini aniqlang.", ["0 1 1 2 3 4", "1 1 2 3 0 4", "2 1 1 0 3 4", "0 4 1 3 1 2"], None,
  ["Juft i — a[x] (boshidan), toq i — a[y] (oxiridan).", "2, 1, 1, 0, 3, 4."],
  {"code": "a = [2, 1, 3, 4, 0, 1]\nx = 0\ny = len(a) - 1\nfor i in range(len(a)):\n    if i % 2 < 1:\n        print(a[x], end=' ')\n        x += 1\n    else:\n        print(a[y], end=' ')\n        y -= 1", "lang": "python"}),
 ("b23", "1.2.1b.02", "Javlon 6 lik sanoq sistemasida eng katta uch xonali va eng kichik uch xonali sonlarni qo‘shdi. Yig‘indi o‘nlikda nechaga teng?", ["254", "248", "251", "260"], 2,
  ["555₆ = 5·36 + 5·6 + 5 = 215.", "100₆ = 36; 215 + 36 = 251."], {}),
 ("b24", "8.2.05", "Paint.NET uskunalari va vazifalarini moslang (rasmda): 1) to‘rtburchak belgi 2) lasso belgi 3) doira belgi 4) qirqish belgi; a) oval belgilash b) belgilangan sohani qirqib olish c) to‘g‘ri to‘rtburchak belgilash d) lasso e) sehrli tayoqcha",
  ["1 – e, 2 – b, 3 – a, 4 – d", "1 – d, 2 – e, 3 – b, 4 – c", "1 – c, 2 – d, 3 – a, 4 – b", "1 – c, 2 – e, 3 – d, 4 – a"], 2,
  ["Rectangle Select — c, Lasso — d, Ellipse Select — a, Crop to Selection — b."], {"img": True}),
 ("b25", "6.2.1.14", "MS Excel. A1:A6 va B2:B6 bloklaridagi sonlardan eng kichigining chapdan 2-raqamini aniqlaydigan formula?",
  ["=ЛЕВСИМВ(МИН(A1:B6); 2)", "=ЛЕВСИМВ(МИН(A1:A6; B2:B6); 2)", "=ПСТР(МИН(A1:B6); 2; 1)", "=ПСТР(МИН(A1:A6; B2:B6); 2; 1)"], 3,
  ["Ikki blok — МИН(A1:A6; B2:B6).", "2-belgining o‘zi — ПСТР(…; 2; 1) (ЛЕВСИМВ 2 ta belgini oladi)."], {}),
 ("b26", "4.2.2.04", "Blok-sxemaga qarab qaysi ifoda hisoblanayotganini toping (P = 1, i = 2; i ≤ 10 bo‘lguncha P = P·i, i = i + 2).",
  ["[2; 10] oraliqdagi juft sonlar ko‘paytmasini chop etadi", "[2; 10] oraliqdagi natural sonlar ko‘paytmasini chop etadi", "[1; 10) oraliqdagi natural sonlar ko‘paytmasini chop etadi", "[2; 10] oraliqdagi juft sonlar yig‘indisini chop etadi"], 0,
  ["i: 2, 4, 6, 8, 10 — juft sonlar.", "P = P · i — ko‘paytma."], {"img": True}),
 ("b27", "12.0.01", "1) Telegram sinxron ishlay olmaydi, bir vaqtda faqat bitta qurilmada ishlatish mumkin. 2) SMM mutaxassisi — ijtimoiy media marketingni yurituvchi shaxs. 3) Maqsadli loyiha uchun yaratilgan sahifa, videorolik yoki tasvir brend deb ataladi. Faqat «Rost» mulohazalar?",
  ["2 va 3", "faqat 2", "faqat 3", "1 va 3"], 1,
  ["Telegram ko‘p qurilmada sinxron — 1 yolg‘on.", "Brend — mahsulot/kompaniya obro‘si va belgisi — 3 yolg‘on."], {}),
 ("b28", "4.2.1.02", "Laylo ikki butun son ko‘paytmasini hisoblash algoritmini tuzdi, biroq u hech qaysi sonlar jufti uchun to‘g‘ri natija bermayapti. Algoritmning qaysi xossasi bajarilmayapti?", ["natijaviylik", "ommaviylik", "diskretlilik", "aniqlilik"], 0,
  ["Natijaviylik — algoritm to‘g‘ri natijaga olib kelishi."], {}),
 ("b29", "2.1.05", "… – kompyuter hujjatdagi belgilarni harflar, raqamlar, belgilar va so‘zlar deb aniqlashi va tushunishiga imkon beruvchi qurilma.",
  ["Magnitli siyoh belgisini o‘qish qurilmasi", "Belgini optik o‘quvchi qurilma (OMR)", "Shtrixkod rider", "Belgini optik aniqlash qurilmasi (OCR)"], 3,
  ["OCR — Optical Character Recognition (matnni tanish).", "OMR — belgilarni (test varaqlari) o‘qish."], {}),
 ("b30", "10.1.06", "<table><tr><td>7</td><td>8</td><td>6</td><td rowspan=\"2\">16</td></tr><tr><td colspan=\"2\">18</td><td>9</td></tr></table>. Birlashtirilmagan kataklardagi sonlar yig‘indisini barcha kataklar soniga ko‘paytiring.", ["204", "156", "170", "180"], 3,
  ["Kataklar: 4 + 2 = 6 ta.", "Birlashtirilmaganlar: 7 + 8 + 6 + 9 = 30.", "30 · 6 = 180."], {}),
 ("b31", "1.2.2.02", "Matnli faylda 2048 belgi bor, UTF-16 kodlashda saqlanadi. Fayl hajmi necha Kbayt?", ["5 Kbayt", "2 Kbayt", "4 Kbayt", "3 Kbayt"], 2,
  ["UTF-16 — 2 bayt/belgi: 2048 · 2 = 4096 bayt.", "4096 : 1024 = 4 Kbayt."], {}),
 ("b32", "5.3.2.03", "JavaScript. Dastur natijasini toping.", ["14", "12", "10", "16"], None,
  ["a + b · c = 8 + 6 = 14.", "a % b = 8 % 3 = 2; 14 − 2 = 12."],
  {"code": "let a = 8;\nlet b = 3;\nlet c = 2;\nlet natija = (a + b * c) - (a % b);\nconsole.log(natija);", "lang": "javascript"}),
 ("b33", "6.3.04", "7 slaydli taqdimotda 1-slaydga «Split» o‘tish effekti qo‘llandi. Vazifa: effektni barcha slaydlarga qo‘llash va har 2 soniyada slaydlar avtomatik almashishi. Timing bo‘limi qanday sozlanib Apply To All tanlanadi?",
  ["After ahamiyatsiz; Duration: 02.00; On Mouse Click tanlangan", "After tanlangan, vaqti 00:02.00; On Mouse Click tanlanmagan", "After va Duration ahamiyatsiz; faqat On Mouse Click tanlanmagan", "After tanlanmagan; Duration: 02.00; On Mouse Click tanlangan"], 1,
  ["Avtomatik almashish — After: 00:02.00.", "Duration — effekt davomiyligi, almashish vaqti emas.", "Faqat avtomatik bo‘lsin — On Mouse Click o‘chiriladi."], {"img": True}),
 ("b34", "5.2.03", "Sprayt x = 0, y = 0, yo‘nalish 90. Skript: agar x ≠ 30 bo‘lsa: change x by 0, change y by 20, move 10. Skript bir marta va yana 3 marta ishga tushirilsa, x va y nechaga teng bo‘ladi?",
  ["x = 30, y = 80", "x = 0, y = 80", "x = 30, y = 60", "x = 0, y = 20"], 2,
  ["Har ishga tushirish: y + 20, x + 10.", "3-ishdan keyin x = 30 — 4-ishda shart yolg‘on: x = 30, y = 60."], {"img": True}),
 ("b35", "11.1.01", "Masofadan foydalanilayotgan kompyuterga tashqi resurslar (masalan, internet) dan foydalanib xavfsiz va shifrlangan ulanishni ta’minlaydigan texnologiya?",
  ["DNS (Domain Name System)", "HTTPS (HyperText Transfer Protocol Secure)", "IPTV (Internet Protocol Television)", "VPN (Virtual Private Network)"], 3,
  ["VPN — ommaviy tarmoq ustida shifrlangan virtual xususiy kanal."], {}),
 ("b36", "1.1.02", "Qaysi qatorda axborot berilgan?", ["Agar internet bo‘lsa, ma’lumot topish oson bo‘ladi.", "Monitor ekrani ko‘k rangda yondi.", "Yangi kompyuter olsam yaxshi bo‘lardi.", "Kompyuter juda tez ishlashi kerak."], 1,
  ["Axborot — voqelik haqidagi aniq xabar.", "Faqat 2-qator sodir bo‘lgan fakt haqida xabar beradi."], {}),
 ("b37", "4.2.3.03", "Toshbaqa grafikasi natijasi rasmda (zinapoya, boshlang‘ich holat — qizil strelka). Dasturga mos kodni toping.",
  ["REPEAT 20 [FORWARD 10 LEFT 90]", "REPEAT 20 [RIGHT 90 BACKWARD 10 LEFT 90 BACKWARD 10]", "REPEAT 20 [FORWARD 10 RIGHT 90 FORWARD 10 LEFT 90]", "REPEAT 20 [FORWARD 10 RIGHT 90]"], 2,
  ["Bir pog‘ona: yuqoriga 10, o‘ngga burilib 10, yana yuqoriga qaytish.", "FD 10 RT 90 FD 10 LT 90 — 20 marta."], {"img": True}),
 ("b38", "6.3.04", "Animatsiya turlariga mos javoblarni tanlang (rasmda): 1) yashil 2) sariq 3) qizil effektlar 4) chiziqlar; a) выход b) пути перемещения c) вход d) выделение",
  ["1-c; 2-b; 3-a; 4-d", "1-a; 2-b; 3-c; 4-d", "1-a; 2-d; 3-b; 4-c", "1-c; 2-d; 3-a; 4-b"], 3,
  ["Yashil — kirish, sariq — ajratish, qizil — chiqish, chiziqlar — harakat yo‘llari."], {"img": True}),
 ("b39", "7.1.02", "Ma’lumotlar bazasining qaysi turida ma’lumotlar qator va ustunlar kesishmasidan hosil bo‘lgan kataklarda saqlanadi?", ["obyektga yo‘naltirilgan", "relyatsion", "ierarxik", "tarmoqli"], 1,
  ["Relyatsion model — jadvallar (qator va ustunlar)."], {}),
 ("b40", "10.1.07", "Onlayn shakldagi Parol maydoni 8–16 belgidan iborat bo‘lishi va kamida 1 raqam va 1 harf bo‘lishi kerak. Qanday validatsiya turi mos?",
  ["Uzunlik tekshiruvi + Muvofiqlik tekshiruvi", "Mavjudlik tekshiruvi + Tekshiruv raqami", "Tur tekshiruvi + Qidiruv tekshiruvi", "Diapazon tekshiruvi + Qidirishni aniqlashtirish"], 0,
  ["8–16 belgi — uzunlik tekshiruvi.", "Raqam va harf bo‘lishi — format (muvofiqlik) tekshiruvi."], {}),

 ("c01", "1.1.01", "… – kompyuter va kommunikatsion texnologiyalar yordamida axborotni katta tezlikda izlash, to‘plash, saqlash, qayta ishlash va uzatish usullarini o‘rgatuvchi fan.",
  ["Kibernetika", "Kriptografiya", "Axborot texnologiyalari", "Informatika"], 3,
  ["Axborotni kompyuter yordamida qayta ishlash usullarini o‘rganuvchi fan — informatika."], {}),
 ("c02", "1.2.2.02", "Kitob 200 betdan iborat, har betda 64 satr, har satrda 72 belgi. O‘quvchi 512 bayt/daqiqa tezlik bilan o‘qisa, butun kitobni o‘qishga qancha vaqt sarflaydi?", ["30 soat", "28 soat 30 daqiqa", "33 soat", "31 soat 30 daqiqa"], 0,
  ["200 · 64 · 72 = 921 600 bayt.", "921 600 : 512 = 1800 daqiqa = 30 soat."], {}),
 ("c03", "1.2.1a.04", "(1011; 10010] oraliqdagi barcha toq sonlar yig‘indisini hisoblang (sonlar 2 lik sanoq sistemasida).", ["110011", "101111", "101001", "101101"], 3,
  ["(11; 18] oraliq: toqlari 13, 15, 17.", "13 + 15 + 17 = 45 = 101101₂."], {}),
 ("c04", "1.2.1a.09", "Uch sonning o‘rta arifmetigini 10 lik sanoq sistemasida toping: 1) 256₈ 2) 10101001₂ 3) B3₁₆", ["174", "169", "171", "177"], 0,
  ["256₈ = 174, 10101001₂ = 169, B3₁₆ = 179.", "(174 + 169 + 179) : 3 = 174."], {"izoh": "Asl faylda 2-son 11101001₂ (233) yozilgan — bunda javob variantlarda yo‘q; 10101001₂ ga tuzatildi."}),
 ("c05", "1.2.3.06", "Dengiz mayog‘idagi 4 ta lampaning har biri 3 xil rangda yonadi. Mayoq ko‘pi bilan necha xil xabar yetkaza oladi?", ["100 xil", "43 xil", "81 xil", "64 xil"], 2,
  ["Har lampa — 3 holat, 4 lampa: 3⁴ = 81."], {}),
 ("c06", "2.1.04", "A) Bir qatlamli DVD ning sig‘imi odatda 4,7 GB. B) SSD disklar HDD ga qaraganda tezroq va kamroq quvvat talab qiladi. Mulohazalar qiymati?",
  ["A – rost, B – rost", "A – yolg‘on, B – yolg‘on", "A – yolg‘on, B – rost", "A – rost, B – yolg‘on"], 0, ["DVD-5 — 4,7 GB.", "SSD — harakatlanuvchi qismsiz: tez va tejamkor."], {}),
 ("c07", "2.2.2.05", "*o??.d?? maskasiga mos keladigan fayl nomini toping.", ["world.doc", "around.dxt", "loady.dot", "password.doc"], 3,
  ["Nom «o» va undan keyin aynan 2 belgi bilan tugashi kerak, kengaytma «d» + 2 belgi.", "password: …o + «rd» — mos."], {}),
 ("c08", "3.1.1.07", "¬(A ∨ B) ∨ ¬C ga teng kuchli mulohazani toping.", ["(A ∧ B) ∨ C", "(¬A ∧ ¬B) ∨ ¬C", "A ∨ B ∧ C", "¬A ∨ ¬B ∧ ¬C"], 1,
  ["De Morgan: ¬(A ∨ B) = ¬A ∧ ¬B."], {}),
 ("c09", "3.1.2.04", "x mulohaza uchun rostlik jadvali berilgan (¬A, ¬B, ¬C, x): (0,1,0,0), (1,1,0,0), (0,1,1,0). Qaysi ifoda mos keladi?", ["¬A ∧ (B ∨ ¬C)", "¬A → B ∨ ¬C", "¬A ∧ ¬B → C", "A ↔ ¬B ∧ C"], 0,
  ["Qatorlarda A, B, C ni tiklang: (1,0,1), (0,0,1), (1,0,0).", "Har variantni uchala qatorda hisoblang — faqat 1-variant hammasida 0."], {"izoh": "Asl savolda 1-variant qavssiz yozilgan (¬A ∩ B ∪ ¬C) — ustuvorlik bo‘yicha qavs qo‘yildi."}),
 ("c10", "3.1.1.09", "Doris Keyning qizlari Judi, Ayris va Linda — qo‘shiqchilik, balet va kinoda. Ular Parij, Rim va Chikagoda yashaydi. 1) Judi Parijda yashamaydi, Linda Rimda emas; 2) Parijdagi ayol kinoda tushmaydi; 3) Rimdagi ayol qo‘shiqchi; 4) Linda baletga qiziqmaydi. Ayris qayerda yashaydi va kasbi nima?",
  ["Parijda, balet raqqosasi", "Rimda, qo‘shiqchi", "Chikagoda, kino aktrisasi", "Parijda, qo‘shiqchi"], 0,
  ["Parij — kino emas, qo‘shiqchi Rimda → Parij — balet.", "Linda baletda emas, Rimda emas → Chikago; Judi → Rim.", "Ayris — Parij, balet."], {"d": "hard"}),
 ("c11", "3.1.3.02", "Mantiqiy sxemaning qiymati A va B ning nechta holatida «Rost» bo‘ladi? (Y = ¬(A∧B) ∧ (¬A ∨ A∧B) ∧ ¬(A∨B))", ["2 ta", "1 ta", "3 ta", "4 ta"], 1,
  ["¬(A ∨ B) = 1 faqat A = B = 0 da.", "Shu holatda qolgan ikki qism ham 1 — jami 1 holat."], {"img": True, "d": "hard"}),
 ("c12", "4.1.2.04", "Rasmda shaharlarni bog‘lovchi yo‘nalishli yo‘llar. A dan K ga E shahridan o‘tmasdan nechta turli yo‘l bor?", ["42", "36", "33", "30"], 2,
  ["Har shaharga kiruvchi yo‘llar sonini yozing (E chiqarilgan): B=1, C=1, D=3, F=5, G=6, H=11.", "K = H orqali 3 yo‘l (I, J, to‘g‘ri): 11 · 3 = 33."], {"img": True, "d": "hard"}),
 ("c13", "4.1.1.01", "… – haqiqatda mavjud bo‘lgan, kuzatuv jarayoni va subyekt e’tibori qaratilgan narsa, jarayon, hodisa.", ["Model", "Algoritm", "Obyekt", "Mantiq"], 2,
  ["O‘rganilayotgan narsa yoki hodisa — obyekt; uning soddalashtirilgan o‘rinbosari — model."], {}),
 ("c14", "4.2.2.05", "n qanday bo‘lganda blok-sxema (a = 0, b = 1; b < n bo‘lguncha c = a + b, a = b, b = c; so‘ng b == n ?) «YES» chiqaradi?", ["34", "43", "22", "14"], 0,
  ["b ketma-ketligi Fibonachchi: 1, 1, 2, 3, 5, 8, 13, 21, 34 …", "n Fibonachchi soni bo‘lsa — YES: 34."], {"img": True}),
 ("c15", "5.2.02", "Scratch: repeat 3 [move 25], turn 90, move 50. Yo‘nalish 90, x = 50, y = 0. turn 90 bloki «when clicked» dan keyinga ko‘chirildi. Dastur ishlagach koordinatalarning musbat ayirmasi?", ["50", "25", "125", "175"], 3,
  ["Avval turn 90: yo‘nalish pastga (180).", "3 · 25 + 50 = 125 pastga: x = 50, y = −125.", "50 − (−125) = 175."], {"img": True}),
 ("c16", "5.3.1b.06", "Python. n ga ketma-ket 5, 15 va 25 kiritildi. Har biri uchun dastur natijasini toping.", ["Y, Y, N", "N, Y, Y", "Y, N, N", "N, N, N"], 2,
  ["Dastur √n gacha bo‘luvchi qidiradi: topilmasa — Y (tub son).", "5 — tub (Y), 15 = 3·5 (N), 25 = 5·5 (N)."],
  {"code": "from math import sqrt\nn = int(input(\"n=\"))\nchk = False\nq = int(sqrt(n))\nfor i in range(2, q+1):\n    if (n % i == 0):\n        chk = True\n        break\nif (chk == False):\n    print(\"Y\")\nelse:\n    print(\"N\")", "lang": "python", "runs": [["5", "Y"], ["15", "N"], ["25", "N"]]}),
 ("c17", "5.3.1a.06", "Python. x = 0 bo‘lganda dastur natijasi qanday bo‘ladi?", ["8", "4", "5", "7"], 2,
  ["a ≤ 10: b ≤ 0 yolg‘on, a ≥ 5 rost → x + 5.", "Natija 5."],
  {"code": "x = int(input(\"x=\"))\na = 7\nb = 8\nif a <= 10:\n    if b <= 0:\n        x = x + 6\n    elif a >= 5:\n        x = x + 5\n    else:\n        x = x + 4\nelif a >= 5:\n    x = x + 3\nprint(x)", "lang": "python", "stdin": "0", "want": "5"}),
 ("c18", "5.3.2.06", "JavaScript. n = 5 kiritilganda dastur qanday natija chiqaradi?", ["6", "14", "10", "13"], 3,
  ["i=1, n=5: s = 6, keyin s = 7.", "i=2, n=4: s = 11, keyin s = 13.", "i=3, n=3: 3 < 3 yolg‘on — s = 13."],
  {"code": "var n = 5;\nvar s = 1;\nfor (var i = 1; i < n; i++, n--) {\n  s = s + n;\n  if (i == 3) {\n    continue;\n  }\n  s = s + i;\n}\nconsole.log(s);", "lang": "javascript"}),
 ("c19", "5.3.2.07", "JavaScript. Dastur bajarilgach qanday natija chiqadi?", ["130", "125", "133", "138"], None,
  ["my_fun(8, 6): 6 > 8 yolg‘on → 2·8 + 6 = 22.", "my_fun(5): m = 5 (standart), 5 > 5 yolg‘on → 15.", "4·22 + 3·15 = 133."],
  {"code": "function my_fun(n, m = 5) {\n  var a = 0;\n  if (m > n) {\n    a = 3 * m + n;\n  } else {\n    a = 2 * n + m;\n  }\n  return a;\n}\nvar x = my_fun(8, 6);\nvar y = my_fun(5);\nvar z = 4 * x + 3 * y;\nconsole.log(z);", "lang": "javascript"}),
 ("c20", "6.1.02", "Farhod «locomotive» so‘zini Word da yozdi, natija «Locomotive». U qanday harakat qilgan?",
  ["1-harfda Alt bosib turdi, qolganlarida CapsLock yoqilgan", "1-harfdan boshqa harflarda Shift bosib turdi", "1-harfda Shift bosib turdi, keyin Shift qo‘yib yuborib qolgan harflarni yozdi", "1-harfda Shift bosib turdi, qolganlarida CapsLock yoqilgan"], 2,
  ["Faqat birinchi harf katta — u Shift bilan yozilgan.", "CapsLock yoqilsa qolgan harflar ham katta bo‘lardi."], {}),
 ("c21", "6.2.1.14", "C1: =СЦЕПИТЬ(ПСТР(A1;4;6); ЛЕВСИМВ(ПРАВСИМВ(B1;4);2)). A1 = «Serquyosh», B1 = «Respublika». Natija?", ["yoshlik", "erkalik", "uyli", "quyoshli"], 3,
  ["ПСТР(«Serquyosh»; 4; 6) = «quyosh».", "ПРАВСИМВ(«Respublika»; 4) = «lika», ЛЕВСИМВ(…; 2) = «li».", "Natija: quyoshli."], {}),
 ("c22", "6.2.1.07", "C2: =ЕСЛИ(B2<=150000; B2−10%*B2; ЕСЛИ(B2<=200000; B2−20%*B2; B2−30%*B2)) C6 gacha nusxalandi. Narxlar: 160 000, 155 000, 140 000, 210 000, 200 000. Eng kam va eng ko‘p to‘lov farqi?",
  ["27000 so‘m", "31000 so‘m", "25000 so‘m", "36000 so‘m"], 3,
  ["To‘lovlar: 128 000, 124 000, 126 000, 147 000, 160 000.", "160 000 − 124 000 = 36 000."], {"img": True}),
 ("c23", "6.2.2.03", "Ustunli diagrammada fermer xo‘jaliklarida ekilgan bug‘doy (Navruz 180, Istiqlol 85, Hamkor 85). Qaysi doiraviy diagrammada bug‘doy ulushi to‘g‘ri?", V, 1,
  ["Jami 350: 180 : 350 ≈ 52 %, 85 : 350 ≈ 24 %.", "52 %, 24 %, 24 % — 2-variant."], {"img": True}),
 ("c24", "6.3.06", "7 slaydli taqdimot; Farhod 3-slaydda: Shift+F5 → PageDown 3 marta → Home → PageUp 2 marta. Qaysi slaydlarni ko‘rgan?",
  ["1, 3, 4, 5 va 6-slaydlar", "3, 4, 5, 6 va 7-slaydlar", "barcha slaydlar", "1, 2, 3 va 4-slaydlar"], 0,
  ["Shift+F5 — joriy (3) slayddan: 3.", "PageDown ×3: 4, 5, 6; Home: 1; PageUp — 1 dan oldinga o‘tmaydi."], {}),
 ("c25", "7.1.07", "«students» jadvaliga rasmdagi so‘rov (Like \"*M*M*\" YOKI gender <> \"F\" va address Not In (\"Tashkent\", \"Fergana\")) bajarildi. Natijada bahor va yoz oylarida tug‘ilganlar soni?", ["3 ta", "4 ta", "1 ta", "2 ta"], 1,
  ["1-shart: Musayeva, Islomova, Hakimov; 2-shart: Rustamov, Mardonov, Hakimov, Akmalov.", "Bahor-yoz: Musayeva (avg), Islomova (iyun), Hakimov (iyul), Rustamov (mart) — 4."], {"img": True, "d": "hard"}),
 ("c26", "7.1.08", "«market» jadvali (rasmda). SELECT product_name, price, region FROM market WHERE NOT region='Uzbekistan' AND unit>35 ORDER BY price DESC; Natijani toping.", V, 1,
  ["NOT faqat region shartiga: O‘zbekiston emas va unit > 35.", "Pineapple 42000, Lemon 29000, Carrot 8000 (narx kamayishi bo‘yicha)."], {"img": True}),
 ("c27", "7.1.09", "Musobaqa: students, teachers va group jadvallari bog‘langan (rasmda). So‘rovdan (student_id In (1; 4), category <> 'oliy') keyin o‘quvchilarni qaysi ustoz olib borgani chiqadi?",
  ["Bahodirov Nodir va Kilichov Bobur", "faqat Kilichov Bobur", "faqat Zayniyev Ibrohim", "Inoyatov Ilhom va Zayniyev Ibrohim"], 1,
  ["1 va 4-o‘quvchilar — 1-guruh (Alpha).", "Alpha ustozi — 4 (Kilichov Bobur, birinchi toifa)."], {"img": True, "d": "hard"}),
 ("c28", "8.2.02", "Farhod to‘g‘ri to‘rtburchak (Rectangle) tanladi; chiziqlari ko‘k, ichi qizil bo‘lgan kvadrat chizildi. Qanday chizgan?",
  ["Color1 — ko‘k, Color2 — qizil; Alt bosib turgan", "Color1 — qizil, Color2 — ko‘k; Shift bosib turgan", "Color1 — qizil, Color2 — ko‘k; Alt bosib turgan", "Color1 — ko‘k, Color2 — qizil; Shift bosib turgan"], 3,
  ["Chegara — asosiy rang (Color1), to‘ldirish — ikkinchi rang (Color2).", "Kvadrat — Shift bosib chiziladi."], {"img": True}),
 ("c29", "9.2.2.03", "Eng xavfsiz parol(lar): 1) 12345678 2) P@ssw0rd 3) H#pt8?_9 4) qwerty", ["faqat 3", "1 va 4", "1 va 3", "faqat 2"], 0,
  ["P@ssw0rd — mashhur so‘zning o‘zgartirilgani (lug‘atda bor).", "H#pt8?_9 — tasodifiy, turli belgilar."], {}),
 ("c30", "9.1.2.04", "A: 192.0.2.100/24, B: 192.0.2.50/24. 1) bitta tarmoqda; 2) tarmoqda 256 ta IP manzil; 3) A ning bitli ko‘rinishi …00000010.00110010; 4) B ning tarmoq manzili 192.0.2.0; 5) to‘g‘ridan ulanish uchun router kerak. Faqat rost mulohazalar?",
  ["1, 2, 4", "2, 3, 4", "2, 4, 5", "1, 3, 5"], 0,
  ["/24 — birinchi 3 oktet bir xil: bitta tarmoq, 2⁸ = 256 manzil, tarmoq manzili 192.0.2.0.", "00110010 = 50 — bu B; bir tarmoqda router kerak emas."], {}),
 ("c31", "10.1.09", "<p style=\"font-size:20px;\">About London</p><p style=\"font-size:24px; text-align:center\">London is the capital of <a href=\"england.html\">England.</a></p> — ko‘rinishini toping.", V, 3,
  ["1-abzas — 20px, chapda.", "2-abzas — 24px, markazda, havola bilan."], {"img": True}),
 ("c32", "10.1.06", "Jadval (width 350px): 1-qator: 25 (69px), 27 (20%, rowspan 2), 36, 41 (73px), 37 (rowspan 2); 2-qator: 32, 44 (colspan 2). Uzunligi teng kataklar soni a, birlashtirilgan kataklar soni b. a + b?", ["8", "6", "7", "5"], 2,
  ["20% = 70px; qolgan 350 − 69 − 70 − 73 = 138 → 36 va 37 ustunlari 69px dan.", "69px kataklar: 25, 36, 37, 32 → a = 4.", "Birlashtirilgan: 27, 37, 44 → b = 3; a + b = 7."], {"img": True, "d": "hard"}),
 ("c33", "10.2.07", "Natija rasmda: sarlavha yonida kichik kitob rasmi, abzas chapida katta rasm. HTML: <h1><img class=\"n2 p1\" …>…</h1><p><img class=\"n1 p2\" …>…</p>. Mos CSS?", V, 2,
  ["n1 — katta rasm (95×140), n2 — kichik (30×40).", "p1 — sarlavha yonida o‘ngga (float: right, margin-right: 300px), p2 — chapda (float: left).", "3-variant."], {"img": True, "d": "hard"}),
 ("c34", "9.2.2.01", "Brauzer adres satrida sariq rang paydo bo‘ldi. Sababi?",
  ["Sayt sertifikati normal tekshiruvdan o‘tgan va to‘liq xavfsiz", "Sayt sertifikati yoki uni bergan markazning haqiqiyligini tekshirish imkonsiz", "Sayt sertifikati eskirgan, haqiqiy emas yoki xato", "Sayt faqat mobil qurilmalarda ishlaydi"], 1,
  ["Yashil — ishonchli, qizil — xato/eskirgan sertifikat.", "Sariq — sertifikatni tekshirib bo‘lmaydi (ogohlantirish)."], {}),
]


def run(lang: str, code: str, stdin: str = "") -> str:
    if lang == "python":
        import re
        cmd = [sys.executable, "-I", "-c", re.sub(r"input\([^)]*\)", "input()", code)]     # so'rov matni chiqmasin
    else:
        cmd = ["node", "-e", code.replace("Number(prompt('n='))", stdin or "0")]
    out = subprocess.run(cmd, input=stdin, capture_output=True, text=True, encoding="utf-8", timeout=20)
    if out.returncode:
        raise RuntimeError(out.stderr)
    return out.stdout.strip()


def norm(s: str) -> str:
    return " ".join(s.replace("[ ", "[").replace(" ]", "]").replace("−", "-").split())


def check(item) -> int:
    """Kodli savol: dasturni bajarib to'g'ri variant topiladi va berilgan indeks bilan solishtiriladi."""
    iid, _l, _t, opts, key, _s, ex = item
    if "runs" in ex:
        got = ", ".join(run(ex["lang"], ex["code"], i) for i, _w in ex["runs"])
        assert all(run(ex["lang"], ex["code"], i) == w for i, w in ex["runs"]), iid
        k = [norm(o) for o in opts].index(norm(got))
    elif "stdin" in ex:
        assert run(ex["lang"], ex["code"], ex["stdin"]) == ex["want"], iid
        k = key
    else:
        got = norm(run(ex["lang"], ex["code"]))
        k = next(i for i, o in enumerate(opts) if norm(o).rstrip(";") == got)
    assert key is None or key == k, (iid, key, k)
    return k


def crop(src: Path, out: Path, part: str) -> None:
    """Skrinshotdan savol qismi: sarlavha (fan nomi, taymer) va pastki tugmalarsiz."""
    import pymupdf
    pix = pymupdf.Pixmap(str(src))
    w, h = pix.width, pix.height
    s = w / 970
    top, bottom = (int(118 * s), h - int(95 * s)) if part == "c" else (int(88 * s), h - int(58 * s))
    doc = pymupdf.open(str(src))
    page = doc[0]
    k = page.rect.width / w                       # PNG sahifasi nuqtalarda (DPI), kesish — piksellarda
    clip = pymupdf.Rect(0, top * k, page.rect.width, bottom * k)
    page.get_pixmap(clip=clip, matrix=pymupdf.Matrix(1 / k, 1 / k)).save(str(out))


def main(argv):
    src = Path(argv[0]) if argv else None
    IMG.mkdir(parents=True, exist_ok=True)
    out = []
    for item in ITEMS:
        iid, lesson, text, opts, key, steps, ex = item
        if "code" in ex:
            key = check(item)
        data = {"options": opts}
        if "code" in ex:
            data.update(format="kod", code=ex["code"], lang=ex["lang"])
        if ex.get("img"):
            name = f"{iid}.png"
            if src is not None:
                crop(src / iid[0] / f"{iid[1:]}.png", IMG / name, iid[0])
            assert (IMG / name).exists(), name
            data.update(format="rasm", image={"src": f"img/namuna/{name}", "alt": "Savol rasmi"})
        out.append({"id": iid, "dars": lesson, "text": text, "data": data, "answer": {"keys": [key]},
                    "difficulty": ex.get("d", "medium"), "qadamlar": steps,
                    "explanation": " ".join(steps) + (f" ({ex['izoh']})" if ex.get("izoh") else ""),
                    "manba": {"a": "Demo 2026 kuz", "b": "Demo test", "c": "Ikkinchi darajali"}[iid[0]]})
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(OUT.name, len(out), "savol;", sum(1 for x in out if "image" in x["data"]), "rasmli;",
          sum(1 for x in out if "code" in x["data"]), "kodli (tekshirildi)")


if __name__ == "__main__":
    main(sys.argv[1:])

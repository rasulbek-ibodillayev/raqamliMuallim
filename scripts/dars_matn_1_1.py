"""1.1 Informatika va axborot olami — dars matni (20.12). Har dars: tushuncha → sxema/jadval → misol → attestatsiyada diqqat.
Turlar nazariyasidan o'tgan bloklar (kalit so'zlar, olimlar, birliklar jadvali) shu matndan keyin keladi — takrorlanmaydi."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Informatika nimani o‘rganadi", """
**Informatika** — axborotni kompyuter va aloqa vositalari yordamida izlash, to‘plash, saqlash, qayta ishlash va uzatish usullarini o‘rganuvchi fan. Uning markazida ikki narsa turadi: **axborot** (fanning obyekti) va **kompyuter** (asosiy quroli).

Atama fransuzcha «informatique» so‘zidan olingan: u **information** (axborot) va **automatique** (avtomatika) so‘zlarining qo‘shilishidan hosil bo‘lgan, ya’ni «axborotni avtomatik qayta ishlash» degan ma’noni beradi. Ingliz tilida so‘zlashuvchi mamlakatlarda bu fan **computer science** deb ataladi.
"""),
    MM("Informatikaning tarkibi", """
flowchart TD
  I["Informatika"] --> H["Hardware<br/>texnik ta’minot"]
  I --> S["Software<br/>dasturiy ta’minot"]
  I --> B["Brainware<br/>aqliy ta’minot"]
  H --> H1["protsessor, xotira,<br/>klaviatura, monitor"]
  S --> S1["operatsion tizim,<br/>amaliy dasturlar"]
  B --> B1["algoritmlar, usullar,<br/>bilim"]
""", "Informatika uch qismdan iborat: texnik, dasturiy va aqliy ta’minot, har biriga misollar bilan"),
    T("Yaqin atamalar: fan, texnologiya, boshqaruv", """
Attestatsiyada uchta atama ko‘pincha birga beriladi. Ularni ta’rifning **turkumi** bo‘yicha ajrating:

- **Informatika** — fan: axborot bilan ishlash usullarini o‘rganadi.
- **Axborot texnologiyasi** — usullar va vositalar majmui: axborot bilan amalda ishlash jarayoni.
- **Kibernetika** — boshqarish haqidagi fan: tirik organizmlar, mashinalar va jamiyatda boshqaruv va aloqaning umumiy qonuniyatlarini o‘rganadi. Asoschisi — amerikalik olim **Norbert Viner** (1948-yilda «Kibernetika» kitobi chop etilgan).

Kibernetika so‘zi yunoncha «kybernetes» — «boshqaruvchi, rul tutuvchi» so‘zidan olingan. Shuning uchun ta’rifda **boshqarish** so‘zi bo‘lsa, javob deyarli har doim kibernetika bo‘ladi.
"""),
    T("Misol: ta’rifdan atamani topish", """
Savol: «Inson faoliyatining turli sohalarida axborotni qayta ishlashda qo‘llaniladigan usullar va texnik vositalar majmui — bu …»

1. Ta’rifning turkumini toping: «usullar va vositalar **majmui**» — bu fan emas, jarayon va vositalar to‘plami.
2. «Boshqarish» so‘zi yo‘q — demak kibernetika emas.
3. «Fan» so‘zi yo‘q — demak informatika emas.
4. Javob: **axborot texnologiyasi**.
"""),
    C("Attestatsiyada diqqat", """
Variantlardagi ta’riflar bir-biriga juda o‘xshash yoziladi: ularning hammasida «axborotni to‘plash, saqlash, qayta ishlash» so‘zlari bor. Bu umumiy so‘zlarga qaramang — farq faqat **fan / majmui / boshqarish** so‘zlarida. «Sezgi organlari orqali avtomatik tahlil» kabi aralash ta’riflar — chalg‘ituvchi variant.
"""),
]

D02 = [
    T("Ma’lumot, axborot va bilim", """
Kundalik tilda bu so‘zlar sinonim kabi ishlatiladi, informatikada esa ular farqlanadi:

- **Ma’lumot** — biror shaklda qayd etilgan faktlar, belgilar, signallar (masalan, jadvaldagi sonlar).
- **Axborot** — ma’lumotdan inson (yoki qurilma) uchun yangi va tushunarli bo‘lgan mazmun. Bir xil ma’lumot bir kishiga axborot beradi, boshqasiga — yo‘q (masalan, notanish tildagi matn).
- **Bilim** — tekshirilgan, tizimlashtirilgan va amalda qo‘llash mumkin bo‘lgan axborot.

Qisqasi: ma’lumot → (tushunilsa) axborot → (tizimlashtirilsa) bilim.
"""),
    TB("Axborotni turlarga ajratish", ["Belgi", "Turlari", "Misol"], [
        ["Qabul qilinishi (sezgi a’zosi)", "ko‘rish, eshitish, hid, ta’m, teri sezgisi", "inson axborotning ~90% ini ko‘rish, ~9% ini eshitish orqali oladi"],
        ["Tasvirlanish shakli", "matnli, sonli, grafik, tovushli, video", "kitob, jadval, chizma, musiqa, film"],
        ["Uzatilishi (signal)", "uzluksiz (analog) va uzlukli (diskret)", "termometr ustuni — analog; raqamli soat — diskret"],
        ["Ahamiyati / sohasi", "ommaviy, maxsus, shaxsiy; ilmiy, ijtimoiy-siyosiy, maishiy", "yangiliklar — ommaviy, tibbiy karta — shaxsiy"],
    ]),
    T("Ilmiy axborot va boshqa turlar", """
**Ilmiy axborot** — tabiat, jamiyat va tafakkurning obyektiv qonuniyatlarini ifodalovchi, mantiqiy asoslangan axborot. U kuzatish va tajriba natijasida olinadi va tekshirilishi mumkin.

Variantlarda unga o‘xshatib quyidagilar beriladi: «faoliyat natijasida to‘plangan» (bu — tajriba yoki bilim), «ommaviy axborot vositalarida e’lon qilingan» (ommaviy axborot), «kompyuter xotirasidagi ma’lumotlar» (ma’lumot). Ilmiy axborotning kalit so‘zi — **obyektiv qonuniyatlar**.
"""),
    TB("Axborot xossalari: qachon buziladi", ["Xossa", "Ma’nosi", "Buzilishiga misol"], [
        ["To‘liqlik", "qaror qabul qilish uchun yetarli", "dars jadvalida xona raqami yo‘q"],
        ["Ishonchlilik", "haqiqiy holatni buzmay aks ettiradi", "termometr 2 °C ko‘proq ko‘rsatadi"],
        ["Dolzarblik", "vaqtida olingan, eskirmagan", "kechagi ob-havo ma’lumoti"],
        ["Foydalilik (qimmatlilik)", "qo‘yilgan vazifani hal qilishga yordam beradi", "matematika masalasiga tarix ma’lumoti"],
        ["Aniqlik", "obyektga yaqinlik darajasi", "«shaharda ko‘p odam yashaydi»"],
        ["Tushunarlilik", "qabul qiluvchi tilida ifodalangan", "yapon tilidagi yo‘riqnoma"],
    ]),
    C("Attestatsiyada diqqat", """
Foiz bilan beriladigan savollarda raqamlarni almashtirmang: **ko‘rish — ~90%**, **eshitish — ~9%**, qolgan sezgi a’zolari — ~1%. «Uzatilishi bo‘yicha necha tur?» degan savolga javob — **2** (uzluksiz va uzlukli).
"""),
]

D03 = [
    T("Axborot jarayonlari", """
Axborot ustida bajariladigan har qanday harakat **axborot jarayoni** deyiladi. Asosiy jarayonlar to‘rtta:

1. **To‘plash (yig‘ish)** — axborotni olish: o‘lchash, kuzatish, so‘rov o‘tkazish.
2. **Saqlash** — axborotni tashuvchida keyinroq foydalanish uchun qoldirish: daftar, flesh-xotira, bulutli disk, diktofon yozuvi.
3. **Qayta ishlash** — axborotdan yangi axborot olish (hisoblash, xulosa chiqarish) yoki uning shaklini o‘zgartirish (tarjima, kodlash, saralash).
4. **Uzatish** — axborotni manbadan qabul qiluvchiga yetkazish: qo‘ng‘iroq, xat, elektron pochta.

Ba’zi darsliklarda ularga **izlash** va **himoyalash** ham qo‘shiladi.
"""),
    MM("Axborotni uzatish sxemasi", """
flowchart TD
  M["Manba"] --> K["Kodlovchi"] --> A["Aloqa kanali"] --> D["Dekodlovchi"] --> Q["Qabul qiluvchi"]
  S["Shovqin<br/>(xalaqit)"] -.-> A
""", "Axborot uzatish sxemasi: manba, kodlovchi, aloqa kanali, dekodlovchi, qabul qiluvchi; kanalga shovqin ta’sir qiladi"),
    T("Sxemani misolda o‘qish", """
Telefon orqali suhbatda: **manba** — gapirayotgan kishi, **kodlovchi** — telefon mikrofoni (ovozni elektr signaliga aylantiradi), **aloqa kanali** — mobil tarmoq, **dekodlovchi** — eshituvchining telefoni (signalni ovozga aylantiradi), **qabul qiluvchi** — tinglovchi. Shovqin — aloqaning uzilishi, tovushning buzilishi.

Bu sxemani 1948-yilda **Klod Shennon** taklif qilgan; u axborot nazariyasining asoschisi hisoblanadi.
"""),
    T("Misol: jarayonni aniqlash", """
«Laborant har kuni namunalarning haroratini o‘lchab, jurnalga yozadi.» Bu yerda ikki harakat bor: o‘lchash (to‘plash) va yozish (saqlash). Savolda qaysi harakat so‘ralayotganiga qarang: «Laborant nima qilmoqda — ma’lumotni qayerdan oladi?» — **to‘plash**; «Natijalar nima uchun jurnalga yoziladi?» — **saqlash**.
"""),
    C("Attestatsiyada diqqat", """
Javobni **fe’l** hal qiladi: o‘lchadi, so‘radi — to‘plash; yozib oldi, arxivladi — saqlash; hisobladi, tarjima qildi, saraladi — qayta ishlash; yubordi, aytdi, ko‘rsatdi — uzatish. «Diktofonga yozib oldi» — bu **saqlash**, garchi tovush eshitilgan bo‘lsa ham.
"""),
]

D04 = [
    T("Kod va kodlash", """
**Kod** — axborotni ifodalash uchun ishlatiladigan belgilar tizimi va ularni qo‘llash qoidasi. **Kodlash** — axborotni bir belgilar tizimidan boshqasiga o‘tkazish, **dekodlash** — teskari jarayon.

Hayotdagi misollar: Morze alifbosi (nuqta va tire), yo‘l belgilari, shtrix-kod, nota yozuvi. Kompyuter esa barcha axborotni **ikkilik kod** — faqat **0** va **1** dan iborat ketma-ketlik bilan saqlaydi, chunki elektron sxemada ikki holatni (tok bor / yo‘q) ajratish eng ishonchli.
"""),
    TB("Belgilar jadvallari", ["Jadval", "Bir belgi", "Belgilar soni", "Izoh"], [
        ["ASCII (asosiy)", "7 bit", "2⁷ = 128", "lotin harflari, raqamlar, tinish belgilari"],
        ["ASCII (kengaytirilgan)", "8 bit = 1 bayt", "2⁸ = 256", "qo‘shimcha 128 o‘ringa milliy harflar"],
        ["Unicode (UTF-16)", "16 bit = 2 bayt", "2¹⁶ = 65 536", "dunyodagi deyarli barcha yozuvlar"],
    ]),
    T("ASCII va Unicode", """
**ASCII** — «American Standard Code for Information Interchange» (axborot almashinuvi uchun Amerika standart kodi). Unda har bir belgiga son mos qo‘yilgan: «A» — 65, «B» — 66, …, «a» — 97, «0» raqami — 48. Attestatsiya hisoblarida ASCII da bir belgi **8 bit (1 bayt)** deb olinadi.

**Unicode** dunyoning barcha alifbolarini bitta jadvalda birlashtirish uchun yaratilgan. Testlarda Unicode da bir belgi **16 bit (2 bayt)** deb hisoblanadi. Demak, bir xil matn Unicode da ASCII ga qaraganda 2 marta ko‘p joy egallaydi.
"""),
    SB("python", """
belgi = "A"
kod = ord(belgi)          # belgining kodi
print(belgi, "→", kod)
print("ikkilik:", bin(kod)[2:].zfill(8))
print(chr(97), chr(98), chr(99))   # kod → belgi
""", "Belgi va uning kodi", "Boshqa harflarni yozib ko‘ring: katta va kichik harf kodlari 32 ga farq qiladi."),
    C("Attestatsiyada diqqat", """
ASCII kengaytmasidagi so‘zlar o‘xshash variantlar bilan almashtiriladi: to‘g‘risi — **Information Interchange**, «International» yoki «Internet» emas. Bir belgi: ASCII — **8 bit**, Unicode — **16 bit**.
"""),
]

D05 = [
    T("Axborotning o‘lchov birliklari", """
Axborotning eng kichik o‘lchov birligi — **bit** (inglizcha «binary digit» — ikkilik raqam): u bitta 0 yoki 1 ni saqlaydi. 8 bit **1 bayt** ni tashkil qiladi — bitta ASCII belgisi shuncha joy egallaydi.

Bundan kattaroq birliklar har biri oldingisidan **1024 marta** (2¹⁰) katta: kilobayt, megabayt, gigabayt, terabayt, petabayt.
"""),
    MM("Birliklar zinapoyasi", """
flowchart TD
  TB["1 Tbayt"] -- "× 1024" --> GB["1024 Gbayt"]
  GB -- "× 1024" --> MB["1024² Mbayt"]
  MB -- "× 1024" --> KB["1024³ Kbayt"]
  KB -- "× 1024" --> B["1024⁴ bayt"]
  B -- "× 8" --> bit["8 · 1024⁴ bit"]
""", "Birliklar zinapoyasi: 1 Tbayt = 1024 Gbayt, har pastki pog‘ona 1024 marta ko‘p, baytdan bitga 8 marta"),
    T("O‘tkazish qoidasi", """
- Katta birlikdan **kichigiga** tushsangiz — **ko‘paytirasiz** (har pog‘onada ×1024, baytdan bitga ×8).
- Kichik birlikdan **kattasiga** chiqsangiz — **bo‘lasiz**.

**Misol.** 3 Kbayt necha bit?
1. 3 Kbayt = 3 · 1024 = 3072 bayt.
2. 3072 bayt = 3072 · 8 = **24 576 bit**.

**Misol.** 2¹⁵ bit necha Kbayt? 2¹⁵ bit = 2¹⁵ : 2³ = 2¹² bayt = 2¹² : 2¹⁰ = **4 Kbayt**. Ikkining darajalari bilan ishlash hisobni ancha tezlashtiradi: 1 Kbayt = 2¹³ bit, 1 Mbayt = 2²³ bit.
"""),
    SB("python", """
kbayt = 3
bayt = kbayt * 1024      # pastga tushdik — ko‘paytiramiz
bit = bayt * 8
print(kbayt, "Kbayt =", bayt, "bayt =", bit, "bit")

bit = 2 ** 15
print(bit, "bit =", bit // 8, "bayt =", bit // 8 // 1024, "Kbayt")   # yuqoriga — bo‘lamiz
""", "Birliklarni o‘tkazish", "Sonlarni o‘zgartiring va natijani avval o‘zingiz hisoblab, keyin solishtiring."),
    C("Attestatsiyada diqqat", """
«Xato yozilgan tenglikni toping» savollarida ko‘pincha birliklar **teskari** yoziladi: «1 Gbayt = 1024 Tbayt» — xato (to‘g‘risi: 1 Tbayt = 1024 Gbayt). Tekshirish oson: tenglikning chap tomonidagi birlik katta bo‘lsa, o‘ngdagi son kichik birlikda bo‘lishi kerak. Attestatsiyada 1 Kbayt = **1024** bayt (1000 emas).
"""),
]

D06 = [
    T("Teng ehtimolli hodisalar va bit", """
Agar hodisaning **N** ta teng ehtimolli natijasi bo‘lsa va ulardan qaysi biri ro‘y bergani ma’lum bo‘lsa, olingan axborot miqdori **i** quyidagi formuladan topiladi (Xartli formulasi):

**N = 2ⁱ**

Masalan, tanga tashlashda 2 ta natija (gerb yoki raqam): 2 = 2¹, demak natija haqidagi xabar **1 bit** axborot beradi. 8 ta eshikdan bittasi ochiq: 8 = 2³ — **3 bit**.
"""),
    T("N ikkining darajasi bo‘lmasa", """
Ko‘pincha N ikkining darajasi bo‘lmaydi (30 sportchi, 50 o‘quvchi). Savolda «**kamida** necha bit kerak?» deyiladi: N dan **katta yoki teng** bo‘lgan eng kichik 2 ning darajasini toping.

**Misol.** 30 ta sportchidan birining raqamini kodlash uchun: 2⁴ = 16 — yetmaydi, 2⁵ = 32 ≥ 30 — yetadi. Javob: **5 bit**.

**Teskari savol.** «Xabar 6 bit axborot beradi. Nechta variant bo‘lgan?» — N = 2⁶ = **64**.
"""),
    T("Alifbo yondashuvi: matnning axborot hajmi", """
Matn uchun ham shu formula ishlatiladi. Alifboda **N** ta belgi bo‘lsa, bitta belgi **i** bit axborot olib yuradi (N = 2ⁱ). **K** ta belgidan iborat matnning hajmi:

**I = K · i**

**Misol.** Alifbo 64 belgidan iborat: 64 = 2⁶, bitta belgi — 6 bit. 100 belgili xabar hajmi: 100 · 6 = **600 bit** = 75 bayt.
"""),
    SB("python", """
import math
N = 30                         # variantlar (hodisalar) soni
i = math.ceil(math.log2(N))    # kamida necha bit
print(N, "ta variant uchun kamida", i, "bit kerak, chunki 2 **", i, "=", 2 ** i)
""", "Kamida necha bit", "N ni o‘zgartiring: 32, 33, 64, 100. Javob qachon bittaga oshishini kuzating."),
    C("Attestatsiyada diqqat", """
«Kamida necha bit» savolida N ni 2 ning darajasiga **yuqoriga** yaxlitlang (30 → 32 → 5 bit), pastga emas. «Nechta variant» savolida esa shunchaki 2 ni darajaga ko‘taring. 2 ning darajalarini yod biling: 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024.
"""),
]

D07 = [
    T("Jamiyat taraqqiyotining bosqichlari", """
Jamiyat qaysi resurs asosida rivojlanayotganiga qarab bosqichlarga ajratiladi. **Axborotlashgan jamiyat** — ishlovchilarning ko‘pchiligi axborotni yaratish, saqlash, qayta ishlash va sotish bilan band bo‘lgan, asosiy mahsulot esa **axborot va bilim** bo‘lgan jamiyat.
"""),
    TB("Jamiyat turlarini taqqoslash", ["Jamiyat", "Asosiy resurs", "Ko‘pchilik band bo‘lgan soha", "Asosiy mahsulot"], [
        ["Agrar", "yer", "qishloq xo‘jaligi", "oziq-ovqat"],
        ["Industrial (sanoat)", "energiya, xomashyo", "zavod va fabrikalar", "sanoat mollari"],
        ["Axborotlashgan", "axborot va bilim", "axborot bilan ishlash, xizmat ko‘rsatish", "axborot, bilim, xizmatlar"],
    ]),
    T("Axborot inqiloblari", """
Axborot bilan ishlash usuli tubdan o‘zgargan davrlar **axborot inqiloblari** deyiladi. Odatda to‘rttasi ajratiladi:

1. **Yozuvning** paydo bo‘lishi — axborotni avlodlarga yetkazish imkoni.
2. **Kitob bosishning** ixtiro qilinishi (XV asr o‘rtasi, Iogann Gutenberg) — axborotning ommaviy tarqalishi.
3. **Elektr** va elektr aloqasi (XIX asr oxiri: telegraf, telefon, radio) — axborotni masofaga tez uzatish.
4. **Mikroprotsessor** texnikasi va shaxsiy kompyuterlar (XX asrning 70-yillari) — axborotni avtomatik qayta ishlash; uning davomi — Internet.
"""),
    T("Axborot madaniyati va xavfsizlik", """
Axborotlashgan jamiyatda har bir kishidan **axborot madaniyati** talab qilinadi: kerakli axborotni izlay olish, uning ishonchliligini baholash, qonuniy va odob bilan foydalanish.

Bu bilan birga yangi xavflar ham paydo bo‘ladi: shaxsiy ma’lumotlarning sizib chiqishi, yolg‘on xabarlar, kiberjinoyatlar. Ulardan himoyalanish — **axborot xavfsizligi** sohasining vazifasi. O‘zbekistonda raqamli iqtisodiyotni rivojlantirish «Raqamli O‘zbekiston — 2030» strategiyasida belgilangan.
"""),
    C("Attestatsiyada diqqat", """
Jamiyat turini **band aholi** va **asosiy mahsulot** bo‘yicha aniqlang: zavod va fabrikalar — industrial, qishloq xo‘jaligi — agrar, axborot bilan ishlash — axborotlashgan jamiyat. «Axborotni izlash, baholash va qo‘llash ko‘nikmasi» — bu **axborot madaniyati** (axborot xavfsizligi emas).
"""),
]

if __name__ == "__main__":
    yoz("1.1", [("1.1.01", D01), ("1.1.02", D02), ("1.1.03", D03), ("1.1.04", D04),
                ("1.1.05", D05), ("1.1.06", D06), ("1.1.07", D07)])

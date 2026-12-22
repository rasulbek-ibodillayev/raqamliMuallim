"""2.1 Kompyuterning texnik ta'minoti — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Fon Neyman tamoyillari", """
Zamonaviy kompyuterlarning aksariyati 1945-yilda **Jon fon Neyman** ta’riflagan tamoyillar asosida quriladi:

1. **Ikkilik kodlash** — barcha ma’lumotlar va buyruqlar 0 va 1 bilan ifodalanadi.
2. **Dastur bilan boshqarish** — kompyuter xotirada saqlangan dastur buyruqlarini ketma-ket bajaradi.
3. **Xotirada saqlanadigan dastur** — dastur ma’lumotlar bilan **birga, bitta xotirada** saqlanadi.
4. **Manzillilik** — xotira raqamlangan katakchalardan iborat, har biriga manzil orqali murojaat qilinadi.
"""),
    MM("Fon Neyman arxitekturasi", """
flowchart TD
  K["Kiritish qurilmalari"] --> X["Xotira<br/>(dastur + ma’lumotlar)"]
  X --> CH["Chiqarish qurilmalari"]
  subgraph P["Markaziy protsessor"]
    AMQ["Arifmetik-mantiqiy qurilma"]
    BQ["Boshqaruv qurilmasi"]
  end
  X <--> AMQ
  BQ -.-> X
  BQ -.-> K
  BQ -.-> CH
""", "Fon Neyman arxitekturasi: markaziy protsessor (arifmetik-mantiqiy va boshqaruv qurilmasi), xotira, kiritish va chiqarish qurilmalari; boshqaruv qurilmasi hammasini boshqaradi"),
    T("Asosiy bloklar", """
- **Arifmetik-mantiqiy qurilma (AMQ)** — arifmetik va mantiqiy amallarni bajaradi.
- **Boshqaruv qurilmasi (BQ)** — buyruqlarni xotiradan olib, barcha qurilmalar ishini muvofiqlashtiradi.
- AMQ va BQ birgalikda **markaziy protsessor** deyiladi.
- **Xotira** — dastur va ma’lumotlarni saqlaydi; **kiritish/chiqarish qurilmalari** — tashqi dunyo bilan aloqa.
"""),
    C("Attestatsiyada diqqat", """
Sxemada AMQ va BQ joylashgan blok — **markaziy protsessor** (xotira yoki ona plata emas). Fon Neyman bo‘yicha dastur **ma’lumotlar bilan birga** xotirada saqlanadi.
"""),
]

D10 = [
    TB("Kompyuter avlodlari", ["Avlod", "Davr", "Element bazasi", "Xususiyat"], [
        ["I", "1940–1950-yillar", "elektron lampalar", "ulkan, ko‘p energiya, sekin"],
        ["II", "1950–1960-yillar", "tranzistorlar", "kichikroq, ishonchliroq"],
        ["III", "1960–1970-yillar", "integral sxemalar", "operatsion tizimlar paydo bo‘ldi"],
        ["IV", "1970-yillardan", "katta integral sxemalar, mikroprotsessor", "shaxsiy kompyuterlar"],
        ["V", "hozirgi va kelajak", "sun’iy intellekt, parallel tizimlar", "bilimlarga asoslangan ishlov"],
    ]),
    T("Kompyuterlar turlari", """
Hisoblash quvvati va o‘lchami bo‘yicha kompyuterlar klassifikatsiyasi (kattadan kichikka):

1. **Superkompyuterlar** — ob-havo prognozi, ilmiy hisoblar.
2. **Katta (meynfreym) kompyuterlar** — banklar, yirik tashkilotlar.
3. **Mini kompyuterlar** — korxona va bo‘limlar uchun.
4. **Shaxsiy kompyuterlar (PC)** — stol kompyuteri.
5. **Portativ kompyuterlar** — noutbuk, planshet, smartfon.
"""),
    C("Attestatsiyada diqqat", """
Avlodlarni **element bazasi** bo‘yicha ajrating: lampa → tranzistor → integral sxema → mikroprotsessor. Shaxsiy kompyuterlar — **to‘rtinchi** avlod. Klassifikatsiya variantida tartib superkompyuterdan portativgacha bo‘lishi kerak.
"""),
]

D02 = [
    T("Sistemali blok ichida nima bor", """
**Sistemali (tizimli) blok** — kompyuterning asosiy qurilmalari joylashgan korpus:

- **Ona (tizim) plata** — barcha ichki qurilmalarni va kengaytirish platalarini bog‘lovchi asosiy plata.
- **Markaziy protsessor** — ona platadagi maxsus uyaga (soketga) o‘rnatiladi.
- **Tezkor xotira (RAM)** modullari.
- **Ta’minot bloki** — qismlarni zarur kuchlanishdagi tok bilan ta’minlaydi.
- **Qattiq disk (HDD/SSD)**, videokarta, tarmoq va tovush platalari, sovutish tizimi.
"""),
    C("Attestatsiyada diqqat", """
Monitor, klaviatura, sichqoncha, printer — **tashqi (periferik)** qurilmalar, ular sistemali blok ichida emas. Variantlarda faqat korpus ichidagilarni tanlang.
"""),
]

D03 = [
    T("Protsessor", """
**Markaziy protsessor (CPU)** — kompyuterning «miyasi»: dastur buyruqlarini bajaradi va boshqa qurilmalarni boshqaradi.

Asosiy xarakteristikalari:
- **Takt chastotasi** — 1 sekunddagi taktlar soni, **GHz** da o‘lchanadi (3,5 GHz = 3,5 mlrd takt/s).
- **Razryadlilik** — bir vaqtda ishlanadigan bitlar soni (32 yoki 64 bit).
- **Yadrolar soni** — parallel ishlovchi hisoblash bloklari.
- **Kesh-xotira** — protsessor ichidagi juda tez kichik xotira.
"""),
    T("Registrlar", """
**Registr** — protsessor ichidagi eng tez xotira katakchasi; u **triggerlardan** tashkil topadi. Bitta trigger bir bit (0 yoki 1) saqlaydi, shuning uchun n bitli registr n ta triggerdan iborat.
"""),
    T("Windows’da protsessorni ko‘rish", """
1. «Мой компьютер» (Этот компьютер) belgisi ustida sichqonchaning **o‘ng** tugmasi bosiladi.
2. Kontekst menyudan **«Свойства»** tanlanadi.
3. **«Процессор»** bandida protsessor nomi va tezligi, «Установленная память» bandida **tezkor xotira** hajmi, **«Тип системы»** da razryadlilik (32/64 bit) ko‘rinadi.
"""),
    C("Attestatsiyada diqqat", """
Takt chastotasi — **gers (GHz)**da, xotira hajmi — **bayt (Gbayt)**da. Registr triggerlardan, tezkor xotira esa xotira mikrosxemalaridan tashkil topadi.
"""),
]

D04 = [
    TB("Xotira turlari", ["Xotira", "Nimani saqlaydi", "O‘chirilganda"], [
        ["Tezkor xotira (RAM, ОЗУ)", "ishlayotgan dasturlar va ma’lumotlar", "o‘chib ketadi"],
        ["Doimiy xotira (ROM, ПЗУ)", "BIOS — boshlang‘ich yuklash dasturi", "saqlanadi"],
        ["Kesh-xotira", "protsessorga tez kerak bo‘ladigan ma’lumotlar", "o‘chib ketadi"],
        ["Tashqi xotira (HDD, SSD, flesh)", "fayllar, dasturlar, OT", "saqlanadi"],
    ]),
    T("Ichki va tashqi xotira", """
**Ichki xotira** (RAM, ROM, kesh) protsessor bilan bevosita ishlaydi va juda tez. **Tashqi xotira** sekinroq, lekin hajmi katta va ma’lumot uzoq saqlanadi. Fayllar **qattiq diskda (vinchesterda)** yoki SSD da saqlanadi.

Tezlik bo‘yicha: registr > kesh > RAM > SSD > HDD. Hajm bo‘yicha — teskari tartibda.
"""),
    T("Flesh xotirani formatlash", """
1. Flesh xotira ustida sichqonchaning **o‘ng** tugmasi bosiladi.
2. Kontekst menyudan **«Форматировать…»** tanlanadi.
3. **«Файловая система»** bandidan NTFS yoki FAT32 tanlanadi.
4. Odatiy (to‘liq) formatlash uchun «Быстрое (очистка оглавления)» belgisi **tanlanmaydi**.
5. **«Начать»** tugmasi bosiladi.
"""),
    C("Attestatsiyada diqqat", """
BIOS **doimiy xotirada (ROM)** saqlanadi. Tezkor xotiradagi ma’lumot elektr o‘chganda **yo‘qoladi** — shuning uchun hujjatni saqlash kerak.
"""),
]

D05 = [
    T("Kiritish qurilmalari", """
Kiritish qurilmalari axborotni kompyuterga uzatadi:

- **Klaviatura** — matn, raqam va buyruqlar.
- **Sichqoncha, sensorli panel (touchpad), joystik** — ko‘rsatish va boshqarish.
- **Skaner** — qog‘ozdagi tasvirni raqamli shaklga keltiradi.
- **Digitayzer (grafik planshet)** — chizmalarni qo‘lda kiritish.
- **Mikrofon, veb-kamera** — tovush va video.
"""),
    TB("Klaviaturaning muhim tugmalari", ["Tugma", "Vazifasi"], [
        ["Enter", "buyruqni tasdiqlash, yangi qatorga o‘tish"],
        ["Backspace", "kursordan CHAPDAGI belgini o‘chirish"],
        ["Delete", "kursordan O‘NGDAGI belgini (yoki tanlangan obyektni) o‘chirish"],
        ["Shift", "bosib turilganda katta harf yoki yuqoridagi belgi"],
        ["Caps Lock", "katta harf rejimini yoqish/o‘chirish"],
        ["Esc", "amalni bekor qilish"],
        ["Tab", "tabulyatsiya, keyingi maydonga o‘tish"],
    ]),
    C("Attestatsiyada diqqat", """
**Backspace — chapdagi**, **Delete — o‘ngdagi** belgini o‘chiradi. Bu juftlik moslashtirish savollarida eng ko‘p chalkashtiriladi.
"""),
]

D06 = [
    T("Chiqarish qurilmalari", """
Chiqarish qurilmalari kompyuterdagi axborotni inson qabul qiladigan shaklga keltiradi:

- **Monitor** — tasvirni ekranga chiqaradi.
- **Printer** — axborotni qog‘ozga chop etadi (lazerli, purkagichli, matritsali).
- **Proyektor** — tasvirni katta ekranga tushiradi.
- **Karnay va quloqchinlar** — tovush.
- **Plotter** — katta formatli chizmalar.
"""),
    T("Ikki yo‘nalishli qurilmalar", """
Ba’zi qurilmalar ham kiritadi, ham chiqaradi: **sensorli ekran**, **modem**, **tarmoq kartasi**, **flesh xotira** (o‘qish va yozish). Ko‘p funksiyali qurilma (MFU) — printer + skaner + nusxa ko‘chiruvchi.
"""),
    C("Attestatsiyada diqqat", """
«Faqat chiqarish qurilmasi» so‘ralsa, sensorli ekran va MFU ni tanlamang — ular ham kiritadi. Printer — **chop etish (chiqarish)** qurilmasi.
"""),
]

D07 = [
    TB("Asosiy portlar", ["Port", "Nimaga ulanadi"], [
        ["USB", "flesh xotira, sichqoncha, klaviatura, printer va boshqalar"],
        ["HDMI", "monitor, televizor (tasvir + tovush)"],
        ["VGA", "eski monitorlar (faqat tasvir, analog)"],
        ["RJ-45 (Ethernet)", "tarmoq kabeli"],
        ["Audio (3,5 mm)", "karnay, quloqchin, mikrofon"],
    ]),
    T("Interfeys tezligi", """
Qurilmalar orasidagi ma’lumot almashinuvi tezligi **eng sekin bo‘g‘in** bilan cheklanadi. Masalan, flesh-disk juda tez bo‘lsa ham, kompyuterdagi USB port eski (USB 2.0) bo‘lsa, ko‘chirish port tezligida bo‘ladi.

USB versiyalari: USB 2.0 — 480 Mbit/s, USB 3.0 — 5 Gbit/s, USB 3.2 — 10–20 Gbit/s.
"""),
    C("Attestatsiyada diqqat", """
Tarmoq kabeli — **RJ-45**. Ma’lumot ko‘chirish tezligini **port tezligi** cheklaydi (fayl hajmi yoki diskdagi bo‘sh joy emas).
"""),
]

D08 = [
    TB("Tavsifdan qurilmani topish", ["Tavsif", "Qurilma"], [
        ["ma’lumotni uzoq saqlaydi, elektr o‘chganda ham", "qattiq disk (HDD/SSD)"],
        ["barcha asosiy qurilmalarni o‘zaro bog‘laydi", "ona plata"],
        ["matn, raqam va buyruqlarni kiritadi", "klaviatura"],
        ["tasvirlarni qayta ishlab monitorga uzatadi", "videokarta"],
        ["tayyor axborotni qog‘ozga chiqaradi", "printer"],
        ["ishlayotgan dastur va ma’lumotlarni vaqtincha saqlaydi", "tezkor xotira (RAM)"],
        ["buyruqlarni bajaradi, hisoblaydi", "protsessor"],
        ["qurilmalarni tok bilan ta’minlaydi", "ta’minot bloki"],
    ]),
    T("Qanday ishlash kerak", """
Tavsifdagi **kalit fe’lga** qarang: «saqlaydi» — xotira (uzoq — disk, vaqtincha — RAM), «bog‘laydi» — ona plata, «qayta ishlaydi va monitorga» — videokarta, «hisoblaydi/bajaradi» — protsessor, «kiritadi» — kiritish qurilmasi.

Savolda bir nechta tavsifdan **sistemali blok ichidagilarini** tanlash so‘ralishi mumkin — klaviatura va printer u yerga kirmaydi.
"""),
    C("Attestatsiyada diqqat", """
«O‘chganda ham saqlanadi» — tashqi xotira (disk); «vaqtincha» — RAM. Ikkalasi ham «xotira», farqi shu so‘zlarda.
"""),
]

D09 = [
    T("Parallel jarayonlar", """
Ko‘p yadroli protsessor bir vaqtda bir nechta jarayonni bajara oladi. Lekin ba’zi jarayonlar boshqasining **tugashini kutadi** (bog‘liq jarayonlar).

**Eng kam umumiy vaqt** = eng uzun bog‘liqlik zanjiri (kritik yo‘l). Har bir jarayon uchun **tugash vaqti** hisoblanadi:

tugash(X) = max(X kutadigan jarayonlarning tugash vaqtlari) + X ning davomiyligi.
"""),
    T("Misol", """
A — 3 ms (mustaqil), B — 5 ms (mustaqil), C — 4 ms (A dan keyin), D — 2 ms (B va C dan keyin).

1. A tugaydi: 3; B tugaydi: 5.
2. C: A dan keyin → 3 + 4 = 7.
3. D: B va C dan keyin → max(5, 7) + 2 = **9 ms**.
"""),
    MM("Bog‘liqlik grafi", """
flowchart LR
  A["A · 3 ms<br/>tugaydi 3"] --> C["C · 4 ms<br/>tugaydi 7"]
  C --> D["D · 2 ms<br/>tugaydi 9"]
  B["B · 5 ms<br/>tugaydi 5"] --> D
""", "Jarayonlar grafi: A dan C ga, C va B dan D ga; tugash vaqtlari 3, 7, 5 va 9 ms"),
    C("Attestatsiyada diqqat", """
Davomiyliklarni shunchaki **qo‘shmang** (3 + 5 + 4 + 2 = 14 — noto‘g‘ri) — mustaqil jarayonlar bir vaqtda bajariladi. Har bir jarayonda kutiladiganlarning **eng kechi** olinadi.
"""),
]

if __name__ == "__main__":
    yoz("2.1", [("2.1.01", D01), ("2.1.10", D10), ("2.1.02", D02), ("2.1.03", D03), ("2.1.04", D04),
                ("2.1.05", D05), ("2.1.06", D06), ("2.1.07", D07), ("2.1.08", D08), ("2.1.09", D09)])

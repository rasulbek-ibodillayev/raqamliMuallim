"""1.2.2 Axborot hajmi: matn, rasm, tovush, video — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Alifbo quvvati", """
**Alifbo** — xabar yozishda ishlatiladigan belgilar to‘plami, **alifbo quvvati (N)** — undagi belgilar soni. Bitta belgi olib keladigan axborot miqdori **i** (belgining «axborot vazni») formuladan topiladi:

**N = 2ⁱ**

- 256 belgili alifbo: 256 = 2⁸ → bir belgi **8 bit** (1 bayt).
- 32 belgili alifbo: 2⁵ → **5 bit**.
- N ikkining darajasi bo‘lmasa, i ni **yuqoriga** yaxlitlang: 33 belgi uchun 2⁶ = 64 ≥ 33 → 6 bit.
"""),
    T("Birliklarni o‘tkazish — takrorlash", """
- 1 bayt = 8 bit; 1 Kbayt = 1024 bayt = 2¹³ bit; 1 Mbayt = 1024 Kbayt.
- Bitdan baytga — **8 ga bo‘ling**: 8000 bit = 8000 : 8 = **1000 bayt**.
- Baytdan Kbaytga — **1024 ga bo‘ling**.

Hisoblarda sonlarni 2 ning darajalariga ajratish ishni ancha osonlashtiradi: 64 = 2⁶, 1024 = 2¹⁰, 1536 = 1,5 · 2¹⁰.
"""),
    C("Attestatsiyada diqqat", """
«Eng kamida necha bit» — har doim butun son va **yuqoriga** yaxlitlanadi. 8000 bit = 1000 bayt, lekin 1000 bayt ≠ 1 Kbayt (1 Kbayt = 1024 bayt).
"""),
]

D02 = [
    T("Matn hajmi formulasi", """
Matnning axborot hajmi:

**I = K · i**

bu yerda K — matndagi belgilar soni, i — bitta belgining vazni (bit yoki bayt).

Kitob yoki sahifa berilsa, K ko‘paytma bilan topiladi: **K = sahifalar × qatorlar × qatordagi belgilar**. Bo‘sh joy (probel) va tinish belgilari ham belgi hisoblanadi.
"""),
    T("Misol", """
«Kitob 128 sahifa, har sahifada 48 qator, har qatorda 36 belgi; 1 belgi — 1 bayt. Hajm necha Kbayt?»

1. K = 128 · 48 · 36 = 221 184 belgi.
2. I = 221 184 bayt.
3. 221 184 : 1024 = **216 Kbayt**.

Tezroq: 128 = 2⁷, 48 = 3 · 2⁴, 36 = 9 · 2² → 27 · 2¹³ bayt = 27 · 8 = 216 Kbayt.
"""),
    SB("python", """
sahifa, qator, belgi, i_bayt = 128, 48, 36, 1
bayt = sahifa * qator * belgi * i_bayt
print(bayt, "bayt =", bayt / 1024, "Kbayt =", bayt / 1024 / 1024, "Mbayt")
""", "Matn hajmi", "i_bayt = 2 qilib ko‘ring (Unicode) — hajm qanday o‘zgaradi?"),
    C("Attestatsiyada diqqat", """
Javob qaysi birlikda so‘ralganiga qarang: bayt, Kbayt yoki bit. Unicode da bir belgi **2 bayt** — hajm ikki baravar oshadi.
"""),
]

D03 = [
    T("Teskari masalalar", """
I = K · i formulasidan istalgan noma’lumni topish mumkin:

- belgilar soni: **K = I : i**
- belgi vazni: **i = I : K**, so‘ng alifbo quvvati **N = 2ⁱ**

Muhim: I ni **bitga** o‘tkazib hisoblang, chunki i bitda beriladi.
"""),
    T("Misollar", """
**1.** «32 belgili alifbodagi xabar 2,5 Kbayt. Nechta belgi?»
i = 5 bit; I = 2,5 · 1024 · 8 = 20 480 bit; K = 20 480 : 5 = **4096**.

**2.** «2048 belgili xabar 1,25 Kbayt. Alifbo ko‘pi bilan nechta belgidan iborat?»
I = 1,25 · 8192 = 10 240 bit; i = 10 240 : 2048 = 5 bit; N = 2⁵ = **32**.
"""),
    C("Attestatsiyada diqqat", """
«Ko‘pi bilan nechta belgi» — N = 2ⁱ (eng katta mumkin bo‘lgan alifbo). Agar i kasr chiqsa, **pastga** yaxlitlang: bitlar yetmasa alifbo kichrayadi.
"""),
]

D04 = [
    T("Grafik axborot: piksel va rang", """
Ekrandagi tasvir mayda nuqtalardan — **piksellardan** tashkil topadi. Har bir pikselning rangi ikkilik kod bilan saqlanadi.

- **Rang chuqurligi (i)** — bitta piksel rangiga ajratilgan bitlar soni.
- **Palitra (N)** — mumkin bo‘lgan ranglar soni.

Ular orasidagi bog‘lanish yana o‘sha formula: **N = 2ⁱ**.
"""),
    TB("Rang chuqurligi va palitra", ["Rang chuqurligi", "Ranglar soni", "Nomi"], [
        ["1 bit", "2", "oq-qora"], ["4 bit", "16", "16 rangli"], ["8 bit", "256", "256 rangli"],
        ["16 bit", "65 536", "High Color"], ["24 bit", "16 777 216", "True Color (RGB, har rangga 8 bit)"],
    ]),
    T("Misol", """
«O‘zbekiston bayrog‘idagi ranglarni kodlash uchun eng kamida necha bit kerak?» Bayroqda **4** ta rang bor: ko‘k, oq, yashil va qizil (ajratuvchi chiziqlar). 4 = 2² → **2 bit**.
"""),
    C("Attestatsiyada diqqat", """
Rasmdagi ranglarni sanashda ingichka chiziqlar va yulduzlarning rangini ham hisobga oling. Ranglar soni 2 ning darajasi bo‘lmasa, i yuqoriga yaxlitlanadi (5 rang → 3 bit).
"""),
]

D05 = [
    T("Rastr tasvir hajmi", """
Siqilmagan rastr tasvirning hajmi:

**V = eni × bo‘yi × i**

bu yerda eni va bo‘yi — piksellarda, i — rang chuqurligi (bit). Palitra berilsa, avval i = log₂N topiladi.
"""),
    T("Misollar", """
**1.** 256 × 128 piksel, 16 rang → i = 4 bit.
V = 256 · 128 · 4 = 131 072 bit = 16 384 bayt = **16 Kbayt**.

**2.** 640 × 480, 16 rang: 640 · 480 · 4 = 1 228 800 bit = 153 600 bayt = **150 Kbayt**.

**Skanerlash.** Tasvir o‘lchami dyuymda va **dpi** (dyuymdagi nuqtalar) berilsa: piksellar = dyuym × dpi. 1 dyuym = 2,54 sm.
"""),
    SB("python", """
import math
eni, boyi, ranglar = 640, 480, 16
i = math.ceil(math.log2(ranglar))
bit = eni * boyi * i
print("i =", i, "bit;", bit, "bit =", bit // 8, "bayt =", bit / 8 / 1024, "Kbayt")
""", "Tasvir hajmi", "ranglar ni 8 yoki 256 ga o‘zgartiring."),
    C("Attestatsiyada diqqat", """
Formulaga **ranglar sonini emas, rang chuqurligini** qo‘ying: 16 rang → 4 bit (16 emas!). Natijani bitdan baytga (: 8), so‘ng Kbaytga (: 1024) o‘tkazishni unutmang.
"""),
]

D06 = [
    T("RGB modeli", """
Ekranda har bir rang uchta asosiy rangni aralashtirish orqali hosil qilinadi: **R** (qizil), **G** (yashil), **B** (ko‘k). Har bir tashkil etuvchiga bir necha bit ajratiladi va ular yig‘indisi rang chuqurligini beradi:

**i = bit(R) + bit(G) + bit(B)**

Odatda har biriga 8 bit (0…255) ajratiladi: 24 bitli True Color.
"""),
    T("Misol: yetishmagan tashkil etuvchi", """
«Qizilga 5 bit, ko‘kka 5 bit. 64 pikselli tasvir 128 bayt egallaydi. Yashilga necha bit?»

1. Bir piksel: 128 · 8 : 64 = 16 bit.
2. Yashil: 16 − 5 − 5 = **6 bit**.

(Haqiqatan ham 16 bitli «High Color» rejimida yashilga 6 bit beriladi — ko‘z yashil rangga sezgirroq.)
"""),
    T("HEX rang kodlari", """
Veb-sahifalarda rang **#RRGGBB** ko‘rinishida yoziladi: har bir juftlik — tashkil etuvchining o‘n oltilik qiymati (00…FF = 0…255).

- #FF0000 — qizil, #00FF00 — yashil, #0000FF — ko‘k
- #FFFFFF — oq, #000000 — qora, #808080 — kulrang
- #FFFF00 — sariq (qizil + yashil)
"""),
    C("Attestatsiyada diqqat", """
HEX kodda tartib **R, G, B** — ikkinchi juftlik yashil. Uchala qiymat teng bo‘lsa — kulrang tusi (oq va qora ham).
"""),
]

D07 = [
    T("Tovushni raqamlash", """
Tovush — uzluksiz (analog) to‘lqin. Uni kompyuterga yozish uchun **diskretlash** bajariladi: har sekundda ko‘p marta signal qiymati o‘lchanadi va kodlanadi.

- **Diskretlash chastotasi (f)** — 1 sekundda nechta o‘lchash (Hz). Masalan, 44 100 Hz.
- **Kodlash chuqurligi (i)** — bitta o‘lchashga ajratilgan bitlar.
- **Kanallar soni (k)** — mono 1, stereo 2.
"""),
    T("Tovush fayli hajmi", """
**V = f · i · t · k**

t — davomiylik sekundlarda.

**Misol.** 32 000 Hz, 32 bit, 5 daqiqa, mono:
V = 32 000 · 32 · 300 = 307 200 000 bit = 38 400 000 bayt = **37 500 Kbayt**.

Chastota yoki chuqurlik oshsa — sifat ham, hajm ham oshadi.
"""),
    SB("python", """
f, i, t, k = 16000, 8, 120, 2       # Hz, bit, sekund, kanal
bit = f * i * t * k
print(bit // 8, "bayt =", bit / 8 / 1024, "Kbayt")
""", "Tovush hajmi", "Daqiqalarni sekundga o‘tkazishni unutmang: 2 daqiqa = 120 s."),
    C("Attestatsiyada diqqat", """
Vaqt **sekundda** bo‘lishi kerak (5 daqiqa = 300 s). «Stereo» so‘zi bo‘lsa, k = 2 — natija ikki baravar.
"""),
]

D08 = [
    T("Video: kadr va bitreyt", """
Video — tez almashinuvchi tasvirlar (**kadrlar**) ketma-ketligi va tovush.

- **Kadr** — video ketma-ketligidagi alohida tasvir.
- **Kadr chastotasi** — 1 sekunddagi kadrlar soni (fps): 25, 30, 60.
- **Bitreyt** — ijroning bir sekundiga to‘g‘ri keladigan axborot miqdori (bit/s, Mbit/s).
- **Pleylist** — audio yoki video fayllardan tuzilgan ijro ro‘yxati.
"""),
    T("Video hajmini hisoblash", """
**Bitreyt orqali:** V = bitreyt · t. 4 Mbit/s, 10 s → 40 Mbit = 40 : 8 = **5 Mbayt**.

**Kadrlar orqali (siqilmagan):** V = (eni · bo‘yi · i) · fps · t — har bir kadr rastr tasvir sifatida hisoblanadi.

Kadrlar soni: fps · t. 25 kadr/s · 8 s = **200 kadr**.
"""),
    C("Attestatsiyada diqqat", """
Bitreyt odatda **bitda** (Mbit/s) beriladi, hajm esa **baytda** so‘raladi — 8 ga bo‘lishni unutmang.
"""),
]

D09 = [
    T("Uzatish tezligi", """
Axborot uzatish tezligi (**v**) — 1 sekundda uzatiladigan bitlar soni (bit/s). Asosiy formula:

**I = v · t**

- hajm: I = v · t
- vaqt: t = I : v
- tezlik: v = I : t
"""),
    T("Misollar", """
**1.** Modem 128 000 bit/s, uzatish 1 daqiqa, matn 16 bitli Unicode da. Belgilar soni?
I = 128 000 · 60 = 7 680 000 bit; K = 7 680 000 : 16 = **480 000** belgi.

**2.** 28 800 bit/s, 5 sahifa (1 sahifa — 3600 bayt).
I = 5 · 3600 · 8 = 144 000 bit; t = 144 000 : 28 800 = **5 s**.

Tezlik foizga kamaysa, avval yangi tezlikni toping: 33 600 · 0,8 = 26 880 bit/s.
"""),
    SB("python", """
v = 28800                 # bit/s
hajm_bayt = 5 * 3600
t = hajm_bayt * 8 / v
print("vaqt:", t, "s")
""", "Uzatish vaqti", "hajmni Kbayt yoki Mbayt da bering — avval bitga o‘tkazing."),
    C("Attestatsiyada diqqat", """
Tezlik **bit/s** da, fayl hajmi esa ko‘pincha **bayt/Kbayt** da beriladi — birlikni tenglashtirmay hisoblash eng ko‘p uchraydigan xato. Mbayt = 1024 Kbayt = 2²³ bit.
"""),
]

D10 = [
    T("Har bir yozuv uchun minimal bitlar", """
Parol, avtomobil raqami, o‘lchov natijasi kabi masalalarda:

1. **Belgilar to‘plamini sanang**: 26 harf → 5 bit; 10 raqam + 26 harf = 36 → 6 bit; 0…100 butun son = 101 qiymat → 7 bit.
2. **Bir yozuv hajmi**: belgilar soni × bitlar.
3. Yozuv **butun baytlarda** saqlansa — yuqoriga yaxlitlang.
4. Yozuvlar soniga ko‘paytiring.
"""),
    T("Misollar", """
**Parol.** 11 belgi, 26 harf → 5 bit. 11 · 5 = 55 bit → **7 bayt** (56 bit). 50 ta parol: 50 · 7 = **350 bayt**.

**Avtomobil raqami.** 7 belgi, 36 belgili to‘plam → 6 bit. 7 · 6 = 42 bit → 6 bayt. 40 ta raqam: **240 bayt**.

**Meteostansiya.** 0 dan 100 gacha → 101 qiymat → 7 bit. 80 o‘lchash · 7 = 560 bit = **70 bayt** (bu yerda har o‘lchash alohida baytga yaxlitlanmaydi — savol shartini o‘qing).
"""),
    MM("Hisoblash tartibi", """
flowchart TD
  A["Belgilar to‘plami N"] --> B["i = log₂N, yuqoriga yaxlitlash"]
  B --> C["Bir yozuv: belgilar × i bit"]
  C --> D{"Butun baytlarda?"}
  D -- "ha" --> E["Baytga yuqoriga yaxlitlash"]
  D -- "yo‘q" --> F["Bitda qoldirish"]
  E --> G["× yozuvlar soni"]
  F --> G
""", "Parol hajmi masalasini yechish tartibi: belgilar to‘plami, bit vazni, bir yozuv hajmi, baytga yaxlitlash, yozuvlar soniga ko‘paytirish"),
    C("Attestatsiyada diqqat", """
Yaxlitlash **qaysi bosqichda** bajarilishini shart belgilaydi: «har bir parol butun baytlarda» — har parol alohida yaxlitlanadi. Butun ma’lumot uchun yaxlitlash boshqa javob beradi.
"""),
]

if __name__ == "__main__":
    yoz("1.2.2", [("1.2.2.01", D01), ("1.2.2.02", D02), ("1.2.2.03", D03), ("1.2.2.04", D04), ("1.2.2.05", D05),
                  ("1.2.2.06", D06), ("1.2.2.07", D07), ("1.2.2.08", D08), ("1.2.2.09", D09), ("1.2.2.10", D10)])

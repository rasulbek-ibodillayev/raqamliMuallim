"""4.1.1 Modellar va masala yechish bosqichlari — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Model va original", """
**Model** — real obyektning (**originalning**) o‘rganish maqsadi uchun muhim xossalarini aks ettiruvchi soddalashtirilgan o‘rinbosari. **Modellashtirish** — model yaratish va u orqali obyektni o‘rganish jarayoni.

Model hech qachon originalning barcha xossalarini takrorlamaydi — faqat **maqsadga kerakli** xossalarini. Masalan, globus Yerning shakli va materiklar joylashuvini ko‘rsatadi, lekin uning og‘irligi yoki ichki tuzilishini emas.
"""),
    TB("Original va model juftliklari", ["Original", "Model"], [
        ["Yer", "globus, xarita"], ["bino", "maket, chizma (loyiha)"], ["inson organizmi", "anatomik mulyaj"],
        ["samolyot", "aerodinamik quvurdagi kichik nusxa"], ["harakat", "harakat tenglamasi"],
    ]),
    C("Attestatsiyada diqqat", """
Juftlikda **avval original, keyin model** turishi kerak: «Yer — globus» to‘g‘ri, «globus — Yer» esa teskari. Bir xil turdagi ikki obyekt (masalan, «mashina — avtobus») model juftligi emas.
"""),
]

D02 = [
    MM("Model turlari", """
flowchart TD
  M["Modellar"] --> Mo["Moddiy (natural)"]
  M --> I["Axborot (ideal)"]
  Mo --> Mo1["maket, mulyaj, o‘yinchoq,<br/>globus"]
  I --> V["Verbal (so‘zli):<br/>tavsif, ta’rif"]
  I --> B["Belgili:<br/>formula, tenglama, xarita"]
  I --> G["Grafik va jadvalli:<br/>chizma, sxema, jadval"]
  I --> K["Kompyuter modeli"]
""", "Model turlari: moddiy (maket, mulyaj) va axborot modellari — verbal, belgili (formula, tenglama), grafik va jadvalli, kompyuter modellari"),
    T("Turlarni ajratish", """
- **Moddiy** model — qo‘l bilan ushlash mumkin: binoning maketi, samolyot nusxasi, globus.
- **Axborot** modeli — obyekt haqidagi axborot: matn, formula, chizma, jadval, dastur.
- **Verbal** model — obyektning og‘zaki yoki yozma tavsifi.
- **Matematik (belgili)** model — formula va tenglamalar: harakat tenglamasi s = v · t.

Vaqtga bog‘liqligi bo‘yicha: **statik** (vaqtda o‘zgarmaydi) va **dinamik** (jarayonni aks ettiradi).
"""),
    C("Attestatsiyada diqqat", """
Tenglama, formula, xarita va chizma — **moddiy emas** (axborot modeli). Maket va mulyaj — moddiy.
"""),
]

D03 = [
    MM("Kompyuterda masala yechish bosqichlari", """
flowchart TD
  S1["1. Masalaning qo‘yilishi"] --> S2["2. Modelni qurish<br/>(matematik model)"]
  S2 --> S3["3. Algoritm tuzish"]
  S3 --> S4["4. Dasturlash"]
  S4 --> S5["5. Sinash va sozlash<br/>(otladka, testlash)"]
  S5 --> S6["6. Natijalarni tahlil qilish"]
""", "Masala yechish bosqichlari: masalaning qo‘yilishi, model qurish, algoritm tuzish, dasturlash, sinash va sozlash, natijalarni tahlil"),
    T("Bosqichlar mazmuni", """
1. **Masalaning qo‘yilishi** — nima berilgan, nima topilishi kerak, qanday shartlar bor.
2. **Model qurish** — obyektning muhim xossalarini formula yoki boshqa ko‘rinishda ifodalash.
3. **Algoritm tuzish** — yechish qadamlarini aniqlash (blok-sxema, psevdokod).
4. **Dasturlash** — algoritmni dasturlash tilida yozish.
5. **Sinash va sozlash (otladka)** — dastur xatolarini topish va tuzatish, testlar bilan tekshirish.
6. **Natijalarni tahlil qilish** — natija haqiqatga mosmi; kerak bo‘lsa, model aniqlashtiriladi.
"""),
    C("Attestatsiyada diqqat", """
Tartib: qo‘yilish → **model** → **algoritm** → dastur → otladka → tahlil. Algoritm model qurilgandan keyin tuziladi, dasturdan oldin.
"""),
]

D04 = [
    T("Jadvalli modellar: mantiqiy jumboqlar", """
«Kim qaysi kasbda?», «Qaysi narsa qaysi qutida?» kabi masalalarni **moslik jadvali** bilan yechish qulay: satrlarga bir to‘plam, ustunlarga ikkinchisi yoziladi. Har bir shartdan keyin mumkin bo‘lmagan kataklarga «−», aniq moslikka «+» qo‘yiladi.

Har satr va har ustunda faqat bitta «+» bo‘ladi. Biror katakda «+» qo‘yilsa, shu satr va ustundagi qolgan kataklar «−» bo‘ladi.
"""),
    TB("Misol: Ali, Vali, Soli — shifokor, muhandis, o‘qituvchi", ["", "Shifokor", "Muhandis", "O‘qituvchi"], [
        ["Ali", "− (shart 1)", "+", "−"], ["Vali", "− (shart 2)", "− (shart 2)", "+"], ["Soli", "+", "−", "−"],
    ]),
    T("Yechish tartibi", """
Shartlar: «Ali shifokor emas», «Vali shifokor ham, muhandis ham emas».
1. Vali satrida faqat «O‘qituvchi» qoladi → Vali — o‘qituvchi.
2. Ali shifokor emas, o‘qituvchi ham emas (Vali band) → Ali — **muhandis**.
3. Soli — shifokor.

Joylashuv masalalarida (qutilar, o‘rinlar) «chapda/o‘ngda» shartlarini chiziqqa joylab tekshiring.
"""),
    C("Attestatsiyada diqqat", """
Avval **eng ko‘p cheklov** berilgan obyektdan boshlang — u odatda darhol aniqlanadi va qolganlarini ochib beradi.
"""),
]

D05 = [
    T("Kompyuter eksperimenti", """
**Kompyuter eksperimenti** — real obyekt o‘rniga uning **kompyuter modelida** tajriba o‘tkazish. U quyidagi hollarda qo‘llanadi:
- real tajriba **xavfli** (yadro reaktoridagi avariya, portlash);
- juda **qimmat** (samolyot halokati sinovi);
- juda **uzoq yoki juda tez** kechadi (iqlim o‘zgarishi, kimyoviy reaksiya);
- **imkonsiz** (koinot jarayonlari, o‘tmish voqealari).
"""),
    T("Model adekvatligi", """
**Adekvatlik** — modelning real obyektga yetarli darajada mosligi. Model natijalari haqiqiy kuzatuvlar bilan solishtiriladi; farq katta bo‘lsa, model aniqlashtiriladi.

Masalan, ob-havo prognozi modeli kechagi haqiqiy ob-havoni to‘g‘ri «bashorat qilsa», u adekvat hisoblanadi.
"""),
    C("Attestatsiyada diqqat", """
Xavfli yoki takrorlab bo‘lmaydigan jarayonni o‘rganish — **kompyuter eksperimenti** (natural tajriba emas). «Adekvat» = «real obyektga mos».
"""),
]

if __name__ == "__main__":
    yoz("4.1.1", [("4.1.1.01", D01), ("4.1.1.02", D02), ("4.1.1.03", D03), ("4.1.1.04", D04), ("4.1.1.05", D05)])

"""8.3 Adobe Photoshop — dars matni (20.12)."""
from dars_matn_yordam import C, MM, T, TB, yoz

D01 = [
    T("Photoshop interfeysi", """
**Adobe Photoshop** — professional rastr grafik muharriri. O‘z formati — **.psd** (qatlamlar, niqoblar saqlanadi).

Oyna qismlari: menyular satri, asboblar paneli (chapda), parametrlar paneli (yuqorida), oynalar (qatlamlar, tarix, ranglar — o‘ngda), ishchi soha.
"""),
    TB("Asosiy menyular va tugmalar", ["Amal", "Yo‘l / tugma"], [
        ["Tasvir o‘lchami", "Изображение → Размер изображения (Alt + Ctrl + I)"], ["Xolst o‘lchami", "Изображение → Размер холста (Alt + Ctrl + C)"],
        ["Oxirgi saqlangan holatga qaytish", "Файл → Восстановить (F12)"], ["Bekor qilish", "Ctrl + Z (ko‘p qadam — Ctrl + Alt + Z)"],
        ["Masshtab", "Ctrl + + / Ctrl + −; Ctrl + 0 — ekranga moslash"], ["Erkin o‘zgartirish", "Ctrl + T"],
    ]),
    C("Attestatsiyada diqqat", """
Tasvir o‘lchami — **Изображение (Image)** menyusi, **Alt + Ctrl + I**. F12 — «Восстановить».
"""),
]

D02 = [
    T("Qatlamlar", """
**Qatlam** — tasvirning alohida, ustma-ust joylashgan shaffof varag‘i. Qatlamlar bir-biriga ta’sir qilmasdan tahrirlanadi; yuqoridagi qatlam pastdagisini to‘sadi. Panel — **F7**.

Qatlam xossalari: ko‘rinish (ko‘z belgisi), **shaffoflik (Opacity)**, aralashish rejimi, qulflash, uslublar (soya, kontur, bo‘rtma).
"""),
    TB("Qatlam tugmalari", ["Tugmalar", "Vazifa"], [
        ["Ctrl + Shift + N", "yangi qatlam"], ["Ctrl + J", "qatlam (yoki tanlov) nusxasi"], ["Ctrl + E", "pastdagi bilan birlashtirish"],
        ["Ctrl + Shift + E", "barcha ko‘rinadigan qatlamlarni birlashtirish"], ["Ctrl + G", "qatlamlarni guruhlash"],
        ["Ctrl + ] / Ctrl + [", "qatlamni yuqoriga / pastga surish"],
    ]),
    C("Attestatsiyada diqqat", """
Yangi qatlam — **Ctrl + Shift + N**, nusxa — **Ctrl + J**, birlashtirish — **Ctrl + E**.
"""),
]

D03 = [
    TB("Tanlash asboblari", ["Asbob", "Vazifa"], [
        ["Прямоугольная / овальная область (M)", "to‘rtburchak yoki ellips tanlov"], ["Лассо (L)", "erkin chizib tanlash"],
        ["Прямолинейное лассо", "ko‘pburchak shaklida tanlash"], ["Магнитное лассо", "obyekt chegarasiga «yopishib» boradi"],
        ["Волшебная палочка (W)", "o‘xshash rangli sohani tanlaydi"], ["Быстрое выделение", "cho‘tka bilan sohani tez tanlash"],
    ]),
    T("Tanlov bilan ishlash", """
- Ctrl + A — hammasini tanlash; **Ctrl + D** — tanlovni bekor qilish; **Ctrl + Shift + I** — tanlovni **teskari** qilish (inversiya).
- Shift bilan — tanlovga qo‘shish, Alt bilan — ayirish.
- **Niqob (маска)** — qatlamning qismlarini o‘chirmasdan yashirish: niqobda qora — yashirin, oq — ko‘rinadi. Q — tezkor niqob rejimi.
"""),
    C("Attestatsiyada diqqat", """
Tanlovni teskari qilish — **Ctrl + Shift + I**; bekor qilish — **Ctrl + D**. Chegaraga yopishadigan — **magnitli** lasso.
"""),
]

D04 = [
    TB("Rang tuzatish (Изображение → Коррекция)", ["Buyruq", "Tugmalar", "Vazifa"], [
        ["Уровни (Levels)", "Ctrl + L", "yorqinlik darajalari, kontrast"], ["Кривые (Curves)", "Ctrl + M", "egri chiziq bilan tonni sozlash"],
        ["Цветовой тон / Насыщенность", "Ctrl + U", "ton va to‘yinganlik"], ["Обесцветить", "Ctrl + Shift + U", "rangsizlantirish (oq-qora)"],
        ["Инверсия", "Ctrl + I", "negativ"], ["Цветовой баланс", "Ctrl + B", "ranglar muvozanati"],
    ]),
    MM("Filtrlar", """
flowchart TD
  F["Фильтр menyusi"] --> R["Размытие — xiralashtirish"]
  F --> S["Резкость — aniqlik"]
  F --> T["Стилизация — bo‘rtma, kontur"]
  F --> D["Искажение — buzish, to‘lqin"]
  F --> N["Шум — shovqin qo‘shish yoki kamaytirish"]
""", "Photoshop filtrlari guruhlari: xiralashtirish, aniqlik, stilizatsiya, buzish va shovqin"),
    C("Attestatsiyada diqqat", """
Oq-qora — **Ctrl + Shift + U**; Levels — **Ctrl + L**; Curves — **Ctrl + M**. Ctrl + I (inversiya) va Ctrl + Shift + I (tanlov inversiyasi) ni farqlang.
"""),
]

D05 = [
    TB("Retush asboblari", ["Asbob", "Vazifa"], [
        ["Точечная восстанавливающая кисть (J)", "kichik dog‘ni bir bosishda yo‘qotadi"],
        ["Восстанавливающая кисть", "namuna (Alt bilan olinadi) asosida tiklaydi, teksturani moslaydi"],
        ["Заплатка", "katta sohani boshqa soha bilan almashtiradi"],
        ["Штамп (S)", "Alt bosib namuna olinadi, keyin aynan nusxalanadi"],
        ["Рамка (C)", "rasmni kesish (ramkalash)"], ["Красные глаза", "fotosuratdagi qizil ko‘zni tuzatadi"],
    ]),
    T("Kompozitsiya", """
**Kompozitsiya** — bir nechta tasvirni bitta asarga birlashtirish: obyektlar tanlanadi, alohida qatlamlarga ko‘chiriladi, o‘lchami (Ctrl + T) va ranglari moslanadi, niqob bilan chegaralar yumshatiladi.
"""),
    C("Attestatsiyada diqqat", """
Dog‘ni **bir bosishda** yo‘qotish — **Точечная восстанавливающая кисть**. Shtamp va tiklovchi cho‘tkada namuna **Alt** bilan olinadi.
"""),
]

if __name__ == "__main__":
    yoz("8.3", [("8.3.01", D01), ("8.3.02", D02), ("8.3.03", D03), ("8.3.04", D04), ("8.3.05", D05)])

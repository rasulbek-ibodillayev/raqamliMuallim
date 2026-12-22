"""8.3 Adobe Photoshop — moslashtirish va ko'p javobli savollar."""
from savol_xil_yordam import K, M, add

QS = {
    "8.3.01": [
        M(0, "Photoshop tezkor tugmasini vazifasi bilan moslashtiring.", [
            ("Alt+Ctrl+I", "tasvir o‘lchamini o‘zgartirish"), ("Alt+Ctrl+C", "kanvas (holst) o‘lchami"), ("Ctrl+T", "erkin transformatsiya"),
            ("Ctrl+0", "tasvirni ekranga moslash"), ("Ctrl+Shift+S", "boshqa nom bilan saqlash")],
            ["I — image size, C — canvas size, T — transform.", "Ctrl+0 — ekranga sig‘dirish."]),
        K(0, "Photoshop oynasining asosiy qismlari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["asboblar paneli", "parametrlar paneli (asbob sozlamalari)", "qatlamlar paneli", "slaydlar paneli", "formulalar qatori"], [0, 1, 2],
          ["Photoshop interfeysi: menyu, parametrlar, asboblar, panellar.", "Slaydlar va formulalar — boshqa dasturlarda."]),
    ],
    "8.3.02": [
        M(0, "Qatlam amalini tezkor tugma bilan moslashtiring.", [
            ("qatlam nusxasini olish", "Ctrl+J"), ("yangi qatlam yaratish", "Ctrl+Shift+N"), ("qatlamlarni guruhlash", "Ctrl+G"),
            ("pastki qatlam bilan birlashtirish", "Ctrl+E")],
            ["J — nusxa (jump), G — group, E — merge.", "Yangi qatlam — Ctrl+Shift+N."]),
        K(0, "Qatlam xossalaridan qaysilari o‘zgartiriladi? Barcha to‘g‘ri javoblarni belgilang.",
          ["shaffoflik (Непрозрачность)", "aralashish rejimi (Режим наложения)", "ko‘rinishi (ko‘z belgisi)", "dpi", "fayl formati"], [0, 1, 2],
          ["Qatlamlar panelida har qatlam sozlanadi.", "dpi va format — butun fayl xossalari."]),
    ],
    "8.3.03": [
        M(0, "Tanlash amalini tezkor tugma bilan moslashtiring.", [
            ("hammasini tanlash", "Ctrl+A"), ("tanlovni bekor qilish", "Ctrl+D"), ("tanlovni teskari qilish (inversiya)", "Ctrl+Shift+I"),
            ("tanlovni qayta tiklash", "Ctrl+Shift+D")],
            ["A — all, D — deselect, I — inverse.", "Shift qo‘shilsa — teskari yoki qayta tiklash."]),
        K(0, "Qaysilari Photoshop tanlash asboblari? Barcha to‘g‘ri javoblarni belgilang.",
          ["Прямоугольная область", "Лассо", "Волшебная палочка", "Штамп", "Кисть"], [0, 1, 2],
          ["Tanlash asboblari sohani belgilaydi.", "Shtamp va cho‘tka — chizish/retush asboblari."]),
    ],
    "8.3.04": [
        M(0, "Rang tuzatish buyrug‘ini tezkor tugma bilan moslashtiring.", [
            ("Уровни (Levels)", "Ctrl+L"), ("Кривые (Curves)", "Ctrl+M"), ("Цветовой тон/Насыщенность", "Ctrl+U"),
            ("Инверсия", "Ctrl+I"), ("Обесцветить", "Ctrl+Shift+U")],
            ["L — levels, M — curves, U — saturation.", "I — inversiya, Shift+U — rangsizlantirish."]),
        K(0, "Qaysi buyruqlar rasm yorqinligi yoki kontrastini o‘zgartiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["Уровни", "Кривые", "Яркость/Контрастность", "Размер холста", "Повернуть на 90°"], [0, 1, 2],
          ["Rang tuzatish — Изображение → Коррекция.", "Kanvas o‘lchami va burish — geometrik o‘zgartirish."]),
    ],
    "8.3.05": [
        M(0, "Retush asbobini vazifasi bilan moslashtiring.", [
            ("Штамп (Clone Stamp)", "Alt bilan olingan namunani boshqa joyga nusxalaydi"),
            ("Восстанавливающая кисть", "nuqsonni atrofdagi teksturaga moslab yo‘qotadi"),
            ("Красные глаза", "suratdagi qizil ko‘zni tuzatadi"), ("Размытие", "tasvirning bir qismini xiralashtiradi")],
            ["Har asbob nomi vazifasini aytadi.", "Shtampda namuna Alt bilan olinadi."]),
        K(0, "Suratdagi dog‘ yoki tirnalishni qaysi asboblar bilan yo‘qotish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["Штамп", "Точечная восстанавливающая кисть", "Заплатка", "Текст", "Рамка"], [0, 1, 2],
          ["Retush asboblari nuqsonni atrof bilan to‘ldiradi.", "Matn va ramka — boshqa vazifalar."]),
    ],
}

if __name__ == "__main__":
    add("8.3", QS)

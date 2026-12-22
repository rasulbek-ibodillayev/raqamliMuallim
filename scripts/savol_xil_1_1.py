"""1.1 Informatika va axborot olami — moslashtirish va ko'p javobli savollar (savol_xil_yordam.py)."""
from savol_xil_yordam import K, M, add

QS = {
    "1.1.01": [
        M(0, "Atamani ta’rifi bilan moslashtiring.", [
            ("Informatika", "axborotni kompyuter yordamida izlash, saqlash, qayta ishlash va uzatish usullarini o‘rganuvchi fan"),
            ("Kibernetika", "boshqarish va aloqa jarayonlarining umumiy qonuniyatlarini o‘rganuvchi fan"),
            ("Axborot texnologiyasi", "axborotni yig‘ish, qayta ishlash va uzatish uchun usul va vositalar majmui")],
            ["Har ta’rifdagi kalit so‘zni toping: «fan … kompyuter», «boshqarish va aloqa», «usul va vositalar majmui».",
             "Informatika — kompyuter bilan axborot; kibernetika — boshqarish; axborot texnologiyasi — vositalar majmui."]),
        K(1, "Informatika tarkibiga kiruvchi qismlarni belgilang (barcha to‘g‘ri javoblarni).",
          ["Hardware — texnik ta’minot", "Software — dasturiy ta’minot", "Brainware — aqliy ta’minot",
           "Network — tarmoq ta’minoti", "Dataware — ma’lumotlar ta’minoti"], [0, 1, 2],
          ["Informatika uch qismdan iborat: texnik (Hardware), dasturiy (Software) va aqliy (Brainware) ta’minot.",
           "Qolgan ikki variant informatika tarkibi sifatida ajratilmaydi."]),
    ],
    "1.1.02": [
        M(0, "Sezgi a’zosini u qabul qiladigan axborot bilan moslashtiring.", [
            ("Ko‘z", "ko‘rish axboroti"), ("Quloq", "eshitish axboroti"), ("Til", "ta’m axboroti"), ("Teri", "sezish (taktil) axboroti")],
            ["Har sezgi a’zosi bitta axborot turini qabul qiladi.", "Ko‘z — ko‘rish, quloq — eshitish, til — ta’m, teri — sezish."],
            difficulty="easy"),
        K(1, "Quyidagilardan qaysilari axborotning xossalari? Barcha to‘g‘ri javoblarni belgilang.",
          ["to‘liqligi", "ishonchliligi", "dolzarbligi", "rangliligi", "og‘irligi"], [0, 1, 2],
          ["Axborot xossalari: to‘liqlik, ishonchlilik, dolzarblik, aniqlik, tushunarlilik, foydalilik.",
           "Rang va og‘irlik — moddiy narsalarning xossasi, axborotniki emas."]),
    ],
    "1.1.03": [
        M(0, "Vaziyatni axborot jarayoni bilan moslashtiring.", [
            ("O‘quvchi kitobdan kerakli ma’lumotni qidirmoqda", "izlash"),
            ("Hujjat fleshkaga yozib qo‘yildi", "saqlash"),
            ("Baholarning o‘rtachasi hisoblandi", "qayta ishlash"),
            ("Xat elektron pochta orqali yuborildi", "uzatish")],
            ["Har vaziyatda axborot bilan nima qilinayotganini aniqlang.",
             "Qidirish — izlash, yozib qo‘yish — saqlash, hisoblash — qayta ishlash, yuborish — uzatish."], difficulty="easy"),
        K(0, "Axborot uzatish sxemasining tarkibiy qismlarini belgilang (barcha to‘g‘ri javoblarni).",
          ["axborot manbai (uzatuvchi)", "aloqa kanali", "axborotni qabul qiluvchi", "kompilyator", "operativ xotira"], [0, 1, 2],
          ["Uzatish sxemasi: manba → (kodlash) → aloqa kanali → (dekodlash) → qabul qiluvchi; kanalga shovqin ta’sir qiladi.",
           "Kompilyator va operativ xotira — kompyuter qurilmasi va dasturi, sxema qismi emas."]),
    ],
    "1.1.04": [
        M(0, "Belgini uning ASCII (o‘nlik) kodi bilan moslashtiring.", [
            ("«A»", "65"), ("«a»", "97"), ("«0»", "48"), ("probel", "32")],
            ["ASCII da bosh lotin harflari 65 dan, kichiklari 97 dan, raqamlar 48 dan boshlanadi; probel — 32.",
             "Kichik harf kodi bosh harfnikidan 32 ga katta: 97 − 65 = 32."]),
        K(0, "Quyidagi tasdiqlardan qaysilari to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["Kompyuterda matn ikkilik kod ko‘rinishida saqlanadi", "ASCII jadvalida lotin harflari va raqamlar bor",
           "Unicode jadvalida dunyodagi ko‘p alifbolar belgilari bor", "ASCII da «a» va «A» kodi bir xil",
           "Unicode faqat ingliz alifbosini kodlaydi"], [0, 1, 2],
          ["Kompyuter har qanday axborotni 0 va 1 bilan saqlaydi; ASCII — lotin harflari, raqamlar va belgilar jadvali.",
           "Unicode ko‘p tillar uchun yaratilgan; kichik va bosh harflar kodi har xil (97 va 65)."]),
    ],
    "1.1.05": [
        M(0, "Teng hajmlarni moslashtiring.", [
            ("1 bayt", "8 bit"), ("1 Kbayt", "1024 bayt"), ("1 Mbayt", "1024 Kbayt"), ("1 Gbayt", "1024 Mbayt")],
            ["1 bayt = 8 bit; keyingi har bir birlik oldingisidan 1024 marta katta.",
             "Kbayt → bayt, Mbayt → Kbayt, Gbayt → Mbayt (har biri 1024)."], difficulty="easy"),
        K(0, "Quyidagi tengliklardan qaysilari to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["2 Kbayt = 2048 bayt", "16 bit = 2 bayt", "1 Mbayt = 1000 Kbayt", "1 Tbayt = 1024 Gbayt", "4 bayt = 24 bit"], [0, 1, 3],
          ["2 · 1024 = 2048 bayt; 16 : 8 = 2 bayt; 1 Tbayt = 1024 Gbayt — to‘g‘ri.",
           "1 Mbayt = 1024 Kbayt (1000 emas); 4 bayt = 4 · 8 = 32 bit (24 emas)."]),
    ],
    "1.1.06": [
        M(0, "Teng ehtimolli hodisalar soni N ni xabardagi axborot miqdori i (bit) bilan moslashtiring.", [
            ("N = 8", "3 bit"), ("N = 32", "5 bit"), ("N = 64", "6 bit"), ("N = 256", "8 bit")],
            ["N = 2ⁱ formulasidan i ni toping: 2 ni necha marta ko‘paytirsak N hosil bo‘ladi.",
             "8 = 2³, 32 = 2⁵, 64 = 2⁶, 256 = 2⁸."]),
        K(0, "Qaysi xabarlar 3 bit axborot beradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["8 ta bir xil eshikdan biri ochildi", "Shaxmat taxtasining bir qatoridagi 8 katakdan biri tanlandi",
           "Tanga tashlanganda «gerb» tushdi", "16 ta bir xil shardan biri olindi", "8 yoqli o‘yin toshi tashlanganda yoqlardan biri tushdi"],
          [0, 1, 4],
          ["3 bit — N = 2³ = 8 ta teng ehtimolli hodisadan biri.",
           "Tanga — 2 hodisa (1 bit), 16 ta shar — 4 bit; qolgan uchtasida 8 ta hodisa."]),
    ],
    "1.1.07": [
        M(0, "Jamiyat bosqichini uning asosiy resursi bilan moslashtiring.", [
            ("Agrar jamiyat", "yer"), ("Industrial (sanoat) jamiyat", "xomashyo va energiya"),
            ("Axborotlashgan jamiyat", "axborot va bilim")],
            ["Har bosqichda boylikning asosiy manbai nima bo‘lganini eslang.",
             "Agrar — yer, industrial — xomashyo va energiya, axborotlashgan — axborot va bilim."], difficulty="easy"),
        K(0, "Axborotlashgan jamiyatning belgilarini belgilang (barcha to‘g‘ri javoblarni).",
          ["ishlovchilarning ko‘pchiligi axborot bilan band", "axborot eng muhim resursga aylanadi",
           "aholining ko‘pchiligi qishloq xo‘jaligida band", "kompyuter va telekommunikatsiyalar keng tarqalgan",
           "asosiy mahsulot — sanoat mahsulotlari"], [0, 1, 3],
          ["Axborotlashgan jamiyatda axborot asosiy resurs, ko‘pchilik axborot bilan ishlaydi, kompyuter va aloqa hamma joyda.",
           "Qishloq xo‘jaligi — agrar, sanoat mahsulotlari — industrial jamiyat belgisi."]),
    ],
}

if __name__ == "__main__":
    add("1.1", QS)

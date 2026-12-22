"""9.2.2 Axborot xavfsizligi va raqamli etika — moslashtirish va ko'p javobli savollar (parol kuchi hisoblanadi)."""
import string

from savol_xil_yordam import K, KX, M, add


def strong(p):
    """Kuchli parol: kamida 12 belgi, katta va kichik harf, raqam, maxsus belgi."""
    return (len(p) >= 12 and any(c.isupper() for c in p) and any(c.islower() for c in p) and any(c.isdigit() for c in p)
            and any(c in string.punctuation for c in p))


PW = ["Qor#Yog‘di7Kech", "T0shkent!Bahor2", "Kitob&Daftar9x", "12345678", "qwerty2026", "Parol"]

QS = {
    "9.2.2.01": [
        M(0, "Tahdidni tavsifi bilan moslashtiring.", [
            ("ransomware", "fayllarni shifrlab, to‘lov talab qiladi"), ("troyan", "foydali dastur niqobidagi zararli dastur"),
            ("chuvalchang (worm)", "tarmoq orqali o‘zi tarqaladi"), ("josus dastur (spyware)", "foydalanuvchi ma’lumotlarini yashirincha yig‘adi"),
            ("DDoS hujum", "serverni ko‘p so‘rovlar bilan ishdan chiqarish")],
            ["Har tahdid nomi uning usulini bildiradi.", "Troyan — Troya oti kabi niqoblangan."]),
        K(0, "Zararli dasturlardan himoyalanish usullari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["antivirusni yangilab turish", "noma’lum havolalarni ochmaslik", "tizimni yangilab turish", "barcha qo‘shimchalarni darhol ochish",
           "antivirusni o‘chirib qo‘yish"], [0, 1, 2],
          ["Himoya — yangilash va ehtiyotkorlik.", "Noma’lum fayllarni ochish xavfli."]),
    ],
    "9.2.2.02": [
        M(0, "Ijtimoiy muhandislik usulini tavsifi bilan moslashtiring.", [
            ("fishing", "soxta sayt yoki xat orqali parolni o‘g‘irlash"), ("vishing", "telefon qo‘ng‘irog‘i orqali aldash"),
            ("smishing", "SMS orqali aldash"), ("pretexting", "o‘ylab topilgan bahona bilan ma’lumot so‘rash")],
            ["Phishing — xat/sayt, vishing — ovoz, smishing — SMS.", "Pretext — bahona."]),
        K(0, "Fishing xatining belgilari qaysilar? Barcha to‘g‘ri javoblarni belgilang.",
          ["shoshilinchlik («24 soat ichida tasdiqlang!»)", "jo‘natuvchi manzili rasmiyga o‘xshash, lekin farqli", "parol yoki karta raqamini so‘rash",
           "tanish o‘qituvchidan kelgan dars jadvali", "rasmiy saytda e’lon qilingan yangilik"], [0, 1, 2],
          ["Firibgarlar shoshirtiradi va maxfiy ma’lumot so‘raydi.", "Tanish va rasmiy manbalar — xavfsiz."]),
    ],
    "9.2.2.03": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("ikki bosqichli autentifikatsiya", "parol va qo‘shimcha tasdiq (SMS yoki ilova kodi)"), ("parol menejeri", "parollarni xavfsiz saqlovchi dastur"),
            ("autentifikatsiya", "foydalanuvchi shaxsini tekshirish"), ("avtorizatsiya", "foydalanuvchiga huquqlar berish")],
            ["Autentifikatsiya — kimligini tekshirish, avtorizatsiya — nimaga ruxsat.", "2FA — ikkinchi tasdiq qo‘shadi."]),
        KX(0, "Kuchli parol: kamida 12 belgi, katta va kichik harf, raqam va maxsus belgi. Qaysi parollar kuchli? Barcha to‘g‘ri javoblarni belgilang.",
           [(p, strong(p)) for p in PW],
           ["Har shartni alohida tekshiring.", "12345678, qwerty2026, Parol — qisqa yoki belgilar turi yetarli emas."]),
    ],
    "9.2.2.04": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("plagiat", "boshqaning asarini o‘ziniki deb ko‘rsatish"), ("mualliflik huquqi", "asar muallifining qonuniy huquqlari"),
            ("Creative Commons", "muallif ruxsat bergan foydalanish shartlari litsenziyasi"), ("jamoat mulki (public domain)", "muddati o‘tgan, erkin foydalaniladigan asar")],
            ["Plagiat — o‘g‘irlash, litsenziya — ruxsat shartlari.", "Jamoat mulki — erkin."]),
        K(0, "Boshqa muallif materialidan qanday qonuniy foydalanish mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["manbani ko‘rsatib iqtibos keltirish", "Creative Commons litsenziyasi shartlariga rioya qilish", "muallifdan ruxsat olish",
           "o‘z nomidan nashr qilish", "manbasiz to‘liq ko‘chirib olish"], [0, 1, 2],
          ["Manba, litsenziya va ruxsat — qonuniy yo‘llar.", "Manbasiz ko‘chirish — plagiat."]),
    ],
    "9.2.2.05": [
        M(0, "Holatni unga mos tushuncha bilan moslashtiring.", [
            ("chatda hammasini KATTA HARFLAR bilan yozish", "baqirish (odobsizlik)"), ("internetda birovni muntazam haqorat qilish", "kiberbulling"),
            ("internetdagi xulq-atvor qoidalari", "netiket"), ("internetda qoldirilgan izlar", "raqamli iz")],
            ["Har holatning nomini eslang.", "Netiket — net + etiket."]),
        K(0, "Bolalarning internetdagi xavfsizligi uchun qaysi tavsiyalar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["uy manzili va telefon raqamini oshkor qilmaslik", "notanishlar bilan uchrashuvga bormaslik", "noqulay holatda kattalarga aytish",
           "parolni do‘stlarga aytish", "barcha do‘stlik so‘rovlarini qabul qilish"], [0, 1, 2],
          ["Shaxsiy ma’lumotni himoya qilish va kattalarga ishonish.", "Parol hech kimga aytilmaydi."]),
    ],
}

if __name__ == "__main__":
    add("9.2.2", QS)

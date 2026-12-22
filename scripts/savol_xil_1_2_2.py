"""1.2.2 Axborot hajmi (matn, tasvir, tovush, video, uzatish) — moslashtirish va ko'p javobli savollar."""
from math import ceil, log2

from savol_xil_yordam import K, M, add


def hajm(bits: int) -> str:
    """Bitlar → «… Kbayt / bayt / bit» (butun bo'lsa)."""
    if bits % 8:
        return f"{bits} bit"
    b = bits // 8
    if b % 1024 == 0:
        return f"{b // 1024} Kbayt"
    return f"{b:,} bayt".replace(",", " ")


QS = {
    "1.2.2.01": [
        M(0, "Alifbo quvvati N ni bitta belgining axborot vazni i bilan moslashtiring.",
          [(str(n), f"{int(log2(n))} bit") for n in (16, 64, 128, 512)],
          ["N = 2ⁱ: N ni hosil qilish uchun 2 ning nechanchi darajasi kerakligini toping.", "16 = 2⁴, 64 = 2⁶, 128 = 2⁷, 512 = 2⁹."], difficulty="easy"),
        K(1, "Qaysi qiymatlar 2 Kbayt ga teng? Barcha to‘g‘ri javoblarni belgilang.",
          ["2048 bayt", "16384 bit", "2000 bayt", "2048 bit", "1/512 Mbayt"], [0, 1, 4],
          ["2 Kbayt = 2 · 1024 = 2048 bayt = 2048 · 8 = 16384 bit; 1 Mbayt / 512 = 1024 / 512 = 2 Kbayt.",
           "2000 bayt — 1000 lik emas, 1024 lik birlik; 2048 bit = 256 bayt."]),
    ],
    "1.2.2.02": [
        M(0, "Matndagi belgilar soni K va belgi vazni i ni matn hajmi I = K · i bilan moslashtiring.",
          [(f"K = {k}, i = {i} bit", hajm(k * i)) for k, i in ((100, 8), (1024, 8), (2048, 16), (64, 4))],
          ["I = K · i bitni hisoblab, baytga (: 8), keyin Kbaytga (: 1024) o‘tkazing.",
           "100 · 8 = 800 bit = 100 bayt; 1024 · 8 bit = 1 Kbayt; 2048 · 16 bit = 4 Kbayt; 64 · 4 = 256 bit = 32 bayt."]),
        K(0, "16 bitli Unicode da yozilgan matn hajmi 1 Kbayt. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["matn 512 ta belgidan iborat", "hajm 8192 bit", "8 bitli kodlashda hajm 512 bayt bo‘ladi",
           "matn 1024 ta belgidan iborat", "hajm 4096 bit"], [0, 1, 2],
          ["1 Kbayt = 8192 bit; K = 8192 : 16 = 512 belgi.", "8 bitli kodlashda 512 · 8 = 4096 bit = 512 bayt."]),
    ],
    "1.2.2.03": [
        M(0, "Berilganlarga ko‘ra noma’lumni moslashtiring.", [
            ("I = 1 Kbayt, i = 8 bit, K = ?", "1024 ta belgi"), ("I = 600 bit, K = 100, i = ?", "6 bit"),
            ("I = 600 bit, K = 100, N = ?", "64 ta belgi"), ("I = 2 Kbayt, K = 2048, i = ?", "8 bit")],
            ["K = I : i, i = I : K, N = 2ⁱ; hajmni avval bitga o‘tkazing.",
             "8192 : 8 = 1024; 600 : 100 = 6 bit → N = 2⁶ = 64; 16384 : 2048 = 8 bit."]),
        K(0, "100 belgili xabarning hajmi 500 bit. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir belgi 5 bit", "alifbo quvvati 32 dan oshmaydi", "alifbo quvvati 64 bo‘lishi mumkin", "xabar hajmi 62,5 bayt",
           "bir belgi 1 bayt"], [0, 1, 3],
          ["i = 500 : 100 = 5 bit; N ≤ 2⁵ = 32.", "500 : 8 = 62,5 bayt; 64 belgili alifbo uchun 6 bit kerak bo‘lardi."]),
    ],
    "1.2.2.04": [
        M(0, "Palitradagi ranglar sonini rang chuqurligi (bir piksel uchun bit) bilan moslashtiring.",
          [(str(n), f"{int(log2(n))} bit") for n in (2, 16, 256, 65536)],
          ["Ranglar soni N = 2ⁱ, i — rang chuqurligi.", "2 = 2¹, 16 = 2⁴, 256 = 2⁸, 65536 = 2¹⁶."], difficulty="easy"),
        K(0, "Rastr tasvir haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["piksellardan iborat", "kattalashtirilsa sifati yomonlashadi", "har piksel rangi bitlar bilan kodlanadi",
           "chiziq va aylana formulalari bilan tavsiflanadi", "kattalashtirilganda sifati o‘zgarmaydi"], [0, 1, 2],
          ["Rastr tasvir — piksellar to‘ri; kattalashtirilsa piksellar ko‘rinib qoladi.",
           "Formulalar bilan tavsiflanish va sifat yo‘qolmasligi — vektor tasvir xossasi."]),
    ],
    "1.2.2.05": [
        M(0, "Tasvir o‘lchami va ranglar sonini uning hajmi bilan moslashtiring.",
          [(f"{w} × {h}, {n} rang", hajm(w * h * int(log2(n)))) for w, h, n in ((100, 100, 256), (64, 64, 2), (128, 128, 16), (32, 32, 65536))],
          ["V = eni · bo‘yi · i, i = log₂(ranglar soni).",
           "100·100·8 bit = 10 000 bayt; 64·64·1 bit = 512 bayt; 128·128·4 bit = 8 Kbayt; 32·32·16 bit = 2 Kbayt."]),
        K(2, "256 × 256 o‘lchamli tasvir hajmi 32 Kbayt. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir piksel 4 bit", "palitrada 16 xil rang", "palitrada 256 xil rang", "piksellar soni 65536", "bir piksel 1 bayt"], [0, 1, 3],
          ["Piksellar: 256 · 256 = 65536; hajm 32 · 1024 · 8 = 262144 bit.", "i = 262144 : 65536 = 4 bit → 2⁴ = 16 rang."]),
    ],
    "1.2.2.06": [
        M(1, "HEX rang kodini rangi bilan moslashtiring.", [
            ("#FF0000", "qizil"), ("#00FF00", "yashil"), ("#0000FF", "ko‘k"), ("#FFFFFF", "oq")],
            ["#RRGGBB: juft-juft raqamlar — qizil, yashil, ko‘k tashkil etuvchilar (00 — yo‘q, FF — to‘liq).",
             "FF0000 — faqat qizil; 00FF00 — yashil; 0000FF — ko‘k; FFFFFF — hammasi to‘liq: oq."], difficulty="easy"),
        K(0, "RGB modelida har tashkil etuvchi 8 bit bilan kodlanadi. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir piksel 24 bit", "ranglar soni 2²⁴ ≈ 16,7 million", "har tashkil etuvchi 256 xil qiymat oladi",
           "ranglar soni 256 · 3 = 768", "bir piksel 8 bit"], [0, 1, 2],
          ["3 tashkil etuvchi · 8 bit = 24 bit; ranglar 2²⁴ = 16 777 216.", "Ranglar ko‘paytiriladi (256³), qo‘shilmaydi."]),
    ],
    "1.2.2.07": [
        M(0, "Tovush fayli formulasidagi kattalikni ma’nosi bilan moslashtiring (V = f · i · t · k).", [
            ("f", "bir sekunddagi o‘lchovlar soni"), ("i", "bitta o‘lchovga ajratilgan bitlar"),
            ("t", "yozuv davomiyligi"), ("k", "kanallar soni (mono — 1, stereo — 2)")],
            ["f — diskretlash chastotasi, i — kodlash chuqurligi.", "t — vaqt (sekund), k — kanallar soni."], difficulty="easy"),
        K(0, "Qaysi o‘zgarish tovush fayli hajmini 2 marta oshiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["monodan stereoga o‘tish", "chastotani 22 kHz dan 44 kHz ga oshirish", "kodlash chuqurligini 8 bitdan 16 bitga oshirish",
           "davomiylikni 2 marta qisqartirish", "kodlash chuqurligini 16 bitdan 24 bitga oshirish"], [0, 1, 2],
          ["V = f · i · t · k — har ko‘paytuvchi 2 marta oshsa, hajm ham 2 marta oshadi.",
           "Davomiylik qisqarsa hajm kamayadi; 16 → 24 bit — 1,5 marta."]),
    ],
    "1.2.2.08": [
        M(0, "Video tushunchasini ma’nosi bilan moslashtiring.", [
            ("kadr chastotasi", "bir sekunddagi kadrlar soni (fps)"), ("bitreyt", "ijroning bir sekundiga to‘g‘ri keladigan bitlar"),
            ("ruxsat (o‘lcham)", "kadrdagi piksellar soni (eni × bo‘yi)"), ("kodek", "videoni siqish va ochish dasturi")],
            ["Har tushunchaning kalit so‘zini eslang: kadr — fps, bit/s — bitreyt.", "O‘lcham — piksellar, kodek — siqish."]),
        K(0, "Qaysilari video fayl formatlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["MP4", "AVI", "MKV", "MP3", "PNG"], [0, 1, 2],
          ["MP4, AVI, MKV — video konteynerlar.", "MP3 — tovush, PNG — rasm formati."], difficulty="easy"),
    ],
    "1.2.2.09": [
        M(0, "Uzatish tezligi va vaqtini uzatilgan axborot hajmi bilan moslashtiring.",
          [(f"{v} bit/s, {t}", hajm(v * s)) for v, t, s in ((1024, "8 s", 8), (256, "4 s", 4), (8192, "10 s", 10), (64, "1 min", 60))],
          ["Hajm = tezlik · vaqt (vaqt sekundda).", "1024·8 bit = 1 Kbayt; 256·4 = 1024 bit = 128 bayt; 8192·10 bit = 10 Kbayt; 64·60 = 3840 bit = 480 bayt."]),
        K(0, "1 Mbayt fayl 8 sekundda uzatildi. Uzatish tezligi qaysi qiymatlarga teng? Barcha to‘g‘ri javoblarni belgilang.",
          ["1024 Kbit/s", "128 Kbayt/s", "1 Mbayt/s", "131072 bayt/s", "8 Mbit/s"], [0, 1, 3],
          ["Tezlik = hajm : vaqt = 1024 Kbayt : 8 s = 128 Kbayt/s = 131072 bayt/s.", "128 Kbayt/s · 8 = 1024 Kbit/s."]),
    ],
    "1.2.2.10": [
        M(0, "Alifbo quvvatini bitta belgini kodlash uchun kerakli eng kam bitlar soni bilan moslashtiring.",
          [(f"{n} ta belgi", f"{ceil(log2(n))} bit") for n in (26, 10, 33, 100)],
          ["Eng kichik i ni toping: 2ⁱ ≥ N.", "26 → 2⁵ = 32; 10 → 2⁴ = 16; 33 → 2⁶ = 64; 100 → 2⁷ = 128."]),
        K(0, "12 belgili parol 26 ta lotin bosh harfidan tuziladi; har belgi eng kam bitlar bilan, har parol butun baytlarda "
             "saqlanadi. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir belgi 5 bit", "bir parol 60 bit", "bir parol 8 bayt egallaydi", "bir parol 12 bayt egallaydi", "bir belgi 8 bit"], [0, 1, 2],
          ["26 ≤ 2⁵ → 5 bit; 12 · 5 = 60 bit.", "60 : 8 = 7,5 → yuqoriga yaxlitlanadi: 8 bayt."]),
    ],
}

if __name__ == "__main__":
    add("1.2.2", QS)

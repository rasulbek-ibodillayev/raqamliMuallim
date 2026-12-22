"""1.2.1b Sanoq sistemalari (taqqoslash, noma'lum asos, bitli amallar, haqiqiy sonlar) — moslashtirish va ko'p javobli."""
from fractions import Fraction

from savol_xil_yordam import K, KX, M, add, asos

V = lambda s, b: int(s, b)                        # noqa: E731


def kasr2(x: Fraction) -> str | None:
    """O'nlik kasrning ikkilik yozuvi (chekli bo'lsa, 8 xonagacha)."""
    s = ""
    for _ in range(8):
        if x == 0:
            return "0," + s + "₂"
        x *= 2
        s += "1" if x >= 1 else "0"
        x -= int(x)
    return None if x else "0," + s + "₂"


def ones(n): return bin(n).count("1")


QS = {
    "1.2.1b.01": [
        M(0, "Sonni o‘nlik qiymati bilan moslashtiring.",
          [(asos(V(s, b), b), str(V(s, b))) for s, b in (("10010110", 2), ("9A", 16), ("227", 8), ("1001", 3))],
          ["Har sonni yoyilgan shakl bilan o‘nlikka o‘tkazing.",
           "10010110₂ = 128 + 16 + 4 + 2 = 150; 9A₁₆ = 144 + 10 = 154; 227₈ = 128 + 16 + 7 = 151; 1001₃ = 27 + 1 = 28."]),
        KX(0, "Qaysi sonlar o‘nlik 100 dan katta? Barcha to‘g‘ri javoblarni belgilang.",
           [(asos(n, b), n > 100) for n, b in ((101, 2), (99, 16), (128, 8), (96, 16), (127, 2))],
           ["Sonlarni o‘nlikka o‘tkazib, 100 bilan solishtiring.",
            "1100101₂ = 101, 200₈ = 128, 1111111₂ = 127 — katta; 63₁₆ = 99, 60₁₆ = 96."]),
    ],
    "1.2.1b.02": [
        M(0, "Shartni unga mos eng kichik natural son bilan moslashtiring.", [
            ("ikkilik yozuvi 4 xonali", "8"), ("sakkizlik yozuvi 3 xonali", "64"),
            ("o‘n oltilik yozuvi 2 xonali", "16"), ("uchlik yozuvi 3 xonali", "9")],
            ["b asosdagi eng kichik k xonali son — 100…0 (k−1 ta nol), ya’ni b^(k−1).", "2³ = 8, 8² = 64, 16¹ = 16, 3² = 9."]),
        KX(2, "Qaysi sonlarning ikkilik yozuvida aynan 3 ta bir bor? Barcha to‘g‘ri javoblarni belgilang.",
           [(str(n), ones(n) == 3) for n in (7, 11, 12, 14, 16)],
           ["Sonlarni ikkilikka o‘tkazib, birlarni sanang.", "7 = 111, 11 = 1011, 14 = 1110 — uchtadan; 12 = 1100, 16 = 10000."]),
    ],
    "1.2.1b.03": [
        M(0, "O‘nlik kasrni ikkilik yozuvi bilan moslashtiring.",
          [(str(float(x)).replace(".", ","), kasr2(x)) for x in (Fraction(1, 2), Fraction(1, 4), Fraction(3, 4), Fraction(1, 8))],
          ["Kasr qismni 2 ga ketma-ket ko‘paytiring, butun qismlarni tartib bilan yozing.",
           "0,5 = 0,1₂; 0,25 = 0,01₂; 0,75 = 0,11₂; 0,125 = 0,001₂."]),
        KX(0, "Qaysi o‘nlik kasrlar ikkilikda chekli kasr bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
           [(s, kasr2(Fraction(s.replace(",", "."))) is not None) for s in ("0,5", "0,375", "0,1", "0,2", "0,625")],
           ["Kasr maxraji 2 ning darajasi bo‘lsa, ikkilikda chekli: 0,375 = 3/8, 0,625 = 5/8.",
            "0,1 = 1/10 va 0,2 = 1/5 — maxrajida 5 bor, ikkilikda cheksiz davriy kasr."]),
    ],
    "1.2.1b.04": [
        M(0, "Tenglikni noma’lum asos x bilan moslashtiring.", [
            ("21ₓ = 7", "3"), ("11ₓ = 6", "5"), ("100ₓ = 49", "7"), ("13ₓ = 11", "8")],
            ["Chap tomonni yoyilgan shaklda yozing: 21ₓ = 2x + 1, 100ₓ = x².",
             "2x + 1 = 7 → x = 3; x + 1 = 6 → x = 5; x² = 49 → x = 7; x + 3 = 11 → x = 8."]),
        KX(0, "24ₓ yozuvi qaysi asoslarda bo‘lishi mumkin? Barcha to‘g‘ri javoblarni belgilang.",
           [(str(b), b > 4) for b in (3, 4, 5, 8, 16)],
           ["Asos yozuvdagi eng katta raqamdan katta bo‘lishi kerak: 4 < x.", "x = 5, 8, 16 — mumkin; 3 va 4 da «4» raqami yo‘q."]),
    ],
    "1.2.1b.05": [
        M(0, "Sanoq sistemasini undagi eng katta raqam bilan moslashtiring.", [
            ("ikkilik", "1"), ("beshlik", "4"), ("sakkizlik", "7"), ("o‘n oltilik", "F")],
            ["b asosda raqamlar 0 dan b − 1 gacha.", "2 → 1, 5 → 4, 8 → 7, 16 → F (15)."], difficulty="easy"),
        KX(0, "Qaysi ikkilik sonlar 4 ga qoldiqsiz bo‘linadi? Barcha to‘g‘ri javoblarni belgilang.",
           [(asos(n, 2), n % 4 == 0) for n in (12, 20, 14, 32, 5)],
           ["Ikkilik son 4 ga bo‘linishi uchun oxirgi ikki raqami 00 bo‘lishi kerak.", "1100, 10100, 100000 — bo‘linadi; 1110 va 101 — yo‘q."]),
    ],
    "1.2.1b.06": [
        M(0, "Bitli amalni natijasi bilan moslashtiring.",
          [(e, str(eval(e))) for e in ("5 & 3", "5 | 3", "5 ^ 3", "5 << 1")],
          ["5 = 101₂, 3 = 011₂: & — ikkalasi 1, | — kamida bittasi 1, ^ — har xil bo‘lsa 1; << 1 — chapga surish (·2).",
           "101 & 011 = 001 = 1; 101 | 011 = 111 = 7; 101 ^ 011 = 110 = 6; 101 << 1 = 1010 = 10."]),
        KX(0, "Qaysi ifodalarning qiymati 8 ga teng? Barcha to‘g‘ri javoblarni belgilang.",
           [(e, eval(e) == 8) for e in ("1 << 3", "16 >> 1", "12 & 10", "6 | 1", "9 ^ 3")],
           ["Sonlarni ikkilikda yozib, amalni xona bo‘yicha bajaring.", "1 << 3 = 8; 16 >> 1 = 8; 1100 & 1010 = 1000 = 8; 6 | 1 = 7; 1001 ^ 0011 = 1010 = 10."]),
    ],
    "1.2.1b.07": [
        M(0, "Sonni 8 bitli qo‘shimcha kodi bilan moslashtiring.",
          [(asos(n, 10, belgi=False), format(n & 0xFF, "08b")) for n in (-1, -2, -128, -5)],
          ["Qo‘shimcha kod: |x| ning ikkilik yozuvini teskarilab (~), 1 qo‘shing.", "−5: 00000101 → 11111010 → 11111011."]),
        K(0, "8 bitli qo‘shimcha kod haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["eng katta bit 1 bo‘lsa, son manfiy", "−x = ~x + 1", "0 ning ikki xil ko‘rinishi bor", "eng kichik son −128",
           "eng katta son 128"], [0, 1, 3],
          ["8 bitda qo‘shimcha kod oralig‘i −128 … 127; eng katta bit — ishora.", "Nol yagona (00000000); 128 sig‘maydi."]),
    ],
    "1.2.1b.08": [
        M(0, "Suzuvchi nuqtali son qismini vazifasi bilan moslashtiring.", [
            ("mantissa", "sonning raqamlari (aniqligi)"), ("tartib (eksponenta)", "vergulning o‘rni (son kattaligi)"),
            ("ishora biti", "son musbat yoki manfiyligi")],
            ["Son M · 2^E ko‘rinishida saqlanadi.", "M — raqamlar, E — kattalik, alohida bit — ishora."], difficulty="easy"),
        K(0, "Suzuvchi nuqtali sonlar haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["0,1 ikkilikda aniq ifodalanmaydi", "son mantissa va tartib orqali saqlanadi", "har qanday o‘nlik kasr aniq saqlanadi",
           "juda katta va juda kichik sonlarni ifodalash mumkin", "faqat butun sonlarni saqlaydi"], [0, 1, 3],
          ["Mantissa va tartib tufayli keng oraliqdagi sonlar saqlanadi.", "Maxraji 2 ning darajasi bo‘lmagan kasrlar (0,1) taxminiy saqlanadi."]),
    ],
}

if __name__ == "__main__":
    add("1.2.1b", QS)

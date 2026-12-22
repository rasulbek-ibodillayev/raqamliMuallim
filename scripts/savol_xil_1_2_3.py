"""1.2.3 Kodlash (ASCII, notekis kod, Fano sharti, kombinatorika, juftlik biti) — moslashtirish va ko'p javobli."""
from itertools import product
from math import ceil, log2

from savol_xil_yordam import KX, M, add

CODE = {"A": "00", "B": "11", "C": "10", "D": "010", "E": "0110"}


def decode(bits: str) -> str | None:
    """Prefiks kod bo'yicha oxirigacha ochiladimi (ochilsa — xabar)."""
    out, cur = "", ""
    inv = {v: k for k, v in CODE.items()}
    for b in bits:
        cur += b
        if cur in inv:
            out, cur = out + inv[cur], ""
    return out if not cur else None


def fano(codes) -> bool:
    codes = list(codes)
    return len(set(codes)) == len(codes) and not any(i != j and b.startswith(a) for i, a in enumerate(codes) for j, b in enumerate(codes))


def shortest(codes) -> str:
    for n in range(1, 7):
        for w in ("".join(p) for p in product("01", repeat=n)):
            if fano([*codes, w]):
                return w
    raise ValueError(codes)


def words(alpha, n): return ["".join(p) for p in product(alpha, repeat=n)]


QS = {
    "1.2.3.01": [
        M(0, "Belgini uning ASCII dagi ikkilik kodi bilan moslashtiring.", [(f"«{c}»", format(ord(c), "08b")) for c in "ABa0"],
          ["Belgining o‘nlik kodini toping (A — 65, a — 97, 0 — 48), keyin 8 bitli ikkilik songa o‘tkazing.",
           "65 = 01000001, 66 = 01000010, 97 = 01100001, 48 = 00110000."]),
        KX(0, "Qaysi ikkilik kodlar ASCII da raqam belgilariga (0–9) tegishli? Barcha to‘g‘ri javoblarni belgilang.",
           [(format(n, "08b"), 48 <= n <= 57) for n in (53, 57, 65, 48, 47)],
           ["ASCII da «0» … «9» kodlari 48 … 57 (00110000 … 00111001).", "00110101 = 53, 00111001 = 57, 00110000 = 48; 65 — «A», 47 — «/»."]),
    ],
    "1.2.3.02": [
        M(0, "Kodlar: A — 00, B — 11, C — 10, D — 010, E — 0110. Ikkilik xabarni ochilgan matni bilan moslashtiring.",
          [("".join(CODE[c] for c in w), w) for w in ("AB", "CA", "DB", "EC")],
          ["Xabarni chapdan o‘qing: qaysi kod bilan boshlanayotganini toping va uni ajrating.",
           "0011 = 00|11; 1000 = 10|00; 01011 = 010|11; 011010 = 0110|10."]),
        KX(0, "Kodlar: A — 00, B — 11, C — 10, D — 010, E — 0110. Qaysi xabarlar oxirigacha ochiladi? Barcha to‘g‘ri javoblarni belgilang.",
           [(m, decode(m) is not None) for m in ("001110", "0101100", "0111", "100110", "0001")],
           ["Har xabarni chapdan kodlarga ajrating; oxirida ortiqcha bit qolmasligi kerak.",
            "00|11|10, 010|11|00, 10|0110 — ochiladi; 0111 va 0001 — «011…», «01» bilan boshlanadigan kod tugamaydi."]),
    ],
    "1.2.3.03": [
        KX(0, "Qaysi kodlar to‘plamlari Fano shartini qanoatlantiradi (birorta kod boshqasining boshi emas)? Barcha to‘g‘ri javoblarni belgilang.",
           [(", ".join(s), fano(s)) for s in (("0", "10", "110", "111"), ("00", "01", "10", "11"), ("0", "01", "11"),
                                               ("1", "01", "001", "000"), ("10", "101", "11"))],
           ["Har kodni qolganlarining boshi bilan solishtiring.", "«0» — «01» ning boshi; «10» — «101» ning boshi: shart buzilgan."]),
        M(0, "Kodlar to‘plamini Fano shartini buzayotgan juftlik bilan moslashtiring.", [
            ("0, 01, 11", "0 va 01"), ("1, 10, 00", "1 va 10"), ("00, 001, 11", "00 va 001"), ("10, 11, 110", "11 va 110")],
            ["Qisqa kodni olib, u qaysi uzunroq kodning boshida turganini toping.", "0 → 01; 1 → 10; 00 → 001; 11 → 110."]),
    ],
    "1.2.3.04": [
        M(0, "Kodlar to‘plamiga Fano shartini buzmaydigan eng qisqa (shu uzunlikdagilardan eng kichik) yangi kodni moslashtiring.",
          [(", ".join(s), shortest(s)) for s in (("0", "10"), ("0", "10", "110"), ("1", "01", "001"), ("00", "01", "11"))],
          ["Uzunligi 1, 2, 3 … bo‘lgan kodlarni tartib bilan sinab ko‘ring: yangi kod mavjudlarining boshi ham, davomi ham bo‘lmasin.",
           "0, 10 → 11; 0, 10, 110 → 111; 1, 01, 001 → 000; 00, 01, 11 → 10."]),
        KX(0, "Kodlar: A — 0, B — 10. C harfi uchun qaysi kodlar Fano shartini buzmaydi? Barcha to‘g‘ri javoblarni belgilang.",
           [(w, fano(["0", "10", w])) for w in ("11", "110", "01", "111", "100")],
           ["C kodi «0» yoki «10» bilan boshlanmasligi va ularning boshi bo‘lmasligi kerak.", "11, 110, 111 — mumkin; 01 (0 dan), 100 (10 dan) — yo‘q."]),
    ],
    "1.2.3.05": [
        M(0, "Alifbo quvvatini tekis kodda bir belgiga kerakli eng kam bitlar soni bilan moslashtiring.",
          [(f"{n} ta belgi", f"{ceil(log2(n))} bit") for n in (5, 20, 33, 100)],
          ["Eng kichik i ni toping: 2ⁱ ≥ N.", "5 → 8 (3 bit), 20 → 32 (5 bit), 33 → 64 (6 bit), 100 → 128 (7 bit)."]),
        KX(0, "Qaysi alifbolar uchun tekis kodda 4 bit yetarli? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{n} ta belgi", n <= 16) for n in (10, 16, 17, 9, 30)],
           ["4 bit bilan 2⁴ = 16 xil kod yoziladi.", "10, 16, 9 — yetarli; 17 va 30 uchun 5 bit kerak."]),
    ],
    "1.2.3.06": [
        M(0, "Alifbo va so‘z uzunligini so‘zlar soni N = mⁿ bilan moslashtiring.",
          [(f"{m} harfli alifbo, {n} uzunlik", str(m ** n)) for m, n in ((2, 5), (3, 3), (4, 3), (5, 2))],
          ["Har o‘ringa m ta harfdan biri qo‘yiladi: m · m · … · m = mⁿ.", "2⁵ = 32, 3³ = 27, 4³ = 64, 5² = 25."], difficulty="easy"),
        KX(0, "Qaysi holatlarda aynan 64 xil so‘z hosil bo‘ladi? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{m} harfli alifbo, {n} uzunlik", m ** n == 64) for m, n in ((2, 6), (4, 3), (8, 2), (3, 4), (6, 2))],
           ["N = mⁿ ni hisoblang.", "2⁶ = 4³ = 8² = 64; 3⁴ = 81, 6² = 36."]),
    ],
    "1.2.3.07": [
        M(0, "A, B, C harflaridan tuzilgan 3 uzunlikdagi so‘zlar uchun shartni so‘zlar soni bilan moslashtiring.", [
            ("hammasi", str(len(words("ABC", 3)))), ("A bilan boshlanadiganlar", str(sum(w[0] == "A" for w in words("ABC", 3)))),
            ("A qatnashmaganlar", str(sum("A" not in w for w in words("ABC", 3)))),
            ("harflari har xil", str(sum(len(set(w)) == 3 for w in words("ABC", 3))))],
            ["Har o‘rin uchun nechta tanlov borligini ko‘paytiring.", "3³ = 27; 1 · 3 · 3 = 9; 2³ = 8; 3 · 2 · 1 = 6."]),
        KX(0, "{0, 1} alifbosidan tuzilgan 4 uzunlikdagi so‘zlar haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("jami 16 ta", len(words("01", 4)) == 16), ("aynan bitta 1 li so‘zlar 4 ta", sum(w.count("1") == 1 for w in words("01", 4)) == 4),
            ("aynan ikkita 1 li so‘zlar 6 ta", sum(w.count("1") == 2 for w in words("01", 4)) == 6),
            ("1 bilan boshlanadiganlar 4 ta", sum(w[0] == "1" for w in words("01", 4)) == 4),
            ("hammasi 0 bo‘lgan so‘zlar 2 ta", words("01", 4).count("0000") == 2)],
           ["Jami 2⁴ = 16; 1 ning o‘rnini tanlash: bitta — 4 usul, ikkita — 4 · 3 : 2 = 6.", "1 bilan boshlanadigan — 2³ = 8; 0000 — bitta."]),
    ],
    "1.2.3.08": [
        M(0, "Ikkilik kodlarning uzunlik shartini kodlar soni bilan moslashtiring.",
          [(t, str(sum(2 ** k for k in rng))) for t, rng in (("uzunligi 1 dan 3 gacha", range(1, 4)), ("uzunligi 1 dan 2 gacha", range(1, 3)),
                                                             ("uzunligi aynan 3", range(3, 4)), ("uzunligi 1 dan 4 gacha", range(1, 5)))],
          ["Har uzunlik uchun 2ᵏ ta kod bor; oraliqdagilarini qo‘shing.", "2 + 4 + 8 = 14; 2 + 4 = 6; 8; 2 + 4 + 8 + 16 = 30."]),
        KX(0, "Uchlik (0, 1, 2) kodlar haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("uzunligi 2 bo‘lganlar 9 ta", 3 ** 2 == 9), ("uzunligi 1 dan 2 gacha — 12 ta", 3 + 9 == 12), ("uzunligi 3 bo‘lganlar 27 ta", 3 ** 3 == 27),
            ("uzunligi 1 dan 3 gacha — 27 ta", 3 + 9 + 27 == 27), ("uzunligi 2 bo‘lganlar 6 ta", 3 ** 2 == 6)],
           ["Uzunligi k bo‘lgan uchlik kodlar 3ᵏ ta.", "1 dan 3 gacha: 3 + 9 + 27 = 39."]),
    ],
    "1.2.3.09": [
        M(0, "XOR (^) amalini natijasi bilan moslashtiring.",
          [(f"{a} XOR {b}", format(int(a, 2) ^ int(b, 2), "04b")) for a, b in (("1010", "0110"), ("1111", "0101"), ("0011", "0011"), ("1001", "0001"))],
          ["XOR: bitlar har xil bo‘lsa 1, bir xil bo‘lsa 0.", "1010 ^ 0110 = 1100; 1111 ^ 0101 = 1010; 0011 ^ 0011 = 0000; 1001 ^ 0001 = 1000."]),
        KX(0, "Har bayt juftlik biti bilan uzatiladi (1 lar soni juft bo‘lishi kerak). Qaysi baytlar xatosiz qabul qilingan bo‘lishi mumkin? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(b, b.count("1") % 2 == 0) for b in ("11000011", "10101010", "01110011", "00111100", "10000000")],
           ["Har baytdagi 1 larni sanang: juft bo‘lsa — xato aniqlanmaydi.", "4, 4, 4 — juft; 01110011 da 5, 10000000 da 1 — xato bor."]),
    ],
}

if __name__ == "__main__":
    add("1.2.3", QS)

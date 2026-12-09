"""Kurs 4-darsi: grafik hajm, Fano sharti, harf kodlarini 8/16 lik sistemaga, Vijener shifri. «2 (2)» fayli ikki ustunli —
matn aralashib ketgan, undan faqat toza savollar olindi; Scratch rasmli savollari olinmagan."""
import re

from ys_yordam import K, manba, split

SRC = manba()


def pick(i, value, opts=None):
    o = opts if opts is not None else split(SRC[i]["matn"])[1]
    assert value in o, (i, value, o)
    return o.index(value)


def prefix_free(codes):
    return len(set(codes)) == len(codes) and all(not b.startswith(a) for a in codes for b in codes if a != b)


K(1246, "5.2.03", 2, "easy", "Scratch da 3 xil sikl: repeat (n marta), forever (doim), repeat until (shart bajarilguncha).")
K(1251, "5.2.06", 0, "easy", "O‘z blokini (protsedura) yaratish: My Blocks → Make a Block.")
K(1264, "11.1.03", 2, "easy", "Autentifikatsiya — foydalanuvchi haqiqiyligini (parol, barmoq izi) tekshirish.",
  text="… — foydalanuvchining haqiqiyligi tekshiriladi va shu asosda u tizimda ishlashi mumkinligi yoki mumkin emasligi "
       "belgilanadi. Jumlani to‘ldiring.", opts=["avtorizatsiya", "identifikatsiya", "autentifikatsiya", "login"])
K(1270, "1.2.2.09", 1, "medium", "640 · 480 · 24 = 7 372 800 bit; 7 372 800 : 14 400 = 512 s.",
  text="Rang chuqurligi 24 bit, tasvir 640×480 piksel. Uni 14 400 bit/s tezlikli modem bilan uzatish necha sekund davom etadi?")
K(1271, "1.2.2.05", 3, "hard", "320 KB = 2 621 440 bit; : (640 · 480) ≈ 8,5 → piksel uchun 8 bit; 2⁸ = 256 rang.", tur=2)
K(1272, "1.2.2.05", 0, "hard", "40 KB = 327 680 bit; : 307 200 ≈ 1,07 → 1 bit; 2¹ = 2 rang.", tur=2)
K(1273, "1.2.2.09", 2, "medium", "100 · 30 · 60 = 180 000 bayt = 1 440 000 bit; : 28 800 = 50 s.")

SHORT = {1274: ("A – 10; B – 11; C – 000; D – 001; F – 010", ["bu mumkin emas", "A harfi uchun – 0", "C harfi uchun – 00", "F harfi uchun – 01"]),
         1279: ("A – 1; B – 0100; C – 000; D – 011; F – 0101", ["G harfi uchun – 11", "C harfi uchun – 00", "D harfi uchun – 01", "bu mumkin emas"])}
for i, (cs, opts) in SHORT.items():
    base = dict(re.findall(r"([A-G]) – ([01]+)", cs))
    good = [k for k, o in enumerate(opts) if (m := re.match(r"([A-G]) harfi uchun – ([01]+)", o)) and m.group(1) in base
            and len(m.group(2)) < len(base[m.group(1)]) and prefix_free(list({**base, m.group(1): m.group(2)}.values()))]
    key = good[0] if len(good) == 1 else opts.index("bu mumkin emas")
    K(i, "1.2.3.03", key, "hard", f"Kodlar: {cs}. Fano shartini saqlaydigan qisqartirish — «{opts[key]}».",
      text=f"Ikkilik notekis kod (Fano sharti bajariladi): {cs}. Bitta harf kodini qisqartirish kerak, qolganlari o‘zgarmaydi va "
           "xabar baribir bir xil dekodlanishi kerak. Qaysi usul to‘g‘ri?", opts=opts)

# --- Harflar 0..4 sonlarining ikkilik kodi bilan (bir xonalilar oldida 0) → 8 lik / 16 lik ---
BIN = ["00", "01", "10", "11", "100"]
CYR = str.maketrans("AEKMHOPCTXBaeopcx", "АЕКМНОРСТХВаеорсх")       # lotincha o'xshash harflar → kirillcha
for i in range(1284, 1290):
    t = SRC[i]["matn"]
    letters = [x.strip().translate(CYR) for x in re.search(r"\) ?(.+?) harflarini", t).group(1).split(",")]
    word = re.search(r"\. ?(\w+) so.zini", t).group(1).translate(CYR)
    base = 8 if "sakkizlik" in t else 16
    bits = "".join(BIN[letters.index(ch)] for ch in word)
    val = int(bits, 2)
    ans = oct(val)[2:] if base == 8 else hex(val)[2:].upper()
    _s, opts = split(t)
    opts = [o.replace("С", "C") for o in opts]
    K(i, "1.2.3.01", pick(i, ans, opts), "hard",
      f"{', '.join(f'{c}={BIN[k]}' for k, c in enumerate(letters))}. {word} → {bits} → {'triadalar' if base == 8 else 'tetradalar'} "
      f"bo‘yicha {ans}.", opts=opts)
for i in (1290, 1291):
    t = SRC[i]["matn"]
    code = dict(re.findall(r"([ABCD])-([01]+)", t))
    word = re.search(r"([ABCD]{4,}) xabari", t).group(1)
    bits = "".join(code[c] for c in word)
    base = 8 if "sakkizlik" in t else 16
    ans = oct(int(bits, 2))[2:] if base == 8 else hex(int(bits, 2))[2:].upper()
    K(i, "1.2.3.02", pick(i, ans), "hard", f"{word} → {bits} → {ans}.")

# --- Vijener (ingliz alifbosi, kalit harflari faqat harflarga qo'llanadi) ---
A = "abcdefghijklmnopqrstuvwxyz"


def vig(text, key, sign):
    key = [A.index(c) for c in key.lower() if c in A]
    out, n = [], 0
    for ch in text.lower():
        if ch in A:
            out.append(A[(A.index(ch) + sign * key[n % len(key)]) % 26])
            n += 1
        else:
            out.append(ch)
    return "".join(out)


for i in (1292, 1293, 1294, 1295, 1298, 1299, 1300, 1301):
    t = SRC[i]["matn"]
    _s, opts = split(t)
    if "deshifrlang" in t:
        ct, key = re.search(r"T1=“(.+?)”; kalit: K=”(\w+)”", t).groups()
        ans = vig(ct, key, -1)
        why = f"Har harfdan kalit harfining o‘rni ayiriladi (a = 0): «{ct}» − «{key}» → «{ans}»."
    else:
        word, key = re.search(r"“(\w+)” so.zini “(\w+)” kalit", t).groups()
        ans = vig(word, key, +1)
        why = f"Har harfga kalit harfining o‘rni qo‘shiladi (a = 0, kalit takrorlanadi): {word.lower()} + {key} → {ans}."
    if ans not in opts:
        print("  Vijener: javob variantlarda yo‘q, olinmadi:", i, ans)
        continue
    K(i, "11.1.04", opts.index(ans), "hard", why)

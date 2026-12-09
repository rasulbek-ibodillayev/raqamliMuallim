"""Kurs 23-darsi: mantiqiy ifodalar (ЕГЭ 15): sonli shartlar, ismlar bo'yicha shartlar, ДЕЛ(n, m) va A parametrli formulalar.
Hamma javob to'liq tekshiruv (brute force) bilan topiladi va manba variantlari bilan solishtiriladi. 10 o'zgaruvchili tizimlar
(matni kesilgan) olinmagan."""
import re

from ys_yordam import K, manba, split

SRC = manba()
VOW = set("АЕЁИОУЫЭЮЯ")


def imp(a, b):
    return (not a) or b


def D(n, m):
    return n % m == 0


def opts_of(i):
    return re.findall(r"[a-d]\)\s*(\S+)", SRC[i]["matn"])


def put(i, value, why, text=None, dars="3.1.1.09", d="hard"):
    o = opts_of(i)
    assert str(value) in o, (i, value, o)
    K(i, dars, o.index(str(value)), d, why, text=text, opts=o)


# --- Sonli shartlar ---
for i, f in {991: lambda X: imp(X < 15 and 2 * X > 23, X < 14 and X > 15), 992: lambda X: not imp(D(X, 5), D(X, 25))}.items():
    good = [o for o in opts_of(i) if f(int(o))]
    assert len(good) == 1, (i, good)
    put(i, good[0], f"Har variantni qo‘yib tekshiramiz: faqat X = {good[0]} da ifoda rost.", dars="3.1.1.05", d="medium")
for i, (name, f) in {993: ("C", lambda v: (v < 45 or v < 18) and not (v + 1 < 45) and not (v + 1 < 18)),
                     994: ("A", lambda v: v != 18 and imp(18 < v, 16 > v) and imp(v < 18, v > 16)),
                     995: ("B", lambda v: v != 45 and imp(45 > v, 18 == v) and imp(v > 45, 18 == 45))}.items():
    good = [o for o in opts_of(i) if f(int(o))]
    assert len(good) == 1, (i, good)
    put(i, good[0], f"Variantlarni ifodaga qo‘yamiz: faqat {name} = {good[0]} da hamma qism rost.", dars="3.1.1.05", d="medium")

# --- Ismlar (rus alifbosi unlilari: А Е Ё И О У Ы Э Ю Я) ---
v = lambda w, k: w[k].upper() in VOW
NAMES = {
    1001: (False, lambda w: imp(v(w, 0), not v(w, 3)), "(1-harf unli → 4-harf undosh)"),
    1006: (True, lambda w: imp(v(w, 0), v(w, 1)) and v(w, -1), "(1-harf unli → 2-harf unli) ∧ oxirgi harf unli"),
    1011: (True, lambda w: imp(v(w, 1), v(w, 0)) and not v(w, -1), "(2-harf unli → 1-harf unli) ∧ oxirgi harf undosh"),
    1016: (False, lambda w: v(w, 0) or not v(w, 3), "1-harf unli ∨ 4-harf undosh"),
    1021: (True, lambda w: v(w, 0) and (not v(w, 3) or len(w) == 4), "1-harf unli ∧ (4-harf undosh ∨ ism 4 harfli)"),
    1026: (True, lambda w: imp(v(w, 2), not (not v(w, 0) or sum(map(lambda c: c.upper() in VOW, w)) == 4)),
           "3-harf unli → ¬(1-harf undosh ∨ ismda 4 ta unli)"),
    1036: (False, lambda w: imp(v(w, 0) and not v(w, -1), not v(w, 2)), "(1-harf unli ∧ oxirgi undosh) → 3-harf undosh"),
    1046: (True, lambda w: imp(not v(w, 0), not v(w, -1)) and imp(v(w, 0), v(w, -1)),
           "(1-harf undosh → oxirgi undosh) ∧ (1-harf unli → oxirgi unli)"),
}
for i, (want, f, desc) in NAMES.items():
    names = [SRC[i + k]["matn"].split()[0] for k in range(1, 5)]
    good = [w for w in names if f(w) == want]
    if i == 1046:
        good = [max(good, key=len)] if good else []
    if len(good) != 1:
        print("  ism: noaniq, olinmadi:", i, good)
        continue
    K(i, "3.1.1.05", names.index(good[0]), "medium",
      f"Har ismni tekshiramiz (unlilar: А, Е, Ё, И, О, У, Ы, Э, Ю, Я): faqat {good[0]} uchun ifoda {'rost' if want else 'yolg‘on'}.",
      text=f"Qaysi ism uchun quyidagi ifoda {'rost' if want else 'yolg‘on'}? {desc}" + (" Bir nechta bo‘lsa, eng uzunini tanlang." if i == 1046 else ""),
      opts=names)

# --- ДЕЛ(n, m): n m ga bo'linadi; formula hamma musbat butun x uchun rost bo'ladigan A ---
X = range(1, 5001)
DEL = {
    1051: ("min", lambda A: all(imp(D(x, A), not D(x, 21) or D(x, 35)) for x in X)),
    1052: ("max", lambda A: A < 50 and all(imp(not D(x, A), imp(D(x, 10), not D(x, 12))) for x in X)),
    1053: ("max", lambda A: A < 50 and all(imp(not D(x, A), imp(D(x, 10), not D(x, 18))) for x in X)),
    1054: ("max", lambda A: D(90, A) and all(imp(not D(x, A), imp(D(x, 15), not D(x, 20))) for x in X)),
    1055: ("max", lambda A: D(120, A) and all(imp(not D(x, A), imp(D(x, 18), not D(x, 24))) for x in X)),
    1056: ("max", lambda A: D(70, A) and all(imp(D(x, 28), imp(not D(x, A), not D(x, 21))) for x in X)),
    1057: ("max", lambda A: D(120, A) and all(imp(D(x, 36), imp(not D(x, A), not D(x, 45))) for x in X)),
    1058: ("min", lambda A: D(A, 45) and all(imp(D(750, x), imp(not D(A, x), not D(120, x))) for x in X)),
    1059: ("min", lambda A: D(A, 40) and all(imp(D(780, x), imp(not D(A, x), not D(180, x))) for x in X)),
    1060: ("min", lambda A: all(imp(D(x, 3), not D(x, 5)) or x + A >= 90 for x in X)),
}
for i, (kind, ok) in DEL.items():
    cands = [int(o) for o in opts_of(i)]
    sols = [A for A in range(1, 2001) if ok(A)] if kind == "min" else [A for A in range(1, 201) if ok(A)]
    val = min(sols) if kind == "min" else max(sols)
    put(i, val, f"A ni ketma-ket tekshiramiz (x = 1…5000 uchun formula rost bo‘lishi kerak): eng {'kichik' if kind == 'min' else 'katta'} mos A = {val}.",
        dars="3.1.1.09")
    assert val in cands

# --- A parametrli tengsizliklar (x, y — manfiy bo'lmagan butun sonlar) ---
R = range(0, 121)
PAR = {
    1061: ("max", lambda A: all(x + 3 * y > A or y < 30 or x < 30 for x in R for y in R)),
    1062: ("min", lambda A: all(4 * x + 3 * y < A or x >= y or y >= 13 for x in R for y in R)),
    1063: ("min", lambda A: all(2 * x + 3 * y < A or x > y or y > 24 for x in R for y in R)),
    1064: ("min", lambda A: all(4 * x + 3 * y < A or x > y or y > 13 for x in R for y in R)),
    1065: ("min", lambda A: all(3 * x + 7 * y < A or x >= y or y > 6 for x in R for y in R)),
    1066: ("min", lambda A: all(x + 2 * y < A or y > x or x > 60 for x in R for y in R)),
    1067: ("min", lambda A: all(x >= 12 or 3 * x < y or x * y < A for x in R for y in R)),
    1068: ("max", lambda A: all(imp(x <= 9, x * x <= A) and imp(y * y <= A, y <= 9) for x in R for y in R)),
    1069: ("min", lambda A: all(x * y < A or x < y or x >= 12 for x in R for y in R)),
    1070: ("min", lambda A: all(x * y < A or y > x or x >= 8 for x in R for y in R)),
}
for i, (kind, ok) in PAR.items():
    cands = sorted(int(o) for o in opts_of(i))
    sols = [A for A in range(0, 400) if ok(A)]
    val = min(sols) if kind == "min" else max(sols)
    put(i, val, f"Ifoda yolg‘on bo‘ladigan (x, y) juftlarni tahlil qilamiz: hamma x, y uchun rost bo‘ladigan eng "
                f"{'kichik' if kind == 'min' else 'katta'} A = {val}.", dars="3.1.1.09")

"""Shablon generatori (13c, 1-navbat — rasmsiz hisoblash savollari).

Har shablon: tasodifiy sonlar → savol matni; to'g'ri javobni dastur hisoblaydi; noto'g'ri variantlar odatiy xatolardan
(sanoq asosini adashtirish, 8 ga bo'lishni unutish, havolani noto'g'ri siljitish …). OGE/EGE faqat tur namunasi —
matn olinmaydi, savollar o'zimizniki. Model ishlatilmaydi: natija takrorlanadi (urug' bir xil — savol bir xil).

    from ai_service import generator
    q = generator.make("sanoq_otkazish", seed=7)      # Question
    generator.KINDS                                    # tur → (mavzu kodi, funksiya)
"""
import fnmatch
import ipaddress
import itertools
import random
import string
from dataclasses import asdict, dataclass, field

LETTERS = "ABCD"
DIGITS = string.digits + string.ascii_uppercase


@dataclass
class Question:
    kind: str
    topic: str
    text: str
    options: list[str]
    key: int                                    # 0 dan (options indeksi)
    explanation: str
    params: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return asdict(self)


class _Retry(Exception):
    """Tasodifiy qiymatlar yaroqsiz (masalan 4 ta har xil variant chiqmadi) — boshqa sonlar bilan qayta."""


def to_base(n: int, base: int) -> str:
    if n == 0:
        return "0"
    out = []
    neg, n = n < 0, abs(n)
    while n:
        n, r = divmod(n, base)
        out.append(DIGITS[r])
    return ("-" if neg else "") + "".join(reversed(out))


def _sub(base: int) -> str:
    return str(base).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def _num(value: int, base: int) -> str:
    return f"{to_base(value, base)}{_sub(base)}"


def _fmt(x) -> str:
    if isinstance(x, float):
        s = f"{x:.2f}".rstrip("0").rstrip(".")
        return s.replace(".", ",")
    return str(x)


def _options(rng: random.Random, correct, wrong: list, unit: str = "") -> tuple[list[str], int]:
    """To'g'ri javob + 3 ta har xil noto'g'ri (odatiy xatolar birinchi). Yetmasa — _Retry."""
    right = _fmt(correct) + unit
    seen, picked = {right}, []
    for w in wrong:
        s = _fmt(w) + unit
        if s not in seen and len(picked) < 3:
            seen.add(s)
            picked.append(s)
    if len(picked) < 3:
        raise _Retry
    opts = picked + [right]
    rng.shuffle(opts)
    return opts, opts.index(right)


# --- 1.2.1 sanoq sistemalari -----------------------------------------------------------------------------------------

def sanoq_otkazish(rng):
    src, dst = rng.choice([(10, 2), (2, 10), (8, 2), (2, 16), (16, 8), (10, 16), (8, 10), (16, 10), (10, 8)])
    n = rng.randint(40, 500)
    right = to_base(n, dst)
    wrong = [to_base(n + d, dst) for d in (1, -1, 2)]
    if dst != 10:
        wrong.insert(0, right[::-1])                                     # qoldiqlarni teskari yozmaslik
    shown = to_base(n, src)
    if src != 10 and shown.isdigit():                                     # yozuvni o'nlik son deb o'qish
        wrong.insert(0, to_base(int(shown), dst))
    opts, key = _options(rng, right, wrong)
    return (f"{_num(n, src)} sonini {dst} lik sanoq sistemasida yozing.", opts, key,
            f"{_num(n, src)} = {n}₁₀ = {right}{_sub(dst)}.", {"n": n, "src": src, "dst": dst})


def sanoq_taqqoslash(rng):
    values = rng.sample(range(60, 400), 4)
    bases = [2, 8, 16, 10]
    rng.shuffle(bases)
    biggest = rng.random() < 0.5
    target = max(values) if biggest else min(values)
    shown = [_num(v, b) for v, b in zip(values, bases)]
    right = shown[values.index(target)]
    others = [s for s in shown if s != right]
    word = "eng katta" if biggest else "eng kichik"
    opts = others + [right]
    rng.shuffle(opts)
    expl = "; ".join(f"{s} = {v}" for s, v in zip(shown, values))
    return (f"Quyidagi sonlardan {word} sonni toping.", opts, opts.index(right), expl + ".",
            {"values": values, "bases": bases, "biggest": biggest})


def sanoq_amal(rng):
    a, b = rng.randint(20, 200), rng.randint(20, 200)
    ba, bb = rng.choice([(8, 2), (16, 8), (2, 16), (16, 2), (8, 16)])
    dst = rng.choice([10, 8, 16, 2])
    if dst == 2 and a + b > 255:
        raise _Retry
    s = a + b
    right = to_base(s, dst)
    wrong = [to_base(s + d, dst) for d in (1, -1, 8, -2)]
    opts, key = _options(rng, right, wrong)
    return (f"{_num(a, ba)} + {_num(b, bb)} yig‘indini {dst} lik sanoq sistemasida toping.", opts, key,
            f"{a} + {b} = {s}₁₀ = {right}{_sub(dst)}.", {"a": a, "b": b, "ba": ba, "bb": bb, "dst": dst})


# --- 1.2.2 axborot hajmi ---------------------------------------------------------------------------------------------

def rasm_hajmi(rng):
    w, h = rng.choice([64, 128, 256, 512, 1024]), rng.choice([32, 64, 128, 256, 512])
    bits = rng.choice([1, 2, 4, 8, 16, 24])
    colors = 2 ** bits
    kb = w * h * bits / 8 / 1024
    if kb != int(kb) or kb < 1:
        raise _Retry
    kb = int(kb)
    wrong = [w * h * bits // 1024, kb * 2, kb // 2 if kb > 1 else kb * 4, kb * 8]
    if colors <= 256:
        wrong.insert(0, int(w * h * colors / 8 / 1024))                  # rang sonini bit deb olish
    opts, key = _options(rng, kb, wrong, " Kbayt")
    color_text = f"{colors} xil rangli" if bits < 24 else "har nuqtasi 24 bit bilan kodlangan (True Color)"
    return (f"O‘lchami {w}×{h} piksel, {color_text} rastrli tasvir xotirada qancha joy egallaydi?", opts, key,
            f"Bir piksel uchun {bits} bit (2^{bits} = {colors}); {w}·{h}·{bits} bit / 8 / 1024 = {kb} Kbayt.",
            {"w": w, "h": h, "bits": bits})


def tovush_hajmi(rng):
    khz = rng.choice([8, 16, 32, 48, 64])
    depth = rng.choice([8, 16, 24, 32])
    ch = rng.choice([1, 2])
    sec = rng.choice([15, 30, 60, 64, 120, 128])
    total_kb = khz * 1000 * depth * ch * sec / 8 / 1024
    if total_kb != int(total_kb):
        raise _Retry
    total_kb = int(total_kb)
    wrong = [total_kb * 8, total_kb * 2 if ch == 2 else total_kb * 2, total_kb // 2 if ch == 2 else total_kb * 3,
             int(khz * 1024 * depth * ch * sec / 8 / 1024), total_kb // 2]
    if ch == 2:
        wrong.insert(0, total_kb // 2)                                   # stereoni unutish
    opts, key = _options(rng, total_kb, wrong, " Kbayt")
    kanal = "stereo (2 kanal)" if ch == 2 else "mono (1 kanal)"
    return (f"Tovush {khz} kGs chastota va {depth} bitli kodlash bilan {kanal} rejimida {sec} soniya yozildi. "
            f"Siqilmagan fayl hajmini toping.", opts, key,
            f"{khz}000·{depth}·{ch}·{sec} bit / 8 / 1024 = {total_kb} Kbayt.",
            {"khz": khz, "depth": depth, "ch": ch, "sec": sec})


def matn_hajmi(rng):
    pages, lines, chars = rng.choice([8, 10, 16, 20, 32, 40]), rng.choice([32, 40, 48, 64]), rng.choice([48, 60, 64, 72])
    bits = rng.choice([8, 16])
    kb = pages * lines * chars * bits / 8 / 1024
    if kb != int(kb):
        raise _Retry
    kb = int(kb)
    other = 16 if bits == 8 else 8
    wrong = [int(pages * lines * chars * other / 8 / 1024), kb * 8, pages * lines * chars * bits // 1024, kb * 4]
    opts, key = _options(rng, kb, wrong, " Kbayt")
    kod = "Unicode (har belgi 16 bit)" if bits == 16 else "har belgi 8 bit"
    return (f"Matn {pages} sahifa, har sahifada {lines} qator, har qatorda {chars} belgi. Kodlash: {kod}. "
            f"Matn hajmini toping.", opts, key,
            f"{pages}·{lines}·{chars}·{bits} bit / 8 / 1024 = {kb} Kbayt.",
            {"pages": pages, "lines": lines, "chars": chars, "bits": bits})


# --- 1.2.3 kodlash va kombinatorika ------------------------------------------------------------------------------------

def minimal_bit(rng):
    low, high = 0, rng.choice([20, 50, 100, 120, 200, 300, 500, 1000])
    count = rng.choice([10, 24, 50, 60, 80, 100, 144, 200])
    values = high - low + 1
    bits = (values - 1).bit_length()
    total = bits * count
    total_bytes = -(-total // 8)
    wrong = [(values).bit_length() * count if (values).bit_length() != bits else (bits + 1) * count,
             (bits - 1) * count, total_bytes, high * count // 8]
    opts, key = _options(rng, total, wrong, " bit")
    return (f"Sensor har o‘lchashda {low} dan {high} gacha butun son yozadi; har natija bir xil va eng kam bitlar soni "
            f"bilan kodlanadi. {count} ta o‘lchash natijasi necha bit joy egallaydi?", opts, key,
            f"{values} xil qiymat → 2^{bits} ≥ {values}, demak {bits} bit; {bits}·{count} = {total} bit.",
            {"high": high, "count": count})


def kodlar_soni(rng):
    k = rng.choice([2, 3, 4, 5])
    n = rng.choice([3, 4, 5, 6]) if k <= 3 else rng.choice([2, 3, 4])
    symbols = {2: "nuqta va tire", 3: "uch xil signal (qizil, sariq, yashil)", 4: "A, B, C, D harflari",
               5: "5 xil harf"}[k]
    exact = rng.random() < 0.5
    right = k ** n if exact else sum(k ** i for i in range(1, n + 1))
    wrong = [k * n, n ** k, k ** (n - 1), k ** n if not exact else sum(k ** i for i in range(1, n + 1)),
             k ** (n + 1)]
    opts, key = _options(rng, right, wrong)
    length = f"uzunligi aniq {n}" if exact else f"uzunligi 1 dan {n} gacha"
    return (f"{symbols[0].upper() + symbols[1:]} yordamida {length} bo‘lgan nechta har xil kod tuzish mumkin?", opts, key,
            (f"Har o‘ringa {k} tanlov: {k}^{n} = {right}." if exact else
             " + ".join(f"{k}^{i}" for i in range(1, n + 1)) + f" = {right}."),
            {"k": k, "n": n, "exact": exact})


def _is_prefix_free(codes: list[str]) -> bool:
    """Fano sharti: kodlar har xil va hech biri boshqasining boshlanishi emas."""
    return len(set(codes)) == len(codes) and not any(
        i != j and b.startswith(a) for i, a in enumerate(codes) for j, b in enumerate(codes))


def fano(rng):
    """Berilgan kodlarga Fano shartini buzmasdan qo'shiladigan eng qisqa kod (bir nechta bo'lsa — son qiymati kichigi)."""
    for _ in range(200):
        n_known = rng.choice([3, 4])
        letters = rng.sample("ABDEKLMNOPRST", n_known + 1)
        known = []
        for _ in range(n_known):
            cand = "".join(rng.choice("01") for _ in range(rng.randint(2, 4)))
            if _is_prefix_free(known + [cand]):
                known.append(cand)
        if len(known) != n_known:
            continue
        free = sorted((c for length in range(1, 6) for c in map("".join, itertools.product("01", repeat=length))
                       if _is_prefix_free(known + [c])), key=lambda c: (len(c), c))
        if not free or len(free[0]) < 2:
            continue
        right = free[0]
        bad = [c for c in (right[:-1], known[0] + "0", right + "0" if len(right) < 4 else right[1:],
                           right[:-1] + ("1" if right[-1] == "0" else "0"))
               if c and c != right]
        bad += [c for c in free[1:4] if len(c) > len(right)]
        try:
            opts, key = _options(rng, right, bad)
        except _Retry:
            continue
        table = ", ".join(f"{l} — {c}" for l, c in zip(letters, known))
        return (f"Xabarni uzatish uchun notekis ikkilik kod ishlatiladi va u Fano shartini qanoatlantiradi (hech bir kod "
                f"boshqasining boshlanishi emas). Ma’lum kodlar: {table}. {letters[-1]} harfi uchun eng qisqa kodni "
                f"toping (bir nechta bo‘lsa — sonli qiymati eng kichigini).", opts, key,
                f"{right} — ma’lum kodlarning boshlanishi emas va ular ham uning boshlanishi emas; undan qisqasi yo‘q.",
                {"known": known})
    raise _Retry


# --- 2.2.2 fayl maskalari ----------------------------------------------------------------------------------------------

_NAMES = ["report", "repo", "rasm1", "rasm12", "data", "dars", "darslik", "test", "test2", "testlar", "lab", "laba",
          "a1", "ab1", "list", "lista", "mavzu3", "mavzu13", "file", "files"]
_EXTS = ["txt", "docx", "doc", "py", "pdf", "png", "jpg", "xlsx", "html", "htm"]


def fayl_maska(rng):
    for _ in range(100):
        files = sorted({f"{rng.choice(_NAMES)}.{rng.choice(_EXTS)}" for _ in range(9)})[:8]
        stem = rng.choice(["*", "?", ""])
        base = rng.choice(files).split(".")[0]
        cut = rng.randint(1, max(1, len(base) - 1))
        mask_name = {"*": base[:cut] + "*", "?": base[:cut] + "?" * (len(base) - cut), "": "*" + base[-cut:]}[stem]
        ext = rng.choice(files).split(".")[1]
        mask_ext = rng.choice([ext, ext[:2] + "*", "*", ext[:-1] + "?"])
        mask = f"{mask_name}.{mask_ext}"
        right = sum(fnmatch.fnmatchcase(f, mask) for f in files)
        if not 1 <= right <= 6:
            continue
        loose = sum(fnmatch.fnmatchcase(f, mask.replace("?", "*")) for f in files)
        try:
            opts, key = _options(rng, right, [loose, right + 1, right - 1, right + 2])
        except _Retry:
            continue
        return (f"Papkada fayllar: {', '.join(files)}. «{mask}» maskasiga nechta fayl mos keladi?", opts, key,
                f"«*» — istalgan (bo‘sh ham) belgilar ketma-ketligi, «?» — aynan bitta belgi. Mos: "
                + ", ".join(f for f in files if fnmatch.fnmatchcase(f, mask)) + ".",
                {"files": files, "mask": mask})
    raise _Retry


# --- 3.1.1 mantiq --------------------------------------------------------------------------------------------------------

_OPS = {"∧": lambda a, b: a and b, "∨": lambda a, b: a or b, "→": lambda a, b: (not a) or b, "↔": lambda a, b: a == b}


def _expr(rng, depth: int, names: str):
    if depth == 0 or rng.random() < 0.25:
        v = rng.choice(names)
        return (f"¬{v}", lambda env, v=v: not env[v]) if rng.random() < 0.3 else (v, lambda env, v=v: env[v])
    op = rng.choice(list(_OPS))
    (ls, lf), (rs, rf) = _expr(rng, depth - 1, names), _expr(rng, depth - 1, names)
    if ls.lstrip("¬") == rs.lstrip("¬"):                                 # «A ∧ A», «¬A ↔ A» — ma'nosiz
        raise _Retry
    s = f"({ls} {op} {rs})"
    if rng.random() < 0.2:
        return f"¬{s}", lambda env, lf=lf, rf=rf, op=op: not _OPS[op](lf(env), rf(env))
    return s, lambda env, lf=lf, rf=rf, op=op: _OPS[op](lf(env), rf(env))


def mantiq_jadval(rng):
    """Ifoda nechta to'plamda rost: rostlik jadvalini sanash."""
    names = "ABC"
    text, f = _expr(rng, 2, names)
    if text.startswith("(") and text.endswith(")"):
        text = text[1:-1]
    rows = list(itertools.product([False, True], repeat=3))
    right = sum(bool(f(dict(zip(names, r)))) for r in rows)
    if right in (0, 8) or text.count(" ") < 4 or not all(v in text for v in names):
        raise _Retry
    opts, key = _options(rng, right, [8 - right, right + 1, right - 1, right + 2])
    return (f"A, B, C mantiqiy o‘zgaruvchilarning nechta qiymatlar to‘plamida {text} ifoda rost bo‘ladi?", opts, key,
            f"Rostlik jadvalida 8 ta qator; ifoda {right} tasida rost (1).", {"expr": text})


# --- 5.3.1 Python dastur natijasi -----------------------------------------------------------------------------------------

def _run(code: str) -> str:
    """Faqat o'zimiz tuzgan kod (tashqi matn emas) — print natijasi yig'iladi."""
    out = []
    exec(code, {"__builtins__": {"range": range, "len": len, "print": lambda *a, **k: out.append(" ".join(map(str, a)))}})
    return " ".join(out)


def python_natija(rng):
    shape = rng.choice(["sum_range", "while", "list", "string"])
    if shape == "sum_range":
        a, b, c, m = rng.randint(1, 5), rng.randint(12, 25), rng.choice([1, 2, 3]), rng.choice([2, 3])
        code = f"s = 0\nfor i in range({a}, {b}, {c}):\n    if i % {m} == 0:\n        s += i\nprint(s)"
        near = [_run(code.replace(f"range({a}, {b}, {c})", f"range({a}, {b + 1}, {c})")),
                _run(code.replace(f"i % {m} == 0", f"i % {m} != 0")),
                _run(code.replace("s += i", "s += 1"))]
    elif shape == "while":
        x, k, lim = rng.randint(1, 4), rng.choice([2, 3]), rng.choice([50, 100, 200])
        code = f"x = {x}\nn = 0\nwhile x < {lim}:\n    x = x * {k}\n    n += 1\nprint(x, n)"
        near = [_run(code.replace(f"x < {lim}", f"x <= {lim}")), _run(code.replace("print(x, n)", "print(x // " + str(k) + ", n - 1)")),
                _run(code.replace("print(x, n)", "print(x, n + 1)"))]
    elif shape == "list":
        a = rng.sample(range(1, 20), 6)
        i, j = rng.randint(0, 2), rng.randint(3, 5)
        code = f"a = {a}\ns = 0\nfor x in a[{i}:{j}]:\n    s += x\nprint(s + a[-1])"
        near = [_run(code.replace(f"a[{i}:{j}]", f"a[{i}:{j + 1}]")), _run(code.replace(f"a[{i}:{j}]", f"a[{i + 1}:{j}]")),
                _run(code.replace("a[-1]", "a[0]"))]
    else:
        word = rng.choice(["informatika", "attestatsiya", "algoritm", "dasturlash", "kompyuter"])
        i, j, st = rng.randint(0, 3), rng.randint(5, len(word)), rng.choice([1, 2])
        code = f"s = '{word}'\nprint(s[{i}:{j}:{st}] + s[-1])"
        near = [_run(code.replace(f"s[{i}:{j}:{st}]", f"s[{i}:{j + 1}:{st}]")),
                _run(code.replace(f"s[{i}:{j}:{st}]", f"s[{i + 1}:{j}:{st}]")),
                _run(code.replace("s[-1]", "s[0]"))]
    right = _run(code)
    opts, key = _options(rng, right, near)
    return ("Python. Dastur natijasini aniqlang:\n" + code, opts, key, f"Dastur chiqaradi: {right}.",
            {"shape": shape, "code": code})


# --- 6.2.1 Excel: formulani ko'chirish ----------------------------------------------------------------------------------

def _col(c: int) -> str:
    return "ABCDEFG"[c]


def excel_kochirish(rng):
    """Aralash havolali formula boshqa katakka ko'chiriladi; yangi katakdagi qiymat."""
    grid = {(r, c): rng.randint(1, 9) for r in range(1, 5) for c in range(0, 3)}      # A1:C4
    refs = []
    for _ in range(2):
        refs.append((rng.randint(1, 2), rng.randint(0, 1), rng.random() < 0.5, rng.random() < 0.5))   # r, c, $col, $row
    op = rng.choice(["+", "*", "-"])
    src = (rng.randint(1, 2), 3)                                          # formula D ustunida, A:C dan tashqarida
    dst = (src[0] + rng.randint(1, 2), src[1] + rng.randint(0, 1))
    dr, dc = dst[0] - src[0], dst[1] - src[1]

    def show(ref):
        r, c, fc, fr = ref
        return f"{'$' if fc else ''}{_col(c)}{'$' if fr else ''}{r}"

    def moved(ref, all_shift=False, none=False):
        r, c, fc, fr = ref
        if none:
            return r, c
        return r + (dr if (all_shift or not fr) else 0), c + (dc if (all_shift or not fc) else 0)

    def value(cells):
        a, b = (grid.get(x) for x in cells)
        if a is None or b is None:
            raise _Retry
        return {"+": a + b, "*": a * b, "-": a - b}[op]

    right = value([moved(x) for x in refs])
    wrong = [value([moved(x, none=True) for x in refs]), value([moved(x, all_shift=True) for x in refs]),
             value([(moved(x)[0], x[1]) for x in refs]), value([(x[0], moved(x)[1]) for x in refs])]
    opts, key = _options(rng, right, wrong)
    cells = "; ".join(f"{_col(c)}{r}={grid[(r, c)]}" for r in range(1, 5) for c in range(0, 3))
    formula = f"={show(refs[0])}{op}{show(refs[1])}"
    new_refs = " va ".join(f"{_col(moved(x)[1])}{moved(x)[0]}" for x in refs)
    return (f"MS Excel. Kataklarda: {cells}. {_col(src[1])}{src[0]} katakdagi {formula} formula "
            f"{_col(dst[1])}{dst[0]} katakka ko‘chirildi. Yangi katakda qanday qiymat hosil bo‘ladi?", opts, key,
            f"$ belgili qism o‘zgarmaydi, qolgani {dr} qator va {dc} ustunga siljiydi: {new_refs} → {right}.",
            {"formula": formula, "src": src, "dst": dst})


# --- 9.1.2 IP va maska ---------------------------------------------------------------------------------------------------

def ip_maska(rng):
    prefix = rng.choice([20, 22, 24, 25, 26, 27, 28, 29])
    ip = ipaddress.IPv4Address(rng.choice([10, 172, 192]) * 2 ** 24 + rng.randint(0, 2 ** 24 - 1))
    net = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
    ask = rng.choice(["maska", "tarmoq", "uzel"])
    if ask == "maska":
        right = str(net.netmask)
        wrong = [str(ipaddress.IPv4Network(f"0.0.0.0/{p}").netmask) for p in (prefix - 1, prefix + 1, prefix - 8)
                 if 0 < p <= 32]
        q = f"Kompyuterning IP-manzili {ip}/{prefix}. Tarmoq maskasini toping."
        expl = f"/{prefix} — chapdan {prefix} ta bir: {right}."
    elif ask == "tarmoq":
        right = str(net.network_address)
        wrong = [str(net.broadcast_address), str(ipaddress.IPv4Network(f"{ip}/{prefix + 1}", strict=False).network_address),
                 str(ipaddress.IPv4Network(f"{ip}/{max(8, prefix - 1)}", strict=False).network_address),
                 str(ipaddress.IPv4Network(f"{ip}/{prefix - 8}", strict=False).network_address) if prefix > 8 else "0.0.0.0"]
        q = f"IP-manzil {ip}, tarmoq maskasi {net.netmask}. Tarmoq manzilini toping."
        expl = f"IP va maskaning bitlar bo‘yicha VA amali: {right}."
    else:
        right = net.num_addresses - 2
        wrong = [net.num_addresses, net.num_addresses - 1, net.num_addresses // 2 - 2, net.num_addresses * 2 - 2]
        q = f"Tarmoq maskasi {net.netmask}. Bu tarmoqda kompyuterlarga nechta manzil berish mumkin?"
        expl = f"Uzel qismi {32 - prefix} bit: 2^{32 - prefix} − 2 = {right} (tarmoq va keng uzatish manzillari berilmaydi)."
    opts, key = _options(rng, right, wrong)
    return q, opts, key, expl, {"ip": str(ip), "prefix": prefix, "ask": ask}


# --- 9.2.1 qidiruv so'rovlari ----------------------------------------------------------------------------------------------

def qidiruv_sorov(rng):
    w1, w2 = rng.sample(["informatika", "algoritm", "python", "attestatsiya", "olimpiada", "dasturlash", "robot"], 2)
    both = rng.randint(50, 400) * 10
    only1, only2 = rng.randint(50, 600) * 10, rng.randint(50, 600) * 10
    a, b = only1 + both, only2 + both
    ask = rng.choice(["va", "yoki"])
    if ask == "va":
        given = f"«{w1} | {w2}» — {a + b - both}; «{w1}» — {a}; «{w2}» — {b}"
        right, wrong = both, [a + b - (a + b - both) + 10, a + b, (a + b - both) - a, (a + b - both) - b]
        target = f"«{w1} & {w2}»"
    else:
        given = f"«{w1} & {w2}» — {both}; «{w1}» — {a}; «{w2}» — {b}"
        right, wrong = a + b - both, [a + b, a + b + both, max(a, b), a + b - 2 * both]
        target = f"«{w1} | {w2}»"
    opts, key = _options(rng, right, wrong)
    return (f"Qidiruv tizimida «|» — YOKI, «&» — VA amali. So‘rovlar va topilgan sahifalar soni: {given}. "
            f"{target} so‘roviga nechta sahifa topiladi?", opts, key,
            f"|A ∪ B| = |A| + |B| − |A ∩ B|: {a} + {b} − {both} = {a + b - both}.",
            {"a": a, "b": b, "both": both, "ask": ask})


KINDS = {
    "sanoq_otkazish": ("1.2.1", sanoq_otkazish),
    "sanoq_taqqoslash": ("1.2.1", sanoq_taqqoslash),
    "sanoq_amal": ("1.2.1", sanoq_amal),
    "rasm_hajmi": ("1.2.2", rasm_hajmi),
    "tovush_hajmi": ("1.2.2", tovush_hajmi),
    "matn_hajmi": ("1.2.2", matn_hajmi),
    "minimal_bit": ("1.2.3", minimal_bit),
    "kodlar_soni": ("1.2.3", kodlar_soni),
    "fano": ("1.2.3", fano),
    "fayl_maska": ("2.2.2", fayl_maska),
    "mantiq_jadval": ("3.1.1", mantiq_jadval),
    "python_natija": ("5.3.1", python_natija),
    "excel_kochirish": ("6.2.1", excel_kochirish),
    "ip_maska": ("9.1.2", ip_maska),
    "qidiruv_sorov": ("9.2.1", qidiruv_sorov),
}


def make(kind: str, seed: int | None = None) -> Question:
    """Bitta savol. seed bir xil — savol bir xil (qayta tiklash va tekshirish uchun)."""
    topic, fn = KINDS[kind]
    rng = random.Random(seed)
    for _ in range(500):
        try:
            text, options, key, expl, params = fn(rng)
        except _Retry:
            continue
        return Question(kind, topic, text, options, key, expl, {"seed": seed, **params})
    raise RuntimeError(f"{kind}: yaroqli savol chiqmadi")


def for_topic(code: str) -> list[str]:
    """Mavzu (yoki uning bo'limi: «1.2» → 1.2.1–1.2.3) uchun turlar."""
    return [k for k, (t, _) in KINDS.items() if t == code or t.startswith(code + ".")]


def main(argv: list[str]) -> int:
    import json
    kind = argv[0] if argv and argv[0] in KINDS else None
    n = int(argv[argv.index("--soni") + 1]) if "--soni" in argv else 1
    seed = int(argv[argv.index("--urug") + 1]) if "--urug" in argv else None
    kinds = [kind] if kind else list(KINDS)
    for k in kinds:
        for i in range(n):
            q = make(k, None if seed is None else seed + i)
            print(json.dumps(q.as_dict(), ensure_ascii=False))
    return 0

"""Dasturlash savollari uchun: kod natijasi haqiqatan ishga tushirib olinadi (Python — exec, JavaScript — node).

MC / KC — kod blokli moslashtirish va ko'p javobli savollar: dastur data.code da ko'rsatiladi (dars oqimi uni har savol
turida chiqaradi), chap ustunda — kiritiladigan qiymatlar, o'ngda — dastur natijasi."""
import contextlib
import io
import subprocess

from savol_xil_yordam import KX, M


def py(code: str, *inputs) -> str:
    """Python kodi chiqargan matn (oxirgi bo'sh satrsiz); input() ga `inputs` beriladi; xato bo'lsa — xato nomi."""
    buf, feed = io.StringIO(), iter(str(i) for i in inputs)
    try:
        with contextlib.redirect_stdout(buf):
            exec(code, {"__name__": "__savol__", "input": lambda *_a: next(feed)})
    except Exception as e:  # noqa: BLE001
        return type(e).__name__
    return buf.getvalue().rstrip("\n")


def js(code: str) -> str:
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", timeout=20)
    if r.returncode:
        line = next((s for s in r.stderr.splitlines() if "Error" in s), "Error")
        return line.split(":")[0].strip()
    return r.stdout.rstrip("\n")


def one(s: str) -> str:
    """Ko'p satrli natijani bir qatorga: satrlar « | » bilan."""
    return " | ".join(s.splitlines()) if s else "(hech narsa chiqmaydi)"


def _with_code(q, code, lang):
    tur, d = q
    d["data"]["code"], d["data"]["lang"] = code, lang
    return tur, d


def MC(tur, text, code, inputs, qadamlar, *, label=lambda v: str(v), lang="python", run=None):
    """Bitta dastur, har xil kiritish: (kiritish → natija) moslashtirish."""
    run = run or (lambda v: one(py(code, *(v if isinstance(v, tuple) else (v,)))))
    return _with_code(M(tur, text, [(label(v), run(v)) for v in inputs], qadamlar), code, lang)


def KC(tur, text, code, items, qadamlar, *, lang="python"):
    """Bitta dastur, tasdiqlar: items = [(matn, to'g'rimi)]."""
    return _with_code(KX(tur, text, items, qadamlar), code, lang)

"""Dars oqimi kontentini yozuvchi skriptlar uchun umumiy yordamchilar (scripts/oqim_<mavzu>.py).

Savol: O (ochiq — butun son yoki ≤ 3 belgi), S (yopiq — bitta to'g'ri variant, birinchisi to'g'ri; ekranda aralashtiriladi).
Nazariya bloklari: T (matn), TB (jadval), Q («Aqliy hujum»). Dars boshidagi attestatsiya savoli: A(manba, tur, savol).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def O(text, value, steps, d="medium", hint="Faqat sonni kiriting"):
    return {"type": "open", "difficulty": d, "text": text, "data": {"hint": hint}, "answer": {"value": str(value)}, "qadamlar": steps}


def S(text, options, key, steps, d="medium"):
    assert len(set(options)) == len(options), f"takror variant: {text}"
    return {"type": "single", "difficulty": d, "text": text, "data": {"options": options}, "answer": {"keys": [key]}, "qadamlar": steps}


def T(title, body):
    return {"kind": "text", "data": {"title": title, "body": body}}


def TB(title, head, rows):
    return {"kind": "table", "data": {"title": title, "head": head, "rows": rows}}


def Q(question, options, answer, why):
    ws = [""] * len(options)
    ws[answer] = why
    return {"kind": "quiz", "data": {"type": "choice", "title": "Aqliy hujum", "question": question, "options": options,
                                     "answer": answer, "why": ws, "idk": True}}


def A(manba, tur, q):
    return {"manba": manba, "tur": tur, **q}


def M(nom, qadamlar):
    return {"nom": nom, "qadamlar": qadamlar}


def tur(nom, kind, nazariya, usullar, savollar):
    return {"nom": nom, "tur": kind, "nazariya": nazariya, "usullar": usullar, "savollar": savollar}


def num(x):
    """Sonni o'zbekcha yozish: 2,5; butun bo'lsa butun."""
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    return f"{x:g}".replace(".", ",") if isinstance(x, float) else str(x)


def yoz(mavzu, darslar, att, izoh=""):
    """darslar: [(kod, [tur, ...]), ...]; att: {kod: A(...)} — app/content/oqim/<mavzu>.json ga yozadi."""
    doc = {"mavzu": mavzu,
           "_izoh": "Dars oqimi kontenti (06.12–08.12 qoidalari): turlar attestatsiya savollaridan, har dars attestatsiya savoli bilan "
                    f"boshlanadi; javoblar scripts/oqim_{mavzu.replace('.', '_')}.py da hisoblangan. {izoh}".strip(),
           "darslar": [{"kod": k, "turlar": t, "attestatsiya": att[k]} for k, t in darslar]}
    import oqim_vizual                    # ko'rgazmali bloklar (kod muhiti, sxema, jadval) — 09.12
    oqim_vizual.apply(doc)
    out = ROOT / "app" / "content" / "oqim" / f"{mavzu}.json"
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(out.name, "darslar:", len(darslar), "turlar:", sum(len(t) for _, t in darslar),
          "savollar:", sum(len(x["savollar"]) for _, t in darslar for x in t))
    return doc


def SQ(text, right, wrong, why, d="easy"):
    """Bilim savoli: to'g'ri javob, noto'g'ri variantlar, izoh (qanday ajratish)."""
    return S(text, [right] + list(wrong), 0, [why, f"Javob: {right}."], d)


def bilim(nom, matn, aqliy, qadamlar, savollar, sarlavha="Eslab qolish kerak bo‘lganlar", jadval=None):
    """Bilim turi: qisqa eslatma (+ jadval), «Aqliy hujum» (Q), testda ajratish qadamlari, savollar."""
    naz = [T(sarlavha, matn)] + ([jadval] if jadval else []) + [aqliy]
    return tur(nom, "bilim", naz, [M("Testda qanday topiladi", qadamlar)], savollar)


def run_py(code):
    """Python kodini bajarib, chiqishini qaytaradi (faqat shu skriptlardagi namunaviy kodlar)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, {})  # noqa: S102
    return buf.getvalue().strip()


def code_q(q, code, lang="python"):
    """Savolga kod bloki (data.code) qo'shadi — pleyerda sintaksis bilan ko'rsatiladi."""
    q["data"] = {**q["data"], "code": code, "lang": lang}
    return q


def PY(code, steps=None, d="medium", text="Dastur natijasini aniqlang.", wrong=None, hint="Natijani kiriting"):
    """Python dasturi natijasi: butun son yoki ≤ 3 belgi — ochiq; aks holda yopiq (wrong — noto'g'ri variantlar)."""
    out = run_py(code)
    st = steps or ["Dasturni qatorma-qator bajarib, o‘zgaruvchilar qiymatini kuzatamiz.", f"Ekranga chiqadi: {out}."]
    import re as _re
    if _re.fullmatch(r"[-+]?\d+", out) or (len(out) <= 3 and "\n" not in out and not _re.fullmatch(r"\d+[.,/]\d+", out)):
        return code_q(O(text, out.replace(".", ","), st, d, hint=hint), code)
    assert wrong and out not in wrong, (code, out)
    return code_q(S(text, [out] + list(wrong), 0, st, d), code)


def run_js(code):
    """JavaScript kodini Node.js da bajarib, chiqishini qaytaradi."""
    import subprocess
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, encoding="utf-8", check=True)
    return r.stdout.strip()


def JS(code, steps=None, d="medium", text="Dastur natijasini aniqlang.", wrong=None, hint="Natijani kiriting"):
    """JavaScript dasturi natijasi (Node.js bilan hisoblanadi): butun son yoki ≤ 3 belgi — ochiq, aks holda yopiq."""
    out = run_js(code)
    st = steps or ["Dasturni qatorma-qator bajarib, o‘zgaruvchilar qiymatini kuzatamiz.", f"Konsolga chiqadi: {out}."]
    import re as _re
    if _re.fullmatch(r"[-+]?\d+", out) or (len(out) <= 3 and "\n" not in out and not _re.fullmatch(r"\d+[.,/]\d+", out)):
        return code_q(O(text, out.replace(".", ","), st, d, hint=hint), code, "javascript")
    assert wrong and out not in wrong, (code, out)
    return code_q(S(text, [out] + list(wrong), 0, st, d), code, "javascript")

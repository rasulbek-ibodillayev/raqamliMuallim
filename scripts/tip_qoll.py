"""Savollarni tiplarga (A, B, C …) va darajalarga ajratish (21.12, foydalanuvchi ko'rsatmasi): scripts/tiplar/<mavzu>.txt
sxemasi bo'yicha app/content/oqim/<mavzu>.json darslaridagi turlar qayta tuziladi.

Sxema qatori: «<dars> | <tip nomi>: <i><d> <i><d> … | <tip nomi>: …», i — darsdagi savolning tartib raqami (eski turlar
ketma-ket, 0 dan), d — daraja: e (oson), m (o'rta), h (qiyin). Har savol aynan bitta tipda, har tipda ≥ MIN savol.
k-tip eski k-turning nazariyasi, usullari va generatorini oladi; yangi tiplarda ular bo'sh (nazariya 20.12 dan dars matnida).

Savollar bazada yo'qolmasligi uchun (o'quvchilar tarixi, ko'rilganlar) — `--baza` bilan eski sig'lar yangisiga
ko'chiriladi (oqim:<dars>:<tur>:<j> → oqim:<dars>:<tip>:<j'>), so'ng `oqim-yuklash` savollarni o'rnida yangilaydi.

  python scripts/tip_qoll.py 1.1 1.2.2          # tekshiradi va JSON ni yozadi, sig xaritasini tiplar/<mavzu>.sig.json ga
  python scripts/tip_qoll.py --tekshir 1.1      # faqat tekshiradi
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OQIM = ROOT / "app" / "content" / "oqim"
TIPLAR = Path(__file__).resolve().parent / "tiplar"
DIFF = {"e": "easy", "m": "medium", "h": "hard"}
MIN = 3


def slug(name: str) -> str:
    return "-".join(re.findall(r"\w+", name.lower()))[:60]


def parse(topic: str) -> dict[str, list[tuple[str, list[tuple[int, str]]]]]:
    out = {}
    for n, line in enumerate((TIPLAR / f"{topic}.txt").read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        code, *tips = [p.strip() for p in line.split("|")]
        parsed = []
        for t in tips:
            name, _, items = t.rpartition(":")
            qs = []
            for it in items.split():
                m = re.fullmatch(r"(\d+)([emh])", it)
                if not m:
                    raise SystemExit(f"{topic}:{n}: noto'g'ri element «{it}»")
                qs.append((int(m.group(1)), DIFF[m.group(2)]))
            parsed.append((name.strip(), qs))
        out[code] = parsed
    return out


def apply(topic: str, write: bool) -> list[str]:
    path = OQIM / f"{topic}.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    spec = parse(topic)
    errs, sigmap = [], {}
    for lesson in doc["darslar"]:
        code = lesson["kod"]
        old = lesson.get("turlar") or []
        flat = [(t, j, q) for t in old for j, q in enumerate(t.get("savollar") or [])]
        if code not in spec:
            errs.append(f"{code}: sxemada yo'q")
            continue
        seen = [i for _, qs in spec[code] for i, _ in qs]
        if sorted(seen) != list(range(len(flat))):
            miss = sorted(set(range(len(flat))) - set(seen))
            dup = sorted({i for i in seen if seen.count(i) > 1})
            extra = sorted(set(seen) - set(range(len(flat))))
            errs.append(f"{code}: yo'q {miss}, takror {dup}, ortiqcha {extra}")
            continue
        names = [n for n, _ in spec[code]]
        if len(set(map(slug, names))) != len(names):
            errs.append(f"{code}: tip nomlari takror")
        new = []
        for k, (name, qs) in enumerate(spec[code]):
            if len(qs) < MIN:
                errs.append(f"{code}: «{name}» da {len(qs)} ta savol (kamida {MIN})")
            base = old[k] if k < len(old) else {}
            savollar = []
            for i, d in qs:
                t, j, q = flat[i]
                sigmap[f"oqim:{code}:{slug(t['nom'])}:{j}"] = f"oqim:{code}:{slug(name)}:{len(savollar)}"
                savollar.append({**q, "difficulty": d})
            kind = base.get("tur", "hisob")
            if kind == "hisob" and not any(len(q.get("qadamlar") or []) >= 2 for q in savollar):
                kind = "bilim"
            tip = {"nom": name, "tur": kind, "generator": base.get("generator"),
                   "nazariya": base.get("nazariya") or [], "usullar": base.get("usullar") or [], "savollar": savollar}
            new.append(tip)
        lesson["turlar"] = new
        att = lesson.get("attestatsiya")
        if att is not None and not 0 <= att.get("tur", 0) < len(new):
            att["tur"] = 0
    missing = sorted(set(spec) - {l["kod"] for l in doc["darslar"]})
    if missing:
        errs.append(f"sxemada ortiqcha darslar: {missing}")
    if write and not errs:
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        (TIPLAR / f"{topic}.sig.json").write_text(json.dumps(sigmap, ensure_ascii=False, indent=0), encoding="utf-8")
    return errs


if __name__ == "__main__":
    args = sys.argv[1:]
    write = "--tekshir" not in args
    bad = 0
    for topic in [a for a in args if not a.startswith("--")]:
        errs = apply(topic, write)
        bad += len(errs)
        print(f"{topic}: " + ("yaxshi" + (" (yozildi)" if write else "") if not errs else f"{len(errs)} ta xato"))
        for e in errs:
            print("   ", e)
    sys.exit(1 if bad else 0)

"""To'liq testlar bir vaqtda bir necha qismda, har biri o'z vaqtinchalik bazasida (raqamli_p<n>_test).

    .venv/Scripts/python scripts/testlar.py [qismlar soni, standart 3]

- Boshqa pytest ishlayotgan bo'lsa boshlanmaydi. raqamli va raqamli_test bazalariga tegmaydi.
- Fayllar qismlarga oldingi vaqtlari (instance/test_vaqtlari.json), bo'lmasa testlar soni bo'yicha teng bo'linadi.
- Oxirida yig'ilgan testlar soni bajarilgani bilan solishtiriladi: bitta test ham tushib qolmasligi kerak.
- Vaqtinchalik bazalar oxirida o'chiriladi. Hammasi o'tsa chiqish kodi 0, aks holda 1.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parent.parent
SERVER = os.environ.get("TEST_SERVER", "raqamli:raqamli@127.0.0.1:5432")
TIMES = ROOT / "instance" / "test_vaqtlari.json"
PYTEST = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--disable-warnings"]


def busy():
    """Ishlayotgan boshqa pytest jarayonlari soni (Windows)."""
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "@(Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
                          "Where-Object { $_.CommandLine -match '-m pytest' }).Count"],
                         capture_output=True, text=True, check=True)
    return int(out.stdout.strip())


def collect():
    out = subprocess.run([*PYTEST, "--collect-only"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                         env=os.environ | {"PYTHONIOENCODING": "utf-8"})
    if out.returncode:
        sys.exit("Testlar yig'ilmadi:\n" + out.stdout[-3000:] + out.stderr[-1000:])
    return Counter(line.split("::")[0] for line in out.stdout.splitlines() if "::" in line)


def split(files, n):
    try:
        old = json.loads(TIMES.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    weight = {f: old.get(f, c) for f, c in files.items()}
    parts = [[] for _ in range(n)]
    load = [0.0] * n
    for f in sorted(files, key=lambda f: -weight[f]):
        i = load.index(min(load))
        parts[i].append(f)
        load[i] += weight[f]
    return [sorted(p) for p in parts if p]


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    if busy():
        sys.exit("Boshqa pytest ishlayapti — tugashini kuting.")
    files = collect()
    total = sum(files.values())
    parts = split(files, n)
    names = [f"raqamli_p{i + 1}_test" for i in range(len(parts))]
    admin = psycopg.connect(f"postgresql://{SERVER}/postgres", autocommit=True)
    tmp = Path(tempfile.mkdtemp(prefix="rm-test-"))
    procs, start = [], time.time()
    try:
        for i, (name, part) in enumerate(zip(names, parts)):
            admin.execute(f"DROP DATABASE IF EXISTS {name}")
            admin.execute(f"CREATE DATABASE {name}")
            env = os.environ | {"TEST_DATABASE_URL": f"postgresql+psycopg://{SERVER}/{name}",
                                "AI_TEST_DATABASE_URL": f"postgresql://{SERVER}/{name}", "PYTHONIOENCODING": "utf-8"}
            log = (tmp / f"{i}.log").open("w", encoding="utf-8")
            procs.append(subprocess.Popen([*PYTEST, f"--junitxml={tmp / f'{i}.xml'}", f"--basetemp={tmp / f't{i}'}", *part],
                                          cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT))
        print(f"{total} test, {len(files)} fayl, {len(parts)} qism. Loglar: {tmp}", flush=True)
        codes = [p.wait() for p in procs]
    finally:
        for p in procs:
            if p.poll() is None:
                p.terminate()
                p.wait()
        for name in names:
            admin.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")
        admin.close()

    ran, times = 0, Counter()
    for i, part in enumerate(parts):
        text = (tmp / f"{i}.log").read_text(encoding="utf-8", errors="replace")
        print(f"\n== {i + 1}-qism (kod {codes[i]}): {text.strip().splitlines()[-1] if text.strip() else 'natija yo`q'}")
        if codes[i]:
            at = text.find("= FAILURES =")
            at = at if at >= 0 else text.find("= ERRORS =")
            print(text[max(at, 0):][-12000:])
        if (tmp / f"{i}.xml").exists():
            cases = list(ET.parse(tmp / f"{i}.xml").getroot().iter("testcase"))
            ran += len({(c.get("classname"), c.get("name")) for c in cases})
            by_module = {f.removesuffix(".py").replace("/", "."): f for f in part}
            for c in cases:
                if c.get("classname") in by_module:
                    times[by_module[c.get("classname")]] += float(c.get("time") or 0)
    ok = not any(codes) and ran == total
    if ok:
        TIMES.parent.mkdir(exist_ok=True)
        TIMES.write_text(json.dumps({f: round(t, 1) for f, t in times.items()}, indent=1), encoding="utf-8")
    print(f"\n{'HAMMASI OʻTDI' if ok else 'XATO BOR'}: {ran} / {total} test bajarildi, {(time.time() - start) / 60:.1f} daqiqa")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

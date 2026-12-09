"""Hamma kurs darslari spetsifikatsiyalari → app/content/qoshimcha.json. Ishga tushirish: .venv/Scripts/python scripts/ys/yoz.py"""
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ys_yordam  # noqa: E402

for f in sorted(Path(__file__).resolve().parent.glob("k[0-9][0-9].py")):
    importlib.import_module(f.stem)
sys.exit(0 if ys_yordam.yoz() else 1)

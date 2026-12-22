"""Tiplarga ajratishdan keyin (scripts/tip_qoll.py) bazadagi oqim savollarining sig'ini yangisiga ko'chiradi (21.12):
savol o'sha qator bo'lib qoladi — o'quvchilar javoblari, ko'rilganlar va e'tirozlar unga bog'liq. So'ng oqim-yuklash
savollarni o'rnida yangilaydi (tip, daraja) va hech narsa arxivga tushmaydi.

Ikki bosqich: avval vaqtinchalik «tipko:» prefiksiga (yangi sig boshqa savolning eski sig'i bo'lishi mumkin), keyin
yangi sig'ga. Yangi sig'ni xaritada yo'q (arxivdagi) savol egallagan bo'lsa — u «…:eski<id>» ga suriladi.

  python scripts/tip_sig_kochir.py 1.1 1.2.2     # tiplar/<mavzu>.sig.json bo'yicha; mavzu berilmasa — hammasi
DATABASE_URL muhitdan (.env dan) olinadi; nusxa baza uchun DATABASE_URL ni oldindan o'rnating.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIPLAR = ROOT / "scripts" / "tiplar"
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if "=" in line and not line.lstrip().startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"'))
os.environ["FLASK_RUN_FROM_CLI"] = "true"
sys.path.insert(0, str(ROOT))

from sqlalchemy import select  # noqa: E402

from app import create_app  # noqa: E402


def move(sigmap: dict[str, str]) -> tuple[int, int]:
    from app.extensions import db
    from app.models import Question
    pairs = {a: b for a, b in sigmap.items() if a != b}
    rows = {q.sig: q for q in db.session.scalars(select(Question).where(Question.sig.in_(list(pairs))))}
    for old, q in rows.items():
        q.sig = "tipko:" + pairs[old]
    db.session.flush()
    moved_new = {pairs[o] for o in rows}
    aside = 0
    for q in db.session.scalars(select(Question).where(Question.sig.in_(list(moved_new)))):
        q.sig = f"{q.sig}:eski{q.id}"          # xaritada yo'q eski savol (odatda arxivda) joyni bo'shatadi
        aside += 1
    db.session.flush()
    for q in rows.values():
        q.sig = q.sig.removeprefix("tipko:")
    db.session.flush()
    return len(rows), aside


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        from app.extensions import db
        topics = sys.argv[1:] or sorted(p.name.removesuffix(".sig.json") for p in TIPLAR.glob("*.sig.json"))
        for t in topics:
            n, aside = move(json.loads((TIPLAR / f"{t}.sig.json").read_text(encoding="utf-8")))
            db.session.commit()
            print(f"{t}: ko'chirildi {n}, chetga surildi {aside}")

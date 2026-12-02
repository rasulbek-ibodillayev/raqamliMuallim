"""Buyruqlar (repo ildizidan):

    python -m ai_service                 # xizmatni ishga tushirish (127.0.0.1:AI_PORT, standart 5100)
    python -m ai_service migratsiya      # raqamli_ai bazasi sxemasi
    python -m ai_service tekshir         # kalitlar va providers.json dagi model nomlari provayderda bormi
    python -m ai_service tozalash        # muddati o'tgan kesh, eski hisoblagichlar (kuniga bir marta)
    python -m ai_service kalit           # AI_API_KEY uchun yangi tasodifiy kalit
    python -m ai_service spetsifikatsiya <pdf> <versiya>   # katalog qoralamasi → ai_service/spetsifikatsiya/<versiya>.json
    python -m ai_service indeks [papka ...] [--fayl NOM]   # manbalarni indekslash (fonda, uzilsa davom etadi)
"""
import secrets
import sys

from . import client, config, db

HOST = "127.0.0.1"           # tashqaridan faqat nginx orqali (SSE, 13d)


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "ishga"
    if cmd == "kalit":
        print(secrets.token_urlsafe(36))
        return 0
    config.load_env()
    cfg = config.load()
    if cmd == "migratsiya":
        with db.connect(cfg.database_url) as conn:
            applied = db.migrate(conn)
        print("Qo'llandi: " + ", ".join(applied) if applied else "Sxema yangi.")
        return 0
    if cmd == "tozalash":
        with db.connect(cfg.database_url) as conn:
            print(f"O'chirildi: {db.cleanup(conn)} ta yozuv")
        return 0
    if cmd == "tekshir":
        return _check(cfg)
    if cmd == "spetsifikatsiya":
        from pathlib import Path
        from .ingest import spec
        with db.connect(cfg.database_url) as conn:
            db.migrate(conn)
            print(spec.draft(conn, cfg, Path(argv[1]), argv[2]))
        return 0
    if cmd == "indeks":
        from .ingest import pipeline
        return pipeline.main(cfg, argv[1:])
    if cmd == "ishga":
        from .api import create_app
        with db.connect(cfg.database_url) as conn:
            db.migrate(conn)
        create_app(cfg).run(host=HOST, port=cfg.port, threaded=True)
        return 0
    print(__doc__)
    return 2


def _check(cfg: config.Config) -> int:
    bad = 0
    for name, prov in cfg.providers.items():
        targets = [t for t in cfg.targets.values() if t.provider == name]
        if not prov.api_key:
            print(f"— {name}: kalit yo'q ({prov.key_env}), {len(targets)} ta model o'tkazib yuboriladi")
            continue
        try:
            models = client.list_models(prov.base_url, prov.api_key)
        except client.ProviderError as e:
            print(f"✗ {name}: {e.kind} {e.status or ''} {str(e)[:150]}")
            bad += 1
            continue
        for t in targets:
            ok = t.model in models
            bad += not ok
            print(f"{'✓' if ok else '✗'} {name}: {t.model}" + ("" if ok else " — provayder ro'yxatida yo'q"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

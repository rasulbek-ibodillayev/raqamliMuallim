"""Buyruqlar (repo ildizidan):

    python -m ai_service                 # xizmatni ishga tushirish (127.0.0.1:AI_PORT, standart 5100)
    python -m ai_service migratsiya      # raqamli_ai bazasi sxemasi
    python -m ai_service tekshir         # kalitlar va providers.json dagi model nomlari provayderda bormi
    python -m ai_service tozalash        # muddati o'tgan kesh, eski hisoblagichlar (kuniga bir marta)
    python -m ai_service kalit           # AI_API_KEY uchun yangi tasodifiy kalit
    python -m ai_service spetsifikatsiya <pdf> <versiya>   # katalog qoralamasi → ai_service/spetsifikatsiya/<versiya>.json
    python -m ai_service indeks [papka ...] [--fayl NOM]   # manbalarni indekslash (fonda, uzilsa davom etadi)
    python -m ai_service mavzu [--qamrov]                  # katalog → hammasini qayta bog'lash, namunada aniqlik
    python -m ai_service generator [tur] [--soni N] [--urug S]   # shablon savollar (JSON qatorlar)
    python -m ai_service baseline [--soni 80] [--model gemma] [--k 4]   # RAG bilan/siz javob aniqligi → docs/rag-baseline.md
    python -m ai_service konspekt [kod ...] [--qayta]   # barg mavzu konspektlari (tunda; limit tugasa keyin davom etadi)
    python -m ai_service dars [kod ...] [--mavzu 1.2.1a] [--soni N] [--qayta]   # dars qoralamalari (13e, tunda)
    python -m ai_service savollar [kod ...] [--mavzu K] [--soni N]   # darslar bo'yicha test savollari, tekshiruv bilan
    python -m ai_service mavzu-konspekt [kod ...] [--qayta]          # bosh mavzu konspektlari (chizmalar bilan)
    python -m ai_service chizma [--qayta]                           # mermaid chizmalari → SVG (mmdc + brauzer)
    python -m ai_service dars-boglash [--keng-qayta] [--belgilar]   # eski savollar → dars, docs/darslar-qamrovi.md
    python -m ai_service yechish [--soni 50] [--mavzu K] [--paket 8] [--hukm]   # eski savollarni mustaqil yechish (13e)
"""
import json
import secrets
from pathlib import Path
import sys

from . import client, config, db

HOST = "127.0.0.1"           # tashqaridan faqat nginx orqali (SSE, 13d)
QAMROV_HEAD = ("# Qamrov hisoboti (13c)\n\nAvtomatik: `python -m ai_service mavzu --qamrov`. Savollar va darslik bo'laklari "
               "mavzuga `ingest/topics.py` bilan bog'langan (aniqlik ~82–92%). «Ulushi» — 2024 dan keyingi attestatsiya "
               "fan savollari ichida. ⚠ — kalitli eski savol 15 tadan kam: generator yoki AI savol tuzish shu yerda "
               "kerakroq.\n\n")


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else "ishga"
    if cmd == "kalit":
        print(secrets.token_urlsafe(36))
        return 0
    if cmd == "generator":
        from . import generator
        return generator.main(argv[1:])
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
        from .ingest import spec
        with db.connect(cfg.database_url) as conn:
            db.migrate(conn)
            print(spec.draft(conn, cfg, Path(argv[1]), argv[2]))
        return 0
    if cmd == "indeks":
        from .ingest import pipeline
        return pipeline.main(cfg, argv[1:])
    if cmd == "mavzu":
        from .ingest import spec, topics
        version = spec.current_version()
        with db.connect(cfg.database_url) as conn:
            db.migrate(conn)
            report = {"embedding": spec.load(conn, cfg, version), "boglandi": topics.link(conn, version, everything=True),
                      "aniqlik": topics.evaluate(conn)}
            if "--qamrov" in argv:
                rows = topics.coverage(conn, version)
                out = Path(__file__).resolve().parent.parent / "docs" / "qamrov-hisoboti.md"
                out.write_text(QAMROV_HEAD + topics.coverage_markdown(rows, spec.catalog(version)), encoding="utf-8")
                report["qamrov"] = str(out)
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return 0
    if cmd == "baseline":
        from . import baseline
        return baseline.main(cfg, argv[1:])
    if cmd == "dars-boglash":
        from . import lesson_link
        return lesson_link.main(cfg, argv[1:])
    if cmd == "chizma":
        from . import diagrams
        return diagrams.main(cfg, argv[1:])
    if cmd in ("savollar", "mavzu-konspekt"):
        from . import materials
        return materials.main(cfg, argv[1:], cmd)
    if cmd == "dars":
        from . import lessons
        return lessons.main(cfg, argv[1:])
    if cmd == "yechish":
        from . import solver
        return solver.main(cfg, argv[1:])
    if cmd == "konspekt":
        import logging

        from . import tutor
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
        codes = [a for a in argv[1:] if not a.startswith("--")]
        with db.connect(cfg.database_url) as conn:
            db.migrate(conn)
            report = tutor.konspekt_all(conn, cfg, codes or None, again="--qayta" in argv)
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return 0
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

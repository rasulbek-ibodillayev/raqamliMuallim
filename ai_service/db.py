"""PostgreSQL ulanishi va sxema migratsiyalari (sql/NNN_*.sql, tartib bilan, bir marta)."""
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

SQL_DIR = Path(__file__).resolve().parent / "sql"


def connect(url: str, **kw) -> psycopg.Connection:
    """autocommit: har so'rov o'zi tranzaksiya; bir nechta yozuv kerak bo'lsa `with conn.transaction()`."""
    return psycopg.connect(url, autocommit=True, row_factory=dict_row, connect_timeout=5, **kw)


def migrate(conn: psycopg.Connection) -> list[str]:
    """Qo'llanmagan migratsiyalarni bajaradi; bajarilganlar ro'yxatini qaytaradi."""
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations ("
                 "version VARCHAR(100) PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())")
    done = {r["version"] for r in conn.execute("SELECT version FROM schema_migrations")}
    applied = []
    for path in sorted(SQL_DIR.glob("[0-9][0-9][0-9]_*.sql")):
        if path.stem in done:
            continue
        with conn.transaction():
            conn.execute(path.read_text(encoding="utf-8"))
            conn.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (path.stem,))
        applied.append(path.stem)
    return applied


def cleanup(conn: psycopg.Connection, usage_days: int = 180) -> int:
    """Muddati o'tgan kesh, eski hisoblagichlar va sarf yozuvlari. Kuniga bir marta (`python -m ai_service tozalash`)."""
    n = 0
    for sql in ("DELETE FROM ai_cache WHERE expires_at < now()",
                "DELETE FROM provider_counters WHERE bucket < now() - interval '2 days'",
                "DELETE FROM ai_streams WHERE expires_at < now() - interval '1 hour'",
                f"DELETE FROM ai_usage WHERE created_at < now() - interval '{int(usage_days)} days'"):
        n += conn.execute(sql).rowcount
    return n

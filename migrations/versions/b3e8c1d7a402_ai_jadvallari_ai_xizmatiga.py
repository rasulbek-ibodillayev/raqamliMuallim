"""AI jadvallari AI xizmatiga ko'chdi: ai_cache, ai_usage, rag_sources, rag_chunks (raqamli_ai bazasi, ai_service/)

Ko'chirish paytida jadvallar bo'sh edi (13a, 2026-11-29); zaxira: zaxira/raqamli-13a-dan-oldin-2026-11-29.dump.

Revision ID: b3e8c1d7a402
Revises: a1d4f7c2e905
Create Date: 2026-11-29 19:30:00

"""
from alembic import op

revision = 'b3e8c1d7a402'
down_revision = 'a1d4f7c2e905'
branch_labels = None
depends_on = None


def upgrade():
    for name in ("rag_chunks", "rag_sources", "ai_usage", "ai_cache"):
        op.execute(f"DROP TABLE IF EXISTS {name}")


def downgrade():
    op.execute("""
        CREATE TABLE ai_cache (
            id BIGSERIAL PRIMARY KEY, key_hash VARCHAR(64) NOT NULL UNIQUE, kind VARCHAR(30) NOT NULL, model VARCHAR(60) NOT NULL,
            topic_id BIGINT REFERENCES topics(id) ON DELETE CASCADE, response TEXT NOT NULL,
            meta JSONB NOT NULL DEFAULT '{}', hits INTEGER NOT NULL DEFAULT 0,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(), expires_at TIMESTAMPTZ);
        CREATE INDEX ix_ai_cache_topic_id ON ai_cache (topic_id);
        CREATE INDEX ix_ai_cache_expires_at ON ai_cache (expires_at);
        CREATE TABLE ai_usage (
            id BIGSERIAL PRIMARY KEY, user_id BIGINT REFERENCES users(id) ON DELETE SET NULL,
            provider VARCHAR(20) NOT NULL, model VARCHAR(60) NOT NULL, kind VARCHAR(30) NOT NULL,
            input_tokens INTEGER NOT NULL DEFAULT 0, output_tokens INTEGER NOT NULL DEFAULT 0,
            cost_usd NUMERIC(10, 6) NOT NULL DEFAULT 0, cache_hit BOOLEAN NOT NULL DEFAULT false,
            ok BOOLEAN NOT NULL DEFAULT true, latency_ms INTEGER, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
        CREATE INDEX ix_ai_usage_user_created ON ai_usage (user_id, created_at);
        CREATE INDEX ix_ai_usage_created_at ON ai_usage (created_at);
        CREATE TABLE rag_sources (
            id BIGSERIAL PRIMARY KEY, title VARCHAR(300) NOT NULL, kind VARCHAR(20) NOT NULL, uri VARCHAR(500),
            checksum VARCHAR(64) NOT NULL UNIQUE, topic_id BIGINT REFERENCES topics(id) ON DELETE SET NULL,
            is_active BOOLEAN NOT NULL DEFAULT true, created_at TIMESTAMPTZ NOT NULL DEFAULT now());
        CREATE INDEX ix_rag_sources_topic_id ON rag_sources (topic_id);
        CREATE TABLE rag_chunks (
            id BIGSERIAL PRIMARY KEY, source_id BIGINT NOT NULL REFERENCES rag_sources(id) ON DELETE CASCADE,
            position INTEGER NOT NULL, text TEXT NOT NULL, token_count SMALLINT, meta JSONB NOT NULL DEFAULT '{}',
            embedding HALFVEC(768));
        CREATE INDEX ix_rag_chunks_source_id ON rag_chunks (source_id);
        CREATE INDEX ix_rag_chunks_embedding ON rag_chunks USING hnsw (embedding halfvec_cosine_ops)
            WITH (m = 16, ef_construction = 64);
    """)

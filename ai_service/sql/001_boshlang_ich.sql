-- AI xizmati bazasi (raqamli_ai): kesh, sarf hisobi, provayder holati, navbat hisoblagichlari, RAG.
-- Asosiy saytning jadvallariga tashqi kalit yo'q: topic_id — oddiy raqam (sayt API orqali beradi).

CREATE EXTENSION IF NOT EXISTS vector SCHEMA public;
CREATE EXTENSION IF NOT EXISTS pg_trgm SCHEMA public;

-- Bir xil so'rovga (dars izohi, savol yechimi) model bir marta chaqiriladi. Kalit: tur, profil, prompt versiyasi, xabarlar.
CREATE TABLE ai_cache (
    id          BIGSERIAL PRIMARY KEY,
    key_hash    CHAR(64) NOT NULL UNIQUE,
    kind        VARCHAR(30) NOT NULL,
    target      VARCHAR(40) NOT NULL,          -- javob bergan bo'g'in (providers.json id)
    topic_id    BIGINT,
    response    TEXT NOT NULL,
    meta        JSONB NOT NULL DEFAULT '{}',
    hits        INTEGER NOT NULL DEFAULT 0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    expires_at  TIMESTAMPTZ
);
CREATE INDEX ix_ai_cache_topic_id ON ai_cache (topic_id);
CREATE INDEX ix_ai_cache_expires_at ON ai_cache (expires_at);

-- Har bir chaqiruv. user_hash — saytdagi foydalanuvchining anonim xeshi (shaxsiy ma'lumot emas), faqat kunlik limit uchun.
CREATE TABLE ai_usage (
    id            BIGSERIAL PRIMARY KEY,
    user_hash     VARCHAR(64),
    target        VARCHAR(40),                 -- kesh javobida NULL
    profile       VARCHAR(20) NOT NULL,
    kind          VARCHAR(30) NOT NULL,
    input_tokens  INTEGER NOT NULL DEFAULT 0,
    output_tokens INTEGER NOT NULL DEFAULT 0,
    cost_usd      NUMERIC(10, 6) NOT NULL DEFAULT 0,
    cache_hit     BOOLEAN NOT NULL DEFAULT false,
    ok            BOOLEAN NOT NULL DEFAULT true,
    error         VARCHAR(20),                 -- rate, transient, auth, bad, invalid
    latency_ms    INTEGER,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_ai_usage_user_created ON ai_usage (user_hash, created_at) WHERE user_hash IS NOT NULL;
CREATE INDEX ix_ai_usage_created_at ON ai_usage (created_at);

-- Bo'g'in (yoki butun provayder) holati: chetlatish muddati, ketma-ket xatolar, kalit noto'g'ri bo'lsa o'chirilgan.
-- Barcha worker'lar uchun umumiy.
CREATE TABLE provider_state (
    name            VARCHAR(40) PRIMARY KEY,   -- bo'g'in id yoki provayder nomi (auth xatosi butun provayderga)
    cooldown_until  TIMESTAMPTZ,
    fails           INTEGER NOT NULL DEFAULT 0,
    disabled_key    VARCHAR(12),               -- o'chirilgan kalit izi; kalit almashtirilsa o'zi yoqiladi
    last_error      VARCHAR(200),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Navbat: daqiqalik (m) va kunlik (d) hisoblagich. Joy olish atomar: INSERT … ON CONFLICT … WHERE n < limit.
CREATE TABLE provider_counters (
    target  VARCHAR(40) NOT NULL,
    win     CHAR(1) NOT NULL CHECK (win IN ('m', 'd')),
    bucket  TIMESTAMPTZ NOT NULL,
    n       INTEGER NOT NULL,
    PRIMARY KEY (target, win, bucket)
);

-- RAG manbalari va bo'laklari (13b to'ldiradi).
CREATE TABLE rag_sources (
    id          BIGSERIAL PRIMARY KEY,
    title       VARCHAR(300) NOT NULL,
    kind        VARCHAR(30) NOT NULL,          -- papka = manba turi (spetsifikatsiya, darslik, ...)
    uri         VARCHAR(500),
    checksum    CHAR(64) NOT NULL UNIQUE,      -- sha256: fayl bir marta ishlanadi
    topic_id    BIGINT,
    is_active   BOOLEAN NOT NULL DEFAULT true,
    meta        JSONB NOT NULL DEFAULT '{}',
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_rag_sources_topic_id ON rag_sources (topic_id);

CREATE TABLE rag_chunks (
    id          BIGSERIAL PRIMARY KEY,
    source_id   BIGINT NOT NULL REFERENCES rag_sources(id) ON DELETE CASCADE,
    position    INTEGER NOT NULL,
    text        TEXT NOT NULL,
    token_count SMALLINT,
    meta        JSONB NOT NULL DEFAULT '{}',
    embedding   HALFVEC(768)                   -- gemini-embedding-2
);
CREATE INDEX ix_rag_chunks_source_id ON rag_chunks (source_id);
CREATE INDEX ix_rag_chunks_embedding ON rag_chunks USING hnsw (embedding halfvec_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX ix_rag_chunks_text_trgm ON rag_chunks USING gin (text gin_trgm_ops);

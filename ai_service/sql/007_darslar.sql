-- 13e: dars qoralamalari (darslar-<versiya>.json katalogi bo'yicha, docs/oquv-ish-reja.md 8.1 shabloni).
-- content — modelning tuzilgan javobi (tekshirilgan), blocks — sayt dars bloklari (content_blocks.kind/data shaklida).
-- Saytda faqat ekspert tasdiqlagandan keyin ko'rsatiladi (holat saytda); bu yerda — qoralama va manbalari.
CREATE TABLE ai_darslar (
    lesson_code     VARCHAR(20) PRIMARY KEY,           -- 1.2.1a.03
    topic_code      VARCHAR(16) NOT NULL,              -- bosh mavzu: 1.2.1a
    leaf_code       VARCHAR(16) NOT NULL,              -- spetsifikatsiya bargi: 1.2.1
    title           VARCHAR(300) NOT NULL,
    level           SMALLINT NOT NULL,
    content         JSONB NOT NULL,
    blocks          JSONB NOT NULL,
    sources         JSONB NOT NULL DEFAULT '[]',
    target          VARCHAR(40) NOT NULL,
    prompt_version  VARCHAR(40) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_ai_darslar_topic ON ai_darslar (topic_code);

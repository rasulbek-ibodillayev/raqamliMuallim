-- 13d: oqim so'rovlari (imzoli token bilan bir martalik) va oldindan tayyorlangan konspektlar.

-- Sayt so'rovni X-Api-Key bilan qo'yadi, brauzer esa oqimni token bilan oladi (GET /v1/oqim/<token>).
-- So'rov matni URL'ga tushmaydi (nginx loglari), shu jadvalda 5 daqiqa turadi, bir marta ishlatiladi.
CREATE TABLE ai_streams (
    id          UUID PRIMARY KEY,
    kind        VARCHAR(30) NOT NULL,          -- javob, tushuntirish
    params      JSONB NOT NULL,
    user_hash   VARCHAR(64),
    used_at     TIMESTAMPTZ,
    expires_at  TIMESTAMPTZ NOT NULL
);
CREATE INDEX ix_ai_streams_expires_at ON ai_streams (expires_at);

-- Barg mavzu konspekti (spetsifikatsiya kodi bo'yicha): darslik parchalaridan, tunda limitga sig'adigan tezlikda.
-- Sayt ekspert tasdiqlagandan keyin ko'rsatadi (holat saytda); bu yerda — qoralama va uning manbalari.
CREATE TABLE ai_konspekt (
    topic_code      VARCHAR(16) PRIMARY KEY,
    catalog_version VARCHAR(10) NOT NULL,
    title           VARCHAR(300) NOT NULL,
    blocks          JSONB NOT NULL,
    sources         JSONB NOT NULL DEFAULT '[]',
    target          VARCHAR(40) NOT NULL,
    prompt_version  VARCHAR(40) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

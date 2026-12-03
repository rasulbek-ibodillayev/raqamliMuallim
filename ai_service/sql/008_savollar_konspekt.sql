-- 13e: darslar bo'yicha AI test savollari (ikkinchi model tekshiruvi bilan) va bosh mavzu konspekti (chizmalar bilan).

-- Savol sayt formatida (content_import.check_question): {type, difficulty, text, data, answer, explanation}.
-- check — ikkinchi model (boshqa oila) kalitni ko'rmasdan bergan javob; verdict: tayyor | muammoli | tekshirilmadi.
-- Saytga ekspert tasdig'idan keyin o'tadi (status saytda).
CREATE TABLE ai_savollar (
    id              BIGSERIAL PRIMARY KEY,
    lesson_code     VARCHAR(20) NOT NULL,
    topic_code      VARCHAR(16) NOT NULL,
    sig             CHAR(64) NOT NULL UNIQUE,          -- sha256(normallashgan matn + data): takror yozilmaydi
    question        JSONB NOT NULL,
    target          VARCHAR(40) NOT NULL,
    check_answer    JSONB,
    check_target    VARCHAR(40),
    verdict         VARCHAR(16) NOT NULL DEFAULT 'tekshirilmadi',
    prompt_version  VARCHAR(40) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_ai_savollar_lesson ON ai_savollar (lesson_code);
CREATE INDEX ix_ai_savollar_verdict ON ai_savollar (verdict) WHERE verdict <> 'tayyor';

-- Bosh mavzu konspekti (darslar-<versiya>.json dagi 40 ta mavzu): dars qoralamalari va darsliklar asosida,
-- umumiy sxema, jadvallar, yechish usullari. blocks — sayt content_blocks shaklida (mermaid → svg keyin qo'shiladi).
CREATE TABLE ai_mavzu_konspekt (
    topic_code      VARCHAR(16) PRIMARY KEY,
    title           VARCHAR(300) NOT NULL,
    content         JSONB NOT NULL,
    blocks          JSONB NOT NULL,
    sources         JSONB NOT NULL DEFAULT '[]',
    target          VARCHAR(40) NOT NULL,
    prompt_version  VARCHAR(40) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

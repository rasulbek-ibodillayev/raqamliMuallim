-- 13e: eski savollarni mustaqil yechish va ekspertiza holati.

-- Har savolga bir nechta mustaqil yechim: A — manbaga tayanib to'liq yechim, B — boshqa oiladagi model (kalitni ham,
-- A yechimini ham ko'rmaydi), C — kalitsiz savolda uchinchi model, J — ochiq savolda javoblarni solishtiruvchi.
-- answer: {"keys": [0, 2]} (variantli) yoki {"value": "..."} (ochiq); NULL — model yecha olmadi.
CREATE TABLE src_solutions (
    question_id    BIGINT NOT NULL REFERENCES src_questions(id) ON DELETE CASCADE,
    role           CHAR(1) NOT NULL CHECK (role IN ('A', 'B', 'C', 'J')),
    target         VARCHAR(40) NOT NULL,
    family         VARCHAR(20) NOT NULL,
    answer         JSONB,
    blocks         JSONB NOT NULL DEFAULT '[]',
    sources        JSONB NOT NULL DEFAULT '[]',
    method_source  VARCHAR(20),                 -- manba | hisob | umumiy_bilim (A uchun)
    confidence     VARCHAR(6),                  -- yuqori | orta | past
    prompt_version VARCHAR(40) NOT NULL,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (question_id, role)
);

-- verdict: kelishgan | kalit_shubhali | farq | kalitsiz_kelishgan | kalitsiz_farq | yechilmadi | rasm | tashqi
-- review_priority: kichigi ekspertga oldin (1 — kalit xato bo'lishi ehtimoli yuqori).
-- review_status: kutmoqda | tasdiqlandi | rad | tashqi (ekspertizaga tushmaydi: pedagogika, eski tillar, ruscha).
ALTER TABLE src_questions
    ADD COLUMN verdict         VARCHAR(20),
    ADD COLUMN reasons         TEXT[] NOT NULL DEFAULT '{}',
    ADD COLUMN review_priority SMALLINT,
    ADD COLUMN review_status   VARCHAR(12) NOT NULL DEFAULT 'kutmoqda',
    ADD COLUMN reviewed_by     INTEGER,         -- asosiy saytdagi ekspert id'si (shaxsiy ma'lumot emas)
    ADD COLUMN reviewed_at     TIMESTAMPTZ,
    ADD COLUMN solved_at       TIMESTAMPTZ;

CREATE INDEX ix_src_questions_review ON src_questions (review_status, review_priority, id) WHERE verdict IS NOT NULL;

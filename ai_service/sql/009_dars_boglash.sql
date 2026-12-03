-- 13e: eski savollarni darsga bog'lash (darslar-<versiya>.json katalogi).
-- catalog_lessons — darslar matni va embedding'i (bge-m3, 1024); matn o'zgarsa embedding qayta hisoblanadi.
CREATE TABLE catalog_lessons (
    code        VARCHAR(20) PRIMARY KEY,               -- 1.2.1a.03
    topic_code  VARCHAR(16) NOT NULL,                  -- bosh mavzu
    leaf_code   VARCHAR(16) NOT NULL,                  -- spetsifikatsiya bargi
    position    SMALLINT NOT NULL,
    level       SMALLINT NOT NULL,
    title       VARCHAR(300) NOT NULL,
    body        TEXT NOT NULL,                         -- embedding matni: bosh mavzu, dars nomi, mazmuni
    text_hash   CHAR(64) NOT NULL,
    embedding   HALFVEC(1024)
);
CREATE INDEX ix_catalog_lessons_leaf ON catalog_lessons (leaf_code);

-- Savol o'z bargi (topic_code) ichida mazmuni eng yaqin darsga bog'lanadi.
-- lesson_cos — xom kosinus (past bo'lsa — katalogda mos dars yo'q bo'lishi mumkin, qamrov hisobotida ko'rsatiladi).
ALTER TABLE src_questions
    ADD COLUMN lesson_code  VARCHAR(20),
    ADD COLUMN lesson_score REAL,
    ADD COLUMN lesson_cos   REAL;
CREATE INDEX ix_src_questions_lesson ON src_questions (lesson_code);

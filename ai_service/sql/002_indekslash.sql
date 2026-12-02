-- 13b: manbalarni indekslash — spetsifikatsiya katalogi, sahifalar, bo'laklar, import qilingan savollar.

-- Spetsifikatsiya bo'limlari (kod "4") va kichik mavzulari ("4.1"). Versiya — spetsifikatsiya yili.
CREATE TABLE spec_topics (
    version     VARCHAR(10) NOT NULL,
    code        VARCHAR(10) NOT NULL,
    parent      VARCHAR(10),
    title       VARCHAR(300) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    questions   SMALLINT,                      -- bo'limdan testdagi savollar soni
    level       VARCHAR(30),                   -- Bilish / Qo'llash / Mulohaza yuritish
    embedding   HALFVEC(768),
    PRIMARY KEY (version, code)
);

ALTER TABLE rag_sources
    ADD COLUMN folder     VARCHAR(60) NOT NULL DEFAULT '',
    ADD COLUMN status     VARCHAR(12) NOT NULL DEFAULT 'new',   -- new, done, partial (sahifa o'qilmadi — qayta uriniladi), error
    ADD COLUMN error      TEXT,
    ADD COLUMN pages      INTEGER,
    ADD COLUMN session    VARCHAR(7),                           -- attestatsiya sessiyasi: "2024-05" yoki "2022"
    ADD COLUMN updated_at TIMESTAMPTZ NOT NULL DEFAULT now();
CREATE UNIQUE INDEX ux_rag_sources_uri ON rag_sources (uri);

-- Sahifa matni (tozalangan). method: text — PDF matn qatlami, vision — rasmdan o'qilgan, docx.
CREATE TABLE rag_pages (
    source_id    BIGINT NOT NULL REFERENCES rag_sources(id) ON DELETE CASCADE,
    number       INTEGER NOT NULL,
    method       VARCHAR(8) NOT NULL,
    text         TEXT NOT NULL,
    target       VARCHAR(40),                  -- vision bo'lsa: qaysi model o'qidi
    needs_review BOOLEAN NOT NULL DEFAULT false,
    PRIMARY KEY (source_id, number)
);

ALTER TABLE rag_chunks
    ADD COLUMN page_from   INTEGER,
    ADD COLUMN page_to     INTEGER,
    ADD COLUMN text_norm   TEXT NOT NULL DEFAULT '',             -- qidiruv uchun: kichik harf, apostrof va alifbo bir xil
    ADD COLUMN topic_code  VARCHAR(10),
    ADD COLUMN topic_score REAL,
    ADD COLUMN index_ver   VARCHAR(40) NOT NULL DEFAULT '';
DROP INDEX ix_rag_chunks_text_trgm;
CREATE INDEX ix_rag_chunks_norm_trgm ON rag_chunks USING gin (text_norm gin_trgm_ops);
CREATE INDEX ix_rag_chunks_topic ON rag_chunks (topic_code);

-- Import qilingan savollar (eski attestatsiya va namunaviy). Bir xil savol bitta qator, uchragan joylari — occurrences.
CREATE TABLE src_questions (
    id          BIGSERIAL PRIMARY KEY,
    text_hash   CHAR(64) NOT NULL UNIQUE,      -- normallashgan savol + variantlar
    qtype       VARCHAR(10) NOT NULL,          -- single, multiple, open, matching
    text        TEXT NOT NULL,
    options     JSONB NOT NULL DEFAULT '[]',
    answer      JSONB,                         -- {"keys": [1]} (0 dan) yoki {"value": "..."}; kalit yo'q — NULL
    has_image   BOOLEAN NOT NULL DEFAULT false,
    topic_code  VARCHAR(10),
    topic_score REAL,
    flags       TEXT[] NOT NULL DEFAULT '{}',  -- no_key, options_count, duplicate_options, ocr_suspect, needs_image,
                                               -- key_conflict, russian, outside_spec
    fixes       JSONB NOT NULL DEFAULT '[]',   -- [{"tur": ..., "oldin": ..., "keyin": ...}] — qaytarib olinadi
    embedding   HALFVEC(768),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_src_questions_topic ON src_questions (topic_code);
CREATE INDEX ix_src_questions_flags ON src_questions USING gin (flags);

CREATE TABLE src_question_occurrences (
    question_id BIGINT NOT NULL REFERENCES src_questions(id) ON DELETE CASCADE,
    source_id   BIGINT NOT NULL REFERENCES rag_sources(id) ON DELETE CASCADE,
    page        INTEGER NOT NULL DEFAULT 0,
    number      INTEGER NOT NULL DEFAULT 0,    -- fayldagi tartib raqami
    raw         TEXT NOT NULL,                 -- asl ko'rinishi (tuzatishlardan oldin)
    answer      JSONB,                         -- shu fayldagi kalit (fayllar orasida farq — key_conflict)
    PRIMARY KEY (question_id, source_id, page, number)
);
CREATE INDEX ix_src_occ_source ON src_question_occurrences (source_id);

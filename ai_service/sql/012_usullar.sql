-- 13e: eski savollar yechimlari ekspertizasi va yechish usullari bazasi.
-- Ekspert kalitni tuzatsa — src_questions.answer yangilanadi, eskisi fixes ga {"tur": "kalit", "oldin", "keyin"} bilan;
-- izohi expert_note da. Tasdiqlangan yechimdan usul olinadi: dars bo'yicha (lesson_code), AI tutor javobida eng ustuvor
-- manba, o'qituvchiga darsda «Yechish usullari». Embedding yo'q — usullar kam, so'z o'zaklari bilan moslanadi.
ALTER TABLE src_questions ADD COLUMN expert_note TEXT;

CREATE TABLE ai_usullar (
    id           BIGSERIAL PRIMARY KEY,
    lesson_code  VARCHAR(20) NOT NULL,
    question_id  BIGINT REFERENCES src_questions(id) ON DELETE SET NULL,
    title        VARCHAR(200) NOT NULL,
    blocks       JSONB NOT NULL,
    reviewed_by  INTEGER NOT NULL,                 -- asosiy saytdagi ekspert id'si
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX ix_ai_usullar_lesson ON ai_usullar (lesson_code);

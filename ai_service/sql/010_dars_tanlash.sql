-- 13e: attestatsiya savollarini darsga til modeli bog'laydi (embedding barg ichida darsni yaxshi ajratmadi).
-- lesson_by: emb | llm; lesson_note — model «mos dars yo'q» desa, savol nima haqida (katalog bo'shlig'i).
ALTER TABLE src_questions
    ADD COLUMN lesson_by   VARCHAR(4),
    ADD COLUMN lesson_note TEXT;

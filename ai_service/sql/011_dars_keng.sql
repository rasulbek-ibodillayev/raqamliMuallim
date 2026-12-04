-- 13e: barg ichida mos dars topilmagan attestatsiya savollari butun katalog bo'yicha qayta ko'rilgani (keng tanlash).
-- true va lesson_code NULL — katalogda haqiqatan mos dars yo'q (bo'shliq); true va lesson_code bor — barg noto'g'ri edi.
ALTER TABLE src_questions ADD COLUMN lesson_wide BOOLEAN NOT NULL DEFAULT false;

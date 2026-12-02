-- Manba vazni (dolzarblik, 13g): papka koeffitsiyenti × fayl turi koeffitsiyenti (manbalar.json).
-- session_kind: attestatsiya | repetitsiya | demo — sessiyalar.json yoki fayl nomidan.
ALTER TABLE rag_sources
    ADD COLUMN session_kind VARCHAR(12),
    ADD COLUMN weight       REAL NOT NULL DEFAULT 1;

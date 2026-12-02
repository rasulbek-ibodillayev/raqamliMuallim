-- Embedding modeli almashdi: gemini-embedding-2 (768) → Cloudflare @cf/baai/bge-m3 (1024).
-- Gemini indeksi deyarli hamma savolni bitta bo'lakka bog'lagan (69 dan 63), bepul limiti kuniga 1000 matn.
-- Eski vektorlar boshqa fazoda — hammasi o'chiriladi va qayta hisoblanadi (`python -m ai_service indeks`).
-- Mavzuga bog'lash ham embedding'dan — u ham qaytadan.

DROP INDEX IF EXISTS ix_rag_chunks_embedding;

UPDATE rag_chunks SET embedding = NULL, topic_code = NULL, topic_score = NULL;
UPDATE src_questions SET embedding = NULL, topic_code = NULL, topic_score = NULL;
UPDATE spec_topics SET embedding = NULL;

ALTER TABLE rag_chunks ALTER COLUMN embedding TYPE HALFVEC(1024);
ALTER TABLE src_questions ALTER COLUMN embedding TYPE HALFVEC(1024);
ALTER TABLE spec_topics ALTER COLUMN embedding TYPE HALFVEC(1024);

CREATE INDEX ix_rag_chunks_embedding ON rag_chunks USING hnsw (embedding halfvec_cosine_ops) WITH (m = 16, ef_construction = 64);

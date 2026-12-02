# raqamliMuallim — yangi chat uchun xulosa (2026-12-02)

PWA: informatika o'qituvchilarini attestatsiyaga tayyorlaydi (faqat informatika; pedagogika va metodika yo'q).
Stek: Flask 3, Jinja2, Alpine.js, PostgreSQL 16 + pgvector (Docker: `raqamlimuallim-db-1`), SQLAlchemy 2, Alembic.
Papka: `C:\Users\Saidus_work\Desktop\raqamliMuallim`, branch `backend`. Reja: `docs/backend-reja.md`,
qarorlar: `docs/talablar-va-yechimlar.md` (2a bo'lim — AI va RAG).

## Doimiy qoidalar
- Men funksiyani aytaman, sen bitta eng maqbul variantni taklif qilasan.
- Xotira (RAM, disk) sifatni yo'qotmasdan tejaladi.
- Commit va push faqat men aytganda. Commit xabari o'zbekcha.
- Bir vaqtda faqat bitta pytest (oldin boshqa pytest jarayoni yo'qligini tekshir). Test bazasi bitta: `raqamli_test`.
- Tuzatishlar Desktop'dagi «tuzatish N.docx» fayllarida (matn va rasmlarni zipfile bilan ol).
- Brauzerda tekshirish faqat nusxa bazada (`CREATE DATABASE … TEMPLATE raqamli`), ishdan keyin nusxa o'chiriladi.
- Xavfli migratsiyadan oldin `pg_dump` bilan `zaxira/` ga zaxira.
- `zaxira/`, `scripts/sinov_malumot.py`, `ai_service/manbalar/` hech qachon commit qilinmaydi.
- Kalitlar (Telegram, SMTP, Google, AI) faqat `.env` da, chatda yozilmaydi.
- `.claude/launch.json` dagi vaqtinchalik o'zgarish commitdan oldin tiklanadi.
- Tarjimalar: `app/translations/ru_core.py`, `core_en.py`, keyin `.venv/Scripts/python scripts/translate.py --extract`.
- Token tejash: fayllarni skriptlar o'qiydi, Claude faqat qisqa hisobot va 3–5 namunani ko'radi.
- Kompyuter qayta yoqilsa — avval Docker Desktop (baza konteynerda).

## Holat
- 1–12, 10b, 10c: commit va push qilingan. 13a (AI xizmati skeleti) — commit `9385f6c`, push qilingan.
- **13b (manbalarni indekslash) — tugadi, commit qilinmagan.** 76 ta AI testi o'tadi (`.venv/Scripts/python -m pytest ai_service/tests -q`).
  Migratsiyalar `002_indekslash`, `003_manba_vazni`, `004_embedding_bge_m3` `raqamli_ai` ga qo'llangan.
- Indeks (2026-12-02): 103 fayl (100 done, 3 nusxa, xato yo'q), 5937 sahifa; 7936 bo'lak, 5040 savol (2719 kalitli);
  hammasi embedding qilingan va mavzuga bog'langan. Zaxira: `zaxira/raqamli_ai-embedding-almashishidan-oldin-2026-12-02.dump`.

## AI xizmati (`ai_service/`)
- Alohida Flask jarayoni, 127.0.0.1:5100, `X-Api-Key`. Baza `raqamli_ai`, SQL migratsiyalar `sql/NNN_*.sql`.
- Buyruqlar: `python -m ai_service ishga | migratsiya | tekshir | tozalash | kalit | spetsifikatsiya <pdf> <versiya> | indeks [papka] [--fayl NOM] [--qayta] [--max-rpm N]`.
- API: `GET /v1/holat`, `POST /v1/chat`, `POST /v1/qidiruv {sorov, limit, mavzu}`.
- `providers.json`: provayderlar zanjiri. Profillar: quality, verify, fast, vision.
  vision = gemini-flash-lite → gemma → openrouter-nemotron-vl (`reasoning` o'chiq; OpenRouter bepul tarif ≈50 so'rov/kun).
  Har modelga `extra` (so'rov tanasiga qo'shimcha) berish mumkin.
- Kalitlar `ai_service/.env` da: GEMINI, GROQ, OPENROUTER, CLOUDFLARE (MISTRAL pullik — ishlatilmaydi).
- Router: 429 — chetlatish 1 soatgacha, 503/timeout — 10 daqiqagacha; 401/403 — provayder o'chadi (kalit almashsa qayta yoqiladi).
- Embedding: Cloudflare `@cf/baai/bge-m3`, 1024, halfvec (2026-12-02 dan; Gemini indeksi 69 savoldan 63 tasini bitta
  bo'lakka bog'lagan, bepul limiti 1000 matn/kun). Cloudflare bepul: 10 000 neuron/kun (05:00 Toshkent), to'liq qayta
  embedding ≈3400 neuron — kuniga ko'pi bilan 2 marta. Qidiruv: pgvector + pg_trgm, RRF (K=60).

## Indekslash (13b) — asosiy qarorlar
- Manbalar: `ai_service/manbalar/<papka>/`, papka turi `ai_service/manbalar.json` da (rol: bilim/savol, ustuvorlik,
  koeffitsiyent, tur_koeffitsiyent). 103 fayl, 5757 sahifa.
- OCR — vision model; natija keshda abadiy; fondagi ish daqiqasiga 15 so'rovgacha.
- Gemini darslik matnini `RECITATION` filtri bilan rad etadi (fayllar mualliflar ruxsati bilan ishlatiladi, lekin model buni
  bilmaydi) — shunday sahifalarni Nemotron o'qiydi.
- Bitta sahifaga jami kutish 15 daqiqa; o'qilmagan sahifa `failed`, fayl `partial` → keyingi ishga tushirishda qayta uriniladi.
- Savollar: model faqat ajratadi; tozalash va tekshirish `ingest/questions.py` da deterministik, har tuzatish `fixes` ga yoziladi.
  Belgilar: no_key, options_count, duplicate_options, key_out_of_range, ocr_suspect, needs_image, russian, key_conflict.
  Kalit hech qachon taxmin qilinmaydi; kirillcha «В», «Д» — kalit olinmaydi.
- Sessiya sanasi fayl nomidan yoki `manbalar/attestatsiya_savollari/sessiyalar.json` dan. Sanasi noma'lum fayllar
  (foydalanuvchi bilmaydi) sanasiz qoladi.
- Manba vazni `rag_sources.weight`: repetitsiya va demo — 0.5, attestatsiya — 1.0 (13g dolzarblikda ishlatiladi).
- Spetsifikatsiya katalogi `ai_service/spetsifikatsiya/2025.json` (12 bo'lim, 28 kichik mavzu).

## 2026-11-30 kechki ko'rik (indekslash davomida)
- 104 fayldan 37 tasi `done`; 982 savol (574 kalitli), 6560 bo'lak (embedding oxirida).
- `no_key` ko'pi to'g'ri: sinov.uz skrinshotlari («Inform 2026 Bahorgi sinov», «Demo 2026») manbada kalitsiz.
- `questions.py` ga 2 tuzatish (73 test o'tadi): ochiq javob boshidagi «J»/«Javob:» (kirillcha «Ж») olinadi;
  oxirgi variant keyingi savol boshi bo'lsa olinadi (`keyingi_savol_boshi`). Bazadagi eski yozuvlar hali tuzatilmagan:
  upsert `answer` ni COALESCE bilan saqlaydi — indekslash tugagach savollarni qayta ishlash va javob prefiksini SQL bilan tozalash kerak.

- Provayderlar: Mistral endi faqat oldindan to'lov bilan (402) — zanjirlardan olindi. Cloudflare token ishlaydi.
  Qwen3.8-27b rasmni o'qiydi va darslik sahifasida Nemotron'dan aniqroq: vision zanjiri endi
  gemini-flash-lite → gemma → groq-qwen (1000/kun) → nemotron → cloudflare-qwen (~30/kun).
  `openrouter-llama` OpenRouter'dan olib tashlangan — quality zanjirida groq-qwen bilan almashtirildi.
  `tekshir` Cloudflare uchun 405 ko'rsatadi (GET /models yo'q) — bu kalit xatosi emas.

## 2026-12-02: 13b yakuni
- `run()` mavzuga bog'lashdan oldin `spec.load` ni chaqiradi (model almashganda mavzular embedding'siz qolardi).
- Upsert: eski javob boshqa faylda tasdiqlanmasa yangisiga almashadi; `key_conflict` har faylda qaytadan hisoblanadi
  (oldin qo'shilib borardi); katta-kichik harf farqi ziddiyat emas.
- Bitta variantli savol (`savol_javob`, 1750 ta) javobidan «A » belgisi olinadi, mantiqiy «A va B», «A <=> B» qoladi.
- Belgilar: no_key 2321, options_count 403, ocr_suspect 157, russian 122, key_conflict 79, duplicate_options 73,
  needs_image 48, key_out_of_range 13.
- Ma'lum kamchilik (13c): mavzuga bog'lashda «MOOC» (12.4) hamma narsa tushadigan mavzu — 932 savol (pedagogika, Word,
  sanoq sistemalari aralash). Kalit so'zlar va pedagogika uchun alohida toifa kerak.
- Faqat savol papkalarini qayta ishlash: `indeks attestatsiya_savollari namunaviy_savollar --qayta` (bo'laklar qayta
  embedding qilinmaydi, Cloudflare limiti tejaladi).

## Keyingi qadamlar
1. 13c: [backend-reja.md](backend-reja.md) dagi 5 band; turlar va ustuvorlik — [oge-ege-manba-tahlili.md](oge-ege-manba-tahlili.md).
   Birinchi: kichik mavzular, MOOC muammosi, pedagogika toifasi, kalit so'zlar va o'lchov.
2. Commit — faqat foydalanuvchi aytganda (13b hali commit qilinmagan).

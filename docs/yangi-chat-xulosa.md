# raqamliMuallim — yangi chat uchun xulosa (2026-12-03)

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

## Holat (2026-12-05 kechqurun)
- 1–12, 10b, 10c, 13a–13g, yangi diagnostika, attestatsiyada Y2 va 15 (sertifikat): commit va push qilingan
  (`backend`, 2026-12-05). Keyingi ish — yangi commitda; faqat foydalanuvchi aytganda commit (o'zbekcha xabar).
  Commitga kirmaydi: `.claude/launch.json` (vaqtincha `raqamliMuallim-sinov` va `ai-xizmat` — commitdan oldin
  `git checkout`, keyin qaytariladi), `zaxira/`, `scripts/sinov_malumot.py`, `ai_service/manbalar/`.
- Testlar: sayt 1392 ta (`.venv/Scripts/python -m pytest tests -q`, ~9 daqiqa — fonda), AI xizmati 192 ta
  (`.venv/Scripts/python -m pytest ai_service/tests -q`, ~75 s). Bir vaqtda faqat bitta pytest (fondagi to'liq
  jarayon ketayotganda kichik testni ham ishga tushirma — umumiy `raqamli_test` bazasi).
- Migratsiyalar: asosiy va nusxa bazada `a7d2c9e4f150` (15: ixcham sertifikat); `raqamli_ai` da `006`–`012`.
  Zaxiralar `zaxira/` da (oxirgisi `raqamli-sertifikatdan-oldin-2026-12-05.dump`).
- Sayt mavzulari = darslar katalogi: 12 bo'lim → 40 mavzu → 294 dars. Nusxa baza `raqamli_sinov_tekshiruv`
  (brauzer, 5001-port, `preview_start raqamliMuallim-sinov`); AI xizmati 5100-port (`preview_start ai-xizmat`).
- Kompyuter qayta yoqilsa: Docker Desktop → fondagi zanjirni qayta ishga tushirish (qolgan joydan davom etadi):
  `dars` → `savollar` → `mavzu-konspekt` → `chizma` (har biri `python -m ai_service <buyruq>`, PYTHONIOENCODING=utf-8).
  2026-12-05 17:30 holati: `ai_darslar` 268/294, `ai_savollar` 8 (savollar hali boshlanmagan), mavzu konspekti 1,
  eski savollar yechimi (`yechish`) 942 ta. Kompyuter ikki marta o'chib, ish to'xtagan — uyqu rejimini o'chirish kerak.
  Holatni tekshirish: `ai_darslar`, `ai_savollar`, `ai_mavzu_konspekt` soni.

## AI xizmati (`ai_service/`)
- Alohida Flask jarayoni, 127.0.0.1:5100, `X-Api-Key`. Baza `raqamli_ai`, SQL migratsiyalar `sql/NNN_*.sql`.
- Buyruqlar: `python -m ai_service ishga | migratsiya | tekshir | tozalash | kalit | spetsifikatsiya <pdf> <versiya> |
  indeks [papka] [--fayl NOM] [--qayta] [--max-rpm N] | mavzu [--qamrov] | generator [tur] [--soni N] [--urug S] |
  baseline [--soni 80] [--model M] [--k 4] [--faqat-kesh] | konspekt [kod ...] [--qayta] |
  yechish [--soni N] [--mavzu K] [--hukm] | dars [kod ...] [--mavzu K] [--qayta] | savollar [kod ...] [--mavzu K] |
  mavzu-konspekt [kod ...] [--qayta] | chizma [--qayta] | dars-boglash [--llm-qayta]`.
- API: `GET /v1/holat`, `POST /v1/chat`, `POST /v1/qidiruv {sorov, limit, mavzu}`, `POST /v1/javob`,
  `POST /v1/tushuntirish` ("oqim": true — token), `GET /v1/oqim/<token>` (kalitsiz, SSE), `GET /v1/konspekt/<kod>`.
- `providers.json`: provayderlar zanjiri. Profillar: quality, verify, fast, vision, tutor (suhbat:
  Flash-Lite → gpt-oss → Llama → Gemma; Gemma fikrlashi o'chmaydi, 40–60 s).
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

## 2026-12-02: 13c (1)–(2) — mavzuga bog'lash
- Katalog `spetsifikatsiya/2025.json`: mavzu ichida `kichik` (16 ta: 1.2.1–1.2.3, 2.2.1–2, 3.1.1–3, 4.1.1–2, 4.2.1–3,
  5.3.1–2, 6.2.1–2, 9.1.1–2, 9.2.1–2), har bargda `kalit` (regex, `topics.keyword_text` — qavslar saqlanadi).
  Tashqi toifalar: «P» pedagogika (125 savol), «E» Pascal/Delphi/Basic (212 savol).
- `ingest/topics.py`: ball = kosinus − mavzuning jadval bo'yicha o'rtachasi (hub tuzatishi) + 0.07 × kalit (≤3).
  `spec.load` yangi/o'zgargan mavzu embedding qilsa — `indeks` hammasini qayta bog'laydi.
- `python -m ai_service mavzu [--qamrov]`: qayta bog'lash + aniqlik + qamrov. Namuna `baholash/mavzu_namuna.json`:
  attestatsiya 191 savol (barg 92%), nazorat 50 savol boshqa manbadan (barg 82%, mavzu 84%).
- Bug tuzatildi: variantsiz savol (2604 ta) embedding matni NULL → « » edi; `pipeline.QUESTION_TEXT` COALESCE bilan,
  qayta embedding qilindi. «MOOC» 1266 → 116 savol.

## 2026-12-02: 13c (3)–(4) — qamrov va generator
- `python -m ai_service mavzu --qamrov` → [qamrov-hisoboti.md](qamrov-hisoboti.md): barg mavzu bo'yicha eski savollar,
  kalitlilari, darslik bo'laklari, attestatsiyada (hammasi va 2024+) uchragani; ⚠ — kalitli savol < 15
  (4.1.2 graflar, 5.3.2 JavaScript, 10.2 CSS). Attestatsiya 2024+ dagi pedagogika — 59 savol (fan savollari ~200).
- `ai_service/generator.py`: 15 tur, `make(tur, seed)` → Question (matn, 4 variant, kalit, izoh, params); model yo'q,
  urug' bir xil — savol bir xil. Noto'g'ri variantlar odatiy xatolardan. `for_topic("1.2")` — mavzu bo'yicha turlar.
  `python -m ai_service generator [tur] [--soni N] [--urug S]`. Testlar kalitni boshqa usulda qayta hisoblaydi
  (Fano tekshiruvidagi xatoni shu test topdi). Hali ilovaga ulanmagan (13f / test yig'ish).

## 2026-12-02: 13c (5) — RAG baseline (13c yakunlandi)
- `python -m ai_service baseline [--soni 80] [--model M] [--k 4] [--faqat-kesh]` → [rag-baseline.md](rag-baseline.md).
  RAG faqat bilim papkalaridan (darslik, spetsifikatsiya) — savol bazasidagi kalit sizmaydi (testda tekshiriladi).
- Gemma 503 bergani uchun groq-gpt-oss ishlatildi; Groq kunlik token limiti (~200k) 135/160 chaqiruvda tugadi,
  hisobot `--faqat-kesh` bilan keshdagi javoblardan, ikkala rejimda javob bor 63 savol bo'yicha tuzildi.
- Natija: manbasiz 77.8%, RAG bilan 76.2% (to'g'rilagan 1, buzgan 2); attestatsiya 76.7% → 70.0%.
  Bo'lim 1 (sanoq, axborot o'lchovi) — 40%, lekin xatolarning kamida 5 tasida manba kaliti xato
  (1100101₂=101, 8192 bit=1 KB, tasvir hajmi 202500, eng kichik yig'indi 3 va 4, Word Tab), 2 tasi blok-sxema rasmsiz
  (`needs_image` belgisi qo'yilmagan). Haqiqiy aniqlik ~85%+.
- Xulosa: darslik parchalari javob aniqligini oshirmaydi → RAG izoh va manba ko'rsatish uchun; model kalit xatosini
  topa oladi → 13e da kalitni tekshirish (ikki model kelishmasa — ekspertizaga) foydali.

## 2026-12-03: 13d — javob, tushuntirish, oqim va konspekt
- AI xizmati: `tutor.py` (bloklar, so'rov tuzish, imzoli token, SSE, konspekt), `sql/005_oqim_konspekt.sql`
  (`ai_streams`, `ai_konspekt`), `client.chat_stream`, `router.stream` (complete bilan bitta `_run` sikli).
  Promptlar: `javob_v1`, `tushuntirish_v1` (oddiy matn — dars kartasi va ovoz uchun), `konspekt_v1`.
- Jonli sinov (nusxa baza, brauzer): savol → 6 s da javob (jadval, kod, manbalar). Topilgan va tuzatilgan:
  Gemma 4 fikrlashni `<thought>` bilan matnga qo'shadi va o'chirib bo'lmaydi (400 «Thinking budget is not supported»,
  javob 40–60 s) → filtr + `tutor` profilida oxirida; Cloudflare oqimda sonni JSON son qilib yuboradi (`"content": 10`);
  Groq qwen «Request too large» (429) butun bo'g'inni chetlatardi → endi `bad`.
- Konspekt 1.2.3 jonli yozildi (Flash-Lite, 15 blok, 3 darslik manbasi). Qolgan 39 tasi: `python -m ai_service konspekt`
  (tunda; ~40 so'rov).
- Sayt: `services/ai_tutor.py` → `/v1/tushuntirish` (prompt endi xizmatda), `start_answer`, `stream_proxy`;
  `/app/tutor/savol` (limit `tutor` 30/soat; kunlik 20 — xizmatda), `/app/tutor/oqim/<token>` (faqat ishlab chiqishda
  ishlatiladi: serverda nginx `location /app/tutor/oqim/ { proxy_pass http://127.0.0.1:5100/v1/oqim/; proxy_buffering off; }`
  — 16-bosqich); `tutor.js` oqim, bloklar, manbalar, AI ishlamasa darslik parchalari; `sw.js` → `rm-v21`, oqim keshlanmaydi.
- `.claude/launch.json` ga vaqtincha `ai-xizmat` (port 5100) qo'shildi — commit qilinmaydi.

## 2026-12-03: 13e boshlandi, mavzular katalogdan, ish reja
- 13e (1): `ai_service/solver.py`, `sql/006_yechimlar.sql` (qo'llangan), `python -m ai_service yechish [--soni N]
  [--mavzu K] [--paket 8] [--hukm]`: B (gpt-oss, paketda) → A (boshqa oila, RAG, qadam-baqadam) → C (kalitsizda
  uchinchi oila) → J (ochiq savol solishtirish) → hukm. Har yechim darhol saqlanadi, uzilsa davom etadi. Sinov: 32 savol
  yechildi (182-savolda kalit xatosi topildi), Gemma 503 va Groq limitlari — tunda yurgizish kerak. 40 konspekt yozildi.
- Sayt mavzulari spetsifikatsiyadan: `code` ustuni (migratsiya `e9b2c4f7a613`), `flask katalog-yuklash
  [--qolda-yaratilganni-ochirish]` (`services/spec_catalog.py`) — 12 bo'lim, 28 mavzu, 40 barg; eski qo'lda yaratilgan
  mavzular o'chirildi, 34 savol va 67 generator ko'chdi. Zaxira `zaxira/raqamli-katalog-mavzulardan-oldin-2026-12-03.dump`.
  Testlar eski `namuna_kontent.json` bilan ishlaydi. Sayt testlari 1349, AI 148.
- 2026 kuz rasmlari (14 ta) → `Attestatsiya 2026 kuz (rasmlar).pdf` (sessiya 2026-10), indekslandi; 2 sahifa qo'lda
  tuzatildi (fixes'da). O'qituvchini tayyorlash ish rejasi: [oquv-ish-reja.md](oquv-ish-reja.md).
- Dars darajasidagi katalog: `ai_service/spetsifikatsiya/darslar-2025.json` ([darslar-katalogi.md](darslar-katalogi.md)) —
  40 bosh mavzu, 286 dars (① 96, ② 100, ③ 71, ④ 19). Saytda: bo'lim → bosh mavzu (`topics`, kod `1.2.1a`) → dars
  (`subtopics`, kod `1.2.1a.03`); `flask katalog-yuklash [--eskilarini-almashtirish]`, generatorlar
  `spec_catalog.GENERATOR_LESSON` bo'yicha, ④ daraja `weight=0`, bo'limlar o'qish bosqichi tartibida, 18 ta
  `topic_prerequisites`. Ishchi bazaga qo'llandi (zaxira `zaxira/raqamli-darslar-katalogidan-oldin-2026-12-03.dump`);
  34 savoldan 23 tasi qo'lda aniq darsga qo'yildi.
- Dars qoralamalari: `ai_service/lessons.py`, `sql/007_darslar.sql` (`ai_darslar`: content — tekshirilgan tuzilma,
  blocks — sayt `content_blocks` shaklida), prompt `dars_v1`, `python -m ai_service dars [kod ...] [--mavzu K]
  [--soni N] [--qayta]` (profil quality, daqiqasiga 6). Kontekst: darslik RAG, barg konspekti, 2 ta attestatsiya
  savoli, bosh mavzu darslari ro'yxati. Matnda 1101_2 → 1101₂, * → ·. Yo'l-yo'lakay: `spec.current_version` endi
  faqat «2025.json» kabi fayllarni oladi. Keyingi: ekspert paneli (dars qoralamasini ko'rish, tahrirlash, tasdiqlash →
  saytdagi `content_blocks`), nazorat savollarini ikkinchi model bilan tekshirish.
- Foydalanuvchi 40 mavzu / 286 dars tuzilishini tasdiqladi (2026-12-03). `ai_service/materials.py`, `sql/008`:
  `python -m ai_service savollar` (darsga ①4/②6/③6/④4 savol, sayt formatida; boshqa oila kalitsiz yechadi →
  tayyor / muammoli / tekshirilmadi, keyingi ishga tushirishda qayta tekshiriladi) va `mavzu-konspekt` (bosh mavzu:
  mindmap, bo'limlar, jadval, mermaid chizmalar, yechish usullari, xatolar, takrorlash). Sinov 1.2.1a: tekshiruv
  2 ta kalit xatosini ushladi (aynan uchta «1», 2A₁₆+1B₁₆). Saytda mermaid faqat `data.svg` bo'lsa chizma
  bo'lib chiqadi — `python -m ai_service chizma [--qayta]` (`ai_service/diagrams.py`): `mmdc` (npm -g
  @mermaid-js/mermaid-cli 12.2.0, foydalanuvchi ruxsati bilan o'rnatilgan) + o'rnatilgan Edge (Chromium yuklanmagan,
  `AI_BROWSER` bilan almashtiriladi), theme default, htmlLabels o'chiq; xato bo'lsa blokka `svg_xato`.
  Tungi zanjir: dars → savollar → mavzu-konspekt → chizma (loglar %TEMP%: dars-run.log, materiallar-run.log).
- Test sahifasida sodda kalkulyator (savollar paneli ostida, `rmCalc`, eval'siz; `sw.js` → `rm-v22`).
- Savollarni darsga bog'lash: `ai_service/lesson_link.py`, `sql/009` (`catalog_lessons` — dars embedding'i,
  `src_questions.lesson_code/score/cos`), `sql/010` (`lesson_by` emb|llm, `lesson_note`), prompt `dars_tanlash_v1`.
  Embedding barg ichida darsni yaxshi ajratmadi (1.2.2 da ~70%) → attestatsiya savollari (945) til modeli bilan:
  dars raqami yoki 0 + «nima haqida» (katalog bo'shlig'i). Zanjir `dars_tanlash`: gpt-oss → qwen → Gemma → Flash-Lite
  (Cloudflare llama bo'sh ro'yxat qaytaradi — chiqarilgan, kesh o'chiq). **Tugadi:** 945 attestatsiya savolidan
  618 tasi darsga (2024+: 122), 327 tasi «mos dars yo'q» (izohi bilan — katalog bo'shlig'i yoki barg xato);
  attestatsiya savoli tushmagan dars 122 ta, A belgisi bor-u savoli yo'q 95, A yo'q-u savoli bor 14.
- Ekspert paneli nomlari 2026-12-03 dan: «Bo'lim» = sections, «Mavzu» = topics (bosh mavzu), «Dars» = subtopics
  (muharrir, savol formasi, banki va navbat filtrlari, xabarlar; ru/en tarjimalari). O'qituvchi sahifalarida hali
  «Kichik mavzu N» yozuvi qolgan.

## 2026-12-03: ekspert paneli — AI qoralamalari (13e)
- AI xizmati: `GET /v1/qoralama/<mavzu>` (dars qoralamalari, mavzu konspekti, savollar soni hukm bo'yicha),
  `GET /v1/savollar?dan=<id>` (sahifa 200) va `?id=1,2` (hozirgi hukm), `POST /v1/chizma {code}` → SVG (mmdc).
- Sayt `services/ai_drafts.py`: «Mavzular va darslar» muharririda mavzu ochilganda AI paneli (qoralamalar soni,
  savollar hukmi, «Konspektni qo'shish»); har darsda «AI qoralamasi» (blok soni, model, sana, manbalar,
  ogohlantirishlar — `svg_xato`, tashlangan `example`) va «Qoralamani qo'yish». Saqlanmaguncha bazaga hech narsa
  yozilmaydi; tasdiqlash = saqlash + mavzuni nashr qilish.
- Mavzu konspekti — mavzu oxiridagi alohida dars, kodi `<mavzu>.K`, weight 0 (testga kirmaydi, savolsiz — to'smaydi);
  `katalog-yuklash --eskilarini-almashtirish` uni o'chirmaydi.
- Chizma: qoralama SVG `svg_src` (Mermaid matni xeshi) bilan keladi — matn o'zgarmasa SVG saqlanadi, o'zgarsa saqlashda
  AI xizmati qayta chizadi; xizmat ishlamasa saytda sxema matni. Muharrirda SVG ko'rinishi bor.
- AI savollari: navbatda «Yangi AI savollarini olish» → source=ai, status=review, `sig=ai:<id>`, `data.ai_check`
  (hukm, tekshiruvchi javobi va modeli; tasdiqlashda olib tashlanadi). Navbat tartibi: muammoli → tekshirilmagan →
  tayyor. Kursor audit jurnalida (`ai_import`) — rad etilgan savol qayta kelmaydi; «tekshirilmadi» hukmi yangilanadi.
- Nusxa baza `raqamli_sinov_tekshiruv` da sinaldi: 1.2.1a.01 qoralamasi va konspekt (3 chizma SVG bilan) saqlandi,
  8 AI savoli navbatga tushdi.
- Namunaviy akkauntlar (`app/cli.py` DEMO_USERS): ekspert `ekspert@raqamlimuallim.uz` / +998931234545, parol
  `parol1234`, maxfiy so'z `informatika`; ishlab chiqishda `/_rol/expert`.

## 2026-12-03 kech: katalog bo'shliqlari va A belgilari (13e)
- `dars-boglash` barg ichida 327 attestatsiya savoliga dars topmagan edi. Ko'pchiligi savol bargi noto'g'ri (Python
  savoli 1.2.1 da, Word tugmalari 8.2 da). Yangi bosqich — keng tanlash (`lesson_link.widen`, `sql/011`
  `lesson_wide`, prompt `dars_tanlash_keng_v1`): butun katalogdan 10 ta eng yaqin dars nomzod, topilsa savol o'sha
  darsga va bargiga o'tadi. Natija: bog'langan attestatsiya savollari 618 → 880, haqiqiy bo'shliq 65 (tarqoq yakka
  savollar va buzilgan matnlar; takrorlanuvchi mavzu qolmadi).
- Katalog 286 → 294 dars (yangi kodlar bo'sh raqam bilan, mavjud kodlar o'zgarmagan): 2.1.10 Kompyuterlar avlodlari
  va turlari, 6.1.11 Word jadvalida hisoblash, 6.1.12 Maxsus belgilar, 6.2.1.13 Avtoto'ldirish va progressiya,
  6.2.1.14 Matn funksiyalari, 6.3.08 Saqlash formatlari va tezkor tugmalar, 8.1.06 Multimedia, 9.2.1.07 Internet
  tarixi va domen zonalari — har biriga 4–12 attestatsiya savoli tushdi. 17 dars mazmuni kengaydi, 11.1.03 →
  «Identifikatsiya, autentifikatsiya va avtorizatsiya», 8.2.04 → «Matn, qatlamlar va effektlar».
- A belgisi endi ma'lumotdan: darsga kamida bitta attestatsiya savoli bog'langan (`dars-boglash --belgilar` JSON va
  `darslar-katalogi.md` ni yozadi): +17, −76; nomuvofiqlik 0. 100 dars attestatsiyada uchramagan (ko'pi ① tushuncha).
- Sayt sinxroni: mavzu konspekti (`<mavzu>.K`) yangi dars qo'shilganda ham oxirida qoladi.
- Zaxiralar: `zaxira/raqamli_ai-keng-tanlashdan-oldin-2026-12-03.dump` (src_questions, catalog_lessons),
  `zaxira/raqamli-katalog-294-dan-oldin-2026-12-03.dump`.

## 2026-12-04: «Dars» nomlari va 13g — dolzarblik vazni
- O'qituvchi sahifalarida «Kichik mavzu» → «Dars» (mavzu darsi, mavzu sahifasi, natija, nazorat, namunaviy dars).
  Mavzu konspekti (`.K`) — «Konspekt», raqamsiz, dars testisiz; darslar soni va «x / y tayyor» hisobiga kirmaydi.
- Spetsifikatsiya: X bo'lim 4 → 3 (PDF VI jadvalida «4», topshiriq qatorlari 3; qatorlar jami 35). Kvota
  `sections.quota`. Y2 (moslashtirish) topshiriqlari: II, VI, IX, XI, XII bo'limlarda bittadan — 5 ta.
- Dars dolzarbligi `subtopics.relevance` (0–100): AI xizmati `dars-boglash --belgilar` hisoblaydi
  (`lesson_link.set_relevance`): savol vazni = manba vazni × 0.5^(yosh/12 oy), bo'lim ichida eng kattasiga nisbat;
  JSON da `dolzarblik`, `darslar-katalogi.md` da «Dolz.» ustuni. `flask katalog-yuklash` saytga yozadi.
- `test_builder.by_relevance`: bo'limlar — kvota nisbatida (eng katta qoldiq, savoli yetmagan bo'limdan qolgani
  boshqalarga), bo'lim ichida — tasodifiy, ehtimol 1 + α × dolzarblik. Attestatsiya (35), yakuniy diagnostika (35),
  oylik, haftalik, ixtiyoriy test. Admin: «Dolzarblik ta'siri» `relevance_pct` (200%).
- Zaxira: `zaxira/raqamli-13g-dan-oldin-2026-12-04.dump`.

## 2026-12-04: 13f — AI zahirasi, o'qituvchi rejimida sxema
- Qaror (2026-11-24) bajarildi, jonli tuzishsiz: tasdiqlangan savol va shablon tugasa, AI savoli (`source=ai`,
  `status=review`, `data.ai_check.verdict = tayyor`, hech kimga berilmagan) shu foydalanuvchiga beriladi va
  ekspertizada qoladi (`seen.ai_reserve`). Tartib: bank → shablon → zahira. Bitta zahira savoli — bitta kishiga
  (`FOR UPDATE SKIP LOCKED`). Dars testi, mavzu/kunlik/attestatsiya testlari, `_available` va `lessons_by_topic`
  (testable) zahirani hisobga oladi — savoli faqat AI da bo'lgan dars ham ochiladi. Rad etish — avvalgi oqim
  (`question_bank.reject` → `recalc.drop`, bildirishnoma). `data.ai_check` sahifaga chiqmaydi (`play_view` faqat kerakli
  maydonlar). Kunlik vazifa `ai_savollar` (05:00) — `ai_drafts.import_questions`.
- `catalog.lessons_by_topic`: katalog (kodli) mavzusida dars = bloki **yoki** savoli bor kichik mavzu (konspektsiz;
  qo'lda yaratilgan mavzularda avvalgi qoida — bloklilar, savollilar faqat hovuz). Avval mavzuda bitta dars
  bloklansa, qolgan savolli darslar yo'qolib, mavzu rejadan tushib qolardi (nusxa bazada «Sanoq sistemalari»).
- O'qituvchi rejimi: inline SVG nusxasida `<style>`, `class`, `style` saqlanadi (tashqi `url()`, `@import`,
  `expression()` olib tashlanadi), `my-svg` id har sxemada noyob — mindmap qora chiqmaydi. `sw.js` `rm-v24`.

## 2026-12-04: 13f yakuni — o'xshashlik va rasmli savollar
- AI savollarini yuklashda dars ichidagi arxivlanmagan savollar bilan solishtiriladi: matn + variantlar trigramlari,
  Jaccard ≥ 0.9 — olinmaydi (`ai_drafts.SIMILAR`; shablon variantlari — faqat sonlar farqli — o'tadi). Kengaytma va
  indeks kerak emas. Ekspert xabarida «o'xshashi borligi uchun olinmagani» soni.
- `services/figures.py`: `data.flow` (blok-sxema, matn qatorlari: boshlash, kiritish, amal, agar → ha/yo'q, sikl,
  chiqarish, tugash; HTML shakllar), `data.robot` ({w, h, start, prog}: yuqoriga/pastga/chapga/o'ngga,
  takrorla N [ … ]; `robot_run` — javob ham shu bilan), `data.graph` ({nodes, edges, directed}), `data.chart`
  (doiraviy). Serverda chiziladi (pleyer, natija, oflayn bir xil), hamma matn ekranlanadi. 8 shablon darslarga:
  4.2.2.04/05, 4.2.3.02, 4.1.2.03/04, 6.2.2.03 (`flow_count` kaliti endi qadamni ham o'z ichiga oladi).
- `by_relevance` bo'lim ichida avval turli darslar (aylana), keyin takror — 100 savollik testda darslar tushib qolmaydi.
- `sw.js` `rm-v25`. Ikkala bazaga `katalog-yuklash` (generatorlar biriktirildi; nusxa bazaga 8 yangi dars ham).

## 2026-12-04: 13e yakuni — yechimlar ekspertizasi va yechish usullari
- AI xizmati `review.py`, `sql/012` (`src_questions.expert_note`, `ai_usullar`): `GET /v1/yechimlar?holat=&dan=`
  (navbat `review_priority, id` bo'yicha; rasm xeshi `fixes[tur=rasm]` dan, yechimlar A/B/C/J), `POST /v1/yechimlar/<id>`
  ({holat: tasdiqlandi|rad, ekspert, kalit?, izoh?, usul?: {nom, matn}}; kalit tuzatilsa eskisi `fixes` ga
  {tur: kalit}), `GET /v1/usullar?darslar=`, `POST /v1/usullar/<id>/ochirish`, `GET /v1/rasm/<sha256>`.
- Usul — dars bo'yicha (`lesson_code`), matn tutor bloklari formatida; ekspert yechimni oddiy matnda tahrirlaydi
  (`review.blocks_text` ↔ `tutor.blocks`). AI tutor `/v1/javob`: savolga ≥ 3 umumiy so'z o'zagi bo'lgan 2 ta usul
  darslik parchalaridan oldin, «Ekspert tasdiqlagan yechish usullari» bilan (embedding yo'q).
- Sayt: ekspert menyusida «Yechimlar» (`expert.solutions`, huquq `review`): kutmoqda / tasdiqlangan / rad etilgan,
  savol rasmi proksi orqali (`/ekspert/yechimlar/rasm/<xesh>`), variantlarda kalit yashil, har model javobi kalitga
  mos/farq, A yechimi bloklari (`partials/ai_blocks.html`, `md_inline` filtri — ekranlangan, faqat **qalin** va
  `kod`). Darsda «Yechish usullari» (`solution_review.methods`, 5 daqiqa kesh, xizmat ishlamasa chiqmaydi;
  ekspertga «O'chirish»). `sw.js` `rm-v26`.
- Haqiqiy navbat: 483 savol (459 — «rasm kerak», 24 — model yechimi bilan). Sinov qarori (#182 — kalit A, to'g'risi
  D «romb») brauzerda tekshirilib, AI bazasida avvalgi holatiga qaytarildi — ekspert o'zi ko'radi.

## 2026-12-05: attestatsiya testida Y2 (moslashtirish)
- Spetsifikatsiya VI jadvali: 35 topshiriq = 30 Y1 (bitta javob) + 5 Y2 (moslashtirish, II, VI, IX, XI, XII da
  bittadan). `2025.json` bo'limlarida `moslashtirish`, `spec_catalog.match_quota()`.
- `test_builder._exam`: Y2 o'z bo'limidan (bo'limga ulushidan ko'p emas; exam_n boshqacha bo'lsa — nisbatda), qolgani
  Y1 `by_relevance(..., less=Y2 o'rinlari)`; moslashtirish savoli yo'q bo'lsa — o'rniga bitta javobli.
- Oynada Y2: chap ustun raqamlar, o'ng — harflar, 4 ta kombinatsiya variant (`attempts.exam_combos`, urinish uuid va
  o'rindan deterministik; o'ng ustun tartibi play_view bilan bir xil). Yuborilgan variant raqami moslik javobiga
  aylanadi (`_exam_values`), tiklashda qaytib raqamga (`saved_answers`). Baholash attestatsiyada to'liq yoki 0
  (`scoring.grade_in` — attempts.finish, exam_clock, recalc). `sw.js` `rm-v27`.

## 2026-12-05: diagnostika — foydalanuvchi qoidasi bo'yicha
- 1-bosqich: har mavzudan bitta oson savol (dars dolzarblik vazni bilan tanlanadi, `test_builder._diagnostic_parts`).
  Xato yoki «Bilmayman» — mavzu «o'zlashtirish kerak», keyingi bosqichda undan savol yo'q. 2-bosqich: to'g'ri javob
  berilgan mavzulardan o'rta, 3-bosqich: qiyin. Ko'p javobli va moslashtirish diagnostikada to'liq yoki 0
  (`scoring.grade_in`, WHOLE) — har qanday xato mavzuni to'xtatadi.
- Xulosa (`attempts.diagnostic_levels`): uchala bosqich to'g'ri (va uchala bosqichda savol bo'lgan) — mustahkam,
  "diagnostic" belgisi, rejadan chiqadi. Qolgan mavzularda to'g'ri javob berilgan savollar darslari
  `user_topic_progress.flags` ga «dars:<id>» (`progress.skipped`) — reja, dars sahifasi, joriy dars va lesson_pct
  ularni o'tilgan deb biladi; mavzu «O'rganilmoqda»; testlarda bu darslardan savol beriladi.
- Taklif sahifasi qoidalarni oldindan aytadi (mavzular soni, ko'pi bilan 3 × mavzu savol, ~2 daqiqa × mavzu).
  Natija sahifasida «Mavzular bo'yicha xulosa» (har mavzu darajasi, bosqichlar nuqtalari, chiqarilgan darslar soni) va
  savollar to'g'ri javoblari bilan (xato — qizil, to'g'ri — yashil). Rejada «diagnostikada o'tildi».
- Bosqichli test mexanikasi testlari (70/90, tavsiyalar) endi oraliq sinov bilan (`tests/test_test_flow.py`).

## 2026-12-05: 15 — sertifikat
- Berilishi: yakuniy diagnostika yakunlanganda (barcha mavzular o'zlashtirilgan), natija ≥ 70% (foydalanuvchi tanlovi).
  Testda ekspertizadagi savol bo'lsa — kutadi; navbatda tasdiqlash yoki rad etishdan keyin `certificates.retry`.
  Natija sahifasida: «Sertifikat berildi» / «ekspertiza tugagach» / «kamida 70% kerak».
- Ixcham saqlash (talablar 7-bo'lim): `certificates` (id int, user_id, attempt_id unikal, layout_id, issued_on, token
  bigint, score smallint, full_name, topic_scores bytea), `certificate_layouts` (mavzu nomlari). Migratsiya `a7d2c9e4f150`
  (ishchi va nusxa bazada; zaxira `zaxira/raqamli-sertifikatdan-oldin-2026-12-05.dump`).
- QR: `segno` (requirements.txt, foydalanuvchi ruxsati bilan), SVG `viewBox` bilan (`omitsize`) — CSS masshtablaydi.
  QR havolasi `/s/<raqam>?k=<kalit>`: kalit bilan to'liq ism, usiz — bosh harflar (raqamlarni terib ism yig'ilmasin).
- Sahifalar bazadan: «Sertifikatlarim» (ulashish — kalitli havola), `/app/sertifikat/<raqam>` (faqat egasiga), `/s/<raqam>`
  (3 yil, muddati o'tgan holat). Ishlab chiqishda namunaviy raqamlar (INF-2026-000123, INF-2023-000099) — `/ekranlar`.
  `sw.js` `rm-v28`.

## Keyingi qadamlar
1. Fondagi ishlar natijasini tekshirish: darslar, savollar (`muammoli` ulushi), konspektlar, chizmalar (`svg_xato`).
2. Katalog bo'shliqlari — bajarildi (yuqoridagi bo'lim). Yangi 8 dars qoralamasi `dars` navbatida (oddiy ishga
   tushirishda yoziladi); mazmuni o'zgargan darslarning eski qoralamalari — kerak bo'lsa `dars <kod> --qayta`.
   Katalog o'zgarsa: `dars-boglash --keng-qayta --belgilar`, keyin `flask katalog-yuklash`.
3. Ekspert paneli (13e) — tayyor. `dars_v1` misollarni `callout` ga yozadi (`example` darsda ko'rsatilmaydi — shunday
   qolishi mumkin).
4. Eski savollar yechimi (`yechish`) — tunda, qolgan ~4100 savol; natija ekspert «Yechimlar» sahifasiga tushadi.
5. Spetsifikatsiya 36/35 — hal qilindi (X bo'lim 3).
6. Commit — faqat foydalanuvchi aytganda.
7. 13f, 13g, 15 bajarildi. 14: dars ovozi tayyor (Azure kaliti kutilmoqda), savolni ovozda berish qolgan. Keyin 16–17.
8. 16-bosqichda nginx: `location /app/tutor/oqim/ { proxy_pass http://127.0.0.1:5100/v1/oqim/; proxy_buffering off; }`,
   AI xizmati gevent worker'lari bilan.

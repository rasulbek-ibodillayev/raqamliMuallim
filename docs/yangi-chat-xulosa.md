# raqamliMuallim — yangi chat uchun xulosa (2026-12-23)

PWA: informatika o'qituvchilarini attestatsiyaga tayyorlaydi (faqat informatika; pedagogika va metodika yo'q).
Stek: Flask 3, Jinja2, Alpine.js, PostgreSQL 16 + pgvector (Docker: `raqamlimuallim-db-1`), SQLAlchemy 2, Alembic.
Papka: `C:\Users\Saidus_work\Desktop\raqamliMuallim`, branch `backend`. Reja: `docs/backend-reja.md`,
qarorlar: `docs/talablar-va-yechimlar.md` (2a bo'lim — AI va RAG).

## Doimiy qoidalar
- Men funksiyani aytaman, sen bitta eng maqbul variantni taklif qilasan.
- Xotira (RAM, disk) sifatni yo'qotmasdan tejaladi.
- Commit va push faqat men aytganda. Commit xabari o'zbekcha.
- Bitta bazada bir vaqtda faqat bitta pytest (`raqamli_test`; oldin boshqa pytest yo'qligini tekshir). To'liq test — `scripts/testlar.py` (3 alohida baza).
- Tuzatishlar Desktop'dagi «tuzatish N.docx» fayllarida (matn va rasmlarni zipfile bilan ol).
- Brauzerda tekshirish faqat nusxa bazada (`CREATE DATABASE … TEMPLATE raqamli`), ishdan keyin nusxa o'chiriladi.
- Xavfli migratsiyadan oldin `pg_dump` bilan `zaxira/` ga zaxira.
- `zaxira/`, `scripts/sinov_malumot.py`, `ai_service/manbalar/` hech qachon commit qilinmaydi.
- Kalitlar (Telegram, SMTP, Google, AI) faqat `.env` da, chatda yozilmaydi.
- `.claude/launch.json` dagi vaqtinchalik o'zgarish commitdan oldin tiklanadi.
- Tarjimalar: `app/translations/ru_core.py`, `core_en.py`, keyin `.venv/Scripts/python scripts/translate.py --extract`.
- Token tejash: fayllarni skriptlar o'qiydi, Claude faqat qisqa hisobot va 3–5 namunani ko'radi.
- Kompyuter qayta yoqilsa — avval Docker Desktop (baza konteynerda).

## Hozirgi holat (2026-12-23) — avval shuni o‘qi
- **Commit va push qilingan**: `backend`, 13o gacha (`0acd0ca`, keyin `9cd3a89`). Undan keyingi, hali commit qilinmagan tuzatishlar (23.12):
  - Chiqish tugmasi bir bosishda ishlamasdi: `/chiqish` javobidagi `Clear-Site-Data` Service Worker’ni o‘chiradi, worker esa shu so‘rovni
    o‘zi uzatib, sahifa qotardi. Endi `sw.js` `/chiqish` ga aralashmaydi (test: `tests/test_offline.py`).
  - Dars sahifasida suzuvchi tugmalar «Testni boshlash»ni yopmaydi: kompyuterda karta tagida yonma-yon, telefonda pastroqda (`app.css`, `.study-fab-focus`).
  - Savol matniga yozilgan jadval haqiqiy jadval bo‘lib chiqadi (`services/text_tables.py`, jinja filtri `q_text`): `| a | b |`, rostlik jadvali
    (A=0 B=1 → X=1), `teachers(id, …): 1 …; 2 …`, kortejlar va «jadval … A–B: 4». Bazadagi matn o‘zgarmaydi; bankda 112 ta savol.
    Yangi ekranda savol matni chiqarilsa — `{{ q.text|q_text }}`, `<p>` emas `<div>` ichida.
  - `.q-layout` telefonda keng jadval yoki kod tufayli sahifadan chiqib ketmaydi.
- Muloqot o‘zbekcha. Savol yoki ruxsat kerak bo‘lsa — javob oxirida bitta aniq savol.
- **13o — dars materiali va test bog‘lanishi, mavzu testi, «Qayta o‘qish», bank**:
  - Har darsda 1-material — video (YouTube havolasi ekspertda biriktiriladi; yo‘q bo‘lsa «tayyorlanmoqda»). Har material qaysi tipga (A, B, C)
    tegishli ekani belgilanadi (`services/lesson_tips.py`; ekspert o‘zgartira oladi), oxirida shu tip savollariga javoblar chiqadi.
  - Dars testidan yiqilgach — faqat video va xato qilingan tiplar materiali (`lesson_flow.visible`).
  - Mavzu testi — har dars × tip × 3 daraja bittadan (`test_builder.by_level`), o‘tish 90% (`scoring.pass_min`). Past bo‘lsa faqat xato
    qilingan darslar qayta o‘zlashtiriladi va keyingi mavzu testi ham faqat shulardan.
  - «Qayta o‘qish» (`services/lesson_review.py`, `/app/oqim/<dars>/qayta`): o‘zlashtirilgan dars materiallari va testi, hech narsa saqlanmaydi —
    test holati imzolangan tokenda. Eski «Takrorlash» (natijani o‘chirardi) olib tashlandi.
  - Ekspertda yangi material turi tanlanadi: matn, rasm, chizma (blok-sxema, graf, diagramma, Scratch, Mermaid), jadval, formula, kod, kod muhiti, eslatma.
  - «Yechimini ko‘rish» dars testi natijasida ham (xato javobda): `services/solutions.py` — imzolangan `dars.<token>`; AI tutor bankdagi yechish
    qadamlarini (`data.steps`), «AI bilan batafsil» esa modelning qadam-baqadam yechimini ko‘rsatadi (qadamlar bo‘lmasa model darhol chaqiriladi).
  - Dizayn: hamma sahifa 1280 px (`--page-wide`), test va o‘qish oynasi 960 px; ≥1200 px ekranda reja, bosh sahifa va profil ikki ustunli
    (`.plan-grid`, `.home-grid`, `.split-cols`); dars qatoridagi tugmalar — `.btn-xs`. Rejadagi mavzu testi soni endi haqiqiy (`test_n`).
  - Bank: 650 ta yangi savol (`scripts/qoshimcha/t10–t17.txt` → `scripts/savol_qosh.py` → `app/content/oqim/*.json`), ishchi bazaga yuklandi.
    Endi har tipning har darajasida kamida 2 tadan tasdiqlangan savol bor.
  - 13o ning ikkinchi yarmi (dizayn, «Darsga o‘tish», «Natijalarim», kalkulyator, oflayn darslar olib tashlangani) — hujjat oxiridagi
    «13o davomi» bo‘limida.
- **Dizayn didi** (foydalanuvchi bir necha marta tuzattirgan): tugmalar ixcham (`btn-sm`, `btn-xs`; `btn-lg` emas), och AI gradienti (`--ai-grad`) shakllarsiz,
  AI muhiti sezilib tursin, chetlarda keng bo‘sh joy va telefonda kesilgan matn bo‘lmasin. Tekshiruv: 360–400 px va «ko‘z toliqishi» rejimi
  (`html[data-strain]`, sahifa sarg‘ayadi — bu xato emas).
- **Oxirgi to‘liq test** (23.12, jadval tuzatishidan keyin): 1658 tadan 1658 tasi o‘tdi.
- **Testlar**: `PYTHONIOENCODING=utf-8 .venv/Scripts/python scripts/testlar.py 3` (3 ta vaqtinchalik baza, fonda). Alohida fayllar — bitta pytest:
  `TEST_DATABASE_URL='postgresql+psycopg://raqamli:raqamli@127.0.0.1:5432/raqamli_test' .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider --disable-warnings <fayl>`
- **Fondagi to‘liq jarayon ketayotganda** kichik testni ham ishga tushirma, kodni ham tahrirlama — soxta xatolar chiqadi.
- **Baza**: ishchi `raqamli` (migratsiya `f1a6d3c8b502`), 304 dars; savollar: 6079 tasdiqlangan, 1503 ekspert tasdig‘ini kutmoqda, 303 arxivda.
  Savol yuklashdan oldingi zaxira — `zaxira/savol_oldin_1222_2149.dump`. Foydalanuvchi serverlari `run.py` (5000) va `ai_service` (5100) uniki — to‘xtatma.
- **Nusxa baza** (foydalanuvchi serveri ulangan bo‘lsa `TEMPLATE raqamli` ishlamaydi):
  `docker exec raqamlimuallim-db-1 sh -c "createdb -U raqamli raqamli_nusxa && pg_dump -U raqamli -Fc raqamli | pg_restore -U raqamli -d raqamli_nusxa --no-owner"`.
  Unga alohida portda server ochiladi (`.claude/launch.json` ga vaqtincha yozuv); oxirida server to‘xtatiladi, `launch.json` tiklanadi, `dropdb`.
- Python o‘zgarsa `run.py` qayta ishga tushishi, brauzerda Ctrl+F5 kerak bo‘lishi mumkin. CSS/JS o‘zgarsa `app/static/sw.js` dagi versiya oshiriladi (hozir `rm-v68`).

### Ochiq ishlar
1. Foydalanuvchi sinovidan keladigan tuzatishlar (rasm yoki «tuzatish N.docx»).
2. Ekspert ishi: 303 darsga YouTube havolasi biriktirish (hozir faqat 1.1.01 da bor); 1503 qoralamani ko‘rib chiqish.
3. Tekshirilmagan joy: video darsda YouTube videosi oxirigacha qo‘yib ko‘rilmagan (tugma video tugagach ochilishi kerak).
4. AI tutor 1000 foydalanuvchiga tayyor emas: bepul modellar ≈ 120 so‘rov/daqiqa. Kerak bo‘ladi: pullik model limiti, so‘rovlar navbati va baza
   ulanishlari hovuzi, ishchi server (hozir Flask’ning sinov serveri), yuklama sinovi. Foydalanuvchi hali qaror qilmagan.
5. Ma’lum, tuzatilmagan: ekspert va admin
   sahifalari telefonda matn kesilishiga qayta ko‘rilmagan.
6. Reja bo‘yicha keyingi bosqichlar — `docs/backend-reja.md` (16–17). Dars ovozi (TTS) va o‘qituvchi rejimi 20.12 olib tashlangan.

Quyidagi bo‘limlar — tarix, sana tartibida; eskisi yangisiga zid bo‘lsa, yangisi to‘g‘ri.

## Holat (2026-12-08, tarix)
- 1–12, 10b, 10c, 13a–13h, diagnostika, attestatsiyada Y2, 15 (sertifikat) — hammasi commit va push qilingan
  (`backend`, **77ad7d6**, 2026-12-08: dars oqimi, 40 mavzu / 294 dars). Ishchi papkada faqat `.claude/launch.json`
  o'zgargan (vaqtincha `raqamliMuallim-sinov` va `ai-xizmat`) — u commit qilinmaydi.
  Commitga kirmaydi: `.claude/launch.json`, `zaxira/`, `scripts/sinov_malumot.py`, `ai_service/manbalar/`.
- **Hozirgi bosqich:** foydalanuvchi o'zi ro'yxatdan o'tib saytni to'liq tekshiradi; topgan kamchiliklarini
  (ehtimol «tuzatish N.docx») tuzatish. Ishchi bazada sinov ma'lumotlari yo'q (08.12 o'chirildi, zaxira
  `zaxira/raqamli-sinov-malumot-ochirishdan-oldin-2026-12-08.dump`); namunaviy hisoblar (o'qituvchi Dilnoza — yangi
  foydalanuvchi holatida, ekspert, admin; parol `app/cli.py` DEMO_PASSWORD) saqlangan.
- Saytni ishga tushirish (foydalanuvchi o'zi): Docker Desktop → `docker compose up -d db` →
  `.venv\Scripts\python.exe run.py` → http://localhost:5000; AI xizmati ixtiyoriy: `.venv\Scripts\python.exe -m ai_service ishga`
  (5100). Claude'da: `preview_start raqamliMuallim`.
- Testlar: sayt 1412 ta (09.12 hammasi o‘tdi, ~9 daqiqa — fonda) (`.venv/Scripts/python -m pytest tests -q`), AI xizmati 192 ta
  (`.venv/Scripts/python -m pytest ai_service/tests -q`, ~75 s). Bir vaqtda faqat bitta pytest (fondagi to'liq
  jarayon ketayotganda kichik testni ham ishga tushirma, kodni ham tahrirlama — soxta xatolar chiqadi).
- Dars kontenti: `scripts/oqim_<kod>.py` (umumiy yordamchilar `scripts/oqim_yordam.py`) → `app/content/oqim/<kod>.json` →
  `.venv/Scripts/python scripts/oqim_tekshir.py <kod...>` (nusxa bazada butun oqimni o'ynaydi; 5000-port server to'xtatilgan
  bo'lsin) → `FLASK_RUN_FROM_CLI=true .venv/Scripts/flask oqim-yuklash <kod...>` (ishchi baza).
- Migratsiyalar: ishchi bazada `c3f7a2d9e815` (masala turi xili: hisob/bilim); `raqamli_ai` da `006`–`012`.
  Nusxa baza 08.12 o'chirilgan — kerak bo'lsa `CREATE DATABASE raqamli_sinov_tekshiruv TEMPLATE raqamli`.
  Zaxiralar `zaxira/` da (oxirgisi `raqamli-sinov-malumot-ochirishdan-oldin-2026-12-08.dump`; eski 1.1 kontenti
  `zaxira/oqim-1.1-eski-2026-12-06.json`).
- Sayt mavzulari = darslar katalogi: 12 bo'lim → 40 mavzu → 294 dars. Nusxa baza `raqamli_sinov_tekshiruv`
  (brauzer, 5001-port, `preview_start raqamliMuallim-sinov`); AI xizmati 5100-port (`preview_start ai-xizmat`).
- AI fondagi zanjiri (`dars` → `savollar` → `mavzu-konspekt` → `chizma`) 06.12 tugadi: savollar qayta tekshirildi —
  843 tayyor, 109 muammoli, 306 tekshirilmagan; 36 mavzu konspekti; 87 SVG, 1 xato (9.1.1). Qayta ishga tushirish:
  `python -m ai_service <buyruq>`, PYTHONIOENCODING=utf-8 (qolgan joydan davom etadi). Kompyuter uyqu rejimiga ketsa
  ish to'xtaydi.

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

## 2026-12-05 kech: dars_v2 — mukammallashtirilgan dars tuzilmasi («dars reja.docx»)
- Qaror: [talablar-va-yechimlar.md](talablar-va-yechimlar.md), 14-bo'lim. `prompts/dars_v2.md`, `lessons.py` (darsga bog'langan
  savollar va usullar kontekstda, `validate`/`to_blocks` v2), `materials._lesson_text` ikkala versiyani o'qiydi.
- Sayt: `quiz` bloki turlari (choice/fill/order/self/task) — `content_editor._quiz`, muharrir formasi, `partials/blocks.html`,
  `static/js/practice.js`, `teacher.js` (mashqda kutadi), CSS, i18n (ru/en), `sw.js` `rm-v31`.
- Sinov: 4 dars (1.2.1a.03, 4.2.2.04, 5.3.1b.05, 6.2.1.10) `dars_v2` bilan yozildi va nusxa bazaga qo'yildi (nusxa bazada
  ular mavzuda birinchi o'ringa qo'yilgan — `position = -1`). Foydalanuvchi sinovidan keyin — 294 darsni `dars` bilan
  qayta yozish (prompt versiyasi almashgani uchun oddiy `dars` hammasini qayta yozadi).

## 2026-12-06: dars oqimi masala turlari bo'yicha (13h, dars rejasi 06.12)
- Foydalanuvchi qoidasi (Desktop/«dars reja 06.12.docx»): har dars — masala turlari; har tur uchun 0) kirish savoli
  (attestatsiyaga o'xshash, imkon qadar ochiq; to'g'ri — tur o'tkazib yuboriladi, xato/«Bilmayman» — o'rgatiladi),
  1) qisqa nazariya, 2) yechish usuli (bir nechta bo'lsa tanlab ko'rish) va kirish savolining yechimi, 3) yarim
  yechilgan masala (xato — yechim ko'rsatilib yana 3), 4) shu turdagi to'liq masala (to'g'ri — keyingi tur, xato — 1).
  Turlar tugagach dars testi — har turdan bittadan, ≥ 70% keyingi dars, aks holda dars qaytadan (savollar
  takrorlanmaydi). Mavzu testi — har darsning har turidan bittadan; < 70% — faqat xato qilingan darslar qayta
  (`user_topic_progress.flags` «qayta:<id>», dars testi ≥ 70% bilan yopiladi).
- Kod: `services/lesson_flow.py` (holat `lesson_states`, savol tanlash — tur, ochiq afzal, yarim uchun `data.steps`,
  ko'rilgani berilmaydi, tugasa turning generatori), `/app/oqim/<dars>` (`user/lesson_flow.html`, JS'siz forma), dars
  sahifasida tur kartasi, `test_builder._by_type`, `progress` (reset va «qayta»). Turi yo'q darslar — avvalgidek.
- Kontent: `app/content/oqim/<mavzu>.json` (format — `services/flow_content.py`), `flask oqim-yuklash [mavzu]`
  (tekshiradi; qayta yuklash xavfsiz, o'zgargan savol yangi versiya). 1.1 yuklangan (ishchi va nusxa baza): 7 dars,
  13 tur, 65 savol (Claude yozgan, source=ai, approved). Ish tartibi: foydalanuvchi 1.1 ni to'liq tekshiradi →
  kamchiliklar tuzatiladi → keyingi mavzu.
- Migratsiya `b8e3f1a6c702` (zaxira `zaxira/raqamli-dars-oqimidan-oldin-2026-12-06.dump`). `sw.js` `rm-v29`.
- Keyingi tuzatishlar (06.12, foydalanuvchi fikrlari): matnli javobi 3 belgidan uzun savol — yopiq test
  (`typed_answer.MAX_LEN = 3`, oqim kontentida tekshiriladi); oqimda variantlar o'quvchi bo'yicha aralashtiriladi;
  test ochilganda «Testni boshlash» oynasi — bosish to'liq ekranni yoqadi (brauzer avtomatikka ruxsat bermaydi);
  tushuntirish sodda so'zlar va kundalik misollar bilan (promptlar ham); nazariyada O'qituvchi/O'quvchi rejimi,
  «Tushunarli, davom et»/«Tushunmadim» (oqim bloki «t<tur>-<n>»), har turda «Aqliy hujum» (quiz); umumiy oynalar
  `partials/teacher_ui.html`; kunlik test faqat o'zlashtirilgan darslardan (`test_builder.mastered_lessons`);
  natijada xato savoldan «Darsga o'tish» (`views/user.lesson_links`); reja havolalari oqimga.
- 1.1 yakunlandi: 18 tur, har turda ≥ 10 savol (jami ~180), katalog mazmuni to'liq + «Informatika STEM 5-7» (Desktop)
  2-mavzusidan uzatish va alifbo quvvati. Nusxa bazada o'quvchi sifatida boshidan oxirigacha o'tildi (skript bilan):
  7 dars, 18 tur, dars testlari, mavzu testi 18 savol, kunlik test, «Darsga o'tish». Foydalanuvchi sinab, xulosa beradi.
- 06.12 oxirida foydalanuvchi so'rovi bilan ishchi bazada (5000-port) namunaviy o'qituvchining 1.1 natijalari tozalandi
  (zaxira `zaxira/raqamli-1.1-tozalashdan-oldin-2026-12-06.dump`): 4 dars testi, 6 oqim holati, mavzu progressi,
  178 savolning «ko'rilgan» belgisi. Foydalanuvchi http://localhost:5000/app/dars/15 dan noldan sinaydi va xulosa beradi.
- Ish skriptlari (scratchpad, vaqtinchalik): `e2e_1_1.py` (nusxa bazada 1.1 ni o'quvchi sifatida to'liq o'tish,
  `FLASK_RUN_FROM_CLI=true`, login `session_transaction` bilan), `toldirish_1_1.py`, `sodda_1_1.py`.
  Kontentni nusxa bazaga yuklash: `DATABASE_URL=<…/raqamli_sinov_tekshiruv> flask oqim-yuklash 1.1`.
- Hali yo'q: ekspert panelida tur kontentini tahrirlash; savollar tugasa AI zahirasi tur bo'yicha (hozir generator,
  bo'lmasa ko'rilgan savol).

## 2026-12-06 kech: 1.1 attestatsiyaga yo'naltirib qayta qurildi
- Foydalanuvchi maqsadi: sayt — attestatsiya savollariga tayyorlanish; masalalarni qulay usulda ishlashni o'rgatish,
  ortiqcha ma'lumot bilan chalg'itmaslik. Tahlil: 1116 attestatsiya savolidan 1.1 ga 9 tasi (2024+: 261 dan 1),
  1.1.04–07 ga hech biri; eski 1.1 da 18 tur, ~180 savol edi. Qoidalar xotirada (lesson-content-style).
- Javob shakli: son yoki ≤ 3 belgili javob — ochiq, qolgani — yopiq. `flow_content.validate` faylda tekshiradi
  (`typed_answer.applies` bo'lsa — «ochiq savol bo'lsin»), `lesson_flow._snap` bankdagi/generator savolini oqimda ham
  ochiq beradi. Javobdagi harf endi o'quvchi ko'rgan (aralashtirilgan) tartibda.
- Tur xili `problem_types.kind` (migratsiya `c3f7a2d9e815`), faylda `"tur": "hisob" | "bilim"`. Bilim — qisqa oqim:
  kirish → eslatma (nazariya + «Testda qanday topiladi» + kirish savoli yechimi bitta sahifada) → mashq, jami 2 ta
  to'g'ri javob (`BILIM_OK`), xatoda yechim ko'rsatilib mashqda qoladi. Hisob — avvalgi to'liq oqim.
- Nazariya matni (text, callout) bir turda ≤ 900 belgi (`THEORY_CHARS`). Savol sig'i endi tur nomidan
  (`oqim:<dars>:<slug>:<n>`); fayldan chiqqan oqim savollari arxivlanadi; tur nomlari/soni o'zgarsa darsdagi oqim
  holatlari boshidan. Natija ekranida «Bu turni bilasiz» faqat kirish savoli to'g'ri bo'lsa.
- Yangi 1.1: 9 tur (7 bilim, 2 hisob), 65 savol, nazariya 200–420 belgi. 1.1.01 — ta'rifdan atamani topish
  (kalit so'z: fan/kompyuter → informatika, usul va vositalar → AT, boshqarish → kibernetika) va tarkib/olimlar;
  1.1.02 — turlari, xossalari; 1.1.03 — jarayonlar; 1.1.04 — kodlash; 1.1.05 — birliklar (hisob, zinapoya va 2 ning
  darajalari); 1.1.06 — N = 2ⁱ (hisob); 1.1.07 — axborotlashgan jamiyat. I = K·i va uzatish tezligi 1.2.2 ga
  o'tadi (1.2.2 yozilganda). Yechim qadamlarida variant o'rniga tayanilmaydi (variantlar aralashtiriladi).
- Ishchi bazaga yuklandi (178 eski savol arxivlandi); foydalanuvchining 1.1 oqim holatlari boshidan (dars testlari
  tarixi qoldi: 1.1.01 — 100%, 1.1.02 — 67%). Nusxa bazada brauzerda tekshirildi: kirish → eslatma → mashq 0/2 →
  to'g'ri javob; 1.1.05 da sonli javob ochiq maydon.

## 2026-12-08: 1.2.1a «Sanoq sistemalari» — dars oqimi
- Foydalanuvchi qarori: yangi qoidalar 1-bo'lim mavzulariga katalog tartibida (1.1 → 1.2.1a → 1.2.1b → 1.2.2 → 1.2.3),
  har mavzudan keyin foydalanuvchi tekshiradi.
- Kontent `scripts/oqim_1_2_1a.py` bilan yoziladi (javob va yechim qadamlari kod bilan hisoblanadi, qo'lda hisob xatosi
  yo'q; commit qilinadi) → `app/content/oqim/1.2.1a.json`. 11 tur (1 bilim, 10 hisob), 87 savol; 5 turda zaxira
  generator (bin_dec_open, dec_bin, bin_add, hex_bin, hex_dec_open, dec_hex). Ketma-ket bo'lish va guruhlash yechimida
  har bo'lish/raqam alohida qadam — yarim yechilgan masalada faqat boshi ko'rinadi.
- Attestatsiya tahlili (45 savol): 09 aralash ifoda 17, 07 o'n oltilik 13, 03–04 ikkilik 9, 05 sakkizlik 4. Ketma-ket
  yozish, baholar o'rtachasi, taqqoslash, kasr — 1.2.1b ga. Manba kaliti xato: 1001111₂·100₂ + 200₈ = 444 = 1BC₁₆
  (manbada 268₁₆).
- Ishchi bazaga yuklandi (zaxira `zaxira/raqamli-1.2.1a-oqimdan-oldin-2026-12-08.dump`); nusxa bazada brauzerda: kirish →
  nazariya → usul (ikki usul, kirish savoli yechimi) → yarim yechilgan masala. Foydalanuvchi sinaydi.

## 2026-12-08: dars attestatsiya savolidan boshlanadi
- Foydalanuvchi qoidasi: har dars haqiqiy attestatsiya savoliga asoslanadi va shu savol bilan boshlanadi. To'g'ri —
  dars o'tilgan («dars:<id>», `lesson_flow._skip_lesson`), «Keyingi darsga»; xato yoki «Bilmayman» — dars
  tushuntiriladi: turlar kirish savolisiz nazariyadan, savol o'z turining usul bosqichida yechimi bilan; reset (dars
  testi < 70%) qayta so'ramaydi.
- Kontent: dars ichida `attestatsiya` = {manba, tur, savol}; sig «oqim:<dars>:att», ptype NULL, data.att. Haqiqiy savol
  bo'lmasa — namunaviy to'plam, u ham bo'lmasa «Attestatsiyaga o'xshash savol» (1.1.03, 1.1.06, 1.1.07, 1.2.1a.06).
  1.1 qurilishi endi `scripts/oqim_1_1.py` da (1.2.1a — `scripts/oqim_1_2_1a.py`).
- Sarlavha «Attestatsiya savoli · dars boshida» + «Manba: …». Dars sahifasi va rejadagi «o'tilgan» yozuvi diagnostika
  va attestatsiya savoli uchun umumiy. Testlar 1408 (08.12 hammasi o'tdi).
- Ishchi bazada foydalanuvchining 1.1 natijalari uchinchi marta tozalandi (zaxira
  `zaxira/raqamli-1.1-uchinchi-tozalashdan-oldin-2026-12-08.dump`). Nusxa bazada brauzerda: to'g'ri javob → «Bu darsni
  bilasiz», keyingi dars; «Bilmayman» → 1-tur eslatmasi, savol 2-turda.

## 2026-12-08: «Aqliy hujum» oynada
- Dars oqimi nazariyasida (`data-practice-gate`) mashq oynada (sheet) chiqadi: mashqdan keyingi qism yashirin
  (`.practice-gated`), mashqning o'zi ham sahifada yashirin (`.practice-pending`); o'quvchi rejimida matn oxiridagi «Davom etish» bilan yoki o'qituvchi
  rejimida mashq qadami boshlanishi bilan (`teacher.js` → `rmPractice.open`) ochiladi; javobdan keyin natija oynada, «Davom etish»
  bilan oyna yopiladi, mashq joyiga qaytadi, keyingi qism ochilib unga aylantiriladi (o'qituvchi shundan keyin davom
  etadi). `practice.js`, `app.css`, `sw.js` `rm-v33`. Brauzerda ikkala rejimda tekshirildi. Oddiy dars sahifasida
  (lesson_topic) mashq avvalgidek.

## 2026-12-08: foydalanuvchi sinovidan tuzatishlar (dars ↔ test, kamida 3 savol, «Takrorlash»)
- Dars testi (oqim darsi) kamida 3 savol (`test_builder._by_type(at_least=LESSON_N)`): har turdan bittadan, qolgani
  attestatsiya savoli turidan, keyin boshqa turlardan. Har dars attestatsiya turiga 4 tadan shu tipdagi savol qo'shildi
  (1.1 — 93 savol, 1.2.1a — 123; 1.2.1a dagilari kod bilan hisoblanadi). Kartada «Dars testi · ≥ 3 savol».
- «Takrorlash» — POST `action=qayta` (`lesson_flow.restart`): shu dars testlari, xatolar, takrorlash jadvali,
  «dars:/qayta:» belgilari o'chadi, dars nazariyadan; ko'rilgan savollar qoladi — test savollari boshqa. Tasdiq:
  `form[data-confirm]` (core.js). `sw.js` `rm-v34`.
- Attestatsiya savoli bilan o'tilgan dars kartasi: «Dars boshidagi attestatsiya savoliga to'g'ri javob berdingiz —
  dars o'tilgan. Darsni o'qish uchun «Takrorlash»ni bosing» (avval «Barcha turlar o'zlashtirildi» chalg'itardi).
- Test natijasidan: yiqilsa «Darsni qayta o'zlashtirish» → shu darsning oqimi (nazariyadan), o'tsa «Keyingi dars» →
  keyingi dars oqimi (`views/test._lesson_url`). Nusxa bazada brauzerda tekshirildi. Testlar 1409.

## 2026-12-08: hamma darslarni 1.1 kabi yaratish (foydalanuvchi topshirig'i) va tekshiruv skripti
- Topshiriq: o'quv reja (40 mavzu, 294 dars) bo'yicha hamma darslar 1.1 qoidalari bilan, katalog tartibida; har mavzu
  tayyor bo'lgach `scripts/oqim_tekshir.py` bilan tekshiriladi va ishchi bazaga yuklanadi.
- `scripts/oqim_tekshir.py [mavzu ...] [--qoldir]`: Docker'dagi bazani tekshiradi/yoqadi, `raqamli` dan nusxa
  (`raqamli_sinov_tekshiruv`; ishchi sayt to'xtatilgan bo'lishi kerak), kontentni yuklaydi, tuzilma (attestatsiya savoli,
  tur ≥ 6 savol, takror matn) va ikki sinov o'quvchisi bilan har dars: A — attestatsiya savoliga to'g'ri → o'tilgan;
  B — «Bilmayman» → turlar nazariyadan, to'g'ri javoblar → dars testi ≥ 3 (oqimda ko'rilmagan) → 100% → «Takrorlash» →
  natija tozalangan, yangi test boshqa savollardan; mavzu testi. Hisobot, xato bo'lsa chiqish kodi 1.
- Skript topgan mahsulot xatosi tuzatildi: oxirgi turning oxirgi javobidan keyin natija ekrani ko'rsatilmay «turlar
  o'zlashtirildi»ga o'tib ketardi (`lesson_flow.screen`/`act`, shablon).
- Bilim turidagi «Testda qanday topiladi» va kirish savoli yechimi (`data-tm-tail`) o'qituvchi rejimida tushuntirish
  tugagach ochiladi (avval darhol ko'rinardi). `sw.js` `rm-v35`.
- Tayyor mavzular (hammasi skriptdan 0 xato bilan o'tgan, ishchi bazada): 1.1 (7 dars), 1.2.1a (9), 1.2.1b (8 dars,
  10 tur, 96+8 savol; `scripts/oqim_1_2_1b.py`). Manba kalit xatolari: 17967 (to'g'risi 3 va 4), 663 (to'g'risi FFC0),
  18106 (−7|5 = −3).
- 08.12 kechqurun qo'shildi (hammasi skriptdan 0 xato, ishchi bazada): 1.2.2 (10 dars), 1.2.3 (9), 2.1 (10), 2.2.1 (7),
  2.2.2 (7), 3.1.1 (9), 3.1.2 (6), 3.1.3 (5), 4.1.1 (5), 4.1.2 (6), 4.2.1 (7), 4.2.2 (7), 4.2.3 (7), 5.1 (6), 5.2 (8),
  5.3.1a (6), 5.3.1b (6), 5.3.1c (5), 5.3.1d (6), 5.3.2 (8), 6.1 (12), 6.2.1 (14), 6.2.2 (4), 6.3 (8), 7.1 (11; SQL — sqlite3),
  8.1 (6), 8.2 (5), 8.3 (5), 9.1.1 (7), 9.1.2 (7; IP — ipaddress), 9.2.1 (7), 9.2.2 (5). 5-bo'limda kod savollari `data.code` (Python — `PY`, natija
  Python'da bajarib olinadi; JavaScript — `JS`, Node.js bilan), Scratch — `data.scratch` (pleyerda bloklar chiziladi).
  6.2.1 Excel formulalari `scripts/oqim_6_2_1.py` dagi kichik hisoblagich (`xl`, rus nomlari, `shift` — $ havolalar) bilan. Umumiy yordamchilar —
  `scripts/oqim_yordam.py` (O, S, SQ, T, TB, Q, A, M, tur, bilim, yoz); har mavzu `scripts/oqim_<kod>.py`.
- Yangi qoida (tekshiruv skriptida ham): darsda jami ≥ 10 savol — oqim (~4) + dars testi (3) + «Takrorlash»dagi boshqa
  test (3) + mavzu testi (1); bitta turli darsda turga 10–11 savol. Oldingi 1.2.1b/1.2.2/1.2.3 shu qoidaga to'ldirildi.
- `oqim_tekshir.py` endi boshqa tekshiruv nusxa bazadan foydalanayotgan bo'lsa ishga tushmaydi (ikki tekshiruv bir-birining
  bazasini o'chirib yuborgan edi).
- Manba kalit xatolari (kontentda hisoblangan javob): 1.2.2 — 530 (70 bayt), 643 (5 s); 3.1.1 — 18735 (7), 19490
  (4 – noto'g'ri); 4.2.2 — 182 (romb); 5.2 — 17973 (Z shakl); 6.1 — 153 (Tab); 6.3 — 157 (Ctrl+F12). Ishlatilmagan buzuq savollar: 18294 (mask), 19466 (qarindoshlik), 18223/18245.
- Rasmli haqiqiy savollar (blok-sxema, graf, labirint, LOGO shakli) matnli ko'rinishda «Attestatsiyaga o'xshash savol»
  sifatida berildi.
- Zaxiralar: `zaxira/raqamli-1.2.2-oqimdan-oldin-2026-12-08.dump`, `zaxira/raqamli-2-bolim-oqimdan-oldin-2026-12-08.dump`.

## 2026-12-08 (kech): hamma mavzular yakunlandi, sinov ma'lumotlari o'chirildi
- Qo'shildi: 10.1 (10 dars) va 10.2 (8) — `scripts/oqim_10.py` (HTML formatlash teglar steki — html.parser, jadval
  kataklari va kengliklari, rim sonlari kod bilan); 11.1 (7), 11.2 (5), 12.0 (9) — `scripts/oqim_11_12.py` (Sezar,
  Atbash, Vigenere, RSA kod bilan). Manba kalit xatolari: 19192 (to'g'risi 121), 511 (to'g'risi 15 px).
- 40 mavzuning hammasi `oqim_tekshir.py` dan o'tdi; 294 dars ishchi bazada, har darsda ≥ 10 savol. Dars testi zaxirasi:
  yangi savol tugasa eng uzoq ko'rilmagan savol olinadi (`test_builder._by_type`, `seen.last_seen`), test
  `test_dars_testi_zaxira_tugasa_ham_tuziladi`.
- Darslar orasidagi hisob savollarida kalkulator avtomatik, testdagidek o'ngda (`lesson_flow._needs_calc`,
  `partials/calculator.html`, `static/js/calc.js`, `sw.js` rm-v36).
- Ishchi bazadagi sinov ma'lumotlari o'chirildi (zaxira `zaxira/raqamli-sinov-malumot-ochirishdan-oldin-2026-12-08.dump`):
  test urinishlari va javoblari, dars holatlari, progress, xatolar, ko'rilganlar, kunlik va savol statistikasi, cheklovlar;
  namunaviy o'qituvchi hisobining `start_mode` i tozalandi. Namunaviy hisoblar (o'qituvchi, ekspert, admin), kontent va
  audit jurnali saqlandi.

## 2026-12-09: «Tekshiruv.docx» bo'yicha to'liq tekshiruv (nusxa baza, skriptlar scratchpad'da)
- Bog'lanish: 4 rol bilan havolalar bo'ylab aylanish + 40 mavzu, 294 dars oqimi, 40 mavzu testi, ekspert muharriri —
  494 sahifa, 5xx yo'q, har biri < 1 s. 404/410 faqat /ekranlar dagi ataylab namunalar.
- Moslashuvchanlik (320/375/768/1280, o'qituvchi/ekspert/admin sahifalari): tuzatildi — dars sarlavhasi 320 px da 3 px
  chiqardi (`.focus-bar-inner` kichik ekranda), ekspert «Mavzular va darslar» telefonda 382 px (`.split` →
  `minmax(0, 1fr)`, mavzu tugmalari `wrap`). `sw.js` `rm-v37`.
- Ro'yxatdan o'tish (haqiqiy rejim, kanallar «ulangan»): telefon+Telegram kodi, email kodi, Google (soxta javob) — uchalasi
  /app/ ga; xato kod, zaif parol, band raqam rad etiladi; kirish +998…, «90 …», email bilan.
- **Bug tuzatildi:** dars testida generator yangi savol tuzgach, keyingi o'ringa bankdan yana o'sha savol tushardi (bitta
  testda ikki marta) → testni yakunlash `error_items` upsert'ida CardinalityViolation (500). `test_builder._by_type`:
  `have.update(made)`. Test `test_dars_testida_generator_savoli_ikki_marta_chiqmaydi`.
- **Bug tuzatildi (Azure):** `tts.corpus` faqat `content_blocks` ni o'qirdi, darslar esa oqimda (`problem_types`) — o'qituvchi
  rejimida server ovozi hech qachon yaratilmasdi (403 «text»). Endi tur nazariyasi, usullar, oqim savollari va eslatma
  sarlavhalari ham. 294 dars skript bilan: aytiladigan har so'z corpus'da. Jonli Azure (nusxa baza): 1 ibora, mp3 14 KB,
  keshdan qayta beriladi, begona matn rad. Ishchi bazada `tts_on` hali 0 — admin yoqadi. Azure F0: 0,5 mln belgi/oy,
  nazariya+usullar ≈ 300 ming belgi (JSON bilan) — bir marta yaratiladi. Test `test_server_ovozi_dars_oqimi_matnini_taniydi`.
- AI tutor (jonli): hamma zanjir bepul (`allow_paid: false`), qidiruv darslik bo'laklarini beradi, 3 savolga to'g'ri javob
  manbalar bilan, 5–11 s.
- Spetsifikatsiya: 42 barg qamralgan (12.1–12.5 → 12.0); kvotalar jami 35; P va E ataylab chiqarilgan. Saytda bo'lim
  tartibi spetsifikatsiyadan farq qiladi (II bo'lim 5-o'rinda — 03.12 «o'qish bosqichi tartibi» qarori).
- Xotira: baza 16 MB (savollar 2,7 MB); ovoz — fayl, bir marta, LRU chegarasi bilan.
- Kontent: 304 tur, nazariya median 591 belgi (≤ 900), har turda usul, har savolda yechim qadamlari.
- **Qolgan kamchiliklar (kontent):** (1) 248 darsda generator yo'q, ~12 savol — «Takrorlash» 2 marta takrorsiz, 3-siklda
  savol takrorlanadi; (2) attestatsiya testida Y2 (moslashtirish) 5 o'rniga 2 ta — moslashtirish savoli faqat 9.1.1 va
  1-bo'lim generatorlarida, II, VI, XI, XII da yo'q; (3) attestatsiya testi asosan oson savollar (17–23 / 35).
  → hammasi shu kuni tuzatildi (keyingi bo'lim).

## 2026-12-09: kamchiliklar tuzatildi
- **Bo'limlar spetsifikatsiya tartibida** (I → XII): `spec_catalog.sync` (avval o'qish bosqichi tartibida, II bo'lim 5-o'rinda).
  «Oldin» mavzulari hech qachon keyingi bo'limda emas — ziddiyat yo'q. Ishchi bazaga `flask katalog-yuklash` bilan.
- **Attestatsiya testi qiyinligi**: `test_builder.exam_mix` — Y1 qiyinligi dars boshidagi 294 haqiqiy attestatsiya savoli
  nisbatida (≈ 43/44/13%, 33 dan 14/15/4); o'rta va qiyin o'rinlar avval spetsifikatsiyada «Qo'llash» bo'limlariga
  (`_by_difficulty`), yetmasa — o'sha darsdan boshqa qiyinlikdagisi.
- **Y2 (moslashtirish)**: `scripts/y2_moslashtirish.py` → `app/content/y2.json` (II, VI, IX, XI, XII — 12 tadan, 60 ta; o'ng
  ustun urug' bilan aralashtiriladi) → `flask y2-yuklash` (sig «y2:<bo'lim>:<n>», qayta yuklash xavfsiz). Attestatsiya testi
  endi 30 Y1 + 5 Y2 (har Y2 bo'limidan bittadan).
- **Savol tugasa AI yangisini tuzadi (talab 2026-11-24, endi dars oqimi turlariga ulandi):** o'quvchida turda yangi savol
  ≤ 3 qolsa (`ai_drafts.want_type_questions`; zahira < 3 va ekspertni kutayotgan < 12 bo'lsa) fon vazifasi `ai_tur_savol`
  → AI xizmati `POST /v1/tur-savollari` (`materials.write_type_questions`, prompt `tur_savol_v1`: tur nomi, nazariyasi,
  5 namuna, mavjud savollar ro'yxati; faqat single 4 variant yoki ochiq ≤ 3 belgi; boshqa oila modeli kalitsiz tekshiradi)
  → saytda source=ai, status=review, ptype_id. Dars testida (`_by_type`) tartib: bank → generator → turning AI zahirasi
  («tayyor», hech kimga berilmagan, SKIP LOCKED) → eng uzoq ko'rilgani. Ekspert tasdiqlasa — bankka, rad etsa — natija qayta
  hisoblanadi va o'quvchiga xabar (mavjud `question_bank.reject`). Oqimda zahira ishlatilmaydi (berilgan savol faqat test
  urinishida qayd etiladi) — oqim tasdiqlangan bankdan. Jonli sinov: 2 tur, 4–10 s, tekshiruvchi bitta haqiqiy kalit
  xatosini ushladi.
- **Dars ovozlari oldindan (Azure):** admin «Sozlamalar → AI va ovoz → Dars ovozlarini oldindan yaratish» (`/admin/ovozlar`):
  sahifa har mavzu turlari nazariyasini oqim belgilashi bilan chizadi, `teacher.js` (`data-tm-collect`, `rmTmCollect`)
  pleyerdagidek bo'laklaydi — xesh mos bo'lishi uchun; matnlar `tts.queue_topic` → fon vazifasi `tts_pre` (mavzu × format:
  webm, mp3; yaratilgani o'tkaziladi, Azure band — 1 soatdan keyin davom). 40 mavzu, 2613 bo'lak, 158 777 belgi/format
  (ikkalasi ≈ 318 ming — Azure F0 oylik 500 ming ichida). 09.12 da ishchi bazada `tts_on = 1` (admin nomidan, jurnalda) va
  80 vazifa navbatga qo'yildi (5000-port worker'i yaratmoqda). Belgisiz bo'laklar («?», «==, <») — ovozsiz qoladi.

## 2026-12-09: «yangi_savollar» — kurs uy vazifalari bankka (716 savol)
- Manba: `ai_service/manbalar/yangi_savollar/` (25 dars taqdimoti + ~105 uy vazifasi PDF, matn qatlami bor; commit qilinmaydi).
  Uy vazifalaridan 1545 savol deterministik ajratildi (`scripts/ys/ys_yordam.manba`: qator boshidagi raqam — savol, «a) …» —
  variant). Bepul modellar 09.12 da limitda edi (qwen 5 tadan 2 tasida xato) — savollarni Claude bog‘ladi va yechdi.
- `scripts/ys/kNN.py` (kurs darsi bo‘yicha): K(i, dars, javob, …) — manba indeksi, katalog darsi, javob (variant raqami yoki ochiq
  qiymat). Hisoblanadigan hamma savol (hajm/tezlik, kombinatorika, Fano, Xemming, Vijener/Sezar, parollar, IP — `ipaddress`, maska
  prefikslari, ЕГЭ 15/19 — brute force, «mashina») kodda yechiladi va manba variantlari bilan solishtiriladi (mos kelmasa — olinmaydi).
  PDF da darajalar/indekslar yo‘qolgan (2¹⁸, 1101₂) — matnlar qayta yozildi. Rasmga tayanadigan, kesilgan, ikki ustunli aralash,
  noaniq va manbada xato (javobi variantlarda yo‘q) savollar olinmadi.
- `scripts/ys/yoz.py` → `app/content/qoshimcha.json` (716) → `flask qoshimcha-yuklash` (status approved, source import, dars
  turiga; darsda trigram ≥ 0,9 o‘xshashi bo‘lsa o‘tkaziladi; sig «ys:<fayl>:<n>»). Nusxa bazada: 673 savol 30 mavzuga (43 tasi
  o‘xshash). Yangi mavzu kerak bo‘lmadi (Movavi/Pencil2D/Audacity — 8.1.05/8.1.06). Test `test_qoshimcha_savollar_fayli_toza`.
- Ovoz: 5000-port sayt to‘xtagani uchun fon vazifalari bajarilmay qolgan edi (322 ovozda to‘xtagan) — `python worker.py --dev`
  alohida ishga tushirildi.

## 2026-12-09: yakuniy tekshiruv va tozalash
- To'liq tekshiruv (nusxa baza): 4 rol bo'yicha havolalar, 494 sahifa (40 mavzu, 294 dars, mavzu testlari, ekspert muharriri) —
  5xx yo'q; ro'yxatdan o'tish (telefon, email, Google) va kirish; o'quvchi yo'li (diagnostika 3 × 40, dars oqimi → dars testi
  100%); 320/375 px da 56 sahifa — gorizontal surish yo'q.
- Tuzatildi: attestatsiya testi ba'zan 34 savol (kerakli qiyinlik bankda yo'q, dars savoli faqat generator/zahiradan) —
  `_by_difficulty` oxirida istalgan qiyinlikda `pick_questions`; 12 ta sinov — hammasi 35 noyob. `/_namuna/*` (dev) oqim darslarini
  topadi. AI tutor: model LaTeX yozsa ($1 \cdot 2^4$) — `tutor.delatex` oddiy belgilarga (·, ⁴, ₁₀, ≤, ∧).
- AI tutor jonli (sayt yo'li `/app/tutor/savol` → oqim): 3 savolga to'g'ri javob, darslik va spetsifikatsiya manbalari, 4–6 s.
- Tozalash (foydalanuvchi so'rovi): `zaxira/` dagi barcha zaxiralar, `scripts/sinov_malumot.py`, nusxa baza o'chirildi; ishchi
  bazada faqat admin (id 3) va bitta ekspert (id 2) akkaunti qoldi (namunaviy o'qituvchi barcha ma'lumotlari bilan o'chirildi).
  Endi yuqoridagi zaxira fayl nomlari tarixiy — fayllar yo'q.

## 2026-12-09: kod muhiti, sxemalar, jadvallar va ikkinchi yechish usuli
- **Kod muhiti** (`sandbox` bloki): JavaScript, Python (Pyodide), SQL (sql.js), HTML/CSS. Kod sayt sahifasida emas —
  `iframe sandbox="allow-scripts"` (opaque origin) ichidagi ishlovchi sahifada (`/muhit/ishga`, `meta/sandbox_runner.html`,
  `static/js/sandbox-runner.js`) Web Worker'da bajariladi; 5 s dan oshsa Worker to'xtatiladi. Pyodide/sql.js
  cdn.jsdelivr.net dan faqat birinchi ishga tushirishda yuklanadi (CSP qo'shimchasi faqat shu sahifada: `g.csp_extra`).
  HTML natijasi `sandbox=""` iframe'da — skriptlar ishlamaydi (DOM darsida JS taqlid). Alohida sahifa: `/app/muhit`
  (menyu «Kod muhiti»). Ichki brauzer paneli sandbox iframe'ni bloklaydi (ERR_BLOCKED_BY_CLIENT) — oddiy brauzerda ishlaydi.
- `scripts/oqim_vizual.py` (takror ishga tushirish xavfsiz, `oqim_yordam.yoz` ham chaqiradi): 56 dars — kod muhiti
  (5.1, 5.3.1a–d, 5.3.2, 7.1 SQL, 10.1–10.2 HTML/CSS; namunalar savol kodini takrorlamaydi), 15 sxema (mmdc → SVG,
  `data.viz`), 10 jadval (rostlik jadvali, LOGO burchaklari, OSI, URL, rang modellari, Word/PowerPoint/Photoshop/Paint.NET
  tugmalari, SMM ko'rsatkichlari) — avval ko'rgazmasiz 17 mavzuning hammasi qamraldi. 161 «hisob» turining 136 tasiga
  ikkinchi yechish usuli (`q2`) — endi hammasida 2 usul; «bilim» turlarida «Testda qanday topiladi».
- Sxema `<img>` tabiiy kengligidan kattalashtirilmaydi (`svg_width` filtri) — tor vertikal sxema ulkan bo'lmaydi.
- Ovoz: «Dars ovozlari» qayta navbatga qo'yildi (2713 matn, jadval qatorlari va sxema izohlari bilan).
- Xotira: `raqamli_ai` VACUUM FULL — 164 → 112 MB; ishchi baza 19 MB; ovozlar ~105 MB (ombor chegarasi 200 MB, LRU).

## 2026-12-18: yangi attestatsiya savollari va ekspertda to'liq tahrir (takomillashtirish 1–4)
- Migratsiya `d2f8a4c61b97` (ishchi bazaga qo'llandi; zaxira `zaxira/raqamli-attestatsiya-yangilashdan-oldin-2026-12-18.dump`):
  `att_uploads`, `att_results`, savol manbai `att`, `problem_types.origin/locked/is_draft`.
- **Admin «Attestatsiya savollari»** (`/admin/attestatsiya`): fayl (PDF, DOCX, rasm), sessiya oyi va turi → AI xizmati
  (`POST /v1/manbalar`, `manbalar/attestatsiya_savollari/` + `sessiyalar.json`) → fon vazifasi `att_ishlash`:
  `POST /v1/manbalar/ishlash` (ajratish, darsga bog'lash, yechish — `ai_service/intake.py`) → `att_intake.import_new`
  (takror trigram ≥ 0.9 olinmaydi, kalit yo'q bo'lsa AI javobi, rasm saytga ko'chiriladi, masala turi o'xshashlik bilan
  taklif qilinadi; < 0.3 — «yangi tur nomzodi») → `refresh_relevance` (`GET /v1/dolzarblik` → `subtopics.relevance`).
- **Ekspert «Attestatsiya savollari»** (`/ekspert/attestatsiya`): javob, dars, tur, yechim qadamlari; navbatda avval kalit
  va AI farqli → kalitsiz → dars topilmagan → yangi tur nomzodi.
- **Ekspert «Masala turlari»** (`/ekspert/turlar`, `/ekspert/tur/<id>`): mavzu va dars nomlari (katalog qayta yuklansa ham
  qoladi — `title_edit` jurnali), turning barcha bloklari (matn, eslatma, jadval, kod muhiti, sxema — Mermaid saqlashda
  `/v1/chizma` bilan qayta chiziladi, aqliy hujum), tartibi, usullar, qoralama/ochiq. Fayl turi tahrirlansa `locked` —
  `flask oqim-yuklash` bosib ketmaydi; panelda yaratilgan tur (`origin=baza`) fayldan mustaqil. Turi yo'q attestatsiya
  savollaridan «AI bilan yangi tur qoralamasi» (`POST /v1/tur-qoralama`, so'ng `ai_tur_savol`), yangi dars `<mavzu>.E<n>`.
  Qoralama tur o'quvchiga ko'rinmaydi; ochish uchun ≥ 4 tasdiqlangan savol, «hisob»da ≥ 2 qadamli savol.
- Savol muharririda «Yechim qadamlari»; oqim savoli tahrirlansa `data.tahrir` — qayta yuklash bosib ketmaydi
  (`steps`, `att` ma'lumotlari tahrirda saqlanadi).
- **O'qituvchi «Attestatsiya natijam»** (`/app/attestatsiya-natija`) → admin «Attestatsiya tahlili»: yillar va bo'limlar,
  qamrov bo'shliqlari, dolzarb darslar, sayt natijasi bilan farq va Pearson r.
- Testlar: `tests/test_att_intake.py` (9), `ai_service/tests/test_intake.py` (4).
- Muhit: bu kompyuterda `localhost` avval IPv6 bilan 2 daqiqa kutadi — testlarda `TEST_DATABASE_URL` va
  `AI_TEST_DATABASE_URL` ni `127.0.0.1` bilan bering.

## 2026-12-18 (kech): «Ko'rsatmalar.docx» — attestatsiyaga urg'u, yangi dars qoidasi, ekspert tuzilmasi
- **Dars oqimi** (services/lesson_flow.py): har tur — shu turdagi savol; to'g'ri — keyingi tur; xato/«Bilmayman» —
  yechish usullari (bir nechta — tanlab ko'rish) + shu savol yechimi → shu turdagi YANGI savol, to'g'ri javobgacha.
  Nazariya ixtiyoriy: usul sahifasida «Mavzuni o'qituvchi bilan ko'rish» (o'qituvchi rejimi, ovoz). Yarim yechilgan
  bosqich va dars testi olib tashlandi: turlar tugasa dars o'zlashtirilgan («dars:<id>»), keyingi dars.
  Savol tugasa AI tuzadi, ekspertga yuboradi, rad etilsa o'quvchiga xabar (oldingi ai_tur_savol mexanizmi).
- **Mavzu testi**: har darsdan bitta savol (test_builder.one_per_lesson); < 70% — faqat xato darslar qayta
  («qayta:<id>») va keyingi mavzu testi faqat shu darslardan («mtq:<id>», progress.retest); ≥ 70% — belgilar olinadi.
- **Ekspert «Bo'limlar va darslar»** (/ekspert/turlar): bo'lim, mavzu, dars yaratish va nomini o'zgartirish (kodlar
  «E<n>» — katalog qayta yuklansa qoladi, spec_catalog.expert_code). **Dars sahifasi** (/ekspert/dars/<id>):
  attestatsiya savoli, har tur bo'yicha namunaviy savol (to'g'ri javob belgilangan, yechimi), yechish usullari va yangi
  usul qo'shish, shu turdagi barcha testlar — tasdiqlash, tahrirlash (dars sahifasiga qaytadi), o'chirish, turga ko'chirish.
- **110 ta namunaviy savol** (Demo 2026 kuz, Demo test, Ikkinchi darajali — faqat skrinshot, kalitsiz): qo'lda o'qilib
  yechilgan, kodlilari bajarib tekshirilgan (scripts/namuna_2026.py → app/content/namuna_2026.json, rasmlar
  app/static/img/namuna/). 109 tasi (1 takror) `flask namuna-yuklash` bilan darslarga TASDIQLANMAGAN holda, eng yaqin
  turga biriktirildi — foydalanuvchi har darsda tasdiqlaydi yoki o'chiradi. 2 savolda asl matn tuzatildi (izohda).

## 2026-12-19: ekspert tuzilmasi — o'chirish, tartib, ko'chirish
- `services/structure.py`, ekspert «Bo'limlar va darslar» (`/ekspert/tuzilma/ochirish|tartib|kochirish`): bo'lim — faqat
  mavzusiz, mavzu — faqat darssiz o'chadi; savolli dars o'chirilsa savollari (arxivdagilari ham), masala turlari
  (`origin=baza` bo'ladi) va test urinishlari tanlangan darsga ko'chadi. ↑/↓ tartib (konspekt «.K» doim oxirida); dars
  boshqa mavzuga («dars:» belgisi yangi mavzuga ko'chadi, «qayta:/mtq:» olinadi), mavzu boshqa bo'limga.
- Katalog qayta yuklansa ham saqlanadi — audit jurnali orqali: `struct_delete` (qayta yaratilmaydi; `oqim-yuklash`
  o'tkazib yuboradi; `y2/namuna/qoshimcha-yuklash` savollarni ko'chgan darsga yozadi — `structure.lesson_ids`),
  `order_edit` (ota ichidagi tartib), `parent_edit` (joyi).
- Testlar 1434 (hammasi o'tdi). Nusxa bazada brauzerda: 1.1.02 o'chirildi (57 savol, 2 tur → 1.1.03), ↓, 1.1.07 → 1.2.1a.

## Keyingi qadamlar (19.12 dagi ro‘yxat, tarix)
0. **Hozirgi holat (19.12):** oxirgi push — `4f52251` (attestatsiya savollarini kiritish, ekspertda to'liq tahrir).
   Undan keyingi ish («Ko'rsatmalar.docx»: yangi dars qoidasi, mavzu testi har darsdan 1 ta, ekspert tuzilmasi va dars
   sahifasi, 109 namunaviy savol) ishchi bazada, testlar o'tgan (sayt 1432, AI 198), lekin **commit qilinmagan** —
   foydalanuvchi aytganda commit/push (`.claude/launch.json` ni avval tiklash; `raqamli_sinov_tekshiruv` nusxa bazasini
   o'chirish). Foydalanuvchi saytni tekshirmoqda va 109 namunaviy savolni har darsda (ekspert «Bo'limlar va darslar» →
   «Darsni ochish») tasdiqlaydi yoki o'chiradi; ko'pi eng yaqin turga taxminan biriktirilgan — «Turga ko'chirish».
   Bu kompyuterda `localhost` IPv6 da 2 daqiqa kutadi: `.env` dagi baza manzillari `127.0.0.1` ga o'zgartirilgan,
   testlarda `TEST_DATABASE_URL`/`AI_TEST_DATABASE_URL` ni `127.0.0.1` bilan bering.
   Mavzu kontentini o'zgartirish: ekspert paneli (afzal) yoki `scripts/oqim_<kod>.py` → `flask oqim-yuklash <kod>`
   (ekspert tahrirlagan tur/savolni qayta yuklash bosib ketmaydi).
1. Fondagi ishlar natijasini ko'rib chiqish: 109 muammoli savol, 306 tekshirilmagan, chizma xatosi 9.1.1.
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

## 2026-12-20: ekspert paneli «19122026-1.docx» bo'yicha
- Menyu: Savollar banki, Mavzular, E'tirozlar, Profil. Yechimlar / Attestatsiya savollari / eski muharrir menyudan olindi (manzillar ishlaydi; bloklar muharriri `/ekspert/mavzular/bloklar`).
- Savollar banki: sarlavha tugmalari, filtrlar va jadval yo'q — «Ekspert nazorati» (avval «Tekshiruv navbati») va «Savol yaratish» kartalari.
- Ekspert nazorati: har qanday manbadagi `review` savollar (AI, attestatsiya, namunaviy/import), barcha turlar javobi bilan; rad — bazadan o'chadi (berilgan bo'lsa arxiv), tasdiq — bankka.
- Mavzular (`/ekspert/mavzular`, `/turlar` → 301): chapda bo'limlar, o'ngda mavzular (?mavzu= → darslar). Dars sahifasi: attestatsiya savoli, yechish usullari (att turi birinchi), «Darsning barcha savollari» (`/ekspert/dars/<id>/savollar`), «Darsga savol qo'shish» (`/ekspert/savol?dars=`).
- To'liq testlar: 1434 o'tdi + 1 kutilgan (yechimlar menyusi) tuzatildi; ekspert testlari 104 o'tdi.

## 2026-12-20: ikki xil dars, video, manbalar; o'qituvchi rejimi va TTS olib tashlandi
- Migratsiya `a4d9e7c2b815` (ishchi bazaga qo'llangan; zaxira `zaxira/raqamli_20261220_video_oldidan.dump`):
  `subtopics.video_url`; `b7e2c9d4a160` — qo'shimcha manbalar darsga (`lesson_resources`, zaxira `zaxira/raqamli_20261220_manba_darsga_oldidan.dump`). `audio_assets` jadvali hali turibdi.
- Dars turi `lesson_flow.kind_of`: YouTube havolasi bor — **video dars**, yo'q — **matnli dars**.
  - Matnli: material (bloklar + tur nazariyasi va usullari) → «O'qib tugatdim» → 10 savol (`TEXT_N`), ≥ 90% (`TEXT_PASS`) —
    keyingi dars; aks holda materialga qaytadi. Savollar takrorlanishi mumkin, variantlar joyi urinish bo'yicha aralashadi.
  - Video: video (+ matn) → tugagach (`lesson-video.js`, postMessage; 20 s zaxira) 3 savol (`TEST_N`); hammasi to'g'ri —
    keyingi dars, aks holda videoga qaytadi va **yangi** savollar (`seen`, takrorlanmaydi); 1-testda 1-savol — attestatsiya.
  - `LessonState.stage`: 0 test, 1 material. Mavzu sahifasi (`/app/dars/<tid>`) — darslar ro'yxati, qo'shimcha manbalar,
    AI tutor; 45 daqiqalik dam olish taklifi saqlangan. Oflayn paket tugmasi mavzu sahifasida endi yo'q (infratuzilma qoldi).
- Ekspert dars sahifasi: «Dars turi», «Video dars» (havola, ko'rish), «Dars matni» (blok: matn, rasm, sxema, jadval,
  formula, kod, eslatma; ↑↓, tahrir, o'chirish — `/ekspert/dars/<sid>/blok`, `/ekspert/blok/<bid>`), «Dars testi».
  Dars sahifasida «Qo'shimcha manbalar» (`/ekspert/dars/<sid>/manba`, `/ekspert/manba/<rid>`) va «Darsni tahrirlash» (nomi, ko'chirish, o'chirish); Mavzular — ochiladigan ro'yxat, dars qatorida faqat ↑↓ va «Darsni ochish». Testlarda yechim qadamlari, darsda va ekspertda yechish usullari ko'rsatilmaydi («Tur qo'shish» formasi va `/ekspert/tur/<id>/usul` olib tashlandi; ProblemType.methods bazada qoladi).
- Olib tashlandi: o'qituvchi rejimi (teacher.js, tm-script.js, teacher_ui), TTS/Azure (tts.py, admin «Ovozlar»),
  eski bloklar muharriri API va sahifasi, ekspert «Yechimlar» va «Attestatsiya savollari» sahifalari, dars tushuntirish/ovoz
  route'lari. CSP: `frame-src https://www.youtube-nocookie.com`. `sw.js` `rm-v43`.
- Testlar: `tests/test_video_lesson.py` (yangi), `test_lesson_flow.py` qayta yozildi; olib tashlangan funksiyalar testlari o'chirildi.

## 2026-12-20 (kech): nazariya dars matniga, dars matni kontenti

- **Turlar nazariyasi → «Dars matni»**: `content_editor.types_to_blocks` (`flask nazariya-bloklarga`, `oqim-yuklash` ham chaqiradi). Har blokda `data.tur`; takror ishga tushirish xavfsiz. Ishchi bazada: 294 dars, 304 tur, 425 blok. Kod muhiti (`sandbox`) ham dars bloki — migratsiya `c3f8a1e6d924` qo'llandi (zaxira `zaxira/raqamli_20261220_nazariya_va_tozalashdan_oldin.dump`).
- **Foydalanuvchi sinov ma'lumotlari tozalandi** (o'quvchi id 10: urinishlar, progress, lesson_states, xatolar, user_seen; question_stats, daily_stats, rate_limits; start_mode = NULL). Ekspert (2) va admin (3) tegilmadi.
- **Dars matni kontenti**: `scripts/dars_matn_<mavzu>.py` (yordamchilar `scripts/dars_matn_yordam.py`: T, C, TB, KOD, SB, MM; sxema SVG si mmdc bilan, kesh `scripts/.dars_matn_svg.json` — gitignore) → `app/content/dars_matn/<mavzu>.json` → `flask dars-matn-yuklash [mavzu…]` (`app/services/lesson_text.py`). Bloklar darsning boshiga, `data.manba = "dars_matn"`; aylantirilgan tur matn/eslatma bloklari yashiriladi (`is_active = False`), jadval/sxema/kod muhiti qoladi; ekspert tahrirlagan dars (version > 1) qayta yuklashda o'tkazib yuboriladi.
- Matn formati (`rich_text` filtri): bo'sh qator — xatboshi, `- ` ro'yxat, `1. ` raqamli ro'yxat, `**qalin**` (Python `**` amaliga tegmaydi). Kursiv yo'q.
- **Barcha 40 mavzu to'ldirildi**: 294 darsning hammasida dars matni bor (jami 1031 blok), ishchi bazaga yuklangan. Misollar attestatsiya javoblarini ochib qo'ymaydi (boshqa sonlar bilan).
- `KOD(..., natija=...)` Python va JS (Node) kodini ishga tushirib, chiqishni tekshiradi va «Natija» izohini qo'shadi; SQL natijalari sqlite3 da, IP hisoblari `ipaddress` da tekshirilgan. `TB` jadval kataklarida `**qalin**` ni rad etadi (Python `**` amali mumkin). Matnda HTML teglarini to'g'ridan-to'g'ri `<b>` deb yozing (rich_text o'zi ekranlaydi, `&lt;` ishlatmang).
- Testlar: `tests/test_lesson_text.py`.

## 2026-12-20 (kechqurun): telefon, natija, reja foizi, sahifalar

- **Telefonga moslashuv** (`app.css` oxiridagi «Telefon uchun moslashuv» bloki): ichma-ich flex formalar o‘raladi,
  uzun email/chip satri sindirilmaydi, kartadagi karta ichki chetlari kichik, savol/natijadagi kod telefonda o‘raladi,
  `.seg` filtr tugmalari kengayadi. 360 px da barcha o‘qituvchi, ekspert, admin va kirish sahifalari tekshirildi —
  gorizontal toshib chiqish yo‘q; 768 px va kompyuterda ham.
- **Dars testi natijasi** (`lesson_flow._review`, `lesson_flow.html`): uch bo‘lim — «Xato javoblar» (xato bo‘lsa ochiq),
  «To‘g‘ri javoblar», «Umumiy»; har savolda barcha variantlar, to‘g‘risi yashil, o‘quvchining xatosi qizil.
  Umumiy natija sahifasi (`partials/answer_review.html`) ham shu tartibda.
- **Dars testlari «Natijalarim» va «Xatolar analitikasi»da**: yangi urinish turi `oqim` (migratsiya `d4a8e2c71f03`,
  ishchi bazaga qo‘llangan, zaxira `zaxira/raqamli_20261220_oqim.dump`). Test tugashi bilan `lesson_flow._record`
  `TestAttempt(kind="oqim")` yozadi, xatolari `ErrorItem`ga, savol statistikasi yangilanadi; `lesson_states.data.rid`
  — urinish id. `kind = lesson` emas, chunki o‘tish chegarasi boshqa (matnli 90%, video 100%) — darsning o‘tilgani faqat
  `lesson_states`da. «Takrorlash» oqim urinishlarini o‘chirmaydi (natijalarda qoladi).
- **O‘quv reja**: «savolga to‘g‘ri javob — o‘tildi» o‘rniga o‘zlashtirish foizi (`lesson_flow.passed_pcts`: dars testi
  foizi, diagnostikada to‘g‘ri — 100%). Bosh sahifadagi «2 qadamda boshlang» dars oqimida test topshirilgach yo‘qoladi
  (`Plan.has_results` oqim urinishlari va o‘tilgan darslarni ham hisoblaydi).
- **«Mavzu natijasi» sahifasi olib tashlandi**: `/app/bilim/<id>` → 301 `/app/dars/<id>` (barcha havolalar
  `user.lesson_topic`ga; `catalog.topic_view` va `user/topic.html` o‘chirildi). Mavzu darslari sahifasi endi umumiy qobiqda
  (chap menyu, «O‘quv reja» belgilanadi): har o‘tilgan dars yonida foiz, oflayn yuklash kartasi, hamma dars o‘tilgach
  «Mavzu testini boshlash», o‘ng pastda «Eslatmalar» / «AI tutor».
- **Dars sahifasi** (`/app/oqim/<id>`): o‘ng pastdagi «Eslatmalar» va «AI tutor» tugmalari qaytarildi (test paytida yo‘q).
  45 daqiqalik dam olish taklifi ishlaydi (`?dam=1` bilan darhol ko‘rish mumkin).
- **Olib tashlandi**: «Kod muhiti» (`/app/muhit`) va «Attestatsiya natijam» (`/app/attestatsiya-natija`) bo‘limlari —
  ikkalasi bosh sahifaga 301. Darsdagi «Kod muhiti» bloki va `/muhit/ishga` ishlayveradi; ilgari yozilgan attestatsiya
  natijalari admin tahlilida qoladi.
- **«6 oy kirilmasa o‘chiriladi» eslatmasi** bosh sahifada faqat ro‘yxatdan o‘tish yoki kirishdan keyin bir marta
  (`auth._sign_in` → `session["notice_6m"]`); ro‘yxatdan o‘tish formasidagi ogohlantirish o‘z joyida.
- Tarjimalar: «Umumiy», «O‘zlashtirish» qo‘shildi, `translate.py --extract` bajarildi.
- Testlar: o‘zgargan qismlar bo‘yicha 460 + 45 + 66 ta o‘tdi; yangi testlar `test_lesson_flow.py` (natija bo‘limlari,
  oqim urinishi va xatolar, reja foizi), `test_catalog.py` (eski manzil → darslar), `test_sandbox.py`, `test_att_intake.py`,
  `test_inactive.py` (eslatma). **To‘liq pytest** oxirgi o‘zgarishlardan oldin boshlangan — yangi chatda qayta ishga
  tushiring (bitta jarayon, ~22 daqiqa).
- Holat: nusxa baza o‘chirilgan, `.claude/launch.json` tiklangan. Commit/push — foydalanuvchi aytganda.

## 2026-12-22: savollar banki testologik tekshiruvi va 10 ta yangi dars
Topshiriq: hamma savolni tekshirish, yetishmagan savollarni tuzish, tip va daraja, qisqa javobli yopiq savollarni ochiqqa
o‘tkazish, attestatsiyada tushgan, lekin darsi yo‘q mavzularga dars, oynalarni tekshirish.
- **Zaxira**: `zaxira/raqamli-20261222.dump`, `zaxira/raqamli-20261222-oxirgi.dump` (o‘zgarishlardan oldingi holat).
- **Bank**: `scripts/bank_tuzatish.py` (`--tekshir` — quruq sinov) ishchi bazaga bir marta qo‘llangan: 154 savolda kalit / matn /
  izoh tuzatildi, importda matni uzilgan 23 savol tiklandi (3.1.1.09), 410 savol ochiqqa o‘tdi, 1397 savolga tip biriktirildi,
  125 yaroqsiz qoralama arxivlandi. Qoralamalar (1483) hali ham ekspert tasdig‘ini kutadi.
- **Ochiq/yopiq qoidasi** (foydalanuvchi qarori): to‘g‘ri javob son yoki ≤ 3 belgi — ochiq; uzun matn — yopiq. Variantlar
  `data.variants`da saqlanadi: attestatsiya testi shu savolni variantli beradi (`typed_answer.to_open / closed / of_types`).
  Javobi variantlarga bog‘liq savollar («qaysi son shartlarga mos?») `data.typed = false` bilan yopiq qoladi.
- **Attestatsiya testida variantlar aralashadi** (`attempts.option_order`): ilgari to‘g‘ri javob deyarli doim A edi. Sahifaga
  `keys` beriladi, javob asl indeksda saqlanadi (`exam.html` `val()`).
- **336 savol** (`scripts/savol_qosh.py`) yetishmagan darajalarga; endi 586 tipning hammasida Oson, O‘rta, Qiyin bor.
- **10 yangi dars** (`scripts/yangi_darslar_1.py`, `_2.py`, yordamchi `yangi_darslar_yordam.py` — katalog, oqim va dars matni JSON
  ini birga yozadi, javoblarni kod bilan tekshiradi): 3.1.1.10, 4.2.1.08, 5.1.07, 5.2.09, 5.3.1d.07, 5.3.1d.08, 5.3.2.09, 10.2.09,
  10.2.10, 11.2.06. Jami **304 dars**. Yangi dars tartibi: JSON → `katalog-yuklash` → `oqim-yuklash` → `dars-matn-yuklash`.
- **Ekspert ogohlantirishi** (`question_bank.shortage`) endi tip × daraja bo‘yicha, tipi yo‘q darsda — dars × daraja: qizil — bo‘sh daraja, sariq — zaxirasi bitta.
  Hozir bo‘sh daraja yo‘q; 644 darajada bittadan savol, 291 tasiga navbatda qoralama bor.
- Eslatma: `oqim:` belgili savollar faqat JSON da tuzatiladi — bazadagi tahrir qayta yuklashda bosib ketiladi.
- Yopiq dars manzil orqali ham ochilmaydi (`views/user._lesson_states`): mavzu sahifasiga xabar bilan qaytaradi; o‘tilgan, boshlangan va testi tayyor bo‘lmagan darslar ochiq.
- Testlar (22.12): to‘liq pytest 1607 o‘tdi, 2 yiqildi (ogohlantirishda tipsiz darslar tushib qolgan edi — tuzatildi; dolzarblik testida
  namuna kichik edi — 4000 ga oshirildi). Tuzatishdan keyin tegishli fayllar: 540 o‘tdi. To‘liq jarayon qayta yuritilmagan.

## 2026-12-22 (kech): 13l — moslashtirish, dars sahifasi, ekspert materiallari, e’tiroz, «Natijalarim» (79efb1b)
- Moslashtirish: dars testida ham `rmMatch` (learner.js ga ko‘chirildi) — tanlangan javob boshqa ro‘yxatlardan olinadi, oxirgi juftlik
  o‘zi qo‘yiladi. Natija uch joyda bitta `partials/match_result.html`: xato bandda qizil «Sizning javobingiz», yashil «To‘g‘ri javob».
- Darsdan ortga va «Testdan chiqish» — kelingan ro‘yxatga (`session["lesson_back"]`: reja | mavzu, `views/user._lesson_back`).
- Dars sahifasi yangi ko‘rinishda (foydalanuvchi namunasi — tarix sayti): material kartalari (`lesson_flow.parts_of` — bloklar sarlavhasiga qarab
  bo‘linadi, matnlar o‘zgarmagan), har birida «O‘qib chiqdim» (`LessonState.data.read`, `mark_read`, `js/lesson-read.js`), o‘ngda «Dars jarayoni» va
  «Dars testi» (`test_info`, `diagnosed`). Hamma material o‘qilmaguncha test ochilmaydi (server ham tekshiradi); yiqilsa — qayta o‘qiladi.
  Video dars — birinchi material, tugmasi video tugagach ochiladi. Testlarda `tests/conftest.read_all`.
- Ekspert dars sahifasi: «Dars materiallari» — o‘quvchidagi kartalar bilan bir xil bo‘linadi (`content_editor.materials`). Material qo‘shish (sarlavha + matn),
  «Shu materialga qo‘shish» (jadval, rasm, kod …), materialni va blokni surish / o‘chirish (`/ekspert/material/<blok>`). Birinchi o‘zgarishda darsning
  hamma blokiga chegara yoziladi (`data.part`), shunday darsni `dars-matn-yuklash` bosib ketmaydi. Takror yoki mashq bloki belgi bilan ko‘rinadi.
- Dars testida savolning o‘zida «E’tiroz bildirish» (natijada ham qoladi); oyna — `objection_sheet` `obj_live` (javobni oshkor qilmaydi).
- `core.js`: formadan keyin #joy ga tushadi (o‘tish animatsiyasi silliq surilishni uzib qo‘yar edi).
- «Natijalarim»: uchta ko‘rsatkich (`attempts.totals`), tur bo‘yicha saralash (`oqim` va `lesson` — bitta «Dars testi») va jadval. «To‘g‘ri» — to‘liq
  to‘g‘ri javoblar (`attempts.full_marks`, arxivdagilar ham), «Ball» — qisman ballar bilan. Telefonda qatorlar karta, saralash — ro‘yxat.

## 2026-12-22 (tun): 13m — «Testlar» sahifasi va parallel testlar
- «Testlar» (foydalanuvchi namunasi): «Ixtiyoriy testlar» va «Majburiy testlar» — ikki alohida bo‘lim, har birida sarlavha, izoh, test turlari
  tugmalari va tanlangan turning kartasi (`user/tests.html` `type_tabs`, `test_card`; CSS `.tsec`, `.tseg`, `.tcard`). Majburiyda faqat rejada bor
  turlar; topshirilishi kerak bo‘lgani birinchi ochiladi. Kunlik test majburiyligicha qoldi.
- Ishlangan turda «Eng yaxshi: N%» va «Batafsil» (`attempts.best`); mavzu testi va oraliq sinovda yo‘q — har safar boshqa mavzulardan.
- «Natijalarim» sarlavhasi ustidagi «Mening» olib tashlandi.
- `scripts/testlar.py`: fayllarni 3 qismga bo‘lib, `raqamli_p<n>_test` bazalarida yuritadi va o‘chiradi; bajarilgan testlar sonini yig‘ilgani bilan
  solishtiradi; vaqtlar `instance/test_vaqtlari.json` da.

## 2026-12-22 (tun): ochiq savol javobi — butun son yoki ≤ 3 belgi (13n)
- Foydalanuvchi qoidasi: yoziladigan javob 3 belgidan oshmaydi, butun son bundan mustasno; kasr sonli javob — doim yopiq (variantli) savol.
- Bitta joyda: `typed_answer.problem / fits`; `content_import.check_question` orqali ekspert, Excel, AI qoralama va dars fayllariga amal qiladi. Ekspert
  «O‘quv testlarida javob yoziladi: Ha» desa ham kasr son yoki uzun matn variantli qoladi. AI xizmatida `materials.open_fits` va promptlar.
- 39 kasr javobli ochiq savol tuzatildi: 38 tasi yopiqqa o‘tdi, 6442 butun «4» bilan ochiq qoldi: 26 tasi JSON fayllarda ham, 13 tasi faqat bazada.
  Zaxira: `zaxira/raqamli-20261222-kasr_yopiq_oldidan.dump`.
- `qoshimcha-yuklash` ni ishchi bazada yurgizmang: fayl 22.12 dagi bank tuzatishlaridan eski, nusxa bazada 254 savolni qaytarib yozdi.
- Testlar: to‘liq (3 qismda) 1642 tadan 1641 tasi o‘tdi; yiqilgani yangi testning o‘zidagi xato edi, tuzatilgach shu fayl 40/40 o‘tdi. AI xizmati: 204/204.
  Kichik testlarda ham `TEST_DATABASE_URL` / `AI_TEST_DATABASE_URL` ni `127.0.0.1` bilan bering: `localhost` har ulanishda 5 soniya kutadi.

## 2026-12-22 (kech tun): 13o davomi — dizayn va oflayn darslar
- Bosh sahifa: «bugungi yo‘l» kartasi (`home.html` `.route*`): chapda navbatdagi dars va mavzu bekatlari, o‘ngda bugungi ishlar.
- O‘qituvchi bo‘limlari sarlavhasi — `_ui.html` `ai_head(title, lead, ico, asks, flat)`: AI halqali belgi, nuqtalar to‘ri, AI tutorga tayyor savol (`?q=`).
  Ikkalasining foni bitta `--ai-grad` (faqat gradient, shakllarsiz), chegarasi `.ai-card` niki kabi.
- «Natijalarim»: sarlavha, ko‘rsatkichlar va saralash aylantirganda qotadi (`.res-sticky`); telefonda sarlavha chiqib ketadi.
- «Keyingi sertifikat» bloki olib tashlandi. **Oflayn darslar butunlay olib tashlandi** (`services/offline.py`, `js/offline.js`, API); javoblar navbati
  qoldi. `ATTEMPT_STATUS` dagi `offline` faqat bazadagi CHECK uchun turibdi.
- Test sahifasi: 16 tadan ko‘p savolda kalkulyator raqamlar panelining o‘ng tomonida (`.q-layout.is-many`, ≥ 1120 px), oz bo‘lsa ostida.
- Dars oynasidagi asosiy tugmalar `btn-sm`: foydalanuvchi katta tugmalarni yoqtirmaydi.
- To‘liq test (22.12, commit oldidan): 1639 tadan 1638 tasi o‘tdi; yiqilgani `test_errors_page` dagi eski havola edi, tuzatilib `test_plan.py` qayta o‘tdi.
- AI tutor yuklamasi (koddan): `tutor` zanjiri 4 bepul model, jami ≈ 120 so‘rov/daqiqa; kuniga ≈ 1800 + Gemma 14 000 (oxirgi holati — ketma-ket
  xatolar). Foydalanuvchiga 20 ta/kun, 30 ta/soat. 1000 kishilik yuklama sinalmagan.
- «Darsga o‘tish» (natijalar, xatolar): `/app/oqim/<dars>/material` — darsning materiali, testi emas. O‘tilgan dars — «Qayta o‘qish»; testi boshlangan
  yoki yiqilgan dars — material faqat ko‘rish uchun, holat o‘zgarmaydi; o‘qilayotgan yoki yopiq dars — oqim qoidasi bo‘yicha.
- Test natijasi sahifalari va Xatolar analitikasidan «Xatolarimni tushuntir» tugmasi olib tashlandi (har savolda «Yechimini ko‘rish» bor).
- «Natijalarim»: tur tanlansa uch ko‘rsatkich va grafik shu turniki (`attempts.totals_by`).

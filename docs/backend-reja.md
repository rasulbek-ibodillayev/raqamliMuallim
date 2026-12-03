# Backend rejasi: kim nima qiladi

Holat: 2026-11-26, `backend` branchi.

Belgilar: ✅ tayyor, ⏳ navbatda. «Kutadi» ustunida shu bosqich sizning qaysi qadamingizga bog'liqligi ko'rsatilgan.

## A. Men bajaradigan qismlar (ketma-ket)

| № | Bosqich | Nima qilinadi | Kutadi |
|---|---|---|---|
| 1 | ✅ Baza | 26 jadval, Alembic migratsiyalari, alohida test bazasi | — |
| 2 | ✅ Kirish | Flask-Login, ro'yxatdan o'tish, parolni tiklash, profil, rollar | — |
| 3 | ✅ Testlar yadrosi | Ixcham `attempt_items`, test yig'ish servisi (`app/services/attempts.py`) | — |
| 4 | ✅ Kontentni yuklash | JSON formati ([kontent-formati.md](kontent-formati.md)), tekshiruv, `flask kontent-yuklash`, namunaviy kontent (`app/seed/namuna_kontent.json`) | — |
| 5 | ✅ O'qituvchi ekranlari bazadan (1-qism) | Mavzu sahifasi (kichik mavzular bo'yicha foizlar javoblardan), dars sahifasi `/app/dars/<id>` (bloklar bazadan), tezkor qidiruv, eslatmalar uchun mavzular ro'yxati, hududni saqlash (`app/services/catalog.py`) | — |
| 5b | ✅ O'qituvchi ekranlari (2-qism) | O'quv reja, bosh sahifa (tayyorlik, prognoz, keyingi qadam, bugungi reja, 3 qadamli yo'riqnoma), «Xatolar analitikasi», majburiy testlar jadvali, oraliq nazorat sahifasi (`app/services/plan.py`); attestatsiya sanasi `users.exam_date`dan | — |
| 6 | ✅ Test o'ynatgichi bazada | 11 tur test savollar bankidan (`app/services/test_builder.py`), pleyer, javoblarni saqlash (`/api/urinish`, oflayn qayta yuborish), bosqichlar, baholash (`app/services/scoring.py`), natija va tahlil, xatolar va mavzu holati (`app/services/progress.py`), e'tiroz yuborish/tahrirlash/o'chirish | — |
| 7 | ✅ Ekspert paneli (1-qism) | Savollar banki bazadan (filtrlar, sahifalash, «savollar yetarli emas»), muharrir: yaratish va tahrirlash (har tahrir yangi versiya, kichik mavzu tanlovi, jadval/chizma/rasm), arxivlash, AI navbati (tahrirlab tasdiqlash, rad etish), `audit_log`, rasm yuklash (PNG/JPEG/WebP, mazmunga qarab tekshiruv) | — |
| 7b | ✅ Ekspert paneli (2-qism) | «Mavzular va darslar» muharriri bazada (mavzu, dars, kichik mavzu, 9 tur blok, shablon tanlash; bir vaqtda tahrirlashdan himoya), e'tirozlarni ko'rib chiqish va natijalarni qayta hisoblash (faqat foydaga), rad etilgan AI savolini natijadan chiqarish, ixcham `notifications`, Excel eksport (import formatida, qayta yuklash takrorlamaydi), variant izohlari va kod maydoni, `expert_profiles` (huquqlar va mavzular; admin oynasi — 8-bosqichda) | — |
| 7c | ✅ Takrorlanmaslik va xotira | Ko'rilgan savollar bitmapi (`user_seen`), takroriy savol berilmaydi, shablon generator (37 ta shablon, kichik mavzuga `generators` orqali bog'lanadi), xato boshqa savol bilan tuzatiladi, `at` tozalanadi, 7 kundan eski urinishlar siqiladi (`flask eski-testlarni-siqish`; jadval bo'yicha ishga tushirish — 10-bosqichda) | — |
| 7d | ✅ Savol formatlari | Kod tili (13 ta til, serverda ranglash), HTML/CSS natijasi (skriptsiz oyna), Excel oynasi, Scratch bloklari, LOGO chizmasi, Word/Excel/PowerPoint/Paint tugmalari, variantlar kod/chizma/tugma ko'rinishida; muharrirda jonli ko'rinish; jami 68 ta shablon (`app/services/media.py`, `ui_icons.py`, `highlight.py`) | — |
| 8 | ✅ Admin paneli | Statistika va CSV hisobot, foydalanuvchilar (filtr, karta, bloklash, parol havolasi, o'chirish, CSV), attestatsiya sanasi va uni Excel'dan yuklash, ekspertlar va taklifnomalar (`expert_invites`, token bazada saqlanmaydi), huquq va mavzular, sozlamalar (`services/settings.py`), amallar jurnali, `daily_stats`, `question_stats`; `last_seen_at` kuniga bir marta yangilanadi | 5 |
| 9 | ✅ Himoya | Urinishlarni cheklash PostgreSQL'da (`rate_limits`, `services/limits.py`): kirish, kod so'rash va tekshirish, maxfiy so'z, joriy parol; so'rov hajmi (512 KB / 2 MB / 6 MB); parol almashsa boshqa qurilmalar chiqadi; serverda `SECRET_KEY` shart; xavfsizlik tekshiruvi va topilganlar tuzatildi ([talablar-va-yechimlar.md](talablar-va-yechimlar.md), 8-bo'lim) | — |
| 10 | ✅ Fon vazifalari | PostgreSQL `jobs` navbati (`SKIP LOCKED`, `NOTIFY`, ijara, qayta urinish), jadval, ikki yo'lak; worker veb-jarayon ichida (`RM_WORKER=1`, +2 MB) yoki alohida `worker.py`; tungi arxiv, tozalash, keraksiz rasmlar, savoli tugayotgan darslar; admin sahifasi `/admin/vazifalar`. Xat (11, 12), audio (14) va AI savol (13f) shu navbatga qo'shiladi ([talablar-va-yechimlar.md](talablar-va-yechimlar.md), 9-bo'lim) | — |
| 10b | ✅ Faol bo'lmagan akkauntlar | Tungi vazifa (`services/inactive.py`, 03:15): 169 kun kirmagan o'qituvchiga ogohlantirish (Telegram, bo'lmasa email), `users.warned_at` xat yuborilgach yoziladi; 14 kundan keyin va 183 kun to'lganda o'chirish (`delete_account`, sertifikatlar qoladi, jurnalda «6 oy kirilmagani uchun o'chirildi»). Ogohlantirish yuborilmagan, ekspert, admin va bloklangan akkauntlar o'chirilmaydi. Shaxsiy fayl yo'q (rasmlar faqat savollarda) | 10, 11, 12 |
| 10c | ✅ Oflayn paket | Mavzu darslari, rasmlari va dars testlari (kalitsiz) bir bosishda qurilmaga yuklanadi (`services/offline.py`, `static/js/offline.js`), oflayn topshirilgan test internet tiklanganda baholanadi; 30 MB, 10 ta mavzu, 30 kun; «Oflayn darslar» sahifasi; ommaviy `/oflayn`. Attestatsiya vaqti serverda (`services/exam_clock.py`): tugagach test yakunlanadi, javob berilganlari tekshiriladi | 7c |
| 11 | ✅ Telegram bot | Webhook Flask ichida (`/telegram/webhook`, maxfiy sarlavha) yoki ishlab chiqishda `flask telegram-tinglash`: `/start`, raqam ulashish (faqat o'z kontakti), 6 xonali kod (bazada faqat HMAC, `code_requests`), «Telegram'dagi raqam bilan davom etish», ekspert taklifnomasi, bildirishnomalar, `/stop`; yuborish fon navbati orqali (`services/telegram.py`). Haqiqiy bot bilan sinaldi | B3 |
| 12 | ✅ Email | SMTP (standart `smtplib`, paketsiz; hozir Resend), fon navbati orqali (`services/mail.py`): tasdiqlash kodi (ro'yxat, parolni tiklash, emailni almashtirish), ekspert taklifnomasi (taklif va yangilashda), Telegram ulanmagan o'qituvchiga bildirishnomalar; `flask email-sinov <manzil>` | B4 |
| 13a | ✅ AI xizmati: skelet | Alohida `ai_service/` (Flask, `raqamli_ai` bazasi, `sql/NNN_*.sql` migratsiyalar, faqat `127.0.0.1:5100`), `X-Api-Key`; `/v1/holat`, `/v1/chat`. Yengil `urllib` mijoz (`client.py`), provayderlar zanjiri (`router.py`, `providers.json`): profillar `quality`/`verify`/`fast`/`vision`, 429/5xx chetlatish (Retry-After, 60 s × 2ⁿ), 401/403 — provayder kalit izi bilan o'chadi, buzuq JSON — keyingi bo'g'in; navbat: daqiqalik/kunlik hisoblagich bazada (`provider_counters`), hammasi band — 20 s kutish, keyin 503 + Retry-After; foydalanuvchiga kunlik 20 (kesh hisobga kirmaydi); pullik model faqat `AI_ALLOW_PAID=1`; shaxsiy ma'lumot tozalanadi (`privacy.py`). `ai_cache`, `ai_usage`, `rag_*` asosiy bazadan ko'chdi (bo'sh edi; zaxira `raqamli-13a-dan-oldin-2026-11-29.dump`). Buyruqlar: `python -m ai_service [migratsiya|tekshir|tozalash|kalit]`. Testlar `ai_service/tests` (raqamli_test, `ai_test` sxemasi) | B5 |
| 13b | ✅ Manbalarni indekslash | Spetsifikatsiya va eski/demo savollar importi (mavzu, savol tipi, sessiya sanasi); PDF tekshiruvi, matn ajratish, o'zbekcha normallashtirish, bo'laklash, mavzuga bog'lash (embedding, LLM'siz); gibrid qidiruv: pgvector + `pg_trgm`. Embedding — Cloudflare bge-m3 (1024, `sql/004`). Natija: 103 fayl, 7936 bo'lak, 5040 savol (2719 kalitli) | 13a, B2 |
| 13c | ✅ Qamrov va eval | **(5) bajarildi 2026-12-02:** [rag-baseline.md](rag-baseline.md) (`python -m ai_service baseline [--faqat-kesh]`), groq-gpt-oss, 63 juft savol: manbasiz 77.8%, RAG bilan 76.2% (to'g'rilagan 1, buzgan 2) — darslik parchalari aniqlikni oshirmadi; 14 xatoning kamida 5 tasida kalitning o'zi xato (model to'g'ri), 2 tasi rasmsiz blok-sxema. Xulosa: RAG asosan izoh/manba ko'rsatish uchun, kalitni tekshirishda (13e) model foydali. **(3)–(4) bajarildi 2026-12-02:** qamrov hisoboti [qamrov-hisoboti.md](qamrov-hisoboti.md) (`mavzu --qamrov`, attestatsiya 2024+ ulushi bilan); `ai_service/generator.py` — 15 tur (sanoq ×3, hajm ×3, minimal bit, kodlar soni, Fano, fayl maskasi, rostlik jadvali, Python natijasi, Excel ko'chirish, IP/maska, qidiruv so'rovi), kalit mustaqil usul bilan testda qayta hisoblanadi; `python -m ai_service generator`. **(1)–(2) bajarildi 2026-12-02:** katalogda 16 ta kichik mavzu, kalit so'zlar, tashqi toifalar «P» (pedagogika) va «E» (Pascal/Delphi); bog'lash = kosinus − mavzu o'rtachasi + kalit bonusi (`ingest/topics.py`, `python -m ai_service mavzu [--qamrov]`); aniqlik barg/mavzu: attestatsiya namunasi 191 — 92%/93%, nazorat 50 — 82%/84% (`ai_service/baholash/mavzu_namuna.json`). Yo'l-yo'lakay: variantsiz 2604 savol bitta « » embedding'iga tushgan edi («MOOC» hubining sababi) — tuzatildi, qayta embedding qilindi. (1) Kichik mavzular: spetsifikatsiya mavzulari attestatsiyada uchragan va EGE bazaviy topshiriq turlari bo'yicha bo'linadi (masalan Fano kodi, tarmoq niqobi, formulani ko'chirish; ro'yxat — [oge-ege-manba-tahlili.md](oge-ege-manba-tahlili.md), 4-bo'lim). (2) Mavzuga bog'lash aniqligi: embedding + kalit so'zlar, qo'lda belgilangan namunada o'lchanadi (13b dan ko'chirildi). (3) Qamrov hisoboti: har kichik mavzu bo'yicha eski savollar, kalitli savollar va manba parchalari soni, attestatsiyadagi ulushi bilan. (4) Shablon generatori, 1-navbat (rasmsiz): sanoq sistemalari, mantiq, axborot hajmi, IP, Excel ko'chirish, Python/JS natijasi, Fano/maska/qidiruv; sonlar tasodifiy, kalitni dastur hisoblaydi, noto'g'ri variantlar odatiy xatolardan. OGE/EGE faqat tur namunasi, matn olinmaydi. (5) Baseline: RAG bilan va siz javob aniqligi | 13b |
| 13d | ✅ Javob va konspekt | **Bajarildi 2026-12-03** (`ai_service/tutor.py`, `sql/005`): `/v1/javob` (RAG faqat bilim manbalaridan, oxirgi 6 xabar, keshlanmaydi) va `/v1/tushuntirish` (prompt xizmatda, hamma uchun bir marta keshlanadi); `"oqim": true` — `ai_streams`ga yoziladi, 5 daqiqalik bir martalik imzoli token, brauzer `GET /v1/oqim/<token>` (SSE: delta, reset, bloklar, xato + darslik parchalari). Router oqimi: bo'g'in o'rtada uzilsa `reset` va keyingisi; Gemma `<thought>` qismi va Cloudflare son tokenlari tozalanadi; Groq «Request too large» — chetlatilmaydi. Model cheklangan Markdown yozadi → bloklar (p, h, list, code, table). Profil `tutor` (Flash-Lite → gpt-oss → Llama → Gemma: Gemma fikrlashi 40–60 s). Konspekt: `python -m ai_service konspekt [kod] [--qayta]` (tashqi bo'limlarsiz 40 barg, daqiqasiga 6, limit tugasa keyin davom), `GET /v1/konspekt/<kod>`. Saytda: AI tutor sahifasi oqim bilan (`/app/tutor/savol`, ishlab chiqishda `/app/tutor/oqim/` uzatgich, serverda nginx), «Tushunmadim» → `/v1/tushuntirish`. Qoldi: konspektni saytda ko'rsatish — ekspert tasdig'i bilan (13e) | 13b |
| 13e | ⏳ Yechimlar va usullar | **Davom etmoqda (2026-12-03):** eski savollarni yechish va hukm (`solver.py`, `yechish`); sayt mavzulari darslar katalogidan — 12 bo'lim, 40 bosh mavzu, 286 dars ([darslar-katalogi.md](darslar-katalogi.md), [oquv-ish-reja.md](oquv-ish-reja.md)); AI dars qoralamalari (`dars`), darslar bo'yicha savollar ikkinchi model tekshiruvi bilan (`savollar`), bosh mavzu konspekti (`mavzu-konspekt`), Mermaid → SVG (`chizma`), savollarni darsga bog'lash va qamrov ([darslar-qamrovi.md](darslar-qamrovi.md)). Ekspert paneli (2026-12-03): muharrirda AI qoralamasini darsga qo'yish, mavzu konspekti (`<mavzu>.K`), chizmani qayta SVG qilish, AI savollari navbatga (muammoli birinchi), nomlar Bo'lim → Mavzu → Dars (`services/ai_drafts.py`, `/v1/qoralama`, `/v1/savollar`, `/v1/chizma`). Qoldi: katalog bo'shliqlari, yechish usullari bazasi | 13c |
| 13f | ⏳ AI savol tuzish | Nazariy savollarni AI (usul + few-shot + manba), hisoblash savollarini 13c generatori (2-navbat: rasmli turlar — blok-sxema, Robot, Toshbaqa, diagramma, graf); validator → o'xshashlik → ikkinchi model → foydalanuvchiga beriladi va ekspertizaga tushadi | 13e |
| 13g | ⏳ Dolzarblik vazni | Savol tipi va sessiya sanasi bo'yicha vazn (asosiy saytda): diagnostika, reja (`plan.py`) va 35 savollik testda; parametrlar admin sozlamasida | 13b |
| 14 | ⏳ Ovoz | O'qib berish: Azure `uz-UZ`, Opus, xesh bo'yicha bir marta — **darsda bajarildi (2026-12-02, `services/tts.py`; Azure kaliti kutilmoqda)**; savolni ovozda berish (nutqni aniqlash, yozuv saqlanmaydi) | B6 |
| 15 | ⏳ Sertifikat | Bosma sahifa brauzerda PDF'ga saqlanadi (serverda PDF yo'q); `/s/<raqam>` bazadan tekshiradi; ixcham jadval (124 bayt), akkaunt o'chsa ham qoladi; ekspertizadagi savol bo'lsa kutadi | — |
| 16 | ⏳ Ishga tushirish fayllari | Gunicorn (gthread), Nginx, systemd, Postgres sozlamalari, kunlik zaxira nusxa (`pg_dump`), log va Telegram ogohlantirishlari, deploy skripti | B7, B8 |
| 17 | ⏳ Ishga tushirishdan oldin | `/ekranlar` va namunaviy akkauntlar o'chiriladi, CSP tekshiriladi, yuklama sinovi o'tkaziladi | 16 |

Talablar va tanlangan yechimlar: [talablar-va-yechimlar.md](talablar-va-yechimlar.md).

Har bir bosqich alohida commit bo'ladi va testlari bilan topshiriladi.

## B. Siz bajaradigan qismlar (ketma-ket)

Maxfiy kalitlarni (tokenlar, parollar, API kalitlar) chatga yozmang. Ular serverdagi `.env` fayliga yoziladi. Men faqat qaysi o'zgaruvchi kerakligini aytaman.

1. ✅ **Baholash qoidalari (2026-11-23 da tasdiqlangan).**
   - Ko'p javobli: (to'g'ri belgilangan − noto'g'ri belgilangan) ÷ jami to'g'ri; manfiy bo'lsa 0.
   - Moslashtirish: har bir to'g'ri juftlik uchun teng ulush.
   - Ochiq javob: `value` yoki `accept` ro'yxatidan biri; katta-kichik harf, ortiqcha bo'sh joy va tutuq belgisi yozilishi farqlanmaydi.
   - Chegaralar: < 70 — qayta o'zlashtirish, 70–89 — tavsiya bilan, ≥ 90 — o'tdi.
   - ~~Yangi savollar tugasa, eng eski ko'rilgan savol qaytadi.~~ 2026-11-24 da bekor qilindi: takroriy savol berilmaydi (7c, 13f).
   - Dars testi 3 savol, kamida bittasi ko'p javobli yoki moslashtirish (aks holda 70–89% chiqishi mumkin emas).
   - Bosqichli testda mavzu bo'yicha: < 70% — keyingi bosqichga o'tmaydi; 70–89% — o'tadi, 90% ga yetmagan darslarini qayta o'zlashtirish tavsiya etiladi; ≥ 90% — tavsiyasiz o'tadi. Berilmagan savollar 0 ball.
2. **Kontent.**
   - Har bir darsga kamida 3 ta savol, ulardan kamida bittasi ko'p javobli yoki moslashtirish.
   - Haqiqiy savollar bazasi va dars matnlari, [kontent-formati.md](kontent-formati.md) dagi JSON formatida.
   - RAG uchun darsliklar va me'yoriy hujjatlar. Ulardan foydalanish huquqi bo'lishi kerak.
3. ✅ **Telegram bot** (`@raqamliMuallimbot`, 2026-11-26). Token `.env` da (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_NAME`). Serverga
   chiqarilgach: `flask telegram-ulash https://<domen>`.
4. **Email** (Resend, 2026-11-29). SMTP ma'lumotlari `.env` da (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`).
   - Resend'da `raqamlimuallim.uz` domenini tasdiqlang: SPF, DKIM va DMARC yozuvlari, aks holda xatlar spamga tushadi yoki qaytadi.
   - Tekshirish: `flask email-sinov <manzil>`.
5. **AI kaliti.**
   - Provayderni tanlang (masalan, Gemini) va API kalit oling.
   - Qaror qabul qiling: bepul tarifmi yoki pullik? Bepul tarifda yuborilgan matnlar provayder tomonidan ishlatilishi mumkin.
   - Oylik xarajat chegarasini belgilang.
6. **Ovoz (TTS).** 2–3 xizmatning o'zbekcha ovozini tinglab, birini tanlang (masalan, Azure uz-UZ; Meta MMS notijorat litsenziyada). Kerak bo'lsa, kalit oling.
7. **Domen.** Domen sotib oling va A yozuvini serverga yo'naltiring.
8. **Server.**
   - O'zbekiston hududidagi VPS. Shaxsiy ma'lumotlar qonuni bo'yicha fuqarolar ma'lumotlari mamlakat ichida saqlanishi kerak.
   - Tavsiya: 2 vCPU, 4 GB RAM, 40 GB SSD, Ubuntu 24.04 LTS.
   - Kirish SSH kalit orqali bo'lsin.
9. **Huquqiy matnlar.** Maxfiylik siyosati va foydalanish shartlarini yurist ko'rib chiqsin.
10. **Haqiqiy qurilmalarda sinov.** Kamida bitta iPhone va bitta Android telefonda: PWA'ni o'rnatish, oflayn test, ovoz.
11. **Birinchi admin.** Ishga tushirishda haqiqiy admin akkaunti yaratiladi, namunaviylari o'chiriladi.
12. **Kod tekshiruvi.** Har bir bosqich pull request bo'lib keladi: ko'rib chiqib, `main` ga birlashtirasiz.
13. ✅ **AI savoli (2026-11-24):** darhol beriladi va ekspertizaga tushadi; tasdiqlansa — bazaga, rad etilsa — foydalanuvchiga xabar.
14. ✅ **Sertifikat (2026-11-24):** akkaunt o'chsa ham saqlanadi, ixcham ko'rinishda.
15. **Google orqali kirish** (kod tayyor): Google Cloud Console → OAuth client ID (Web application). Qaytish manzili:
   `https://<domen>/kirish/google/qaytish` (sinov uchun `http://localhost:5000/kirish/google/qaytish`). Qiymatlar `.env` ga:
   `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`. OAuth consent screen'da maxfiylik siyosati havolasi: `/maxfiylik`.

## Bog'liqliklar qisqacha

- B4 → A12 (email) bajarildi. SMTP sozlanmagan bo'lsa email kodi faqat ishlab chiqishda `123456`, serverda qabul qilinmaydi.
- B5 kerak: A13 (AI).
- B7 va B8 kerak: A16 (serverga chiqarish).

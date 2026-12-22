# Talablar va tanlangan yechimlar

Holat: 2026-11-24. Talablar — buyurtmachidan; yechimlar — taklif. ❓ savollarga
2026-11-24 da javob berildi (5, 7-bo'limlar va 2-bo'limdagi suhbat). O'lchovlar shu kuni vaqtinchalik PostgreSQL 16 bazasida olingan (500 foydalanuvchi × 2000 javob = 1 mln javob,
20 000 savol).

## Umumiy tamoyil

Arzon va aniq manba birinchi, AI — oxirida: **baza → shablon generator → kesh → bepul AI**. Har bir narsa bir marta
yaratiladi va xeshi bo'yicha qayta ishlatiladi.

## 1. Xotirani tejash

| Nima | Hozir | Taklif | Farqi |
|---|---|---|---|
| Ko'rilgan savollar ✅ | Avval: har juftlikka qator | Foydalanuvchiga bitta bitmap (`bytea`, bit = savol id) | 72 → 1,44 MB (50 baravar; kodda o'lchandi) |
| Javoblar ✅ | `{"v":…, "at":…}` | Test yakunlangach faqat `v` qoladi (`at` faqat sinxronlash paytida kerak) | 139 → 114 MB (−18%) |
| Eski urinishlar ✅ | Ustun bor, kod yo'q | 7 kundan eskisi `items_archive`ga siqiladi (avval 12 oy, zlib edi) | 20 savol ≈ 124 bayt; 1 mln javob 139 → ≈ 11 MB |
| RAG vektorlari | `vector(768)`, 4 bayt/o'lcham | `halfvec(768)`, 2 bayt/o'lcham | vektor hajmi 2 baravar kam |
| Navbat va cheklovlar ✅ | Reja: Redis + RQ | PostgreSQL `jobs` va `rate_limits`; worker veb-jarayon ichida | Redis yo'q; alohida worker ≈ 90 MB o'rniga +2 MB (o'lchandi) |
| Sertifikat PDF | Reja: WeasyPrint serverda | Brauzerning «PDF'ga chop etish»i (sahifa tayyor) | Server kutubxonalari va PDF fayllar yo'q |
| Tarjima | LibreTranslate ≈ 200 MB RAM, obraz 2,1 GB | Faqat ishlab chiqishda; serverga chiqarilmaydi | −200 MB RAM |

Bitmap faqat «takrorlanmasin» qoidasi uchun yetadi: savol endi hech qachon qaytarilmagani sababli `seen_on` sanasi kerak emas.

7c bajarildi (2026-11-24). Kodda o'lchandi (20 000 savol, 500 foydalanuvchi × 2000): bitta kichik mavzudan tanlash 4,7 ms,
butun bank bo'yicha hisob 17 ms, 35 savollik attestatsiya testini tuzish 58 ms, diagnostika 122 ms, shablondan 3 ta savol 8 ms.

### Saqlash texnologiyalari (2026-11-24, qaror)

Asosiy va yagona baza — **PostgreSQL**. Bir xil ma'lumot (1 mln javob = 50 000 test × 20 savol) har birida o'lchandi:

| Texnologiya | Disk | RAM | Qaror |
|---|---|---|---|
| PostgreSQL, oddiy qatorlar | 110 MB | — | Yakunlanmagan va oxirgi 7 kunlik testlar |
| PostgreSQL + o'z ikkilik arxivimiz | ≈ 6 MB | — | **Tanlandi**: 7 kundan keyin |
| DuckDB | 10 MB | +32 MB | Yo'q: kattaroq va har worker'da RAM; statistikaga PostgreSQL yetadi |
| SQLite | 20 MB | +2 MB | Yo'q: bir vaqtda bitta yozuvchi, vektor qidiruv yo'q |
| CSV | 28 MB | — | Faqat eksport/import |
| JSON | — | — | JSONB maydonlar va kontent fayli |
| TinyDB | 31 MB | butun fayl RAM'da | Yo'q: bir vaqtda yozishda buziladi |
| MessagePack | 20 savol 133 bayt (zlib bilan) | +0,7 MB | Yo'q: o'z formatimiz 124 bayt, kutubxonasiz, 0,015 ms/test |
| LMDB, RocksDB / LevelDB | — | — | Yo'q: kesh uchun ikkinchi baza (alohida zaxira, tranzaksiya yo'q); Windows va Python 3.15 da tayyor paketi ishlamadi, o'lchanmadi |

Kiritilgan o'zgarishlar va natija (20 000 savol, 500 foydalanuvchi, 1 mln javob, indekslar bilan):

| Jadval | Avval | Keyin | Nima qilindi |
|---|---|---|---|
| attempt_items + test_attempts | 123 MB | 25 MB | 7 kundan keyin ikkilik arxiv (20 savol ≈ 124 bayt), 2 ta ortiqcha indeks olindi |
| error_items | 23 MB | 5 MB | Tuzatilgan xato o'chadi, 3 indeks o'rniga 1 ta |
| audit_log | 13 MB | 3,3 MB | Savolning to'liq nusxalari o'rniga o'zgargan maydonlar nomi |
| question_versions | 9,8 MB | 1,9 MB | Joriy versiya matni takrorlanmaydi |
| **Jami** | **177 MB** | **44 MB** | 4 baravar kam |

Worker RAM: 106 → 91 MB (Alembic faqat `flask` buyruqlarida, numpy'siz `halfvec` turi). Sifat: hamma natija saqlanadi, sahifalar
bir xil; natija tahlili arxivdan 4,6 ms, jadvaldan 4,1 ms.

## 2. AI tutor: RAG va bepul AI

**Javob tartibi:** kesh (`ai_cache`) → RAG qidiruv → model → kesh. Bir xil savolga ikkinchi marta token sarflanmaydi.

**Qidiruv:** PostgreSQL matnli qidiruvi (`pg_trgm`) + `gemini-embedding-2`, 768 o'lcham, `halfvec`. Embedding xizmati ishlamasa,
matnli qidiruvning o'zi yetadi. `text-embedding-004` (modelda yozilgani) 2026-01-14 da o'chirilgan.

**Provayderlar zanjiri** (limit tugasa — keyingisi):

| # | Provayder | Bepul limit | Izoh |
|---|---|---|---|
| 1 | Gemini 3.5 Flash-Lite | Rasmiy sahifada raqam yo'q; mustaqil manbalar ≈ 500 so'rov/kun | O'zbekiston ro'yxatda bor. Aniq limit — AI Studio'da |
| 2 | Gemma 4 (Gemini API) | Mustaqil manbalar ≈ 14 400 so'rov/kun | Soddaroq savollar, savol tuzish |
| 3 | Groq (gpt-oss-120b, qwen) | Sahifada 1000 so'rov, 200 ming token/kun/model | Bepul tarif raqami ekani tasdiqlanmagan |
| 4 | Cloudflare Workers AI | 10 000 neyron/kun (rasmiy) | Kichik modellar |
| 5 | Modelsiz | Cheksiz | Darslikdan topilgan parchalar va havola |

**Qaror (2026-11-24): yagona OpenAI formati va provayderlar zanjiri (buyurtmachi taklifi), ikki tasdiqlangan tuzatish bilan:**

1. *Kutubxona:* `openai` paketi +45,8 MB RAM va 1,4–1,9 s yuklanish, `httpx` +15 MB, standart `urllib` +8,5 MB (o'lchandi, har bir
   worker uchun). Format bir xil bo'lgani uchun kichik o'z mijozimiz yetadi: `POST {base_url}/chat/completions`, bitta modul.
2. *Kalitlarni aylantirish:* bitta provayderda bir nechta kalit limitni oshirmaydi va shartlarga zid bo'lishi mumkin. Gemini — limit loyihaga,
   Groq — tashkilotga bog'langan; OpenRouter qo'shimcha kalit va akkaunt ta'sir qilmasligini yozgan va ko'p akkaunt ochishni taqiqlaydi;
   Google API shartlari limitni chetlab o'tishni taqiqlaydi. Shuning uchun har provayderga bitta rasmiy kalit, aylanish **provayder va
   modellar** orasida. Kalit almashtirish (eskisini bekor qilish) `.env` orqali.

| Provayder | `base_url` | Holati |
|---|---|---|
| Gemini / Gemma | `https://generativelanguage.googleapis.com/v1beta/openai` | Chat, oqim, JSON sxema, embedding; OpenAI qatlami «beta» |
| Groq | `https://api.groq.com/openai/v1` | Chat; `n=1`, `logprobs` yo'q |
| Mistral | `https://api.mistral.ai/v1` | So'rov shakli mos; bepul rejim matnni o'qitishga ishlatishi mumkin (o'chirib qo'yiladi); limiti tasdiqlanmagan |
| OpenRouter | `https://openrouter.ai/api/v1` | `:free` modellar: 20/daq, 50/kun (10 kredit olinsa 1000/kun). Faqat `:free` modellar: pullikka tushsa pul yechiladi |
| Cloudflare | `https://api.cloudflare.com/client/v4/accounts/<id>/ai/v1` | Chat, embedding; 10 000 neyron/kun |
| Cerebras | `https://api.cerebras.ai/v1` | Ro'yxatga kirmaydi: doimiy bepul tarif yo'q (karta bilan $5, 30 kun) |

Zanjir qoidasi: 429/5xx/timeout — provayder `Retry-After`gacha (bo'lmasa 60 s, ikki baravar oshib) chetlatiladi va keyingisiga o'tiladi;
401/403 — o'chiriladi va adminga xabar; 400 — qayta yuborilmaydi. Holat (chetlatish, kunlik hisob) PostgreSQL'da, worker'lar uchun umumiy.
Ro'yxat `settings`da: yangi provayder kodsiz qo'shiladi. Javob JSON sxema bo'yicha tekshiriladi, mos kelmasa keyingi provayder.

**Maxfiylik.** Bepul Gemini shartlari: yuborilgan matn mahsulotni yaxshilashga ishlatiladi va odam o'qishi mumkin, shaxsiy
ma'lumot yuborish mumkin emas, foydalanuvchi 18 yoshdan katta bo'lishi kerak. Shuning uchun modelga faqat savol, mavzu va
darslik parchasi ketadi; ism, telefon, email va raqamlar avtomatik olib tashlanadi. Chegaradan tashqariga uzatish bo'yicha
2026-yilgi qonun o'zgarishlarini yurist tekshirishi kerak.

**O'qitish shakllari.** Model HTML emas, dars bloklari bilan bir xil JSON bloklar qaytaradi (matn, kod, jadval, sxema); server
tekshirib, tayyor shablonlarda chizadi.

| Shakl | Yechim | Xotira |
|---|---|---|
| Matn | Oqim (SSE) | — |
| Jadval | JSON → HTML jadval | ≈ 0,2 KB |
| Grafika, sxema | JSON tavsif → brauzerda SVG (o'zimizning kichik chizuvchi; Mermaid kutubxonasi og'ir) | ≈ 0,3 KB |
| Rasm | Kutubxonadan tanlanadi (RAG manbasi yoki ekspert yuklagan); AI rasm yaratmaydi | WebP ≤ 40 KB, xesh bo'yicha bitta nusxa |
| Ovoz (o'qib berish) | Azure `uz-UZ` Madina / Sardor, oyiga 0,5 mln belgi bepul; Opus 24 kbit/s, xesh bo'yicha bir marta | ≈ 180 KB/daqiqa |
| Ovoz (savol berish) | Groq Whisper yoki Azure `uz-UZ` nutqni aniqlash; yozuv saqlanmaydi | 0 |

Meta MMS o'zbekcha ovozi CC-BY-NC litsenziyada, tijoratda ishlatib bo'lmaydi. Ovoz sifati o'zbek tilida hali tinglab ko'rilmagan.

**Suhbat (qaror 2026-11-24, bajarildi).** Faqat qurilmadagi `localStorage`da; serverga yozilmaydi. Birinchi xabardan 24 soat o'tganda
yoki o'quv rejadagi mavzu almashganda o'zi o'chadi (sahifa ochiq turgan bo'lsa ham). Eski mavzu darsini ochib ko'rish suhbatni
o'chirmaydi. `ai_cache`ga erkin suhbat emas, faqat umumiy so'rovlar (dars izohi, savol tahlili) tushadi.

**Limitlar:** foydalanuvchiga kuniga 20 ta tutor savoli (sozlamada); kesh javoblari hisobga kirmaydi.

**«Yechimini ko'rish» (Tuzatish 24.11.2).** Natijadagi xato savoldan AI tutorga o'tiladi. Yechim tartibi: baza izohi va variant
izohlari (`answer.notes`) → shablon savolda hisob-kitob → (13-bosqich) AI. Hozir AI ulanmagan: izohi yo'q savolda to'g'ri javob va
«izoh hali yozilmagan» chiqadi. AI ulanganda yechim savolga bog'lanadi (`ai_cache`, savol id + versiya): bitta savol uchun model bir
marta chaqiriladi va hammaga ko'rsatiladi. Hisoblash savolida — yechish usuli qadam-baqadam, nazariy savolda — har bir javob izohi va
to'g'ri javobning isboti. Bazadagi kalitga zid yechim ko'rsatilmaydi. Yechim faqat yakunlangan o'z testida ochiladi.

**Google orqali ro'yxatdan o'tish.** OAuth 2.0 + PKCE, qo'shimcha kutubxonasiz (`urllib`). Parol va maxfiy so'z so'ralmaydi: ism, hudud,
rozilik. Akkaunt `users.google_sub` ga bog'lanadi (Google'da email o'zgarsa ham). Shu emailli akkaunt avvaldan bo'lsa, bir marta parol
bilan kirgandan keyin bog'lanadi: aks holda birovning emailini oldindan ro'yxatdan o'tkazgan odam uning akkauntiga kirib qolishi mumkin.

## 2a. AI xizmati — alohida tizim (qaror 2026-11-29)

**Talab:** AI va RAG alohida tizim bo'ladi va asosiy sayt bilan API orqali bog'lanadi. Vazifalari: o'quv rejaga yordam, barcha
turdagi savollarni tuzish, foydalanuvchi savoliga javob, mavzuni tushuntirish. Doira: faqat informatika fani (pedagogika va
metodika savollari yo'q). Talablar manbasi: buyurtmachining «RAG promptlar.docx» hujjati; undan g'oyalar olinadi, stek emas.

**Yechim:**

- **Joylashuv:** shu repodagi `ai_service/` papkasi; alohida jarayon, `requirements.txt` va `raqamli_ai` bazasi (shu PostgreSQL
  serverida). Asosiy sayt bilan umumiy kod yo'q, faqat API (`/v1`, `X-Api-Key`). Xizmat faqat `127.0.0.1` da tinglaydi.
- **Stek:** Flask, standart `urllib` (OpenAI formatidagi yengil mijoz), psycopg, pgvector. ChromaDB, SQLite, FastAPI va og'ir
  paketlar olinmaydi: ikkinchi vektor baza va ikkinchi progress bazasi RAM'ni oshiradi va ma'lumotni takrorlaydi.
- **Router:** «FreeRouter Hub» tayyor emas. Provayderlar zanjiri (2-bo'lim) xizmat ichida quriladi; vazifa profillari: `quality`
  (yechish, savol tuzish), `verify` (mustaqil tekshiruv, boshqa model oilasi), `fast` (chat), `vision` (rasmli savollarni import).
  Router keyin tayyor bo'lsa, u zanjirdagi bitta provayder sifatida ulanadi. Embedding bitta qat'iy model (`gemini-embedding-2`),
  zaxiraga almashtirilmaydi (indeks buziladi); ishlamasa qidiruv faqat `pg_trgm` bilan.
- **Jadvallar:** `rag_sources`, `rag_chunks`, `ai_cache`, `ai_usage` asosiy bazadan `raqamli_ai`ga ko'chadi (migratsiyadan oldin
  `pg_dump`). Progress, foydalanuvchilar, savollar banki va ekspertiza asosiy saytda qoladi.
- **Shaxsiy ma'lumot** AI xizmatiga bormaydi: foydalanuvchi faqat anonim xesh bilan (limit uchun).
- **Javob oqimi:** sayt 5 daqiqalik imzoli token beradi, brauzer SSE oqimini nginx orqali to'g'ridan-to'g'ri xizmatdan oladi
  (uzun oqim sayt oqimlarini band qilmaydi). **Bajarildi (13d):** token xizmatda chiqariladi — sayt `POST /v1/javob`
  ("oqim": true) bilan so'rovni `ai_streams`ga qo'yadi (matn URL va nginx logiga tushmaydi), token = so'rov id + HMAC,
  5 daqiqa, bir marta. Brauzer `/app/tutor/oqim/<token>` ni ochadi: serverda nginx uni xizmatning `/v1/oqim/` iga
  beradi, ishlab chiqishda sayt o'zi uzatadi. Model cheklangan Markdown yozadi, xizmat uni dars bloklari kabi JSON
  bloklarga aylantiradi (p, h, list, code, table) — HTML modeldan kelmaydi.
- **AI ishlamasa** sayt ishlayveradi: reja algoritmdan, savollar bank va shablondan, tutor «AI vaqtincha ishlamayapti» deydi.

**Yuklama (savol 2026-11-29: 2000 foydalanuvchi bir vaqtda).** Bepul limitlar (daqiqasiga o'nlab, kuniga yuzlab so'rov) bunday
cho'qqini o'zi ko'tarmaydi, shuning uchun AI'ga boradigan so'rovlar kamaytiriladi va tartiblanadi:

1. *Oldindan tayyorlash* (13d, 13e): bank savollarining yechimi va konspektlar tunda, limitga sig'adigan tezlikda yaratiladi —
   foydalanuvchi ularni AI chaqirmasdan oladi.
2. *Kesh* (`ai_cache`): bir xil so'rovga model bir marta chaqiriladi.
3. *Navbat:* har provayder va model uchun daqiqalik va kunlik hisoblagich PostgreSQL'da (`provider_counters`, atomar
   `INSERT … ON CONFLICT … WHERE n < limit`), barcha worker'lar uchun umumiy. Bo'sh joy bo'lmasa keyingi provayder; hammasi band
   bo'lsa so'rov 20 soniyagacha kutadi, keyin `503` va `Retry-After` (sayt «navbatda» deydi).
4. *Foydalanuvchiga kunlik limit* (anonim xesh bo'yicha, standart 20, kesh hisobga kirmaydi).
5. *Pullik zaxira* — zanjir oxirida, kalit `.env`ga qo'shilsa va `AI_ALLOW_PAID=1` bo'lsagina ishlaydi (tasodifan pul yechilmaydi).
6. *Hammasi ishlamasa:* RAG topgan darslik parchalari ko'rsatiladi (5-qator, «Modelsiz»).

Uzun SSE ulanishlari uchun xizmat serverda asinxron worker'lar (gevent) bilan ishga tushiriladi (16-bosqich).

**Savollardagi nuqsonlar (talab 2026-11-29: namunaviy va eski savollardagi muammolar bartaraf etilsin).** Asl matn (fayl, sahifa,
xom matn) doim saqlanadi; har tuzatish sababi bilan yoziladi va qaytarib olinadi. Tartib — arzonidan qimmatiga:

1. *Shakl (avtomatik, LLM'siz):* apostrof variantlari, lotin so'z ichidagi kirill harflar (va aksincha), qator oxiridagi bo'g'in
   ko'chirish, ortiqcha bo'shliq, javob belgilari (`A)`, `a.`, `(A)`, `A-`) bir ko'rinishga, bir qatorga yopishgan variantlar,
   sahifa sarlavhasi va reklama qatorlari (kanal, sayt nomlari), so'z ichidagi OCR chalkashligi (0/O, 1/l) — faqat so'zda, sonda emas.
2. *Tuzilish:* variantsiz savol, 4 tadan boshqa variant, bir xil variantlar, kalit yo'q — belgi bilan. Fayl oxiridagi kalitlar
   jadvali («1-A 2-C») savollarga avtomatik bog'lanadi.
3. *Takrorlar:* fayllar orasidagi bir xil savol bitta bo'ladi, manbalari va sessiya sanalari ro'yxat bilan (dolzarblik vaznida
   har sessiya hisobga kiradi).
4. *Buzilgan matn (OCR):* faqat shunday belgilangan savolni model tiklaydi («mazmunni o'zgartirma»); sonlar, kod va formulalar
   o'zgarmaganini skript tekshiradi, farq ekspertga ko'rsatiladi.
5. *Mazmun xatosi (noto'g'ri kalit, ikki ma'noli savol):* ikki xil model mustaqil yechadi (2a, 3-g'oya); kalit bilan kelishmasa —
   «muammoli», ekspertga birinchi navbatda. Kalit avtomatik almashtirilmaydi.
6. *Rasmli savol* («rasmda…», «jadvalda…»): rasm PDF sahifasidan qirqib olinadi; topilmasa belgi.

Hech bir savol tashlab ketilmaydi: tuzatib bo'lmagani belgi bilan saqlanadi va ekspert navbatiga tushadi.

**Indekslash (13b, qaror 2026-11-29).** Manbalar ko'rigi (`python -m ai_service.ingest.survey`): 103 fayl, 5 757 sahifa;
darsliklarda matn qatlami bor (faqat «Informatika 10-sinf 2017» to'liq skaner), savol fayllarining ko'pi skaner yoki rasm
(≈290 sahifa + DOCX ichidagi rasmlar), kirillcha qismlar bor.

- *OCR — Tesseract emas, vision model* (`vision` profili: Gemini Flash-Lite, Gemma 4, OpenRouter Nemotron VL). Sabab: test sahifasida jadval,
  formula, kod, variantlar — vision tuzilmani (savol, variantlar, belgilangan javob) to'g'ridan-to'g'ri beradi; o'rnatish kerak
  emas; ≈1000 so'rov bepul limitga sig'adi. Test sahifalari rangli (javob rang bilan belgilangan bo'lishi mumkin), darslik —
  kulrang. Natija keshda abadiy: qayta ishga tushirish token sarflamaydi. Fondagi ish daqiqasiga 15 so'rovgacha.
- *Savollarni ajratish:* model faqat ajratadi («matnni o'zgartirma, kalitni taxmin qilma»); tozalash va tekshirish —
  `ingest/questions.py` (deterministik). DOCX'da qalin/rangli/tagiga chizilgan variant — kalit nomzodi. Kirillcha «В» va «Д»
  belgisi ikki ma'noli (lotin harfiga o'xshash yoki kirill tartibi) — kalit olinmaydi, ekspert hal qiladi.
- *Spetsifikatsiya katalogi* git'da: `ai_service/spetsifikatsiya/2025.json` (12 bo'lim, 28 kichik mavzu). Qoralamani model
  tuzgan, hujjatdagi 160 bandning hammasi tavsiflarda borligi skript bilan tekshirildi. Kichik mavzu nomlari hujjatda yo'q —
  model qisqa nom bergan. Bo'limlar bo'yicha savollar yig'indisi 36, hujjatdagi jami 35 — farq hujjatning o'zida.
- *Mavzuga bog'lash:* embedding bo'yicha eng yaqin kichik mavzu va ball (LLM'siz). Aniqligi 13c'da o'lchanadi — birinchi
  sinovda Photoshop savoli veb-dizaynga bog'langan, ya'ni faqat embedding yetarli emas (kalit so'zlar qo'shiladi).
- *Sessiya sanasi* fayl nomidan; aniqlab bo'lmagani `manbalar/attestatsiya_savollari/sessiyalar.json` da qo'lda.
  Fayl qayta ishlanmasdan yangilanadi. `repetitsiya` va `demo` alohida tur. Sanasi noma'lum fayllar (foydalanuvchi bilmaydi,
  2026-11-30) sanasiz yoki faqat yil bilan qoladi.
- *Manba vazni (qaror 2026-11-30):* `rag_sources.weight` = papka koeffitsiyenti × fayl turi koeffitsiyenti (`manbalar.json`,
  `tur_koeffitsiyent`): repetitsiya va demo — 0.5, haqiqiy attestatsiya — 1.0. Dolzarblikda (13g) ishlatiladi.
- *Rad etilgan sahifa (2026-11-30):* Gemini darslik matnini `RECITATION` filtri bilan qaytarmaydi (mualliflik ruxsati
  borligini model bilmaydi). Zanjirga OpenRouter `nemotron-3.5-super-vl:free` qo'shildi (`reasoning` o'chiq, bepul tarif
  akkauntga kuniga ≈50 so'rov). Bitta sahifa uchun jami kutish 15 daqiqa; o'qilmagan sahifa `failed`, fayl `partial` —
  keyingi ishga tushirishda faqat shu sahifalar qayta uriniladi (qolgani keshdan). 503 dagi chetlatish 10 daqiqagacha.
- *Qayta ishlash:* `python -m ai_service indeks [papka] [--fayl NOM] [--qayta]` — tozalash qoidalari o'zgarganda `--qayta`.

**O'quv reja AI'da emas.** Reja deterministik algoritm (`plan.py`): ulushlar (`subtopics.weight`), mavzular ketma-ketligi
(`topic_prerequisites`), diagnostika va dolzarblik vazni. AI faqat rejaga qisqa izoh yozishi mumkin. Sabab: bepul, barqaror, tekshiriladi.

**Hujjatdan olinadigan g'oyalar:**

1. *Savol tipi katalogi va dolzarblik vazni.* Savol mavzu va tipga bog'lanadi, eski savolga sessiya sanasi (yil-oy) yoziladi.
   Vazn: har savol `0.5^(yosh_oy / 12)`, so'nggi sessiyaga koeffitsiyent; yakuniy vazn = ulush × (1 + α × normallashgan dolzarblik).
   Rasmiy bo'limlar taqsimoti buzilmaydi. Diagnostika, reja va 35 savollik test shu vaznni ishlatadi. Parametrlar admin sozlamasida.
2. *Qamrov tahlili.* Eski savollarga manbalar javob bera oladimi (to'liq / faqat nazariya / yo'q), mavzu va manba bo'yicha hisobot;
   keraksiz kitob va manbasiz mavzu raqam bilan aniqlanadi. RAG sifati shundan keyin baholanadi.
3. *Eski savollarni manbaga tayanib yechish.* Bosqichlar, manba havolasi, `usul_manbasi` (darslik, adabiyot, ekspert metodikasi,
   LLM xulosasi, umumiy bilim, ekspert qo'lda). Ikki xil model mustaqil yechadi; kalit, yechuvchi yoki modellar kelishmasa —
   «muammoli» belgisi bilan ekspertga birinchi navbatda. Manbasiz usulda kamida 3 ta mustaqil yechim.
4. *Yechish usullari bazasi.* Ekspert tasdiqlagan usul RAG manbasi bo'ladi (eng yuqori ustuvorlik); o'qituvchiga «Yechish usullari» sifatida.
5. *O'zbekcha normallashtirish:* apostrof variantlari, mantiqiy belgilar (∧ ∨ ¬ → ↔ ⊕), kirill-lotin — manba, savol va so'rovga bir xil.
6. *Kutilmagan holatlar:* hech bir savol tashlab ketilmaydi — belgi bilan saqlanadi va ekspertga boradi (buzilgan fayl, noma'lum
   ko'rinish, spetsifikatsiyadan tashqari mavzu, LLM yecha olmadi, kalit farq qiladi, limit tugadi).
7. *Eval:* RAG bilan va RAG'siz aniqlik, oldingi natija bilan solishtirish; ko'rsatkich tushsa xato.
8. *Oldindan tayyorlash:* konspekt, yechim va o'xshash savollar oldindan tayyorlanadi va ekspertdan o'tadi; jonli AI faqat chat
   va «tushunmadim» uchun.

**Bizda bor, qayta qurilmaydi:** kontent turlari (7d), hisoblash yechuvchilari — 68 ta shablon (7c, 7d), savollar banki va
ekspertiza (7, 7b), diagnostika, reja, 35 savollik test (5b, 6, 11), panellar (7, 8), deploy (16).

**Manbalar** `ai_service/manbalar/` da (git'ga qo'shilmaydi), 2026-11-29 holati:
- `spetsifikatsiya/` — spetsifikatsiya (ichida klassifikatsiya va adabiyotlar ro'yxati).
- `darslik/` — 5–11-sinf informatika darsliklari; spetsifikatsiyadagi adabiyotlar ro'yxati ham shu kitoblar. Yagona bilim manbasi.
- `attestatsiya_savollari/` — oldingi attestatsiyalarda tushgan savollar; fayl nomi boshida sessiya sanasi (yil-oy), masalan
  `2025-10 attestatsiya.pdf`. Aniqlab bo'lmasa import so'raydi.
- `namunaviy_savollar/` — qo'shimcha namunaviy testlar; sanasi shart emas, dolzarblik vaznida kichikroq koeffitsiyent.
Qo'shimcha kitoblar yo'q. Yetarliligini 13c (qamrov tahlili) raqam bilan ko'rsatadi; darslikda yechish usuli yo'q savol tiplari
yechish usullari bazasi (13e, ekspert tasdig'i) bilan to'ldiriladi. Kerak bo'lsa `adabiyot/` papkasi keyin qo'shiladi.

**Kengaytirish (talab 2026-11-29: yangi kitob yoki savol oson qabul qilinsin, tizim takomillashtirilsin):**

- *Qo'shish = faylni papkaga tashlash + bitta buyruq.* Import va indekslash bosqichma-bosqich: har fayl sha256 bo'yicha bir marta
  ishlanadi; o'zgarmagan fayl o'tkaziladi, o'zgargani qayta yoziladi, o'chirilgani indeksdan olinadi, uzilsa davom etadi.
  Yangi attestatsiya savollari qo'shilsa dolzarblik vazni avtomatik qayta hisoblanadi.
- *Papka = manba turi* sozlamada (tur, ustuvorlik, savolmi yoki bilimmi). Yangi tur (masalan `adabiyot/`) — kodsiz, sozlamaga bitta qator.
- *Fayl o'quvchilar registri:* PDF, DOCX (keyin boshqa formatlar) — har biri alohida modul, registrga bitta qator.
- *Almashtiriladigan qismlar interfeys orqali:* provayder, embedding, qidiruv, bo'laklovchi, mavzuga bog'lovchi.
- *Versiyalar:* promptlar fayl va versiya bilan (`prompts/<nom>_v1.md`); indeks versiyasi = embedding modeli + bo'laklovchi
  versiyasi; yangi versiya eskisi yonida quriladi va eval yaxshilasagina almashtiriladi. Kesh kaliti versiyalarni o'z ichiga oladi.
- *API versiyalangan* (`/v1`): yangi imkoniyat yangi maydon yoki `/v2`, asosiy sayt buzilmaydi.
- *Spetsifikatsiya versiyalanadi:* yangisi import qilinganda farq ko'rsatiladi, ta'sirlangan materiallar qayta ko'rib chiqishga belgilanadi.
- *Har o'zgarish eval bilan o'lchanadi* (13c): sifat tushsa almashtirilmaydi.

## 3. Attestatsiya savollari: dasturlar bo'yicha

Rasm o'rniga tavsif saqlanadi. **Bajarildi (7d):** server HTML/SVG chizadi (pleyer, attestatsiya, natija, AI tutor va oflaynda bir xil,
brauzerga kutubxona yuklanmaydi). Tugma ikonkalari — o'zimiz chizgan bitta umumiy to'plam.

| Dastur | Saqlanadigan narsa | Ko'rsatish | ≈ hajm |
|---|---|---|---|
| Python, JavaScript | `code` + `lang` | Sintaksis ranglari (hozir faqat Python) | 0,1–0,3 KB |
| HTML, CSS | `code` + `lang` | Kod va natija: `sandbox` iframe, skriptlarsiz | 0,2 KB |
| Excel | Katak JSON'i va formula | Jadval panjarasi, formula qatori | 0,3 KB |
| Scratch | Matnli blok yozuvi | SVG bloklar | 0,2 KB |
| LOGO | Buyruqlar matni | Brauzerda toshbaqa chizmasi (SVG) | 0,1 KB |
| Word, PowerPoint, Paint | Tugma/menyu kodi (`ui: "word.bold"`) | Bitta umumiy SVG ikonka to'plami (o'zimiz chizgan) | 0,1 KB |
| Boshqa dasturlar | Zarur bo'lsa skrinshot | WebP ≤ 40 KB | 40 KB |

Solishtirish: 20 000 savolning har biri 40 KB rasm bo'lsa ≈ 800 MB; tavsif ko'rinishida ≈ 5 MB (hisob).

## 4. Test natijalari saqlanadi

Hozir ham har bir yakunlangan urinish va har bir javob bazada. Qo'shiladi: 12 oydan eskisini siqish (natija sahifasi arxivdan
ham o'qiydi), kunlik zaxira nusxa. Bekor qilingan ixtiyoriy test natija hisoblanmaydi (javoblari o'chadi).

## 5. Savol takrorlanmaydi; tugasa — yangi savol tuziladi

Avvalgi qaror («eng eski ko'rilgan savol qaytadi») bekor bo'ladi.

Holat: 1 va 2 bajarildi (7c), 3 — 13f-bosqichda; ungacha savol ham, shablon ham qolmasa, test qisqaroq bo'ladi yoki ochilmaydi.

1. **Baza:** ko'rilmagan tasdiqlangan savollar.
2. **Shablon generator** (68 ta shablon, `app/services/question_templates.py`): parametrli savol (Python, sanoq sistemasi, Excel formulasi, LOGO…) yangi sonlar bilan. Javob kod bilan
   hisoblanadi, shuning uchun darhol `approved`; AI va token kerak emas.
3. **AI tutor:** shu kichik mavzu, daraja va turdagi savol, RAG manbasi bilan. Tekshiruv: format (`check_question`) → o'xshash savol
   yo'qligi (`pg_trgm`) → ikkinchi model kalitni ko'rmasdan yechadi, javob mos kelishi shart. O'tsa — savollar bazasiga yoziladi.
4. Baribir yetmasa — test qisqaroq beriladi va fon vazifasi yangi savol tayyorlaydi. Takroriy savol hech qachon berilmaydi.

Tugashini kutmaymiz: kichik mavzuda foydalanuvchiga 2 ta testga yetadigan yangi savol qolganda fon vazifasi oldindan to'ldiradi.

**Qaror (2026-11-24): AI savoli darhol beriladi va bir vaqtda ekspertizaga tushadi.**

| Bosqich | Nima bo'ladi |
|---|---|
| Savol tugadi | AI savol tuzadi, avtomatik tekshiruvdan o'tadi, `status=review`, `source=ai` bilan saqlanadi va shu foydalanuvchiga beriladi. Boshqalarga berilmaydi: test faqat `approved` savollarni oladi |
| Ekspert tasdiqladi | `approved`: savollar bazasiga o'tadi, hammaga tushadi |
| Ekspert rad etdi | Savol arxivlanadi, shu savol berilgan foydalanuvchiga bildirishnoma boradi |

Rad etilgan savol natijadan chiqariladi va foiz qayta hisoblanadi; natija faqat foydalanuvchi foydasiga o'zgaradi (pasaymaydi).
Bildirishnomada eski va yangi foiz ko'rsatiladi. Bildirishnoma ixcham saqlanadi: matn emas, turi va havola id'si; 30 kundan keyin
o'chadi. Yakuniy diagnostikada ekspertizadagi savol bo'lsa, sertifikat ekspertiza tugagach beriladi (tasdiqlanmagan savol bilan
sertifikat chiqmasin).

## 6. PWA va oflayn

Bor: o'rnatish, sahifalar keshi, pleyer (javoblar qurilmada, internet tiklanganda yuboriladi).
AI tutor oflaynda faqat avvalgi javoblarni ko'rsatadi.

**Oflayn paket (10c) 2026-12-22 da foydalanuvchi so'rovi bilan olib tashlandi**: menyu, sahifa, yuklash API va `rm-pack` keshi yo'q.
Qoldi: javoblar navbati, eskirgan tokenni yangilash, chiqishda ogohlantirish va «Internet yo'q» sahifasi.

Tuzatildi: internetsiz ochiladigan sahifa kirish talab qilardi va kirmasdan o'rnatilgan ilovada ochilmasdi; endi ommaviy `/oflayn`.
Boshlangan test keshdan davom etadi.

**Attestatsiya vaqti (qaror, 2026-11-26): vaqt tugagach test yakunlanadi, javob berilgan savollar tekshiriladi, javobsizlari 0 ball.**

- Vaqt serverda: boshqa qurilmada ochilsa ham qolgan vaqt ko'rinadi (ilgari to'liq 120 daqiqa qaytadan boshlanardi).
- «To'xtatish» qoldi, lekin internet bilan: server vaqtni to'xtatadi. Internetsiz to'xtatib bo'lmaydi.
- Fon vazifasi vaqt tugaganidan 1 daqiqa keyin yakunlaydi; u ishlamasa — foydalanuvchi test sahifalarini ochganda.
- Vaqtdan keyin belgilangan javob hisobga olinmaydi (qurilma soati xatosi tuzatiladi). Vaqtida, lekin internetsiz belgilangan javob
  kech kelsa ham qo'shiladi — natija (kalit) ko'rilmagan bo'lsa.

## 7. 6 oy kirilmagan akkaunt

**Tuzatildi (8-bosqich):** `last_seen_at` endi kuniga bir marta yangilanadi (`app/services/activity.py`). Ilgari faqat login
paytida yangilanardi va har kuni kirib yurgan odam ham kirmagandek ko'rinardi.

- Har kecha fon vazifasi: 6 oydan 14 kun oldin ogohlantirish (Telegram yoki email), muddati o'tgach o'chirish.
- Ogohlantirish yuborilmagan akkaunt o'chirilmaydi: yuborilgandan keyin kamida 14 kun beriladi.
- Natija, javob, xato, e'tiroz, konspekt va progress `ON DELETE CASCADE` bilan o'chadi. Umumiy hisoblarda (`ai_usage`, `audit_log`)
  foydalanuvchi bog'lanishi uziladi, IP va shaxsiy matn ham tozalanadi. Zaxira nusxalar 30 kunda almashadi.
- Ekspert va admin akkauntlariga qo'llanmaydi.

**Bajarildi (10b, 2026-11-29)** — `app/services/inactive.py`, tungi vazifa 03:15 (sekin yo'lak):
- Kirgan vaqt — `last_seen_at`, bo'lmasa ro'yxatdan o'tgan vaqt. 169 kun kirmaganga ogohlantirish: Telegram ulangan bo'lsa Telegram'ga
  (bot bloklangan bo'lsa emailga), aks holda emailga. Matnda o'chirish sanasi va kirish havolasi; sertifikatlar qolishi aytiladi.
- `users.warned_at` faqat xat haqiqatan yuborilgach yoziladi (yuborilmasa — o'chirish ham yo'q). Ogohlantirishdan keyin kirgan
  bo'lsa, ogohlantirish eskirgan hisoblanadi (alohida yozuv kerak emas); yana 169 kun kirmasa — qayta ogohlantiriladi.
- O'chirish: ogohlantirishdan 14 kun o'tgan, shundan beri kirmagan va 183 kun to'lgan. Admin o'chirgandagi yo'l (`delete_account`),
  jurnalda `delete_inactive`, bajaruvchi — tizim.
- Telegram ham, email ham ulanmagan akkaunt ogohlantirilmaydi va o'chirilmaydi. Admin bloklagan akkauntlarga ham qo'llanmaydi.
- Bir kechada ko'pi bilan 500 ta o'chirish va 500 ta ogohlantirish. Shaxsiy fayllar yo'q: rasmlar faqat savollarda.
- Migratsiya: bitta ustun va qisman indeks (`a1d4f7c2e905`).

**Qaror (2026-11-24): akkaunt o'chadi, sertifikatlari saqlanadi (bajarildi, admin o'chirganda ham).** Sertifikat qatori o'zi yetarli: `user_id` uziladi (`SET NULL`),
ism-familiya, raqam, sana va natija qoladi, `/s/<raqam>` ishlayveradi. Maxfiylik siyosatiga yozildi.

Ixcham saqlash (100 000 sertifikatda o'lchangan, indekslar bilan): 1336 → 124 bayt, 10,8 baravar kam.

| Hozir | Taklif |
|---|---|
| PDF fayl va yo'li | Fayl yo'q: sahifa qatordan chiziladi, brauzer PDF qiladi |
| Raqam matni (20 belgi) | `id` dan hosil qilinadi: INF-yil-000123 |
| `verify_token` 43 belgi va indeks | 8 baytli tasodifiy son; qidiruv `id` bo'yicha |
| Mavzular nomi va foizi har sertifikatda (JSON) | Nomlar bitta umumiy `certificate_layouts` qatorida; sertifikatda foizlar, har mavzuga 1 bayt |
| `issued_at` vaqt bilan | Sana, 4 bayt |

## 8. Himoya (9-bosqich, 2026-11-25)

**Urinishlarni cheklash.** PostgreSQL'da bitta `rate_limits` jadvali (`services/limits.py`), Redis'siz. Ilgari hisob sessiyada
(cookie'da) edi: cookie o'chirilsa yoki eskisi qayta yuborilsa urinishlar qaytadan boshlanardi.

| Nima | Kim bo'yicha | Chegara |
|---|---|---|
| Kirish | akkaunt + IP | 15 daqiqada 5 ta xato |
| Kirish | akkaunt, hamma IP'lardan | 1 soatda 30 ta xato |
| Kirish | IP | 15 daqiqada 100 ta xato |
| Kod so'rash | raqam yoki email | 15 daqiqada 5 ta, kuniga 15 ta |
| Kod so'rash | IP | 1 soatda 200 ta |
| Kodni tekshirish | raqam yoki email | 5 ta xato, keyin yangi kod |
| Maxfiy so'z | akkaunt | 30 daqiqada 5 ta xato, kuniga 15 ta |
| Maxfiy so'z | IP | 30 daqiqada 50 ta xato |
| Joriy parol (profil) | foydalanuvchi | 15 daqiqada 5 ta xato |

- Urinish tekshiruvdan oldin, bitta atomar so'rovda sanaladi: parallel taxminlar chegaradan o'tmaydi. To'g'ri kirish hisobga yozilmaydi.
- IP chegarasi ataylab keng: maktab va mobil operator orqasida yuzlab odam bitta IP bilan chiqadi. IPv6'da /64 bo'yicha.
- Bitta IP akkaunt egasini bloklay olmaydi (4 × 5 < 30); egasi boshqa tarmoqdan kiradi.
- Xotira: 8 baytli HMAC kalit (telefon, email, IP saqlanmaydi), UNLOGGED (WAL yo'q). O'lchandi: indeks bilan qatoriga 80 bayt,
  100 000 qatorda 8 MB; muddati o'tgani o'zi tozalanadi. Kirishga 3 ta qoida uchun 3,8 ms qo'shiladi (parol xeshi ≈ 147 ms).

**Topilgan va tuzatilgan:**

| Topilma | Tuzatish |
|---|---|
| CSRF token 1 soatda eskirardi: 120 daqiqalik attestatsiya testida javoblar serverga yozilmay qolardi | Token sessiya davomida amal qiladi |
| Serverda `123456` kodi bilan istalgan akkauntni egallab olish mumkin edi | Kod faqat ishlab chiqishda; yetkazish ulanmaguncha serverda hech qaysi kod o'tmaydi (`services/codes.py`) |
| `SECRET_KEY` berilmasa ma'lum kalit ishlatilardi | Serverda kalitsiz (yoki 32 belgidan qisqa) ishga tushmaydi |
| `.env` hech qayerda o'qilmasdi | `run.py` o'qiydi (kutubxonasiz) |
| Parol almashganda boshqa qurilmalar kirgan holda qolardi | Sessiya va «eslab qolish» parolga bog'langan (`User.auth_tag`), sessiyalar jadvali kerak emas |
| Tiklash qadami cookie'sini qayta yuborib, parolni yana almashtirish mumkin edi | 15 daqiqa va akkaunt belgisi bilan bir martalik |
| Cookie'larda `Secure` yo'q, HSTS yo'q | Serverda qo'yiladi |
| `MAX_CONTENT_LENGTH` yo'q | 512 KB; dars muharriri 2 MB; fayl yuklash 6 MB. Katta fayl brauzerning o'zida to'xtatiladi |
| Excel'da `ZZZZZZ1` katagi serverni xotirasiz qoldirardi; buzilgan yoki parolli fayl — 500 | Ustunlar 200 tagacha, ochilgan hajm 10 MB, xato matni chiqadi |
| Boshqa saytdagi havola `/chiqish` ni ochib, eslatmalar va yuborilmagan javoblarni o'chirtira olardi | `Sec-Fetch-Site` tekshiriladi |
| Akkaunt bor-yo'qligi javob vaqtidan bilinardi | Topilmaganda ham xesh hisoblanadi |
| Telefon/emailni almashtirishda parolsiz ham «boshqa akkauntga bog'langan» javobi chiqardi | Avval parol tekshiriladi |
| Email'da `'` va `<` qabul qilinardi va Alpine ifodasiga tushardi | Qoida qattiqlashtirildi, qiymat ekranlanadi |
| NUL bayt 500 xato berardi (pleyer cheksiz qayta yuborardi) | Olib tashlanadi yoki 422 |
| Parol tiklanganda egasi bilmasdi | Jurnal va bildirishnoma |
| Ekspert/admin «eslab qolish» 1 yil | 7 kun (o'qituvchida 1 yil) |
| Docker'da baza (paroli ma'lum) butun tarmoqqa ochiq edi | Faqat 127.0.0.1 |
| Kirgan sahifalar umumiy keshga tushishi mumkin edi (Flask 3.0.3, CVE-2026-27205) | `Vary: Cookie`; panel va kirish sahifalari `no-store` |

Kutubxonalar OSV bazasi bilan solishtirildi (31 ta paket): yuqoridagi bitta past darajali zaiflikdan boshqa topilmadi.

**Ataylab qoldirilgan:** ko'p IP'li hujumchi bir akkauntga kirishni 1 soatga yopa oladi (kirgan qurilmalar ishlayveradi, parol
havolasi bilan tiklanadi); ro'yxatdan o'tish va parol tiklash sahifalari raqam band yoki yo'qligini aytadi (qulaylik uchun, IP bo'yicha
cheklangan); chiqilgandan keyin ham o'g'irlangan cookie parol almashguncha ishlaydi (sessiyalar jadvali yo'q).

## 9. Fon vazifalari (10-bosqich, 2026-11-25)

**Navbat** (`services/jobs.py`) — bitta `jobs` jadvali, Redis'siz:

- Vazifa uni qo'ygan tranzaksiya bilan birga yoziladi. `NOTIFY` worker'ni darhol uyg'otadi, bo'sh turganda baza so'ralmaydi.
- Olingan vazifa ijaraga beriladi: worker qulasa, muddat o'tgach boshqasi qaytadan oladi. Parallel worker'lar bir vazifani olmaydi.
- Xatoda 30 s, 2 daq, 8 daq, 32 daq, 2 soatdan keyin qayta; keyin admin panelida to'xtab turadi. Jadvaldagi vazifa to'xtamaydi.
- Ikki yo'lak: tez (kod va xabarlar) va sekin (tungi ishlar, AI) — tungi arxiv tasdiqlash kodini kutdirmaydi.
- Bajarilgan vazifa qatori o'chadi; xato matnida shaxsiy ma'lumot yo'q (`hide_parameters`).

**Worker** (`app/worker.py`) — `RM_WORKER=1` bilan veb-jarayon ichida oqim sifatida. O'lchandi: alohida jarayon 91 MB (shundan 85 MB
Flask, SQLAlchemy va psycopg'ning o'zi), ichkarida +2 MB. Bir nechta gunicorn worker'dan faqat bittasi faol (advisory lock), u
to'xtasa boshqasi 30 soniyada davom ettiradi. Yuklama oshsa, kod o'zgarmasdan `python worker.py` ga o'tiladi.

| Vazifa | Vaqti (Toshkent) | Nima qiladi |
|---|---|---|
| Eski testlarni siqish | har kuni 02:30 | 7 kundan eski yakunlangan testlar arxivga |
| Tozalash | har kuni 03:00 | tugagan cheklovlar, 30 kunlik bildirishnomalar, ishlatilgan taklifnomalar, AI keshi |
| Keraksiz rasmlar | yakshanba 03:30 | hech bir savol, versiya va dars ishlatmaydigan, 7 kundan eski rasmlar (ishlab chiqishda o'chirilmaydi) |
| Savol zaxirasi | har kuni 04:00 | faol o'qituvchilarga yangi savol 2 ta testga yetmayotgan darslar; ekspert panelida ko'rinadi |

Savol zaxirasi o'lchandi: 10 000 o'qituvchi × 303 kichik mavzu (6900 savol) — 1,5 s. Shabloni bor kichik mavzu kirmaydi: unga savol
so'ralganda 8 ms da tuziladi, oldindan tayyorlash faqat joy egallardi. Navbat tezligi: kamida 36 vazifa/s (testlar bilan parallel o'lchandi).

## 10. Telegram bot (11-bosqich, 2026-11-26)

- Raqam tasdiqlash: saytda raqam → botni havola bilan ochish (`/start <so'rov>`) → «Raqamni ulashish». Faqat o'z kontakti qabul qilinadi
  (forward qilingan begona kontakt emas). Raqam mos kelsa bot 6 xonali kod yuboradi; raqamga Telegram avval ulangan bo'lsa — darhol.
- Kod bazada saqlanmaydi: `code_requests` da faqat HMAC, telefon ham HMAC; tasdiqlangach yoki bir kundan keyin qator o'chadi. Kod 15 daqiqa.
- Ro'yxatdan o'tishda Telegram boshqa raqamga ulangan bo'lsa, bot «shu raqam bilan davom etish»ni taklif qiladi.
- Ekspert raqamini ulashsa, taklif havolasi o'zi keladi. Sayt bildirishnomalari Telegram'ga ham boradi; `/stop` — o'chirish.
- Xabarlar fon navbati (tez yo'lak) orqali: Telegram cheklasa (429) kutib qayta yuboriladi, bot bloklansa bog'lanish uziladi.
- Webhook `X-Telegram-Bot-Api-Secret-Token` bilan; token xato matniga tushmaydi. Ishlab chiqishda ochiq manzil kerak emas: `flask telegram-tinglash`.

## 10a. Email (12-bosqich, 2026-11-29)

- SMTP, standart `smtplib` (qo'shimcha paket va RAM yo'q). Hozir Resend; boshqa provayderga o'tish faqat `.env` ni almashtirish.
  HTTP API o'rniga SMTP: provayderga bog'lanib qolmaydi.
- Xat — oddiy matn: yengil, spam filtrlariga qulay. `Auto-Submitted` sarlavhasi avtojavoblarni to'xtatadi.
- Kod Telegram'dagi kabi: yuborish paytida tuziladi, bazada faqat HMAC, navbatda kod yo'q. Manzil vazifada faqat yuborilguncha turadi.
  Kod 15 daqiqadan eskirgan bo'lsa xat yuborilmaydi.
- Parolni tiklashda ro'yxatda yo'q emailga xat ketmaydi, lekin javob bir xil (kimning emaili borligi oshkor bo'lmaydi).
- Ekspert taklifnomasi email bilan bo'lsa havola xatda keladi (taklif qilinganda va yangilanganda).
- Bildirishnomalar: Telegram ulangan bo'lsa — Telegram'ga, aks holda emailga (ikkalasiga emas).
- Xato: tarmoq va 4xx — navbat qayta urinadi (4 marta); 5xx (manzil rad etildi) va login xatosi — to'xtaydi, admin panelida ko'rinadi.
  Kalit xato matniga tushmaydi.
- 10b dagi 6 oy ogohlantirishi shu kanaldan ham foydalanadi.

## 11. Yangi o'qituvchi: diagnostika tanlovi (Tuzatish 26.11, 26.11.1)

**Qaror (2026-11-26):** ro'yxatdan o'tgach diagnostika taklif qilinadi; qabul qilinsa reja uning natijasidan tuziladi, rad etilsa — fan
bo'yicha umumiy reja. Diagnostika yakunlanmaguncha yoki rad etilmaguncha faqat bosh sahifa (taklif) va profil ochiq, qolgan bo'limlar
menyuda yopiq ko'rinadi (`users.start_mode`: NULL → `diag` → `tested`, yoki `plain`). Ixtiyoriy testlar (attestatsiya, haftalik,
ixtiyoriy, xatolar) kamida bitta mavzu o'zlashtirilgach ochiladi va faqat o'zlashtirilgan mavzulardan tuziladi. AI tutor, eslatmalar,
muhokamalar va sertifikatlarda haqiqiy foydalanuvchiga namuna ko'rsatilmaydi. Hududlar: 14 ta viloyat, 206 ta tuman va shahar
(`app/regions.py`). O'qituvchi akkauntini o'zi o'chira oladi (parol bilan): hammasi o'chadi, sertifikatlar qoladi.

Tuzatish 26.11.2–26.11.3: test pleyerida savollar paneli (javob berilgan — yashil, «Bilmayman» — sariq), «Bilmayman» (0 ball),
hamma savol belgilanmaguncha yakunlanmaydi (vaqt tugasa — yakunlanadi), «Testni to'xtatish / Davom ettirish» taymer bilan; diagnostika
to'xtatilsa «Testlar» bo'limidan davom ettiriladi. Kunlik test ham birinchi mavzu o'zlashtirilgach ochiladi. Akkauntni o'chirishda
parol menejeri parolni taklif qilmaydi. Sahifa almashish animatsiyasi bosishlarni ushlab qolmaydi (ilgari yangi sahifa ochilgan
zahoti bosilgan tugma ishlamasdi).

## 12. Darsda «O'qituvchi rejimi» (qaror 2026-12-01)

Dars o'qituvchi tushuntirgandek beriladi: ekrandagi hamma narsani ovoz boshqaradi. Matn (sarlavhalar ham) harfma-harf yoziladi —
inson o'qish tezligida (≈ 22 belgi/s, 1× da), ovozdan orqada qolmaydi; aytilayotgan so'z ajratiladi; sxema (SVG) qalam bilan
chizilgandek chiziladi; kod qatorma-qator yoziladi; jadval qatorma-qator ochiladi. Subtitr yo'q (Tuzatish 01.12). Tepada
«O'qituvchi rejimi» / «O'quvchi rejimi» tugmasi; pastda: pauza, oldingi/keyingi qadam, tezlik 0,75–1,5×. Har kichik mavzu oxirida pauza (davom etish yoki AI tutor).
Oddiy o'qish rejimi standart bo'lib qoladi; harakatni kamaytirish sozlamasida animatsiyasiz. Ekspert ovoz yozmaydi — faqat TTS.

**Ovoz — birlashgan variant (xotira va AI limitini tejash):**
1. Qurilmada o'zbekcha ovoz bo'lsa (masalan, Edge: Madina, Sardor) — brauzer o'zi o'qiydi (Web Speech API): server diski 0, limit 0.
2. Bo'lmasa — server ovozi (Azure `uz-UZ`, Opus mono 16 kbit/s): blokning birinchi tinglanishida bir marta yaratiladi, diskda xesh
   nomi bilan (bazada emas). Ovoz omborining yuqori chegarasi admin sozlamasida (masalan, 200 MB); to'lsa eng uzoq tinglanmagan ovoz
   o'chiriladi va kerak bo'lganda qayta yaratiladi. Matn o'zgarsa eski fayl o'chadi.
3. Tinglangan ovoz qurilma keshida qoladi: takroriy tinglash serverni ham, limitni ham sarflamaydi.

Har tinglashda yaratish (saqlamaslik) rad etildi: AI limiti har tinglashga sarflanadi (10 daqiqalik dars ≈ 9 000 belgi; bepul limit
oyiga 0,5 mln belgi ≈ butun sayt bo'yicha 55 ta tinglash) va oflayn ishlamaydi.

Animatsiya — o'z JS/CSS (kutubxonasiz); ssenariy bloklardan avtomatik (matn → gaplar, kod → qatorlar, jadval → qatorlar), faqat
ekspert o'zgartirgani saqlanadi (`audio_text`); karaoke sinxroni so'z chegaralari yoki matn uzunligi bo'yicha hisoblanadi.
Nazorat pauzasidagi savol bankdan olinmaydi (takrorlanmaslik bitmapiga tegmaydi), javobi saqlanmaydi.

**Dars davomidagi nazorat savoli (Tuzatish 01.12.3).** O'qituvchi kabi dars to'xtab, o'quvchidan qisqa savol so'raladi
(savol + 2–4 variant); javobdan keyin karta yo'qoladi va dars o'zi davom etadi (to'g'ri — «To'g'ri!», xato — to'g'ri javob
ko'rsatilib aytiladi). Manba: 1) ekspert yozgan savol — `quiz` bloki (`{question, options, answer}`), muharrirda istalgan
joyga qo'yiladi; dars aynan shu joyda to'xtaydi; variantlar aralashtiriladi; o'quvchi rejimida ko'rinmaydi; faqat savoldan
iborat kichik mavzu dars hisoblanmaydi. 2) Ekspert savol qo'ymagan kichik mavzuda — avtomatik diqqat savoli: shu qismda
aytilgan gapdan bitta so'z tushirib qoldiriladi, variantlar — shu qismdagi boshqa so'zlar (yordamchi so'zlarsiz). AI, server va
xotira sarfi 0. Javob raqam tugmalari (1–4) bilan ham beriladi; «→» savolni o'tkazib yuboradi; javobsiz dars davom etmaydi.

**Vizual ma'lumot: sekinroq va «Tushunarli / Tushunmadim» (Tuzatish 01.12.4).** Jadval, rasm, chizma, formula va kod 1,7 marta
sekinroq ochiladi (ko'rish, tahlil va tushunish uchun). Blok to'liq ochilgach dars o'zi davom etmaydi: «Bu jadval tushunarli
bo'ldimi?» — «Tushunarli, davom et» yoki «Tushunmadim». «Tushunmadim» — AI shu blokni boshqa usulda tushuntiradi (karta ichida,
dars joyidan chiqmasdan; ovoz bo'lsa o'qib beradi); yana bosilsa — boshqa yo'l (1: hayotiy o'xshatish, 2: qadam-baqadam,
3: savol-javob), 3-dan keyin AI tutor suhbati taklif qilinadi. So'rov matni faqat bazadagi blokdan tuziladi (brauzer matn
yubormaydi), foydalanuvchi ma'lumoti xabarlarda yo'q — AI xizmati keshi bir blokning n-tushuntirishini hamma uchun BIR MARTA
yaratadi (limit tejaladi). Cheklov: soatiga 30 so'rov. AI ulanmagan/band bo'lsa — AI tutor sahifasiga havola.
Asosiy ilova → AI xizmati: `services/ai_tutor.py` (POST /v1/chat, profil quality, kind «tushuntirish»); 13d da SSE bilan
almashtirilishi mumkin — AI sessiyasi bilan kelishiladi.

**Ssenariy (2-bosqich, 2026-12-01).** `content_blocks.data.say` — qatorlar ro'yxati, har biri blokning bitta bo'lagiga mos:
matn va eslatma — gaplar, kod — bo'sh bo'lmagan qatorlar, jadval — qatorlar (sarlavha ham), rasm va formula — bitta izoh,
chizma — bosqichlar (N ta izoh bo'lsa, SVG elementlari N ta ketma-ket guruhga bo'linib chiziladi). Bo'sh qator — avtomatik matn
(gapning o'zi, jadval katakchalari, rasm tavsifi; kod qatori ovozsiz). Bo'laklash qoidasi bitta joyda — `static/js/tm-script.js`:
pleyer ham, muharrir ham shundan foydalanadi, shuning uchun izoh to'g'ri bo'lakka tushadi. Ekspert «Mavzular va darslar»
muharririda har blok ostidagi «O'qituvchi rejimi ssenariysi» bo'limida yozadi va «Tinglab ko'rish» bilan eshitadi; matn qisqarib,
ortib qolgan izohlar haqida ogohlantiriladi. Server: izoh ≤ 600 belgi, ≤ 200 bo'lak, oxiridagi bo'shlari olinadi, hammasi bo'sh
bo'lsa kalit saqlanmaydi (xotira 0). Izoh o'zgarsa blok versiyasi va mazmun xeshi yangilanadi — 3-bosqichda ovoz kesh kaliti.
Ssenariyli kod bloki qatorma-qator izoh bilan yoziladi. `audio_text` (butun blok uchun matn) ssenariy yo'q bo'lsagina ishlatiladi.

Bosqichlar: 1) pilot — brauzer ovozi va ovozsiz (subtitr) rejim, `static/js/teacher.js` (bajarildi, 2026-12-01); 2) ssenariy
formati va ekspert panelida tahrirlash (bajarildi, 2026-12-01); 3) server ovozi va ovoz ombori (bajarildi, 2026-12-02;
Azure kaliti qo'shilgach haqiqiy ovoz bilan sinash kerak).

**Server ovozi admin yoqqach ishlaydi (talab 2026-12-02).** Kalit `.env` da bo'lsa ham, admin sozlamasi «Darsda server
ovozi» (`tts_on`, sukut 0) yoqilmaguncha ovoz yaratilmaydi: darslar yakunlanib tasdiqlanmaguncha Azure limiti va disk
sarflanmaydi. Kalit qo'shildi (Sweden Central, F0), o'chiq turibdi.

**3-bosqich: server ovozi (2026-12-02).** Joyi — asosiy ilova (`services/tts.py`), `ai_service` emas: Azure TTS oddiy REST
so'rov, LLM provayderlar zanjiri kerak emas; `audio_assets` jadvali, admin sozlamalari va fayl berish asosiy ilovada.
Pleyer tartibi: qurilmadagi o'zbekcha ovoz (bepul) → server ovozi (Azure kaliti bo'lsa) → ovozsiz. Har bo'lak (gap, sarlavha,
jadval qatori, pleyer iborasi) uchun `POST /app/ovoz {topic, block, text, fmt}` → fayl URL'i; fayl nomi — (ovoz, format,
matn) xeshi, `instance/audio/` da; birinchi so'rovda yaratiladi, keyin diskdan; brauzer bir yil keshlaydi (immutable).
Keyingi 2 bo'lak oldindan tayyorlanadi (gaplar orasida pauza bo'lmasin). Format: WebM Opus 16 kHz (eng kichik), uni
o'ynatolmaydigan brauzerga MP3 32 kbit/s. So'z ajratish audio vaqti bo'yicha (Azure REST so'z chegarasini bermaydi).
Himoya: faqat shu dars matnidagi so'zlardan iborat gap aytiladi (bloklar, sarlavhalar, pleyer iboralari) — begona matn
(masalan, AI tushuntirishi) rad etiladi va ovozsiz ko'rsatiladi; yangi ovoz yaratish soatiga 400 ta (keshdagisi sanalmaydi).
Ombor chegarasi — admin «Sozlamalar → AI va ovoz → Ovoz ombori» (standart 200 MB); to'lsa eng uzoq tinglanmagan ovozlar
(`used_at`, kuniga bir marta yangilanadi) chegaraning 90% igacha o'chiriladi. Blok o'zgarsa yoki o'chsa uning ovozlari darhol
o'chadi. Azure ulanmagan, kalit xato yoki limit tugagan bo'lsa — dars ovozsiz davom etadi (bitta so'rovdan keyin boshqa
so'ralmaydi). Hali yo'q: ekspert muharriridagi «Tinglab ko'rish» faqat qurilma ovozida; oflayn paketga ovoz kirmaydi.

## 13. Javob yoziladigan savollar (qaror 2026-12-02)

Taxmin bilan variant belgilash o'zlashtirish foizini oshirmasin: o'quv testlarida (dars, mavzu, oraliq, kunlik, haftalik,
oylik, ixtiyoriy, xatolar ustida ishlash, diagnostika, yakuniy diagnostika) bitta javobli savol, to'g'ri javobi qisqa bo'lsa —
butun son yoki 3 belgigacha matn (06.12: uzunroq matnli javob — doim yopiq test; 22.12: kasr sonli javob ham doim yopiq) — variantlarsiz beriladi, o'quvchi javobni yozadi. «Attestatsiya testi» — doim variantli
(haqiqiy attestatsiya interfeysi). Aylantirilmaydi: ikki variantli (ha/yo'q), variantlarga ishora qiluvchi
(«quyidagilardan qaysi biri»), «barcha javoblar to'g'ri» kabi javoblar, rasmli variantlar. Ko'p javobli va moslashtirish —
variantli (tasodifan to'g'ri topish ehtimoli past).

Bankdagi savol o'zgarmaydi: urinish `settings_snapshot.typed` bilan yaratiladi va savol nusxasi `attempts._snapshots`da
ochiq savolga aylantiriladi (`services/typed_answer.py`) — pleyer, baholash, natija, oflayn paket va e'tirozdan keyingi
qayta hisoblash odatdagi ochiq savol kabi ishlaydi; oldin boshlangan testlar o'zgarmaydi. Ekspert savol bo'yicha:
`data.typed` (avto / ha / yo'q) va `data.typed_accept` (qo'shimcha to'g'ri yozilishlar). Solishtirish: katta-kichik harf,
bo'shliq, o‘/g‘ tutuq belgisi, oxiridagi nuqta, sanoq asosi (1010₂), kasr vergul/nuqtasi farqlanmaydi; sonlar qiymati
bo'yicha (2.50 = 2.5). Xotira: qo'shimcha joy yo'q (faqat ekspert o'zgartirgan savolda bitta belgi).

## 14. Mukammallashtirilgan dars tuzilmasi (qaror 2026-12-05, «dars reja.docx»)

Mavzular tartibi taklifga mos (spetsifikatsiya → attestatsiya savollari → darsliklar → EGE/OGE → qo'shimcha savollar;
osondan qiyinga, ①–④ daraja, `topic_prerequisites`; attestatsiyada tushmagan, lekin spetsifikatsiyadagi darslar ham bor).
Dars ichi yangi tuzilmada — AI qoralamasi `dars_v2` (`ai_service/lessons.py`, `prompts/dars_v2.md`):
0) 2–3 o'lchanadigan maqsad («… qila olasiz») va darsdagi masala turlari; 1) takrorlash va bashorat savoli («Bilmayman»,
ballsiz, bashorat javobi tushuntirishdan keyin); 2) 2–4 bo'lak — hayotiy misol → aniq misol → qoida, «Diqqat!», ko'rgazma
(jadval/sxema/kod, kuzatish jadvali), har bo'lakdan keyin tekshiruv savoli (har variantga izoh); 3) 2–4 yechilgan namuna
(qadam nomlari, kuzatish jadvali, «nega?» savoli) va xatoli namuna; 4) yarim yechilgan A/B (bo'sh joy) → C (faqat qadam
nomlari), Parsons; 5) 🟢🟡🔴 mustaqil masala — 3 bosqichli maslahat, tipik noto'g'ri javobga sababli izoh, yechim;
6) tipik xatolar, xulosa, dars testi (avvalgidek, bankdan). Modelga darsga bog'langan savollar (attestatsiya oldin, 10 ta,
kalit bilan) va ekspert tasdiqlagan usullar beriladi — masala turlari shulardan.

**Blok turlari optimallashtirildi:** yangi blok turi va migratsiya yo'q. Matn, ko'rgazma va namunalar — mavjud `text`,
`callout`, `table`, `mermaid`, `code`. Barcha interaktiv qismlar — bitta `quiz` bloki, `data.type` bilan: `choice`
(variantli: `why` izohlar, `idk`, `later`), `fill` (`text` da [[javob|muqobil]], `choices` — variantdan tanlash, `lang` — kod),
`order` (`lines` to'g'ri tartibda), `self` (`answer` — namunaviy javob, `code` — xatoli namuna), `task` (`level`, `answer`,
`accept`, `hints`, `errors` [{answer, why}], `solution`). Eski nazorat savoli (`type`siz) — `choice`. Mashq endi darsning
o'zida, ikkala rejimda ko'rinadi (avval faqat o'qituvchi rejimida so'ralardi); o'qituvchi rejimi mashqqa yetganda savolni
aytadi va javobni kutadi. Javob qurilmada tekshiriladi (`static/js/practice.js`, solishtirish qoidasi 13-bo'limdagidek),
serverga yuborilmaydi va saqlanmaydi — xotira 0. Muharrirda har tur uchun forma (`content_editor._quiz`, `_quiz_form`).
Keyinroq: dasturlash darslarida kod ishga tushiriladigan muhit (Pyodide, faqat shu darsda yuklanadi) — alohida qaror.

## 15. Dars oqimi masala turlari bo'yicha va sodda tushuntirish (qaror 2026-12-06, «dars reja 06.12.docx»)

- Dars — masala turlari: kirish savoli → nazariya → yechish usuli → yarim yechilgan → mustaqil masala; dars va mavzu testi
  har turdan bittadan, < 70% — qayta (22.12 dan boshqacha, quyidagi 16-bo'lim). Kontent: `app/content/oqim/<mavzu>.json`,
  `flask oqim-yuklash`. Mavzular birma-bir: foydalanuvchi to'liq tekshiradi, keyin keyingisi.
- Matnli javobi 3 belgidan uzun savol — yopiq (variantli) test; yoziladigan javob faqat butun son (uzunligi muhim emas) yoki 3 belgigacha matn.
  Kasr sonli javob (2,5; 0.75; 101,11₂) — yopiq test (22.12, `typed_answer.problem`, hamma manba uchun).
- Tushuntirish uslubi: ilmiy atamalar o'rniga sodda so'zlar, har tushuncha kundalik hayotiy misol bilan boshlanadi,
  atama oxirida beriladi (testda so'ralgani uchun qoladi). Qo'lda yoziladigan oqim kontenti va AI dars/tushuntirish
  promptlari (dars_v1, dars_v2, tushuntirish_v1) shu qoidaga amal qiladi.
- Nazariya bosqichi oldingi dars kabi: «O'qituvchi rejimi» / «O'quvchi rejimi» (teacher.js, umumiy oynalar —
  partials/teacher_ui.html), jadvaldan keyin «Tushunarli, davom et» / «Tushunmadim» (AI blokni boshqacha tushuntiradi;
  oqim bloki — «t<tur>-<n>»), har turda o'tilgan qismdan «Aqliy hujum» savoli (nazariyadagi quiz bloki, practice.js).
  O'qituvchi rejimidagi o'quvchidan har nazariyada rejim yana so'raladi: bosish brauzerda ovozga ruxsat beradi.
- Kunlik test faqat o'zlashtirilgan darslardan (`test_builder.mastered_lessons`: o'zlashtirilgan mavzu darslari, dars
  testi ≥ 70%, diagnostikada o'tilgan; «qayta:» darslar kirmaydi), birinchi dars o'zlashtirilgach ochiladi.
- Natija tahlilida xato savoldan o'z darsiga «Darsga o'tish» (dars oqimi / dars joyi / mavzu); «Xatolarim» ham shunday.
- 1.1 yakuni: katalog mazmuni to'liq (tarix, ma'lumot–axborot–bilim, KiB, SI va katta ma'lumotlar) + «Informatika STEM
  5-7» 2-mavzusidan uzatish tezligi va alifbo quvvati turlari va savollari: 18 tur.

## 16. Dars materiali, mavzu testi va «Qayta o'qish» (foydalanuvchi qarori 2026-12-22)

- Har darsda 1-material — video (YouTube, havolani ekspert biriktiradi). Dars testi savollarining javoblari dars materiallarida beriladi.
- Dars testi: har tipdan Oson, O'rta, Qiyin — bittadan. Yiqilgan o'quvchiga faqat video va xato qilgan tiplari materiali ko'rsatiladi.
- Mavzu testi: har darsning har tipidan 3 darajada bittadan. O'tish — 90%. Past bo'lsa faqat xato qilingan darslar qayta o'zlashtiriladi,
  keyingi mavzu testi ham faqat shu darslardan (o'quvchi biladigan testini qayta ishlamasin). Savollar ko'p bo'lgani uchun test uzunroq.
- «Qayta o'qish»: o'zlashtirilgan darsning hamma materiali va testi xohlagancha ochiladi. Yechim: test holati bazada emas, sahifadagi
  imzolangan tokenda — natija, xato, ko'rilgan savol, statistika va foizga hech narsa yozilmaydi (`tests/test_lesson_review.py` hamma jadvalni solishtiradi).
- Yangi material usullari: matn, rasm, chizma, jadval, formula, dastur kodi, kod muhiti, eslatma. Chizmani ekspert oddiy matn bilan yozadi, sayt o'zi chizadi.

## Manbalar

- Gemini: [hududlar](https://ai.google.dev/gemini-api/docs/available-regions), [narxlar](https://ai.google.dev/gemini-api/docs/pricing),
  [embedding](https://ai.google.dev/gemini-api/docs/embeddings), [shartlar](https://ai.google.dev/gemini-api/terms),
  [o'chirilgan modellar](https://ai.google.dev/gemini-api/docs/deprecations)
- Gemini limitlari (norasmiy): [imisofts](https://imisofts.com/blog/gemini-api-free-tier-limits/)
- [Groq limitlari](https://console.groq.com/docs/rate-limits) · [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- Azure: [tillar](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts),
  [narx](https://azure.microsoft.com/en-in/pricing/details/cognitive-services/speech-services)
- [Meta MMS litsenziyasi](https://huggingface.co/facebook/mms-tts-uzb-script_cyrillic) ·
  [halfvec](https://neon.com/blog/dont-use-vector-use-halvec-instead-and-save-50-of-your-storage-cost)
- Shaxsiy ma'lumotlar qonuni: [legal500](https://www.legal500.com/developments/thought-leadership/legislative-updates-in-the-field-of-artificial-intelligence-and-personal-data-regulation-uzbekistan/),
  [49 davlat ro'yxati](https://daryo.uz/ru/2026/08/05/uzbekistan-approves-list-of-49-countries-with-adequate-personal-data-protection/)

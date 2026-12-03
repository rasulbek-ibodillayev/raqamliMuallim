# raqamliMuallim — yangi chat uchun xulosa: frontend, tuzatish 01.12.1, «O'qituvchi rejimi» (2026-12-01)

Umumiy qoidalar, stek va AI xizmati holati — `docs/yangi-chat-xulosa.md` (uni AI xizmati sessiyasi yuritadi).
Bu fayl — asosiy ilova (`app/`) bo'yicha 2026-12-01–02 dagi ish. **Commitlar `3e5cba6` va `13999ae`, GitHub'ga push qilingan (2026-12-02).**
Commitga kirmagan: `.claude/launch.json` (vaqtinchalik sinov sozlamasi, ishchi nusxada), `ai_service/` va hujjatlardagi
AI sessiyasining qismlari (`backend-reja.md` 13b–13f qatorlari, `talablar-va-yechimlar.md` 13b bo'limlari), shu xulosa fayli.

## Sinov muhiti (hali ochiq)
- Nusxa baza `raqamli_sinov_tekshiruv` (`TEMPLATE raqamli`), sinov ma'lumoti `scripts/sinov_malumot.py qoshish` bilan yozilgan.
  Asosiy `raqamli` ga tegilmagan.
- Sayt nusxa baza bilan: http://localhost:5001 — `.claude/launch.json` dagi VAQTINCHALIK `raqamliMuallim-sinov`
  (PORT=5001, DATABASE_URL=nusxa). Commitdan oldin shu bo'lim olib tashlanadi.
- Akkauntlar: `app/cli.py` (DEMO_USERS; parol va maxfiy so'z — DEMO_PASSWORD, DEMO_SECRET). Qo'shimcha o'qituvchilar
  +998900000001 (yangi), …02 (hammasi o'zlashtirilgan), …03 (tugatilmagan oylik test) — parollari bir xil.
- Foydalanuvchi «frontend testini tugatdim» deganidan keyin: preview'ni to'xtatish →
  `docker exec raqamlimuallim-db-1 psql -U raqamli -d postgres -c "DROP DATABASE raqamli_sinov_tekshiruv"` → launch.json ni tiklash.
- `scripts/sinov_malumot.py` (commit qilinmaydi) moslashtirildi: urinishlar to'sig'i faqat `raqamli` bazasida; tugatilmagan
  xatolar testi progress tiklanishidan oldin (xatolar testi endi faqat o'zlashtirilgan mavzulardan).

## Tuzatish 01.12.1 (bajarildi)
1. Natijada filtr «Barcha / Xato / To'g'ri javoblar» (sonlari bilan) — `partials/answer_review.html`, hamma natija sahifalarida.
2. Natija ≥ 90% — «Qayta topshirish» yo'q: `views/test.py retry_url()` → None; `result.html`, `result_detail.html`, `plan.html`.
3. Oraliq sinov uchala mavzu o'zlashtirilmaguncha yopiq: `test_builder` navbat kelmasa `Unavailable` (avval «oxirgi 3 mavzu»
   bilan ochilardi); urinish o'z mavzulariga `settings_snapshot.topic_ids` bilan bog'lanadi (`plan._interim_attempts`);
   mavzu qayta o'zlashtirishga qaytsa sinov yana yopiq.
4. Attestatsiya sanasi faqat admin kiritadi (kodda shunday edi); maxfiylik matni tuzatildi; admin statistikasidagi
   «… attestatsiya sanasi belgilanmagan» bo'limi olib tashlandi (foydalanuvchi so'rovi).
5. Ekspert mavzularsiz qo'shiladi, faqat huquqlar: `experts.areas()` doim None (hammasi), formalar, ro'yxat ustuni va
   taklifnomadan mavzu olib tashlandi; `invites.make(name, contact, perms, actor_id)`. Ustunlar `areas` bazada qoldi, o'qilmaydi.

## «O'qituvchi rejimi» darsda (qaror va tafsilot — `docs/talablar-va-yechimlar.md` 12-bo'lim)
- Ovoz boshqaradi: matn va sarlavhalar harfma-harf o'qish tezligida (≈ 22 belgi/s) yoziladi, aytilayotgan so'z ajratiladi;
  SVG sxema qalam bilan chiziladi; kod qatorma-qator; jadval qatorma-qator; kichik mavzu oxirida pauza
  («Tushunarli bo'ldimi?» + AI tutor). Subtitr yo'q. Tepada «O'qituvchi rejimi» / «O'quvchi rejimi», pastda ←, pauza, →, tezlik.
- Ovoz — birlashgan variant (foydalanuvchi tanladi): qurilmadagi o'zbekcha ovoz (Web Speech; Edge'da bor, foydalanuvchi
  sinadi — ishlaydi) → bo'lmasa server ovozi (3-bosqich) → qurilma keshi. Ovoz yo'q bo'lsa — ovozsiz, vaqt bo'yicha.
  Ekspert o'z ovozini yozmaydi (rad etilgan).
- 1-bosqich (pilot) va 2-bosqich (ssenariy) bajarildi:
  - `app/static/js/teacher.js` — pleyer; `app/static/js/tm-script.js` — bo'laklash qoidasi (pleyer va muharrir uchun
    bitta), `rmTm.voice()`.
  - Ssenariy: `content_blocks.data.say` — har bo'lakka (gap / kod qatori / jadval qatori / chizma bosqichi / rasm, formula)
    ekspert izohi; bo'sh — avtomatik matn. Server tekshiruvi `content_editor._say` (≤ 600 belgi, ≤ 200 bo'lak).
  - Ekspert muharriri: har blok ostida «O'qituvchi rejimi ssenariysi» + «Tinglab ko'rish» (`expert/topics.html`,
    `content-editor.js`).
  - Yo'l-yo'lakay tuzatildi: faqat tayyor SVG li sxema bloki bo'lgan darsni muharrirda saqlab bo'lmasdi.
  - `sw.js` versiyasi `rm-v15` (teacher.js, tm-script.js keshda).
- **3-bosqich bajarildi (2026-12-02), asosiy ilovada:** `services/tts.py`, `POST /app/ovoz`, `GET /app/ovoz/<xesh>.<fmt>`,
  migratsiya `c5d2e8f1a703` (`audio_assets.used_at`; `raqamli` va nusxa bazaga qo'llandi), sozlama `tts_storage_mb`,
  limit `tts` 400/soat, `content_editor` blok o'zgarsa ovozini o'chiradi, pleyerda `engine.server` (`teacher.js voiceUrl,
  prefetch`), `sw.js` → `rm-v19` (ovoz fayllari SW'dan o'tmaydi). Testlar: `tests/test_tts.py` (Azure soxta).
  **Azure kaliti yo'q** — `.env` ga `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION` qo'shilgach haqiqiy ovoz bilan sinash kerak.
  Brauzerda soxta /ovoz javobi va yaratilgan WAV bilan tekshirildi: tanlash, oldindan yuklash, pauza/davom (o'sha joydan),
  bir vaqtda bitta ovoz, ovozni o'chirish, server ulanmaganda ovozsiz davom.
- Tuzatish 01.12.3 (bajarildi): dars davomida nazorat savoli — ekspert `quiz` bloki (muharrirda «Nazorat savoli»,
  `content_editor._quiz`) yoki avtomatik «tushib qolgan so'z» savoli (`teacher.js autoAsk`); karta `data-tm-ask`.
  «Darsdan chiqish»: tepada «← Chiqish», pastki panelda «Darsdan chiqish». `catalog`/`solutions`: faqat quiz bo'lgan kichik
  mavzu dars emas. Muharrirda `T` Alpine'ga berildi (ssenariy placeholderlari ilgari chiqmasdi). `sw.js` → `rm-v17`.
  Test: `test_expert_panel.test_teacher_mode_quiz`.
- Tuzatish 01.12.4 (bajarildi): vizual bloklar (jadval, rasm, chizma, formula, kod) ×1,7 sekin; oxirida karta
  «Tushunarli, davom et» / «Tushunmadim» (`data-tm-look`). «Tushunmadim» → `POST /app/dars/tushuntir {block, n}` →
  `services/ai_tutor.py` → AI xizmati `/v1/chat` (AI_SERVICE_URL/KEY `.env` da bor; `app/__init__.py` endi o'qiydi).
  Limit `explain` 30/soat. Testlar: `tests/test_lesson_explain.py`. `sw.js` → `rm-v18`.
  **AI xizmati ishlamayotgan edi (127.0.0.1:5100)** — brauzerda AI javobi soxta fetch bilan tekshirildi; haqiqiy javob
  `python -m ai_service ishga` bilan sinalishi kerak. 13d bilan kelishish: AI sessiyasiga aytish.
- Tuzatish 01.12.2 (bajarildi): pauzadan keyin qadam boshidan emas, to'xtagan joydan davom etadi (yozuv o'sha harfdan,
  ovoz o'sha so'zdan — `teacher.js hold()`, `speak(..., from)`); tezlik va ovozni o'chirish ham joyni saqlaydi; «←» qadamni
  yashirib qayta yozadi. Sarlavhadagi 🔊 endi faqat ovozni o'chirish/yoqish (`data-tm-mute`, `tm:muted`, `i-volume-off`),
  rejimni yoqmaydi. `sw.js` → `rm-v16`. Chrome'da o'zbekcha ovoz yo'q (Web Speech ro'yxatida `uz` yo'q) — yechim 3-bosqich.

## 2026-12-02 kechki tuzatishlar (2-commit)
- Natijalar, xatolar analitikasi, testlar sahifalarida har element alohida karta (`.card-list`); xato savoli bosilsa — o'z
  darsiga (`#k<kichik mavzu>`), `lesson.js keepAnchor` rasm yuklanganda ham joyni saqlaydi.
- Test oynasi va natija sahifasi pastida «Testdan chiqish» (dars/mavzu testidan — o'sha darsga: `views/test.exit_url`).
- Yangi dars, mavzu «qayta o'zlashtirish»ga qaytsa va «Qayta o'zlashtirish» havolalari (`?qayta=<natija>`) — rejim so'raladi
  («O'qituvchi rejimi» / «O'quvchi rejimi»; «Matnli rejim» nomi o'zgardi), tanlovgacha mazmun yashirin (`tm-veil`).
- «E'tiroz bildirish» faqat xato/qisman/javobsiz savolda. Moslashtirishda 3 tasi tanlansa 4-si o'zi qo'yiladi.
- Yakuniy diagnostika va oraliq sinov: barcha mavzular o'zlashtirilmaguncha yopiq; oraliq sinov faqat ≥ 70% bilan o'tilgan,
  past bo'lsa qayta o'zlashtirilgach qayta topshiriladi (`plan._interim_attempts` savollar mavzusi bo'yicha bog'laydi).
- Kunlik test: joriy mavzu ostida; bajarilsa yoki «Rad etish» bosilsa ertagacha rejada yo'q (`users.daily_skip_on`,
  migratsiya `d8a3f6c2b915`, `raqamli` va nusxa bazaga qo'llangan).
- Javob yoziladigan savollar (talablar 13-bo'lim, `services/typed_answer.py`): o'quv testlarida qisqa javobli bitta javobli
  savol variantlarsiz; attestatsiya testi variantli; ekspert «avto/ha/yo'q» va qo'shimcha yozilishlar.
- Shrift: interfeys Inter (endi kirill ham), dars matni/sarlavhalar/tutor javobi Source Serif 4 (`fonts-ui.css`,
  `fonts-serif.css`, `scripts/vendor_fonts.py ui serif`). `sw.js` → `rm-v20`.
- Azure: kalit `.env` da (swedencentral, F0). **Foydalanuvchi qoidasi: darslar yakunlanib tasdiqlanmaguncha ovoz yaratilmaydi**
  — admin sozlamasi «Darsda server ovozi» (`tts_on`) = 0; foydalanuvchi aytganda 1 qilinadi (xohlasa oldindan yaratish).

## Testlar
- 2026-12-02 to'liq ishga tushirish (tarjimalardan keyin, hamma o'zgarishlar bilan): **1323 passed**.
- Avvalgi to'liq ishga tushirish (tuzatish 01.12.1 dan keyin): 1304 passed. Keyingi o'zgarishlarda tegishli modullar o'tdi
  (test_catalog, test_expert_panel, test_page_quality, test_screens, test_offline, test_i18n, test_content_import,
  test_expert_bank). Commitdan oldin to'liq to'plamni bir marta ishga tushirish kerak.
- Yangi testlar: `test_plan.test_interim_locked_until_group_mastered`, `test_expert_panel.test_teacher_mode_scenario`,
  `test_expert_panel.test_expert_works_on_all_topics` va boshqalar.

## Qolgan ishlar
- ✅ 2026-12-02: shu ishdagi 64 ta yangi matn en/ru ga qo'lda tarjima qilindi (`core_en.py`, `ru_core.py` oxiridagi
  `update` bloklari), kataloglar `scripts/translate.py --extract` bilan yangilandi (ru 28%, en 31% — qolgani eski, tarjimonga).
- Darslar tasdiqlangach: `tts_on` = 1 va server ovozini haqiqiy Azure bilan sinash (kalit bor, hali bitta ham so'rov
  yuborilmagan). AI xizmati ishga tushirilib «Tushunmadim» javobini sinash.
- Commit (foydalanuvchi aytganda), oldin launch.json ni tiklash; `scripts/sinov_malumot.py`, `zaxira/` commit qilinmaydi.
- Frontend sinovi tugagach — nusxa bazani o'chirish (yuqoridagi tartib).

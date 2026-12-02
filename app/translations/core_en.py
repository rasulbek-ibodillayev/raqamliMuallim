"""Interfeys asosiy qismining inglizcha tarjimasi (menyu, kirish, tugmalar, yangi bo'limlar).

scripts/translate.py shu lug'atni en/LC_MESSAGES/messages.po ga yozadi; qolgan satrlarni tarjima xizmati
(RM_TRANSLATE_URL) bilan avtomatik to'ldiradi. Tarjima bo'lmagan satr o'zbekcha ko'rinadi.
"""

EN = {
    # Menyu va qobiq
    "Bosh sahifa": "Home", "O‘quv reja": "Study plan", "Natijalarim": "My results", "O‘qish": "Learning",
    "AI tutor": "AI tutor", "Eslatmalar": "Notes", "Muhokamalar": "Discussions", "Test va natijalar": "Tests and results",
    "Testlar": "Tests", "Xatolar analitikasi": "Error analytics", "E’tirozlarim": "My appeals", "Sertifikatlarim": "My certificates",
    "Reja": "Plan", "Yana": "More", "Profil": "Profile", "Yordam": "Help", "Chiqish": "Log out", "Asosiy menyu": "Main menu",
    "Menyuni ochish": "Open menu", "Menyuni yopish": "Close menu", "Bildirishnomalar": "Notifications",
    "Qidirish (Ctrl+K)": "Search (Ctrl+K)", "Mavzu rangini almashtirish": "Toggle theme", "Pastki menyu": "Bottom menu",
    "Interfeys tili": "Interface language", "O‘zbek, rus va ingliz tillari": "Uzbek, Russian and English", "Asosiy kontentga o‘tish": "Skip to main content", "raqamliMuallim": "raqamliMuallim",
    "Attestatsiyagacha": "Until attestation", "kun": "days", "Hech narsa topilmadi.": "Nothing found.",
    "Mavzu, bo‘lim yoki eslatmani qidiring…": "Search topics, sections or notes…", "Qidiruv": "Search",
    "Ekspert paneli": "Expert panel", "Admin paneli": "Admin panel", "Savollar banki": "Question bank",
    "Mavzular va darslar": "Topics and lessons", "E’tirozlar": "Appeals", "Statistika": "Statistics",
    "Foydalanuvchilar": "Users", "Ekspertlar": "Experts", "Sozlamalar": "Settings",

    # Umumiy tugmalar
    "Saqlash": "Save", "Bekor qilish": "Cancel", "Tasdiqlash": "Confirm", "Yopish": "Close", "Orqaga": "Back",
    "O‘chirish": "Delete", "Tahrirlash": "Edit", "Ko‘rish": "View", "Boshlash": "Start", "Davom ettirish": "Continue",
    "Keyingisi": "Next", "To‘xtatish": "Pause", "Yuborish": "Send", "Kod yuborish": "Send code", "Qayta yuborish": "Resend",
    "Ko‘rsatish": "Show", "Yashirish": "Hide", "Tanlang": "Select", "Hammasi": "All", "Keyinroq": "Later",

    # Kirish va ro'yxatdan o'tish
    "Kirish": "Log in", "Parol": "Password", "Parolni takrorlang": "Repeat password", "Parolni tiklash": "Reset password",
    "Yangi parol": "New password", "Joriy parol": "Current password", "Parolni saqlash": "Save password",
    "Ism": "First name", "Familiya": "Last name", "Oxirgi qadam": "Last step", "Ro‘yxatdan o‘tish": "Sign up",
    "Maxfiy so‘z": "Secret word", "Boshqa usul": "Another way", "Tasdiqlash kodi": "Verification code",
    "Telefon raqam yoki email": "Phone number or email", "Email manzil": "Email address",
    "Email orqali tasdiqlash": "Confirm via email", "Raqamni tasdiqlang": "Confirm your number",
    "Telegram botni ochish": "Open Telegram bot", "Telegram botni oching": "Open the Telegram bot",
    "Kodni qayta yuborish": "Resend code", "Kod amal qiladi:": "Code valid for:", "Kod tasdiqlandi": "Code confirmed",
    "Ismingiz sertifikatda shunday yoziladi.": "Your name will appear on the certificate like this.",
    "Kamida 8 ta belgi, harf va raqam": "At least 8 characters, letters and digits",
    "Bu raqam orqali ro‘yxatdan o‘tilmagan. Raqamni tekshiring yoki email orqali tiklang":
        "No account is registered with this number. Check the number or reset via email",
    "Kodning amal qilish muddati (5 daqiqa) tugadi. Yangi kod so‘rang.": "The code has expired (5 minutes). Request a new code.",

    # Sertifikat
    "Sertifikatni tekshirish": "Verify certificate", "Sertifikat haqiqiy.": "The certificate is valid.",
    "Sertifikat muddati o‘tgan.": "The certificate has expired.", "05.01.2026 dan boshlab amal qilmaydi.": "Not valid since 05.01.2026.",
    "Sabab:": "Reason:", "sertifikat berilgan kundan boshlab 3 yil amal qiladi (berilgan sana: 05.01.2023).":
        "a certificate is valid for 3 years from the issue date (issued: 05.01.2023).",

    # Bosh sahifa
    "Salom,": "Hello,", "Attestatsiya": "Attestation", "kun qoldi": "days left", "Darsni davom ettirish": "Continue the lesson",
    "Keyingi mavzu": "Next topic", "Majburiy nazorat testini boshlash": "Start the mandatory control test",
    "Attestatsiyaga tayyorlik": "Attestation readiness", "Xato qilayotgan mavzularingiz": "Topics you make mistakes in",
    "Oldingi testlaringiz bo‘yicha xatolik foizi": "Error rate based on your previous tests", "daqiqa": "minutes", "daq": "min",
    "Bugun kichik qadam — ertaga katta natija.": "A small step today — a big result tomorrow.",
    "Har bir to‘g‘ri javob sizni maqsadga yaqinlashtiradi.": "Every correct answer brings you closer to your goal.",
    "Bilim — eng ishonchli sarmoya.": "Knowledge is the most reliable investment.",
    "Xato qilish — o‘rganishning bir qismi.": "Making mistakes is part of learning.",
    "Izchillik iqtidordan kuchliroq.": "Consistency beats talent.",
    "Bugun o‘rgangan narsangiz ertangi darsingizni boyitadi.": "What you learn today enriches tomorrow’s lesson.",
    "Oz-ozdan, lekin har kuni.": "Little by little, but every day.",
    "Siz uddalaysiz — attestatsiya yaqin!": "You can do it — attestation is near!",

    # O'quv reja
    "O‘zlashtirish holati": "Mastery status", "Hozirgi mavzu": "Current topic", "Qayta o‘zlashtirish": "Relearn",
    "Qayta o‘zlashtirish tavsiya etiladi": "Relearning is recommended", "Majburiy": "Mandatory", "Ixtiyoriy": "Optional",
    "O‘zlashtirilmagan": "Not mastered", "O‘rganilmoqda": "In progress", "Qayta o‘zlashtirish kerak": "Needs relearning",
    "O‘zlashtirilgan": "Mastered", "Mustahkam": "Solid",

    # Testlar va natijalar
    "Testni boshlash": "Start a test", "Attestatsiya testi": "Attestation test", "Haftalik test": "Weekly test",
    "Ixtiyoriy test": "Optional test", "Test turlari haqida": "About test types", "Savollar va javoblar": "Questions and answers",
    "Testni qayta topshirish": "Retake the test", "Qayta topshirish": "Retake", "Sizning javobingiz": "Your answer",
    "To‘g‘ri javob": "Correct answer", "To‘g‘ri": "Correct", "Xato": "Wrong", "Javobsiz": "Unanswered",
    "Xatolar ustida ishlash": "Work on mistakes", "Xatolaringizga o‘xshash testlar bajarish": "Practice tests similar to your mistakes",
    "Testga o‘tish": "Go to test", "Nechta test ishlaysiz?": "How many questions?",
    "Mavzular bo‘yicha o‘zlashtirish": "Mastery by topic", "Tavsiya": "Recommendation",
    "E’tirozni o‘chirish": "Delete appeal", "E’tiroz o‘chirildi": "Appeal deleted",

    # Dam olish
    "Ko‘zlaringizga dam bering": "Give your eyes a rest", "5 daqiqa dam olish": "Take a 5-minute break",
    "Tanaffus": "Break", "Majburiy tanaffus": "Mandatory break",
    "Siz tizimdan 45 daqiqa foydalandingiz. Endi 5 daqiqa davomida ko‘zlaringizga dam bering: kamida 20 soniya davomida taxminan 6 metr uzoqlikdagi narsaga qarang. Bu ko‘z mushaklarini bo‘shashtiradi va ko‘z charchashi, qurishi hamda bosh og‘rig‘ining oldini oladi.":
        "You have been using the system for 45 minutes. Now rest your eyes for 5 minutes: look at something about 6 metres away for at least 20 seconds. This relaxes the eye muscles and prevents eye strain, dryness and headaches.",

    # Ekspert
    "Tekshiruv navbati": "Review queue", "Savol yaratish": "Create question", "Savol qo‘shish": "Add question",
    "Rad etish": "Reject", "Mavzu yaratish": "Create topic", "Dars qo‘shish": "Add lesson", "Havola biriktirish": "Attach link",
    "Mavzu": "Topic", "Dars": "Lesson", "Qiyinlik darajasi": "Difficulty", "Savol turi": "Question type", "Savol formati": "Question format",
    "Savol matni": "Question text", "Oson": "Easy", "O‘rta": "Medium", "Qiyin": "Hard",
}

# JS (core.js → rmT) va Alpine ifodalaridagi matnlar
EN.update({
    "Saqlanmoqda…": "Saving…", "Qurilmada saqlandi": "Saved on device", "Saqlandi": "Saved", "Saqlanmadi": "Not saved",
    "Server javobini o‘qib bo‘lmadi": "Could not read the server response", "Xatolarni tuzating": "Please fix the errors",
    "Internetga ulanib bo‘lmadi. Ulanishni tekshirib, qayta yuboring.": "No internet connection. Check your connection and try again.",
    "Internetga ulanib bo‘lmadi": "No internet connection",
    "Brauzer menyusidan «Ilovani o‘rnatish»ni tanlang": "Choose “Install app” from the browser menu",
    "Bu namunaviy javob. Backend ulanganda AI tutor «%(q)s» savoliga darslik asosida javob beradi.": "This is a sample answer. Once the server is connected, the AI tutor will answer “%(q)s” based on the textbook.",
    "Bo‘limlar": "Sections", "Mavzular": "Topics", "Eslatmalar": "Notes", "Nusxalandi": "Copied",
    "So‘nggi o‘qigan joyingiz:": "You stopped at:", "Boshidan": "From the start",
    "Belgilangan matn": "Selected text", "Eslatmaga saqlash": "Save to notes", "AI’dan so‘rash": "Ask AI",
    "Umumiy": "General", "Bugun": "Today", "Eslatmalarga saqlandi": "Saved to notes",
    "Tushuntirib bering: «%(t)s»": "Explain: “%(t)s”", "Tanaffus tugadi. Davom etamiz!": "Break is over. Let’s continue!",
    "Parolni yashirish": "Hide password", "Parolni ko‘rsatish": "Show password",
    "Yo‘riqnomani yopish": "Close instructions", "Qanday o‘rnatiladi?": "How to install?", "O‘rnatish": "Install",
    "-savol": " question", "javob berilgan": "answered", "Izoh (ixtiyoriy)": "Comment (optional)", "Izoh": "Comment",
    "Nima uchun shunday deb hisoblaysiz?": "Why do you think so?",
    "Havola nusxalandi ✓": "Link copied ✓", "Havolani ulashish": "Share link",
    "Sertifikatni tekshirish uchun QR-kod": "QR code to verify the certificate", "Muhr": "Seal",
    "Fikringizni yozing…": "Write your comment…", "Fikringiz": "Your comment", "Pauza": "Pause", "Ijro": "Play",
    "Hech narsa topilmadi": "Nothing found", "Hali eslatma yo‘q": "No notes yet",
    "Eslatmani tahrirlash": "Edit note", "Yangi eslatma": "New note",
    "Kod blokini olib tashlash": "Remove code block", "Kod bloki qo‘shish": "Add code block",
    "Eslab qolmoqchi bo‘lgan narsangizni yozing…": "Write down what you want to remember…", "Kod": "Code",
    "Safari: Ulashish → Bosh ekranga qo‘shish": "Safari: Share → Add to Home Screen",
    "Bosh ekrandan ochiladi, oflayn ishlaydi": "Opens from the home screen, works offline",
    "AI tutorga savol bering…": "Ask the AI tutor…", "Ekspert xulosasi": "Expert conclusion",
    "Xulosa barcha e’tiroz bildirganlarga yuboriladi…": "The conclusion will be sent to everyone who appealed…",
    "Informatika o‘qituvchilarini attestatsiyaga moslashuvchan tayyorlash platformasi": "Adaptive certification prep platform for computer science teachers",
    "Muhokama": "Discussion", "AI tutor": "AI tutor", "Yuklanmoqda…": "Loading…",
    "Profil va sozlamalar": "Profile and settings", "Ixtiyoriy test": "Optional test", "Diagnostika": "Diagnostics",
})

# Xato sahifalari (errors/error.html)
EN.update({
    "Sahifa muddati o‘tdi": "Page expired",
    "Xavfsizlik uchun forma eskirdi yoki so‘rov noto‘g‘ri. Sahifani yangilab, qayta yuboring.": "For security, the form has expired or the request is invalid. Refresh the page and submit again.",
    "Sahifa topilmadi": "Page not found",
    "Havola eskirgan yoki manzilda xato bor. Bosh sahifadan kerakli bo‘limni toping.": "The link is outdated or the address is wrong. Find the section you need from the home page.",
    "Bu sahifaga ruxsat yo‘q": "You don’t have access to this page",
    "Sahifa boshqa rol (ekspert yoki administrator) uchun. Boshqa akkaunt bilan kirib ko‘ring.": "This page is for another role (expert or administrator). Try signing in with a different account.",
    "Nimadir noto‘g‘ri ketdi": "Something went wrong",
    "Xato bizning tomonda. Javoblaringiz va progress saqlangan. Bir daqiqadan keyin qayta urinib ko‘ring.": "The error is on our side. Your answers and progress are saved. Please try again in a minute.",
})

# Ekspert taklifnomasi, ekspert va admin profili
EN.update({
    'Ekspert (metodist)': 'Expert (methodologist)',
    'Administrator': 'Administrator',
    'Nusxalab oling:': 'Copy this:',
    'Javob kutayotgan taklifnomalar': 'Pending invitations',
    'Telegram orqali': 'via Telegram',
    'Email orqali': 'via email',
    'yuborildi:': 'sent:',
    'Havolani nusxalash': 'Copy link',
    'Ekspert qo‘shish': 'Add expert',
    'Faoliyatini to‘xtatish': 'Suspend',
    'Faollashtirish': 'Activate',
    'Ism va familiya': 'First and last name',
    'Telefon yoki email (login)': 'Phone or email (login)',
    'Taklif havolasi shu raqamga ulangan Telegram orqali yuboriladi. Ekspert havolani ochib, parolni o‘zi o‘rnatadi.': 'The invitation link will be sent via the Telegram account linked to this number. The expert opens it and sets their own password.',
    'Taklif havolasi shu emailga xat bilan yuboriladi. Ekspert havolani ochib, parolni o‘zi o‘rnatadi.': 'The invitation link will be emailed to this address. The expert opens it and sets their own password.',
    'Ekspert shu telefon raqam yoki email bilan tizimga kiradi. Taklif havolasi shu manzilga yuboriladi.': 'The expert will sign in with this phone number or email. The invitation link is sent there.',
    'Qo‘shish va taklif yuborish': 'Add and send invitation',
    'Admin': 'Admin',
    'Ekspert': 'Expert',
    'Akkaunt': 'Account',
    'Ekspert taklifnomasi': 'Expert invitation',
    'Ekspert sifatida taklif qilindingiz': 'You’ve been invited as an expert',
    'Akkauntingizni faollashtirish uchun parol o‘rnating. Parolni faqat siz bilasiz — administrator uni ko‘rmaydi.': 'Set a password to activate your account. Only you know it — the administrator can’t see it.',
    'Login': 'Login',
    'Kamida 8 ta belgi, harf va raqam aralash bo‘lsin.': 'At least 8 characters, letters and numbers.',
    'Telefon yoki emailingizga kira olmasangiz, akkauntni shu so‘z orqali tiklaysiz. Katta-kichik harf farqlanmaydi.': 'If you lose access to your phone or email, you can recover the account with this word. Not case-sensitive.',
    'Akkauntni faollashtirish': 'Activate account',
    'Havola 72 soat amal qiladi va faqat bir marta ishlatiladi.': 'The link is valid for 72 hours and can be used once.',
    'Akkaunt allaqachon faollashtirilgan': 'Account already activated',
    'Taklif havolasining muddati o‘tgan': 'The invitation link has expired',
    'Taklif havolasi yaroqsiz': 'The invitation link is invalid',
    'Bu havola orqali parol o‘rnatilgan. Telefon raqam yoki email va parolingiz bilan kiring.': 'A password has already been set with this link. Sign in with your phone or email and password.',
    'Havola 72 soat amal qiladi. Administratordan taklifnomani qayta yuborishni so‘rang.': 'The link is valid for 72 hours. Ask the administrator to resend the invitation.',
    'Havola to‘liq nusxalanmagan yoki bekor qilingan. Xabardagi havolani qayta oching yoki administratorga murojaat qiling.': 'The link is incomplete or has been revoked. Open the link from the message again or contact the administrator.',
    'Kirish sahifasi': 'Sign-in page',
    'Ekspert paneli': 'Expert panel',
    'Admin paneli': 'Admin panel',
    'Profil': 'Profile',
    'Shaxsiy ma’lumotlar': 'Personal details',
    'Parolni o‘zgartirish': 'Change password',
    'Yangi parolni takrorlang': 'Repeat new password',
    'Joriy parolni unutdingizmi?': 'Forgot your current password?',
    'Parolni yangilash': 'Update password',
    'Parolni unutsangiz: kirish sahifasidagi «Parolni unutdingizmi?» orqali telefon (Telegram) yoki emailga kelgan kod bilan yangi parol o‘rnatasiz.': 'If you forget your password: on the sign-in page use “Forgot password?” and set a new one with a code sent to Telegram or email.',
    'Taklif havolasi Telegram orqali %(c)s raqamiga yuborildi. Havola 72 soat amal qiladi': 'Invitation link sent via Telegram to %(c)s. Valid for 72 hours',
    'Taklif havolasi %(c)s manziliga yuborildi. Havola 72 soat amal qiladi': 'Invitation link sent to %(c)s. Valid for 72 hours',
    'Bu telefon yoki email bilan ekspert allaqachon bor': 'An expert with this phone or email already exists',
    'Taklifnoma bekor qilindi. Eski havola endi ishlamaydi': 'Invitation cancelled. The old link no longer works',
    'Shartlarga rozilik bildiring': 'Please accept the terms',
    'Akkauntingiz yaratildi. Xush kelibsiz, %(name)s!': 'Your account has been created. Welcome, %(name)s!',
    # 12: email
    'Bu xat avtomatik yuborildi, unga javob yozmang.': 'This email was sent automatically, please do not reply.',
    'Tasdiqlash kodi: %(c)s': 'Verification code: %(c)s',
    'Tasdiqlash kodi: %(c)s\n\nKod %(m)s daqiqa amal qiladi. Uni hech kimga aytmang.\nKodni siz so‘ramagan bo‘lsangiz, bu xatga e’tibor bermang.': 'Verification code: %(c)s\n\nThe code is valid for %(m)s minutes. Do not share it with anyone.\nIf you did not request a code, please ignore this email.',
    'raqamliMuallim: ekspert sifatida taklif': 'raqamliMuallim: expert invitation',
    'Assalomu alaykum, %(n)s!\n\nSiz raqamliMuallim platformasiga ekspert sifatida taklif qilindingiz.\nParol o‘rnatish uchun havola (72 soat amal qiladi):\n%(l)s': 'Hello, %(n)s!\n\nYou have been invited to the raqamliMuallim platform as an expert.\nLink to set your password (valid for 72 hours):\n%(l)s',
    'Taklifnoma %(c)s manziliga yuborildi: havola 72 soat amal qiladi': 'Invitation sent to %(c)s: the link is valid for 72 hours',
    'Email orqali ham yuboriladi ·': 'Also sent by email ·',
    # 10b: faol bo'lmagan akkauntlar
    'Akkauntingiz o‘chirilishi mumkin': 'Your account may be deleted',
    'Assalomu alaykum, %(n)s!\n\nSiz raqamliMuallim platformasiga 6 oyga yaqin kirmadingiz. %(d)s gacha kirmasangiz, akkauntingiz va barcha ma’lumotlaringiz (natijalar, konspektlar, progress) butunlay o‘chiriladi. Sertifikatlaringiz saqlanib qoladi.\n\nAkkauntni saqlab qolish uchun bir marta kiring:\n%(l)s': 'Hello, %(n)s!\n\nYou have not signed in to raqamliMuallim for almost 6 months. If you do not sign in by %(d)s, your account and all your data (results, notes, progress) will be permanently deleted. Your certificates will be kept.\n\nTo keep your account, just sign in once:\n%(l)s',
    '6 oy kirilmagani uchun o‘chirildi': 'deleted after 6 months of inactivity',
})

# Tuzatish 01.12.1–01.12.4 va «O'qituvchi rejimi» (2026-12-02)
EN.update({
    'Ssenariy juda uzun: %(n)s tadan ko‘p bo‘lak': 'Script is too long: more than %(n)s parts',
    'Nazorat savoli matnini yozing': 'Enter the check question text',
    'Nazorat savolida %(a)s–%(b)s ta variant bo‘lsin': 'A check question needs %(a)s–%(b)s options',
    'Nazorat savoli variantlari takrorlanmasin': 'Check question options must not repeat',
    'Nazorat savolining to‘g‘ri javobini belgilang': 'Mark the correct answer of the check question',
    'Ovoz ombori': 'Voice storage',
    'Darsdagi server ovozi fayllari uchun joy; to‘lsa eng uzoq tinglanmagan ovozlar o‘chiriladi va kerak bo‘lganda qayta yaratiladi': 'Space for server lesson audio; when full, the least recently played audio is removed and recreated when needed',
    'MB': 'MB',
    'Oraliq sinov navbati hali kelmagan — avval mavzularni o‘zlashtiring': 'The interim test is not available yet — master the topics first',
    'Kod namunasi': 'Code example',
    'Shu qism tugadi. Tushunarli bo‘ldimi?': 'This part is over. Was it clear?',
    'Dars tugadi. Endi dars testini topshirishingiz mumkin.': 'The lesson is over. You can now take the lesson test.',
    'Bu qurilmada o‘zbekcha ovoz topilmadi — dars ovozsiz ko‘rsatiladi. Ovoz Microsoft Edge brauzerida bor': 'No Uzbek voice on this device — the lesson is shown without sound. Microsoft Edge has the voice',
    'Ekspert barcha mavzular bo‘yicha ishlaydi — faqat nima qila olishini belgilang.': 'Experts work on all topics — just choose what they can do.',
    'AI va ovoz': 'AI and voice',
    'Server ovozi:': 'Server voice:',
    'ulangan': 'connected',
    'ulanmagan (AZURE_SPEECH_KEY)': 'not connected (AZURE_SPEECH_KEY)',
    '%(n)s ta ovoz, %(mb)s MB': '%(n)s audio files, %(mb)s MB',
    'viloyat va tuman.': 'region and district.',
    'Administrator kiritadi:': 'Entered by the administrator:',
    'attestatsiya sanasi (o‘qituvchi uni o‘zgartira olmaydi).': 'attestation date (teachers cannot change it).',
    'O‘qituvchi rejimida dars shu joyda to‘xtaydi va o‘quvchidan so‘raladi: diqqat bilan tinglayotganini tekshirish uchun. Javob saqlanmaydi, testlar bankiga kirmaydi, o‘quvchi rejimida ko‘rinmaydi.': 'In teacher mode the lesson pauses here and asks a question to check attention. The answer is not saved, is not added to the test bank and is not shown in student mode.',
    'Savol: masalan, funksiya qaysi so‘z bilan e’lon qilinadi?': 'Question: e.g., which keyword declares a function?',
    'Doiracha — to‘g‘ri javob. Ekranda variantlar aralashtirib ko‘rsatiladi.': 'The circle marks the correct answer. Options are shuffled on screen.',
    'O‘qituvchi rejimi ssenariysi': 'Teacher mode script',
    'Har bo‘lak ekranda chiqayotganda o‘qituvchi aytadigan matn. Bo‘sh qoldirilsa — avtomatik: gapning o‘zi, jadval katakchalari, rasm tavsifi; kod qatori ovozsiz yoziladi.': 'What the teacher says while each part appears. If empty — automatic: the sentence itself, the table cells, the image description; code lines are typed silently.',
    'Chizma shu bosqichlarga teng bo‘linib chiziladi; har bosqich chizilayotganda izohi aytiladi. Bosqich yo‘q bo‘lsa — chizma tavsifi o‘qiladi.': "The diagram is drawn split evenly into these stages; each stage's note is spoken while it is drawn. With no stages, the diagram description is read.",
    'Bosqichni o‘chirish': 'Remove stage',
    'Bosqich qo‘shish': 'Add stage',
    'Tinglab ko‘rish': 'Listen',
    'Javoblarni saralash': 'Filter answers',
    'Barcha javoblar': 'All answers',
    'Xato javoblar': 'Wrong answers',
    'To‘g‘ri javoblar': 'Correct answers',
    'Xato javob yo‘q — barchasi to‘g‘ri.': 'No wrong answers — all correct.',
    'To‘g‘ri javob yo‘q.': 'No correct answers.',
    'Darsdan chiqish': 'Leave lesson',
    'O‘qituvchi rejimi': 'Teacher mode',
    'O‘quvchi rejimi': 'Student mode',
    'Ovozni o‘chirish': 'Mute',
    'Tushunarli bo‘ldimi?': 'Was it clear?',
    'Savolingiz bo‘lsa, AI tutordan so‘rang. Keyin dars testini topshirish yoki davom etish mumkin.': 'If you have a question, ask the AI tutor. Then take the lesson test or continue.',
    'Shoshilmang: diqqat bilan ko‘rib chiqing': 'Take your time: look carefully',
    'AI tutor boshqacha tushuntiradi': 'The AI tutor explains it differently',
    'Tushunarli, davom et': 'Got it, continue',
    'Tushunmadim': "I didn't get it",
    'AI tutor bilan suhbat': 'Chat with the AI tutor',
    'Oldingi qadam': 'Previous step',
    'Keyingi qadam': 'Next step',
    'Tezlik': 'Speed',
    'Nazorat savoli': 'Check question',
    'ovozsiz': 'silent',
    'Chizma bosqichi': 'Diagram stage',
    '{n} ta izoh hech qaysi bo‘lakka to‘g‘ri kelmaydi (matn qisqargan) — tekshirib, o‘chiring': '{n} notes match no part (the text got shorter) — check and remove them',
    'Bu brauzerda o‘zbekcha ovoz yo‘q. Microsoft Edge’da tinglab ko‘ring': 'This browser has no Uzbek voice. Listen in Microsoft Edge',
    'Variant': 'Option',
    'So‘rov noto‘g‘ri': 'Invalid request',
    'Blok topilmadi': 'Block not found',
    '«%(t)s» darsidagi %(k)sni boshqacha tushuntiring': 'Explain the %(k)s in the lesson «%(t)s» differently',
    'Bir soatda juda ko‘p so‘raldi. %(t)s keyin urinib ko‘ring': 'Too many requests this hour. Try again in %(t)s',
    'AI tutor hozir ulanmagan': 'The AI tutor is not connected right now',
    'AI tutor hozir band': 'The AI tutor is busy right now',
    'AI tutor javob bera olmadi': 'The AI tutor could not answer',
    'AI tutor sahifasida so‘rab ko‘ring': 'Ask on the AI tutor page',
})

# Tuzatish 02.12: test oynasidan chiqish, xatodan darsga
EN.update({
    'Testdan chiqish': 'Leave test',
    'Javoblar saqlanadi, testni keyin davom ettirasiz': 'Your answers are saved; continue the test later',
    'Shu savol tegishli darsni ochish': 'Open the lesson this question belongs to',
})

# Yangi darsda rejim tanlash (2026-12-02)
EN.update({
    'Darsni qaysi rejimda o‘qiysiz?': 'How would you like to study this lesson?',
    'Rejimni tepadagi tugma bilan istalgan payt almashtirishingiz mumkin.': 'You can switch modes any time with the button at the top.',
    'Dars ovoz bilan tushuntiriladi: matn yozib boriladi, sxemalar chiziladi, oraliqda savol beriladi.': 'The lesson is explained by voice: text is typed out, diagrams are drawn, questions come along the way.',
    'Darsni o‘zingiz o‘qiysiz: butun matn birdaniga ochiq.': 'You read the lesson yourself: all the text is shown at once.',
})

# Oraliq sinov qayta topshiriladi (2026-12-02)
EN.update({
    'Oldingi natija %(p)s%% — qayta topshiring. Topshirilmaguncha keyingi mavzu ochilmaydi': 'Previous result %(p)s%% — take it again. The next topic stays locked until you pass',
})

# Kunlik testni rad etish (2026-12-02)
EN.update({
    'Bugungi kunlik test rad etildi. Ertaga yangisi chiqadi': "Today's daily test was skipped. A new one appears tomorrow",
    'Bugungisi rad etildi · ertaga yangisi': 'Skipped today · new one tomorrow',
    'Bugungi kunlik test rad etilsinmi? Ertaga yangisi chiqadi.': "Skip today's daily test? A new one appears tomorrow.",
    'Rad etish': 'Skip',
})

# Javob yoziladigan savollar (2026-12-02)
EN.update({
    'O‘quv testlarida javob yoziladi': 'Typed answer in learning tests',
    'Avto': 'Auto',
    'Ha, har doim': 'Yes, always',
    'Yo‘q, variantli': 'No, multiple choice',
    'Qo‘shimcha to‘g‘ri yozilishlar, vergul bilan: DNS, Domain Name System': 'Other accepted spellings, comma separated: DNS, Domain Name System',
    'Qo‘shimcha to‘g‘ri yozilishlar': 'Other accepted spellings',
    'Avto: to‘g‘ri javob son yoki 1–2 so‘zli qisqa matn bo‘lsa, o‘quv testlarida variantlarsiz beriladi — o‘quvchi javobni yozadi. «Quyidagilardan qaysi biri» kabi savollar va ikki variantli savollar variantli qoladi. Attestatsiya testida doim variantli.': 'Auto: if the correct answer is a number or a short 1–2 word text, learning tests show the question without options — the learner types the answer. Questions like «which of the following» and two-option questions keep their options. The attestation test always shows options.',
})

# Server ovozi admin yoqqach (2026-12-02)
EN.update({
    'Darsda server ovozi': 'Server voice in lessons',
    '0 — o‘chiq, 1 — yoqilgan. Darslar yakunlanib tasdiqlangach yoqing: ovoz o‘quvchi darsni o‘qituvchi rejimida tinglaganda yaratiladi va Azure limitidan sarflanadi': '0 — off, 1 — on. Turn on once lessons are finished and approved: audio is created when a learner plays a lesson in teacher mode and uses the Azure quota',
    'yoqilgan': 'on',
    'kalit bor, o‘chiq — darslar tayyor bo‘lgach «Darsda server ovozi»ni 1 qiling': 'key present, off — set «Server voice in lessons» to 1 once lessons are ready',
})

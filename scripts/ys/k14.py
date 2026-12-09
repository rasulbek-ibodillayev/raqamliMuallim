"""Kurs 14-darsi: axborot xavfsizligi tushunchalari, MS Access (so'rov qatorlari, menyular, kalitlar, turlar).
Variantlari harfsiz savollarda variantlar qo'lda ro'yxat qilindi (qisqa bo'lganlari); jadval rasmli SQL savollari va kesilgan
variantli savollar olinmagan."""
from ys_yordam import K

# --- Xavfsizlik ---
K(317, "11.1.02", 1, "easy", "Ruxsatsiz ma’lumot yig‘uvchi va zarar keltiruvchi dasturlar umumiy nomi — malware.")
K(318, "11.1.01", 2, "easy", "Ruxsatsiz kirib, tizimga zarar yetkazish — xakerlik (xaking).")
K(319, "11.1.03", 1, "easy", "Barmoq izi, yuz, ko‘z qorachig‘i kabi o‘zgarmas belgilar — biometrik ma’lumotlar.")
K(320, "11.1.06", 2, "medium", "Raqamli sertifikat — kalitlar juftligi; raqamli imzo va shifrlangan «konvert» uchun.")
K(322, "11.1.05", 2, "medium", "SSL (TLS) — internetda ma’lumotni shifrlab, xavfsiz uzatish protokoli (https).")
K(323, "9.2.2.01", 0, "medium", "Qizil — sertifikat eskirgan, haqiqiy emas yoki xato.")
K(324, "9.2.2.01", 0, "medium", "Sariq — sertifikat yoki sertifikat markazining haqiqiyligini tekshirib bo‘lmadi.")
K(328, "9.2.2.02", 0, "hard", "Farming (pharming) — kompyuter yoki serverga zararli dastur o‘rnatib, foydalanuvchini soxta saytga yo‘naltirish.")
K(329, "9.2.2.02", 1, "medium", "Vishing — «voice» + fishing: telefon qo‘ng‘irog‘i orqali aldab ma’lumot olish.")
K(330, "9.2.2.02", 2, "medium", "Smishing — SMS orqali fishing: xabar bilan aldab javob yoki havolaga undash.")

# --- MS Access: variantlar qo'lda ---
Q = "7.1.07"
K(331, Q, 2, "easy", "So‘rov konstruktorida maydonlar Field qatorida tanlanadi.", opts=["Sort", "Table", "Field", "Show"],
  text="MS Access. So‘rov konstruktorida kerakli maydonlar qaysi qatorda tanlanadi?")
K(332, Q, 3, "easy", "Natijani tartiblash (saralash) — Sort qatori.", opts=["Show", "Table", "Field", "Sort"],
  text="MS Access. So‘rov natijasini tartiblash (saralash) qaysi qatorda beriladi?")
K(333, Q, 0, "easy", "Shart — Criteria qatoriga yoziladi (yoki — «or»).", opts=["Criteria", "or", "Field", "Show"],
  text="MS Access. So‘rovda shart qaysi qatorga yoziladi?")
K(334, Q, 2, "easy", "Show — maydon natijada ko‘rinadimi yoki yo‘qmi (belgi).", opts=["Field", "Sort", "Show", "Criteria"],
  text="MS Access. So‘rovda maydon natijada ko‘rinishi yoki ko‘rinmasligi qaysi qatorda belgilanadi?")
K(343, "7.1.06", 3, "medium", "Yangi baza: File → New → Blank database.", opts=["External Data", "Database Tools", "Create", "File"],
  text="MS Access da yangi ma’lumotlar bazasi qaysi menyu orqali yaratiladi?")
K(347, Q, 1, "easy", "So‘rov konstruktori: Create → Query Design.",
  opts=["External Data → Query Design", "Create → Query Design", "File → Query Design", "Home → Query Design"],
  text="MS Access da so‘rov konstruktori qanday ochiladi?")
K(348, "7.1.02", 0, "easy", "Bog‘langan jadvallardan iborat baza — relyatsion.",
  opts=["relyatsion", "oddiy faylli", "gibrid", "ierarxik"],
  text="Bir-biriga bog‘langan maydonli bir nechta jadvaldan iborat ma’lumotlar bazasi qanday ataladi?")
K(349, "7.1.04", 2, "easy", "Har yozuvning takrorlanmas identifikatori — birlamchi kalit (Primary key).",
  opts=["ma’lumotlar maydoni", "tashqi kalit", "birlamchi kalit (Primary key)", "yozuv"],
  text="Ma’lumotlar bazasida har bir yozuvning yagona identifikatori nima?")
K(350, "7.1.06", 2, "easy", "Hisobot ustasi: Create → Report Wizard.",
  opts=["File → Report Wizard", "External Data → Report Wizard", "Create → Report Wizard", "Home → Report Wizard"],
  text="MS Access da jadval ma’lumotlarini hisobot ko‘rinishida chiqarish uchun qaysi yo‘l to‘g‘ri?")
K(352, "7.1.04", 0, "easy", "Boshqa jadvalning birlamchi kaliti shu jadvalda — tashqi kalit (Foreign key).",
  opts=["tashqi kalit", "birlamchi kalit", "ma’lumotlar maydoni", "yozuv"],
  text="Boshqa jadvalning birlamchi kaliti joriy jadvalda qanday kalit hisoblanadi?")
K(353, "7.1.03", 2, "medium", "Rasm, hujjat, audio kabi istalgan obyekt — OLE Object turi.",
  opts=["Large Number", "Short Text", "OLE Object", "Date/Time"],
  text="MS Access da deyarli istalgan formatdagi obyektni (rasm, hujjat) saqlash uchun qaysi ma’lumot turi?")
K(365, "7.1.06", 0, "easy", "Access 2007+ bazasi kengaytmasi — .accdb.", opts=[".accdb", ".accessx", ".aasx", ".acedb"],
  text="MS Access ma’lumotlar bazasi faylining kengaytmasi qaysi?")
K(368, Q, 0, "medium", "Access so‘rovida sana # belgilari orasida yoziladi: #01.09.2024#.", opts=["#", "*", "“ ”", "?"],
  text="MS Access so‘rovida shartdagi sana qaysi belgi bilan o‘raladi?")
K(370, "7.1.03", 1, "medium", "GIGO (Garbage In, Garbage Out) — noto‘g‘ri kiritilgan ma’lumot noto‘g‘ri natija beradi.",
  opts=["Flat-File Database", "GIGO", "Foreign Key", "Additional settings"],
  text="Ma’lumotlar bazasiga noaniq, yaroqsiz ma’lumot kiritish oqibatini ifodalovchi tamoyil qanday ataladi?")

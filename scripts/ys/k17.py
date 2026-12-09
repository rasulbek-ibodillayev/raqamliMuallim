"""Kurs 17-darsi: MS PowerPoint va MS Word (tezkor tugmalar, menyular, jadval, ro'yxat, joylashtirish).
Variantlari harfsiz savollarda variantlar qo'lda yozildi; rasmli, kesilgan variantli va «to'g'ri/noto'g'ri» jadvalli savollar olinmagan."""
from ys_yordam import K

H = ["satr uzilishi", "Font (Шрифт) oynasini ochish", "ustun uzilishi", "matn ostiga ikki chiziq"]

# --- PowerPoint ---
K(483, "6.3.08", 2, "easy", "Yangi slayd — Ctrl+M.", opts=["Ctrl+T", "Ctrl+K", "Ctrl+M", "Ctrl+B"],
  text="MS PowerPoint da yangi slayd qo‘shish tezkor tugmasi qaysi?")
K(484, "6.3.05", 3, "easy", "Giperhavola — Ctrl+K.", opts=["Ctrl+T", "Ctrl+B", "Ctrl+M", "Ctrl+K"],
  text="MS PowerPoint da giperhavola qo‘yish tezkor tugmasi qaysi?")
K(492, "6.3.04", 1, "medium", "Animatsiya ranglari: kirish — yashil, ta’kidlash — sariq (olovrang), chiqish — qizil.")
K(495, "6.3.06", 0, "easy", "F5 — birinchi slayddan, Shift+F5 — joriy slayddan.")
K(497, "6.3.04", 3, "medium", "Chiqish (Exit) animatsiyalari belgisi — qizil.")

# --- Word: menyular va buyruqlar ---
K(503, "6.1.05", 3, "easy", "Sahifa o‘lchami, yo‘nalishi, hoshiyalari — Layout (Макет).", opts=["Insert", "Home", "Review", "Layout"],
  text="MS Word da sahifa o‘lchamlari qaysi menyuda sozlanadi?")
K(506, "6.1.05", 2, "medium", "Ustun uzilishi: Layout → Breaks → Column.",
  opts=["Design → Footer → Column", "Insert → Header → Column", "Layout → Breaks → Column", "Layout → Columns → Column"],
  text="MS Word da ustun uzilishini qo‘yish ketma-ketligi qaysi?")
K(508, "6.1.05", 3, "easy", "Sahifa hoshiyasi — Design menyusidagi Page Borders tugmasi.", opts=["Design", "Pictures", "Insert", "Page Borders"],
  text="MS Word 2021 da sahifaga hoshiya (ramka) qo‘yuvchi tugma qaysi?")
K(511, "6.1.04", 2, "easy", "Ikki chekka bo‘yicha tekislash — Justify (Ctrl+J).", opts=["Paragraph", "Left", "Justify", "Right"],
  text="MS Word da matnni sahifaning chap va o‘ng chekkasi bo‘yicha teng tekislovchi buyruq qaysi?")
K(512, "6.1.05", 0, "easy", "Sahifa yo‘nalishi (kitob/albom) — Orientation.", opts=["Orientation", "Margins", "Spacing", "Multiple"],
  text="MS Word da sahifa formatini (kitob yoki albom yo‘nalishi) o‘zgartiruvchi buyruq qaysi?")
K(515, "6.1.06", 0, "medium", "Jadvalni matnga: jadval tanlanadi → Layout (Макет) → Convert to Text.",
  opts=["Layout → Convert to Text", "Insert → Table → Convert Text to Table", "Insert → Table → Convert to Text"],
  text="MS Word da jadval ichidagi matnni oddiy matnga aylantirish ketma-ketligi qaysi?")
K(520, "6.1.06", 1, "easy", "Merge Cells — tanlangan kataklarni birlashtirish.",
  opts=["katakni bo‘lish", "kataklarni birlashtirish", "ustun qo‘shish", "satr qo‘shish"], text="MS Word jadvalida Merge Cells buyrug‘i nima qiladi?")
K(522, "6.1.09", 2, "hard", "Ctrl+Shift+Enter — ustun uzilishi (Ctrl+Enter — sahifa uzilishi).", opts=H,
  text="MS Word da Ctrl+Shift+Enter tugmalari nima qiladi?")
K(524, "6.1.06", 0, "medium", "Jadvalni ikkiga ajratish — Layout → Split Table.",
  opts=["Layout → Split Table", "Layout → Split Cells", "Layout → Insert Below", "Layout → Insert Above"],
  text="MS Word da jadvalni ikkita jadvalga ajratish ketma-ketligi qaysi?")
K(525, "6.1.09", 1, "medium", "Ctrl+Shift+F (yoki Ctrl+D) — Font oynasi.", opts=H, text="MS Word da Ctrl+Shift+F tugmalari nima qiladi?")
K(528, "6.1.02", 1, "easy", "Undo Typing — oxirgi amalni bekor qilish (bir qadam orqaga, Ctrl+Z).",
  opts=["bir qadam oldinga o‘tish", "bir qadam orqaga qaytish", "belgilangan matnni qirqib olish", "nusxani joylashtirish"],
  text="MS Word da Undo Typing buyrug‘i nima qiladi?")
K(529, "6.1.04", 2, "easy", "Bullet Library — markerli ro‘yxat; Numbering — raqamli (tartiblangan).",
  opts=["abzasni aniqlash", "tartiblangan ro‘yxat yaratish", "markerli ro‘yxat yaratish", "qatorlar oralig‘ini belgilash"],
  text="MS Word da Bullet Library bandi nima uchun?")
K(534, "6.1.09", 3, "hard", "Ctrl+Shift+G — Statistika (so‘zlar, belgilar soni) oynasi.",
  opts=["rang tanlash oynasi", "Font oynasi", "sahifa parametrlari", "statistika oynasi"], text="MS Word da Ctrl+Shift+G qaysi oynani ochadi?")
K(537, "6.1.01", 0, "medium", "Interfeys tili: File → Options → Language.",
  opts=["File → Options → Language", "Home → File → Options → Language", "File → Account → Options → Language", "Home → Options → Language"],
  text="MS Word dasturi tilini almashtirish ketma-ketligi qaysi?")
K(569, "6.1.02", 1, "easy", "Cut — kesib buferga, Paste — buferdan qo‘yish, Copy — nusxani buferga: 1 – d, 2 – a, 3 – b.",
  text="Moslang: 1) Cut 2) Paste 3) Copy; a) buferdagi matnni sahifaga qo‘yish b) belgilangan matnni buferga nusxalash c) matnni keyingi "
       "qatorga tushirish d) belgilangan matnni kesib, buferga olish.", opts=["1 – a, 2 – c, 3 – b", "1 – d, 2 – a, 3 – b", "1 – b, 2 – a, 3 – c"])
K(574, "6.1.10", 1, "easy", "Chop etish: File → Print (Ctrl+P).")
K(575, "6.1.10", 2, "easy", "Qizil to‘lqinli chiziq — imlo xatosi (ko‘k — grammatik).")
K(581, "6.1.07", 1, "medium", "Rasm va matnning o‘zaro joylashuvi — text wrapping.")
K(583, "6.1.07", 2, "easy", "Rasm chetini qirqish — Crop (Обрезка).")
K(584, "6.1.06", 0, "medium", "Oxirgi katakda Tab — jadvalga yangi qator qo‘shadi.")
K(586, "6.1.05", 3, "medium", "Header (yuqori kolontitul) har sahifada ko‘rinadi; rangi avtomatik qizil bo‘lmaydi.",
  text="MS Word da Header qismiga «Last Version» matni yozildi. Rost mulohazalarni toping: 1) Header matni doim qizil rangda bo‘ladi; "
       "2) matn har sahifaning yuqorisida ko‘rinadi; 3) matn faqat birinchi sahifa yuqorisida ko‘rinadi.",
  opts=["1 va 2", "1 va 3", "faqat 3", "faqat 2"])
K(594, "6.1.02", 0, "easy", "So‘z ustida ikki marta bosish — so‘z belgilanadi; uch marta — abzas.")
K(597, "6.1.07", 1, "easy", "Rasm qo‘yish: Insert → Picture (Рисунки).")
K(603, "6.1.04", 1, "easy", "Left — matnni chap chekka bo‘yicha tekislaydi (Ctrl+L).")

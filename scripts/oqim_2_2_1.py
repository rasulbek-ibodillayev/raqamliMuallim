"""2.2.1 «Dasturiy ta'minot va operatsion tizim» dars oqimi: app/content/oqim/2.2.1.json.

Bo'lim bilim savollari (08.12 tahlili: 28 savol — tezkor tugmalar 18, DT sinflari 3, OT 2, defragmentatsiya, arxiv).
2.2.1.05 da defragmentatsiya natijasi kod bilan hisoblanadi. 2.2.1.03 va 06 da haqiqiy savol yo'q (03 — rasmli moslash).
Ishga tushirish: .venv/Scripts/python scripts/oqim_2_2_1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, O, Q, S, SQ, TB, bilim, yoz  # noqa: E402

KEY = "Tugma nomini kiriting (masalan, F1)"

# ================= 2.2.1.01 — DT sinflari =================
t01 = bilim("Dasturiy ta’minot sinflari",
            "Kompyuter ta’minoti ikki turga bo‘linadi: texnik (apparat) va dasturiy. Dasturiy ta’minot uch sinf: tizimli — kompyuter "
            "resurslari va qurilmalarini boshqaradi (operatsion tizim, drayverlar, utilitalar — antivirus, arxivator); amaliy — "
            "foydalanuvchi vazifalari uchun (Word, Excel, brauzer, o‘yinlar); instrumental — dastur yaratish uchun (dasturlash "
            "tizimlari, kompilyator, IDE: PyCharm, Visual Studio). Testda: «boshqaradi» — tizimli, «hujjat, rasm» — amaliy, «dastur yozadi» — instrumental.",
            Q("Antivirus dasturi qaysi sinfga kiradi?", ["tizimli (utilita)", "amaliy", "instrumental", "texnik ta’minot"], 0,
              "To‘g‘ri: utilitalar — tizimli dasturiy ta’minot."),
            ["Dastur nimaga xizmat qilishini aniqlang.", "Kompyuterni boshqarish/xizmat — tizimli; foydalanuvchi ishi — amaliy; dastur yaratish — instrumental.",
             "«Texnik» — apparat qismi, dastur emas."],
            [SQ("Kompyuter resurslari va qurilmalarini boshqaruvchi dastur qaysi?", "operatsion tizim", ["matn muharriri", "brauzer", "kompilyator"], "OT — asosiy tizimli dastur."),
             SQ("Microsoft Word qaysi sinfga kiradi?", "amaliy dasturiy ta’minot", ["tizimli dasturiy ta’minot", "instrumental dasturiy ta’minot", "texnik ta’minot"], "Hujjat yaratish — amaliy."),
             SQ("Dasturlash tizimlari (masalan, PyCharm) qaysi sinfga kiradi?", "instrumental dasturiy ta’minot", ["amaliy dasturiy ta’minot", "tizimli dasturiy ta’minot",
                                                                                                                 "texnik ta’minot"], "Dastur yaratish vositasi — instrumental."),
             SQ("Drayver nima?", "qurilmani operatsion tizim bilan ishlashini ta’minlovchi dastur", ["matn muharriri", "o‘yin dasturi", "kompyuter virusi"],
                "Drayver — tizimli dastur.", "medium"),
             SQ("Qaysi qatorda faqat amaliy dasturlar berilgan?", "Excel, PowerPoint, Paint", ["Windows, Linux, Android", "Python, C++ kompilyatori, IDE", "drayver, antivirus, defragmentator"],
                "Amaliy — foydalanuvchi ishi uchun.", "medium"),
             SQ("Arxivator qaysi sinfga kiradi?", "tizimli (xizmatchi dastur)", ["amaliy", "instrumental", "texnik"], "Utilitalar — tizimli."),
             SQ("Kompilyator nima qiladi?", "dastur matnini mashina kodiga o‘giradi", ["rasm chizadi", "faylni arxivlaydi", "virusni topadi"], "Instrumental vosita.", "medium"),
             SQ("Brauzer qaysi sinfga kiradi?", "amaliy dasturiy ta’minot", ["tizimli dasturiy ta’minot", "instrumental dasturiy ta’minot", "drayverlar"], "Internet sahifalarini ko‘rish — amaliy."),
             SQ("Texnik ta’minotga nima kiradi?", "kompyuter qurilmalari (apparat qismi)", ["operatsion tizim", "amaliy dasturlar", "dasturlash tillari"], "Texnik — hardware."),
             SQ("Qaysi biri tizimli dasturiy ta’minotga kirmaydi?", "kompyuter o‘yini", ["operatsion tizim", "drayver", "antivirus"], "O‘yin — amaliy."),
             SQ("Qaysi qatorda faqat operatsion tizimlar berilgan?", "Windows, Linux, macOS", ["Word, Excel, Access", "Python, Java, C++", "WinRAR, 7-Zip, Avast"], "OT nomlari.")])

# ================= 2.2.1.02 — operatsion tizim =================
t02 = bilim("Operatsion tizim: vazifalari va turlari",
            "Operatsion tizim (OT) — kompyuter resurslarini (protsessor, xotira, fayllar, qurilmalar) boshqaradi va foydalanuvchi bilan "
            "muloqotni (interfeys) ta’minlaydi. Yoqilganda: BIOS qurilmalarni tekshiradi → OT yuklanadi; OT yadrosi ish davomida doimo "
            "operativ xotirada turadi. Turlari: bir/ko‘p foydalanuvchili, bir/ko‘p masalali; grafik (Windows, macOS) va buyruq satrli "
            "(MS-DOS). Mobil OT: Android, iOS. Avtorizatsiya — foydalanuvchiga berilgan huquqlar majmui; autentifikatsiya — shaxsni "
            "tekshirish (parol).",
            Q("Kompyuter ishlayotganda operativ xotirada doimo nima turadi?", ["operatsion tizim yadrosi", "barcha amaliy dasturlar", "kompilyator", "arxivlar"], 0,
              "To‘g‘ri: OT yadrosi doimo RAM da."),
            ["«Resurslarni boshqaradi» — OT.", "Avtorizatsiya — huquqlar; autentifikatsiya — parolni tekshirish; identifikatsiya — login.", "Yuklanish tartibi: BIOS → OT."],
            [SQ("Foydalanuvchiga tizim tomonidan berilgan huquqlar majmui nima deb ataladi?", "avtorizatsiya", ["autentifikatsiya", "identifikatsiya", "formatlash"],
                "Huquq berish — avtorizatsiya."),
             SQ("Kompyuter yoqilganda birinchi bo‘lib nima ishga tushadi?", "BIOS", ["Word", "brauzer", "antivirus"], "BIOS → keyin OT."),
             SQ("Qaysi biri mobil operatsion tizim?", "Android", ["MS-DOS", "Windows XP", "Excel"], "Android, iOS — mobil OT."),
             SQ("Foydalanuvchi parolini tekshirib, shaxsini tasdiqlash nima deyiladi?", "autentifikatsiya", ["avtorizatsiya", "arxivlash", "defragmentatsiya"], "Parol tekshiruvi — autentifikatsiya.", "medium"),
             SQ("Buyruq satri interfeysli OT qaysi?", "MS-DOS", ["Windows 10", "macOS", "Android"], "MS-DOS — matnli buyruqlar."),
             SQ("Operatsion tizimning asosiy vazifasi qaysi?", "kompyuter resurslarini boshqarish va foydalanuvchi bilan muloqot", ["faqat matn yozish", "faqat internetga ulanish", "rasm chizish"],
                "OT — boshqaruvchi dastur."),
             SQ("Bir vaqtda bir nechta dasturni bajaradigan OT qanday ataladi?", "ko‘p masalali", ["bir masalali", "bir foydalanuvchili", "buyruq satrli"], "Multitasking — ko‘p masalali."),
             SQ("Linux qanday operatsion tizim?", "erkin tarqatiladigan (ochiq kodli) OT", ["faqat telefonlar uchun", "pullik matn muharriri", "antivirus"], "Linux — open source."),
             SQ("Grafik interfeysli OT qaysi?", "Windows", ["MS-DOS", "BIOS", "Python"], "Oynalar, ikonkalar — grafik interfeys."),
             SQ("Foydalanuvchi login (nom) orqali tanilishi nima deyiladi?", "identifikatsiya", ["avtorizatsiya", "autentifikatsiya", "formatlash"], "Kim ekanini aytish — identifikatsiya.", "medium"),
             SQ("Apple kompyuterlarining operatsion tizimi qaysi?", "macOS", ["Android", "Windows", "Linux Ubuntu"], "Apple — macOS (kompyuter), iOS (telefon).")])

# ================= 2.2.1.03 — Windows interfeysi =================
t03 = bilim("Windows interfeysi elementlari",
            "Windows interfeysi: Ish stoli (Desktop) — asosiy ekran, unda yorliqlar va Savat (Korzina — o‘chirilgan fayllar, tiklash "
            "mumkin); Vazifalar paneli — pastki qator: Pusk (Start) tugmasi, ochiq oynalar, bildirishnomalar va soat. Oyna elementlari: "
            "sarlavha satri, o‘ng yuqorida «yig‘ish» (—), «yoyish» (□) va «yopish» (×) tugmalari, menyu satri, aylantirish polosalari. "
            "Kontekst menyu — o‘ng tugma bilan ochiladi. Yorliq — faylga havola (o‘chirilsa fayl qoladi).",
            Q("O‘chirilgan fayllar avval qayerga tushadi?", ["Savatga (Korzina)", "Pusk menyusiga", "Vazifalar paneliga", "BIOS ga"], 0, "To‘g‘ri: Savatdan tiklash mumkin."),
            ["Joylashuvni eslang: Pusk — chap pastda, soat — o‘ng pastda, yopish — oynaning o‘ng yuqorisida.", "O‘ng tugma — kontekst menyu.", "Yorliq — havola, asl fayl emas."],
            [SQ("Windows da Pusk tugmasi qayerda joylashgan?", "Vazifalar panelida", ["Savatda", "sarlavha satrida", "aylantirish polosasida"], "Pusk — vazifalar panelining chap qismida."),
             SQ("Oynani yopish tugmasi qayerda?", "sarlavha satrining o‘ng yuqori burchagida", ["vazifalar panelining chap tomonida", "menyu satrining pastida", "Ish stolining markazida"],
                "×, □, — tugmalari o‘ng yuqorida."),
             SQ("Kontekst menyu qanday ochiladi?", "sichqonchaning o‘ng tugmasi bilan", ["chap tugmani ikki marta bosish bilan", "Esc bilan", "Enter bilan"], "Context menu — o‘ng tugma."),
             SQ("Yorliq (shortcut) o‘chirilsa nima bo‘ladi?", "asl fayl saqlanib qoladi", ["asl fayl ham o‘chadi", "kompyuter o‘chadi", "disk formatlanadi"], "Yorliq — faqat havola.", "medium"),
             SQ("Oynani vazifalar paneliga yig‘ish tugmasi qaysi?", "«—» (yig‘ish)", ["«×» (yopish)", "«□» (yoyish)", "«?» (yordam)"], "Minimize — chiziqcha."),
             SQ("Savatdagi faylni qayta tiklash mumkinmi?", "ha, Savat tozalanmagan bo‘lsa", ["yo‘q, hech qachon", "faqat formatlashdan keyin", "faqat Internet orqali"],
                "Savat tozalanguncha tiklanadi."),
             SQ("Ochiq dasturlarning tugmalari qayerda ko‘rinadi?", "Vazifalar panelida", ["Savatda", "BIOS da", "kontekst menyuda"], "Taskbar — ochiq oynalar."),
             SQ("Soat va bildirishnomalar odatda qayerda joylashadi?", "vazifalar panelining o‘ng qismida", ["Pusk menyusining ichida", "sarlavha satrida", "Savatda"],
                "Bildirishnoma sohasi — o‘ng pastda."),
             SQ("Oyna mazmuni sig‘masa paydo bo‘ladigan element qaysi?", "aylantirish polosasi", ["sarlavha satri", "Pusk tugmasi", "Savat"], "Scrollbar — aylantirish."),
             SQ("Ish stolidagi kichik rasmli belgi nima deyiladi?", "piktogramma (ikonka)", ["kursor", "jadval", "menyu satri"], "Icon — piktogramma."),
             SQ("Oynani butun ekranga yoyish tugmasi qaysi?", "«□» (yoyish)", ["«—» (yig‘ish)", "«×» (yopish)", "«Pusk»"], "Maximize — kvadrat.")])

# ================= 2.2.1.04 — disklar va fayl tizimlari =================
t04 = bilim("Disklar va fayl tizimlari",
            "Disk bo‘limlari harflar bilan nomlanadi: A:, B: — disketlar (tarixiy), C: — odatda tizim diski, D:, E: … — boshqa bo‘limlar "
            "va qurilmalar. Fayl tizimi — fayllarni diskda joylash usuli: FAT32 (bitta fayl 4 Gbaytdan oshmaydi), NTFS (Windows asosiy, "
            "katta fayllar, ruxsatlar), exFAT (flesh-disklar). Disk sektor va klasterlardan iborat; formatlash — fayl tizimini yangidan "
            "yaratish (ma’lumotlar o‘chadi). Yuklanish: BIOS → OT.",
            Q("FAT32 da bitta faylning eng katta hajmi qancha?", ["4 Gbayt", "4 Mbayt", "2 Tbayt", "cheklanmagan"], 0, "To‘g‘ri: FAT32 — fayl 4 Gbaytgacha."),
            ["Disk nomi — harf va ikki nuqta (C:).", "FAT32 — 4 Gbayt cheklovi; NTFS — Windows asosiy; exFAT — flesh.", "Formatlash ma’lumotni o‘chiradi."],
            [O("Windows o‘rnatilgan disk odatda qanday nomlanadi (harf va ikki nuqta)?", "C:", ["A: va B: — disketlar uchun band.", "Tizim diski — C:."], "easy", hint="Masalan, D:"),
             SQ("Windows ning asosiy fayl tizimi qaysi?", "NTFS", ["FAT12", "ext4", "ISO 9660"], "NTFS — Windows standarti."),
             SQ("Diskni formatlashda nima bo‘ladi?", "yangi fayl tizimi yaratiladi, ma’lumotlar o‘chadi", ["fayllar siqiladi", "fayllar tartiblanadi", "virus topiladi"], "Formatlash — tozalab tayyorlash."),
             SQ("Disk ma’lumot yoziladigan eng kichik birlik nima?", "sektor", ["papka", "yorliq", "kengaytma"], "Sektor (odatda 512 bayt), klaster — sektorlar guruhi.", "medium"),
             SQ("To‘g‘ri mulohazani toping.", "BIOS yuklangach operatsion tizim ishga tushadi", ["1-avlod kompyuterlari yarimo‘tkazgichlarda qurilgan",
                                                                                             "operativ xotira oshsa, dasturlar soni kamayadi", "protsessor RAM va boshqaruv qurilmasidan iborat"],
                "1-avlod — lampalar; protsessor — AMQ + BQ.", "medium"),
             SQ("5 Gbaytli videofaylni flesh-diskka yozib bo‘lmadi. Sabab nima bo‘lishi mumkin?", "flesh-disk FAT32 da formatlangan", ["flesh-disk NTFS da", "fayl nomi uzun",
                                                                                                                            "fayl kengaytmasi .mp4"], "FAT32 — 4 Gbayt cheklovi.", "hard"),
             SQ("Flesh-disklar uchun mo‘ljallangan zamonaviy fayl tizimi qaysi?", "exFAT", ["FAT12", "ISO 9660", "HFS"], "exFAT — katta fayllar va flesh."),
             SQ("Klaster nima?", "fayl uchun ajratiladigan sektorlar guruhi", ["papka turi", "virus turi", "kengaytma"], "Fayl tizimi klasterlar bilan ishlaydi.", "medium"),
             SQ("Qattiq diskni bir nechta mantiqiy disklarga bo‘lish nima deyiladi?", "bo‘limlarga ajratish", ["formatlash", "defragmentatsiya", "arxivlash"], "Partition — bo‘lim."),
             SQ("CD/DVD disklar uchun fayl tizimi qaysi?", "ISO 9660 / UDF", ["NTFS", "FAT32", "ext4"], "Optik disklar — ISO 9660, UDF.", "medium"),
             SQ("Linux ning keng tarqalgan fayl tizimi qaysi?", "ext4", ["NTFS", "FAT32", "exFAT"], "ext — Linux.", "medium")])

# ================= 2.2.1.05 — xizmatchi dasturlar =================


def defrag(seq):
    order = list(dict.fromkeys(seq))
    return [c for c in order for _ in range(seq.count(c))]


def contiguous(xs):
    return all(len({i for i, x in enumerate(xs) if x == c}) == max(i for i, x in enumerate(xs) if x == c) - xs.index(c) + 1 for c in set(xs))


def q_defrag(seq, d="medium"):
    right = defrag(seq)
    seen = list(dict.fromkeys(seq))
    cands = []
    pos = 0
    for c in seen[:-1]:                                  # blok chegarasida ikki bo'lakni almashtirish — fayl uziladi
        pos += seq.count(c)
        cands.append(right[:pos - 1] + [right[pos], right[pos - 1]] + right[pos + 1:])
    cands.append(list(seq[:len(seq) // 2]) + sorted(seq[len(seq) // 2:]))
    cands.append(right[:-1] + [seen[0]])                 # bo'laklar soni buzilgan
    opts = [" ".join(right)]
    for x in cands:
        t = " ".join(x)
        if t not in opts and (not contiguous(x) or sorted(x) != sorted(seq)):
            opts.append(t)
    assert len(opts) >= 4, opts
    return S(f"Fragmentlangan fayllar disk sektorlarida shunday joylashgan: [{' '.join(seq)}]. Defragmentatsiyadan keyingi joylashuv qaysi?", opts[:4], 0,
             ["Defragmentatsiya har faylning bo‘laklarini yonma-yon yig‘adi, bo‘laklar soni o‘zgarmaydi.",
              "Bo‘laklar soni: " + ", ".join(f"{c} — {seq.count(c)}" for c in seen) + ".", f"Har fayl yaxlit blok bo‘lgan variant: {' '.join(right)}."], d)


t05 = bilim("Xizmatchi dasturlar: defragmentatsiya, arxivlash, antivirus",
            "Xizmatchi dasturlar (utilitalar) kompyuterga xizmat qiladi. Defragmentatsiya — fayl bo‘laklarini diskda ketma-ket "
            "joylashtiradi (fayl o‘chmaydi, hajm o‘zgarmaydi, o‘qish tezlashadi). Arxivatorlar (WinRAR, 7-Zip; .zip, .rar, .7z) — "
            "fayllarni siqadi; arxivdan chiqarish — kontekst menyudan «Извлечь…». Antivirus — viruslarni topadi va zararsizlantiradi. "
            "Disk tozalash — keraksiz fayllarni o‘chiradi. Testda: defragmentatsiyadan keyin har fayl yaxlit blok, bo‘laklar soni saqlanadi.",
            Q("Defragmentatsiya nima qiladi?", ["fayl bo‘laklarini ketma-ket joylashtiradi", "fayllarni siqadi", "viruslarni o‘chiradi", "diskni formatlaydi"], 0,
              "To‘g‘ri: fragmentlarni yig‘adi."),
            ["Defragmentatsiya — har fayl bo‘laklarini sanab, yaxlit blok qiling.", "Siqish — arxivator; virus — antivirus.", "Variantda bo‘laklar soni o‘zgargan bo‘lsa — noto‘g‘ri."],
            [q_defrag(list("ABABCCAD")), q_defrag(list("CABBACDAC")), q_defrag(list("DDABCADB"), "easy"), q_defrag(list("BACABDCAB"), "hard"),
             SQ("Arxivlangan faylni qanday ochish mumkin?", "kontekst menyudan «Извлечь…» bandi orqali", ["Savatga tashlab", "diskni formatlab", "defragmentatsiya bilan"], "Arxivdan chiqarish — Extract."),
             SQ("Qaysi qatorda arxiv fayllari kengaytmalari berilgan?", ".zip, .rar, .7z", [".mp3, .wav, .flac", ".jpg, .png, .gif", ".docx, .xlsx, .pptx"], "Arxiv — zip, rar, 7z."),
             SQ("Qaysi dastur arxivator?", "WinRAR", ["Paint", "Avast", "Excel"], "WinRAR, 7-Zip — arxivatorlar."),
             SQ("Kompyuter viruslaridan himoyalovchi dastur qaysi?", "antivirus", ["arxivator", "defragmentator", "brauzer"], "Antivirus — Kaspersky, Avast, Defender."),
             SQ("Defragmentatsiyadan keyin fayllar hajmi qanday o‘zgaradi?", "o‘zgarmaydi", ["2 marta kamayadi", "ortadi", "nolga teng bo‘ladi"], "Faqat joylashuv o‘zgaradi.", "medium"),
             SQ("Fayllarni siqishdan maqsad nima?", "disk joyini tejash va tez uzatish", ["virusni yo‘qotish", "faylni shifrlash majburiy", "faylni o‘chirish"], "Arxivlash — siqish."),
             SQ("Keraksiz vaqtinchalik fayllarni o‘chiruvchi xizmatchi dastur qaysi?", "disk tozalash (Очистка диска)", ["defragmentatsiya", "formatlash", "arxivlash"], "Disk Cleanup.")])

# ================= 2.2.1.06 — litsenziyalar =================
t06 = bilim("Dasturiy ta’minot litsenziyalari",
            "Litsenziya — dasturdan foydalanish shartlari. Tijorat (proprietary) — pullik, kodi yopiq (Windows, MS Office). Freeware — "
            "bepul, lekin kodi yopiq. Shareware — sinov muddati yoki cheklangan imkoniyat bilan bepul, keyin to‘lov (trial). Erkin "
            "(open source, GPL) — kodi ochiq, o‘zgartirish va tarqatish mumkin (Linux, LibreOffice, Python). Public domain — mualliflik "
            "huquqisiz. Litsenziyasiz nusxa — qaroqchilik (pirat), qonunga zid.",
            Q("Kodi ochiq, o‘zgartirib tarqatish mumkin bo‘lgan dastur qaysi litsenziyada?", ["erkin (open source, GPL)", "tijorat", "shareware", "freeware"], 0,
              "To‘g‘ri: open source — ochiq kod."),
            ["Pul so‘raladimi? Kod ochiqmi? Muddat bormi?", "Pullik + yopiq — tijorat; bepul + yopiq — freeware; sinov — shareware; ochiq kod — open source.",
             "Ruxsatsiz nusxa — pirat."],
            [SQ("Sinov muddati tugagach to‘lov talab qiladigan dastur litsenziyasi qaysi?", "shareware", ["freeware", "open source", "public domain"], "Shareware — sinab ko‘r, keyin to‘la."),
             SQ("Bepul, lekin kodi yopiq dasturlar qanday ataladi?", "freeware", ["shareware", "open source", "tijorat"], "Free + ware."),
             SQ("Qaysi dastur erkin (ochiq kodli)?", "LibreOffice", ["Microsoft Office", "Windows 11", "Adobe Photoshop"], "LibreOffice — open source."),
             SQ("Microsoft Windows qanday litsenziyada tarqatiladi?", "tijorat (pullik, yopiq kod)", ["open source", "public domain", "GPL"], "Proprietary."),
             SQ("GPL nima?", "erkin dasturiy ta’minot litsenziyasi", ["virus turi", "fayl formati", "arxivator"], "GNU General Public License.", "medium"),
             SQ("Litsenziyasiz dastur nusxasidan foydalanish nima deyiladi?", "qaroqchilik (piratlik)", ["defragmentatsiya", "avtorizatsiya", "arxivlash"], "Qonunga zid."),
             SQ("Mualliflik huquqi bilan himoyalanmagan, hamma erkin foydalanadigan dastur?", "public domain", ["shareware", "trial", "tijorat"], "Jamoat mulki.", "medium"),
             SQ("Trial versiya nima?", "cheklangan muddat sinov uchun beriladigan versiya", ["to‘liq bepul doimiy versiya", "ochiq kodli versiya", "virusli versiya"], "Trial — sinov."),
             SQ("Linux qanday litsenziyada tarqatiladi?", "erkin (GPL)", ["tijorat", "shareware", "trial"], "Linux yadrosi — GPL."),
             SQ("Dasturning manba kodini ko‘rish va o‘zgartirish qaysi litsenziyada ruxsat etiladi?", "open source", ["freeware", "shareware", "tijorat"], "Ochiq kod.", "medium"),
             SQ("Python dasturlash tili qanday tarqatiladi?", "bepul va ochiq kodli", ["pullik, yopiq", "faqat sinov muddatiga", "faqat maktablar uchun"], "Python — open source.")])

# ================= 2.2.1.07 — tezkor tugmalar =================


def KQ(text, right, wrong, why, d="easy"):
    return SQ(text, right, wrong, why, d)


t07 = bilim("Tezkor tugmalar (Windows va brauzer)",
            "Eng ko‘p so‘raladiganlari: Ctrl+C — nusxa, Ctrl+X — qirqish, Ctrl+V — qo‘yish, Ctrl+Z — bekor qilish, Ctrl+Y — qaytarish, "
            "Ctrl+A — hammasini belgilash, Ctrl+S — saqlash, Ctrl+P — chop etish, Ctrl+F — qidirish. Alt+Tab — oynalar orasida o‘tish, "
            "Alt+F4 — oynani yopish, F2 — nomini o‘zgartirish, F5 — yangilash, Shift+Delete — Savatsiz o‘chirish, Ctrl+Alt+Delete — "
            "xavfsizlik oynasi. Win+D — Ish stoli, Win+E — Provodnik, Win+L — bloklash, Win+R — «Выполнить», Win+S — qidiruv, Win+X — "
            "Pusk kontekst menyusi, Win+Ctrl+D — yangi virtual ish stoli, Win+Alt+D — sana va kalendar. Brauzer: Ctrl+T — yangi vkladka, "
            "Ctrl+W — yopish, Ctrl+J — yuklanmalar, Ctrl+H — tarix.",
            Q("Oxirgi amalni bekor qiluvchi tugmalar qaysi?", ["Ctrl+Z", "Ctrl+Y", "Ctrl+X", "Ctrl+A"], 0, "To‘g‘ri: Ctrl+Z — undo, Ctrl+Y — redo."),
            ["Harf ko‘pincha inglizcha so‘zning boshi: S — Save, P — Print, F — Find, T — Tab, H — History, J — downloads.",
             "Win + harf — tizim oynalari (D — Desktop, E — Explorer, L — Lock, R — Run, S — Search).", "Alt — oynalar (Alt+Tab, Alt+F4)."],
            [KQ("Ctrl+Y nima qiladi?", "bekor qilingan amalni qaytaradi", ["oxirgi amalni bekor qiladi", "hujjatni saqlaydi", "matnni nusxalaydi"], "Redo — Ctrl+Y."),
             KQ("Win+D tugmalari nima qiladi?", "barcha oynalarni yig‘ib, Ish stoliga qaytaradi", ["yangi virtual ish stoli ochadi", "kalendarni ochadi", "qidiruvni ochadi"], "D — Desktop."),
             KQ("Win+Ctrl+D tugmalari nima qiladi?", "yangi virtual ish stoli qo‘shadi", ["barcha oynalarni yopadi", "kompyuterni o‘chiradi", "Provodnikni ochadi"], "Virtual desktop.", "medium"),
             KQ("Win+Alt+D tugmalari nima qiladi?", "sana va kalendar oynasini ochadi", ["Ish stoliga qaytaradi", "qidiruvni ochadi", "ekranni bloklaydi"], "Vazifalar panelidagi soat/kalendar.", "medium"),
             KQ("Win+X tugmalari nima qiladi?", "Pusk tugmasining kontekst menyusini ochadi", ["qidiruv oynasini ochadi", "oynani yopadi", "ekran rasmini oladi"], "Power user menu.", "medium"),
             KQ("Win+S tugmalari nima qiladi?", "qidiruv oynasini ochadi", ["sozlamalarni saqlaydi", "Ish stoliga qaytaradi", "ekranni bloklaydi"], "S — Search."),
             KQ("Kompyuter ekranini bloklash (Win+…) tugmasi qaysi?", "Win+L", ["Win+D", "Win+E", "Win+R"], "L — Lock."),
             KQ("«Выполнить» (Run) oynasini ochuvchi tugmalar qaysi?", "Win+R", ["Win+E", "Win+S", "Win+X"], "R — Run."),
             KQ("Oynalar orasida almashish tugmalari qaysi?", "Alt+Tab", ["Alt+F4", "Ctrl+Tab+Del", "Shift+Tab+F1"], "Alt+Tab — oyna almashtirish."),
             KQ("Faol oynani yopuvchi tugmalar qaysi?", "Alt+F4", ["Alt+Tab", "Ctrl+F5", "Shift+F2"], "Alt+F4 — yopish."),
             KQ("Faylni Savatga tushirmasdan o‘chiruvchi tugmalar qaysi?", "Shift+Delete", ["Ctrl+Delete", "Alt+Delete", "Win+Delete"], "Shift+Del — butunlay o‘chirish.", "medium"),
             KQ("Brauzerda yangi vkladka ochuvchi tugmalar qaysi?", "Ctrl+T", ["Ctrl+J", "Ctrl+H", "Ctrl+W"], "T — Tab."),
             KQ("Brauzerda yuklanmalar ro‘yxatini ochuvchi tugmalar qaysi?", "Ctrl+J", ["Ctrl+T", "Ctrl+D", "Ctrl+N"], "Downloads — Ctrl+J.", "medium"),
             O("Sahifani yangilash (qayta yuklash) uchun qaysi funksional tugma bosiladi?", "F5", ["F5 — Refresh.", "Javob: F5."], "easy", hint=KEY),
             KQ("Hujjatni saqlash tugmalari qaysi?", "Ctrl+S", ["Ctrl+P", "Ctrl+A", "Ctrl+N"], "S — Save."),
             KQ("Matndagi hamma narsani belgilash tugmalari qaysi?", "Ctrl+A", ["Ctrl+S", "Ctrl+C", "Ctrl+Q"], "A — All.")])

# ================= dars boshidagi attestatsiya savollari =================
ATT = {
    # 158 (Attestatsiya 2022)
    "2.2.1.01": A("Attestatsiya, 2022", 0, SQ("Kompyuter ta’minoti necha turga bo‘linadi?", "texnik va dasturiy ta’minot",
                                              ["amaliy, tizimli, instrumental ta’minot", "texnik, uskunaviy va dasturiy ta’minot",
                                               "tizimli, dasturiy, uskunaviy, amaliy, texnik ta’minot"],
                                              "Kompyuter ta’minoti — texnik (apparat) va dasturiy; amaliy/tizimli/instrumental — dasturiy ta’minot sinflari.", "medium")),
    # 18263 (Attestatsiya 2022-10)
    "2.2.1.02": A("Attestatsiya, 2022-oktabr", 0, SQ("… — foydalanuvchiga tizim tomonidan berilgan huquqlar majmuasidir. Jumlani to‘ldiring.", "avtorizatsiya",
                                                     ["autentifikatsiya", "identifikatsiya", "administratsiya"], "Huquq berish — avtorizatsiya; parol tekshiruvi — autentifikatsiya.", "medium")),
    "2.2.1.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("Windows oynasida «yopish», «yoyish» va «yig‘ish» tugmalari qayerda joylashgan?", "sarlavha satrining o‘ng yuqori burchagida",
                                                         ["vazifalar panelining chap qismida", "menyu satrining markazida", "aylantirish polosasining pastida"],
                                                         "Oyna boshqaruv tugmalari — sarlavha satrida, o‘ngda.")),
    # 19482 (Attestatsiya 2024-10)
    "2.2.1.04": A("Attestatsiya, 2024-oktabr", 0, SQ(
        "Mulohazalarning to‘g‘ri yoki noto‘g‘riligini aniqlang: 1) EHM larning 1-avlodi asosiy elementi yarimo‘tkazgichlar. 2) BIOS yuklangach birinchi bo‘lib ishga tushadigan "
        "dasturiy ta’minot — operatsion tizim. 3) Tezkor xotira hajmi oshgan sari bir paytda foydalaniladigan dasturlar soni kamayadi. 4) Markaziy protsessor tezkor xotira (RAM) va "
        "boshqarish qurilmasidan (CU) iborat.", "1 – noto‘g‘ri, 2 – to‘g‘ri, 3 – noto‘g‘ri, 4 – noto‘g‘ri",
        ["1 – to‘g‘ri, 2 – to‘g‘ri, 3 – noto‘g‘ri, 4 – to‘g‘ri", "1 – to‘g‘ri, 2 – noto‘g‘ri, 3 – to‘g‘ri, 4 – noto‘g‘ri", "1 – noto‘g‘ri, 2 – noto‘g‘ri, 3 – to‘g‘ri, 4 – to‘g‘ri"],
        "1-avlod — lampalar; RAM oshsa ko‘proq dastur ishlaydi; protsessor — AMQ + BQ.", "medium")),
    # 501 (Attestatsiya 2026-04)
    "2.2.1.05": A("Attestatsiya, 2026-aprel", 0, q_defrag(list("AAABBBCCAADBAC"))),
    "2.2.1.06": A("Attestatsiyaga o‘xshash savol", 0, SQ("Dastur 30 kun bepul ishlaydi, keyin litsenziya sotib olish talab qilinadi. Bu qanday litsenziya?", "shareware",
                                                         ["freeware", "open source", "public domain"], "Sinov muddati, keyin to‘lov — shareware.")),
    # 19283 (Attestatsiya 2022)
    "2.2.1.07": A("Attestatsiya, 2022", 0, O("Ekrandagi fayl yoki papka nomini o‘zgartirish uchun klaviaturaning qaysi tugmasi bosiladi?", "F2",
                                             ["F2 — Rename (nomini o‘zgartirish).", "Javob: F2."], "easy", hint=KEY)),
}

if __name__ == "__main__":
    yoz("2.2.1", [("2.2.1.01", [t01]), ("2.2.1.02", [t02]), ("2.2.1.03", [t03]), ("2.2.1.04", [t04]), ("2.2.1.05", [t05]),
                  ("2.2.1.06", [t06]), ("2.2.1.07", [t07])], ATT)

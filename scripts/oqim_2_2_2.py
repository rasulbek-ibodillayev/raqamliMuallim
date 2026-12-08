"""2.2.2 «Fayllar va papkalar» dars oqimi: app/content/oqim/2.2.2.json.

Turlar haqiqiy attestatsiya savollaridan (08.12 tahlili: 22 savol — kengaytmalar 8, maskalar 5, to'liq yo'l 2, qidiruv 2,
fayl nomi 2). Maskaga moslik kod bilan tekshiriladi (* — istalgan, bo'sh ham; ? — aynan bitta belgi). Manbadagi 18294
(«*e?i*e*.?m? ga mos kelmaydigan») buzuq — 3 ta variant mos kelmaydi, ishlatilmadi.
Ishga tushirish: .venv/Scripts/python scripts/oqim_2_2_2.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, SQ, T, TB, bilim, tur, yoz  # noqa: E402

# ================= 2.2.2.01 — fayl va papka =================
t01 = bilim("Fayl, papka va fayl nomi qoidalari",
            "Fayl — diskda nomlangan ma’lumotlar to‘plami; papka (katalog) — fayllar va boshqa papkalarni guruhlaydi. Fayl nomi ikki "
            "qismdan: nom va kengaytma, nuqta bilan ajratiladi (hisobot.docx); kengaytma fayl turini bildiradi. Windows da nomda "
            "9 ta belgi taqiqlangan: \\ / : * ? \" < > | — qolganlari ($, &, #, !, probel, raqamlar) mumkin; nom uzunligi 255 belgigacha. "
            "Bitta papkada bir xil nomli ikki fayl bo‘lmaydi. Testda: variantlarda taqiqlangan belgini qidiring.",
            Q("Qaysi belgi Windows fayl nomida taqiqlangan?", ["?", "$", "&", "#"], 0, "To‘g‘ri: \\ / : * ? \" < > | — taqiqlangan."),
            ["Har variantda \\ / : * ? \" < > | belgilarini qidiring.", "Taqiqlangan belgi bor — nom noto‘g‘ri.", "$, &, #, !, _ va probel — ruxsat."],
            [SQ("Quyidagilardan qaysi biri Windows da to‘g‘ri fayl nomi?", "hisobot_2026!.txt", ["hisobot:2026.txt", "his*obot.txt", "hisobot|2026.txt"], "Ikki nuqta, yulduzcha, | — taqiqlangan."),
             SQ("Fayl nomi odatda necha qismdan iborat?", "ikki: nom va kengaytma", ["bitta: faqat nom", "uchta: disk, nom, kengaytma", "to‘rtta"], "nom.kengaytma"),
             SQ("Kengaytma nimani bildiradi?", "fayl turini", ["fayl hajmini", "yaratilgan sanani", "disk nomini"], ".docx — Word hujjati."),
             SQ("Papka nima?", "fayllar va boshqa papkalarni guruhlovchi katalog", ["fayl turi", "dastur nomi", "disk bo‘limi"], "Papka = katalog."),
             SQ("Bitta papkada bir xil nomli ikkita fayl bo‘lishi mumkinmi?", "yo‘q, nomlar takrorlanmaydi", ["ha, istalgancha", "faqat kengaytmasi yo‘q bo‘lsa", "faqat Savatda"],
                "Bir papka ichida nom yagona."),
             SQ("Windows da fayl nomining eng katta uzunligi taxminan qancha?", "255 belgi", ["8 belgi", "11 belgi", "1024 belgi"], "Uzun nomlar — 255 tagacha.", "medium"),
             SQ("Qaysi nom noto‘g‘ri?", "ma’ruza<1>.docx", ["ma’ruza 1.docx", "ma’ruza_1.docx", "ma’ruza#1.docx"], "< va > taqiqlangan."),
             SQ("Taqiqlangan belgilar to‘plami qaysi qatorda?", "\\ / : * ? \" < > |", ["$ & # @ !", "_ - + = ~", "( ) [ ] { }"], "9 ta belgi.", "medium"),
             SQ("Qaysi fayl nomi to‘g‘ri?", "$informatika&", ["informatika?", "info:rmatika", "inform*atika"], "$ va & ruxsat etilgan."),
             O("«dars.reja.txt» faylining kengaytmasi nima (nuqtasiz yozing)?", "txt", ["Kengaytma — oxirgi nuqtadan keyingi qism.", "Javob: txt."], "medium", hint="Kengaytmani kiriting"),
             SQ("Fayl nomida probel (bo‘sh joy) bo‘lishi mumkinmi?", "ha, mumkin", ["yo‘q, taqiqlangan", "faqat boshida", "faqat kengaytmada"], "Probel ruxsat etilgan.")])

# ================= 2.2.2.02 — kengaytmalar =================
EXT = {"video": [".avi", ".mp4", ".mov", ".wmv", ".mkv", ".mpg"], "audio": [".mp3", ".wav", ".mid", ".flac", ".aac", ".ogg"],
       "rasm": [".jpg", ".png", ".gif", ".bmp", ".tiff", ".svg"], "matn": [".txt", ".docx", ".rtf", ".pdf", ".odt", ".doc"],
       "arxiv": [".zip", ".rar", ".7z"], "dastur": [".exe", ".bat", ".com", ".msi"]}


def q_only(kind, ok, bad, d="easy"):
    return SQ(f"Faqat {kind} fayllari kengaytmalari keltirilgan qatorni toping.", ", ".join(ok), [", ".join(b) for b in bad],
              f"{kind.capitalize()}: {', '.join(EXT[kind if kind in EXT else 'video'][:4])} …; boshqa turdagi kengaytma aralashgan qator — noto‘g‘ri.", d)


t02 = bilim("Fayl turlari va kengaytmalar",
            "Kengaytma bo‘yicha fayl turi: video — .avi, .mp4, .mov, .wmv, .mkv, .mpg; audio — .mp3, .wav, .mid, .flac, .aac, .ogg; rasm — "
            ".jpg, .png, .gif, .bmp, .tiff; matn/hujjat — .txt, .doc(x), .rtf, .pdf; jadval — .xlsx; taqdimot — .pptx; arxiv — .zip, .rar, "
            ".7z; bajariluvchi — .exe, .bat, .com; veb-sahifa — .html. Fayl ikki marta bosilsa, kengaytmaga bog‘langan dastur ochiladi "
            "(.doc — Word). Testda: qatordagi har bir kengaytmani tekshiring — bitta begonasi bo‘lsa, qator noto‘g‘ri.",
            Q(".flac qanday fayl?", ["audio", "video", "rasm", "arxiv"], 0, "To‘g‘ri: FLAC — siqilgan audio (sifat yo‘qotmasdan)."),
            ["Qatordagi har kengaytmani turiga ajrating.", "Bitta begona kengaytma — butun qator noto‘g‘ri.", "Chalg‘ituvchilar: .mp3 (audio) videolar ichida, .tiff (rasm) audiolar ichida."],
            [q_only("audio", [".wav", ".mid", ".flac", ".mp3", ".aac"], [[".wav", ".mp3", ".avi", ".aac"], [".mp3", ".mpeg", ".flac", ".3gp"], [".mid", ".mp4", ".ogg", ".wav"]]),
             q_only("rasm", [".jpg", ".gif", ".png"], [[".rar", ".zip", ".png"], [".rtf", ".docx", ".jpg"], [".mp3", ".mp4", ".gif"]]),
             q_only("arxiv", [".zip", ".rar", ".7z"], [[".zip", ".exe", ".rar"], [".rtf", ".txt", ".7z"], [".mov", ".zip", ".bmp"]]),
             q_only("video", [".avi", ".mkv", ".mp4"], [[".avi", ".mp3", ".mp4"], [".mkv", ".tiff", ".wmv"], [".mpg", ".mov", ".wav"]], "medium"),
             SQ("«.doc» kengaytmali faylni ikki marta bosilsa nima bo‘ladi?", "Microsoft Word ochilib, hujjat yuklanadi", ["Excel ochiladi", "fayl o‘chadi", "fayl arxivlanadi"],
                "Kengaytma dasturga bog‘langan."),
             SQ("Bajariluvchi (dastur) fayl kengaytmasi qaysi?", ".exe", [".txt", ".jpg", ".mp3"], "Executable — .exe."),
             SQ("Elektron jadval fayli kengaytmasi qaysi?", ".xlsx", [".pptx", ".docx", ".html"], "Excel — .xlsx."),
             SQ("Taqdimot fayli kengaytmasi qaysi?", ".pptx", [".xlsx", ".rtf", ".bmp"], "PowerPoint — .pptx."),
             SQ("Veb-sahifa fayli kengaytmasi qaysi?", ".html", [".exe", ".wav", ".zip"], "HyperText Markup Language."),
             SQ("Audiofayl nima?", "raqamli shakldagi tovush axborotini saqlovchi fayl", ["tasvirli fayl", "matnli hujjat", "arxivlangan fayl"], "Audio — tovush."),
             SQ("Qaysi kengaytma rasm faylini bildirmaydi?", ".wav", [".bmp", ".png", ".tiff"], ".wav — audio.", "medium"),
             SQ("PDF formatidagi fayl qaysi turga kiradi?", "hujjat (sahifali matn)", ["audio", "video", "arxiv"], "Portable Document Format.")])

# ================= 2.2.2.03 — to'liq yo'l =================


def parts(path):
    disk, *dirs, name = path.split("\\")
    return disk, dirs, name


def q_path_field(path, field, d="easy"):
    disk, dirs, name = parts(path)
    stem, _, ext = name.rpartition(".")
    if field == "dir":
        return SQ(f"Faylning to‘liq nomi {path}. Fayl joylashgan (joriy) katalog qaysi?", dirs[-1], [disk, name, dirs[0] if dirs[0] != dirs[-1] else stem],
                  "To‘liq nomda fayl nomidan oldingi oxirgi papka — joriy katalog.", d)
    if field == "depth":
        return O(f"Faylning to‘liq nomi {path}. Fayl diskning bosh katalogidan necha daraja ichkarida (nechta papka ichida)?", len(dirs),
                 [f"Disk va fayl nomi orasidagi papkalar: {', '.join(dirs)}.", f"Javob: {len(dirs)}."], d)
    if field == "ext":
        return O(f"Faylning to‘liq nomi {path}. Faylning kengaytmasi nima (nuqtasiz yozing)?", ext, ["Kengaytma — oxirgi nuqtadan keyingi qism.", f"Javob: {ext}."], d,
                 hint="Kengaytmani kiriting")
    if field == "name":
        return SQ(f"Faylning to‘liq nomi {path}. Faylning nomi (kengaytmasi bilan) qaysi?", name, [stem, dirs[-1], path.rpartition("\\")[0]],
                  "Fayl nomi — oxirgi \\ dan keyingi qism.", d)
    if field == "folder":
        return SQ(f"Faylning to‘liq nomi {path}. Fayl joylashgan papkaning to‘liq yo‘li qaysi?", path.rpartition("\\")[0],
                  [path, disk + "\\" + dirs[0], "\\".join(dirs)], "To‘liq yo‘l — diskdan joriy katalogacha.", d)


t03 = tur("Papkalar daraxti va to‘liq yo‘l", "hisob", [
    T("Diskdan faylgacha",
      "Faylning to‘liq nomi (yo‘li): disk\\papka\\…\\papka\\fayl.kengaytma. C:\\ — diskning bosh (ildiz) katalogi; undan keyingi papkalar — "
      "katalog ostilari; fayl nomidan oldingi oxirgi papka — joriy katalog (fayl joylashgan); oxirgi qism — fayl nomi; nuqtadan keyin — "
      "kengaytma, undan oldin — xususiy nom. Testda tez yo‘l: yo‘lni \\ bo‘yicha qismlarga bo‘ling va har qismga vazifasini yozing."),
    TB("C:\\Program Files\\PostgreSQL\\school.sql", ["Qism", "Vazifasi"], [["C:", "diskning bosh katalogi"], ["Program Files", "bosh katalogning katalog ostisi"],
                                                                         ["PostgreSQL", "fayl joylashgan joriy katalog"], ["school.sql", "fayl nomi (school — xususiy nom, sql — kengaytma)"]]),
    Q("D:\\Maktab\\9-sinf\\jadval.xlsx da joriy katalog qaysi?", ["9-sinf", "Maktab", "D:", "jadval.xlsx"], 0, "To‘g‘ri: fayl nomidan oldingi oxirgi papka."),
], [M("Qismlarga bo‘lish", ["Yo‘lni \\ belgisi bo‘yicha bo‘ling.", "Birinchisi — disk (bosh katalog), oxirgisi — fayl nomi.", "Fayl nomidan oldingi — joriy katalog; o‘rtadagilar — katalog ostilari."])],
    [q_path_field("D:\\Maktab\\9-sinf\\jadval.xlsx", "dir"), q_path_field("C:\\Users\\Ali\\Hujjatlar\\Ish\\reja.docx", "depth", "medium"),
     q_path_field("E:\\Foto\\2026\\Yoz\\dengiz.jpg", "ext"), q_path_field("C:\\Dasturlar\\Python\\loyiha\\main.py", "name"),
     q_path_field("D:\\Kutubxona\\Badiiy\\roman.pdf", "folder", "medium"), q_path_field("C:\\A\\B\\C\\D\\E\\fayl.txt", "depth", "easy"),
     q_path_field("F:\\Musiqa\\Klassika\\Motsart\\sonata.mp3", "dir", "medium"), q_path_field("C:\\Windows\\System32\\drivers\\etc\\hosts.txt", "folder", "hard"),
     SQ("Qaysi yozuv C diskining bosh (ildiz) katalogini bildiradi?", "C:\\ (disk harfi, ikki nuqta, teskari chiziq)", ["C:\\Users", "\\Users\\C", "C.\\"],
        "Bosh katalog — disk harfi, ikki nuqta va \\.", "medium"),
     SQ("C:\\Program Files\\PostgreSQL\\school.sql yo‘lida «Program Files» nima?", "bosh katalogning katalog ostisi", ["fayl joylashgan joriy katalog", "fayl nomi", "diskning bosh katalogi"],
        "Ildizdan keyingi birinchi papka — katalog osti.", "medium"),
     SQ("«school.sql» faylida «school» nima?", "faylning xususiy nomi", ["kengaytma", "joriy katalog", "disk nomi"], "Nuqtadan oldingi qism — xususiy nom.")])

# ================= 2.2.2.04 — ko'chirilganda yo'l =================


def q_move(path, target, d="medium"):
    name = path.rpartition("\\")[2]
    new = target.rstrip("\\") + "\\" + name
    disk, dirs, _ = parts(path)
    wrong = [target.rstrip("\\") + "\\" + dirs[-1] + "\\" + name, path, target.rstrip("\\") + "\\" + "\\".join(dirs) + "\\" + name]
    return SQ(f"{path} fayli {target} papkasiga ko‘chirildi. Faylning yangi to‘liq nomi qaysi?", new, wrong,
              "Ko‘chirilganda fayl nomi saqlanadi, yo‘l — yangi papkaning yo‘li.", d)


def q_up(path, d="medium"):
    head, _, name = path.rpartition("\\")
    up = head.rpartition("\\")[0]
    new = up + "\\" + name
    return SQ(f"{path} fayli bir daraja yuqoridagi papkaga ko‘chirildi. Yangi to‘liq nomi qaysi?", new,
              [head + "\\" + name.replace(".", "_up."), up.rpartition("\\")[0] + "\\" + name, head + "\\..\\" + name.split('.')[0]],
              "Bir daraja yuqori — joriy katalogning ota papkasi.", d)


def q_rename_folder(path, old, newname, d="hard"):
    new = path.replace("\\" + old + "\\", "\\" + newname + "\\")
    return SQ(f"{path} faylidagi «{old}» papkasi «{newname}» deb qayta nomlandi. Faylning yangi to‘liq nomi qaysi?", new,
              [path, path.replace(old, newname + "\\" + old), path.rsplit("\\", 1)[0] + "\\" + newname + "\\" + path.rsplit("\\", 1)[1]],
              "Papka nomi o‘zgarsa, uning ichidagi barcha fayllar yo‘lida ham o‘zgaradi.", d)


t04 = tur("Fayl ko‘chirilganda yoki papka nomi o‘zgarganda yo‘l", "hisob", [
    T("Nom saqlanadi, yo‘l almashadi",
      "Fayl ko‘chirilsa nomi o‘zgarmaydi, yangi to‘liq nom = yangi papka yo‘li + \\ + fayl nomi. Papka ko‘chirilsa yoki qayta "
      "nomlansa, uning ichidagi hamma fayllar yo‘li ham o‘zgaradi. «Bir daraja yuqoriga» — joriy katalogning ota papkasiga. Nusxa "
      "(kopiya) olinsa — asl fayl joyida qoladi, nusxa yangi papkada. Testda tez yo‘l: avval fayl nomini ajratib oling, keyin unga yangi yo‘lni ulang."),
    Q("C:\\A\\f.txt fayli D:\\B ga ko‘chirildi. Yangi nomi?", ["D:\\B\\f.txt", "D:\\B\\A\\f.txt", "C:\\B\\f.txt", "D:\\f.txt"], 0, "To‘g‘ri: yangi papka + fayl nomi."),
], [M("Ulash", ["Fayl nomini (oxirgi qismni) ajrating.", "Yangi papkaning to‘liq yo‘lini yozing.", "Ularni \\ bilan ulang."])],
    [q_move("C:\\Hujjatlar\\Ish\\reja.docx", "D:\\Arxiv"), q_move("E:\\Foto\\2025\\oila.jpg", "E:\\Albom\\Eski", "easy"),
     q_move("C:\\Users\\Ali\\Desktop\\test.py", "C:\\Users\\Ali\\Loyiha\\src", "hard"), q_up("D:\\Maktab\\9-sinf\\Algebra\\test.docx"),
     q_up("C:\\Dasturlar\\Python\\eski\\main.py", "easy"), q_rename_folder("C:\\Maktab\\Sinf9\\Fizika\\lab1.docx", "Sinf9", "Sinf10"),
     q_rename_folder("D:\\Ish\\Hisobot\\2026\\yanvar.xlsx", "Hisobot", "Hisobotlar", "medium"),
     SQ("Fayldan nusxa olib boshqa papkaga qo‘yilsa, asl fayl qayerda bo‘ladi?", "eski joyida qoladi", ["o‘chib ketadi", "Savatga tushadi", "yangi papkaga ko‘chadi"],
        "Nusxa olish — asl joyida qoladi, ko‘chirish — joyidan ketadi."),
     SQ("Papka ko‘chirilsa uning ichidagi fayllarga nima bo‘ladi?", "ular ham papka bilan birga ko‘chadi", ["eski joyda qoladi", "o‘chib ketadi", "nomi o‘zgaradi"],
        "Papka — butun tarkibi bilan."),
     q_move("F:\\Musiqa\\pop\\qo‘shiq.mp3", "F:\\Musiqa\\Saralangan"),
     q_up("E:\\Kitoblar\\Badiiy\\Roman\\Tarixiy\\kitob.pdf", "hard")])

# ================= 2.2.2.05–06 — maskalar =================


def rx(mask):
    return re.compile("".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in mask))


def match(mask, name):
    return rx(mask).fullmatch(name) is not None


MASK_RULE = "* — istalgan sondagi (bo‘sh ham) belgi, ? — aynan bitta belgi"


def q_mask_one(mask, names, good=True, d="medium"):
    ok = [n for n in names if match(mask, n) == good]
    assert len(ok) == 1, (mask, ok)
    other = [n for n in names if n not in ok]
    word = "mos keladigan" if good else "mos kelmaydigan"
    return SQ(f"Quyidagi fayl nomlaridan qaysi biri {mask} maskasiga {word}? ({MASK_RULE})", ok[0], other,
              f"Har nomni maskaga belgima-belgi solishtiramiz; {ok[0]} — yagona {word}.", d)


def q_mask_count(mask, names, d="medium"):
    ok = [n for n in names if match(mask, n)]
    return O(f"Papkada fayllar: {', '.join(names)}. Ulardan nechtasi {mask} maskasiga mos keladi? ({MASK_RULE})", len(ok),
             [f"Mos keladiganlar: {', '.join(ok) if ok else 'yo‘q'}.", f"Javob: {len(ok)}."], d)


def q_which_mask(names, masks, d="hard"):
    ok = [m for m in masks if all(match(m, n) == (n in names[0]) for n in names[0] + names[1])]
    assert len(ok) == 1, ok
    return SQ(f"Papkada fayllar: {', '.join(names[0] + names[1])}. Quyidagi maskalardan qaysi biri faqat {', '.join(names[0])} fayllarini tanlaydi?",
              ok[0], [m for m in masks if m != ok[0]], f"Har maskani barcha fayllarga sinab ko‘ramiz; faqat {ok[0]} kerakli to‘plamni beradi.", d)


t05 = tur("Fayl nomi maskalari: * va ?", "hisob", [
    T("Belgima-belgi solishtiring",
      "Maska — fayllarni guruhlab qidirish shabloni. «?» — aynan bitta istalgan belgi; «*» — istalgan sondagi belgilar (hech narsa "
      "ham). Qolgan belgilar o‘z o‘rnida aynan turishi kerak. *.txt — barcha .txt fayllar; ???.* — nomi 3 belgili fayllar; a*.doc? — "
      "a bilan boshlanib, kengaytmasi doc va yana bitta belgi (docx, docm). Testda tez yo‘l: avval uzunlikni tekshiring (? lar soni), "
      "keyin qat’iy harflar o‘rnini."),
    TB("Misollar", ["Maska", "Mos", "Mos emas"], [["*.txt", "a.txt, reja.txt", "reja.doc"], ["???.*", "abc.doc", "abcd.doc"], ["a*b.?x", "ab.ex, axyb.tx", "ab.txt"]]),
    Q("?a*.txt maskasiga qaysi nom mos?", ["data.txt", "art.txt", "tab.doc", "a.txt"], 0, "To‘g‘ri: d — ?, a — a, ta — *."),
], [M("Solishtirish", ["Nom va kengaytmani alohida tekshiring.", "? — bitta belgi o‘rni, * — istalgan qism.", "Qat’iy harflar o‘z joyida bo‘lishini tekshiring."]),
    M("Variantlarni chiqarish", ["Uzunligi mos kelmaydigan nomlarni tashlang.", "Kengaytmasi mos kelmaydiganlarni tashlang.", "Qolganini harfma-harf tekshiring."])],
    [q_mask_one("??mp?a*.*", ["template.sys", "incomplate.txt", "company.doc", "temperature.dll"], d="hard"),
     q_mask_one("*o??.*", ["password.doc", "world.doc", "loader.docx", "around.dxt"]),
     q_mask_one("?a*.txt", ["data.txt", "art.txt", "tab.doc", "a.txt"], d="easy"),
     q_mask_one("*.d?c", ["reja.doc", "reja.docx", "reja.dc", "reja.dxcx"]),
     q_mask_one("a?b*.*", ["axb.txt", "ab.txt", "acdb.txt", "bab.doc"], d="easy"),
     q_mask_one("*e?t*.??", ["text.txt", "test.py", "ent.js", "rest.cs"], good=False),
     q_mask_count("*.txt", ["a.txt", "b.doc", "c.txt", "txt.doc", "d.txt.bak"], "easy"),
     q_mask_count("???.*", ["abc.doc", "ab.txt", "abcd.py", "xyz.c", "123.zip"]),
     q_mask_count("*a?.*", ["data.txt", "java.doc", "ana.py", "aab.c", "bar.zip"], "hard"),
     q_mask_one("s*r?.???", ["sorry.txt", "server.log", "sort.py", "start.docx"]),
     SQ("«*» belgisi maskada nimani bildiradi?", "istalgan sondagi (bo‘sh ham) belgilarni", ["aynan bitta belgini", "faqat raqamlarni", "faqat nuqtani"], "* — ko‘p belgi, ? — bitta.")])

t06 = tur("Maskalar bo‘yicha murakkab masalalar", "hisob", [
    T("Shart bo‘yicha maska tanlash",
      "Murakkab savollarda: berilgan fayllardan aynan kerakli guruhni ajratadigan maskani topish yoki ko‘p belgili maskaga (??mp?a*.*?*) "
      "mos nomni topish. Usul: har maskani har faylga sinab ko‘ring — kerakli fayllarning hammasi mos, qolganlarining birortasi ham "
      "mos kelmasligi shart. «*?*» — kamida bitta belgi; «.*» — nuqta albatta bo‘lishi kerak. Testda tez yo‘l: «ortiqcha» fayl tanlaydigan maskani darhol chiqarib tashlang."),
    Q("*.?? maskasi qaysi kengaytmali fayllarni tanlaydi?", ["ikki belgili (.py, .js)", "istalgan kengaytmali", "uch belgili", "kengaytmasiz"], 0,
      "To‘g‘ri: ?? — aynan ikki belgi."),
], [M("Sinab chiqish", ["Har maskani fayllar ro‘yxatiga qo‘llang.", "Kerakli fayl tanlanmasa yoki ortiqcha fayl tanlansa — maska noto‘g‘ri.", "Faqat kerakli to‘plamni beradigani — javob."])],
    [q_which_mask([["data.txt", "date.txt"], ["dart.txt", "data.doc", "dat.txt"]], ["dat?.txt", "da*.txt", "d*t*.*", "dat*.*"]),
     q_which_mask([["a1.py", "a2.py"], ["a10.py", "b1.py", "a1.pyc"]], ["a?.py", "a*.py", "?1.py", "a?.py*"]),
     q_which_mask([["rasm1.jpg", "rasm2.png"], ["rasm1.txt", "foto.jpg", "rasm12.jpg"]], ["rasm?.?n?", "rasm?.??g", "rasm*.*g", "*.?p?"]),
     q_mask_count("*?.?*", ["a.b", ".txt", "x.", "ab.cd", "abc"], "hard"),
     q_mask_one("*a?*.*?", ["papka.zip", "a.txt", "da.c", "xa.y"], d="hard"),
     q_mask_count("?*?.d*", ["ab.doc", "a.doc", "abc.d", "xy.txt", "abcd.docx"], "hard"),
     q_mask_one("*1?.*", ["rasm12.jpg", "rasm1.jpg", "rasm21.jpg", "1.jpg"]),
     q_which_mask([["hisob2025.xlsx", "hisob2026.xlsx"], ["hisob2026.docx", "hisob26.xlsx", "reja2025.xlsx"]], ["hisob20??.xlsx", "hisob*.xls?", "*20??.*", "hisob??.xlsx"]),
     q_mask_count("*.*", ["a.txt", "b", "c.d.e", "f."], "medium"),
     q_mask_one("??*.??", ["abc.py", "ab.txt", "a.js", "abc.c"], d="medium"),
     SQ("«?*» maskasi nechta belgidan iborat nomlarni tanlaydi?", "kamida bitta belgili", ["aynan bitta belgili", "bo‘sh nomlarni ham", "faqat ikki belgili"],
        "? — bitta majburiy, * — qolgani (bo‘sh ham).", "medium")])

# ================= 2.2.2.07 — qidiruv =================
t07 = bilim("Windows qidiruv operatorlari",
            "Provodnik (File Explorer) qidiruv maydonida: *.pdf — barcha pdf fayllar; test* — nomi «test» bilan boshlanadiganlar; "
            "name:test — nomida «test» bor fayllar; ext:.docx yoki kind:document — tur bo‘yicha; date: (datemodified:) — o‘zgartirilgan "
            "sana bo‘yicha (date:2026, date:today); size:>10MB yoki size:large — hajm bo‘yicha; «…» qo‘shtirnoq — aniq ibora; AND, OR, NOT — "
            "shartlarni birlashtirish. Testda: operator nomi nimani filtrlashini bildiradi (name — nom, date — sana, size — hajm, kind — tur).",
            Q("size:>100MB yozuvi nimani topadi?", ["hajmi 100 Mbaytdan katta fayllarni", "nomida 100MB bor fayllarni", "100 ta faylni", "2026-yilgi fayllarni"], 0,
              "To‘g‘ri: size — hajm bo‘yicha filtr."),
            ["Operator nomini o‘qing: name — nom, date — sana, size — hajm, kind/ext — tur.", "* — istalgan qism: test* — boshlanadi, *test — tugaydi.", "OR — biri, AND — ikkalasi, NOT — istisno."],
            [SQ("*.pdf yozuvi nimani qidiradi?", "barcha .pdf kengaytmali fayllarni", ["nomi pdf bo‘lgan papkani", "faqat bitta pdf faylni", "pdf so‘zi bor matnni"], "* — istalgan nom."),
             SQ("test* yozuvi nimani qidiradi?", "nomi «test» bilan boshlanuvchi fayllarni", ["nomi aynan «test» bo‘lgan fayllarni", "«test» bilan tugaydigan fayllarni", "barcha .test fayllarni"],
                "* oxirida — boshlanish sharti."),
             SQ("date:2026 yozuvi nimani qiladi?", "2026-yilga tegishli fayllarni saralaydi", ["2026 ta faylni ko‘rsatadi", "nomida 2026 bor fayllarni topadi", "hajmi 2026 bayt fayllarni"],
                "date — sana bo‘yicha."),
             SQ("kind:music yozuvi nimani topadi?", "musiqa (audio) fayllarini", ["«music» nomli papkani", "video fayllarni", "katta fayllarni"], "kind — fayl turi."),
             SQ("Faqat .docx fayllarni topish uchun qaysi yozuv to‘g‘ri?", "ext:.docx", ["size:.docx", "date:.docx", "name:docx*size"], "ext — kengaytma.", "medium"),
             SQ("Aniq iborani qidirish uchun so‘zlar nima bilan o‘raladi?", "qo‘shtirnoq bilan", ["yulduzcha bilan", "so‘roq belgisi bilan", "qavs bilan"], "\"yillik hisobot\"."),
             SQ("hisobot OR reja yozuvi nimani topadi?", "nomida hisobot yoki reja bor fayllarni", ["ikkalasi ham bor fayllarni", "hech birini", "faqat reja fayllarini"], "OR — yoki.", "medium"),
             SQ("date:today yozuvi nimani topadi?", "bugun o‘zgartirilgan fayllarni", ["bugungi sanani", "eng eski fayllarni", "barcha fayllarni"], "today — bugun."),
             SQ("hisobot NOT 2025 yozuvi nimani topadi?", "nomida hisobot bor, lekin 2025 yo‘q fayllarni", ["hisobot va 2025 ikkalasi bor fayllarni", "faqat 2025 fayllarini",
                                                                                                       "hech narsani"], "NOT — istisno.", "medium"),
             SQ("Qidiruv maydoniga *.jpg OR *.png yozilsa nima topiladi?", "barcha jpg va png rasmlar", ["faqat jpg rasmlar", "hech narsa", "nomida OR bor fayllar"], "OR — ikkala tur."),
             SQ("Windows 11 da fayllarni qidirish odatda qayerda bajariladi?", "Provodnik (File Explorer) qidiruv maydonida", ["Savatda", "BIOS da", "vazifalar panelidagi soatda"],
                "Explorer — o‘ng yuqoridagi qidiruv maydoni.")])

# ================= dars boshidagi attestatsiya savollari =================
ATT = {
    # 18234 (Attestatsiya 2022-10)
    "2.2.2.01": A("Attestatsiya, 2022-oktabr", 0, SQ("Fayl nomi to‘g‘ri yozilgan qatorni toping.", "$informatika&", ["informatika?", "info:rmatika", "inform*atika"],
                                                     "? : * — taqiqlangan; $ va & ruxsat etilgan.")),
    # 18321 (Attestatsiya 2026)
    "2.2.2.02": A("Attestatsiya, 2026", 0, SQ("Faqat videofayllar formatlari keltirilgan javobni aniqlang.", "*.mpg, *.mov, *.wmv",
                                              ["*.mp3, *.wav, *.tiff", "*.png, *.mp4, *.pptx", "*.mp3, *.wmv, *.mov"], ".mp3 — audio, .png — rasm, .pptx — taqdimot.")),
    # 18291 (Attestatsiya 2026), 17902 (2024-05)
    "2.2.2.03": A("Attestatsiya, 2026", 0, SQ("Faylning to‘liq nomi C:\\Program Files\\PostgreSQL\\school.sql. Moslikni toping: 1) C: 2) Program Files 3) PostgreSQL 4) school.sql; "
                                              "a) fayl joylashgan joriy katalog b) diskning bosh katalogi c) fayl nomi d) bosh katalogning katalog osti e) faylning xususiy nomi",
                                              "1-b, 2-d, 3-a, 4-c", ["1-b, 2-a, 3-d, 4-e", "1-b, 2-d, 3-e, 4-c", "1-a, 2-b, 3-d, 4-e"],
                                              "school.sql — to‘liq fayl nomi (c); xususiy nom — faqat school.", "medium")),
    "2.2.2.04": A("Attestatsiyaga o‘xshash savol", 0, q_move("C:\\Program Files\\PostgreSQL\\school.sql", "D:\\Zaxira")),
    "2.2.2.05": A("Attestatsiyaga o‘xshash savol", 0, q_mask_one("*oo?.*", ["room.txt", "robot.py", "world.doc", "photo1.jpg"], d="medium")),
    # 17965 (Attestatsiya 2024-04)
    "2.2.2.06": A("Attestatsiya, 2024-aprel", 0, q_mask_one("??mp?a*.*?*", ["template.sys", "incomplate.txt", "company.doc", "temperature.dll"], d="hard")),
    # 19533 (Attestatsiya 2026-10)
    "2.2.2.07": A("Attestatsiya, 2026-oktabr", 0, SQ("Qidiruv parametrlarini tavsifi bilan moslang: 1) *.pdf 2) test* 3) Date: 2026… 4) Name: test; a) nomi aynan «test» bo‘lgan fayllar "
                                                     "(kengaytmasi har qanday) b) faqat 2026-yilga tegishli fayllar c) nomi «test» bilan boshlanuvchi fayllar d) barcha .pdf hujjatlar",
                                                     "1 - d, 2 - c, 3 - b, 4 - a", ["1 - d, 2 - a, 3 - b, 4 - c", "1 - c, 2 - d, 3 - b, 4 - a", "1 - a, 2 - c, 3 - b, 4 - d"],
                                                     "* oxirida — boshlanish; Name: — nom bo‘yicha.", "medium")),
}

if __name__ == "__main__":
    yoz("2.2.2", [("2.2.2.01", [t01]), ("2.2.2.02", [t02]), ("2.2.2.03", [t03]), ("2.2.2.04", [t04]), ("2.2.2.05", [t05]),
                  ("2.2.2.06", [t06]), ("2.2.2.07", [t07])], ATT)

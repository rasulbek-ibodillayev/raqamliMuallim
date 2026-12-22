"""2.2.2 Fayllar va papkalar — moslashtirish va ko'p javobli savollar.
Maskaga moslik fnmatch bilan hisoblanadi (Windows: katta-kichik harf farqlanmaydi)."""
import fnmatch
import ntpath

from savol_xil_yordam import K, KX, M, add


def mos(name: str, mask: str) -> bool:
    return fnmatch.fnmatch(name.lower(), mask.lower())


def ko(mask: str, names: list[str], tur: int = 0):
    """Maskaga mos keladigan barcha fayllarni belgilash."""
    return KX(tur, f"Qaysi fayl nomlari {mask} maskasiga mos keladi? (* — istalgan sondagi (bo‘sh ham) belgi, "
                   f"? — aynan bitta belgi). Barcha to‘g‘ri javoblarni belgilang.",
              [(n, mos(n, mask)) for n in names],
              ["Maskani belgima-belgi solishtiring: ? — aynan bitta belgi, * — istalgan qism (bo‘sh ham).",
               "Mos keladiganlar: " + ", ".join(n for n in names if mos(n, mask)) + "."])


FILES6 = ["data.txt", "date.txt", "dart.txt", "data.doc", "dat.txt"]
PATHS = [r"C:\Maktab\9-sinf\jadval.xlsx", r"D:\Rasmlar\2025\yoz\dengiz.png", r"E:\Loyiha\main.py"]

QS = {
    "2.2.2.01": [
        K(0, "Qaysilari Windows da to‘g‘ri fayl nomlari? Barcha to‘g‘ri javoblarni belgilang.",
          ["hisobot_2026.txt", "reja (yangi).docx", "9-sinf ro‘yxati.xlsx", "savol?.txt", "a:b.txt"], [0, 1, 2],
          ["Windows fayl nomida \\ / : * ? \" < > | belgilari ishlatilmaydi.", "«?» va «:» bor nomlar — noto‘g‘ri."]),
        M(0, "Fayl nomi qismini misol bilan moslashtiring (fayl: «hisobot.docx»).", [
            ("nom", "hisobot"), ("kengaytma", "docx"), ("ajratuvchi belgi", "nuqta (.)"), ("kengaytma bildiradi", "fayl turini")],
            ["Fayl nomi ikki qismdan iborat: nom va kengaytma.", "Ular nuqta bilan ajratiladi, kengaytma — fayl turi."], difficulty="easy"),
    ],
    "2.2.2.02": [
        M(0, "Kengaytmani fayl turi bilan moslashtiring.", [
            (".mp3", "audio"), (".mp4", "video"), (".png", "rasm"), (".docx", "matnli hujjat"), (".exe", "bajariluvchi dastur")],
            ["Har kengaytma qaysi dastur bilan ochilishini eslang.", "mp3 — tovush, mp4 — video, png — rasm, docx — Word, exe — dastur."],
            difficulty="easy"),
        K(0, "Qaysilari video fayl kengaytmalari? Barcha to‘g‘ri javoblarni belgilang.",
          [".avi", ".mkv", ".mov", ".wav", ".gif"], [0, 1, 2],
          ["Video kengaytmalarini eslang.", ".wav — audio, .gif — rasm (animatsiya)."]),
    ],
    "2.2.2.03": [
        M(0, rf"Faylning to‘liq nomi {PATHS[1]}. Qismni uning qiymati bilan moslashtiring.", [
            ("disk", "D:"), ("joriy (fayl turgan) papka", "yoz"), ("fayl nomi", "dengiz.png"), ("ildiz papkadagi papka", "Rasmlar")],
            ["To‘liq nom: disk\\papka\\…\\fayl. Oxirgi qism — fayl, undan oldingisi — joriy papka.",
             r"D: — disk; Rasmlar — ildizdagi papka; yoz — joriy papka; dengiz.png — fayl."]),
        KX(0, rf"Faylning to‘liq nomi {PATHS[0]}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("fayl C diskida joylashgan", True), ("fayl 9-sinf papkasida turibdi", ntpath.basename(ntpath.dirname(PATHS[0])) == "9-sinf"),
            ("fayl kengaytmasi xlsx", PATHS[0].endswith(".xlsx")), ("fayl Maktab papkasida bevosita turibdi", False),
            ("fayl nomi jadval.docx", False)],
           ["Yo‘lni «\\» bo‘yicha qismlarga ajrating.", "Fayl 9-sinf papkasida, u esa Maktab ichida; kengaytma — xlsx."]),
    ],
    "2.2.2.04": [
        M(0, r"C:\Hujjatlar\Ish\reja.docx fayli bilan amal bajarildi. Amalni faylning yangi to‘liq nomi bilan moslashtiring.", [
            (r"D:\Arxiv papkasiga ko‘chirildi", r"D:\Arxiv\reja.docx"),
            (r"Ish papkasi nomi Loyiha ga o‘zgartirildi", r"C:\Hujjatlar\Loyiha\reja.docx"),
            (r"fayl nomi plan.docx ga o‘zgartirildi", r"C:\Hujjatlar\Ish\plan.docx"),
            (r"Ish papkasi D:\ ga ko‘chirildi", r"D:\Ish\reja.docx")],
            ["Ko‘chirishda faqat fayl turgan joy o‘zgaradi, nomi saqlanadi.",
             "Papka nomi o‘zgarsa — yo‘lning shu qismi o‘zgaradi; papka ko‘chsa — u ichidagi fayl ham birga ko‘chadi."]),
        K(0, r"E:\Foto\2025\oila.jpg fayli E:\Albom papkasiga ko‘chirildi. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          [r"yangi to‘liq nom E:\Albom\oila.jpg", "fayl nomi o‘zgarmadi", "fayl o‘sha diskda qoldi",
           r"yangi to‘liq nom E:\Albom\2025\oila.jpg", "fayl kengaytmasi o‘zgardi"], [0, 1, 2],
          ["Ko‘chirilgan fayl yangi papka ichiga to‘g‘ridan-to‘g‘ri tushadi.", "2025 papkasi ko‘chirilmagan, kengaytma o‘zgarmaydi."]),
    ],
    "2.2.2.05": [
        M(0, "Maskani unga mos keladigan fayl nomi bilan moslashtiring (har maskaga ro‘yxatdan faqat bittasi mos keladi).",
          [("?a*.txt", "data.txt"), ("*.d?c", "ma’ruza.doc"), ("??.*", "ab.py"), ("r*t.*", "rasmlar_set.png")],
          ["Har maskani ro‘yxatdagi nomlar bilan belgima-belgi solishtiring.",
           "?a*.txt — ikkinchi harf «a»; *.d?c — kengaytma d_c; ??.* — nom 2 belgi; r*t.* — r bilan boshlanib t bilan tugaydi."]),
        ko("*o??.*", ["password.doc", "photo.png", "logo.svg", "robot.py", "zoom.exe"]),
    ],
    "2.2.2.06": [
        M(0, f"Papkada fayllar: {', '.join(FILES6)}. Maskani u tanlaydigan fayllar bilan moslashtiring.",
          [(mask, ", ".join(n for n in FILES6 if mos(n, mask))) for mask in ("dat?.txt", "da*.txt", "*.doc", "d??.*")],
          ["Har maska uchun ro‘yxatdagi har bir nomni tekshiring.", "? — aynan bitta belgi, * — istalgan qism (bo‘sh ham)."]),
        ko("dat?.txt", ["data.txt", "date.txt", "dat.txt", "data.doc", "data1.txt"]),
        ko("a?*.py", ["a1.py", "a10.py", "ab.py", "a.py", "b1.py"]),
    ],
    "2.2.2.07": [
        M(0, "Windows qidiruv so‘rovini u topadigan fayllar bilan moslashtiring.", [
            ("*.pdf", "barcha .pdf kengaytmali fayllar"), ("test*", "nomi «test» bilan boshlanuvchi fayllar"),
            ("*2025*", "nomida «2025» bor fayllar"), ("???.*", "nomi aynan 3 belgidan iborat fayllar")],
            ["* — istalgan qism, ? — aynan bitta belgi.", "Maska qayerda yulduzcha va so‘roq turganiga qarang."]),
        ko("*2025*.*", ["hisobot2025.docx", "2025_reja.xlsx", "foto_2025_yoz.jpg", "hisobot2024.docx", "reja.txt"]),
    ],
}

# M dagi maskalar tekshiruvi: har maska ro'yxatdan aynan bitta nomga mos kelsin
_names = ["data.txt", "ma’ruza.doc", "ab.py", "rasmlar_set.png"]
for _mask, _right in [("?a*.txt", "data.txt"), ("*.d?c", "ma’ruza.doc"), ("??.*", "ab.py"), ("r*t.*", "rasmlar_set.png")]:
    assert [n for n in _names if mos(n, _mask)] == [_right], (_mask, [n for n in _names if mos(n, _mask)])

if __name__ == "__main__":
    add("2.2.2", QS)

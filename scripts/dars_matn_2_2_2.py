"""2.2.2 Fayl yo'li va fayl nomi maskalari — dars matni (20.12)."""
from dars_matn_yordam import C, MM, SB, T, TB, yoz

D01 = [
    T("Fayl va papka", """
**Fayl** — tashqi xotirada nomlangan, yaxlit saqlanadigan ma’lumotlar to‘plami. **Papka (katalog)** — fayllar va boshqa papkalarni guruhlash uchun xizmat qiladi.

Fayl nomi ikki qismdan iborat: **nom** va **kengaytma**, ular nuqta bilan ajratiladi: hisobot.docx. Kengaytma fayl turini bildiradi.
"""),
    T("Fayl nomi qoidalari (Windows)", """
- Nom 255 belgigacha bo‘lishi mumkin; harflar, raqamlar, probel va ko‘p belgilar ruxsat etiladi.
- **Taqiqlangan belgilar:** \\ / : * ? " < > |
- Bir papkada bir xil nomli ikki fayl bo‘lmaydi (katta-kichik harf farqlanmaydi).

Shuning uchun $informatika& yoki hisobot_2026!.txt — to‘g‘ri nom, a?b.txt yoki ish:1.doc — noto‘g‘ri.
"""),
    C("Attestatsiyada diqqat", """
Taqiqlangan 9 ta belgini yod oling: **\\ / : * ? " < > |**. $, &, !, _, #, % kabi belgilar ruxsat etiladi.
"""),
]

D02 = [
    TB("Fayl turlari va kengaytmalar", ["Tur", "Kengaytmalar"], [
        ["Matn va hujjat", ".txt, .doc, .docx, .rtf, .pdf, .odt"],
        ["Jadval", ".xls, .xlsx, .csv"], ["Taqdimot", ".ppt, .pptx"],
        ["Rasm", ".jpg, .jpeg, .png, .gif, .bmp, .tif, .svg"],
        ["Audio", ".mp3, .wav, .mid, .flac, .aac, .wma, .ogg"],
        ["Video", ".mp4, .avi, .mpg, .mov, .wmv, .mkv"],
        ["Arxiv", ".zip, .rar, .7z"], ["Dastur", ".exe, .com, .bat, .msi"],
        ["Veb va kod", ".html, .css, .js, .py, .sql"],
    ]),
    C("Attestatsiyada diqqat", """
Variantdagi **barcha** kengaytmalar bitta turga tegishli bo‘lishi kerak: bitta .gif yoki .doc aralashgan variant noto‘g‘ri. .mid — audio (MIDI), .mpg — video, .tif — rasm.
"""),
]

D03 = [
    T("Papkalar daraxti", """
Diskdagi papkalar **daraxt** ko‘rinishida tuziladi. Eng yuqorida — diskning **bosh (ildiz) katalogi** (C:\\), uning ichida papkalar, ular ichida yana papkalar va fayllar.

**Faylning to‘liq nomi (yo‘li)** — diskdan faylgacha bo‘lgan barcha papkalar, teskari chiziq (\\) bilan ajratiladi.
"""),
    MM("C:\\Program Files\\PostgreSQL\\school.sql", """
flowchart TD
  C["C:\\ — diskning bosh katalogi"] --> P["Program Files — bosh katalogdagi papka"]
  P --> Q["PostgreSQL — joriy katalog"]
  Q --> F["school.sql — fayl nomi"]
""", "Papkalar daraxti: C disk bosh katalogi, uning ichida Program Files, uning ichida PostgreSQL (joriy katalog) va school.sql fayli"),
    T("Yo‘lni o‘qish", """
C:\\Users\\Ali\\Hujjatlar\\Ish\\reja.docx:
- disk — **C:**;
- fayl joylashgan **joriy katalog** — Ish (fayl nomidan oldingi oxirgi papka);
- fayl **4 ta** papka ichida (Users, Ali, Hujjatlar, Ish);
- fayl nomi — reja.docx.
"""),
    C("Attestatsiyada diqqat", """
**Joriy katalog** — fayldan bevosita oldingi papka, bosh katalog esa — disk ildizi (C:\\). Papkalarni sanashda disk nomini qo‘shmang.
"""),
]

D04 = [
    T("Fayl ko‘chirilganda", """
Fayl boshqa papkaga ko‘chirilsa, uning **nomi saqlanadi**, faqat oldingi yo‘l yangi papka yo‘liga almashadi:

yangi to‘liq nom = **yangi papka yo‘li + \\ + fayl nomi**

**Misol.** C:\\Program Files\\PostgreSQL\\school.sql fayli D:\\Zaxira ga ko‘chirildi → **D:\\Zaxira\\school.sql**.
"""),
    T("Papka ko‘chirilganda yoki nomi o‘zgarganda", """
Papka ko‘chirilsa, u **ichidagi hamma narsa bilan** ko‘chadi. Masalan, E:\\Foto\\2025 papkasi E:\\Albom ichiga ko‘chirilsa, E:\\Foto\\2025\\oila.jpg ning yangi yo‘li — E:\\Albom\\2025\\oila.jpg.

Papka nomi o‘zgarsa, yo‘ldagi faqat o‘sha qism almashadi.
"""),
    C("Attestatsiyada diqqat", """
Faylni ko‘chirganda eski papkalar nomi yangi yo‘lga **o‘tmaydi** (faqat fayl ko‘chdi). Papkani ko‘chirganda esa papka nomi ham yo‘lda qoladi.
"""),
]

D05 = [
    T("Fayl nomi maskalari", """
**Maska** — bir nechta fayl nomini bitta shablon bilan ifodalash. Unda ikki maxsus belgi bor:

- «*» — istalgan sondagi (nol ham) istalgan belgilar;
- «?» — **aynan bitta** istalgan belgi.

Maska nom va kengaytmaga **alohida** qo‘llanadi: *.txt — barcha .txt fayllar; a*.* — a bilan boshlanuvchi barcha fayllar.
"""),
    TB("Misollar", ["Maska", "Mos keladi", "Mos kelmaydi"], [
        ["*oo?.*", "room.txt, book.doc, moon.txt", "zoo.py (oo dan keyin belgi yo‘q)"],
        ["*o??.*", "password.doc (o + rd), photo.jpg (o + to)", "hello.txt (o dan keyin belgi yo‘q)"],
        ["??mp?a*.*", "template.sys", "example.txt (mp 3-4-o‘rinda emas)"],
        ["dat?.txt", "data.txt, date.txt", "dat.txt, dart.txt"],
    ]),
    SB("python", """
from fnmatch import fnmatch
maska = "*oo?.*"
for nom in ["room.txt", "moon.txt", "book.doc", "zoo.py", "cool.jpg"]:
    print(nom, fnmatch(nom, maska))
""", "Maskani tekshirish", "Boshqa maska va nomlar bilan sinab ko‘ring."),
    C("Attestatsiyada diqqat", """
«?» bo‘sh bo‘la olmaydi — aynan bitta belgi. Har bir nomzodni maska bilan **belgi-belgi** solishtiring: ? lar sonini sanang, * dan keyingi qismning oxirida turishini tekshiring.
"""),
]

D06 = [
    T("Murakkab maskalar", """
Maskada bir nechta «*» bo‘lsa, ular bo‘sh qolishi ham mumkin. Masalan, «??mp?a*.*?*» maskasida:
- birinchi ikki belgi — istalgan, keyin «mp», keyin bitta belgi, keyin «a»;
- kengaytma qismidagi «*?*» — **kamida bitta** belgi (chunki ? albatta bitta belgi talab qiladi).

template.sys: te + mp + l + a + te . sys → mos keladi.
"""),
    T("Faqat kerakli fayllarni tanlovchi maska", """
Savolda papkadagi fayllar ro‘yxati beriladi va **faqat** ma’lum fayllarni tanlaydigan maska so‘raladi. Har bir variantni **barcha** fayllar bilan tekshiring:

Fayllar: data.txt, date.txt, dart.txt, data.doc, dat.txt.
- dat?.txt → data.txt, date.txt ✓ (dart.txt — «dar», dat.txt — belgi yetmaydi)
- dat*.txt → dat.txt ham tushadi ✗
- da??.* → data.doc va dart.txt ham tushadi ✗
"""),
    C("Attestatsiyada diqqat", """
Maska keraklilarni tanlashi **va** keraksizlarni tashlab ketishi kerak. Bitta ortiqcha fayl tanlansa — variant noto‘g‘ri.
"""),
]

D07 = [
    TB("Windows qidiruv operatorlari", ["Yozuv", "Nimani topadi"], [
        ["*.pdf", "barcha .pdf kengaytmali fayllar"],
        ["test*", "nomi «test» bilan boshlanuvchi fayllar"],
        ["Name: test", "nomi aynan «test» bo‘lgan fayllar (kengaytmasi har qanday)"],
        ["Date: 2026", "faqat 2026-yilga tegishli fayllar"],
        ["Size: >10MB", "hajmi 10 Mbaytdan katta fayllar"],
        ["Kind: music", "faqat musiqa fayllari"],
    ]),
    T("Qidiruv qanday ishlaydi", """
Provodnikning qidiruv maydoniga so‘z yozilsa, Windows joriy papka va uning ichki papkalaridan **nomida yoki ichida** shu so‘z bor fayllarni topadi. Operatorlar (Name:, Date:, Size:, Kind:) qidiruvni aniqlashtiradi, maskalar (*, ?) esa nom shaklini beradi.
"""),
    C("Attestatsiyada diqqat", """
«test*» — «test» bilan **boshlanuvchi** fayllar (test1, testlar), **Name: test** esa nomi **aynan** «test» bo‘lganlar.
"""),
]

if __name__ == "__main__":
    yoz("2.2.2", [("2.2.2.01", D01), ("2.2.2.02", D02), ("2.2.2.03", D03), ("2.2.2.04", D04),
                  ("2.2.2.05", D05), ("2.2.2.06", D06), ("2.2.2.07", D07)])

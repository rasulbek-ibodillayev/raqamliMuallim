"""11.1 «Axborot xavfsizligi», 11.2 «Elektron hukumat», 12.0 «SMM, CMS, LMS, MOOC» dars oqimlari.

Haqiqiy savollar (08.12 tahlili): 11.1 — 29, 11.2 — 7, 12.0 — 52. Klassik shifrlar (Sezar, Atbash, Vigenere) va RSA
kichik sonlarda kod bilan hisoblanadi; 19479 (Python mantiqiy shart, 12.0 bo'limida) — run_py bilan.
Ishga tushirish: .venv/Scripts/python scripts/oqim_11_12.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, S, T, TB, bilim, code_q, run_py, tur, yoz  # noqa: E402
from oqim_yordam import SQ as _SQ  # noqa: E402

FULL = {"LMS": "LMS (ta’limni boshqarish tizimi)", "CMS": "CMS (kontentni boshqarish tizimi)", "SMM": "SMM (ijtimoiy media marketing)",
        "SEO": "SEO (qidiruv optimizatsiyasi)", "PR": "PR (jamoatchilik bilan aloqa)", "MOOC": "MOOC (ommaviy ochiq onlayn kurslar)"}


def SQ(text, right, wrong, why, d="easy"):
    f = lambda x: FULL.get(x, x)  # noqa: E731
    return _SQ(text, f(right), [f(w) for w in wrong], why, d)


def C(text, right, wrong, steps, d):
    """Matnli (shifr) javob — yopiq savol: noto'g'ri variantlar takrorlanmasin."""
    wrong = [w for w in dict.fromkeys(wrong) if w != right][:3]
    assert len(wrong) == 3, (text, right, wrong)
    return S(text, [right] + wrong, 0, steps, d)

AB = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def caesar(s, k):
    return "".join(AB[(AB.index(c) + k) % 26] if c in AB else c for c in s)


def atbash(s):
    return "".join(AB[25 - AB.index(c)] if c in AB else c for c in s)


def vigenere(s, key):
    return "".join(AB[(AB.index(c) + AB.index(key[i % len(key)])) % 26] for i, c in enumerate(s))


def q_caesar(word, k, enc=True, d="medium"):
    if enc:
        r = caesar(word, k)
        return C(f"Sezar shifri (lotin alifbosi A–Z, kalit k = {k}) bilan «{word}» so‘zini shifrlang.", r,
                 [caesar(word, -k), caesar(word, k + 1), caesar(word, k - 1), atbash(word)],
                 [f"Har harf alifboda {k} ta o‘ngga suriladi (Z dan keyin A).", f"{word} → {r}."], d)
    c = caesar(word, k)
    return C(f"«{c}» so‘zi Sezar shifri (A–Z, kalit k = {k}) bilan shifrlangan. Ochiq matnni toping.", word,
             [caesar(c, k), caesar(word, 1), caesar(word, -1), caesar(c, k + 1)],
             [f"Har harfni {k} ta chapga suramiz.", f"{c} → {word}."], d)


def q_atbash(word, d="medium"):
    r = atbash(word)
    return C(f"Atbash shifri (A↔Z, B↔Y, …) bilan «{word}» so‘zini shifrlang.", r, [word[::-1], caesar(r, 1), caesar(word, 13), caesar(r, -1)],
             ["Har harf alifboning teskari tomonidagi juftiga almashadi.", f"{word} → {r}."], d)


def q_vig(word, key, d="hard"):
    r = vigenere(word, key)
    return C(f"Vigenere shifri (A–Z, A=0 … Z=25), kalit «{key}», ochiq matn «{word}». Shifrmatnni toping.", r,
             [vigenere(word, key[::-1]), vigenere(word, key[1:] + key[0]), caesar(r, 1), "".join(AB[(AB.index(c) - AB.index(key[i % len(key)])) % 26] for i, c in enumerate(word))],
             [f"Kalit takrorlanadi: {(key * len(word))[:len(word)]}.", "Har harfni kalit harfining raqamiga suramiz.", f"Natija: {r}."], d)


def q_caesar_key(word, k, d="medium"):
    c = caesar(word, k)
    return O(f"«{word}» so‘zi Sezar shifri bilan «{c}» ko‘rinishiga keltirilgan (A–Z). Kalit k ni toping.", k,
             [f"{word[0]} → {c[0]}: {AB.index(c[0])} − {AB.index(word[0])} (mod 26) = {k}."], d)


def rsa(p, q, e):
    n, phi = p * q, (p - 1) * (q - 1)
    return n, phi, pow(e, -1, phi)


def q_rsa(p, q, e, what, m=None, d="hard"):
    n, phi, dd = rsa(p, q, e)
    if what == "n":
        return O(f"RSA: p = {p}, q = {q}. Modul n ni toping.", n, [f"n = p · q = {p} · {q} = {n}."], "easy")
    if what == "phi":
        return O(f"RSA: p = {p}, q = {q}. Eyler funksiyasi φ(n) ni toping.", phi, [f"φ(n) = (p − 1)(q − 1) = {p - 1} · {q - 1} = {phi}."], "medium")
    if what == "d":
        return O(f"RSA: p = {p}, q = {q}, ochiq daraja e = {e}. Yopiq kalit d ni toping (e · d ≡ 1 mod φ(n)).", dd,
                 [f"φ(n) = {phi}.", f"{e} · {dd} = {e * dd} = {e * dd // phi} · {phi} + 1.", f"d = {dd}."], d)
    c = pow(m, e, n)
    return O(f"RSA: ochiq kalit (e = {e}, n = {n}). m = {m} xabarni shifrlang: c = m^e mod n.", c, [f"{m}^{e} = {m ** e}.", f"{m ** e} mod {n} = {c}."], d)


# ================= 11.1 =================
x01 = bilim("Axborot xavfsizligi",
            "Axborot xavfsizligi — ma’lumotning maxfiyligi (ruxsatsiz shaxs o‘qiy olmasligi), yaxlitligi (ruxsatsiz o‘zgartirilmasligi) va foydalanuvchanligi "
            "(kerak paytda mavjudligi)ni ta’minlash (CIA uchligi). Tahdidlar: zararli dasturlar, fishing, parolni topish, DoS hujum, ijtimoiy muhandislik, "
            "tasodifiy o‘chirish. Himoya: xavfsizlik devori (firewall/brandmauer — trafikni filtrlaydi), antivirus, shifrlash, zaxira nusxa, kuchli parol va "
            "ikki bosqichli autentifikatsiya, yangilanishlar. Konsepsiya bosqichlari: himoya qilinadigan resurslarni aniqlash → tahdidlarni belgilash → zaifliklarni "
            "baholash → talablarni aniqlash → tizimni nazorat qilish.",
            Q("Firewall (brandmauer) nima?", ["tarmoq trafigini filtrlovchi va bloklovchi qurilma yoki dastur", "virus turi", "shifrlash algoritmi", "zaxira nusxa dasturi"], 0,
              "To‘g‘ri: xavfsizlik devori."),
            ["Maxfiylik, yaxlitlik, foydalanuvchanlik.", "Firewall — trafik filtri.", "Fishing — soxta sayt/xat orqali parol o‘g‘irlash."],
            [SQ("Axborot xavfsizligining uch asosiy xususiyati?", "maxfiylik, yaxlitlik, foydalanuvchanlik", ["tezlik, hajm, narx", "rang, shrift, o‘lcham", "kirish, chiqish, saqlash"],
                "CIA."),
             SQ("Soxta sayt yoki xat orqali parol va karta ma’lumotlarini o‘g‘irlash?", "fishing", ["spam", "brandmauer", "arxivlash"], "Phishing."),
             SQ("Ma’lumot ruxsatsiz o‘zgartirilmaganini bildiruvchi xususiyat?", "yaxlitlik", ["maxfiylik", "foydalanuvchanlik", "siqilganlik"], "Integrity.", "medium"),
             SQ("Serverni so‘rovlar bilan to‘ldirib, ishdan chiqarish hujumi?", "DoS (xizmatdan voz kechish) hujumi", ["fishing hujumi", "Sezar hujumi", "arxiv hujumi"], "DoS.", "medium"),
             SQ("Ishonchli parol misoli?", "K7#mq!r2Zt", ["123456", "parol", "qwerty"], "Strong password."),
             SQ("Ikki bosqichli autentifikatsiya?", "parol + SMS kod (yoki ilova kodi)", ["ikki marta parol", "faqat login", "faqat barmoq izi (doim)"], "2FA."),
             SQ("Insonni aldab ma’lumot olish usuli?", "ijtimoiy muhandislik", ["kriptografiya", "arxivlash", "formatlash"], "Social engineering.", "medium"),
             SQ("Tarmoqning adaptiv xavfsizligi elementi bo‘lmagan?", "xavf-xatarlarni yo‘q qilish", ["zaifliklarni tahlil qilish", "hujumlarni aniqlash", "xavfsizlikni baholash"],
                "Adaptiv xavfsizlik — tahlil, aniqlash, baholash.", "hard"),
             SQ("Ma’lumot kerak paytda mavjud bo‘lishi?", "foydalanuvchanlik", ["maxfiylik", "yaxlitlik", "anonimlik"], "Availability."),
             SQ("Konsepsiyaning birinchi bosqichi?", "himoya qilinadigan axborot va resurslarni aniqlash", ["antivirus o‘rnatish", "parolni almashtirish", "serverni o‘chirish"],
                "Konsepsiya.", "medium"),
             SQ("Ochiq Wi-Fi da bank ilovasidan foydalanish xavfi?", "ma’lumotlar tutib olinishi mumkin", ["hech qanday xavf yo‘q", "telefon tezlashadi", "batareya tejaladi"], "Public Wi-Fi.")])

x02 = bilim("Zararli dasturlar va antiviruslar",
            "Zararli dasturlar: virus (fayllarga yopishib ko‘payadi), chuvalchang (worm — tarmoq orqali o‘zi tarqaladi; replikator), troyan (foydali dastur niqobida), "
            "josus dastur (spyware), reklama (adware), shifrlovchi tovlamachi (ransomware), keylogger (tugmalarni yozib oladi). Ta’siri bo‘yicha: xavfsiz, xavfli, "
            "o‘ta xavfli. Stels viruslar o‘zini yashiradi (antivirusni chalg‘itadi), polimorf viruslar kodini o‘zgartiradi. Antiviruslar: Kaspersky, ESET NOD32, "
            "Avast, Windows Defender — signatura (namuna) va evristik tahlil bilan topadi.",
            Q("Tarmoq orqali o‘zi tarqaladigan zararli dastur?", ["chuvalchang (worm)", "troyan", "adware", "antivirus"], 0, "To‘g‘ri: worm."),
            ["Virus — faylga yopishadi; worm — tarmoqda tarqaladi; troyan — niqoblangan.", "Ransomware — shifrlab pul talab qiladi.", "Antivirus — signatura + evristika."],
            [SQ("Foydali dastur niqobidagi zararli dastur?", "troyan", ["chuvalchang", "makrovirus", "brauzer"], "Trojan."),
             SQ("Fayllarni shifrlab, to‘lov talab qiladigan dastur?", "ransomware (tovlamachi)", ["adware", "keylogger", "firewall"], "Ransomware."),
             SQ("Klaviaturada bosilgan tugmalarni yozib oluvchi?", "keylogger", ["spyware antivirus", "arxivator", "drayver"], "Keylogger."),
             SQ("Viruslar ta’siri bo‘yicha turlari?", "xavfsiz, xavfli va o‘ta xavfli", ["katta, o‘rta, kichik", "ochiq, yopiq", "tez, sekin"], "Classification."),
             SQ("Tarmoqqa zarar keltiruvchi (ko‘payuvchi) viruslar nomi?", "replikatorlar (chuvalchanglar)", ["makroviruslar", "stels", "troyanlar"], "Worms.", "medium"),
             SQ("Stels viruslar o‘zini qanday himoya qiladi?", "ko‘rinmas ishlab, antivirusni chalg‘itadi", ["o‘zini o‘chiradi", "faqat rasm faylda", "parol so‘raydi"], "Stealth.", "medium"),
             SQ("Kodini har safar o‘zgartiradigan virus?", "polimorf virus", ["stels virus", "makrovirus", "boot virus"], "Polymorphic.", "medium"),
             SQ("Word/Excel hujjatlaridagi makroslarda yashovchi?", "makrovirus", ["boot virus", "chuvalchang", "rootkit"], "Macro."),
             SQ("Antivirus dasturi misoli?", "ESET NOD32", ["WinRAR", "Photoshop", "Notepad"], "Antivirus."),
             SQ("Antivirusning ma’lum viruslarni namunasi bo‘yicha topish usuli?", "signatura tahlili", ["evristik tahlil", "defragmentatsiya", "formatlash"], "Signature.", "medium"),
             SQ("Reklama ko‘rsatib bezovta qiluvchi dastur?", "adware", ["spyware", "worm", "firewall"], "Adware.")])

x03 = bilim("Identifikatsiya, autentifikatsiya va avtorizatsiya",
            "Identifikatsiya — foydalanuvchi o‘zini tanitadi (login, karta, biometrik belgi). Autentifikatsiya — haqiqatan o‘sha shaxs ekani tekshiriladi (parol, SMS kod, "
            "barmoq izi). Avtorizatsiya — tizim bergan huquqlar (qaysi fayl/funksiyaga ruxsat). Tartib: identifikatsiya → autentifikatsiya → avtorizatsiya. Dinamik "
            "(bir martalik) parol — har kirishda yangi (OTP). Biometrik: barmoq izi, yuz, ko‘z qorachig‘i, ovoz.",
            Q("Login kiritish qaysi jarayon?", ["identifikatsiya", "autentifikatsiya", "avtorizatsiya", "shifrlash"], 0, "To‘g‘ri: o‘zini tanitish."),
            ["Kim? — identifikatsiya; rostmi? — autentifikatsiya; nima mumkin? — avtorizatsiya.", "OTP — bir martalik parol.", "Biometriya — barmoq izi, yuz."],
            [SQ("Foydalanuvchining to‘g‘riligi tekshirilishi?", "autentifikatsiya", ["identifikatsiya", "avtorizatsiya", "deshifrlash"], "Authentication."),
             SQ("Foydalanuvchiga berilgan huquqlar majmuasi?", "avtorizatsiya", ["identifikatsiya", "autentifikatsiya", "arxivlash"], "Authorization."),
             SQ("Dinamik parol?", "bir marta ishlatiladigan parol", ["ko‘p marta ishlatiladigan parol", "sertifikat", "foydalanuvchi ismi"], "OTP."),
             SQ("Biometrik autentifikatsiya misoli?", "barmoq izi skaneri", ["login", "PIN kod", "SMS"], "Biometrics."),
             SQ("To‘g‘ri tartib?", "identifikatsiya → autentifikatsiya → avtorizatsiya", ["avtorizatsiya → identifikatsiya → autentifikatsiya", "autentifikatsiya → avtorizatsiya → identifikatsiya",
                                                                                      "tartib yo‘q"], "Order.", "medium"),
             SQ("Mijozning shaxsiy kartasi yoki biometrik belgisi bilan o‘zini tanitishi?", "identifikatsiya", ["avtorizatsiya", "shifrlash", "deshifrlash"], "Identification."),
             SQ("O‘qituvchi jurnalga baho qo‘ya oladi, o‘quvchi faqat ko‘radi — bu?", "avtorizatsiya (huquqlar farqi)", ["identifikatsiya", "autentifikatsiya", "fishing"], "Roles.", "medium"),
             SQ("Parol + SMS kod qanday autentifikatsiya?", "ikki faktorli", ["bir faktorli", "biometrik", "anonim"], "2FA."),
             SQ("Identifikatsiya, autentifikatsiya va avtorizatsiya nima uchun kerak?", "axborot xavfsizligini ta’minlash uchun", ["sahifani bezash", "tezlikni oshirish", "fayllarni siqish"],
                "Access control."),
             SQ("Ko‘z qorachig‘i bo‘yicha tanish qaysi guruhga kiradi?", "biometrik usul", ["parol usuli", "kartali usul", "SMS usuli"], "Iris."),
             SQ("Bank ilovasi har to‘lovda yangi 6 xonali kod yuboradi — bu?", "bir martalik dinamik parol", ["doimiy parol", "login", "sertifikat"], "OTP.", "medium")])

x04 = tur("Klassik shifrlar", "hisob", [
    T("Sezar, Atbash, Vigenere",
      "Kriptografiya — ma’lumotni yashirish (shifrlash) fani; kriptotahlil — kalitsiz ochish usullari; ikkalasi — kriptologiya. Shifrlash — ochiq matnni kalit "
      "yordamida yopiq matnga o‘zgartirish; deshifrlash — teskarisi. Sezar shifri: har harf alifboda k ta suriladi (A–Z da k = 3: A→D, X→A). Atbash: A↔Z, B↔Y "
      "(birinchi harf oxirgisiga). Vigenere: kalit so‘z takrorlanadi, har harf kalit harfi raqamiga (A=0 … Z=25) suriladi. O‘rin almashtirish shiflari harflar "
      "o‘rnini, almashtirish shiflari harflarning o‘zini o‘zgartiradi."),
    TB("Sezar, k = 3", ["Ochiq", "Shifr"], [["A B C", "D E F"], ["X Y Z", "A B C"], ["SALOM", caesar("SALOM", 3)]]),
    Q("Sezar shifri (k = 1) da «HAL» qanday shifrlanadi?", ["IBM", "GZK", "HAL", "JCN"], 0, "To‘g‘ri: har harf bittaga suriladi."),
], [M("Surish", ["Harf raqamini toping (A = 0).", "Kalitni qo‘shing (shifrlash) yoki ayiring (ochish), 26 ga bo‘lgan qoldiq.", "Raqamni harfga aylantiring."])],
    [q_caesar("KITOB", 3), q_caesar("MAKTAB", 5, False), q_atbash("BILIM"), q_vig("DARS", "KEY"), q_caesar_key("ALGORITM", 7),
     q_caesar("ZEBRA", 2, d="easy"), q_atbash("QALAM", "medium"),
     SQ("Kalitsiz deshifrlash usullarini o‘rganuvchi soha?", "kriptotahlil", ["kriptologiya", "kriptografiya", "shifrlash"], "Cryptanalysis."),
     SQ("Shifrlash nima?", "ochiq axborotni kalit yordamida yopiq axborotga o‘zgartirish", ["axborotni o‘chirish", "faylni siqish", "ma’lumotni yig‘ish"], "Encryption."),
     SQ("Deshifrlash nima?", "shifrlangan matnni dastlabki holatiga qaytarish", ["matnni shifrlash", "faylni o‘chirish", "parolni almashtirish"], "Decryption."),
     q_caesar("INFORMATIKA", 13, d="hard")])

x05 = tur("Simmetrik va asimmetrik shifrlash", "hisob", [
    T("Bitta kalit va kalitlar jufti",
      "Simmetrik shifrlash — shifrlash va ochish uchun bitta maxfiy kalit (DES, 3DES, AES, Sezar); tez, lekin kalitni xavfsiz uzatish muammo. Asimmetrik — "
      "ochiq kalit (hamma biladi, shifrlaydi) va yopiq kalit (faqat egasi, ochadi): RSA, El-Gamal, ECC. RSA: p, q tub sonlar; n = p·q; φ(n) = (p−1)(q−1); e — "
      "φ(n) bilan o‘zaro tub; d — e·d ≡ 1 (mod φ(n)). Shifrlash: c = m^e mod n; ochish: m = c^d mod n. Ochiq kalit (e, n), yopiq (d, n)."),
    TB("RSA: p = 5, q = 11, e = 3", ["Qadam", "Qiymat"], [["n = 5·11", "55"], ["φ = 4·10", "40"], ["d: 3·d ≡ 1 (mod 40)", "27"], ["m = 2: c = 2³ mod 55", "8"]]),
    Q("AES qanday shifrlash?", ["simmetrik", "asimmetrik", "xesh-funksiya", "elektron imzo"], 0, "To‘g‘ri: bitta kalit."),
], [M("RSA", ["n = p·q, φ = (p−1)(q−1).", "d — e·d mod φ = 1 bo‘ladigan son.", "c = m^e mod n."])],
    [q_rsa(7, 13, 5, "n"), q_rsa(7, 13, 5, "phi"), q_rsa(7, 13, 5, "d"), q_rsa(3, 11, 3, "c", m=4), q_rsa(5, 17, 3, "d"), q_rsa(11, 13, 7, "c", m=2, d="medium"),
     SQ("RSA qanday shifrlash usuli?", "asimmetrik kalitlar asosidagi", ["simmetrik", "Sezar turidagi", "xeshlash"], "RSA."),
     SQ("Simmetrik shifrlashda nechta kalit?", "bitta umumiy maxfiy kalit", ["ochiq va yopiq ikki kalit", "kalit yo‘q", "uchta kalit"], "Symmetric."),
     SQ("Asimmetrik shifrlashda xabarni kim ochadi?", "yopiq kalit egasi", ["ochiq kalitni bilgan har kim", "server administratori", "hech kim"], "Private key.", "medium"),
     SQ("Simmetrik algoritm misoli?", "AES (DES)", ["RSA", "El-Gamal", "ECC"], "AES."),
     SQ("Simmetrik shifrlashning asosiy muammosi?", "kalitni xavfsiz yetkazish", ["juda sekinligi", "kalit yo‘qligi", "faqat rasm shifrlashi"], "Key exchange.", "medium")])

x06 = bilim("Elektron raqamli imzo",
            "Elektron raqamli imzo (ERI) — hujjat muallifini aniqlash va hujjat o‘zgarmaganini tasdiqlash vositasi; yopiq kalit egasini identifikatsiya qiladi. Imzo "
            "yopiq kalit bilan qo‘yiladi, ochiq kalit bilan tekshiriladi. Algoritmlar: RSA, El-Gamal, DSA (O‘zbekistonda O‘z DSt 1092). Avval hujjatning xesh "
            "qiymati olinadi, so‘ng u imzolanadi. ERI kaliti kalitlar markazida (sertifikat) beriladi; O‘zbekistonda e-imzo.uz, my.gov.uz da ERI bilan kiriladi.",
            Q("ERI qaysi kalit bilan qo‘yiladi?", ["yopiq kalit", "ochiq kalit", "har qanday parol", "SMS kod"], 0, "To‘g‘ri: yopiq — imzolash, ochiq — tekshirish."),
            ["ERI — muallif va yaxlitlik.", "Imzo — yopiq kalit; tekshirish — ochiq kalit.", "RSA, El-Gamal, DSA."],
            [SQ("ERI qaysi algoritmlar asosida?", "El-Gamal, RSA", ["Kerberos", "DES (Data Encryption Standard)", "AES (Advanced Encryption Standard)"], "Asymmetric."),
             SQ("ERI nimani tasdiqlaydi?", "hujjat muallifini va o‘zgartirilmaganini", ["hujjat hajmini", "faqat sanani", "printer turini"], "Authenticity."),
             SQ("ERI ni kim tekshira oladi?", "ochiq kalitga ega har kim", ["faqat imzo egasi", "hech kim", "faqat bank"], "Verify.", "medium"),
             SQ("Imzolashdan oldin hujjatdan nima olinadi?", "xesh qiymat", ["arxiv", "rasm", "shrift"], "Hash.", "medium"),
             SQ("O‘zbekistonda ERI kalitlari beriladigan portal?", "e-imzo.uz", ["youtube.com", "kun.uz", "olx.uz"], "E-imzo."),
             SQ("ERI sertifikatini kim beradi?", "kalitlarni ro‘yxatga olish markazi", ["har qanday do‘kon", "brauzer", "antivirus"], "CA."),
             SQ("ERI qo‘yilgan hujjat o‘zgartirilsa?", "tekshiruvda imzo yaroqsiz chiqadi", ["imzo o‘zgarmaydi", "hujjat o‘chadi", "kalit yangilanadi"], "Integrity.", "medium"),
             SQ("ERI ning qog‘ozdagi o‘xshashi?", "qo‘lda qo‘yilgan imzo va muhr", ["konvert", "shtamp narxi", "qog‘oz turi"], "Analogy."),
             SQ("Yopiq kalit yo‘qolsa nima qilish kerak?", "sertifikatni bekor qilib, yangisini olish", ["hech narsa", "ochiq kalitni hammaga yuborish", "kompyuterni formatlash"], "Revoke.",
                "medium"),
             SQ("ERI qaysi shifrlash turiga asoslanadi?", "asimmetrik", ["simmetrik", "Sezar", "Atbash"], "PKI."),
             SQ("ERI — bu?", "yopiq kalit egasini identifikatsiya qilish imkonini beruvchi imzo", ["skanerlangan imzo rasmi", "parol", "elektron pochta manzili"], "Definition.")])

x07 = bilim("Zaxira nusxa",
            "Zaxira nusxa (backup) — ma’lumot yo‘qolsa tiklash uchun nusxasi. Turlari: to‘liq (hamma narsa), inkremental (oxirgi har qanday zaxiradan keyingi o‘zgarishlar), "
            "differensial (oxirgi to‘liq zaxiradan keyingi o‘zgarishlar). «3-2-1» qoidasi: 3 nusxa, 2 xil tashuvchi, 1 tasi boshqa joyda (bulut). Vositalar: Windows "
            "«Arxivlash va tiklash», tiklash nuqtasi, Google Drive, OneDrive, tashqi disk. Zaxirani muntazam tekshirish kerak.",
            Q("Faqat oxirgi to‘liq zaxiradan keyingi o‘zgarishlarni saqlovchi zaxira?", ["differensial", "inkremental", "to‘liq", "ko‘zgu"], 0, "To‘g‘ri."),
            ["To‘liq, inkremental, differensial.", "3-2-1 qoidasi.", "Bulut — boshqa joydagi nusxa."],
            [SQ("Zaxira nusxa nima uchun kerak?", "ma’lumot yo‘qolsa tiklash uchun", ["kompyuterni tezlashtirish", "viruslarni yaratish", "internetni ulash"], "Backup."),
             SQ("Oxirgi har qanday zaxiradan keyingi o‘zgarishlar?", "inkremental zaxira", ["differensial zaxira", "to‘liq zaxira", "tiklash nuqtasi"], "Incremental.", "medium"),
             SQ("«3-2-1» qoidasida «1» nimani bildiradi?", "bitta nusxa boshqa joyda saqlanadi", ["bitta disk yetarli", "bir kunda bir marta", "bitta parol"], "Offsite.", "medium"),
             SQ("Bulutli zaxira xizmati?", "Google Drive", ["Paint", "Calculator", "Notepad"], "Cloud."),
             SQ("Windows da tizimni oldingi holatga qaytarish?", "tiklash nuqtasi (System Restore)", ["defragmentatsiya", "formatlash", "Disk tozalash"], "Restore point."),
             SQ("Ransomware hujumidan eng yaxshi himoya?", "muntazam oflayn zaxira nusxa", ["kompyuterni o‘chirmaslik", "ekran yorqinligi", "tez internet"], "Backup.", "medium"),
             SQ("Eng ko‘p joy egallaydigan zaxira turi?", "to‘liq zaxira", ["inkremental", "differensial", "tiklash nuqtasi"], "Full."),
             SQ("Zaxirani tiklash uchun eng ko‘p fayl kerak bo‘ladigan tur?", "inkremental (to‘liq + barcha inkrementlar)", ["differensial", "to‘liq", "hammasi teng"], "Restore chain.", "hard"),
             SQ("Zaxira nusxani tekshirib turish nega kerak?", "nusxa ishlashiga ishonch hosil qilish uchun", ["tezlik uchun", "kerak emas", "faqat chiroyli"], "Test restore."),
             SQ("Tashqi qattiq diskka zaxira — qaysi tashuvchi turi?", "lokal (mahalliy) tashuvchi", ["bulut", "server RAM", "DNS"], "Local."),
             SQ("Dushanba to‘liq zaxira, keyin har kuni differensial. Payshanba tiklash uchun nechta nusxa kerak?", "ikkita: to‘liq va payshanbagi differensial",
                ["to‘rtta", "bitta", "uchta"], "Differential.", "hard")])

# ================= 11.2 =================
e01 = bilim("Elektron hukumat",
            "Elektron hukumat — davlat organlarining jismoniy va yuridik shaxslarga AKT yordamida xizmat ko‘rsatishi va idoralararo elektron hamkorlik tizimi "
            "(O‘zbekistonda «Elektron hukumat to‘g‘risida»gi qonun, 2015). Yo‘nalishlari: G2G (davlat–davlat), G2C (davlat–fuqaro), G2B (davlat–biznes), G2F/G2E "
            "(davlat–xorijliklar / xodimlar). Afzalliklari: navbatsiz, 24/7, shaffoflik, korrupsiyani kamaytirish, qog‘ozsiz.",
            Q("G2C nimani bildiradi?", ["davlat — fuqaroga", "davlat — davlatga", "davlat — biznesga", "fuqaro — fuqaroga"], 0, "To‘g‘ri: Government to Citizen."),
            ["G2G, G2C, G2B, G2F.", "Maqsad — tez, shaffof, qog‘ozsiz xizmat.", "Qonun — 2015-yil."],
            [SQ("Davlat organlarining o‘zaro elektron hamkorligi qaysi yo‘nalish?", "G2G yo‘nalishi", ["G2C yo‘nalishi", "G2B yo‘nalishi", "C2C yo‘nalishi"], "G2G."),
             SQ("Davlatning tadbirkorlarga xizmati?", "G2B yo‘nalishi", ["G2G yo‘nalishi", "G2C yo‘nalishi", "B2C yo‘nalishi"], "G2B."),
             SQ("Elektron hukumatning afzalligi?", "navbatsiz va istalgan vaqtda xizmat olish", ["xizmatlar qimmatlashadi", "faqat ish vaqtida", "qog‘oz ko‘payadi"], "Benefit."),
             SQ("Elektron hukumat nimaga qaratilgan?", "AKT orqali davlat xizmatlari va idoralararo hamkorlik", ["ijtimoiy tarmoq reklamasi", "o‘yinlar yaratish", "faqat televideniye"],
                "Definition."),
             SQ("Elektron hukumat yo‘nalishlari soni (darslikda)?", "to‘rtta: G2G, G2C, G2B, G2F", ["ikkita", "oltita", "bitta"], "Four.", "medium"),
             SQ("Korrupsiyani kamaytirishga qanday yordam beradi?", "fuqaro va amaldor yuzma-yuz uchrashmaydi, jarayon shaffof", ["xizmat narxi oshadi", "hujjatlar yo‘qoladi",
                                                                                                                          "ta’siri yo‘q"], "Transparency.", "medium"),
             SQ("O‘zbekistonda «Elektron hukumat to‘g‘risida»gi qonun qabul qilingan yil?", "2015-yil", ["2005-yil", "2020-yil", "1999-yil"], "Law.", "medium"),
             SQ("Davlatning xorijliklarga xizmati?", "G2F yo‘nalishi", ["G2C yo‘nalishi", "G2G yo‘nalishi", "F2F yo‘nalishi"], "G2F."),
             SQ("Elektron hukumat uchun zarur infratuzilma?", "Internet, ma’lumotlar markazlari, ERI va identifikatsiya", ["faqat telefon aloqasi", "faqat gazeta", "pochta markasi"],
                "Infrastructure."),
             SQ("Fuqaro uchun elektron hukumatdan foydalanishning sharti?", "Internet va identifikatsiya (OneID yoki ERI)", ["shaxsan borish", "notarius", "pasport nusxasi (qog‘oz)"],
                "Access."),
             SQ("Idoralararo elektron hamkorlik natijasi?", "fuqarodan ma’lumotnoma so‘ralmaydi — idoralar o‘zaro oladi", ["ko‘proq qog‘oz", "navbat ortadi", "hech narsa"], "Interop.",
                "hard")])

e02 = bilim("Davlat xizmatlari portallari",
            "Yagona interaktiv davlat xizmatlari portali — my.gov.uz (ariza, ma’lumotnoma, to‘lovlar); Davlat xizmatlari markazlari («yagona darcha»); id.egov.uz — "
            "OneID yagona identifikatsiya; e-imzo.uz — ERI; soliq.uz — soliq xizmati; kadastr, ijtimoiy himoya, ta’lim (emaktab.uz — elektron kundalik), "
            "davlat xaridlari (xarid.uzex.uz). data.egov.uz — ochiq ma’lumotlar portali; lex.uz — qonunchilik ma’lumotlari bazasi.",
            Q("Yagona interaktiv davlat xizmatlari portali?", ["my.gov.uz", "lex.uz", "olx.uz", "kun.uz"], 0, "To‘g‘ri."),
            ["my.gov.uz — xizmatlar.", "id.egov.uz — OneID.", "lex.uz — qonunlar; data.egov.uz — ochiq ma’lumotlar."],
            [SQ("Qonun hujjatlari ma’lumotlari bazasi?", "lex.uz", ["my.gov.uz", "soliq.uz", "e-imzo.uz"], "Lex."),
             SQ("Yagona identifikatsiya tizimi?", "OneID (id.egov.uz)", ["Telegram ID", "Gmail", "Skype"], "OneID."),
             SQ("Ochiq ma’lumotlar portali?", "data.egov.uz", ["lex.uz", "my.gov.uz", "uzex.uz"], "Open data.", "medium"),
             SQ("Soliq xizmatlari portali?", "soliq.uz", ["lex.uz", "emaktab.uz", "data.egov.uz"], "Tax."),
             SQ("Elektron kundalik tizimi?", "emaktab.uz", ["soliq.uz", "lex.uz", "e-imzo.uz"], "School."),
             SQ("Davlat xizmatlari markazlari tamoyili?", "«yagona darcha»", ["«ko‘p eshik»", "«navbat»", "«qog‘oz»"], "One-stop."),
             SQ("my.gov.uz da nima qilish mumkin?", "ariza berish, ma’lumotnoma olish, to‘lovlar", ["video yuklash", "o‘yin o‘ynash", "reklama joylash"], "Services."),
             SQ("Davlat xaridlari elektron tizimi?", "xarid.uzex.uz", ["olx.uz", "uzum.uz", "kun.uz"], "Procurement.", "medium"),
             SQ("Portalga ERI kalitisiz kirish usuli?", "OneID login va paroli (SMS tasdiq bilan)", ["kirib bo‘lmaydi", "faqat Facebook", "anonim"], "Login.", "medium"),
             SQ("Ariza holatini kuzatish qayerda?", "portalning shaxsiy kabinetida", ["gazetada", "televizorda", "radioda"], "Cabinet."),
             SQ("Ochiq ma’lumotlarni kim ishlatishi mumkin?", "har qanday fuqaro va tashkilot", ["faqat vazirlar", "faqat xorijliklar", "hech kim"], "Open.")])

e03 = bilim("Raqamli iqtisodiyot va elektron to‘lovlar",
            "Raqamli iqtisodiyot — raqamli texnologiyalarga asoslangan iqtisodiy faoliyat (elektron tijorat, onlayn bank, platformalar). Elektron tijorat modellari: "
            "B2C (biznes–iste’molchi), B2B, C2C (OLX), G2B. Elektron to‘lov tizimlari: Click, Payme, Uzum, Apelsin; bank kartalari Uzcard, Humo, Visa; QR to‘lov. "
            "Xavfsizlik: karta raqami, CVV va SMS kodni hech kimga aytmaslik; faqat https saytlar.",
            Q("Onlayn do‘kondan xaridor xarid qilishi qaysi model?", ["B2C", "B2B", "C2C", "G2G"], 0, "To‘g‘ri: business to consumer."),
            ["B2C, B2B, C2C.", "Click, Payme — to‘lov tizimlari.", "SMS kod va CVV — hech kimga."],
            [SQ("Fuqarolar o‘zaro sotishi (OLX)?", "C2C modeli", ["B2B modeli", "G2C modeli", "B2C modeli"], "C2C."),
             SQ("Kompaniyalar o‘rtasidagi savdo?", "B2B modeli", ["B2C modeli", "C2C modeli", "G2G modeli"], "B2B."),
             SQ("O‘zbekiston elektron to‘lov tizimi?", "Payme", ["Photoshop", "WinRAR", "Excel"], "Payment."),
             SQ("Bank «xodimi» qo‘ng‘iroq qilib SMS kodni so‘rasa?", "aytmaslik — bu firibgarlik", ["darhol aytish", "karta raqamini ham aytish", "kodni ijtimoiy tarmoqqa yozish"],
                "Fraud."),
             SQ("Mahalliy bank karta tizimlari?", "Uzcard va Humo", ["Visa va Excel", "Mir va Word", "PayPal va Paint"], "Cards."),
             SQ("Raqamli iqtisodiyot nima?", "raqamli texnologiyalarga asoslangan iqtisodiy faoliyat", ["faqat naqd savdo", "qishloq xo‘jaligi", "faqat kriptovalyuta"], "Definition."),
             SQ("Onlayn to‘lovda xavfsiz sayt belgisi?", "https va qulf belgisi", ["http", "ko‘p reklama", "chiroyli rang"], "HTTPS."),
             SQ("Karta orqasidagi 3 xonali xavfsizlik kodi?", "CVV kodi", ["PIN kodi", "IBAN kodi", "MFO kodi"], "CVV.", "medium"),
             SQ("Do‘konda telefon bilan QR-kodni skanerlab to‘lash?", "QR to‘lov", ["naqd to‘lov", "chek", "kredit"], "QR."),
             SQ("Elektron tijoratning afzalligi?", "istalgan vaqtda va joydan xarid", ["faqat ish vaqtida", "faqat naqd pul", "tovarni ko‘rib bo‘lmaydi (afzallik)"], "E-commerce."),
             SQ("Soliq idorasining tadbirkorga onlayn xizmati qaysi model?", "G2B modeli", ["C2C modeli", "B2C modeli", "C2G modeli"], "G2B.", "medium")])

e04 = bilim("Elektron hujjat aylanishi",
            "Elektron hujjat aylanishi (EHA) — hujjatlarni elektron shaklda yaratish, kelishish, imzolash (ERI bilan), yuborish va saqlash. Tizimlar: davlat organlarida "
            "«E-hujjat» (edo.gov.uz), Didox, Faktura.uz (elektron hisob-faktura). Elektron hujjat ERI bilan imzolansa qog‘ozdagi bilan teng yuridik kuchga ega. "
            "Afzalliklari: tezlik, qidiruv, qog‘oz tejash, nazorat. ERI algoritmlari — RSA, El-Gamal.",
            Q("Elektron hujjat yuridik kuchga ega bo‘lishi uchun?", ["ERI bilan imzolanishi kerak", "rangli bo‘lishi kerak", "PDF bo‘lishi yetarli", "e-mail orqali yuborilishi"], 0,
              "To‘g‘ri: ERI."),
            ["EHA — yaratish, imzolash, yuborish, saqlash.", "ERI — yuridik kuch.", "Didox, Faktura.uz, E-hujjat."],
            [SQ("Elektron imzo qaysi algoritmda yaratilgan?", "RSA algoritmida", ["AES algoritmida", "ZIP algoritmida", "JPEG algoritmida"], "RSA."),
             SQ("Elektron hisob-faktura tizimi?", "Faktura.uz", ["YouTube", "Paint", "lex.uz"], "Invoices."),
             SQ("EHA ning afzalligi?", "hujjat tez yetadi va oson topiladi", ["qog‘oz ko‘p sarflanadi", "hujjatlar yo‘qoladi", "sekinlashadi"], "Speed."),
             SQ("ERI — bu?", "yopiq kalit egasini identifikatsiya qilish imkonini beruvchi imzo", ["skaner qilingan imzo", "parol", "login"], "ERI."),
             SQ("Davlat organlaridagi idoralararo EHA tizimi?", "E-hujjat (edo.gov.uz)", ["Instagram", "Excel", "OLX"], "EDO.", "medium"),
             SQ("Elektron hujjat kelishuv jarayoni?", "hujjat yo‘nalishi bo‘yicha mas’ullar ketma-ket ko‘rib imzolaydi", ["hujjat chop etiladi", "faqat telefon orqali", "kelishuv yo‘q"],
                "Workflow."),
             SQ("Elektron arxivning afzalligi?", "kalit so‘z bo‘yicha tez qidirish", ["javon ko‘p kerak", "hujjat sarg‘ayadi", "faqat bir kishi ko‘radi"], "Search."),
             SQ("Skanerlangan qo‘l imzosi ERI o‘rnini bosadimi?", "yo‘q — u kriptografik himoyaga ega emas", ["ha, har doim", "faqat PDF da", "faqat rangli bo‘lsa"], "Scan.", "medium"),
             SQ("EHA tizimida hujjat holati?", "har bosqich vaqti va mas’uli bilan kuzatiladi", ["kuzatib bo‘lmaydi", "faqat oxirida", "faqat qog‘ozda"], "Tracking."),
             SQ("Kompaniyalar o‘rtasida shartnoma almashish tizimi?", "Didox", ["Paint", "Skype", "Calculator"], "B2B EDO."),
             SQ("ERI qaysi algoritmlarga asoslanadi?", "El-Gamal, RSA", ["Kerberos", "DES", "AES"], "Asymmetric.", "medium")])

e05 = bilim("Shaxsga doir ma’lumotlar",
            "Shaxsga doir ma’lumotlar — shaxsni aniqlash mumkin bo‘lgan har qanday ma’lumot: F.I.Sh., pasport, JShShIR, manzil, telefon, rasm, biometrik ma’lumotlar. "
            "O‘zbekistonda «Shaxsga doir ma’lumotlar to‘g‘risida»gi qonun (2019): ma’lumot egasining roziligisiz yig‘ish va tarqatish taqiqlanadi; fuqarolarning shaxsiy "
            "ma’lumotlari O‘zbekiston hududidagi serverlarda saqlanishi kerak. Himoya: kerakmas ma’lumotni bermaslik, maxfiylik sozlamalari, ishonchsiz ilovalarga ruxsat bermaslik.",
            Q("Qaysi biri shaxsga doir ma’lumot?", ["pasport seriyasi va raqami", "ob-havo ma’lumoti", "valyuta kursi", "futbol natijasi"], 0, "To‘g‘ri."),
            ["Shaxsni aniqlash mumkin bo‘lgan ma’lumot.", "Rozilik shart.", "Qonun — 2019."],
            [SQ("Shaxsga doir ma’lumotlarni qayta ishlash sharti?", "ma’lumot egasining roziligi", ["faqat internet", "hech qanday shart yo‘q", "faqat pul to‘lash"], "Consent."),
             SQ("«Shaxsga doir ma’lumotlar to‘g‘risida»gi qonun yili?", "2019-yil", ["2009-yil", "2015-yil", "2022-yil"], "Law.", "medium"),
             SQ("Biometrik shaxsiy ma’lumot?", "barmoq izi", ["sevimli rang", "ob-havo", "tovar narxi"], "Biometric."),
             SQ("Ijtimoiy tarmoqda xavfsiz harakat?", "uy manzili va hujjat rasmlarini joylamaslik", ["pasport rasmini joylash", "karta raqamini yozish", "parolni ulashish"], "Privacy."),
             SQ("Ilova kontaktlar va joylashuvga keraksiz ruxsat so‘rasa?", "ruxsat bermaslik", ["darhol ruxsat berish", "telefonni o‘chirish", "parolni yuborish"], "Permissions."),
             SQ("Fuqarolar shaxsiy ma’lumotlari qayerda saqlanishi talab qilinadi?", "O‘zbekiston hududidagi serverlarda", ["istalgan xorijiy serverda", "faqat qog‘ozda", "flesh diskda"],
                "Localization.", "medium"),
             SQ("JShShIR nima?", "jismoniy shaxsning shaxsiy identifikatsiya raqami", ["bank kartasi kodi", "telefon raqami", "pochta indeksi"], "PINFL.", "medium"),
             SQ("Shaxsiy ma’lumotlar sizib chiqishining oqibati?", "firibgarlik va shaxsini o‘g‘irlash", ["kompyuter tezlashadi", "foyda", "hech narsa"], "Risk."),
             SQ("Shaxsga doir ma’lumot emas?", "shahardagi o‘rtacha harorat", ["telefon raqami", "uy manzili", "yuz tasviri"], "Not personal."),
             SQ("Ma’lumot egasi qanday huquqqa ega?", "o‘z ma’lumotlarini bilish, o‘zgartirish va o‘chirishni talab qilish", ["hech qanday", "faqat ko‘rish", "faqat sotish"], "Rights.", "medium"),
             SQ("Maxfiylik siyosati nima?", "sayt yoki ilova ma’lumotlarni qanday yig‘ishi va ishlatishini tushuntiruvchi hujjat", ["parol", "reklama", "antivirus"], "Privacy policy.")])

# ================= 12.0 =================
s01 = bilim("SMM tushunchasi va platformalar",
            "SMM (Social Media Marketing) — ijtimoiy tarmoqlar orqali marketing; SMM mutaxassisi — Internetda ijtimoiy media marketingni yurituvchi shaxs. PR — tashkilot "
            "va jamoatchilik orasidagi axborot oqimini boshqarish; SEO — saytni qidiruvda yuqoriga chiqarish; kopirayter — reklama matnlarini yozuvchi. Platformalar: "
            "Telegram (2013, Pavel va Nikolay Durov; kanal — public/private, guruh, bot), YouTube (2005-yil 14-fevral, Steve Chen, Chad Hurley, Jawed Karim — video), "
            "Instagram (2010, Kevin Systrom; nomi «instant» — bir lahzada; foto/video), Facebook (2004, Mark Zuckerberg). Brend — tovarni raqobatchilardan ajratuvchi "
            "nom, belgi, dizayn. SMM kamchiliklari: ko‘p vaqt va mehnat, salbiy vaziyatda obro‘ga putur.",
            Q("Telegram asoschisi?", ["Pavel Durov", "Mark Zuckerberg", "Kevin Systrom", "Steve Chen"], 0, "To‘g‘ri."),
            ["Telegram — Durov; YouTube — Chen, Hurley, Karim; Instagram — Systrom; Facebook — Zuckerberg.", "PR — jamoatchilik bilan aloqa; SEO — qidiruv.", "Brend — ajratuvchi belgi."],
            [SQ("Instagram asoschisi?", "Kevin Systrom", ["Pavel Durov", "Steve Chen", "Mark Zuckerberg"], "Instagram."),
             SQ("Videoroliklar ulashish tarmog‘i?", "YouTube tarmog‘i", ["Telegram tarmog‘i", "LinkedIn tarmog‘i", "Twitter tarmog‘i"], "Video."),
             SQ("Tashkilot va jamoatchilik o‘rtasidagi axborot oqimini boshqarish?", "PR (public relations)", ["MOOC", "CMS", "SEO"], "PR."),
             SQ("SMM mutaxassisi — bu?", "Internetda ijtimoiy media marketingni yurituvchi shaxs", ["sayt dasturchisi", "kompyuter ta’mirchisi", "o‘qituvchi"], "SMM specialist."),
             SQ("YouTube qachon ro‘yxatdan o‘tgan?", "2005-yil 14-fevral", ["2013-yil 14-avgust", "2004-yil 4-fevral", "2010-yil 6-oktabr"], "YouTube.", "medium"),
             SQ("Telegram da kanalni qidiruv orqali hamma topa oladigan turi?", "Public channel (ochiq kanal)", ["Private channel", "Secret chat", "Bot"], "Public."),
             SQ("Raqobatchilardan farqlash uchun nom, belgi, dizayn majmuasi?", "brend", ["platforma", "domen", "hosting"], "Brand."),
             SQ("SMM kamchiligi?", "ko‘p vaqt va mehnat talab etadi", ["auditoriyasi yo‘q", "bepul emas (har doim)", "faqat televizorda"], "Cons.", "medium"),
             SQ("Telegram yaratilgan yil?", "2013-yil", ["2005-yil", "2010-yil", "2004-yil"], "Telegram.", "medium"),
             SQ("Reklama matnini tuzuvchi va g‘oya topuvchi shaxs?", "kopirayter", ["SEO mutaxassis", "administrator", "dizayner (faqat rasm)"], "Copywriter.", "medium"),
             code_q(S("Ushbu dastur natijasi «Facebook» bo‘lishi uchun x, y, z qiymatlari qanday bo‘lishi kerak?",
                      ["x = False, y = False, z = True", "x = True, y = True, z = True", "x = True, y = False, z = False", "x = False, y = True, z = False"], 0,
                      ["TTT va TFF da 3-shart (Instagram), FTF da 1-shart (Youtube).", "FFT: 1-shart False; 2-shart not x = True → Facebook."], "hard"),
                    "x = False\ny = False\nz = True\nif not x and y:\n    print(\"Youtube\")\nelif not x or not y and z:\n    print(\"Facebook\")\n"
                    "elif not x or y or not y and x:\n    print(\"Instagram\")\nelse:\n    print(\"Telegram\")".replace("x = False\ny = False\nz = True", "x = ...\ny = ...\nz = ..."))])
assert run_py("x = False\ny = False\nz = True\nif not x and y:\n    print('Youtube')\nelif not x or not y and z:\n    print('Facebook')\nelse:\n    print('x')") == "Facebook"

s02 = bilim("Kontent rejasi va statistika",
            "Kontent reja — qachon, qaysi tarmoqda, qanday post (matn, rasm, video, so‘rovnoma) chiqishi jadvali. Maqsadli auditoriya (yosh, qiziqish, hudud) aniqlanadi. "
            "Statistika ko‘rsatkichlari: obunachilar, qamrov (reach — postni ko‘rgan noyob foydalanuvchilar), ko‘rishlar, layk/izoh/ulashish, ER (engagement rate — "
            "jalb qilish: (layk + izoh + ulashish) / obunachilar · 100%), CTR (havolani bosganlar / ko‘rganlar · 100%). Telegram — TGStat, Instagram — Insights.",
            Q("1000 obunachili kanalda postga 40 layk, 8 izoh, 2 ulashish. ER?", ["5%", "4%", "50%", "0,5%"], 0, "To‘g‘ri: 50 / 1000 · 100 = 5%."),
            ["Kontent reja — jadval.", "ER = faollik / obunachilar · 100.", "CTR = bosish / ko‘rish · 100."],
            [O("Kanalda 2000 obunachi. Postga 120 layk, 30 izoh, 10 ulashish. ER necha foiz?", 8, ["120 + 30 + 10 = 160.", "160 / 2000 · 100 = 8%."], "medium"),
             O("Reklamani 5000 kishi ko‘rdi, 150 kishi havolani bosdi. CTR necha foiz?", 3, ["150 / 5000 · 100 = 3%."], "medium"),
             O("Obunachilar 800 dan 1000 ga oshdi. O‘sish necha foiz?", 25, ["(1000 − 800) / 800 · 100 = 25%."], "medium"),
             SQ("Postni ko‘rgan noyob foydalanuvchilar soni?", "qamrov (reach)", ["CTR", "ER", "bounce"], "Reach."),
             SQ("Kontent reja nima?", "postlar qachon va qayerda chiqishi jadvali", ["sayt kodi", "parollar ro‘yxati", "server sozlamasi"], "Plan."),
             SQ("Maqsadli auditoriya?", "kontent mo‘ljallangan odamlar guruhi (yosh, qiziqish, hudud)", ["barcha odamlar", "faqat raqobatchilar", "dasturchilar"], "Audience."),
             SQ("Telegram kanallari statistikasi xizmati?", "TGStat", ["Photoshop", "Excel Online", "WinRAR"], "TGStat."),
             O("Kanalda 4000 obunachi, ER 2,5%. Postdagi umumiy faollik (layk+izoh+ulashish) nechta?", 100, ["4000 · 2,5 / 100 = 100."], "hard"),
             SQ("Auditoriya faolligini oshiruvchi kontent?", "so‘rovnoma va savol-javob", ["faqat uzun matn", "postsiz kunlar", "takroriy reklama"], "Engagement."),
             SQ("Instagram ichki statistikasi?", "Insights", ["TGStat", "Analytics.uz", "Excel"], "Insights."),
             SQ("Post chiqarish uchun eng yaxshi vaqtni qanday aniqlash?", "statistika bo‘yicha auditoriya faol soatlarini ko‘rib", ["tasodifiy", "faqat tunda", "faqat dushanba"], "Timing.")])

s03 = bilim("CMS tushunchasi",
            "CMS (Content Management System — kontentni boshqarish tizimi) — tayyor shablonlar, ma’lumot kiritish va dizayn funksiyalari to‘plamidan iborat platforma; "
            "dasturlashsiz sayt yaratish va yangilash imkonini beradi. Guruhlari: ochiq kodli (bepul; WordPress, Joomla, Drupal, OpenCart, Magento, PrestaShop) va yopiq "
            "kodli (tijoriy, kodini o‘zgartirib bo‘lmaydi; Shopify, 1C-Bitrix, CS-Cart, DataLife Engine). Shablon (template) — tayyor dizayn; plagin — qo‘shimcha "
            "funksiya moduli. Hosting — sayt ma’lumotlari saqlanadigan server joyi; domen — sayt nomi.",
            Q("CMS — bu?", ["tayyor shablonlar va kontent boshqarish funksiyalari to‘plamidan iborat platforma", "ijtimoiy tarmoq", "marketing turi", "HTML teglar to‘plamidan iborat sahifa"], 0,
              "To‘g‘ri."),
            ["Ochiq kodli: WordPress, Joomla, Drupal.", "Yopiq kodli: Shopify, 1C-Bitrix.", "Shablon — dizayn, plagin — funksiya."],
            [SQ("Saytdagi barcha ma’lumotlar saqlanishi uchun serverdan ajratilgan joy?", "hosting", ["plagin", "forum", "domen"], "Hosting."),
             SQ("CMS platformalari nechta guruhga bo‘linadi?", "2 ta: ochiq va yopiq kodli", ["3 ta: kichik, o‘rta, katta", "4 ta", "bo‘linmaydi"], "Two."),
             SQ("Ochiq kodli CMS?", "WordPress", ["Shopify", "1C-Bitrix", "DataLife Engine"], "Open source."),
             SQ("Yopiq kodli CMS?", "Shopify", ["WordPress", "Joomla", "Drupal"], "Proprietary."),
             SQ("CMS ga qo‘shimcha funksiya qo‘shuvchi modul?", "plagin", ["shablon", "domen", "hosting"], "Plugin."),
             SQ("Tayyor dizayn namunasi?", "shablon (template)", ["plagin", "server", "brauzer"], "Template."),
             SQ("Kodini ko‘rish va o‘zgartirish mumkin bo‘lmagan, shifrlangan dasturiy ta’minot?", "yopiq kodli platforma", ["ochiq kodli platforma", "bulutli LMS", "MOOC"], "Closed.", "medium"),
             SQ("CMS ning afzalligi?", "dasturlashni bilmasdan sayt yaratish va yangilash", ["faqat dasturchilar uchun", "Internetsiz ishlash", "bepul domen (har doim)"], "Benefit."),
             SQ("Onlayn do‘kon uchun ochiq kodli CMS?", "OpenCart (Magento, PrestaShop)", ["Shopify", "Moodle", "Coursera"], "E-commerce.", "medium"),
             SQ("Drupal qanday CMS?", "ochiq kodli", ["yopiq kodli", "LMS", "MOOC"], "Drupal."),
             SQ("1C-Bitrix qanday CMS?", "yopiq kodli (tijoriy)", ["ochiq kodli", "ijtimoiy tarmoq", "LMS"], "Bitrix.", "medium")])

s04 = bilim("CMS da sayt yuritish",
            "WordPress da sayt: hosting va domen → CMS o‘rnatish → administrator paneli (/wp-admin) → mavzu (theme) tanlash → sahifalar (statik: «Biz haqimizda») va "
            "yozuvlar (postlar, sana bo‘yicha) → menyu → vidjetlar → plaginlar (forma, SEO, zaxira). Rollar: administrator, muharrir, muallif, obunachi. Kontentni "
            "yangilash, zaxira nusxa, plaginlar va CMS yangilanishlari — xavfsizlik uchun muhim.",
            Q("WordPress administrator paneli manzili odatda?", ["/wp-admin", "/index.html", "/login.php (har doim)", "/cpanel-post"], 0, "To‘g‘ri."),
            ["Sahifa — statik; yozuv — sana bo‘yicha post.", "Mavzu — dizayn; plagin — funksiya; vidjet — yon blok.", "Rollar: administrator, muharrir, muallif."],
            [SQ("WordPress da «Biz haqimizda» kabi doimiy material?", "sahifa (page)", ["yozuv (post)", "plagin", "vidjet"], "Page."),
             SQ("Yangiliklar (sana bo‘yicha) uchun?", "yozuv (post)", ["sahifa", "mavzu", "menyu"], "Post."),
             SQ("Sayt dizaynini almashtirish?", "boshqa mavzu (theme) tanlash", ["plagin o‘chirish", "domen almashtirish", "post yozish"], "Theme."),
             SQ("Yon paneldagi kalendar, qidiruv kabi bloklar?", "vidjetlar", ["plaginlar", "sahifalar", "rollar"], "Widgets.", "medium"),
             SQ("Boshqalar postlarini tahrir qila oladigan rol?", "muharrir (editor)", ["obunachi", "mehmon", "muallif"], "Editor.", "medium"),
             SQ("Saytda aloqa formasi qo‘shish?", "forma plaginini o‘rnatish", ["mavzuni o‘chirish", "domenni almashtirish", "hosting sotib olish"], "Plugin."),
             SQ("CMS saytining xavfsizligi uchun?", "CMS va plaginlarni yangilab turish", ["admin parolini 12345 qilish", "zaxirani o‘chirish", "hamma rolni administrator qilish"],
                "Updates."),
             SQ("Faqat o‘z postlarini yoza oladigan rol?", "muallif (author)", ["administrator", "muharrir", "obunachi"], "Author.", "medium"),
             SQ("Sayt menyusini sozlash bo‘limi?", "Tashqi ko‘rinish → Menyular", ["Plaginlar → O‘rnatish", "Foydalanuvchilar", "Sozlamalar → Media"], "Menus.", "medium"),
             SQ("CMS da kontentni kim yangilaydi?", "administrator panelidan sayt egasi/muharrirlar", ["faqat hosting kompaniyasi", "faqat brauzer", "hech kim"], "Admin."),
             SQ("Maktab saytida yangi e’lon joylash eng qulay usuli?", "admin panelida yangi yozuv qo‘shish", ["HTML kodni qo‘lda o‘zgartirish", "yangi domen olish", "hostingni almashtirish"],
                "Workflow.")])

s05 = bilim("LMS tushunchasi",
            "LMS (Learning Management System — ta’limni boshqarish tizimi) — o‘quv materiallari, topshiriqlar, testlar va natijalarni bir joyda boshqarish platformasi. "
            "Turlari: o‘rnatiladigan ochiq kodli (Moodle — 15 xil interfaol vosita, test va monitoring; Chamilo; LearnDash — WordPress plagini) va bulutli (Google "
            "Classroom, Canvas, Edmodo). Google Classroom bo‘limlari: Stream (Lenta — e’lonlar va ketma-ketlik), Classwork (Topshiriqlar — materiallar), People, Grades.",
            Q("LMS ning bulutli platformasi?", ["Google Classroom", "WordPress", "Joomla", "Instagram"], 0, "To‘g‘ri."),
            ["LMS — ta’limni boshqarish.", "Moodle — ochiq kodli; Classroom — bulutli.", "Stream — lenta; Classwork — materiallar."],
            [SQ("LMS qisqartmasi?", "Learning Management System", ["Local Media Service", "Light Mail System", "Link Map Site"], "LMS."),
             SQ("15 turdagi interfaol vositaga ega, test va monitoring uchun platforma?", "Moodle", ["Joomla", "Shopify", "Telegram"], "Moodle."),
             SQ("Google Classroom da kurs materiallari bo‘limi?", "Classwork", ["Stream", "People", "Grades"], "Classwork.", "medium"),
             SQ("Google Classroom da e’lonlar ketma-ketligi bo‘limi?", "Stream", ["Classwork", "People", "Grades"], "Stream.", "medium"),
             SQ("Masofaviy mashg‘ulot materiallari, topshiriqlar va natijalarni bir tizimda boshqarish?", "LMS", ["CMS", "SMM", "MOOC"], "LMS."),
             SQ("WordPress uchun LMS plagini?", "LearnDash", ["Moodle", "Coursera", "Canva"], "LearnDash.", "medium"),
             SQ("LMS da o‘qituvchi nimani kuzatadi?", "o‘quvchilar topshiriq va test natijalarini", ["sayt reklamasini", "server haroratini", "ijtimoiy tarmoq layklarini"], "Monitoring."),
             SQ("Ochiq kodli LMS?", "Moodle", ["Google Classroom", "Canvas Cloud", "Instagram"], "Open source."),
             SQ("Google Classroom da o‘quvchilar ro‘yxati?", "People", ["Stream", "Classwork", "Drive"], "People."),
             SQ("LMS va CMS farqi?", "LMS — ta’lim jarayoni; CMS — sayt kontenti", ["farqi yo‘q", "CMS — test", "LMS — onlayn do‘kon"], "Difference.", "medium"),
             SQ("Bulutli LMS ning afzalligi?", "o‘rnatish va server kerak emas", ["Internetsiz ishlaydi", "kodini o‘zgartirish mumkin", "faqat bitta o‘quvchi"], "Cloud.")])

s06 = bilim("LMS da kurs tashkil etish",
            "Kurs tashkil etish: kurs yaratish (nom, tavsif) → bo‘limlar/mavzular → materiallar (fayl, video, havola) → topshiriqlar (muddat, ball) → testlar → "
            "o‘quvchilarni qo‘shish (kod yoki havola) → baholash va izoh → hisobotlar. Google Classroom: «Sinf qo‘shish» — kurs kodi; «Topshiriq», «Test topshirig‘i» "
            "(Google Forms), «Savol», «Material». Moodle da kurs kategoriyalari, resurslar va faoliyatlar (forum, test, topshiriq).",
            Q("Google Classroom da o‘quvchi kursga qanday qo‘shiladi?", ["kurs kodi yoki taklif havolasi orqali", "faqat o‘qituvchi uyiga borib", "SMS orqali parol", "qo‘shilib bo‘lmaydi"], 0,
              "To‘g‘ri."),
            ["Kurs → bo‘lim → material/topshiriq/test.", "Kurs kodi bilan qo‘shilish.", "Muddat va ball belgilanadi."],
            [SQ("Google Classroom testlari qaysi xizmatda tuziladi?", "Google Forms", ["Google Maps", "Google Translate", "YouTube"], "Forms."),
             SQ("Topshiriq yaratishda nima belgilanadi?", "muddat va maksimal ball", ["sayt domeni", "server IP", "shrift litsenziyasi"], "Assignment."),
             SQ("Moodle da muhokama uchun faoliyat?", "forum", ["test", "fayl", "sahifa"], "Forum."),
             SQ("Kurs tuzilishi?", "kurs → bo‘limlar → materiallar va topshiriqlar", ["faqat bitta fayl", "faqat video", "faqat test"], "Structure."),
             SQ("O‘quvchi topshiriqni muddatidan keyin yuborsa Classroom?", "«Kechikib topshirildi» deb belgilaydi", ["qabul qilmaydi (har doim)", "o‘chiradi", "o‘qituvchiga ko‘rinmaydi"],
                "Late.", "medium"),
             SQ("Moodle da resurs va faoliyat farqi?", "resurs — o‘qish uchun material, faoliyat — o‘quvchi bajaradigan ish", ["farqi yo‘q", "resurs — test", "faoliyat — fayl"], "Moodle.", "hard"),
             SQ("Kursga havolani (video) qo‘shish turi?", "material", ["test", "baho", "foydalanuvchi"], "Material."),
             SQ("O‘qituvchi ishga izoh yozishi?", "baholash va fikr-mulohaza", ["kursni o‘chirish", "domen", "plagin"], "Feedback."),
             SQ("Classroom da barcha baholar jadvali?", "Grades (Baholar)", ["Stream", "People", "Calendar"], "Grades.", "medium"),
             SQ("Kurs boshida o‘quvchilarga nima beriladi?", "kurs tavsifi, rejasi va baholash mezonlari", ["faqat parol", "server kaliti", "hech narsa"], "Syllabus."),
             SQ("Moodle da kurslar qanday guruhlanadi?", "kategoriyalarga", ["plaginlarga", "domenlarga", "vidjetlarga"], "Categories.", "medium")])

s07 = bilim("MOOC platformalari",
            "MOOC (Massive Open Online Courses — ommaviy ochiq onlayn kurslar) — keng auditoriya uchun ochiq onlayn kurslar; atama 2008-yil (Devid Kormier, Brayan "
            "Aleksandr). Platformalar: Coursera, edX, Udacity, Khan Academy (birinchi video YouTube da 2006-yil), Stepik, FutureLearn; o‘zbekcha — Itsmart, "
            "Muno. Afzalliklari: bepul yoki arzon, dunyoning yaxshi o‘qituvchilari, erkin jadval, sertifikat. Kamchiliklari: mustaqil o‘qish talab qiladi, "
            "topshiriqlarni to‘liq nazorat qilib bo‘lmaydi. Moodle, Joomla, Drupal — MOOC emas (LMS, CMS).",
            Q("Faqat MOOC: 1) Moodle 2) Coursera 3) Joomla 4) Drupal 5) Udacity 6) Khan Academy?", ["2, 5, 6", "1, 2, 6", "3, 4, 5", "2, 4, 6"], 0, "To‘g‘ri."),
            ["Coursera, edX, Udacity, Khan Academy — MOOC.", "Moodle — LMS; Joomla, Drupal — CMS.", "MOOC — 2008-yil."],
            [SQ("MOOC qisqartmasi?", "Massive Open Online Courses", ["Media Open Office Course", "Mobile Online Offline Class", "Main Open Order Center"], "MOOC."),
             SQ("MOOC atamasi paydo bo‘lgan yil?", "2008-yil", ["1998-yil", "2015-yil", "2020-yil"], "2008.", "medium"),
             SQ("MOOC kamchiligi?", "topshiriqlarni bajarishni to‘liq nazorat qilib bo‘lmaydi", ["juda qimmat", "faqat bitta o‘quvchi", "o‘qituvchi yo‘q (hammasida)"], "Cons."),
             SQ("Khan Academy ning birinchi videosi YouTube ga yuklangan yil?", "2006-yil", ["2012-yil", "2001-yil", "2010-yil"], "Khan.", "medium"),
             SQ("MOOC platformasi?", "Coursera", ["Joomla", "Drupal", "Moodle"], "Coursera."),
             SQ("MOOC afzalligi?", "erkin dars jadvali va bepul o‘qish imkoni", ["faqat yuzma-yuz", "faqat kunduzi", "sertifikat yo‘q (har doim)"], "Pros."),
             SQ("Keng auditoriya uchun ochiq onlayn kurslardan foydalanish?", "MOOC", ["CMS", "SMM", "LMS (o‘rnatiladigan)"], "MOOC."),
             SQ("Moodle qaysi turdagi tizim?", "LMS", ["MOOC", "CMS", "ijtimoiy tarmoq"], "LMS."),
             SQ("MOOC kursini tugatgach nima olish mumkin?", "sertifikat", ["pasport", "diplom (har doim davlat)", "domen"], "Certificate."),
             SQ("Udacity qaysi yo‘nalishga ixtisoslashgan?", "texnologiya va dasturlash kurslari", ["oziq-ovqat yetkazish", "taksi", "musiqa striming"], "Udacity.", "medium"),
             SQ("MOOC da o‘qish uchun eng muhim sifat?", "mustaqil o‘qish va o‘z-o‘zini nazorat", ["tez yozish", "chiroyli xat", "baland ovoz"], "Self-study.")])

s08 = bilim("Web-freelance",
            "Frilans — mustaqil, buyurtma asosida masofadan ishlash (dasturlash, dizayn, tarjima, SMM, matn yozish). Xalqaro platformalar: Upwork, Freelancer.com, "
            "Fiverr, Kwork; mahalliy — hirelancer.uz. Jarayon: profil va portfolio → buyurtmaga taklif → shartnoma va muddat → bajarish → to‘lov (platforma kafolati, "
            "escrow). Mustaqil ishlar 2 ga bo‘linadi: buyurtmalar bo‘yicha (loyiha) va doimiy masofaviy ish. Muhim: reyting, sharhlar, muddatga rioya.",
            Q("Mahalliy frilans sayti?", ["hirelancer.uz", "upwork.com", "fiverr.com", "olx.uz"], 0, "To‘g‘ri."),
            ["Upwork, Fiverr, Freelancer.com — xalqaro.", "Portfolio va reyting muhim.", "Escrow — platforma kafolati."],
            [SQ("Xalqaro frilans platformasi?", "Upwork", ["lex.uz", "my.gov.uz", "Moodle"], "Upwork."),
             SQ("Frilanser — kim?", "mustaqil, buyurtma asosida ishlaydigan mutaxassis", ["davlat xizmatchisi", "doimiy ofis xodimi (faqat)", "talaba (faqat)"], "Freelancer."),
             SQ("Frilanserning bajarilgan ishlari to‘plami?", "portfolio", ["rezyume sarlavhasi", "domen", "plagin"], "Portfolio."),
             SQ("Mustaqil ishlar nechaga bo‘linadi?", "2 ga", ["3 ga", "4 ga", "bo‘linmaydi"], "Two.", "medium"),
             SQ("Pulni ish tugaguncha platforma ushlab turishi?", "escrow (kafolatli to‘lov)", ["avans", "kredit", "soliq"], "Escrow.", "medium"),
             SQ("Frilansda buyurtmachi ishonchi uchun?", "reyting va sharhlar", ["chiroyli avatar (faqat)", "ko‘p xabar yozish", "arzon narx (faqat)"], "Reputation."),
             SQ("Xizmatlarni «kwork» (paket) sifatida sotish platformasi?", "Fiverr (Kwork)", ["Upwork Enterprise", "Coursera", "Moodle"], "Gigs.", "medium"),
             SQ("Frilansda eng muhim qoida?", "kelishilgan muddat va sifatga rioya qilish", ["oldindan to‘liq pul olish (har doim)", "javob bermaslik", "portfolio ko‘rsatmaslik"], "Deadline."),
             SQ("Frilans ishga misol?", "buyurtma bo‘yicha sayt yaratish", ["zavodda smenada ishlash", "maktabda dars (shtatda)", "do‘konda sotuvchi"], "Example."),
             SQ("Buyurtmachi platformadan tashqarida to‘lashni taklif qilsa?", "rad etish — kafolat yo‘qoladi va firibgarlik xavfi", ["darhol rozi bo‘lish", "karta PIN ini yuborish",
                                                                                                                               "profilni o‘chirish"], "Safety.", "medium"),
             SQ("Freelancer saytlari qatori?", "Upwork, Freelancer.com, Fiverr", ["Moodle, Coursera, edX", "WordPress, Joomla, Drupal", "Telegram, Instagram, Facebook"], "Sites.")])

s09 = bilim("Vaziyatga mos tizimni tanlash",
            "Tanlash qoidasi: sayt kontentini admin panel orqali yangilash — CMS; ijtimoiy tarmoqlarda kontent tarqatish va faollikni kuzatish — SMM; o‘quv "
            "materiallari, topshiriq va natijalarni boshqarish — LMS; keng auditoriya uchun ochiq onlayn kurslar — MOOC; qidiruvda yuqori o‘rin — SEO; jamoatchilik bilan "
            "aloqa — PR; buyurtma bo‘yicha masofaviy ish — frilans.",
            Q("Maktab masofaviy darslar topshiriqlari va natijalarini bir tizimda boshqarmoqchi. Mos tizim?", ["LMS", "CMS", "SMM", "MOOC"], 0, "To‘g‘ri."),
            ["Sayt kontenti — CMS.", "Ijtimoiy tarmoq — SMM.", "Ta’lim jarayoni — LMS; ochiq kurslar — MOOC."],
            [SQ("Kutubxona sayti sahifalarini admin panel orqali yangilash?", "CMS", ["LMS", "SMM", "MOOC"], "CMS."),
             SQ("Yangi xizmat haqida Instagram va Telegramda xabar tarqatish va faollikni kuzatish?", "SMM", ["CMS", "LMS", "MOOC"], "SMM."),
             SQ("O‘qituvchi malakasini Coursera kursida oshirish?", "MOOC", ["CMS", "SMM", "SEO"], "MOOC."),
             SQ("Sayt Google qidiruvida yuqorida chiqishi kerak?", "SEO", ["LMS", "MOOC", "PR"], "SEO."),
             SQ("Kompaniya jamoatchilik bilan munosabat va obro‘ni boshqaradi?", "PR", ["CMS", "LMS", "MOOC"], "PR."),
             SQ("Dizayner xorijiy buyurtmachilar uchun masofadan logotip chizmoqchi?", "frilans platformasi (Upwork, Fiverr)", ["LMS", "CMS", "e-imzo"], "Freelance."),
             SQ("Onlayn do‘kon ochish uchun?", "CMS (masalan, OpenCart yoki Shopify)", ["Moodle", "Coursera", "TGStat"], "E-shop.", "medium"),
             SQ("O‘quv markazi testlar va baholarni avtomatik yuritmoqchi?", "LMS (Moodle)", ["WordPress (blog)", "Instagram", "Fiverr"], "LMS.", "medium"),
             SQ("Kanal statistikasi asosida post vaqtini tanlash qaysi faoliyat?", "SMM", ["CMS", "LMS", "PR"], "SMM.", "medium"),
             SQ("Universitet butun dunyo uchun bepul ochiq kurs chiqarmoqchi?", "MOOC platformasi (edX, Coursera)", ["CMS", "SMM", "LMS (yopiq)"], "MOOC.", "medium"),
             SQ("Blog yuritish uchun eng mos?", "WordPress (CMS)", ["Moodle (LMS)", "Coursera", "Upwork"], "Blog.")])

ATT111 = {
    # 204 (Attestatsiya 2024-04)
    "11.1.01": A("Attestatsiya, 2024-aprel", 0, S("Quyida berilgan ta’riflardan qaysi biri «Xavfsizlik devori» — Firewall (yoki Brandmauer) atamasini to‘g‘ri ifodalaydi?",
                                                  ["tarmoq trafigini bloklash va filtrlash uchun mo‘ljallangan, tarmoqqa kirishni boshqaruvchi qurilma yoki dasturiy ta’minot",
                                                   "mavjud xavf natijasida bo‘lishi mumkin bo‘lgan hujum turi",
                                                   "o‘z-o‘zidan ko‘payuvchi, axborot va dasturlarga zarar yetkazuvchi dastur",
                                                   "kompyuterdagi ma’lumotlarni o‘chirish yoki zararlashdan himoyalash"], 0, ["Firewall — trafik filtri va kirishni boshqaruvchi."], "easy")),
    # 584 (Attestatsiya 2022)
    "11.1.02": A("Attestatsiya, 2022", 0, SQ("Kompyuter viruslari ta’sir qilishi bo‘yicha qanday turlarga bo‘linadi?", "xavfsiz, xavfli va o‘ta xavfli",
                                             ["faylli, yuklovchi va makro", "katta, o‘rta va kichik", "ochiq va yopiq"], "Ta’sir bo‘yicha — xavfsiz, xavfli, o‘ta xavfli.", "medium")),
    # 155 (Attestatsiya 2022)
    "11.1.03": A("Attestatsiya, 2022", 0, SQ("Dinamik parol — bu:", "bir marta ishlatiladigan parol", ["sertifikat", "foydalanuvchi ismi", "ko‘p marta ishlatiladigan parol"],
                                             "Dinamik — har kirishda yangi.", "easy")),
    # 19468 (Attestatsiya 2024-10)
    "11.1.04": A("Attestatsiya, 2024-oktabr", 0, SQ("Maxfiy ma’lumotlarni ruxsat etilmagan vaziyatlarda ham ochish, ya’ni deshifrogrammalar olish usullarini o‘rganadigan soha qanday ataladi?",
                                                    "kriptotahlil", ["kriptologiya", "kriptografiya", "shifrlash"], "Kriptotahlil — kalitsiz ochish.", "medium")),
    # 19280 (Attestatsiya 2022)
    "11.1.05": A("Attestatsiya, 2022", 0, SQ("RSA — bu?", "asimmetrik kalitlar asosidagi shifrlash usuli", ["simmetrik kalitli shifrlash usuli", "arxivlash dasturi", "antivirus"],
                                             "RSA — ochiq va yopiq kalit.", "easy")),
    # 19229 (Attestatsiya 2022)
    "11.1.06": A("Attestatsiya, 2022", 0, SQ("ERI qaysi algoritmda yaratilgan?", "RSA (Rivest, Shamir, Adleman)", ["AES", "ZIP", "Sezar shifri"], "ERI — asimmetrik, RSA.", "easy")),
    "11.1.07": A("Attestatsiyaga o‘xshash savol", 0, SQ("Oxirgi to‘liq zaxiradan keyin o‘zgargan barcha fayllarni saqlaydigan zaxira turi?", "differensial zaxira",
                                                        ["inkremental zaxira", "to‘liq zaxira", "ko‘zgu nusxa"], "Differensial — oxirgi to‘liqdan beri.", "medium")),
}
ATT112 = {
    # 19145 (Attestatsiya 2022)
    "11.2.01": A("Attestatsiya, 2022", 0, SQ("Elektron hukumatning 4 ta yo‘nalishi qaysi qatorda to‘g‘ri berilgan?", "G2G, G2C, G2B, G2F", ["B2B, B2C, C2C, C2B", "G2G, B2B, C2C, F2F",
                                                                                                                         "HTTP, FTP, SMTP, DNS"], "Government to …", "medium")),
    "11.2.02": A("Attestatsiyaga o‘xshash savol", 0, SQ("Yagona interaktiv davlat xizmatlari portali manzili?", "my.gov.uz", ["lex.uz", "kun.uz", "olx.uz"], "my.gov.uz.", "easy")),
    "11.2.03": A("Attestatsiyaga o‘xshash savol", 0, SQ("OLX kabi saytlarda fuqarolarning bir-biriga tovar sotishi qaysi elektron tijorat modeli?", "C2C modeli",
                                                        ["B2B modeli", "B2C modeli", "G2C modeli"], "Consumer to consumer.", "easy")),
    # 144 (Attestatsiya 2022)
    "11.2.04": A("Attestatsiya, 2022", 0, SQ("Elektron raqamli imzo qaysi algoritmlar asosida ishlab chiqiladi?", "El-Gamal, RSA", ["Kerberos", "DES (Data Encryption Standard)",
                                                                                                                                "AES (Advanced Encryption Standard)"], "Asimmetrik.", "medium")),
    "11.2.05": A("Attestatsiyaga o‘xshash savol", 0, SQ("Quyidagilardan qaysi biri shaxsga doir ma’lumot hisoblanadi?", "fuqaroning JShShIR raqami",
                                                        ["valyuta kursi", "ob-havo prognozi", "futbol natijasi"], "Shaxsni aniqlaydi.", "easy")),
}
ATT120 = {
    # 163 (Attestatsiya 2022)
    "12.0.01": A("Attestatsiya, 2022", 0, S("SMM. Bog‘liqlikni aniqlang. 1 — Telegram, 2 — YouTube, 3 — Instagram, 4 — Facebook; X — Mark Zuckerberg, Y — P. Durov, Z — Steve Chen, "
                                            "M — Kevin Systrom.", ["1-Y, 2-Z, 3-M, 4-X", "1-X, 2-Z, 3-M, 4-Y", "1-Z, 2-X, 3-M, 4-Y", "1-Y, 2-M, 3-Z, 4-X"], 0,
                                            ["Telegram — Durov, YouTube — Steve Chen, Instagram — Systrom, Facebook — Zuckerberg."], "medium")),
    "12.0.02": A("Attestatsiyaga o‘xshash savol", 0, O("Telegram kanalida 1500 obunachi. Postga 60 layk, 12 izoh va 3 ulashish bo‘ldi. Jalb qilish darajasi (ER) necha foiz?", 5,
                                                       ["60 + 12 + 3 = 75.", "75 / 1500 · 100 = 5%."], "medium")),
    # 147 (Attestatsiya 2022)
    "12.0.03": A("Attestatsiya, 2022", 0, S("CMS (content management system — kontentni boshqaruv tizimi) — bu:",
                                            ["tayyor shablonli tuzilmalar, ma’lumotlarni kiritish va dizayn ishlariga mo‘ljallangan funksiyalar to‘plamidan iborat platforma",
                                             "ko‘plab faol foydalanuvchilarga ega internet platforma", "marketing faoliyatining ijtimoiy mediada amalga oshirilishi",
                                             "mazmuni sayt tizimi mexanizmi tomonidan to‘ldiriladigan HTML teglar to‘plamidan iborat sahifa"], 0, ["CMS — shablon va funksiyalar platformasi."], "easy")),
    # 18320 (Attestatsiya 2026)
    "12.0.04": A("Attestatsiya, 2026", 0, SQ("Saytdagi barcha ma’lumotlar saqlanishi uchun serverdan maxsus ajratilgan joy nima deb ataladi?", "hosting", ["plagin", "forum", "domen"],
                                             "Hosting — joy, domen — nom.", "easy")),
    # 594 (Attestatsiya 2022)
    "12.0.05": A("Attestatsiya, 2022", 0, SQ("Quyidagilardan qaysi biri LMS ning bulutli platformasi hisoblanadi?", "Google Classroom", ["Moodle (o‘rnatiladigan)", "WordPress", "Joomla"],
                                             "Bulutli LMS — Google Classroom.", "easy")),
    # 595 (Attestatsiya 2022)
    "12.0.06": A("Attestatsiya, 2022", 0, SQ("Google Classroom platformasida kurs materiallari bilan tanishish qaysi bo‘lim orqali amalga oshiriladi?", "Classwork",
                                             ["Stream", "People", "Grades"], "Classwork — topshiriqlar va materiallar.", "medium")),
    # 17999 (Attestatsiya 2024-04)
    "12.0.07": A("Attestatsiya, 2024-aprel", 0, S("Faqat ommaviy ochiq onlayn kurslar (MOOC) berilgan javobni belgilang: 1. Moodle 2. Coursera 3. Joomla 4. Drupal 5. Udacity 6. Khan Academy",
                                                  ["2, 5, 6", "3, 4, 5", "2, 4, 6", "1, 2, 6"], 0, ["Moodle — LMS; Joomla, Drupal — CMS.", "MOOC: Coursera, Udacity, Khan Academy."], "medium")),
    # 588 (Attestatsiya 2022)
    "12.0.08": A("Attestatsiya, 2022", 0, SQ("Mahalliy frilans saytini ko‘rsating.", "hirelancer.uz", ["upwork.com", "fiverr.com", "freelancer.com"], "Mahalliy — .uz.", "easy")),
    # 23770 (Attestatsiya 2026-10)
    "12.0.09": A("Attestatsiya, 2026-oktabr", 0, S("Maktab axborot-resurs markazida to‘rt ehtiyoj: 1) sayt sahifalaridagi matn, rasm va e-kitoblar haqidagi ma’lumotlarni administrator paneli "
                                                   "orqali yangilash; 2) yangi xizmatlar haqidagi kontentni ijtimoiy tarmoqlarda tarqatish va faollikni kuzatish; 3) masofaviy mashg‘ulot "
                                                   "materiallari, topshiriqlari va natijalarini bir tizimda boshqarish; 4) keng auditoriya uchun ochiq onlayn kurslardan foydalanish. "
                                                   "Qaysi moslashtirish to‘g‘ri?", ["1-CMS; 2-SMM; 3-LMS; 4-MOOC", "1-CMS; 2-LMS; 3-SMM; 4-MOOC", "1-MOOC; 2-SMM; 3-LMS; 4-CMS",
                                                                                     "1-LMS; 2-SMM; 3-CMS; 4-MOOC"], 0,
                                                   ["Sayt kontenti — CMS; ijtimoiy tarmoq — SMM.", "Ta’lim jarayoni — LMS; ochiq kurslar — MOOC."], "medium")),
}

if __name__ == "__main__":
    yoz("11.1", [(f"11.1.0{i}", [t]) for i, t in enumerate([x01, x02, x03, x04, x05, x06, x07], 1)], ATT111)
    yoz("11.2", [(f"11.2.0{i}", [t]) for i, t in enumerate([e01, e02, e03, e04, e05], 1)], ATT112)
    yoz("12.0", [(f"12.0.0{i}", [t]) for i, t in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09], 1)], ATT120)

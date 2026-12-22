"""5.2 Scratch — moslashtirish va ko'p javobli savollar (sprayt holati hisoblanadi)."""
import math

from savol_xil_yordam import K, KX, M, add


def sprite(cmds, x=0.0, y=0.0, d=90.0):
    """Scratch: yo'nalish 90° — o'ngga, 0° — yuqoriga; o'ngga burilish yo'nalishni oshiradi."""
    for c, v in cmds:
        if c == "yur":
            x, y = x + v * math.sin(math.radians(d)), y + v * math.cos(math.radians(d))
        elif c == "o‘ngga":
            d += v
        elif c == "chapga":
            d -= v
        elif c == "x":
            x += v
        elif c == "y":
            y += v
    return round(x), round(y)


def stxt(cmds):
    out = []
    for c, v in cmds:
        out.append({"yur": f"[{v}] qadam yur", "o‘ngga": f"o‘ngga [{v}]° buril", "chapga": f"chapga [{v}]° buril",
                    "x": f"x ni [{v}] ga o‘zgartir", "y": f"y ni [{v}] ga o‘zgartir"}[c])
    return "; ".join(out)


SCR = [[("yur", 40), ("o‘ngga", 90), ("yur", 30)], [("x", 20), ("y", -50)], [("o‘ngga", 180), ("yur", 60)],
       [("chapga", 90), ("yur", 25), ("x", 10)]]
POS = [sprite(s) for s in SCR]
assert len(set(POS)) == len(POS)


def var_run(steps):
    v = 0
    for op, n in steps:
        v = n if op == "=" else v + n
    return v


LOOP = [("[x] ni [0] ga tenglashtir; [5] marta takrorla [[x] ni [3] ga o‘zgartir]", 15),
        ("[x] ni [10] ga tenglashtir; [4] marta takrorla [[x] ni [-2] ga o‘zgartir]", 2),
        ("[x] ni [1] ga tenglashtir; [3] marta takrorla [[x] ni [x] ga o‘zgartir]", 8),
        ("[x] ni [0] ga tenglashtir; [x] ni [7] ga o‘zgartir; [x] ni [7] ga tenglashtir", 7)]


def _loop_check():
    x = 0
    for _ in range(5):
        x += 3
    assert x == 15
    x = 10
    for _ in range(4):
        x -= 2
    assert x == 2
    x = 1
    for _ in range(3):
        x += x
    assert x == 8


_loop_check()
assert len({v for _t, v in LOOP}) == len(LOOP)

QS = {
    "5.2.01": [
        M(0, "Scratch muhiti qismini vazifasi bilan moslashtiring.", [
            ("sahna", "spraytlar harakatlanadigan maydon (480 × 360)"), ("sprayt", "skript bilan boshqariladigan obyekt"),
            ("bloklar palitrasi", "buyruq bloklari turkumlarga ajratilgan joy"), ("skriptlar maydoni", "bloklar yig‘ilib dastur tuziladigan joy"),
            ("kostyum", "spraytning tashqi ko‘rinishlaridan biri")],
            ["Scratch oynasining qismlarini eslang.", "Sahna — natija ko‘rinadigan joy, skriptlar maydoni — dastur yoziladigan joy."], difficulty="easy"),
        KX(0, "Scratch sahnasi haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("markazi x = 0, y = 0", True), ("x −240 dan 240 gacha", True), ("y −180 dan 180 gacha", True),
            ("markazi chap yuqori burchakda", False), ("y −240 dan 240 gacha", False)],
           ["Sahna 480 × 360, markazi (0, 0).", "x: ±240, y: ±180."]),
    ],
    "5.2.02": [
        M(0, "Sprayt boshida x = 0, y = 0, yo‘nalish 90° (o‘ngga). Skriptni sprayt to‘xtagan nuqta bilan moslashtiring.",
          [(stxt(s), f"x = {p[0]}, y = {p[1]}") for s, p in zip(SCR, POS)],
          ["90° — o‘ngga, 180° — pastga, 0° — yuqoriga, −90° — chapga.", "Har qadamdan keyin yo‘nalish va koordinatani yangilang."]),
        K(0, "Qaysi bloklar «Ko‘rinish» (Looks) turkumiga kiradi? Barcha to‘g‘ri javoblarni belgilang.",
          ["[salom] de", "keyingi kostyum", "o‘lchamni [10] ga o‘zgartir", "[10] qadam yur", "[x] ni [1] ga o‘zgartir"], [0, 1, 2],
          ["Ko‘rinish bloklari spraytning tashqi ko‘rinishini o‘zgartiradi.", "Qadam yur — Harakat, o‘zgaruvchi — O‘zgaruvchilar turkumi."]),
    ],
    "5.2.03": [
        M(0, "Blokni u tegishli turkum bilan moslashtiring.", [
            ("yashil bayroq bosilganda", "Hodisalar"), ("doimo", "Boshqaruv"), ("[sichqoncha ko‘rsatkichi] ga tegdimi?", "Sezish"),
            ("[10] qadam yur", "Harakat"), ("[salom] de", "Ko‘rinish")],
            ["Har blok rangini va vazifasini eslang.", "Hodisa — skriptni ishga tushiradi; doimo va kut — boshqaruv."]),
        K(0, "Skript qaysi hodisa bloklari bilan boshlanishi mumkin? Barcha to‘g‘ri javoblarni belgilang.",
          ["yashil bayroq bosilganda", "[probel] tugmasi bosilganda", "shu sprayt bosilganda", "doimo", "agar … bo‘lsa"], [0, 1, 2],
          ["Hodisa bloklari tepasi yumaloq «shlyapa» shaklida.", "doimo va agar — boshqaruv bloklari, skript boshi emas."]),
    ],
    "5.2.04": [
        M(0, "Skriptni bajarilgandan keyingi x qiymati bilan moslashtiring.", [(t, str(v)) for t, v in LOOP],
          ["«tenglashtir» — qiymat beradi, «o‘zgartir» — qo‘shadi.", "Takrorlashda qo‘shish har aylanishda bajariladi."]),
        KX(0, "«[x] ni [5] ga o‘zgartir» bloki haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("x ga 5 qo‘shadi", True), ("x = 2 bo‘lsa, natija 7", True), ("[x] ni [-5] ga o‘zgartir — 5 ni ayiradi", True),
            ("x ni 5 ga tenglashtiradi", False), ("x ni 5 ga ko‘paytiradi", False)],
           ["«o‘zgartir» — qo‘shish amali.", "Manfiy son berilsa — ayirish."]),
    ],
    "5.2.05": [
        M(0, "Qalam bilan chizuvchi skriptni chiziladigan shakl bilan moslashtiring (qalam tushirilgan).", [
            ("[4] marta takrorla [[60] qadam yur, o‘ngga [90]° buril]", "kvadrat"),
            ("[3] marta takrorla [[60] qadam yur, o‘ngga [120]° buril]", "muntazam uchburchak"),
            ("[6] marta takrorla [[40] qadam yur, o‘ngga [60]° buril]", "muntazam oltiburchak"),
            ("[2] marta takrorla [[80] qadam yur, o‘ngga [90]° buril, [40] qadam yur, o‘ngga [90]° buril]", "to‘g‘ri to‘rtburchak")],
            ["Burilish burchagi 360 / tomonlar soni.", "Ikki xil tomon navbatlashsa — to‘g‘ri to‘rtburchak."]),
        K(0, "Qaysi bloklar «Qalam» kengaytmasiga tegishli? Barcha to‘g‘ri javoblarni belgilang.",
          ["qalamni tushir", "qalamni ko‘tar", "hammasini o‘chir", "[10] qadam yur", "keyingi kostyum"], [0, 1, 2],
          ["Qalam bloklari chizish bilan bog‘liq.", "Qadam yur — Harakat, kostyum — Ko‘rinish."]),
    ],
    "5.2.06": [
        M(0, "Atamani ta’rifi bilan moslashtiring.", [
            ("o‘z bloki (My Block)", "foydalanuvchi yaratgan yangi buyruq"), ("parametr", "o‘z blokiga beriladigan qiymat (masalan, tomon uzunligi)"),
            ("aniqlash (define) bloki", "o‘z bloki bajaradigan buyruqlar yoziladigan joy"),
            ("chaqirish", "o‘z blokini skriptda ishlatish")],
            ["O‘z bloki — protseduraga o‘xshaydi.", "Parametr — blokni har xil qiymat bilan ishlatish imkoni."]),
        K(0, "O‘z bloklaridan foydalanishning foydasi nimada? Barcha to‘g‘ri javoblarni belgilang.",
          ["bir xil kod qayta yozilmaydi", "parametr bilan har xil o‘lchamda ishlatish mumkin", "skript qisqa va tushunarli bo‘ladi",
           "dastur har doim tezroq ishlaydi", "o‘zgaruvchilar kerak bo‘lmay qoladi"], [0, 1, 2],
          ["O‘z bloki — kodni qayta ishlatish vositasi.", "Tezlik va o‘zgaruvchilarga bog‘liq emas."]),
    ],
    "5.2.07": [
        M(0, "Ichma-ich takrorlashni chiziladigan naqsh bilan moslashtiring.", [
            ("[8] marta takrorla [[4] marta takrorla [[50] qadam yur, chapga [90] buril], o‘ngga [45] buril]", "8 ta kvadratdan gul"),
            ("[6] marta takrorla [[3] marta takrorla [[50] qadam yur, o‘ngga [120] buril], o‘ngga [60] buril]", "6 ta uchburchakdan naqsh"),
            ("[12] marta takrorla [[4] marta takrorla [[30] qadam yur, o‘ngga [90] buril], o‘ngga [30] buril]", "12 ta kvadratdan gul"),
            ("[3] marta takrorla [[4] marta takrorla [[40] qadam yur, o‘ngga [90] buril], [40] qadam yur]", "qatorda 3 ta kvadrat")],
            ["Ichki takrorlash — bitta shakl, tashqi — shakllar soni.", "Tashqi burilish 360 / n — aylana bo‘ylab naqsh."]),
        KX(0, "[8] marta takrorla [[4] marta takrorla [[50] qadam yur, chapga [90] buril], o‘ngga [45] buril] haqida qaysi tasdiqlar "
              "to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("«50 qadam yur» 32 marta bajariladi", 8 * 4 == 32), ("8 ta kvadrat chiziladi", True), ("kvadrat tomoni 50", True),
            ("«50 qadam yur» 12 marta bajariladi", False), ("kvadrat tomoni 45", False)],
           ["Ichki 4 marta, tashqi 8 marta — 32.", "45 — burilish burchagi, tomon emas."]),
    ],
    "5.2.08": [
        M(0, "Blokni vazifasi bilan moslashtiring.", [
            ("[xabar1] ni yubor", "barcha spraytlarga xabar jo‘natadi"), ("[xabar1] ni olganda", "xabar kelganda skriptni boshlaydi"),
            ("[o‘zim] nusxasini yarat", "spraytning klonini yaratadi"), ("klon sifatida boshlanganda", "har yangi klon uchun skript"),
            ("bu klonni o‘chir", "klonni yo‘q qiladi")],
            ["Xabarlar — spraytlar o‘rtasida aloqa, klonlar — nusxalar.", "Har blok nomi vazifasini aytadi."]),
        K(0, "Klonlar haqida qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
          ["klon asl spraytning nusxasi", "klon «klon sifatida boshlanganda» bloki bilan ishga tushadi", "klonni o‘chirish mumkin",
           "klon yangi sprayt sifatida ro‘yxatda paydo bo‘ladi", "klon yashil bayroq bosilganda avtomatik yaratiladi"], [0, 1, 2],
          ["Klon dastur ishlayotganda vaqtincha yaratiladi.", "U spraytlar ro‘yxatida ko‘rinmaydi va o‘zi yaratilmaydi."]),
    ],
}

if __name__ == "__main__":
    add("5.2", QS)

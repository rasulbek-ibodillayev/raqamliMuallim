"""Kurs 2-darsi: uzatish tezligi, «yuklab olib uzatish», o'yin nazariyasi (ЕГЭ 19), kompyuter savodxonligi.
Jadval/rasmga tayanadigan savollar (yo'llar jadvali, labirint) olinmagan."""
import re

from ys_yordam import K, manba, split

SRC = manba()
SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def key_of(i, value):
    """Hisoblangan javob manbadagi variantlardan qaysi biri (topilmasa — xato)."""
    _stem, opts = split(SRC[i]["matn"])
    norm = [o.replace(",", ".").split()[0] for o in opts]
    assert str(value) in norm, (i, value, opts)
    return norm.index(str(value)), opts


# --- Ta'riflar ---
K(785, "1.1.02", 0, "easy", "Ma’lumotlar asosida qabul qilingan qaror — xulosa.", tur=1)
K(788, "4.2.2.01", 2, "easy", "Blok-sxema — strelkalar bilan tutashgan bloklar (maydonchalar) ketma-ketligi.")
K(791, "5.2.01", 0, "easy", "Scratch da boshqariladigan va kod yoziladigan obyekt — sprayt.")
K(792, "5.2.02", 1, "easy", "Burish (turn) va harakat bloklari — Motion (Harakat) bo‘limida.")
K(793, "5.1.06", 1, "easy", "Debugging (otladka) — dasturdagi xatolarni topib tuzatish.")
K(794, "9.2.1.03", 2, "easy", "Veb-sahifalarni ochib ko‘rsatuvchi dastur — brauzer.")
K(795, "9.2.1.01", 3, "easy", "WWW — internet orqali ochiladigan veb-sahifalar to‘plami.")
K(796, "9.2.1.02", 0, "easy", "URL (Uniform Resource Locator) — veb-manzil.")
K(797, "9.2.1.03", 1, "easy", "Sahifani qayta yuklash — Reload (F5).")
K(798, "9.2.1.03", 3, "medium", "Chrome, Safari, Edge, Firefox — brauzerlar; Google, Bing, DuckDuckGo, Yahoo, Kiddle — qidiruv tizimlari.")
K(799, "9.2.2.04", 2, "easy", "Foydalanilgan manbalar ro‘yxati — bibliografiya.")
K(800, "9.2.2.04", 2, "medium", "Veb-manba ko‘rsatilganda: sayt manzili, muallif, murojaat sanasi.")
K(801, "9.2.1.01", 0, "easy", "Compose — yangi xat yozish.")
K(802, "9.2.1.01", 2, "easy", "Yuborilmagan (tugallanmagan) xat Drafts (Qoralamalar) papkasida saqlanadi.")
K(803, "9.2.1.01", 3, "easy", "Xatga javob — Reply.")
K(804, "9.2.1.01", 3, "easy", "Forward — kelgan xatni boshqa odam(lar)ga jo‘natish.")

# --- Uzatish (ЕГЭ 7) ---
K(805, "1.2.2.09", 0, "medium", "2 MB = 2048 KB; 1,2 min = 72 s; 2048 : 72 ≈ 28,4 KB/s.")
K(806, "1.2.2.09", 3, "medium", "30 KB = 30 · 1024 · 8 = 245 760 bit; 2 min = 120 s; 245 760 : 120 = 2048 bit/s.")
K(807, "1.2.2.09", 2, "easy", "3 MB = 3072 KB; 3072 : 2,56 = 1200 s.")
K(808, "1.2.2.09", 2, "easy", "1 024 000 · 5 = 5 120 000 bit = 640 000 bayt = 625 KB.")
K(809, "1.2.2.09", 1, "medium", "256 000 · 120 = 30 720 000 bit = 3 840 000 bayt = 3750 KB.")
K(810, "1.2.2.09", 0, "easy", "625 · 1024 · 8 = 5 120 000 bit; : 128 000 = 40 s.")
K(811, "1.2.2.09", 1, "easy", "2,5 KB = 2,5 · 1024 · 8 = 20 480 bit; 20 480 : 2560 = 8 min.")
K(812, "1.2.2.09", 0, "medium", "10 min = 600 s; 32 · 600 = 19 200 Kbit = 2400 KB.",
  text="Modem bilan internetga uzluksiz ulanish 10 daqiqadan oshmaydi. Modem o‘rtacha 32 Kbit/s tezlikda uzatsa, bir ulanishda "
       "uzatish mumkin bo‘lgan fayl hajmi ko‘pi bilan necha KB?", opts=["2400", "3200", "1500", "750"])
K(820, "1.2.2.09", 0, "medium", "3750 KB = 30 720 000 bit; 2 min = 120 s; 30 720 000 : 120 = 256 000 bit/s.")
K(821, "1.2.2.09", 1, "medium", "30 · 1024 · 8 = 245 760 bit; : 120 s = 2048 bit/s.")
K(822, "1.2.2.09", 3, "hard", "6 · 3600 · 512 + 4 · 3600 · 256 = 14 745 600 Kbit = 1 843 200 KB = 1800 MB.")

# --- Yuklab olib qayta uzatish (ЕГЭ 7, PDF da darajalar yo'qolgan: «218» = 2^18). Javob kodda, variantlardan tanlanadi. ---
for i in range(813, 820):
    t = SRC[i]["matn"]
    v1, v2 = (int(x) for x in re.findall(r"2(1\d|2\d) bit/s", t)[:2])
    mb = int(re.search(r"(\d+) MB ma", t).group(1))
    kb = int(re.search(r"dastlabki (\d+) KB", t).group(1))
    who = re.findall(r"^(\w+’?\w*) 2", t)[0] if re.match(r"^\w+", t) else "Birinchi"
    t1 = kb * 8 * 1024 // 2 ** v1
    t2 = mb * 2 ** 23 // 2 ** v2
    k, _o = key_of(i, t1 + t2)
    names = re.findall(r"(Tolib|Mansur|O’ktam|Alisher)", t)
    a, b = names[0].replace("’", "‘"), names[1].replace("’", "‘")
    K(i, "1.2.2.09", k, "hard",
      f"{a} birinchi {kb} KB ni {kb}·2¹³ : 2{str(v1).translate(SUP)} = {t1} s da oladi; so‘ng past kanal ({b}gacha) to‘xtovsiz ishlaydi: "
      f"{mb} MB = {mb}·2²³ bit, {mb}·2²³ : 2{str(v2).translate(SUP)} = {t2} s. Jami {t1} + {t2} = {t1 + t2} s.",
      text=f"{a} internetdan 2{str(v1).translate(SUP)} bit/s tezlikda yuklab oladi, {b} esa undan faqat 2{str(v2).translate(SUP)} "
           f"bit/s tezlikdagi kanal orqali qabul qila oladi. {a} {mb} MB ma’lumotni yuklab, {b}ga uzatishi kerak; dastlabki {kb} KB "
           f"yuklangach uzatishni boshlashi mumkin. Yuklash boshlangandan {b} hammasini olgunicha eng kamida necha sekund o‘tadi?")


# --- O'yin nazariyasi (ЕГЭ 19): Ali yutqazuvchi yurishidan keyin Vali birinchi yurishida yutadigan eng kichik S ---
def game(add, mul, target):
    moves = lambda s: [s + a for a in add] + [s * mul]
    for s in range(1, target):
        if any(x < target and any(y >= target for y in moves(x)) for x in moves(s)):
            return s


for i in range(823, 833):
    t = SRC[i]["matn"]
    a1, a2, m = (int(x) for x in re.search(r"(\d) ta yoki (\d) ta tanga qo.shishi yoki .*?(\d) baravarga", t).groups())
    target = int(re.search(r"kamida (\d+) bo.lganda", t).group(1))
    s = game((a1, a2), m, target)
    k, _o = key_of(i, s)
    K(i, "4.1.2.06", k, "hard",
      f"Ali shunday yurish qilsinki (masalan, ×{m}), Vali bir yurishda {target} ga yetsin. S = {s} da bunday yurish bor, kichikroqda yo‘q.",
      text=f"Ali va Vali navbatma-navbat (Ali birinchi) sandiqchaga {a1} yoki {a2} ta tanga qo‘shadi yoki tangalar sonini {m} "
           f"barobar oshiradi. Tangalar soni {target} yoki undan ko‘p bo‘lganda o‘yin tugaydi, oxirgi yurish qilgan yutadi. Dastlab "
           f"S ta tanga (1 ≤ S ≤ {target - 1}). Ali birinchi yurishida xato qildi va Vali birinchi yurishidayoq yutdi. Shunday holat "
           "bo‘lishi mumkin bo‘lgan eng kichik S ni toping.")

"""Kurs 20–21-darslari: IP-manzil (ikkilik ↔ o'nlik, prefiks, maska bo'yicha masalalar — hamma mumkin bo'lgan prefikslarni
sanab), tizimli dasturlar va operatsion tizimlar. Jadvaldan harf tanlanadigan, ikki ustunli aralashgan va rasmli savollar olinmagan."""
import ipaddress
import re

from ys_yordam import K, manba, split

SRC = manba()


def ip(s):
    return int(ipaddress.IPv4Address(s))


def prefixes(host, net):
    return [p for p in range(33) if ip(host) & (0xFFFFFFFF << (32 - p) & 0xFFFFFFFF) == ip(net)]


def pick(i, value):
    o = [x.replace(" ", "") for x in split(SRC[i]["matn"])[1]]
    assert str(value) in o, (i, value, o)
    return o.index(str(value))


# --- Ikkilik ↔ o'nlik IP (variantlar harfsiz edi — qayta tuzildi) ---
for i, bits in {859: "11011001010111101010111001101011", 867: "11001001000010101101100001101101"}.items():
    dec = str(ipaddress.IPv4Address(int(bits, 2)))
    b = [int(bits[k:k + 8], 2) for k in range(0, 32, 8)]
    opts = [dec, ".".join(map(str, b[::-1])), ".".join(map(str, [b[0], b[1] + 1, b[2], b[3]])), ".".join(map(str, [b[1], b[0], b[2], b[3]]))]
    K(i, "9.1.2.02", 0, "medium", f"8 bitdan ajratib har birini o‘nlikka o‘tkazamiz: {' '.join(bits[k:k + 8] for k in range(0, 32, 8))} → {dec}.",
      text=f"Ikkilik ko‘rinishdagi IP-manzilni o‘nlik ko‘rinishda yozing: {bits}", opts=opts)
dec68 = "195.168.201.112"
bin68 = "".join(f"{int(x):08b}" for x in dec68.split("."))
K(868, "9.1.2.02", 0, "medium", f"Har baytni 8 bitli ikkilikka: {' '.join(f'{int(x):08b}' for x in dec68.split('.'))}.",
  text=f"{dec68} IP-manzilining ikkilik ko‘rinishi qaysi?",
  opts=[bin68, bin68[:8] + bin68[16:24] + bin68[8:16] + bin68[24:], "".join(f"{int(x):08b}" for x in "195.168.201.113".split(".")),
        "".join(f"{int(x):08b}" for x in "196.168.201.112".split("."))])
K(863, "9.1.2.03", 2, "easy", "/24 — 24 ta bir: 255.255.255.0.", opts=["255.255.255.24", "255.255.255.224", "255.255.255.0", "255.255.255.32"],
  text="IP-manzil 192.168.214.64/24. Tarmoq maskasini toping.")
K(864, "9.1.2.03", 0, "medium", "/19 — 8 + 8 + 3 bir: 255.255.224.0 (11100000 = 224).",
  opts=["255.255.224.0", "255.255.255.0", "255.255.255.19", "255.255.224.128"], text="IP-manzil 192.168.48.95/19. Tarmoq maskasini toping.")
K(865, "12.0.04", 3, "easy", "Minglab plagin va shablonli, eng oson platforma — WordPress.", opts=["Magento", "Joomla", "Drupal", "WordPress"],
  text="Plagin va tayyor shablonlar bilan saytni oson sozlash mumkin bo‘lgan eng ommabop platforma qaysi?")
K(870, "9.1.1.01", 0, "easy", "O‘zaro ma’lumot almashadigan qurilmalar guruhi — tarmoq.", opts=["tarmoq", "tizim", "SCORM", "hosting"],
  text="… — o‘zaro ma’lumot almasha oladigan kompyuter yoki qurilmalar guruhi. Nuqtalar o‘rnini to‘ldiring.")

# --- Maska masalalari: shartga mos hamma prefiks uzunliklari ---
for i in range(881, 891):
    t = SRC[i]["matn"]
    host, net = re.findall(r"\d+\.\d+\.\d+\.\d+", t)[:2]
    ps = prefixes(host, net)
    if "birlarning mumkin bo’lgan eng katta" in t or "birlar soni qancha" in t:
        v, what = max(ps), "eng ko‘p birlar"
    elif "eng kam birlar" in t:
        v, what = min(ps), "eng kam birlar"
    elif "eng ko’p nollar" in t:
        v, what = 32 - min(ps), "eng ko‘p nollar"
    elif "eng kam nollar" in t:
        v, what = 32 - max(ps), "eng kam nollar"
    elif "necha xil" in t:
        v, what = len(ps), "maskalar soni"
    elif "oxirgi baytining" in t:
        v, what = max(p - 24 for p in ps), "oxirgi baytdagi eng ko‘p birlar"
    elif "uchinchi bayt" in t:
        thirds = sorted({(0xFFFFFFFF << (32 - p) & 0xFFFFFFFF) >> 8 & 255 for p in ps})
        v, what = (max(thirds), "uchinchi baytning eng katta qiymati") if "eng katta" in t else (thirds[0], "uchinchi bayt")
        if "eng katta" not in t:
            assert len(thirds) == 1, (i, thirds)
    else:
        raise AssertionError(i)
    opts = re.findall(r"[a-d]\)\s*(\d+)", t)                # manbada «a)19» kabi bo'shliqsiz variantlar ham bor
    assert str(v) in opts, (i, v, opts)
    K(i, "9.1.2.03", opts.index(str(v)), "hard",
      f"Maska — chapdan p ta bir. {host} AND maska = {net} bo‘ladigan p lar: {ps[0]}…{ps[-1]} ({len(ps)} ta). {what.capitalize()}: {v}.",
      opts=opts)

# --- Tizimli dasturlar, OT (variantlar harfsiz — qo'lda) ---
K(907, "2.1.03", 1, "easy", "Ona platadagi soketga protsessor (CPU) o‘rnatiladi.", opts=["RAM", "CPU", "ROM", "USB"],
  text="Ona platadagi soketga qotiriladigan qurilma qaysi?")
K(908, "2.2.1.02", 3, "medium", "DOS buyruqlari: COPY — nusxa, RENAME (REN) — qayta nomlash.",
  opts=["COPY va CUT", "COPY va PASTE", "COPY va FORMAT", "COPY va RENAME"], text="Matnli (buyruq satri) OT da faylni nusxalash va qayta nomlash buyruqlari qaysi?")
K(909, "5.1.02", 0, "medium", "Kompilyator yaratgan obyekt fayllarni bitta bajariluvchi faylga birlashtiruvchi — linker (bog‘lovchi).",
  opts=["linker-dastur", "kompilyator", "utilita", "drayver"], text="Kompilyator yaratgan fayllarni bitta bajariluvchi faylga birlashtiruvchi dastur qaysi?")
K(910, "5.1.02", 3, "easy", "Dastur kodini mashina tiliga o‘giruvchi — kompilyator.", opts=["linker-dastur", "BIOS", "MSDOS.SYS", "kompilyator"],
  text="Berilgan kodni kompyuter tushunadigan (mashina) tiliga o‘giruvchi dastur qaysi?")
K(915, "2.2.1.06", 1, "easy", "Ochiq kodli OT — Linux.", opts=["UNIX", "Linux", "MS DOS", "Windows"], text="Qaysi operatsion tizim ochiq kodli?")
K(916, "2.1.04", 0, "medium", "Ikkilamchi (tashqi) xotira — energiyaga bog‘liq emas, ma’lumot o‘chmaydi.",
  opts=["ikkilamchi xotira qurilmasi", "vaqtinchalik xotira qurilmasi", "tezkor xotira qurilmasi", "umumiy xotira qurilmasi"],
  text="Ba’zan tashqi xotira deb ataladigan, energiyaga bog‘liq bo‘lmagan xotira qanday ataladi?")

"""Kurs 19-darsi: multimedia, tarmoq qurilmalari, elektron tijorat va IP-manzillash (hamma IP hisoblari ipaddress bilan,
manba variantlari bilan tekshiriladi). Matni kesilgan, rasmli va o'quv rejasidan tashqari (data mining, 3D chop) savollar olinmagan."""
import ipaddress
import re

from ys_yordam import K, manba, split

SRC = manba()
MASKS = [0, 128, 192, 224, 240, 248, 252, 254, 255]


def pick(i, value, opts=None):
    o = opts if opts is not None else split(SRC[i]["matn"])[1]
    norm = [x.replace(" ", "") for x in o]
    assert str(value) in norm, (i, value, o)
    return norm.index(str(value))


def ips(t):
    return re.findall(r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", t)


# --- Multimedia va tushunchalar ---
K(700, "8.1.01", 1, "easy", "Rastr tasvirning eng kichik kvadrat elementi — piksel.")
K(701, "8.1.06", 0, "easy", "Klip yoki tasvir avval dasturga import qilinadi.")
K(702, "8.1.06", 1, "easy", "Fayldagi alohida audio bo‘lim — trek (yo‘lak).")
K(703, "8.1.06", 3, "easy", "Movie Maker grafika, matn, videoni ko‘rsatadi; jadval — yo‘q.")
K(704, "8.1.06", 2, "easy", "Filmga rasm qo‘shish — Import pictures.")
K(705, "8.1.06", 1, "easy", "Audacity — tovush muharriri: .mp3, .wav kabi audio fayllar.")
K(710, "8.1.06", 3, "medium", "Rangga bog‘liq, klipga qo‘llanadigan effekt — filtr.")
K(711, "8.1.04", 1, "easy", "Full HD — 1920 × 1080.")
K(717, "11.2.03", 2, "easy", "Savdoni internet orqali tashkil etish — elektron tijorat (e-commerce).")
K(723, "9.1.1.05", 2, "easy", "Ethernet — simli standart; Wi-Fi, Bluetooth, WiMAX — simsiz.")
K(725, "9.1.1.06", 0, "medium", "IP — paketlarga manzil berib, ularni manzilga yo‘naltiradi (marshrutlash).")
K(726, "9.1.1.04", 3, "medium", "Ma’lumotni eng samarali yo‘l bilan manzilga yuboruvchi qurilma — router.")
K(728, "9.1.1.05", 2, "medium", "Wi-Fi 2,4 GHz va 5 GHz chastotalarida ishlaydi.")
K(729, "9.1.1.04", 0, "medium", "Hub hamma portga tarqatadi, lekin xabarni faqat b qabul qiladi (rost); switch faqat b ning portiga yuboradi (rost).",
  text="Mulohazalar qiymatini toping: 1) kompyuterlar hub orqali ulangan: a kompyuter b ga xabar yuborsa, hub uni hammaga tarqatadi, lekin "
       "faqat b o‘qiydi; 2) kompyuterlar switch orqali ulangan: switch xabarni faqat b ulangan portga yuboradi.",
  opts=["1 – rost, 2 – rost", "1 – rost, 2 – yolg‘on", "1 – yolg‘on, 2 – rost", "1 – yolg‘on, 2 – yolg‘on"])
K(732, "12.0.01", 1, "easy", "Facebook, Tumblr — ijtimoiy tarmoqlar; Coursera, Udemy — kurslar; Netflix, Zoom, OneDrive — boshqa xizmatlar.")
K(734, "11.2.03", 0, "easy", "Bitcoin — raqamli (kripto) valyuta; PayPal, Click — to‘lov tizimlari.")
K(744, "11.2.03", 2, "easy", "Bank xizmatlarining internetdagi versiyasi — internet-banking (e-banking).")
K(748, "9.2.1.01", 2, "medium", "So‘rovlarni qabul qilib javob qaytaruvchi dastur — veb-server.")
K(749, "12.0.04", 3, "easy", "WordPress.com — bepul xosting va CMS platformasi.")
K(758, "11.1.02", 2, "easy", "Tarmoqlararo ekran — brandmauer (firewall).")
mins = round((60 * 8 / 8 + 360 / 2 + 180 * 8 / 24) / 60)
K(727, "1.2.2.09", pick(727, mins, [o.split()[0] for o in split(SRC[727]["matn"])[1]]), "hard",
  "60 MB (480 Mbit) : 8 = 60 s; 360 MB : 2 MB/s = 180 s; 180 MB (1440 Mbit) : 24 = 60 s; jami 300 s = 5 daqiqa.")

# --- IP: xostlar soni ---
for i in (745, 752, 755, 768, 769, 770):
    mask = ips(SRC[i]["matn"])[0]
    n = ipaddress.IPv4Network(f"0.0.0.0/{mask}").num_addresses - 2
    K(i, "9.1.2.05", pick(i, n), "medium", f"Maska {mask} → xost qismi {32 - ipaddress.IPv4Network(f'0.0.0.0/{mask}').prefixlen} bit: "
                                           f"2^{32 - ipaddress.IPv4Network(f'0.0.0.0/{mask}').prefixlen} − 2 = {n} (tarmoq va broadcast manzillari chiqariladi).")
# --- Tarmoq manzili ---
for i in (746, 747, 756, 757):
    ip, mask = ips(SRC[i]["matn"])[:2]
    net = ipaddress.IPv4Network(f"{ip}/{mask}", strict=False).network_address
    opts = list(dict.fromkeys(x.replace(" ", "") for x in split(SRC[i]["matn"])[1]))
    K(i, "9.1.2.04", pick(i, net, opts), "medium", f"IP va maska bayt-bayt AND: {ip} & {mask} = {net}.", opts=opts)
# --- Prefiksdan maska ---
for i in (753, 763):
    pre = int(re.search(r"/(\d+)", SRC[i]["matn"]).group(1))
    m = ipaddress.IPv4Network(f"0.0.0.0/{pre}").netmask
    K(i, "9.1.2.03", pick(i, m), "medium", f"/{pre} — chapdan {pre} ta bir: {m}.")
# --- Maskaning mumkin bo'lgan bayti ---
for i in (751, 754, 761, 764, 771, 772, 773, 774):
    t = SRC[i]["matn"]
    host, net = ips(t)[:2]
    k = 3 if "oxirgi" in t else 2
    h, n = int(host.split(".")[k]), int(net.split(".")[k])
    ok = [m for m in MASKS if h & m == n]
    if not ok:                                    # manbada xato: hech bir maska bu tarmoq manzilini bermaydi
        print('  IP: yechim yo‘q, olinmadi:', i, host, net)
        continue
    val = max(ok) if "katta" in t else min(ok)
    K(i, "9.1.2.03", pick(i, val), "hard",
      f"{'Oxirgi' if k == 3 else 'Uchinchi'} bayt: {h} = {h:08b}, tarmoqda {n} = {n:08b}. Maska bayti chapdan uzluksiz birlardan iborat va "
      f"{h} AND m = {n} bo‘lishi kerak: mos qiymatlar {ok}; {'eng kattasi' if 'katta' in t else 'eng kichigi'} {val}.")
# --- Kompyuter tartib raqami ---
for i in (765, 766, 767):
    ip, mask = ips(SRC[i]["matn"])[:2]
    num = int(ipaddress.IPv4Address(ip)) & ~int(ipaddress.IPv4Address(mask)) & 0xFFFFFFFF
    K(i, "9.1.2.04", pick(i, num), "hard", f"Tugun raqami — maskaning nol bitlariga mos qism: {ip} AND NOT {mask} = {num}.")

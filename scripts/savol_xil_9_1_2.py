"""9.1.2 IP-manzillar — moslashtirish va ko'p javobli savollar (ipaddress moduli bilan hisoblanadi)."""
import ipaddress as ip
from itertools import permutations

from savol_xil_yordam import K, KX, M, add


def b8(n):
    return format(n, "08b")


def net(addr, prefix):
    return ip.ip_network(f"{addr}/{prefix}", strict=False)


BIN = ["192.168.1.100", "10.0.0.1", "172.16.5.4", "8.8.8.8"]
MASK = [26, 24, 20, 28, 30]
NETS = [("177.68.32.5", 23), ("192.168.7.222", 26), ("10.20.130.7", 17), ("172.16.45.200", 28)]
SIZES = [27, 24, 30, 22, 29]

PIECES = {"A": "2.16", "B": ".64", "C": "8.32", "D": "16"}


def valid(s):
    try:
        ip.IPv4Address(s)
        return True
    except ValueError:
        return False


ORDERS = ["".join(p) for p in permutations("ABCD")]
GOOD = [o for o in ORDERS if valid("".join(PIECES[c] for c in o))]

QS = {
    "9.1.2.01": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("IP-manzil", "qurilmaning tarmoqdagi takrorlanmas raqamli manzili"), ("oktet", "IPv4 manzilning 8 bitli bo‘lagi (0–255)"),
            ("tarmoq maskasi", "manzilning tarmoq va tugun qismini ajratadi"), ("MAC-manzil", "tarmoq kartasining jismoniy manzili")],
            ["IPv4 — 4 ta oktet, har biri 0–255.", "MAC — qurilmaga zavodda beriladi."]),
        KX(0, "Qaysilari to‘g‘ri IPv4 manzillar? Barcha to‘g‘ri javoblarni belgilang.",
           [(a, valid(a)) for a in ("192.168.0.1", "10.255.0.254", "8.8.4.4", "256.1.1.1", "192.168.1")],
           ["4 ta oktet, har biri 0 dan 255 gacha.", "256 — oraliqdan tashqarida, uchta oktet — yetarli emas."]),
    ],
    "9.1.2.02": [
        M(0, "IP-manzilni ikkilik ko‘rinishi bilan moslashtiring.",
          [(a, ".".join(b8(int(x)) for x in a.split("."))) for a in BIN],
          ["Har oktetni alohida 8 bitli ikkilik songa o‘tkazing.", "192 = 11000000, 168 = 10101000."]),
        KX(0, "Qaysi oktetlar ikkilikda to‘g‘ri yozilgan? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{n} = {s}", b8(n) == s) for n, s in ((192, "11000000"), (255, "11111111"), (100, "01100100"), (168, "10101001"), (64, "00100000"))],
           ["Oktetni 128, 64, 32, 16, 8, 4, 2, 1 xona qiymatlariga ajrating.", "168 = 10101000, 64 = 01000000."]),
    ],
    "9.1.2.03": [
        M(0, "Prefiks uzunligini (/n) tarmoq maskasi bilan moslashtiring.",
          [(f"/{p}", str(net("0.0.0.0", p).netmask)) for p in MASK],
          ["/n — maskada n ta birlik, qolgani nol.", "/26: 24 + 2 bit → oxirgi oktet 11000000 = 192."]),
        KX(0, "Qaysilari to‘g‘ri tarmoq maskalari (birliklar ketma-ket, keyin nollar)? Barcha to‘g‘ri javoblarni belgilang.",
           [(m, m in {str(net("0.0.0.0", p).netmask) for p in range(33)}) for m in
            ("255.255.255.0", "255.255.240.0", "255.255.255.252", "255.255.255.100", "255.0.255.0")],
           ["Maskada birliklar faqat chapda, ketma-ket turadi.", "100 = 01100100 — birliklar uzilgan."]),
    ],
    "9.1.2.04": [
        M(0, "IP-manzil va prefiksni tarmoq manzili bilan moslashtiring.",
          [(f"{a}/{p}", str(net(a, p).network_address)) for a, p in NETS],
          ["Tarmoq manzili = IP AND maska (bitma-bit).", "To‘liq 255 oktetlar o‘zgarmaydi, 0 lar nolga aylanadi."]),
        KX(0, "IP-manzil 192.168.7.222/26. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"tarmoq manzili {net('192.168.7.222', 26).network_address}", True), (f"maska {net('192.168.7.222', 26).netmask}", True),
            (f"keng tarqatish manzili {net('192.168.7.222', 26).broadcast_address}", True), ("tarmoq manzili 192.168.7.0", False),
            ("tugun raqami 222", False)],
           ["222 = 11011110; maska 192 = 11000000; AND → 11000000 = 192.", f"Tugun raqami 222 − 192 = {222 - 192}."]),
    ],
    "9.1.2.05": [
        M(0, "Prefiks uzunligini tarmoqdagi jami manzillar soni bilan moslashtiring.",
          [(f"/{p}", str(net("10.0.0.0", p).num_addresses)) for p in SIZES],
          ["Manzillar soni = 2^(32 − n).", "/27 → 2⁵ = 32."]),
        KX(0, "Tarmoq 192.168.10.0/27. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"jami {net('192.168.10.0', 27).num_addresses} ta manzil", True), (f"qurilmalar uchun {net('192.168.10.0', 27).num_addresses - 2} ta manzil", True),
            ("192.168.10.31 — keng tarqatish manzili", str(net("192.168.10.0", 27).broadcast_address) == "192.168.10.31"),
            ("192.168.10.40 shu tarmoqqa tegishli", ip.ip_address("192.168.10.40") in net("192.168.10.0", 27)), ("jami 64 ta manzil", False)],
           ["2^(32 − 27) = 32 ta manzil; tarmoq va broadcast manzillari qurilmaga berilmaydi.", "Oraliq: .0 – .31."]),
    ],
    "9.1.2.06": [
        M(0, f"IP-manzil to‘rt bo‘lak qog‘ozga yozilgan: {'; '.join(f'{k}: «{v}»' for k, v in PIECES.items())}. "
             "Tartibni hosil bo‘ladigan satr bilan moslashtiring.",
          [(o, "".join(PIECES[c] for c in o)) for o in (GOOD[0], "ABCD", "BACD", "CADB")],
          ["Bo‘laklarni ketma-ket yopishtiring.", "To‘g‘ri manzilda 4 ta oktet, har biri 0–255."]),
        KX(0, f"Bo‘laklar: {'; '.join(f'{k}: «{v}»' for k, v in PIECES.items())}. Qaysi tasdiqlar to‘g‘ri? "
              "Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{GOOD[0]} tartibi to‘g‘ri", True), (f"hosil bo‘ladigan manzil {''.join(PIECES[c] for c in GOOD[0])}", True),
            ("B bo‘lagi oxirida turadi", GOOD[0][-1] == "B"), ("ABCD tartibi to‘g‘ri", "ABCD" in GOOD), ("A bo‘lagi birinchi turadi", GOOD[0][0] == "A")],
           ["Nuqta bilan boshlangan bo‘lak («.64») birinchi bo‘la olmaydi; yig‘ilgan satrda 4 ta oktet, har biri 0–255 bo‘lishi kerak.",
            "Yagona to‘g‘ri tartib: " + ", ".join(GOOD) + "."]),
    ],
    "9.1.2.07": [
        M(0, "Tushunchani ta’rifi bilan moslashtiring.", [
            ("DNS", "domen nomini IP-manzilga aylantiradi"), ("IPv6", "128 bitli manzil, o‘n oltilik yozuvda"),
            ("xususiy (lokal) IP", "faqat ichki tarmoqda ishlatiladi (masalan, 192.168.x.x)"), ("DHCP", "qurilmalarga IP-manzilni avtomatik beradi")],
            ["IPv4 — 32 bit, IPv6 — 128 bit.", "DNS — nom, DHCP — avtomatik manzil."]),
        KX(0, "Qaysilari xususiy (lokal) IP-manzillar? Barcha to‘g‘ri javoblarni belgilang.",
           [(a, ip.ip_address(a).is_private) for a in ("10.5.1.20", "192.168.0.15", "172.20.3.4", "8.8.4.4", "195.158.1.7")],
           ["Xususiy oraliqlar: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16.", "8.8.4.4 va 195.158.1.7 — ommaviy."]),
    ],
}

if __name__ == "__main__":
    add("9.1.2", QS)

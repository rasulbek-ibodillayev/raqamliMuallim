"""9.1.2 IP-manzil va tarmoq maskasi — dars matni (20.12). Hisoblar ipaddress bilan tekshirilgan."""
from dars_matn_yordam import C, KOD, T, TB, yoz

D01 = [
    T("IP-manzil", """
**IP-manzil** — tarmoqdagi qurilmaning **takrorlanmas** raqamli manzili. IPv4 manzil **32 bit** — 4 ta **oktet** (8 bitdan), nuqta bilan ajratiladi: 192.168.5.14.

Har bir oktet — **0 dan 255 gacha** son (8 bit: 2⁸ = 256 qiymat).
"""),
    TB("To‘g‘ri yoki noto‘g‘ri", ["Manzil", "Holat", "Sabab"], [
        ["10.0.0.1", "to‘g‘ri", "4 oktet, hammasi 0–255"], ["172.16.300.1", "noto‘g‘ri", "300 > 255"],
        ["192.168.1", "noto‘g‘ri", "3 ta oktet"], ["8.8.8.8", "to‘g‘ri", "Google DNS"],
        ["256.1.1.1", "noto‘g‘ri", "256 > 255"], ["1.2.3.4.5", "noto‘g‘ri", "5 ta oktet"],
    ]),
    C("Attestatsiyada diqqat", """
Har bir oktet **≤ 255** va aynan **4 ta** oktet. Oktetda boshlovchi nollar (01) odatda yozilmaydi.
"""),
]

D02 = [
    TB("Oktet og‘irliklari", ["Bit", "1", "2", "3", "4", "5", "6", "7", "8"], [["Og‘irlik", "128", "64", "32", "16", "8", "4", "2", "1"]]),
    T("O‘tkazish usuli", """
**Ikkilikdan o‘nlikka:** 32 bitni 8 tadan 4 bo‘lakka ajrating, har birini og‘irliklar bilan hisoblang.

**Misol.** 10101100 00010000 00000101 11001000:
- 10101100 = 128 + 32 + 8 + 4 = **172**
- 00010000 = **16**
- 00000101 = 4 + 1 = **5**
- 11001000 = 128 + 64 + 8 = **200**
Natija: **172.16.5.200**.

**O‘nlikdan ikkilikka:** sondan eng katta mos og‘irlikni ayirib boring: 200 = 128 + 64 + 8 → 11001000.
"""),
    C("Attestatsiyada diqqat", """
Bo‘laklarni **aniq 8 tadan** ajrating — bitta bit siljisa, hamma oktetlar noto‘g‘ri chiqadi. Variantlarni tekshirishda faqat birinchi va oxirgi oktetni hisoblash ko‘pincha yetadi.
"""),
]

D03 = [
    T("Tarmoq maskasi", """
**Maska** — IP-manzilning qaysi qismi **tarmoq**, qaysi qismi **tugun (kompyuter)** raqami ekanini ko‘rsatadi. Maska ikkilikda: boshida **birlar** (tarmoq qismi), keyin **nollar** (tugun qismi).

**/n** yozuvi (CIDR) — maskadagi birlar soni. 192.168.1.7/24 → 24 ta bir → 255.255.255.0.
"""),
    TB("Maska oktetlari", ["Birlar soni", "Ikkilik", "O‘nlik"], [
        ["1", "10000000", "128"], ["2", "11000000", "192"], ["3", "11100000", "224"], ["4", "11110000", "240"],
        ["5", "11111000", "248"], ["6", "11111100", "252"], ["7", "11111110", "254"], ["8", "11111111", "255"],
    ]),
    T("Misol", """
- **/21**: 8 + 8 + **5** → 255.255.**248**.0
- **/28**: 8 + 8 + 8 + **4** → 255.255.255.**240**

/n ni 8 ga bo‘ling: butun qismi — nechta 255, qoldig‘i — keyingi oktet jadvaldan.
"""),
    C("Attestatsiyada diqqat", """
Maskaning o‘nlik oktetlari faqat: **0, 128, 192, 224, 240, 248, 252, 254, 255**. 255.255.250.0 kabi maska bo‘lmaydi.
"""),
]

D04 = [
    T("Tarmoq manzili", """
**Tarmoq manzili = IP-manzil AND maska** (razryadma-razryad mantiqiy ko‘paytirish).

Tez usul:
- maska oktet = **255** → IP okteti o‘zgarmaydi;
- maska oktet = **0** → 0;
- boshqa oktet (masalan, 240) → IP oktetini **256 − 240 = 16** ga karrali eng yaqin kichik songa tushiring.
"""),
    T("Misol", """
IP 10.45.77.130, maska 255.255.240.0.
- 10 va 45 — o‘zgarmaydi;
- 3-oktet: 256 − 240 = 16; 77 dan kichik eng katta 16 ga karrali son — **64**;
- 4-oktet: 0.
Tarmoq manzili: **10.45.64.0**. Tugun raqami: (77 − 64) · 256 + 130 = 3458.
"""),
    KOD("Python bilan tekshirish", """
import ipaddress
n = ipaddress.ip_interface("10.45.77.130/255.255.240.0").network
print(n.network_address, n.prefixlen)
""", natija="10.45.64.0 20"),
    C("Attestatsiyada diqqat", """
AND da faqat ikkala bit 1 bo‘lsa 1. 77 = 01001101, 240 = 11110000 → 01000000 = **64**.
"""),
]

D05 = [
    T("Tarmoqdagi manzillar soni", """
Maska /n bo‘lsa, tugun qismi **32 − n** bit. Tarmoqdagi IP-manzillar soni = **2³²⁻ⁿ**.

Ulardan ikkitasi maxsus: **tarmoq manzili** (tugun qismi hammasi 0) va **keng uzatish (broadcast)** manzili (hammasi 1). Kompyuterlar uchun: **2³²⁻ⁿ − 2**.
"""),
    TB("Misollar", ["Maska", "Tugun bitlari", "Jami manzil", "Kompyuterlar uchun"], [
        ["/28", "4", "16", "14"], ["/24", "8", "256", "254"], ["/21", "11", "2048", "2046"], ["/16", "16", "65 536", "65 534"],
    ]),
    T("Ikki kompyuter bitta tarmoqdami?", """
Ikkalasining **tarmoq manzili** bir xil va maskasi bir xil bo‘lsa — bitta tarmoqda. Masalan, 10.45.77.130/20 va 10.45.70.9/20 — ikkalasi ham 10.45.64.0 tarmog‘ida.
"""),
    C("Attestatsiyada diqqat", """
«Jami IP-manzillar» — 2³²⁻ⁿ; «kompyuterlar (tugunlar) uchun» — 2³²⁻ⁿ − 2. Savolda qaysi biri so‘ralganini aniq o‘qing.
"""),
]

D06 = [
    T("Bo‘laklardan IP tiklash", """
IP-manzil bir nechta qog‘oz bo‘lagiga yozilgan, ularni to‘g‘ri tartibda terish kerak. Tekshirish qoidalari:
1. Natijada aynan **3 ta nuqta** va **4 ta oktet** bo‘lsin.
2. Har bir oktet **0–255**.
3. Ikki nuqta yonma-yon kelmasin, manzil nuqta bilan boshlanmasin va tugamasin.
4. Shart berilsa (masalan, «lokal manzil») — uni ham tekshiring.
"""),
    T("Misol", """
Bo‘laklar: A: «8.4», B: «19», C: «.25», D: «2.16».
- **B** boshda bo‘lishi mumkin («19…»), C oxirida (« … .25»).
- B D A C → «19» + «2.16» + «8.4» + «.25» = **192.168.4.25** ✓ — 4 oktet, hammasi ≤ 255.
- D B A C → «2.1619…» — 1619 > 255 ✗.
"""),
    C("Attestatsiyada diqqat", """
Nuqta bilan **boshlanuvchi** bo‘lak birinchi bo‘la olmaydi, nuqta bilan **tugaydigan** bo‘lak oxirgi bo‘la olmaydi. Avval shu bo‘laklarning o‘rnini aniqlang.
"""),
]

D07 = [
    TB("Xususiy (lokal, «kulrang») manzillar", ["Diapazon", "Misol"], [
        ["10.0.0.0 – 10.255.255.255", "10.1.2.3"], ["172.16.0.0 – 172.31.255.255", "172.20.0.5"],
        ["192.168.0.0 – 192.168.255.255", "192.168.0.1"], ["127.0.0.1", "o‘z kompyuteri (localhost)"],
    ]),
    T("Ommaviy manzillar va DNS", """
**Ommaviy («oq», global)** manzil — Internetda takrorlanmas, xususiy diapazonlarga kirmaydi (masalan, 8.8.8.8). Xususiy manzillar faqat lokal tarmoq ichida ishlatiladi; Internetga router (NAT) orqali chiqiladi.

**DNS** — domen nomini (kun.uz) **IP-manzilga** o‘giradi.

**IPv6** — 128 bitli manzil, 16 lik sanoq tizimida 8 guruh: 2001:0db8:0000:0000:0000:ff00:0042:8329. IPv4 manzillar tugab borgani uchun yaratilgan.
"""),
    C("Attestatsiyada diqqat", """
172.**16–31** — xususiy, lekin 172.32.x.x yoki 172.15.x.x — ommaviy. 192.169.x.x ham ommaviy (faqat 192.**168** xususiy).
"""),
]

if __name__ == "__main__":
    yoz("9.1.2", [("9.1.2.01", D01), ("9.1.2.02", D02), ("9.1.2.03", D03), ("9.1.2.04", D04), ("9.1.2.05", D05),
                  ("9.1.2.06", D06), ("9.1.2.07", D07)])

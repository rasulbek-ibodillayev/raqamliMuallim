"""4.1.2 «Graflar va daraxtlar» dars oqimi: app/content/oqim/4.1.2.json.

Haqiqiy savollar rasmli (yo'llar soni 18020/19438, graf–jadval mosligi 17998) — graflar matn (qirralar ro'yxati) bilan
beriladi, «Attestatsiyaga o'xshash savol». Javoblar kod bilan: yo'llar soni — dinamik dasturlash, eng qisqa yo'l — Deykstra,
o'yin — yutuq/yutqazish pozitsiyalari.
Ishga tushirish: .venv/Scripts/python scripts/oqim_4_1_2.py
"""
import heapq
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from oqim_yordam import A, M, O, Q, SQ, T, TB, bilim, tur, yoz  # noqa: E402

# ================= 4.1.2.01 — graf tushunchasi =================
t01 = tur("Graf: uchlar, qirralar, darajalar", "hisob", [
    T("Uch, qirra, daraja",
      "Graf — uchlar (tugunlar) va ularni tutashtiruvchi qirralar (yoylar) to‘plami. Uch darajasi — undan chiqqan qirralar soni. "
      "Darajalar yig‘indisi = 2 · qirralar soni (har qirra ikki uchga tegadi). To‘liq graf (har juft uch tutashgan) da n · (n − 1) / 2 qirra. "
      "Yo‘nalishli graf (orgraf) — qirralar strelkali; vaznli graf — qirralarda son (masofa, narx). Testda tez yo‘l: darajalar yig‘indisi "
      "doim juft — toq chiqsa, bunday graf yo‘q."),
    Q("Darajalari 3, 3, 2, 2 bo‘lgan grafda nechta qirra bor?", ["5", "10", "4", "6"], 0, "To‘g‘ri: (3 + 3 + 2 + 2) : 2 = 5."),
], [M("Formulalar", ["Qirralar = darajalar yig‘indisi : 2.", "To‘liq graf: n(n − 1) / 2.", "Darajalar yig‘indisi toq bo‘lsa — graf mavjud emas."])],
    [O("Grafda uchlar darajalari: 4, 3, 3, 2, 2. Nechta qirra bor?", 7, ["Yig‘indi: 14.", "14 : 2 = 7."], "easy"),
     O("6 ta uchli to‘liq grafda nechta qirra bor?", 15, ["n(n − 1) / 2 = 6 · 5 / 2.", "= 15."], "medium"),
     O("Turnirda 8 ta jamoa, har biri boshqasi bilan bir martadan o‘ynaydi. Jami nechta o‘yin bo‘ladi?", 28, ["To‘liq graf: 8 · 7 / 2.", "= 28."], "medium"),
     O("10 kishi uchrashganda har biri boshqasi bilan bir marta qo‘l berib ko‘rishdi. Jami nechta qo‘l berish bo‘ldi?", 45, ["10 · 9 / 2 = 45."], "medium"),
     O("Qirralari: A–B, A–C, B–C, C–D, D–E. C uchining darajasi?", 3, ["C ga tegadigan qirralar: A–C, B–C, C–D.", "Daraja: 3."], "easy"),
     O("Grafda 9 ta qirra bor. Uchlar darajalari yig‘indisi?", 18, ["Yig‘indi = 2 · 9 = 18."], "easy"),
     SQ("Darajalari 3, 3, 3, 2 bo‘lgan graf mavjudmi?", "yo‘q, darajalar yig‘indisi toq", ["ha, 11 ta qirra bilan", "ha, 5 ta qirra bilan", "faqat yo‘nalishli bo‘lsa"],
        "Yig‘indi 11 — toq, bo‘lmaydi.", "medium"),
     SQ("Qirralarida strelka bo‘lgan graf qanday ataladi?", "yo‘nalishli graf (orgraf)", ["vaznli graf", "daraxt", "to‘liq graf"], "Strelka — yo‘nalish."),
     SQ("Qirralarida masofa yoki narx yozilgan graf qanday ataladi?", "vaznli graf", ["orgraf", "to‘liq graf", "bo‘sh graf"], "Vazn — son."),
     O("To‘liq grafda 21 ta qirra bor. Uchlar soni nechta?", 7, ["n(n − 1) / 2 = 21 → n(n − 1) = 42.", "n = 7."], "hard"),
     O("Qirralari: 1–2, 1–3, 1–4, 2–3, 3–4, 4–5. Darajasi eng katta uchning darajasi?", 3, ["1: 3, 2: 2, 3: 3, 4: 3, 5: 1.", "Eng kattasi — 3."], "easy")])

# ================= 4.1.2.02–03 — jadval va eng qisqa yo'l =================


def wt(edges):
    g = {}
    for (a, b), w in edges.items():
        g.setdefault(a, {})[b] = w
        g.setdefault(b, {})[a] = w
    return g


def dijkstra(g, s):
    dist, pq = {s: 0}, [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in g[u].items():
            if d + w < dist.get(v, 10 ** 9):
                dist[v] = d + w
                heapq.heappush(pq, (d + w, v))
    return dist


def tbl(edges):
    return "; ".join(f"{a}–{b}: {w}" for (a, b), w in edges.items())


def q_short(edges, s, e, d="medium"):
    g = wt(edges)
    dist = dijkstra(g, s)
    return O(f"Vaznli jadval (yo‘llar uzunligi, km): {tbl(edges)}. {s} dan {e} ga eng qisqa yo‘l uzunligi?", dist[e],
             [f"{s} dan boshlab har uchgacha eng qisqa masofani yozib boramiz (Deykstra).", ", ".join(f"{k}: {v}" for k, v in sorted(dist.items())) + ".",
              f"Javob: {dist[e]} km."], d)


def q_deg(edges, v, d="easy"):
    g = wt(edges)
    return O(f"Jadval (qo‘shnilik): {tbl(edges)}. {v} uchidan nechta yo‘l chiqadi (darajasi)?", len(g[v]), [f"{v} qatnashgan juftliklar: {', '.join(sorted(g[v]))}.",
                                                                                                         f"Daraja: {len(g[v])}."], d)


def q_wsum(edges, d="easy"):
    s = sum(edges.values())
    return O(f"Jadval: {tbl(edges)}. Barcha yo‘llar uzunliklari yig‘indisi?", s, [" + ".join(map(str, edges.values())) + f" = {s}."], d)


E1 = {("A", "B"): 4, ("A", "C"): 2, ("B", "C"): 1, ("B", "D"): 5, ("C", "D"): 8, ("C", "E"): 10, ("D", "E"): 2}
E2 = {("A", "B"): 7, ("A", "C"): 3, ("B", "D"): 2, ("C", "D"): 6, ("C", "E"): 9, ("D", "E"): 3, ("D", "F"): 8, ("E", "F"): 2}
E3 = {("A", "B"): 2, ("B", "C"): 2, ("C", "D"): 2, ("A", "D"): 7, ("B", "D"): 5, ("A", "E"): 1, ("E", "D"): 9}

t02 = tur("Graf va jadval (qo‘shnilik matritsasi)", "hisob", [
    T("Jadval ↔ graf",
      "Graf jadval (matritsa) bilan beriladi: qator va ustunlarda uchlar, katakda — yo‘l uzunligi (bo‘sh — yo‘l yo‘q). Yo‘nalishsiz "
      "grafda jadval diagonalga nisbatan simmetrik. Uch darajasi — qatoridagi to‘ldirilgan kataklar soni. Grafni jadvalga moslashda "
      "uchlarning darajalari bo‘yicha ajrating: darajasi yagona bo‘lgan uchlar darhol topiladi. Testda tez yo‘l: avval eng ko‘p va eng kam "
      "qo‘shnili uchlarni moslang."),
    Q("Yo‘nalishsiz graf jadvali qanday bo‘ladi?", ["diagonalga nisbatan simmetrik", "doim bo‘sh", "faqat 1 lardan iborat", "uchburchak"], 0, "To‘g‘ri: A–B = B–A."),
], [M("Darajalar bo‘yicha", ["Har uch qatoridagi to‘ldirilgan kataklarni sanang.", "Grafdagi darajalar bilan solishtiring.", "Yagona darajalilarni birinchi moslang."])],
    [q_deg(E1, "C"), q_deg(E2, "D"), q_deg(E3, "A"), q_wsum(E1), q_wsum(E3),
     SQ("Jadvalda A qatorida 3 ta katak to‘ldirilgan. Bu nimani bildiradi?", "A uchining darajasi 3", ["A dan B gacha masofa 3", "grafda 3 ta uch bor", "A — boshlang‘ich uch"],
        "To‘ldirilgan katak — qo‘shni uch.", "easy"),
     SQ("Grafdagi uchlar darajalari 1, 2, 2, 3, 2. Jadvalda faqat bitta to‘ldirilgan katakli qator nechta?", "bitta", ["ikkita", "uchta", "hech biri"], "Daraja 1 — bitta uch.", "medium"),
     O("5 uchli yo‘nalishsiz graf jadvalida 12 ta katak to‘ldirilgan (diagonal bo‘sh). Grafda nechta qirra bor?", 6, ["Har qirra jadvalda ikki marta (A–B va B–A).", "12 : 2 = 6."], "medium"),
     q_deg({("P", "Q"): 3, ("P", "R"): 4, ("Q", "R"): 5, ("R", "S"): 6, ("S", "T"): 2, ("R", "T"): 1}, "R"),
     SQ("Yo‘nalishli graf jadvalida A qatori, B ustunida 5 yozilgan. Bu nimani bildiradi?", "A dan B ga 5 uzunlikdagi yo‘l bor", ["B dan A ga yo‘l bor", "A va B orasida 5 ta yo‘l",
                                                                                                                             "A ning darajasi 5"], "Qator — qayerdan, ustun — qayerga.", "medium"),
     q_wsum({("K", "L"): 12, ("L", "M"): 7, ("K", "M"): 15, ("M", "N"): 9})])

t03 = tur("Eng qisqa yo‘l", "hisob", [
    T("Eng yaqindan boshlab yoyiling",
      "Eng qisqa yo‘l: boshlang‘ich uchdan har uchgacha ma’lum eng qisqa masofani yozib boring. Har qadamda hali yakunlanmagan uchlardan "
      "eng yaqinini oling va undan qo‘shnilarga masofani yangilang (Deykstra usuli). Kichik graflarda barcha yo‘llarni sanab ham "
      "chiqish mumkin. Tuzoq: to‘g‘ridan yo‘l har doim eng qisqa emas — A–B 9 bo‘lsa, A–C–B 3 + 4 = 7 qisqaroq. Testda tez yo‘l: "
      "har bir oraliq uch orqali yo‘lni tekshirib, eng kichigini oling."),
    Q("A–B: 9, A–C: 3, C–B: 4. A dan B ga eng qisqa?", ["7", "9", "3", "12"], 0, "To‘g‘ri: A–C–B = 7."),
], [M("Deykstra", ["Boshlang‘ich uch: 0, qolganlar: ∞.", "Eng yaqin yakunlanmagan uchni oling, qo‘shnilarini yangilang.", "Kerakli uch yakunlanganda — javob."])],
    [q_short(E1, "A", "E"), q_short(E1, "A", "D", "easy"), q_short(E2, "A", "F", "hard"), q_short(E2, "B", "E"), q_short(E3, "A", "D"), q_short(E3, "E", "C", "medium"),
     q_short({("S", "A"): 5, ("S", "B"): 2, ("B", "A"): 1, ("A", "T"): 3, ("B", "T"): 7}, "S", "T", "easy"),
     q_short({("A", "B"): 10, ("A", "C"): 3, ("C", "B"): 4, ("B", "D"): 2, ("C", "D"): 8, ("D", "E"): 5, ("C", "E"): 12}, "A", "E", "hard"),
     q_short({("1", "2"): 7, ("1", "3"): 9, ("1", "6"): 14, ("2", "3"): 10, ("2", "4"): 15, ("3", "4"): 11, ("3", "6"): 2, ("4", "5"): 6, ("5", "6"): 9}, "1", "5", "hard"),
     SQ("Eng qisqa yo‘l har doim to‘g‘ridan-to‘g‘ri qirra bo‘ladimi?", "yo‘q, oraliq uchlar orqali qisqaroq bo‘lishi mumkin", ["ha, doim", "faqat to‘liq grafda", "faqat daraxtda"],
        "Uchburchak tengsizligi bajarilmasligi mumkin.", "easy"),
     q_short({("A", "B"): 1, ("B", "C"): 1, ("C", "D"): 1, ("D", "E"): 1, ("A", "E"): 5, ("A", "C"): 3}, "A", "E", "easy")])

# ================= 4.1.2.04 — yo'llar soni =================


def paths(edges, s, e, must=None, avoid=None):
    nodes = sorted({x for ed in edges for x in ed})

    @lru_cache(None)
    def cnt(u, seen_must):
        if avoid and u == avoid:
            return 0
        sm = seen_must or (must is not None and u == must)
        if u == e:
            return 1 if (must is None or sm) else 0
        return sum(cnt(v, sm) for a, v in edges if a == u)
    del nodes
    return cnt(s, False)


def elist(edges):
    return ", ".join(f"{a}→{b}" for a, b in edges)


def q_paths(edges, s, e, must=None, avoid=None, d="medium"):
    n = paths(tuple(edges), s, e, must, avoid)
    extra = (f", {must} orqali o‘tadigan" if must else "") + (f", {avoid} ni chetlab o‘tadigan" if avoid else "")
    return O(f"Shaharlar orasidagi bir tomonlama yo‘llar: {elist(edges)}. {s} dan {e} ga{extra} nechta turli yo‘l bor?", n,
             ["Har shaharga kelish yo‘llari soni = unga strelka bilan kiruvchi shaharlar sonlari yig‘indisi.",
              f"{s} dan boshlab tartib bilan hisoblaymiz; {e} uchun natija: {n}."], d)


G1 = [("1", "2"), ("1", "3"), ("2", "3"), ("2", "4"), ("3", "4"), ("3", "5"), ("4", "5")]
G2 = [("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "E"), ("D", "F"), ("E", "F")]
G3 = [("A", "B"), ("A", "C"), ("A", "D"), ("B", "E"), ("C", "E"), ("C", "F"), ("D", "F"), ("E", "G"), ("F", "G"), ("B", "G")]

t04 = tur("Yo‘nalishli grafdagi yo‘llar soni", "hisob", [
    T("Kiruvchi yo‘llarni qo‘shing",
      "Bir tomonlama yo‘llar (strelkalar) grafida A dan har bir shaharga yo‘llar sonini tartib bilan topamiz: shaharga yo‘llar soni = "
      "unga strelka bilan kiradigan shaharlarning yo‘llar sonlari yig‘indisi (A uchun 1). «X orqali o‘tadigan» — A→X yo‘llar soni × X→oxir "
      "yo‘llar soni; «X ni chetlab» — X ni grafdan o‘chirib hisoblang. Testda tez yo‘l: har uch yoniga sonni yozib boring — chalkashmaslik uchun."),
    TB("Misol: 1→2, 1→3, 2→3, 2→4, 3→4", ["Shahar", "Kiruvchilar", "Yo‘llar"], [["1", "—", "1"], ["2", "1", "1"], ["3", "1, 2", "2"], ["4", "2, 3", "3"]]),
    Q("A→B, A→C, B→C. A dan C ga nechta yo‘l?", ["2", "1", "3", "4"], 0, "To‘g‘ri: A→C va A→B→C."),
], [M("Sonlarni yozib borish", ["Boshlang‘ich shaharga 1 yozing.", "Har shaharga kiruvchilarning sonlari yig‘indisini yozing.", "Oxirgi shahar soni — javob."])],
    [q_paths(G1, "1", "5", d="easy"), q_paths(G2, "A", "F"), q_paths(G3, "A", "G"), q_paths(G2, "A", "F", must="D", d="hard"), q_paths(G2, "A", "F", avoid="C", d="hard"),
     q_paths(G3, "A", "G", must="C", d="hard"), q_paths(G1, "1", "4", d="easy"), q_paths(G3, "A", "G", avoid="E", d="medium"),
     q_paths([("S", "A"), ("S", "B"), ("A", "B"), ("A", "C"), ("B", "C"), ("B", "D"), ("C", "D"), ("C", "T"), ("D", "T")], "S", "T"),
     q_paths([("1", "2"), ("1", "3"), ("1", "4"), ("2", "5"), ("3", "5"), ("4", "5"), ("2", "3"), ("3", "4")], "1", "5", d="medium"),
     SQ("«X orqali o‘tadigan» yo‘llar soni qanday topiladi?", "(boshdan X gacha) × (X dan oxirgacha)", ["(boshdan X gacha) + (X dan oxirgacha)", "jami yo‘llardan X ni ayirib",
                                                                                                    "X ning darajasi"], "Ko‘paytirish qoidasi.", "medium")])

# ================= 4.1.2.05 — daraxtlar =================
t05 = tur("Daraxtlar va ierarxik tuzilmalar", "hisob", [
    T("Siklsiz bog‘langan graf",
      "Daraxt — sikllari yo‘q bog‘langan graf: n ta uchda doim n − 1 qirra. Ildiz — eng yuqori uch, barglar — farzandi yo‘q uchlar; "
      "daraja (sath) — ildizdan masofa. Ierarxik tuzilmalar: papkalar daraxti, oila shajarasi, tashkilot tuzilmasi. Ikkilik daraxtda har "
      "uchda ko‘pi bilan 2 farzand; h sathli to‘liq ikkilik daraxtda 2^h − 1 uch. Testda tez yo‘l: qirralar = uchlar − 1."),
    Q("Daraxtda 12 ta uch bor. Qirralar soni?", ["11", "12", "13", "24"], 0, "To‘g‘ri: n − 1 = 11."),
], [M("Formulalar", ["Qirralar = uchlar − 1.", "To‘liq ikkilik daraxt: 2^h − 1 uch, oxirgi sathda 2^(h−1) barg.", "Har uchda k ta farzand: sath bo‘yicha k^i."])],
    [O("Daraxtda 25 ta qirra bor. Uchlar soni?", 26, ["Uchlar = qirralar + 1."], "easy"),
     O("To‘liq ikkilik daraxtda 4 ta sath bor (ildiz — 1-sath). Jami nechta uch?", 15, ["2⁴ − 1 = 15."], "medium"),
     O("To‘liq ikkilik daraxtning 5-sathida nechta uch bor (ildiz — 1-sath)?", 16, ["k-sathda 2^(k−1) uch.", "2⁴ = 16."], "medium"),
     O("Ildizdan 3 ta papka, har birida 4 tadan papka, ularning har birida 2 tadan fayl. Jami nechta fayl?", 24, ["3 · 4 · 2 = 24."], "easy"),
     O("Shajarada har bir kishining 2 tadan farzandi. Ajdoddan boshlab 4-avlodda (ajdod — 1-avlod) nechta kishi?", 8, ["2^(4−1) = 8."], "medium"),
     SQ("Daraxtning qaysi uchi barg deyiladi?", "farzandi yo‘q uch", ["ildiz", "eng ko‘p farzandli uch", "ikkinchi sathdagi uch"], "Barg — oxirgi uch."),
     SQ("Qaysi tuzilma ierarxik (daraxtsimon)?", "kompyuterdagi papkalar tuzilmasi", ["shaharlar orasidagi yo‘llar tarmog‘i", "aylana yo‘l", "to‘liq graf"], "Papkalar — daraxt."),
     SQ("Daraxtda sikl bo‘ladimi?", "yo‘q", ["ha, doim bitta", "ha, ikkita", "uchlar soniga bog‘liq"], "Daraxt — siklsiz."),
     O("Turnir olimpiya tizimida (yutqazgan chiqadi), 32 jamoa. Chempion aniqlanishi uchun nechta o‘yin o‘tkaziladi?", 31, ["Har o‘yinda bitta jamoa chiqadi.", "32 − 1 = 31."], "hard"),
     O("Ikkilik daraxtda 7 ta barg bor va har ichki uchda aynan 2 farzand. Ichki uchlar soni?", 6, ["To‘liq ikkilik daraxtda ichki uchlar = barglar − 1.", "7 − 1 = 6."], "hard"),
     SQ("Daraxtning eng yuqori uchi qanday ataladi?", "ildiz", ["barg", "shox", "sath"], "Root — ildiz.")])

# ================= 4.1.2.06 — o'yin nazariyasi =================


def game(start, win, moves):
    """Toshlar soni start; yurishlar moves (funksiyalar); kim birinchi bo'lib ≥ win ga yetkazsa yutadi.
    Qaytaradi: 'W' (birinchi yutadi) yoki 'L'."""
    @lru_cache(None)
    def w(n):
        return any(m(n) >= win or not w(m(n)) for m in moves)
    return w(start)


def q_game(win, moves_txt, moves, ask, d="hard"):
    if ask == "min_lose":
        ans = min(n for n in range(1, win) if not game(n, win, moves))
        tail = f"Uyumda S ta tosh (1 ≤ S < {win}). Birinchi o‘yinchi har qanday o‘yinda yutqazadigan (ikkinchisi yutadigan) eng kichik S?"
    else:
        ans = max(n for n in range(1, win) if not game(n, win, moves))
        tail = f"Uyumda S ta tosh (1 ≤ S < {win}). Ikkinchi o‘yinchi yutadigan eng katta S?"
    return O(f"Ikki o‘yinchi navbat bilan yuradi: uyumga {moves_txt}. Uyumdagi toshlar {win} taga yetgan yoki oshgan zahoti o‘yin tugaydi, oxirgi yurgan yutadi. {tail}",
             ans, [f"{win} ga bir yurishda yetkaza oladigan pozitsiyalar — yutuqli.", "Faqat yutuqli pozitsiyalarga olib boradigan pozitsiya — yutqazishli.",
                   f"Pastga qarab tekshirib, javobni topamiz: {ans}."], d)


t06 = tur("O‘yin nazariyasi: yutuq strategiyasi", "hisob", [
    T("Oxiridan boshlab tahlil qiling",
      "Ikki o‘yinchili o‘yinda pozitsiya yutuqli (yuradigan o‘yinchi yutadi), agar undan kamida bitta yurish raqibni yutqazishli pozitsiyaga "
      "olib borsa; yutqazishli, agar barcha yurishlar raqibga yutuqli pozitsiya bersa. Tahlil oxiridan: bir yurishda g‘alaba — yutuqli; "
      "faqat shularga olib boradigan — yutqazishli; va hokazo. Testda tez yo‘l: kichik jadval tuzing (S, natija) va pastdan yuqoriga to‘ldiring."),
    TB("Misol: +1 yoki +2, 10 ga yetgan yutadi", ["S", "8–9", "7", "5–6", "4", "1"], [["Natija", "yutuqli", "yutqazishli", "yutuqli", "yutqazishli", "yutqazishli"]]),
    Q("Bir yurishda g‘alabaga yetadigan pozitsiya qanday?", ["yutuqli", "yutqazishli", "durang", "aniqlab bo‘lmaydi"], 0, "To‘g‘ri: yuradigan o‘yinchi darhol yutadi."),
], [M("Oxiridan tahlil", ["Bir yurishda g‘alaba beradigan pozitsiyalarni belgilang (yutuqli).", "Hamma yurishi yutuqliga olib boradigan pozitsiya — yutqazishli.",
                          "Shu bilan pastga qarab davom eting."])],
    [q_game(10, "1 yoki 2 ta tosh qo‘shish mumkin", [lambda n: n + 1, lambda n: n + 2], "max_lose", "medium"),
     q_game(20, "1 ta tosh qo‘shish yoki toshlar sonini 2 marta oshirish mumkin", [lambda n: n + 1, lambda n: n * 2], "max_lose"),
     q_game(30, "1 ta tosh qo‘shish yoki toshlar sonini 3 marta oshirish mumkin", [lambda n: n + 1, lambda n: n * 3], "max_lose"),
     q_game(15, "1, 2 yoki 3 ta tosh qo‘shish mumkin", [lambda n: n + 1, lambda n: n + 2, lambda n: n + 3], "max_lose", "medium"),
     q_game(25, "2 ta tosh qo‘shish yoki toshlar sonini 2 marta oshirish mumkin", [lambda n: n + 2, lambda n: n * 2], "max_lose"),
     q_game(12, "1 yoki 3 ta tosh qo‘shish mumkin", [lambda n: n + 1, lambda n: n + 3], "max_lose", "medium"),
     SQ("Pozitsiyadan barcha yurishlar raqibga yutuqli pozitsiya bersa, bu pozitsiya qanday?", "yutqazishli", ["yutuqli", "durang", "boshlang‘ich"], "Raqib har doim yutadi."),
     SQ("Pozitsiyadan kamida bitta yurish raqibni yutqazishli pozitsiyaga olib borsa?", "yutuqli", ["yutqazishli", "durang", "aniqlab bo‘lmaydi"], "Shu yurish — yutuq strategiyasi."),
     q_game(40, "1 ta tosh qo‘shish yoki toshlar sonini 2 marta oshirish mumkin", [lambda n: n + 1, lambda n: n * 2], "max_lose", "hard"),
     q_game(21, "1, 2 yoki 3 ta tosh qo‘shish mumkin", [lambda n: n + 1, lambda n: n + 2, lambda n: n + 3], "max_lose", "medium"),
     q_game(16, "1 ta tosh qo‘shish yoki toshlar sonini 3 marta oshirish mumkin", [lambda n: n + 1, lambda n: n * 3], "max_lose")])

ATT = {
    "4.1.2.01": A("Attestatsiyaga o‘xshash savol", 0, O("5 ta uchli to‘liq grafda nechta qirra bor?", 10, ["n(n − 1) / 2 = 5 · 4 / 2.", "= 10."], "easy")),
    # 17998 (Attestatsiya 2024-04) — rasmli moslik o'rniga jadval savoli
    "4.1.2.02": A("Attestatsiyaga o‘xshash savol", 0, q_deg({("A", "B"): 5, ("A", "C"): 3, ("B", "D"): 4, ("C", "D"): 2, ("D", "E"): 6, ("B", "C"): 1}, "D")),
    "4.1.2.03": A("Attestatsiyaga o‘xshash savol", 0, q_short({("A", "B"): 6, ("A", "C"): 2, ("C", "B"): 3, ("B", "D"): 1, ("C", "D"): 6}, "A", "D")),
    # 18020/19438 (Attestatsiya 2022) — rasmdagi graf qirralar ro'yxati bilan
    "4.1.2.04": A("Attestatsiyaga o‘xshash savol", 0, q_paths([("1", "2"), ("1", "3"), ("1", "4"), ("2", "3"), ("2", "5"), ("3", "4"), ("3", "5"), ("4", "5")], "1", "5")),
    "4.1.2.05": A("Attestatsiyaga o‘xshash savol", 0, O("Daraxtda 18 ta uch bor. Nechta qirra bor?", 17, ["Qirralar = uchlar − 1.", "18 − 1 = 17."], "easy")),
    "4.1.2.06": A("Attestatsiyaga o‘xshash savol", 0, q_game(18, "1 ta tosh qo‘shish yoki toshlar sonini 2 marta oshirish mumkin", [lambda n: n + 1, lambda n: n * 2], "max_lose")),
}

if __name__ == "__main__":
    yoz("4.1.2", [(f"4.1.2.0{i}", [t]) for i, t in enumerate([t01, t02, t03, t04, t05, t06], 1)], ATT)

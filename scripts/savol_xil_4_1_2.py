"""4.1.2 Graflar va daraxtlar — moslashtirish va ko'p javobli savollar (javoblar hisoblanadi)."""
import heapq
from functools import lru_cache

from savol_xil_yordam import KX, M, add

# ---------- yo'nalishsiz graf ----------
EDGES = [("A", "B"), ("A", "C"), ("A", "D"), ("B", "C"), ("C", "D"), ("D", "E")]
V = sorted({x for e in EDGES for x in e})
DEG = {v: sum(v in e for e in EDGES) for v in V}
EDGES_TXT = ", ".join(f"{a}–{b}" for a, b in EDGES)


def degs_ok(ds):
    return sum(ds) % 2 == 0


DEG_SETS = [(3, 3, 2, 2), (3, 3, 3, 2), (1, 1, 1, 1), (2, 2, 2), (3, 1, 1), (4, 3, 2, 1)]

# ---------- vaznli graf: eng qisqa yo'l ----------
W = {("A", "B"): 4, ("A", "C"): 1, ("C", "B"): 2, ("B", "D"): 5, ("C", "D"): 8, ("D", "E"): 3, ("C", "E"): 12}
W_TXT = ", ".join(f"{a}–{b} = {w}" for (a, b), w in W.items())


def dijkstra(src):
    adj = {}
    for (a, b), w in W.items():
        adj.setdefault(a, []).append((b, w))
        adj.setdefault(b, []).append((a, w))
    dist, pq = {src: 0}, [(0, src)]
    while pq:
        dd, u = heapq.heappop(pq)
        if dd > dist[u]:
            continue
        for v, w in adj[u]:
            if dd + w < dist.get(v, 1e9):
                dist[v] = dd + w
                heapq.heappush(pq, (dist[v], v))
    return dist


SP = dijkstra("A")
assert len({SP[v] for v in "BCDE"}) == 4, SP

# ---------- yo'nalishli graf: yo'llar soni ----------
DAG = {"A": "BC", "B": "CD", "C": "DE", "D": "EF", "E": "F", "F": ""}
DAG_TXT = ", ".join(f"{a}→{b}" for a, bs in DAG.items() for b in bs)


@lru_cache(None)
def ways(u, t):
    return 1 if u == t else sum(ways(v, t) for v in DAG[u])


# ---------- daraxt ----------
TREE = {"1": "234", "2": "56", "3": "", "4": "7", "5": "", "6": "89", "7": "", "8": "", "9": ""}
LEAVES = [v for v, ch in TREE.items() if not ch]


def depth(v, d=0, cur="1"):
    if cur == v:
        return d
    for c in TREE[cur]:
        r = depth(v, d + 1, c)
        if r is not None:
            return r
    return None


TREE_TXT = "; ".join(f"{v} → {', '.join(ch)}" for v, ch in TREE.items() if ch)

# ---------- o'yin: uyumdan 1, 2 yoki 3 tosh olinadi, oxirgi toshni olgan yutadi ----------


@lru_cache(None)
def win(n):
    return any(not win(n - k) for k in (1, 2, 3) if k <= n)


def best(n):
    return next((k for k in (1, 2, 3) if k <= n and not win(n - k)), None)


GAME = "Uyumda n ta tosh. O‘yinchilar navbat bilan 1, 2 yoki 3 ta tosh oladi; oxirgi toshni olgan yutadi."

QS = {
    "4.1.2.01": [
        M(0, f"Yo‘nalishsiz graf qirralari: {EDGES_TXT}. Uchni uning darajasi bilan moslashtiring.",
          [(v, str(DEG[v])) for v in ("A", "B", "E")],
          ["Uch darajasi — unga tutashgan qirralar soni.", "Har uch nomi qirralar ro‘yxatida necha marta uchraganini sanang."]),
        KX(0, "Qaysi darajalar ketma-ketligi bilan oddiy graf qurish mumkin bo‘lishi uchun darajalar yig‘indisi juft? "
              "Barcha to‘g‘ri javoblarni belgilang.", [(", ".join(map(str, s)), degs_ok(s)) for s in DEG_SETS],
           ["Darajalar yig‘indisi qirralar sonining 2 baravariga teng — u doim juft.", "Yig‘indisi toq bo‘lganlarini chiqarib tashlang."]),
    ],
    "4.1.2.02": [
        M(0, f"Yo‘nalishsiz graf qirralari: {EDGES_TXT}. Qo‘shnilik jadvalida uch qatorini to‘ldirilgan kataklar soni bilan moslashtiring.",
          [(f"{v} qatori", f"{DEG[v]} ta katak") for v in ("A", "B", "E")],
          ["Qo‘shnilik jadvalida qatordagi to‘ldirilgan kataklar soni — uch darajasi.", "A — 3, B — 2, E — 1."]),
        KX(0, f"Graf qirralari: {EDGES_TXT}. Qo‘shnilik jadvalining qaysi kataklari to‘ldirilgan? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"{a} qatori, {b} ustuni", (a, b) in EDGES or (b, a) in EDGES) for a, b in
            [("A", "D"), ("C", "B"), ("E", "D"), ("B", "D"), ("A", "E")]],
           ["Katak to‘ldirilgan — uchlar qirra bilan tutashgan.", "Yo‘nalishsiz grafda jadval simmetrik: A–D bo‘lsa, D–A ham."]),
    ],
    "4.1.2.03": [
        M(0, f"Vaznli graf (yo‘llar uzunligi): {W_TXT}. A dan har bir uchgacha eng qisqa yo‘l uzunligini moslashtiring.",
          [(v, str(SP[v])) for v in "BCDE"],
          ["A dan boshlab eng yaqin uchlarni ketma-ket aniqlang (Deykstra usuli).",
           f"C = 1, B = 1 + 2 = 3 (to‘g‘ridan 4 emas), D = 3 + 5 = 8, E = 8 + 3 = 11."]),
        KX(0, f"Vaznli graf: {W_TXT}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [("A dan B gacha eng qisqa yo‘l C orqali o‘tadi", SP["B"] < W[("A", "B")]),
            (f"A dan D gacha eng qisqa yo‘l {SP['D']} ga teng", True),
            ("A dan E gacha to‘g‘ridan-to‘g‘ri qirra yo‘q", True),
            ("A dan E gacha eng qisqa yo‘l C–E qirrasi orqali o‘tadi", SP["C"] + W[("C", "E")] == SP["E"]),
            ("A dan B gacha eng qisqa yo‘l 4 ga teng", SP["B"] == 4)],
           ["Har yo‘nalish uzunligini hisoblab, eng kichigini tanlang.", "Oraliq uchlar orqali yo‘l to‘g‘ri qirradan qisqa bo‘lishi mumkin."]),
    ],
    "4.1.2.04": [
        M(0, f"Yo‘nalishli graf: {DAG_TXT}. A dan har bir uchgacha bo‘lgan turli yo‘llar sonini moslashtiring.",
          [(v, str(ways("A", v))) for v in "CDEF"],
          ["Uchga kiruvchi yo‘llar soni — undan oldingi uchlar yo‘llari yig‘indisi.", "A = 1, B = 1, C = A + B = 2, D = B + C, …"]),
        KX(0, f"Yo‘nalishli graf: {DAG_TXT}. Qaysi tasdiqlar to‘g‘ri? Barcha to‘g‘ri javoblarni belgilang.",
           [(f"A dan F gacha {ways('A', 'F')} ta yo‘l bor", True),
            (f"D orqali o‘tadigan A→F yo‘llari soni {ways('A', 'D') * ways('D', 'F')}", True),
            (f"B dan F gacha {ways('B', 'F')} ta yo‘l bor", True),
            (f"A dan F gacha {ways('A', 'F') + 1} ta yo‘l bor", False),
            ("F dan A ga yo‘l bor", False)],
           ["Yo‘llar sonini uchma-uch yig‘ib boring.", "X orqali yo‘llar = (A→X) × (X→F)."]),
    ],
    "4.1.2.05": [
        M(0, f"Daraxt (ota → farzandlar): {TREE_TXT}. Ildiz — 1. Uchni uning darajasi (ildizdan masofa) bilan moslashtiring.",
          [(v, str(depth(v))) for v in ("1", "3", "6", "9")],
          ["Ildizdan uchgacha nechta qirra o‘tishini sanang.", "1 — 0; 3 — 1; 6 — 2; 9 — 3."]),
        KX(0, f"Daraxt: {TREE_TXT}. Qaysi uchlar barglar (farzandi yo‘q)? Barcha to‘g‘ri javoblarni belgilang.",
           [(v, v in LEAVES) for v in ("3", "5", "7", "9", "2", "6")],
           ["Barg — farzandi yo‘q uch.", "Barglar: " + ", ".join(LEAVES) + "."]),
    ],
    "4.1.2.06": [
        M(0, GAME + " Uyumdagi toshlar sonini birinchi o‘yinchining to‘g‘ri yurishi bilan moslashtiring.",
          [(f"n = {n}", f"{best(n)} ta tosh olish") for n in (5, 6, 7)] + [("n = 8", "yutuq yo‘q (har qanday yurish yutqazadi)")],
          ["4 ga karrali pozitsiya — yutqazishli.", "Raqibga 4 ga karrali sonni qoldiring: n − k = 4."]),
        KX(0, GAME + " Qaysi n da birinchi o‘yinchi to‘g‘ri o‘ynasa yutadi? Barcha to‘g‘ri javoblarni belgilang.",
           [(str(n), win(n)) for n in (9, 10, 12, 15, 16, 11)],
           ["n 4 ga karrali bo‘lsa — yutqazishli, aks holda — yutuqli.", "12 va 16 — yutqazishli."]),
    ],
}

if __name__ == "__main__":
    add("4.1.2", QS)

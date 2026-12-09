"""Kurs 22-darsi: IP maska masalalari, fayl nomi, portlar, drayver, elektron pochta va brauzerlar.
Kesilgan matnli (maska ta'rifi, parol tiklash, fayl maskalari), rasmli tugmalar va noaniq savollar olinmagan."""
import ipaddress
import re

from ys_yordam import K, manba


def ip(s):
    return int(ipaddress.IPv4Address(s))


SRC = manba()
for i in range(936, 941):
    t = SRC[i]["matn"]
    host, net = re.findall(r"\d+\.\d+\.\d+\.\d+", t)[:2]
    ps = [p for p in range(33) if ip(host) & (0xFFFFFFFF << (32 - p) & 0xFFFFFFFF) == ip(net)]
    v = max(ps) if "eng katta" in t else min(ps)
    opts = re.findall(r"[a-d]\)\s*(\d+)", t)
    assert str(v) in opts, (i, v, opts)
    K(i, "9.1.2.03", opts.index(str(v)), "hard",
      f"{host} AND maska = {net} bo‘ladigan prefikslar: {ps[0]}…{ps[-1]}; {'eng ko‘p' if 'eng katta' in t else 'eng kam'} birlar soni {v}.", opts=opts)

K(956, "2.2.2.01", 2, "medium", "Fayl nomida \\ / : * ? \" < > | ishlatilmaydi; #, %, ^ — mumkin.",
  opts=["Mening*yurtim", "<Bahor@gullari>", "#Salom%dunyo^", "?Farofon:hayot@"], text="Qaysi fayl nomi to‘g‘ri yozilgan?")
K(958, "2.1.07", 0, "hard", "Ketma-ket (serial) port protsessordan baytlarni oladi va qurilmaga bitlarni birin-ketin uzatadi.",
  opts=["ketma-ket", "parallel", "universal", "umumiy"],
  text="… port protsessordan ma’lumotni baytlarda olib, qurilmaga bitlarda (birin-ketin) uzatadi. Nuqtalar o‘rnini to‘ldiring.")
K(959, "2.2.1.05", 3, "easy", "Qurilmani boshqaruvchi dastur — drayver.", opts=["boshqaruvchi", "arxivator", "testdan o‘tkazuvchi", "drayver"],
  text="Kompyuter qurilmasini boshqaruvchi dastur qanday ataladi?")
K(961, "9.2.1.03", 1, "easy", "Brauzerlar: Safari, Firefox, Edge; Google, Bing, DuckDuckGo — qidiruv tizimlari.")
K(964, "9.2.2.04", 1, "easy", "Manbasiz ko‘chirish — plagiat.")
K(966, "9.2.1.01", 1, "easy", "Email manzilida bo‘sh joy bo‘lmaydi: «info@ webmail.uz» — noto‘g‘ri.")
K(967, "9.2.1.02", 0, "easy", "URL — protokol bilan to‘liq manzil: https://eduportal.uz.")
K(969, "9.2.1.01", 0, "easy", "Kelgan xatlar — Inbox (Kiruvchi).")
K(970, "9.2.1.01", 2, "easy", "@ dan oldingi qism — foydalanuvchi nomi: ozod.shoysayev.")
K(972, "9.2.2.05", 1, "easy", "Yozishmadagi odob qoidalari — etiket (netiket).")
K(974, "9.2.1.01", 1, "easy", "Cc — xat nusxasini boshqa qabul qiluvchilarga yuborish.")
K(976, "9.2.1.01", 3, "easy", "@ dan keyingi qism — pochta provayderi (domen): gmail.com.", opts=["@", "jamila.a7", "a7@", "gmail.com"],
  text="jamila.a7@gmail.com manzilida pochta provayderi qaysi qism?")
K(978, "9.2.1.01", 2, "easy", "Yangi xat — Compose.", opts=["Reply", "Send", "Compose", "Paste"], text="Gmail da yangi xat yozish qaysi tugma orqali?")
K(980, "9.2.1.01", 0, "medium", "Bcc (Blind carbon copy) — yashirin nusxa.",
  opts=["xabarning yashirin nusxasi", "xabarning nusxasi", "guruh nomi bilan kontaktlar", "xabarni boshqa kishiga uzatish"], text="Gmail da Bcc nimani anglatadi?")
K(983, "9.2.1.01", 0, "medium", "Cc — Carbon copy (ko‘chirma qog‘ozi nusxasi).",
  opts=["Carbon copy (aniq nusxa)", "Computer copy", "Blind carbon copy (ko‘rinmas nusxa)", "Carbon copy (yarim nusxa)"],
  text="Elektron pochtadagi «Cc» qisqartmasi nimani bildiradi?")
K(984, "9.2.1.01", 3, "medium", "Internetsiz yozilib yuborilgan xat ulanish tiklanguncha Outbox (Chiquvchi) papkasida turadi.",
  opts=["Trash", "Inbox", "Sent", "Outbox"], text="Internetga ulanmasdan yuborilgan xat vaqtincha qaysi papkada turadi?")
K(986, "9.2.1.01", 2, "easy", "O‘qilmagan yangi xatlar qalin shriftda ko‘rinadi.", opts=["osti chiziqli", "yotiq", "qalin", "usti chiziqli"],
  text="Pochtaga kelgan yangi (o‘qilmagan) xatlar qanday shriftda ko‘rinadi?")
K(989, "9.2.1.01", 0, "easy", "O‘chirilgan xatlar — Trash (Savat).", opts=["Trash", "Drafts", "Outbox", "Reply"], text="O‘chirilgan xatlar qaysi bo‘limda saqlanadi?")
K(990, "9.2.1.01", 2, "easy", "Imloni tekshirish — Check Spelling.", opts=["Forward", "Bin", "Check Spelling", "Add to contacts"],
  text="Xatdagi imlo xatolarini tekshiruvchi band qaysi?")

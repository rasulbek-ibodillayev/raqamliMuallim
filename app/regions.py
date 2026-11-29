"""O'zbekiston hududlari: viloyatlar va ularning tumanlari hamda viloyatga bo'ysunuvchi shaharlari.

Ro'yxatdan o'tish va profilda tanlanadi (ixtiyoriy, faqat umumiy hududiy statistika uchun). Ma'muriy bo'linish o'zgarsa —
shu yerda yangilanadi; bazadagi eski qiymat o'chmaydi, faqat ro'yxatda ko'rinmay qoladi.
"""


def _t(*names: str) -> list[str]:
    return [f"{n} tumani" for n in names]


def _s(*names: str) -> list[str]:
    return [f"{n} shahri" for n in names]


DISTRICTS: dict[str, list[str]] = {
    "Toshkent shahri": _t("Bektemir", "Chilonzor", "Mirobod", "Mirzo Ulug‘bek", "Olmazor", "Sergeli", "Shayxontohur", "Uchtepa",
                          "Yakkasaroy", "Yangihayot", "Yashnobod", "Yunusobod"),
    "Toshkent viloyati": _t("Bekobod", "Bo‘ka", "Bo‘stonliq", "Chinoz", "Ohangaron", "Oqqo‘rg‘on", "O‘rtachirchiq", "Parkent",
                            "Piskent", "Qibray", "Quyichirchiq", "Toshkent", "Yangiyo‘l", "Yuqorichirchiq", "Zangiota")
    + _s("Angren", "Bekobod", "Chirchiq", "Nurafshon", "Ohangaron", "Olmaliq", "Yangiyo‘l"),
    "Andijon viloyati": _t("Andijon", "Asaka", "Baliqchi", "Bo‘ston", "Buloqboshi", "Izboskan", "Jalaquduq", "Marhamat", "Oltinko‘l",
                           "Paxtaobod", "Qo‘rg‘ontepa", "Shahrixon", "Ulug‘nor", "Xo‘jaobod") + _s("Andijon", "Xonobod"),
    "Buxoro viloyati": _t("Buxoro", "G‘ijduvon", "Jondor", "Kogon", "Olot", "Peshku", "Qorako‘l", "Qorovulbozor", "Romitan",
                          "Shofirkon", "Vobkent") + _s("Buxoro", "Kogon"),
    "Farg‘ona viloyati": _t("Beshariq", "Bog‘dod", "Buvayda", "Dang‘ara", "Farg‘ona", "Furqat", "Oltiariq", "O‘zbekiston", "Qo‘shtepa",
                            "Quva", "Rishton", "So‘x", "Toshloq", "Uchko‘prik", "Yozyovon")
    + _s("Farg‘ona", "Marg‘ilon", "Qo‘qon", "Quvasoy"),
    "Jizzax viloyati": _t("Arnasoy", "Baxmal", "Do‘stlik", "Forish", "G‘allaorol", "Mirzacho‘l", "Paxtakor", "Sharof Rashidov",
                          "Yangiobod", "Zafarobod", "Zarbdor", "Zomin") + _s("Jizzax"),
    "Xorazm viloyati": _t("Bog‘ot", "Gurlan", "Hazorasp", "Qo‘shko‘pir", "Shovot", "Tuproqqal’a", "Urganch", "Xiva", "Xonqa",
                          "Yangiariq", "Yangibozor") + _s("Urganch", "Xiva"),
    "Namangan viloyati": _t("Chortoq", "Chust", "Kosonsoy", "Mingbuloq", "Namangan", "Norin", "Pop", "To‘raqo‘rg‘on", "Uchqo‘rg‘on",
                            "Uychi", "Yangiqo‘rg‘on") + _s("Namangan"),
    "Navoiy viloyati": _t("Karmana", "Konimex", "Navbahor", "Nurota", "Qiziltepa", "Tomdi", "Uchquduq", "Xatirchi")
    + _s("Navoiy", "Zarafshon", "G‘ozg‘on"),
    "Qashqadaryo viloyati": _t("Chiroqchi", "Dehqonobod", "G‘uzor", "Kasbi", "Kitob", "Koson", "Ko‘kdala", "Mirishkor", "Muborak",
                               "Nishon", "Qamashi", "Qarshi", "Shahrisabz", "Yakkabog‘") + _s("Qarshi", "Shahrisabz"),
    "Samarqand viloyati": _t("Bulung‘ur", "Ishtixon", "Jomboy", "Kattaqo‘rg‘on", "Narpay", "Nurobod", "Oqdaryo", "Pastdarg‘om",
                             "Paxtachi", "Payariq", "Qo‘shrabot", "Samarqand", "Toyloq", "Urgut") + _s("Samarqand", "Kattaqo‘rg‘on"),
    "Sirdaryo viloyati": _t("Boyovut", "Guliston", "Mirzaobod", "Oqoltin", "Sardoba", "Sayxunobod", "Sirdaryo", "Xovos")
    + _s("Guliston", "Shirin", "Yangiyer"),
    "Surxondaryo viloyati": _t("Angor", "Bandixon", "Boysun", "Denov", "Jarqo‘rg‘on", "Muzrabot", "Oltinsoy", "Qiziriq", "Qumqo‘rg‘on",
                               "Sariosiyo", "Sherobod", "Sho‘rchi", "Termiz", "Uzun") + _s("Termiz"),
    "Qoraqalpog‘iston Respublikasi": _t("Amudaryo", "Beruniy", "Bo‘zatov", "Chimboy", "Ellikqal’a", "Kegeyli", "Mo‘ynoq", "Nukus",
                                        "Qanliko‘l", "Qo‘ng‘irot", "Qorao‘zak", "Shumanay", "Taxiatosh", "Taxtako‘pir", "To‘rtko‘l",
                                        "Xo‘jayli") + _s("Nukus"),
}

REGIONS = list(DISTRICTS)


def check_district(region: str, district: str) -> bool:
    """Tuman ixtiyoriy; berilsa — shu viloyatniki bo'lsin."""
    return not district or (region in DISTRICTS and district in DISTRICTS[region])

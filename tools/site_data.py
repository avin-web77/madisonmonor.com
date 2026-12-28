"""Общие данные сайта для сборщиков страниц."""

# Автор: реальный эксперт сайта под псевдонимом. Факты — со слов эксперта.
# photo — путь от корня папки site, например "wp-content/uploads/author.webp"
AUTHOR = {
    "name": "Kertész Dániel",
    "role": "Újságíró, online kaszinó szakértő",
    "photo": "",
    "slug": "szerzo",     # адрес страницы автора: /szerzo/
    "bio": "Újságíró és online kaszinó szakértő. 7 éve teszteli a magyar játékosok számára elérhető "
           "online kaszinókat – eddig több mint 300 oldalt próbált ki saját befizetéssel és kifizetéssel.",
    "about": [
        "Kertész Dániel Budapesten végzett újságíró szakon, és pályáját újságíróként kezdte. "
        "A szerkesztőségi munkából hozta magával azt a szokását, hogy minden állítást ellenőriz, "
        "mielőtt leírja. 7 éve foglalkozik online kaszinókkal.",
        "Eddig több mint 300 online kaszinót tesztelt. Mindegyiknél valódi befizetést és kifizetést végez, "
        "mert szerinte egy kaszinóról az mond el a legtöbbet, hogyan bánik a játékos pénzével.",
        "Minden bónusznál elolvassa a teljes feltételrendszert: a megforgatási követelményt, a maximális tétet, "
        "a játékkorlátozásokat és a határidőket. Az értékeléseiben ezért nemcsak a bónusz összegét, "
        "hanem a valós értékét is megmutatja.",
    ],
    # специализации: (название, одна строка описания)
    "expertise": [
        ("Online kaszinók", "Licenc, játékkínálat, ügyfélszolgálat és felhasználói élmény."),
        ("Bónuszfeltételek", "Megforgatás, maximális tét, határidők és rejtett korlátozások."),
        ("Befizetés és kifizetés", "Fizetési módok, díjak, limitek és a kifizetés valós ideje."),
        ("Licencek és megbízhatóság", "Ki üzemelteti a kaszinót, milyen engedéllyel, mennyire átlátható."),
        ("Kriptokaszinók", "Kriptovalutás befizetés és kifizetés, díjak és árfolyamok."),
        ("Mobil kaszinók", "Mobilböngésző és alkalmazás: sebesség, kényelem, funkciók."),
        ("Sportfogadás", "Oddsok, fogadási piacok és a sportbónuszok feltételei."),
        ("Felelős játék", "Limitek, önkizárás és segítség, ha a játék problémává válik."),
    ],
    # что эксперт проверяет в каждом казино (со слов эксперта)
    "checklist": ["Megforgatási követelmény", "Maximális tét bónusszal", "Játékkorlátozások",
                  "A bónusz határideje", "Minimális befizetés és díjak", "A kifizetés valós ideje",
                  "Licenc és üzemeltető"],
    "country": "Magyarország",
    "education": "Újságíró szak, Budapest",
    "languages": ["Magyar (anyanyelv)", "Angol"],
    # соцсети: (название, ссылка). Пустая ссылка — пункт не выводится
    "socials": [("LinkedIn", ""), ("X (Twitter)", ""), ("E-mail", "")],
    # как автор тестирует казино: (заголовок, текст)
    "method": [
        ("Regisztráció", "Saját fiókot nyitok, és ellenőrzöm, mennyire egyszerű a regisztráció és az azonosítás."),
        ("Befizetés", "Valódi pénzzel fizetek be, és megnézem a minimális összeget, a díjakat és a jóváírás idejét."),
        ("Bónuszok és megforgatás", "Elolvasom a bónusz teljes feltételeit: megforgatás, maximális tét, "
                                    "játékkorlátozások, határidők."),
        ("Kifizetés", "Kifizetést kérek, és lemérem, mennyi idő alatt érkezik meg a pénz."),
    ],
    "stats": [("Tapasztalat", "7 év"), ("Tesztelt kaszinók", "300+"), ("Cikkek", "—")],
}


# Нормализованные логотипы (генерирует tools/normalize_logos.py)
import json as _json, os as _os, re as _re

_LOGOS_PATH = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "logos.json")
LOGOS = _json.load(open(_LOGOS_PATH, encoding="utf-8")) if _os.path.exists(_LOGOS_PATH) else {}


def logo_for(src, up):
    """src — путь к логотипу относительно страницы; up — '../' до корня site.
    Возвращает (путь к нормализованному логотипу, цвет фона) или исходный путь и None."""
    key = _re.sub(r"^(\.\./)+", "", src)
    hit = LOGOS.get(key)
    if not hit:
        return src, None
    return up + hit["src"], hit["bg"]


def _count_pages():
    site = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "site")
    n = 0
    for root, dirs, files in _os.walk(site):
        rel = _os.path.relpath(root, site)
        if rel.split(_os.sep)[0] in ("wp-content", "_ext", "_preview", AUTHOR["slug"], "popup"):
            dirs[:] = []
            continue
        n += "index.html" in files
    return n


AUTHOR["stats"] = [(k, str(_count_pages()) if k == "Cikkek" and v.strip() == "—" else v) for k, v in AUTHOR["stats"]]

"""Перестраивает страницу обзора казино в новый формат.

Использование:
  python3 tools/build_review.py ice-casino

Читает исходник из backup-original/reviews/<slug>/index.html,
пишет результат в site/reviews/<slug>/index.html.
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug = sys.argv[1]
UP = "../../"  # до корня site
SRC = os.path.join(ROOT, "backup-original", "reviews", slug, "index.html")
DST = os.path.join(ROOT, "site", "reviews", slug, "index.html")

t = open(SRC, encoding="utf-8").read()


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


# ── Данные из исходной разметки ──
start = t.find('<div class="review-logo-card">')
end = t.find('<div class="faq-section')
old = t[start:end]

name = clean(re.search(r"<h1>(.*?)</h1>", old, re.S).group(1))
logo = re.search(r'<img class="review-logo" src="([^"]+)"', old).group(1)
play = re.search(r'class="btn-play-sm"|href="([^"]+)" class="btn-play-sm"', old)
play = re.search(r'<a href="([^"]+)" class="btn-play-sm"', old).group(1)
main_bonus = clean(re.search(r'<div class="bonus-line">(.*?)</div>', old, re.S).group(1))
stars = len(re.findall(r"<svg", re.search(r'item__first_rate">(.*?)</div>', old, re.S).group(1)))

facts = []
for lab, val in re.findall(r'<span class="info-label">(.*?)</span>\s*<span class="info-value">(.*?)</span>\s*</div>', old, re.S):
    lab = clean(lab)
    if "check-icon" in val:
        val = "yes"
    else:
        val = clean(val) or "—"
    facts.append((lab, val))

currencies = re.findall(r'<span class="currency-pill">(.*?)</span>', old)

shots = re.search(r'<div class="screenshots-section">.*?</div>\s*</div>\s*</div>', old, re.S)
shots = shots.group(0) if shots else ""

bonuses = []
for row in re.findall(r"<tr>(.*?)</tr>", old.split("<tbody>")[1] if "<tbody>" in old else "", re.S):
    tds = re.findall(r"<td>(.*?)</td>", row, re.S)
    href = re.search(r'href="([^"]+)"', row)
    if len(tds) >= 2:
        bonuses.append((clean(tds[0]), clean(tds[1]), href.group(1) if href else play))

def items(cls):
    out = []
    for raw in re.findall(r'<div class="%s__item">(.*?)</div>' % cls, old, re.S):
        txt = clean(raw)
        if ":" in txt:
            head, body = txt.split(":", 1)
            out.append((head.strip(), body.strip()))
        else:
            out.append((txt, ""))
    return out

pros, cons = items("pluses"), items("minuses")

mod = re.search(r'article:modified_time" content="(\d{4})-(\d{2})-(\d{2})', t)
checked = f"{mod.group(1)}.{mod.group(2)}.{mod.group(3)}." if mod else ""

min_dep = next((v for l, v in facts if "befizetés" in l.lower()), "—")

# Общая оценка — по звёздам с исходной страницы
overall = f"{stars:.1f}"
verdict = "Kiváló" if stars >= 5 else "Nagyon jó" if stars >= 4 else "Jó"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_data import AUTHOR as _A, logo_for
AUTHOR = dict(_A, photo=("../../" + _A["photo"]) if _A["photo"] else "")
logo, logo_bg = logo_for(logo, "../../")

# Отзывы игроков: ЗАГЛУШКИ, заменить реальными отзывами (только вывод, без формы).
USER_REVIEWS = [
    {"name": "Felhasználó neve", "date": "2026.05.01.", "rating": 5,
     "text": "Itt jelenik meg a játékos véleménye a kaszinóról. A blokk csak megjeleníti a véleményeket, hozzászólni nem lehet."},
    {"name": "Felhasználó neve", "date": "2026.04.18.", "rating": 4,
     "text": "Második minta vélemény. Hosszabb szöveg esetén a kártya magassága automatikusan igazodik a tartalomhoz."},
    {"name": "Felhasználó neve", "date": "2026.04.02.", "rating": 3,
     "text": "Harmadik minta vélemény."},
]

# ── Иконки ──
I = {
    "check": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10.5l3.2 3.2L15 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "cross": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 6l8 8M14 6l-8 8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5l8-3z" fill="currentColor"/><path d="M8.5 12l2.4 2.4L15.5 9.8" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "play": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4l10 6-10 6z" fill="currentColor"/></svg>',
    "gift": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11h16v10H4zM2 7h20v4H2zM12 7v14M12 7c-2-4-6-4-6-1.5S10 7 12 7zm0 0c2-4 6-4 6-1.5S14 7 12 7z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg>',
}
FACT_ICON = {
    "tulajdonos": '<path d="M3 21h18M5 21V7l7-4 7 4v14M9 21v-5h6v5M9 10h.01M15 10h.01" />',
    "alapított": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "kivonási": '<path d="M12 2v14M6 10l6 6 6-6M4 21h16"/>',
    "nyelvek": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    "befizetés": '<rect x="2" y="6" width="20" height="13" rx="2"/><path d="M2 10h20M6 15h4"/>',
    "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
    "pénznem": '<circle cx="12" cy="12" r="9"/><path d="M15 9.5c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1.3 1.6 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.5M12 6v2M12 16v2"/>',
}


def fact_icon(label):
    key = next((k for k in FACT_ICON if k in label.lower()), "befizetés")
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{FACT_ICON[key]}</svg>'


e = html.escape

# ── Новая разметка ──
def initials(n):
    return "".join(w[0] for w in n.split()[:2]).upper()

def avatar(person, cls):
    if person.get("photo"):
        return f'<img class="{cls}" src="{UP}{person["photo"]}" alt="{e(person["name"])}">'
    return f'<span class="{cls} {cls}--empty">{initials(person["name"])}</span>'

def star_row(n):
    return "".join(f'<span class="rv-star{" is-on" if i < n else ""}">★</span>' for i in range(5))

hero = f'''
<section class="rv-hero">
  <div class="rv-hero__main">
    <div class="rv-hero__head">
      <a href="{play}" class="rv-hero__logo brand-logo" style="background:{logo_bg or '#f3f5f8'}" target="_blank" rel="nofollow"><img src="{logo}" alt="{e(name)}"></a>
      <div class="rv-hero__title">
        <h1>{e(name)} értékelés</h1>
        <div class="rv-hero__meta">
          <span class="rv-badge rv-badge--ok">{I["shield"]} Ellenőrzött kaszinó</span>
          <a href="{UP}{AUTHOR["slug"]}/index.html" class="rv-byline">{avatar(AUTHOR, "rv-byline__ava")}<span>Szerző: <b>{e(AUTHOR["name"])}</b></span></a>
          {f'<span class="rv-hero__date">Utoljára ellenőrizve: {checked}</span>' if checked else ''}
        </div>
      </div>
      <div class="rv-score">
        <div class="rv-score__num">{overall}</div>
        <div class="rv-score__txt"><b>{verdict}</b><span>Szakértői értékelés 5-ből</span><span class="rv-stars">{star_row(stars)}</span></div>
      </div>
    </div>
    <div class="rv-hero__pc">
      <div class="rv-hero__col">
        <div class="rv-hero__coltitle">Ami tetszik</div>
        <ul class="rv-list rv-list--pro">{"".join(f'<li><i>{I["check"]}</i>{e(h)}</li>' for h, _ in pros[:3])}</ul>
      </div>
      <div class="rv-hero__col">
        <div class="rv-hero__coltitle">Ami nem tetszik</div>
        <ul class="rv-list rv-list--con">{"".join(f'<li><i>{I["cross"]}</i>{e(h)}</li>' for h, _ in cons[:3])}</ul>
      </div>
    </div>
  </div>
  <aside class="rv-offer">
    <div class="rv-offer__label">{I["gift"]} Legjobb bónusz</div>
    <div class="rv-offer__value">{e(main_bonus)}</div>
    <dl class="rv-offer__terms">
      <div><dt>Típus</dt><dd>{e(bonuses[0][1]) if bonuses else "Üdvözlő bónusz"}</dd></div>
      <div><dt>Min. befizetés</dt><dd>{e(min_dep)}</dd></div>
    </dl>
    <a href="{play}" class="rv-btn rv-btn--lg" target="_blank" rel="nofollow">{I["play"]} Bónusz igénylése</a>
    <p class="rv-offer__note">18+ | Felelős játék. Az általános szerződési feltételek érvényesek.</p>
  </aside>
</section>
'''

nav_items = [("tenyek", "Gyors tények"), ("bonuszok", "Bónuszok"), ("elonyok", "Előnyök és hátrányok")]
if shots:
    nav_items.append(("kepek", "Képernyőképek"))
if USER_REVIEWS:
    nav_items.append(("velemenyek", "Vélemények"))
nav_items.append(("gyik", "GYIK"))
nav = f'''
<nav class="rv-nav" aria-label="Tartalom">
  <div class="rv-nav__links">{"".join(f'<a href="#{a}">{l}</a>' for a, l in nav_items)}</div>
  <a href="{play}" class="rv-btn rv-btn--sm" target="_blank" rel="nofollow">Játssz most</a>
</nav>
'''

def fact_val(lab, val):
    if val == "yes":
        return f'<span class="rv-yes">{I["check"]} Igen</span>'
    return e(val)

cur_html = ""
if currencies:
    chips = "".join("<span>%s</span>" % e(c) for c in currencies)  # все валюты, без «+N»
    cur_html = ('<div class="rv-fact"><span class="rv-fact__ico">%s</span><span class="rv-fact__lab">Pénznemek</span>'
                '<span class="rv-fact__val"><span class="rv-chips">%s</span></span></div>') % (fact_icon("pénznem"), chips)

facts_html = f'''
<section class="rv-card" id="tenyek">
  <h2 class="rv-h2">Gyors tények</h2>
  <div class="rv-facts">
    {"".join(f'<div class="rv-fact"><span class="rv-fact__ico">{fact_icon(l)}</span><span class="rv-fact__lab">{e(l)}</span><span class="rv-fact__val">{fact_val(l, v)}</span></div>' for l, v in facts)}
    {cur_html}
  </div>
</section>
'''

BONUS_VISIBLE = 5  # главный бонус (2 клетки) + 4 плитки = ровно 2 ряда по 3


def bonus_tile(b, i):
    offer, kind, href = b
    cls = "rv-bt" + (" rv-bt--main" if i == 0 else "") + (" rv-bt--more" if i >= BONUS_VISIBLE else "")
    return (f'<a href="{href}" class="{cls}" target="_blank" rel="nofollow">'
            f'<span class="rv-bt__kind">{e(kind)}</span>'
            f'<span class="rv-bt__offer">{e(offer)}</span>'
            f'<span class="rv-bt__go">Megnézem <i>→</i></span></a>')


bonus_html = ""
if bonuses:
    more = len(bonuses) - BONUS_VISIBLE
    more_btn = (f'<button type="button" class="rv-bt-more" onclick="this.parentNode.classList.add(&quot;is-open&quot;);this.remove()">'
                f'Mutass még {more} bónuszt</button>') if more > 0 else ""
    bonus_html = f'''
<section class="rv-card rv-bonuses" id="bonuszok">
  <h2 class="rv-h2">{e(name)} bónuszok</h2>
  <div class="rv-bt-grid">{"".join(bonus_tile(b, i) for i, b in enumerate(bonuses))}</div>
  {more_btn}
</section>
'''

def pc_items(lst, kind):
    ico = I["check"] if kind == "pro" else I["cross"]
    return "".join(f'<li><i>{ico}</i><div><b>{e(h)}</b>{f"<p>{e(d)}</p>" if d else ""}</div></li>' for h, d in lst)

pc_html = f'''
<section class="rv-card" id="elonyok">
  <h2 class="rv-h2">Előnyök és hátrányok</h2>
  <div class="rv-pc">
    <div class="rv-pc__col rv-pc__col--pro"><div class="rv-pc__title">Előnyök</div><ul>{pc_items(pros, "pro")}</ul></div>
    <div class="rv-pc__col rv-pc__col--con"><div class="rv-pc__title">Hátrányok</div><ul>{pc_items(cons, "con")}</ul></div>
  </div>
</section>
'''

reviews_html = ""
if USER_REVIEWS:
    avg = sum(r["rating"] for r in USER_REVIEWS) / len(USER_REVIEWS)
    dist = "".join(
        f'<div class="rv-ur-dist__row"><span>{n}★</span><div class="rv-sc__bar"><i style="width:{sum(1 for r in USER_REVIEWS if r["rating"] == n) / len(USER_REVIEWS) * 100:.0f}%"></i></div>'
        f'<em>{sum(1 for r in USER_REVIEWS if r["rating"] == n)}</em></div>' for n in range(5, 0, -1))
    cards = "".join(
        f'<article class="rv-ur"><div class="rv-ur__head">{avatar(r, "rv-ur__ava")}'
        f'<div class="rv-ur__who"><b>{e(r["name"])}</b><span>{e(r["date"])}</span></div>'
        f'<span class="rv-stars">{star_row(r["rating"])}</span></div>'
        f'<p class="rv-ur__text">{e(r["text"])}</p></article>' for r in USER_REVIEWS)
    reviews_html = f'''
<section class="rv-card" id="velemenyek">
  <!-- ВНИМАНИЕ: отзывы — заглушки, заменить реальными -->
  <h2 class="rv-h2">Játékosok véleménye</h2>
  <div class="rv-ur-sum">
    <div class="rv-ur-sum__avg"><b>{avg:.1f}</b><span class="rv-stars">{star_row(round(avg))}</span><em>{len(USER_REVIEWS)} vélemény alapján</em></div>
    <div class="rv-ur-dist">{dist}</div>
  </div>
  <div class="rv-ur-list">{cards}</div>
</section>
'''

author_html = f'''
<section class="rv-card rv-author" id="szerzo">
  <!-- ВНИМАНИЕ: данные автора — заглушки -->
  {avatar(AUTHOR, "rv-author__ava")}
  <div class="rv-author__body">
    <span class="rv-author__kicker">Az értékelést írta</span>
    <a class="rv-author__name" href="{UP}{AUTHOR["slug"]}/index.html">{e(AUTHOR["name"])}</a>
    <div class="rv-author__role">{e(AUTHOR["role"])}</div>
    <p class="rv-author__bio">{e(AUTHOR["bio"])}</p>
    <div class="rv-author__stats">{"".join(f"<div><b>{e(v)}</b><span>{e(k)}</span></div>" for k, v in AUTHOR["stats"])}</div>
    <a class="rv-author__more" href="{UP}{AUTHOR["slug"]}/index.html">A szerző oldala és összes cikke →</a>
  </div>
</section>
'''

shots_html = f'<section class="rv-card rv-shots" id="kepek">{shots}</section>' if shots else ""

# Исходный фрагмент открывал <div class="hero-card">, который закрывается после FAQ.
# Новый фрагмент открывает свою обёртку для FAQ, чтобы баланс тегов сохранился.
new = hero + nav + facts_html + bonus_html + pc_html + shots_html + reviews_html + author_html + '\n<div class="rv-card rv-faq">\n'

out = t[:start] + new + t[end:]
css = '<link rel="stylesheet" href="../../wp-content/themes/theme/assets/css/review.css">'
out = out.replace('assets/css/main.css">', 'assets/css/main.css">\n    ' + css, 1)
# тема оформления — последним файлом стилей
if "assets/css/theme.css" not in out:
    out = out.replace("</head>", '    <link rel="stylesheet" href="' + "../../" + 'wp-content/themes/theme/assets/css/theme.css">\n</head>', 1)
open(DST, "w", encoding="utf-8").write(out)
import build_header  # новая шапка (строка доверия, кнопка, логотипы в меню)
build_header.patch(DST)
print("ok", slug, "| bonuses:", len(bonuses), "| pros/cons:", len(pros), len(cons), "| facts:", len(facts))

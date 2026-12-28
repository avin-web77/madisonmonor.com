"""Прототип нового обзора казино: светлый фон, боковая колонка
(карточка казино, отзывы, другие казино), информация блоками.

Использование:
  python3 tools/build_review.py ice-casino && python3 tools/build_review_v2.py ice-casino --index
  (без --index пишет v2.html для предпросмотра)

Читает backup-original/reviews/<slug>/index.html,
пишет site/reviews/<slug>/v2.html (основную страницу не трогает).
"""
import html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_data import AUTHOR, logo_for
import build_author

slug = sys.argv[1]
UP = "../../"
SRC = os.path.join(ROOT, "backup-original", "reviews", slug, "index.html")
TPL = os.path.join(ROOT, "site", "reviews", slug, "index.html")  # с новой шапкой и подвалом
DST = os.path.join(ROOT, "site", "reviews", slug, "index.html" if "--index" in sys.argv else "v2.html")
e = html.escape


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


# ── Данные из исходной страницы ──
src = open(SRC, encoding="utf-8").read()
old = src[src.find('<div class="review-logo-card">'):src.find('<div class="faq-section')]

name = clean(re.search(r"<h1>(.*?)</h1>", old, re.S).group(1))
logo_src = re.search(r'<img class="review-logo" src="([^"]+)"', old).group(1)
play = re.search(r'<a href="([^"]+)" class="btn-play-sm"', old).group(1)
main_bonus = clean(re.search(r'<div class="bonus-line">(.*?)</div>', old, re.S).group(1))
stars = len(re.findall(r"<svg", re.search(r'item__first_rate">(.*?)</div>', old, re.S).group(1)))

facts = {}
for lab, val in re.findall(r'<span class="info-label">(.*?)</span>\s*<span class="info-value">(.*?)</span>\s*</div>', old, re.S):
    facts[clean(lab)] = "yes" if "check-icon" in val else (clean(val) or "—")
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
        head, _, body = txt.partition(":")
        out.append((head.strip(), body.strip()))
    return out


pros, cons = items("pluses"), items("minuses")
mod = re.search(r'article:modified_time" content="(\d{4})-(\d{2})-(\d{2})', src)
checked = f"{mod.group(1)}.{mod.group(2)}.{mod.group(3)}." if mod else ""
logo, logo_bg = logo_for(logo_src, UP)
logo_bg = logo_bg or "#f3f5f8"


def fact(*keys):
    for k, v in facts.items():
        if any(x in k.lower() for x in keys):
            return v
    return "—"


owner, founded = fact("tulajdonos"), fact("alapít")
if not re.fullmatch(r"\d{4}", founded.strip()):
    founded = "—"  # в исходных данных бывает ссылка вместо года
limit, min_dep = fact("kivonási"), fact("befizetés")
chat = fact("chat")
langs = [x.strip() for x in fact("nyelv").split(",") if x.strip() and x.strip() != "—"]

# Отзывы игроков: ЗАГЛУШКИ (в рабочей версии — из админки)
USER_REVIEWS = [
    {"name": "Felhasználó neve", "date": "2026.05.01.", "rating": 5,
     "text": "Itt jelenik meg a játékos véleménye a kaszinóról."},
    {"name": "Felhasználó neve", "date": "2026.04.18.", "rating": 4,
     "text": "Második minta vélemény. Hosszabb szöveg esetén a kártya magassága igazodik a tartalomhoz."},
    {"name": "Felhasználó neve", "date": "2026.04.02.", "rating": 3,
     "text": "Harmadik minta vélemény."},
]

# Другие казино — в порядке витрины на главной
home = open(os.path.join(ROOT, "site", "index.html"), encoding="utf-8").read()
order = []
for s in re.findall(r'reviews/([a-z0-9-]+)/index\.html', home[home.find('ct-list'):]):
    if s not in order:
        order.append(s)
allc = {c["slug"]: c for c in build_author.reviews()}
others = [allc[s] for s in order if s in allc and s != slug] + \
         [c for s, c in allc.items() if s not in order and s != slug]


# ── Разметка ──
def star_row(n):
    return "".join(f'<span class="r2-star{" is-on" if i < n else ""}">★</span>' for i in range(5))


def initials(n):
    return "".join(w[0] for w in n.split()[:2]).upper()


PLAY = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4l10 6-10 6z" fill="currentColor"/></svg>'
author_url = f"{UP}{AUTHOR['slug']}/index.html"

# Карточка казино (слева сверху)
bonus_rows = "".join(
    f'<div class="r2-cbon"><span>{e(k)}</span><b>{e(o)}</b></div>' for o, k, _ in bonuses[:3])
avg = sum(r["rating"] for r in USER_REVIEWS) / len(USER_REVIEWS) if USER_REVIEWS else 0
card = f'''
<aside class="r2-card">
  <a class="r2-card__logo" href="{play}" target="_blank" rel="nofollow" style="background:{logo_bg}"><img src="{logo}" alt="{e(name)}"></a>
  <div class="r2-card__name">{e(name)}</div>
  <div class="r2-card__bons">{bonus_rows}</div>
  <a class="r2-play r2-play--lg" href="{play}" target="_blank" rel="nofollow">Játssz most!</a>
  <p class="r2-card__note">18+ | Az általános szerződési feltételek érvényesek.</p>
  <div class="r2-card__rates">
    <div><span>Szakértői értékelés</span><b>{stars:.1f}<small>/5</small></b></div>
    {f'<div><span>Játékosok szerint</span><b>{avg:.1f}<small>/5</small></b></div>' if USER_REVIEWS else ''}
  </div>
</aside>'''

# Боковая колонка: отзывы и другие казино
side_reviews = ""
if USER_REVIEWS:
    dist = "".join(
        f'<div class="r2-dist__row"><span>{n}</span><i><s style="width:{sum(r["rating"] == n for r in USER_REVIEWS) / len(USER_REVIEWS) * 100:.0f}%"></s></i></div>'
        for n in range(5, 0, -1))
    cards = "".join(
        f'<article class="r2-ur"><div class="r2-ur__head"><span class="r2-ur__ava">{initials(r["name"])}</span>'
        f'<div><b>{e(r["name"])}</b><em>{e(r["date"])}</em></div><span class="r2-stars">{star_row(r["rating"])}</span></div>'
        f'<p>{e(r["text"])}</p></article>' for r in USER_REVIEWS)
    side_reviews = f'''
  <section class="r2-box" id="velemenyek">
    <!-- ВНИМАНИЕ: отзывы — заглушки -->
    <h2 class="r2-side__h">Játékosok véleménye</h2>
    <div class="r2-ursum">
      <div class="r2-ursum__avg"><b>{avg:.1f}</b><span class="r2-stars">{star_row(round(avg))}</span><em>{len(USER_REVIEWS)} vélemény</em></div>
      <div class="r2-dist">{dist}</div>
    </div>
    {cards}
  </section>'''

pop = "".join(
    f'<a class="r2-pop" href="{UP}reviews/{c["slug"]}/index.html">'
    f'{"<span class=r2-tag>Kedvencünk</span>" if i == 0 else ""}'
    f'<span class="r2-pop__logo" style="background:{c["bg"]}"><img src="{UP}{c["logo"]}" alt=""></span>'
    f'<span class="r2-pop__body"><b>{e(c["name"])}</b><span>{e(c["offer"])}</span></span>'
    f'<span class="r2-pop__score">★ {e(c["score"])}</span></a>' for i, c in enumerate(others[:8]))

side = f'''
<div class="r2-side">
  {side_reviews}
  <section class="r2-popwrap">
    <h2 class="r2-side__h">Legnépszerűbb kaszinók</h2>
    {pop}
    <a class="r2-allbtn" href="{UP}osszes-online-kaszino/index.html">Összes kaszinó →</a>
  </section>
</div>'''

# Основная колонка
yes = lambda v: "Igen" if v == "yes" else v
stats = [("Értékelés", f"{stars:.1f}/5"), ("Alapítva", founded), ("Min. befizetés", min_dep), ("Élő chat", yes(chat))]
stats = [(k, v) for k, v in stats if v and v != "—"]
head = f'''
<div class="r2-head">
  <h1>{e(name)} értékelés</h1>
  <p class="r2-meta">Frissítve: {checked} · <a href="{author_url}">{e(AUTHOR["name"])}</a></p>
  <div class="r2-stats">{"".join(f'<div><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in stats)}</div>
</div>'''

pc = f'''
<section class="r2-sec" id="elonyok">
  <div class="r2-pc">
    <div class="r2-pc__col r2-pc__col--pro"><h2>Előnyök</h2><ul>{"".join(f'<li><b>{e(h)}</b>{f"<span>{e(d)}</span>" if d else ""}</li>' for h, d in pros)}</ul></div>
    <div class="r2-pc__col r2-pc__col--con"><h2>Hátrányok</h2><ul>{"".join(f'<li><b>{e(h)}</b>{f"<span>{e(d)}</span>" if d else ""}</li>' for h, d in cons)}</ul></div>
  </div>
</section>'''

kinds = []
for _, k, _ in bonuses:
    if k not in kinds and k.lower() != "ellenőrzés után":
        kinds.append(k)
info = f'''
<section class="r2-sec" id="tenyek">
  <h2 class="r2-h2">Kaszinó infó</h2>
  <div class="r2-info">
    <dl class="r2-kv">
      <div><dt>Név</dt><dd>{e(name)}</dd></div>
      <div><dt>Tulajdonos</dt><dd>{e(owner)}</dd></div>
      <div><dt>Alapítva</dt><dd>{e(founded)}</dd></div>
      <div><dt>Élő chat</dt><dd>{"<i class=r2-ok>✓</i> Igen" if chat == "yes" else e(chat)}</dd></div>
    </dl>
    <div class="r2-chipsets">
      {f'<div><span class="r2-lab">Bónusz típusok</span><div class="r2-chips r2-chips--warm">{"".join(f"<span>{e(k)}</span>" for k in kinds)}</div></div>' if kinds else ''}
      <div><span class="r2-lab">Nyelvek</span><div class="r2-chips">{"".join(f"<span>{e(x)}</span>" for x in langs)}</div></div>
    </div>
  </div>
</section>'''

pay = f'''
<section class="r2-sec" id="fizetes">
  <h2 class="r2-h2">Fizetés</h2>
  <div class="r2-info">
    <div class="r2-big">
      {f'<div><span>Minimális befizetés</span><b>{e(min_dep)}</b></div>' if min_dep != "—" else ''}
      {f'<div><span>Kivonási limit</span><b>{e(limit)}</b></div>' if limit != "—" else ''}
    </div>
    <div class="r2-chipsets"><div><span class="r2-lab">Pénznemek</span><div class="r2-chips r2-chips--cool">{"".join(f"<span>{e(c)}</span>" for c in currencies)}</div></div></div>
  </div>
</section>'''

VISIBLE = 4
brows = "".join(
    f'<div class="r2-bon{" r2-bon--more" if i >= VISIBLE else ""}"><span class="r2-bon__kind">{e(k)}</span>'
    f'<b class="r2-bon__offer">{e(o)}</b><a class="r2-play" href="{h}" target="_blank" rel="nofollow">Megszerzem</a></div>'
    for i, (o, k, h) in enumerate(bonuses[1:]))
more = len(bonuses) - 1 - VISIBLE
bon = f'''
<section class="r2-sec" id="bonuszok">
  <h2 class="r2-h2">{e(name)} bónuszok</h2>
  <div class="r2-feat" style="--bg:{logo_bg}">
    <span class="r2-feat__logo"><img src="{logo}" alt=""></span>
    <div class="r2-feat__body"><span>Legjobb ajánlat</span><b>{e(main_bonus)}</b></div>
    <a class="r2-play r2-play--lg" href="{play}" target="_blank" rel="nofollow">Irány a bónusz</a>
  </div>
  <div class="r2-bons">{brows}</div>
  {f'<button type="button" class="r2-more" onclick="this.previousElementSibling.classList.add(&quot;is-open&quot;);this.remove()">Mutass még {more} bónuszt</button>' if more > 0 else ''}
</section>''' if bonuses else ""

shots_html = f'<section class="r2-sec r2-shots" id="kepek"><h2 class="r2-h2">Képernyőképek</h2>{shots}</section>' if shots else ""

author = f'''
<section class="r2-author">
  <span class="r2-author__ava">{initials(AUTHOR["name"])}</span>
  <div>
    <span class="r2-lab">Az értékelést írta</span>
    <a class="r2-author__name" href="{author_url}">{e(AUTHOR["name"])}</a>
    <p>{e(AUTHOR["bio"])}</p>
    <a class="r2-author__more" href="{author_url}">A szerző oldala →</a>
  </div>
</section>'''

# Текст статьи (от копирайтера): content/reviews/<slug>.html — оформляется как в категориях
text_html = ""
TXT = os.path.join(ROOT, "content", "reviews", slug + ".html")
if os.path.exists(TXT):
    import build_prose, build_header
    body = build_prose.transform(open(TXT, encoding="utf-8").read(), build_header.casino_logos(), UP)
    text_html = f'<div class="ct-prose r2-prose" id="ertekeles">{body}</div>'

main = head + pc + info + pay + bon + text_html + shots_html

# ── Сборка страницы ──
t = open(TPL, encoding="utf-8").read()
a = t.find('<section class="rv-hero">')
if a < 0:
    sys.exit("сначала запустите build_review.py " + slug)
faq_a = t.find('<div class="faq-section')
b = t.find('<div class="rv-card rv-faq">')
# конец FAQ: закрывающие теги перед <div class="invisible">
inv = t.find('<div class="invisible">', faq_a)
tail = t[faq_a:inv]
# tail = faq-section … </div>(faq-section) </div>(rv-faq) </div>(content-card)
last = tail.rstrip().rfind("</div>")
faq_block = tail[:last]
faq_block = faq_block[:faq_block.rstrip().rfind("</div>")]  # без закрытия rv-faq

new = (f'<div class="r2">{card}<main class="r2-main">{main}'
       f'<section class="r2-sec r2-faq">{faq_block}</section>{author}</main>{side}</div>\n')
out = t[:a] + new + tail[last:] + t[inv:]

css = f'<link rel="stylesheet" href="{UP}wp-content/themes/theme/assets/css/review-v2.css">'
out = out.replace("</head>", "    " + css + "\n</head>", 1)
out = re.sub(r'<body([^>]*)>', lambda m: '<body class="r2-page">' if 'class=' not in m.group(1) else m.group(0).replace('class="', 'class="r2-page ', 1), out, count=1)
open(DST, "w", encoding="utf-8").write(out)
print("ok", DST, "| others:", len(others), "| bonuses:", len(bonuses))

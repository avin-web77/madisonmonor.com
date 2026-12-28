"""Перестраивает категорийную страницу (подборка казино + статья) в новый формат.

Использование:
  python3 tools/build_category.py legalis-online-kaszinok
  python3 tools/build_category.py no-deposit-casino-bonus/25-euro-no-deposit-bonus
  python3 tools/build_category.py .            (главная)

Исходник: backup-original/<путь>/index.html (создаётся из site/ при первом запуске).
Результат: site/<путь>/index.html
"""
import html, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from site_data import AUTHOR as _A, logo_for

page = sys.argv[1].strip("/")
SRC = os.path.normpath(os.path.join(ROOT, "backup-original", page, "index.html"))
DST = os.path.normpath(os.path.join(ROOT, "site", page, "index.html"))
if not os.path.exists(SRC):
    os.makedirs(os.path.dirname(SRC), exist_ok=True)
    shutil.copy(DST, SRC)

depth = 0 if page in ("", ".") else page.count("/") + 1
UP = "../" * depth
AUTHOR = dict(_A, photo=(UP + _A["photo"]) if _A["photo"] else "")
VISIBLE_ROWS = 10

t = open(SRC, encoding="utf-8").read()
e = html.escape


def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def slugify(s):
    s = clean(s).lower()
    tr = str.maketrans("áéíóöőúüű", "aeiooouuu")
    s = re.sub(r"[^a-z0-9]+", "-", s.translate(tr)).strip("-")
    return s[:60] or "szakasz"


# ── Границы контента ──
start = t.find('<div class="hero-card content-card">')
end_marker = '<div class="invisible"></div>'
end = t.find(end_marker, start) + len(end_marker)
body = t[start:end]

h1 = clean(re.search(r"<h1>(.*?)</h1>", body, re.S).group(1))
after_h1 = body[body.find("</h1>") + 5:]

# Вступление — абзацы до первого <h2> / <style>
cut = min(x for x in (after_h1.find("<h2"), after_h1.find("<style")) if x != -1)
intro_ps = re.findall(r"<p[^>]*>.*?</p>", after_h1[:cut], re.S)
rest = after_h1[cut:]

# Заголовок подборки
m = re.match(r"\s*<h2>(.*?)</h2>", rest, re.S)
list_title = clean(m.group(1)) if m else "A legjobb kaszinók"
if m:
    rest = rest[m.end():]

# ── Казино из топ-3 и таблицы ──
casinos = []
for card in re.findall(r'<div class="casino-card">(.*?)class="review-link">', rest, re.S):
    casinos.append(card)
rows = re.findall(r'<div class="casino-row">(.*?)class="review-sub">', rest, re.S)


def parse(block):
    name = clean(re.search(r'href="[^"]*reviews/[^"]*"[^>]*>(.*?)</a>', block, re.S).group(1))
    review = re.search(r'href="([^"]*reviews/[^"]*)"', block).group(1)
    play = re.search(r"""href=['"](/play/[^'"]+)['"]""", block).group(1)
    logo = re.search(r'<img[^>]*src="([^"]+)"', block, re.S).group(1)
    bonus = re.search(r'class="(?:bonus-value|casino-col casino-col--bonus bonus-cell)">(.*?)</div>', block, re.S)
    stars_block = re.search(r'class="stars"[^>]*>(.*?)</(?:div|span)>\s*(?:</div>|<a|\s)', block, re.S)
    stars = len(re.findall(r"<svg", stars_block.group(1))) if stars_block else 5
    logo, logo_bg = logo_for(logo, UP)
    return {"name": name, "review": review, "play": play, "logo": logo, "logo_bg": logo_bg or "#f3f5f8",
            "bonus": clean(bonus.group(1)) if bonus else "", "stars": min(stars, 5)}


casinos = [parse(c) for c in casinos] + [parse(r) for r in rows]

# ── Статья ──
table_end = rest.rfind('class="review-sub"')
table_end = rest.find("<style", table_end) if table_end != -1 else 0
faq_start = rest.find('<div class="faq-section')
article = rest[table_end:faq_start]
faq = rest[faq_start:]
# faq заканчивается закрытием hero-card и пустой колонкой — отрезаем их
faq = faq[:faq.rfind("</div>", 0, faq.rfind(end_marker))]

article = re.sub(r"<style>.*?</style>", "", article, flags=re.S)


# Плюсы/минусы
def items(cls, src):
    return [clean(x) for x in re.findall(r'<div class="%s__item">(.*?)</div>' % cls, src, re.S)]


pm = re.search(r'<div class="plus-minus">.*?</div>\s*</div>\s*</div>\s*</div>', article, re.S)
pros = items("pluses", pm.group(0)) if pm else []
cons = items("minuses", pm.group(0)) if pm else []

ICON = {
    "check": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 10.5l3.2 3.2L15 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "cross": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 6l8 8M14 6l-8 8" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5l8-3z" fill="currentColor"/><path d="M8.5 12l2.4 2.4L15.5 9.8" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "play": '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4l10 6-10 6z" fill="currentColor"/></svg>',
    "trophy": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4h8v5a4 4 0 0 1-8 0V4zM8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13v4M8 20h8M9 17h6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M12 7v5l3 2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "list": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
}


def stars_html(n):
    return '<span class="rv-stars">' + "".join(
        f'<span class="rv-star{" is-on" if i < n else ""}">★</span>' for i in range(5)) + "</span>"


def avatar(person, cls):
    if person.get("photo"):
        return f'<img class="{cls}" src="{UP}{person["photo"]}" alt="{e(person["name"])}">'
    ini = "".join(w[0] for w in person["name"].split()[:2]).upper()
    return f'<span class="{cls} {cls}--empty">{ini}</span>'


pc_html = ""
if pros or cons:
    li = lambda lst, ic: "".join(f"<li><i>{ICON[ic]}</i><div><b>{e(x)}</b></div></li>" for x in lst)
    pc_html = f'''
<div class="rv-pc ct-pc">
  <div class="rv-pc__col rv-pc__col--pro"><div class="rv-pc__title">Előnyök</div><ul>{li(pros, "check")}</ul></div>
  <div class="rv-pc__col rv-pc__col--con"><div class="rv-pc__title">Hátrányok</div><ul>{li(cons, "cross")}</ul></div>
</div>'''
if pm:
    # блок плюсов/минусов мог быть обёрнут лишним закрывающим тегом; заменяем ровно найденный фрагмент
    article = article.replace(pm.group(0), pc_html, 1)

# Заголовки h2: id для оглавления; «Következtetés» и всё после него — в блок вывода
toc = []


def h2_rep(m):
    title = clean(m.group(1))
    sid = slugify(title)
    toc.append((sid, title))
    return f'<h2 id="{sid}">{m.group(1)}</h2>'


article = re.sub(r"<h2>(.*?)</h2>", h2_rep, article, flags=re.S)

concl = re.search(r'<h2 id="[^"]*">\s*Következtetés\s*</h2>', article)
if concl:
    head, tail = article[:concl.start()], article[concl.end():]
    article = (head + '<section class="ct-concl" id="kovetkeztetes">'
               f'<div class="ct-concl__head">{avatar(AUTHOR, "ct-concl__ava")}<div><span>A szerző összegzése</span>'
               f'<h2>Következtetés</h2></div></div>{tail}</section>')

# h3 с названием казино → полоса бренда
by_name = {c["name"].lower(): c for c in casinos}


def h3_rep(m):
    title = clean(m.group(1))
    c = by_name.get(title.lower()) or by_name.get((title + " casino").lower())
    if not c:
        return m.group(0)
    return (m.group(0) +
            f'<div class="ct-strip"><a href="{c["play"]}" class="ct-strip__logo brand-logo" style="background:{c["logo_bg"]}" target="_blank" rel="nofollow"><img src="{c["logo"]}" alt="{e(c["name"])}"></a>'
            f'<div class="ct-strip__info">{stars_html(c["stars"])}<span>{e(c["bonus"])}</span></div>'
            f'<a href="{c["review"]}" class="ct-strip__rev">Értékelés</a>'
            f'<a href="{c["play"]}" class="rv-btn rv-btn--sm" target="_blank" rel="nofollow">Játssz most</a></div>')


article = re.sub(r"<h3>(.*?)</h3>", h3_rep, article, flags=re.S)

# Оставшиеся абзацы вступления идут в начало статьи
article = "".join(intro_ps[1:]) + article

mod = re.search(r'article:modified_time" content="(\d{4})-(\d{2})-(\d{2})', t)
updated = f"{mod.group(1)}.{mod.group(2)}.{mod.group(3)}." if mod else ""


# ── Подборка: одно казино на строку ──
def card(c, i):
    cls = "ct-item"
    if i == 0:
        cls += " ct-item--first"
    if i >= VISIBLE_ROWS:
        cls += " ct-item--more"
    badge = (f'<span class="ct-item__badge">{ICON["trophy"]} Szerkesztő választása</span>' if i == 0 else "")
    return f'''
<div class="{cls}">
  <span class="ct-item__rank">{i + 1}</span>
  <a href="{c["play"]}" class="ct-item__logo brand-logo" style="background:{c["logo_bg"]}" target="_blank" rel="nofollow"><img src="{c["logo"]}" alt="{e(c["name"])}" loading="lazy"></a>
  <div class="ct-item__name">{badge}<a href="{c["review"]}">{e(c["name"])}</a>{stars_html(c["stars"])}</div>
  <div class="ct-item__bonus"><span>Bónusz</span><b>{e(c["bonus"])}</b></div>
  <div class="ct-item__cta">
    <a href="{c["play"]}" class="rv-btn rv-btn--lg" target="_blank" rel="nofollow">{ICON["play"]} Játssz most</a>
    <a href="{c["review"]}" class="ct-item__rev">Értékelés</a>
  </div>
</div>'''


hidden = max(0, len(casinos) - VISIBLE_ROWS)
list_html = f'''
<section class="ct-list" id="top-kaszinok">
  <div class="ct-list__head"><h2>{e(list_title)}</h2><span>{len(casinos)} kaszinó · Frissítve: {updated}</span></div>
  <div class="ct-items">{"".join(card(c, i) for i, c in enumerate(casinos))}</div>
  {f'<button type="button" class="ct-more" onclick="this.closest(&quot;.ct-list&quot;).classList.add(&quot;is-open&quot;);this.remove()">Mutass többet (+{hidden})</button>' if hidden else ""}
</section>'''

hero = f'''
<section class="ct-hero">
  <h1>{e(h1)}</h1>
  <div class="ct-hero__meta">
    <a href="{UP}{AUTHOR["slug"]}/index.html" class="rv-byline">{avatar(AUTHOR, "rv-byline__ava")}<span>Szerző: <b>{e(AUTHOR["name"])}</b></span></a>
    {f'<span class="ct-meta">{ICON["clock"]} Frissítve: {updated}</span>' if updated else ""}
    <span class="ct-meta">{ICON["list"]} {len(casinos)} ellenőrzött kaszinó</span>
    <span class="rv-badge rv-badge--ok">{ICON["shield"]} Független értékelés</span>
  </div>
  {intro_ps[0] if intro_ps else ""}
</section>'''

toc_items = [("top-kaszinok", "Top kaszinók")] + toc + [("gyik", "GYIK")]
side = f'''
<aside class="ct-side">
  <div class="ct-side__in">
    <details class="ct-toc" open>
      <summary>Tartalomjegyzék</summary>
      <ol>{"".join(f'<li><a href="#{a}">{e(l)}</a></li>' for a, l in toc_items)}</ol>
    </details>
    <div class="ct-mini">
      <div class="ct-mini__title">Top 3 kaszinó</div>
      {"".join(f'<a href="{c["play"]}" class="ct-mini__row" target="_blank" rel="nofollow"><b>{i + 1}</b><span class="ct-mini__logo brand-logo" style="background:{c["logo_bg"]}"><img src="{c["logo"]}" alt="{e(c["name"])}"></span><span class="ct-mini__txt"><em>{e(c["name"])}</em><small>{e(c["bonus"])}</small></span></a>' for i, c in enumerate(casinos[:3]))}
    </div>
  </div>
</aside>'''

author_html = f'''
<section class="rv-card rv-author" id="szerzo">
  <!-- ВНИМАНИЕ: данные автора — заглушки (tools/site_data.py) -->
  {avatar(AUTHOR, "rv-author__ava")}
  <div class="rv-author__body">
    <span class="rv-author__kicker">A cikket írta</span>
    <a class="rv-author__name" href="{UP}{AUTHOR["slug"]}/index.html">{e(AUTHOR["name"])}</a>
    <div class="rv-author__role">{e(AUTHOR["role"])}</div>
    <p class="rv-author__bio">{e(AUTHOR["bio"])}</p>
    <div class="rv-author__stats">{"".join(f"<div><b>{e(v)}</b><span>{e(k)}</span></div>" for k, v in AUTHOR["stats"])}</div>
    <a class="rv-author__more" href="{UP}{AUTHOR["slug"]}/index.html">A szerző oldala és összes cikke →</a>
  </div>
</section>'''

script = '''
<script>
(function(){
  var toc=document.querySelector('.ct-toc');
  if(toc&&window.innerWidth<1100) toc.removeAttribute('open');
  var links=[].slice.call(document.querySelectorAll('.ct-toc a'));
  if(!('IntersectionObserver' in window)||!links.length) return;
  var map={};links.forEach(function(a){map[a.getAttribute('href').slice(1)]=a;});
  var io=new IntersectionObserver(function(es){es.forEach(function(en){
    if(en.isIntersecting&&map[en.target.id]){links.forEach(function(l){l.classList.remove('is-active')});map[en.target.id].classList.add('is-active');}
  });},{rootMargin:'-20% 0px -70% 0px'});
  Object.keys(map).forEach(function(id){var el=document.getElementById(id);if(el)io.observe(el);});
})();
</script>'''

new = f'''<div class="ct-page">
{hero}
{list_html}
<div class="ct-body">
  <article class="ct-article">
    <div class="ct-prose">{article}</div>
    <div class="rv-card rv-faq ct-faq">{faq}</div>
    {author_html}
  </article>
  {side}
</div>
</div>{script}'''

out = t[:start] + new + t[end:]
links = (f'<link rel="stylesheet" href="{UP}wp-content/themes/theme/assets/css/review.css">\n    '
         f'<link rel="stylesheet" href="{UP}wp-content/themes/theme/assets/css/category.css">')
out = out.replace('assets/css/main.css">', 'assets/css/main.css">\n    ' + links, 1)
# тема оформления — последним файлом стилей
if "assets/css/theme.css" not in out:
    out = out.replace("</head>", '    <link rel="stylesheet" href="' + UP + 'wp-content/themes/theme/assets/css/theme.css">\n</head>', 1)
open(DST, "w", encoding="utf-8").write(out)
import build_header  # новая шапка (строка доверия, кнопка, логотипы в меню)
build_header.patch(DST)
import build_prose  # оформление текста статьи: разделы, шаги, карточки, таблицы
build_prose.patch(DST)
print("ok", page or "/", "| casinos:", len(casinos), "| h2:", len(toc), "| pros/cons:", len(pros), len(cons),
      "| intro p:", len(intro_ps))

"""Страница «Összes online kaszinó» — каталог всех казино по алфавиту (A–Z) с поиском.
Адрес: site/osszes-online-kaszino/index.html. На неё ведёт кнопка «Top kaszinók» в шапке.

Данные берутся с готовых страниц обзоров, поэтому запускать ПОСЛЕ build_review.py.
Запуск: python3 tools/build_casinos.py
"""
import os, re, glob, html, datetime

import build_author
from build_author import render, e, text, UP
from site_data import AUTHOR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SLUG = "osszes-online-kaszino"
OUT_DIR = os.path.join(SITE, SLUG)
LETTERS = ["0-9"] + [chr(c) for c in range(ord("A"), ord("Z") + 1)]


def letter_of(name):
    ch = name.strip()[:1].upper()
    return "0-9" if ch.isdigit() else ch


def casinos():
    out = []
    for r in build_author.reviews():
        t = open(os.path.join(SITE, "reviews", r["slug"], "index.html"), encoding="utf-8").read()
        play = (re.search(r'class="rv-offer.*?<a href="([^"]+)"', t, re.S)
                or re.search(r'class="r2-card__logo" href="([^"]+)"', t))
        facts = dict((text(k), text(v)) for k, v in re.findall(
            r'class="rv-fact__lab">(.*?)</span>\s*<span class="rv-fact__val">(.*?)</span></div>', t, re.S))
        r["play"] = play.group(1) if play else ""
        r["min"] = facts.get("Minimális befizetés", "")
        out.append(r)
    return sorted(out, key=lambda r: (r["name"][:1].isalpha(), r["name"].lower()))


def tile(r):
    play = (f'<a class="cg-tile__play" href="{e(r["play"])}" target="_blank" rel="nofollow sponsored">Játssz most</a>'
            if r["play"] else "")
    return (f'<article class="cg-tile" data-name="{e(r["name"].lower())}">'
            f'<a class="cg-tile__logo brand-logo" href="{UP}reviews/{r["slug"]}/index.html" style="background:{r["bg"]}">'
            f'<img src="{UP}{r["logo"]}" alt="{e(r["name"])}" loading="lazy"></a>'
            f'<div class="cg-tile__body">'
            f'<div class="cg-tile__head"><a class="cg-tile__name" href="{UP}reviews/{r["slug"]}/index.html">{e(r["name"])}</a>'
            + (f'<span class="cg-tile__score">{e(r["score"])}</span>' if r["score"] else "") + '</div>'
            f'<p class="cg-tile__bonus">{e(r["offer"])}</p>'
            f'</div>'
            f'<div class="cg-tile__btns"><a class="cg-tile__rev" href="{UP}reviews/{r["slug"]}/index.html">Értékelés</a>{play}</div>'
            f'</article>')


def build():
    items = casinos()
    groups = {}
    for r in items:
        groups.setdefault(letter_of(r["name"]), []).append(r)

    index = "".join(
        f'<a href="#betu-{L}" data-l="{L}">{L}</a>' if L in groups else f'<span class="is-off">{L}</span>'
        for L in LETTERS)
    sections = "".join(
        f'<section class="cg-group" id="betu-{L}" data-l="{L}"><h2 class="cg-letter">{L}</h2>'
        f'<div class="cg-grid">{"".join(tile(r) for r in groups[L])}</div></section>'
        for L in LETTERS if L in groups)

    today = datetime.date.today().strftime("%Y.%m.%d.")
    author_url = f'{UP}{AUTHOR["slug"]}/index.html'
    crumbs = f'<div class="breadcrumb"><a href="{UP}index.html">Főoldal</a><span>›</span><span>Összes online kaszinó</span></div>'
    content = f'''<div class="cg-page">
<section class="rv-card cg-hero">
  <h1>Összes online kaszinó</h1>
  <p class="cg-intro">Minden kaszinó, amelyet szakértőnk tesztelt és értékelt, ábécérendben. Kattints a logóra vagy a névre a részletes értékelésért.</p>
  <div class="cg-meta">
    <a class="rv-byline" href="{author_url}">Szerző: <b>{e(AUTHOR["name"])}</b></a>
    <span><b>{len(items)}</b> értékelt kaszinó</span>
    <span>Frissítve: {today}</span>
  </div>
</section>

<div class="cg-tools">
  <label class="cg-search"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
    <input type="search" id="cg-q" placeholder="Keresés kaszinó neve szerint…" autocomplete="off" aria-label="Keresés kaszinó neve szerint"></label>
  <nav class="cg-az" aria-label="Ábécé szerinti ugrás">{index}</nav>
</div>

<div class="cg-list">
{sections}
<p class="cg-empty" hidden>Nincs találat. Próbálj meg egy másik nevet.</p>
</div>

<section class="rv-card au-note cg-note">
  <b>Hogyan válogatunk?</b> Csak olyan kaszinók kerülnek a listára, amelyeket szakértőnk saját befizetéssel és kifizetéssel tesztelt.
  Az oldal partnerlinkeket tartalmazhat. 18+ | Játsszon felelősségteljesen.
</section>
</div>
<script>
(function(){{
  var q=document.getElementById('cg-q'), tiles=[].slice.call(document.querySelectorAll('.cg-tile')),
      groups=[].slice.call(document.querySelectorAll('.cg-group')), empty=document.querySelector('.cg-empty');
  q.addEventListener('input',function(){{
    var v=q.value.trim().toLowerCase(), any=false;
    tiles.forEach(function(t){{var ok=!v||t.dataset.name.indexOf(v)>-1;t.hidden=!ok;}});
    groups.forEach(function(g){{var vis=g.querySelector('.cg-tile:not([hidden])');g.hidden=!vis;if(vis)any=true;}});
    empty.hidden=any;
  }});
}})();
</script>'''

    title = "Összes online kaszinó – teljes lista ábécérendben"
    desc = f"Az összes általunk tesztelt és értékelt online kaszinó ({len(items)}) egy helyen, ábécérendben, bónuszokkal és értékelésekkel."
    schema = {"@context": "https://schema.org", "@type": "ItemList", "name": "Összes online kaszinó",
              "numberOfItems": len(items),
              "itemListElement": [{"@type": "ListItem", "position": i, "name": r["name"],
                                   "url": f"reviews/{r['slug']}/"} for i, r in enumerate(items, 1)]}
    t = render(content, crumbs, title, desc, schema, "casinos.css")
    os.makedirs(OUT_DIR, exist_ok=True)
    open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(t)
    print(f"ok /{SLUG}/ | казино: {len(items)} | букв: {len(groups)}")


if __name__ == "__main__":
    build()

"""Страница автора: site/<AUTHOR['slug']>/index.html (по умолчанию /szerzo/).

Данные автора — tools/site_data.py (AUTHOR). Списки обзоров и статей собираются
с уже готовых страниц сайта, поэтому запускать ПОСЛЕ build_review.py / build_category.py.
Шапка/подвал берутся со страницы legalis-online-kaszinok (та же глубина папок).
Запуск: python3 tools/build_author.py
"""
import os, re, glob, json, html

import site_data
from site_data import AUTHOR

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
TEMPLATE = os.path.join(SITE, "legalis-online-kaszinok", "index.html")
OUT_DIR = os.path.join(SITE, AUTHOR["slug"])
UP = "../"
e = lambda s: html.escape(str(s), quote=True)


_SVG = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{}</svg>'
ICONS = {
    "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
    "cap": '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
    "lang": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 3 2.5 15 0 18M12 3c-2.5 3-2.5 15 0 18"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "Online kaszinók": '<rect x="3" y="4" width="18" height="13" rx="1.5"/><path d="M8 21h8M12 17v4"/>',
    "Bónuszfeltételek": '<rect x="3" y="8" width="18" height="13" rx="1"/><path d="M12 8v13M3 12h18M12 8c-2-4-6-4-6-1.5S10 8 12 8zm0 0c2-4 6-4 6-1.5S14 8 12 8z"/>',
    "Befizetés és kifizetés": '<rect x="2.5" y="6" width="19" height="13" rx="1.5"/><path d="M2.5 10h19M6.5 15h4"/>',
    "Licencek és megbízhatóság": '<path d="M12 3l8 3v6c0 4.5-3.4 8-8 9-4.6-1-8-4.5-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "Kriptokaszinók": '<circle cx="12" cy="12" r="9"/><path d="M9.5 7.5h4a2 2 0 0 1 0 4h-4zm0 4h4.5a2 2 0 0 1 0 4h-4.5zM9.5 6v12M11.5 6v1.5M11.5 16.5V18"/>',
    "Mobil kaszinók": '<rect x="6.5" y="2.5" width="11" height="19" rx="2"/><path d="M11 18.5h2"/>',
    "Sportfogadás": '<circle cx="12" cy="12" r="9"/><path d="M12 7.5l4 3-1.5 4.5h-5L8 10.5zM12 3v4.5M21 10.5l-5 0M3 10.5h5M15 15l2.5 4M9 15l-2.5 4"/>',
    "Felelős játék": '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.3 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/>',
}
ico = lambda k: _SVG.format(ICONS.get(k, ICONS["check"]))


def text(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def reviews():
    out = []
    for p in sorted(glob.glob(os.path.join(SITE, "reviews/*/index.html"))):
        t = open(p, encoding="utf-8").read()
        slug = os.path.basename(os.path.dirname(p))
        h1 = (re.search(r'class="rv-hero__title">\s*<h1>(.*?)</h1>', t, re.S)
              or re.search(r'class="r2-card__name">(.*?)</div>', t, re.S))
        logo = (re.search(r'class="rv-hero__logo brand-logo" style="background:([^"]+)"[^>]*><img src="(?:\.\./)+([^"]+)"', t)
                or re.search(r'class="r2-card__logo"[^>]*style="background:([^"]+)"><img src="(?:\.\./)+([^"]+)"', t))
        score = (re.search(r'class="rv-score__num">([^<]+)<', t)
                 or re.search(r'class="r2-card__rates">\s*<div><span>[^<]*</span><b>([^<]+)<', t))
        offer = (re.search(r'class="rv-offer__value">(.*?)</', t, re.S)
                 or re.search(r'class="r2-feat__body"><span>[^<]*</span><b>(.*?)</b>', t, re.S))
        if not (h1 and logo):
            continue
        name = re.sub(r"\s*értékelés\s*$", "", text(h1.group(1)))
        out.append(dict(slug=slug, name=name, bg=logo.group(1), logo=logo.group(2),
                        score=score.group(1) if score else "", offer=text(offer.group(1)) if offer else ""))
    return out


def articles():
    out = []
    for p in sorted(glob.glob(os.path.join(SITE, "**/index.html"), recursive=True)):
        rel = os.path.relpath(os.path.dirname(p), SITE).replace(os.sep, "/")
        if rel.startswith(("reviews", "wp-content", "_ext", AUTHOR["slug"])):
            continue
        t = open(p, encoding="utf-8").read()
        h1 = re.search(r'class="ct-hero[^"]*".*?<h1[^>]*>(.*?)</h1>', t, re.S)
        if h1:
            out.append(dict(href=("" if rel == "." else rel + "/") + "index.html", title=text(h1.group(1)), home=rel == "."))
    return out


def avatar(cls):
    if AUTHOR.get("photo"):
        return f'<img class="{cls}" src="{UP}{AUTHOR["photo"]}" alt="{e(AUTHOR["name"])}">'
    ini = "".join(w[0] for w in AUTHOR["name"].split()[:2]).upper()
    return f'<span class="{cls} {cls}--empty">{ini}</span>'


def render(content, crumbs, title, desc, schema, css):
    """Оборачивает контент в шапку/подвал шаблонной страницы (глубина 1 папка) и ставит мета-теги."""
    t = open(TEMPLATE, encoding="utf-8").read()
    bc = t.find('<div class="breadcrumb">')
    bc_end = t.find("</script>", bc) + len("</script>")      # крошки + их JSON-LD
    ct = t.find('<div class="ct-page">')
    end = t.find("</script>", t.find("rootMargin", ct)) + len("</script>")
    t = t[:bc] + crumbs + t[bc_end:ct] + content + t[end:]   # обёртка content-col между ними сохраняется
    t = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", t, count=1, flags=re.S)
    t = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(desc), t, count=1)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(title), t, count=1)
    t = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(desc), t, count=1)
    t = re.sub(r'<script type="application/ld\+json" class="aioseo-schema">.*?</script>',
               '<script type="application/ld+json">' + json.dumps(schema, ensure_ascii=False) + '</script>',
               t, count=1, flags=re.S)
    # в меню ничего не подсвечено как текущее
    t = re.sub(r"\s(current-menu-item|current-menu-ancestor|current-menu-parent|current_page_item)", "", t)
    t = t.replace(' aria-current="page"', "")
    t = t.replace('assets/css/category.css">',
                  f'assets/css/category.css">\n    <link rel="stylesheet" href="{UP}wp-content/themes/theme/assets/css/{css}">', 1)
    return t


def build():
    rv, arts = reviews(), articles()
    stats = []
    for k, v in AUTHOR["stats"]:
        if v.strip() in ("—", "-", ""):
            v = {"Tesztelt kaszinók": str(len(rv)), "Cikkek": str(len(rv) + len(arts))}.get(k, v)
        stats.append((k, v))

    socials = "".join(f'<a class="au-social" href="{e(u)}" rel="me noopener" target="_blank">{e(n)}</a>'
                      for n, u in AUTHOR.get("socials", []) if u)
    about = "".join(f"<p>{e(p)}</p>" for p in AUTHOR.get("about", []))
    meta = []
    if AUTHOR.get("country"): meta.append(("pin", AUTHOR["country"]))
    if AUTHOR.get("education"): meta.append(("cap", AUTHOR["education"]))
    if AUTHOR.get("languages"): meta.append(("lang", ", ".join(AUTHOR["languages"])))
    meta_html = "".join(f'<span>{ico(k)}{e(v)}</span>' for k, v in meta)
    if AUTHOR.get("languages"):
        stats.append(("Nyelv", str(len(AUTHOR["languages"]))))
    stats_html = "".join(f"<div><b>{e(v)}</b><span>{e(k)}</span></div>" for k, v in stats)
    checks = "".join(f"<li>{ico('check')}{e(c)}</li>" for c in AUTHOR.get("checklist", []))
    exp = "".join(f'<div class="au-x">{ico(n)}<b>{e(n)}</b><p>{e(d)}</p></div>' for n, d in AUTHOR.get("expertise", []))
    steps = "".join(f'<div class="au-step"><span class="au-step__n">{i}</span><b>{e(h)}</b><p>{e(tx)}</p></div>'
                    for i, (h, tx) in enumerate(AUTHOR.get("method", []), 1))

    rv_cards = "".join(
        f'<a class="au-rv" href="{UP}reviews/{r["slug"]}/index.html">'
        f'<span class="au-rv__logo brand-logo" style="background:{r["bg"]}"><img src="{UP}{r["logo"]}" alt="{e(r["name"])}" loading="lazy"></span>'
        f'<span class="au-rv__body"><b>{e(r["name"])}</b><small>{e(r["offer"])}</small></span>'
        + (f'<span class="au-rv__score">{e(r["score"])}</span>' if r["score"] else "") + '</a>'
        for r in rv)
    art_list = "".join(f'<li><a href="{UP}{a["href"]}">{e(a["title"])}<i>→</i></a></li>' for a in arts)

    crumbs = f'<div class="breadcrumb"><a href="{UP}index.html">Főoldal</a><span>›</span><span>{e(AUTHOR["name"])}</span></div>'
    content = f'''<div class="au-page">
<section class="rv-card au-hero">
  <div class="au-hero__top">
    {avatar("au-hero__ava")}
    <div class="au-hero__body">
      <span class="au-kicker">Szerző</span>
      <h1>{e(AUTHOR["name"])}</h1>
      <div class="au-role">{e(AUTHOR["role"])}</div>
      <p class="au-bio">{e(AUTHOR["bio"])}</p>
      <div class="au-meta">{meta_html}</div>
      {f'<div class="au-socials">{socials}</div>' if socials else ''}
    </div>
  </div>
  <div class="au-stats">{stats_html}</div>
</section>

<section class="rv-card au-about" id="rolam">
  <div class="au-about__text">
    <h2 class="rv-h2">Rólam</h2>
    <div class="au-prose">{about}</div>
  </div>
  {f'<aside class="au-check"><span class="au-check__title">Minden kaszinónál ellenőrzöm</span><ul>{checks}</ul></aside>' if checks else ''}
</section>

<section class="rv-card" id="szakteruletek">
  <h2 class="rv-h2">Szakterületek</h2>
  <div class="au-xs">{exp}</div>
</section>

<section class="rv-card" id="modszer">
  <h2 class="rv-h2">Hogyan tesztelek egy kaszinót</h2>
  <div class="au-steps">{steps}</div>
</section>

<section class="rv-card" id="ertekelesek">
  <h2 class="rv-h2">Kaszinó-értékelések <span class="au-count">{len(rv)}</span></h2>
  <div class="au-rvs">{rv_cards}</div>
</section>

<section class="rv-card" id="cikkek">
  <h2 class="rv-h2">Cikkek <span class="au-count">{len(arts)}</span></h2>
  <ul class="au-arts">{art_list}</ul>
</section>

<section class="rv-card au-note">
  <b>Szerkesztési elvek.</b> Az értékelések függetlenek: a sorrendet és a pontszámokat a tesztelés eredménye határozza meg.
  Az oldal partnerlinkeket tartalmazhat. 18+ | Játsszon felelősségteljesen.
</section>
</div>'''

    title = f'{AUTHOR["name"]} – {AUTHOR["role"]}'
    desc = f'{AUTHOR["name"]}: {AUTHOR["bio"]}'[:160]
    person = {"@context": "https://schema.org", "@type": "Person", "name": AUTHOR["name"],
              "jobTitle": AUTHOR["role"], "description": AUTHOR["bio"],
              "knowsAbout": [n for n, _ in AUTHOR.get("expertise", [])], "knowsLanguage": AUTHOR.get("languages", []),
              "sameAs": [u for _, u in AUTHOR.get("socials", []) if u.startswith("http")]}
    t = render(content, crumbs, title, desc, person, "author.css")
    os.makedirs(OUT_DIR, exist_ok=True)
    open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8").write(t)
    print(f"ok /{AUTHOR['slug']}/ | обзоров: {len(rv)} | статей: {len(arts)}")


if __name__ == "__main__":
    build()

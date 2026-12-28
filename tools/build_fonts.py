"""Сравнение «спокойных» шрифтовых пар (без капса и постерной подачи).
Создаёт font-<name>.css, превью-страницы и site/_preview/index.html.
Запуск: python3 tools/build_fonts.py
"""
import os, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
CSS = os.path.join(SITE, "wp-content/themes/theme/assets/css")
PAGES = ["reviews/ice-casino", "legalis-online-kaszinok"]


def gf(*fams):
    return "https://fonts.googleapis.com/css2?" + "&".join("family=" + f for f in fams) + "&display=swap"


SERIF = 'Georgia, "Times New Roman", serif'
SANS = '"Helvetica Neue", Arial, sans-serif'

# name, название, описание, import, заголовки, вес, текст/подписи, вес подписей, масштаб, межстрочный
FONTS = [
    ("sourceserif", "Source Serif + Source Sans", "журнальная классика",
     gf("Source+Serif+4:opsz,wght@8..60,600;8..60,700", "Source+Sans+3:wght@400;500;600;700"),
     f'"Source Serif 4", {SERIF}', 700, f'"Source Sans 3", {SANS}', 600, .86, 1.15),
    ("newsreader", "Newsreader + Public Sans", "газетная подача",
     gf("Newsreader:opsz,wght@6..72,600;6..72,700", "Public+Sans:wght@400;500;600;700"),
     f'"Newsreader", {SERIF}', 600, f'"Public Sans", {SANS}', 600, .9, 1.12),
    ("plex", "IBM Plex Serif + IBM Plex Sans", "строго и технично",
     gf("IBM+Plex+Serif:wght@600;700", "IBM+Plex+Sans:wght@400;500;600;700"),
     f'"IBM Plex Serif", {SERIF}', 600, f'"IBM Plex Sans", {SANS}', 600, .8, 1.18),
    ("lora", "Lora + Karla", "тёплый, «человеческий»",
     gf("Lora:wght@600;700", "Karla:wght@400;500;600;700"),
     f'"Lora", {SERIF}', 700, f'"Karla", {SANS}', 700, .82, 1.18),
    ("merriweather", "Merriweather + Merriweather Sans", "плотный, как у новостных порталов",
     gf("Merriweather:wght@700;900", "Merriweather+Sans:wght@400;500;600;700"),
     f'"Merriweather", {SERIF}', 900, f'"Merriweather Sans", {SANS}', 600, .74, 1.2),
    ("franklin", "Libre Franklin", "американская новостная (без засечек)",
     gf("Libre+Franklin:wght@400;500;600;700;800"),
     f'"Libre Franklin", {SANS}', 800, f'"Libre Franklin", {SANS}', 600, .8, 1.12),
    ("worksans", "Work Sans", "простой гротеск без засечек",
     gf("Work+Sans:wght@400;500;600;700"),
     f'"Work Sans", {SANS}', 700, f'"Work Sans", {SANS}', 600, .8, 1.12),
    ("system", "Системный шрифт", "SF / Segoe — как у большинства обычных сайтов",
     None,
     f'-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, {SANS}', 700,
     f'-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, {SANS}', 600, .8, 1.12),
]

# Заголовки, меню, кнопки — обычный регистр, без разрядки и без точки на конце.
CALM = """
/* спокойная типографика: обычный регистр вместо капса */
.ct-hero h1, .rv-hero__title h1, .rv-h2, .ct-list__head h2, .ct-prose h2, .ct-prose h3,
.faq-title, .rv-faq .faq-title, .rv-shots .screenshots-title, .rv-author__name, .rv-pc__title,
.rv-offer__value, .rv-bt__offer, .ct-prose .ct-concl h2, .rv-score__num,
header nav a, .hd-cta, .rv-btn, .btn-play, .btn-play-lg, .rv-bt-more, .ct-more, .rv-nav__links a,
.breadcrumb, .footer-col h4, footer h4, .ct-toc summary, .ct-mini__title, .rv-author__kicker,
.ct-item__badge, .rv-bl-more, .rv-bt__go, .ct-item__rev {
   text-transform: none !important;
   letter-spacing: 0 !important;
}
.rv-h2::after, .ct-list__head h2::after, .rv-faq .faq-title::after, .rv-shots .screenshots-title::after { content: none !important; }
/* маленькие метки остаются капсом, но тоньше и без широкой разрядки */
.rv-hero__coltitle, .rv-offer__label, .ct-item__bonus span, .rv-bt__kind, .ct-concl__head span, .rv-fact__lab {
   letter-spacing: .04em !important;
   font-weight: 600 !important;
}
.ct-hero h1, .rv-hero__title h1 { letter-spacing: -.01em !important; }
"""


def write_css():
    for n, t, desc, imp, d, dw, b, lw, hs, lh in FONTS:
        with open(os.path.join(CSS, f"font-{n}.css"), "w") as f:
            f.write(f'/* Шрифты «{t}» — {desc}. Подключать после font-poster.css */\n')
            if imp:
                f.write(f'@import url("{imp}");\n')
            f.write(f""":root {{
   --ed-display: {d};
   --ed-display-w: {dw};
   --ed-display-s: 100%;
   --ed-display-ls: 0;
   --ed-mono: {b};
   --ed-label-w: {lw};
   --ed-label-s: 100%;
   --ed-label-ls: 0;
   --ed-body: {b};
   --ed-hs: {hs};
   --ed-lh: {lh};
}}
{CALM}""")


def write_previews():
    for p in PAGES:
        d = os.path.join(SITE, p)
        for old in glob.glob(os.path.join(d, "_preview-*.html")):
            os.remove(old)
        src = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        up = "../" * (p.count("/") + 1)
        for n, *_ in FONTS:
            link = f'    <link rel="stylesheet" href="{up}wp-content/themes/theme/assets/css/font-{n}.css">\n'
            open(os.path.join(d, f"_preview-font-{n}.html"), "w", encoding="utf-8").write(
                src.replace("</head>", link + "</head>", 1))
        open(os.path.join(d, "_preview-base.html"), "w", encoding="utf-8").write(src)


def row(anchor, title, sub, file):
    return (f'<section id="{anchor}"><h2>{title} <small>{sub}</small></h2><div class="pair">'
            f'<div class="fr"><iframe src="../reviews/ice-casino/{file}" scrolling="no"></iframe></div>'
            f'<div class="fr"><iframe src="../legalis-online-kaszinok/{file}" class="cat" scrolling="no"></iframe></div>'
            f'<div class="fr"><iframe src="../legalis-online-kaszinok/{file}" class="txt" scrolling="no"></iframe></div>'
            f'</div></section>')


def write_index():
    rows = [row("font-poster", "0. Сейчас: Archivo сжатый капсом + Inter", "для сравнения", "_preview-base.html")]
    chips = ['<a href="#font-poster">0. Сейчас</a>']
    for i, (n, t, desc, *_r) in enumerate(FONTS, 1):
        rows.append(row(f"font-{n}", f"{i}. {t}", f"{desc} · font-{n}.css", f"_preview-font-{n}.html"))
        chips.append(f'<a href="#font-{n}">{i}. {t}</a>')
    html = f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Шрифты — сравнение</title>
<style>
body{{margin:0;padding:24px;background:#2a2a2a;font:15px -apple-system,sans-serif;color:#eee}}
h1{{margin:0 0 6px;font-size:22px}} p{{margin:0 0 14px;color:#aaa}}
.nav{{position:sticky;top:0;background:#2a2a2a;padding:10px 0;z-index:2;margin-bottom:18px;display:flex;flex-wrap:wrap;gap:8px}}
.nav a{{color:#eee;text-decoration:none;background:#3a3a3a;padding:6px 10px;border-radius:20px;font-size:13px}}
section{{margin-bottom:30px;scroll-margin-top:70px}} h2{{font-size:17px;margin:0 0 8px}}
h2 small{{color:#888;font-weight:400;font-size:12px;margin-left:6px}}
.pair{{display:flex;gap:12px}}
.fr{{width:470px;height:300px;overflow:hidden;border-radius:6px;background:#fff;flex:none}}
.fr iframe{{width:1440px;height:920px;border:0;transform:scale(.326);transform-origin:0 0}}
.fr iframe.cat{{height:1400px;transform:scale(.326) translateY(-560px)}}
.fr iframe.txt{{height:3200px;transform:scale(.326) translateY(-1880px)}}
</style></head><body>
<h1>Шрифты — сравнение</h1>
<p>Во всех новых вариантах заголовки, меню и кнопки в обычном регистре, без точки в конце. Слева — обзор, в центре — витрина, справа — текст статьи.</p>
<div class="nav">{''.join(chips)}</div>
{''.join(rows)}
</body></html>"""
    os.makedirs(os.path.join(SITE, "_preview"), exist_ok=True)
    open(os.path.join(SITE, "_preview/index.html"), "w", encoding="utf-8").write(html)


if __name__ == "__main__":
    write_css()
    write_previews()
    write_index()
    print("ok:", len(FONTS), "вариантов")

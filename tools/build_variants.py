"""Варианты светлого фона (bg-*.css) и шрифтов (font-*.css) + страница сравнения site/_preview/index.html.
Запуск: python3 tools/build_variants.py   (повторный запуск безопасен)
"""
import os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
CSS = os.path.join(SITE, "wp-content/themes/theme/assets/css")
PAGES = ["reviews/ice-casino", "legalis-online-kaszinok"]

# name, title, paper, card, inset, line, line-strong, soft-2, star-off, row-alt
BGS = [
    ("cream", "Кремовый (сейчас)", "#EEEAE2", "#F7F4EE", "#E7E2D8", "#D9D3C7", "#BDB5A6", "#DCD6CA", "#CFC8BB", "#F2EEE7"),
    ("white", "Почти белый", "#F4F4F2", "#FFFFFF", "#ECECE8", "#E0E0DA", "#C4C4BC", "#E2E2DC", "#D2D2CA", "#F8F8F6"),
    ("ice", "Ледяной бирюзовый", "#E3F1F1", "#F5FBFB", "#D5E9E9", "#C3DCDC", "#9FC3C3", "#CDE3E3", "#B8D3D3", "#ECF6F6"),
    ("mint", "Мятный", "#E6EFEC", "#F6FAF9", "#DAE6E2", "#CADAD5", "#A9C0B9", "#D2E0DB", "#BFD0CA", "#EEF5F3"),
    ("cool", "Холодный серый", "#E8ECEF", "#F8FAFB", "#DEE3E7", "#D0D7DC", "#B3BCC3", "#D7DDE2", "#C5CDD3", "#F0F3F5"),
    ("sand", "Песочный", "#F1E9DC", "#FCF8F1", "#E8DECD", "#DED2BE", "#C6B79F", "#E2D6C3", "#D3C6B0", "#F6F0E6"),
    ("stone", "Каменный", "#E4E2DE", "#F3F2EF", "#DAD7D2", "#CCC8C1", "#B0AAA1", "#D3CFC8", "#C2BDB5", "#ECEAE6"),
]

def gf(*fams):
    return "https://fonts.googleapis.com/css2?" + "&".join("family=" + f for f in fams) + "&display=swap"

# name, title, import, display, d-weight, d-stretch, d-ls, label, l-weight, l-stretch, l-ls, body, scale
FONTS = [
    ("poster", "Archivo сжатый + Inter (сейчас)", None,
     '"Archivo"', 800, "72%", "-.005em", '"Archivo"', 700, "90%", ".04em", '"Inter"', 1),
    ("anton", "Anton + JetBrains Mono (было)", gf("Anton", "JetBrains+Mono:wght@500;700", "Inter:wght@400;500;600;700"),
     '"Anton"', 400, "100%", ".01em", '"JetBrains Mono"', 700, "100%", ".02em", '"Inter"', .85),
    ("oswald", "Oswald + Inter", gf("Oswald:wght@500;600;700", "Inter:wght@400;500;600;700"),
     '"Oswald"', 700, "100%", "0", '"Oswald"', 600, "100%", ".05em", '"Inter"', .95),
    ("barlow", "Barlow Condensed + Barlow", gf("Barlow+Condensed:wght@600;700;800", "Barlow:wght@400;500;600;700"),
     '"Barlow Condensed"', 800, "100%", "0", '"Barlow Condensed"', 700, "100%", ".06em", '"Barlow"', 1.08),
    ("shoulders", "Big Shoulders + IBM Plex Sans", gf("Big+Shoulders+Display:wght@700;900", "Big+Shoulders+Text:wght@700;800", "IBM+Plex+Sans:wght@400;500;600;700"),
     '"Big Shoulders Display"', 900, "100%", ".005em", '"Big Shoulders Text"', 800, "100%", ".06em", '"IBM Plex Sans"', 1.1),
    ("bricolage", "Bricolage Grotesque", gf("Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800"),
     '"Bricolage Grotesque"', 800, "75%", "-.01em", '"Bricolage Grotesque"', 700, "85%", ".04em", '"Bricolage Grotesque"', 1),
    ("space", "Space Grotesk + Space Mono", gf("Space+Grotesk:wght@400;500;600;700", "Space+Mono:wght@400;700"),
     '"Space Grotesk"', 700, "100%", "-.02em", '"Space Mono"', 700, "100%", ".02em", '"Space Grotesk"', .8),
    ("unbounded", "Unbounded + Manrope (широкий)", gf("Unbounded:wght@700;800", "Manrope:wght@400;500;600;700;800"),
     '"Unbounded"', 800, "100%", "-.01em", '"Manrope"', 800, "100%", ".05em", '"Manrope"', .66),
]

LH = {"unbounded": 1.15, "space": 1.05, "bricolage": 1.02}


def write_css():
    for n, t, paper, card, inset, line, ls, s2, star, alt in BGS:
        with open(os.path.join(CSS, f"bg-{n}.css"), "w") as f:
            f.write(f"""/* Фон «{t}» для темы Editorial */
:root {{
   --ed-paper: {paper};
   --ed-card: {card};
   --ed-inset: {inset};
   --ed-line: {line};
   --rv-line-strong: {ls};
   --rv-soft-2: {s2};
   --rv-star-off: {star};
   --rv-row-alt: {alt};
   --rv-nav-bg: {card}F2;
}}
""")
    for n, t, imp, d, dw, ds, dls, l, lw, lsx, lls, b, hs in FONTS:
        if n == "poster":
            continue  # это font-poster.css, уже подключён в theme.css
        with open(os.path.join(CSS, f"font-{n}.css"), "w") as f:
            f.write(f"""/* Шрифты «{t}» — подключать после font-poster.css */
@import url("{imp}");
:root {{
   --ed-display: {d}, "Arial Narrow", sans-serif;
   --ed-display-w: {dw};
   --ed-display-s: {ds};
   --ed-display-ls: {dls};
   --ed-mono: {l}, "Helvetica Neue", Arial, sans-serif;
   --ed-label-w: {lw};
   --ed-label-s: {lsx};
   --ed-label-ls: {lls};
   --ed-body: {b}, "Helvetica Neue", Arial, sans-serif;
   --ed-hs: {hs};
   --ed-lh: {LH.get(n, 1)};
}}
""")


def write_previews():
    for p in PAGES:
        d = os.path.join(SITE, p)
        for old in glob.glob(os.path.join(d, "_preview-*.html")):
            os.remove(old)
        src = open(os.path.join(d, "index.html"), encoding="utf-8").read()
        up = "../" * p.count("/") + "../"
        variants = [("bg", n) for n, *_ in BGS] + [("font", n) for n, *_ in FONTS if n != "poster"]
        for kind, n in variants:
            link = f'    <link rel="stylesheet" href="{up}wp-content/themes/theme/assets/css/{kind}-{n}.css">\n'
            html = src.replace("</head>", link + "</head>", 1)
            open(os.path.join(d, f"_preview-{kind}-{n}.html"), "w", encoding="utf-8").write(html)
        open(os.path.join(d, "_preview-base.html"), "w", encoding="utf-8").write(src)


def row(anchor, title, sub, file, swatch):
    return (f'<section id="{anchor}"><h2>{swatch}{title} <small>{sub}</small></h2><div class="pair">'
            f'<div class="fr"><iframe src="../reviews/ice-casino/{file}" scrolling="no"></iframe></div>'
            f'<div class="fr"><iframe src="../legalis-online-kaszinok/{file}" class="cat" scrolling="no"></iframe></div>'
            f'</div></section>')


def write_index():
    bg_rows, font_rows, chips_bg, chips_font = [], [], [], []
    for i, (n, t, paper, card, *_r) in enumerate(BGS, 1):
        sw = f'<i style="background:linear-gradient(90deg,{paper} 50%,{card} 50%)"></i>'
        file = "_preview-base.html" if n == "cream" else f"_preview-bg-{n}.html"
        bg_rows.append(row(f"bg-{n}", f"{i}. {t}", f"фон {paper} · карточки {card} · bg-{n}.css", file, sw))
        chips_bg.append(f'<a href="#bg-{n}">{sw}{t}</a>')
    for i, (n, t, *_r) in enumerate(FONTS, 1):
        file = "_preview-base.html" if n == "poster" else f"_preview-font-{n}.html"
        css = "font-poster.css" if n == "poster" else f"font-{n}.css"
        font_rows.append(row(f"font-{n}", f"{i}. {t}", css, file, ""))
        chips_font.append(f'<a href="#font-{n}">{t}</a>')
    html = f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Фон и шрифты — сравнение</title>
<style>
body{{margin:0;padding:24px;background:#2a2a2a;font:15px -apple-system,sans-serif;color:#eee}}
h1{{margin:0 0 6px;font-size:22px}} p{{margin:0 0 14px;color:#aaa}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:6px}}
.nav{{position:sticky;top:0;background:#2a2a2a;padding:10px 0;z-index:2;margin-bottom:18px}}
.nav b{{display:inline-block;width:70px;color:#888;font-size:12px;font-weight:600;text-transform:uppercase}}
.chips a{{display:inline-flex;align-items:center;gap:6px;color:#eee;text-decoration:none;background:#3a3a3a;padding:6px 10px;border-radius:20px;font-size:13px}}
.chips i,h2 i{{width:14px;height:14px;border-radius:50%;display:inline-block;border:1px solid #666}}
.group{{font-size:13px;text-transform:uppercase;letter-spacing:.08em;color:#6FD6D8;margin:30px 0 14px;border-top:1px solid #444;padding-top:16px}}
section{{margin-bottom:28px;scroll-margin-top:110px}} h2{{font-size:17px;margin:0 0 8px;display:flex;align-items:center;gap:8px}}
h2 small{{color:#888;font-weight:400;font-size:12px}}
.pair{{display:flex;gap:12px}}
.fr{{width:648px;height:315px;overflow:hidden;border-radius:6px;background:#fff;flex:none}}
.fr iframe{{width:1440px;height:700px;border:0;transform:scale(.45);transform-origin:0 0}}
.fr iframe.cat{{height:1100px;transform:scale(.45) translateY(-520px)}}
</style></head><body>
<h1>Фон и шрифты — сравнение (акцент: бирюзовый #0F8B8D)</h1>
<p>Слева — карточка обзора, справа — витрина. В блоке «Фон» шрифт текущий, в блоке «Шрифты» фон кремовый.</p>
<div class="nav"><div class="chips"><b>Фон</b>{''.join(chips_bg)}</div><div class="chips"><b>Шрифты</b>{''.join(chips_font)}</div></div>
<div class="group">Светлый фон</div>
{''.join(bg_rows)}
<div class="group">Шрифты</div>
{''.join(font_rows)}
</body></html>"""
    os.makedirs(os.path.join(SITE, "_preview"), exist_ok=True)
    open(os.path.join(SITE, "_preview/index.html"), "w", encoding="utf-8").write(html)


if __name__ == "__main__":
    write_css()
    write_previews()
    write_index()
    print("ok:", len(BGS), "фонов,", len(FONTS), "шрифтов")

"""Новая шапка сайта: кнопка «Top kaszinók», мини-логотипы
в подменю казино, компактный режим при прокрутке.

Запуск: python3 tools/build_header.py            — все страницы site/
        python3 tools/build_header.py <путь>     — одна страница (путь к index.html)
Повторный запуск безопасен: уже обработанная шапка пропускается.
build_review.py / build_category.py вызывают patch() сами после сборки страницы.
"""
import os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
MARK = "<!--hd2-->"

TOP_STRIP = MARK  # строка доверия убрана по просьбе; метка нужна, чтобы не патчить шапку дважды

CTA = ('<div class="hd-actions"><a class="hd-cta" href="{up}osszes-online-kaszino/index.html">'
       'Top kaszinók <span aria-hidden="true">→</span></a>')

SCRIPT = ('<script>' + MARK + '(function(){var h=document.querySelector("header");if(!h)return;'
          'function f(){h.classList.toggle("is-scrolled",window.scrollY>40)}'
          'f();window.addEventListener("scroll",f,{passive:true})})();</script>')


BRAND = "Kaszinóoldal"
LOGO_DARK = "wp-content/uploads/logos/kaszinooldal-logo-dark.png"    # белый текст — для тёмной шапки/подвала
LOGO_LIGHT = "wp-content/uploads/logos/kaszinooldal-logo-light.png"  # тёмный текст — для белого мобильного меню


def brand(t, up):
    """Логотип в шапке, мобильном меню и подвале + иконки вкладки. Повторный запуск безопасен."""
    img = re.compile(r'<img src="[^"]*"\s*alt="[^"]*" class="logo_img"[^>]*>')
    found = list(img.finditer(t))
    for i, m in reversed(list(enumerate(found))):
        src = LOGO_DARK if i == 0 else LOGO_LIGHT
        new = f'<img src="{up}{src}" alt="{BRAND}" class="logo_img" width="1024" height="208">'
        t = t[:m.start()] + new + t[m.end():]
    # иконки вкладки
    t = re.sub(r'<link rel="icon" href="[^"]*" sizes="32x32" />', f'<link rel="icon" href="{up}wp-content/uploads/logos/favicon-32.png" sizes="32x32" />', t)
    t = re.sub(r'<link rel="icon" href="[^"]*" sizes="192x192" />', f'<link rel="icon" href="{up}wp-content/uploads/logos/favicon-192.png" sizes="192x192" />', t)
    t = re.sub(r'<link rel="apple-touch-icon" href="[^"]*" />', f'<link rel="apple-touch-icon" href="{up}wp-content/uploads/logos/favicon-180.png" />', t)
    # подвал: логотип + копирайт
    t = re.sub(r'<p class="footer-copy">.*?</p>|<div class="footer-bottom">.*?</div><!--/fb-->',
               f'<div class="footer-bottom"><a href="{up}index.html" class="footer-logo"><img src="{up}{LOGO_DARK}" alt="{BRAND}" width="1024" height="208" loading="lazy"></a>'
               f'<p class="footer-copy">Copyright © 2026 {BRAND} Magyarország. Minden jog fenntartva.<br>18+ | Játsszon felelősségteljesen.</p></div><!--/fb-->',
               t, count=1, flags=re.S)
    # кнопка «Top kaszinók» ведёт на каталог всех казино
    t = re.sub(r'<a class="hd-cta" href="[^"]*">', f'<a class="hd-cta" href="{up}osszes-online-kaszino/index.html">', t)
    return t


def casino_logos():
    """slug обзора -> (путь к логотипу от корня site, цвет фона)."""
    out = {}
    for p in glob.glob(os.path.join(SITE, "reviews/*/index.html")):
        slug = os.path.basename(os.path.dirname(p))
        t = open(p, encoding="utf-8").read()
        m = re.search(r'class="rv-hero__logo brand-logo" style="background:([^"]+)"[^>]*><img src="(?:\.\./)+([^"]+)"', t)
        m = m or re.search(r'class="r2-card__logo"[^>]*style="background:([^"]+)"><img src="(?:\.\./)+([^"]+)"', t)
        if m:
            out[slug] = (m.group(2), m.group(1))
    return out


def patch(path, logos=None, n_casinos=19):
    t = open(path, encoding="utf-8").read()
    if "<header>" not in t:
        return False
    rel = os.path.relpath(os.path.dirname(path), SITE)
    up = "" if rel == "." else "../" * (rel.count("/") + 1)
    t = brand(t, up)
    if MARK in t:
        open(path, "w", encoding="utf-8").write(t)
        return True
    logos = casino_logos() if logos is None else logos

    t = t.replace("<header>", "<header>" + TOP_STRIP, 1)
    t = t.replace('<div style="display:flex;align-items:center;gap:8px;">', CTA.format(up=up), 1)

    # мини-логотипы в подменю «Online kaszinó» (ссылки на обзоры)
    head_end = t.find("</header>")
    head, rest = t[:head_end], t[head_end:]

    def add_logo(m):
        href, current, label = m.group(1), m.group(2), m.group(3)
        target = os.path.normpath(os.path.join(rel, href)).replace(os.sep, "/")
        hit = re.match(r"reviews/([^/]+)/index\.html$", target)
        if not hit or hit.group(1) not in logos:
            return m.group(0)
        src, bg = logos[hit.group(1)]
        return (f'<a href="{href}" class="hd-casino"{current}><span class="hd-casino__logo" style="background:{bg}">'
                f'<img src="{up}{src}" alt="" loading="lazy"></span>{label}</a>')

    head = re.sub(r'<a href="([^"#]+)"((?: aria-current="page")?)>([^<]+)</a>', add_logo, head)
    t = head + rest
    t = t.replace("</body>", SCRIPT + "\n</body>", 1)
    open(path, "w", encoding="utf-8").write(t)
    return True


if __name__ == "__main__":
    logos = casino_logos()
    if len(sys.argv) > 1:
        paths = [os.path.abspath(sys.argv[1])]
    else:
        paths = [p for p in glob.glob(os.path.join(SITE, "**/index.html"), recursive=True)
                 if "/wp-content/" not in p and "/_ext/" not in p]
    done = sum(patch(p, logos) for p in sorted(paths))
    print(f"шапка обновлена: {done} из {len(paths)} страниц, логотипов казино: {len(logos)}")

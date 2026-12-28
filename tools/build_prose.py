"""Оформляет текст статей на категориях и главной: разделы-карточки,
шаги, карточки-перечисления, таблицы с логотипами, советы.
Тексты не меняются, только разметка вокруг них.

Использование:
  python3 tools/build_prose.py            — все страницы с .ct-prose
  python3 tools/build_prose.py <файл>     — одна страница
Идемпотентно: уже обработанные страницы пропускаются.
"""
import glob, html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_header

MARK = "<!--prose2-->"
OPEN = '<div class="ct-prose">'


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def block_end(s, start, tag="div"):
    """Индекс сразу после закрывающего тега блока, открытого в s[start]."""
    depth, i = 0, start
    rx = re.compile(r"<(/?)%s\b[^>]*>" % tag)
    for m in rx.finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    return len(s)


def top_level_h2(s):
    """Позиции <h2 на верхнем уровне (вне вложенных div/section/table)."""
    out, depth = [], 0
    for m in re.finditer(r"<(/?)(div|section|table|ul|ol|h2)\b[^>]*>", s):
        close, tag = m.group(1), m.group(2)
        if tag == "h2":
            if not close and depth == 0:
                out.append(m.start())
            continue
        depth += -1 if close else 1
    return out


# ── Списки ──
DASH = re.compile(r"^(?P<t>[^<]{3,70}?)\s+[—–-]\s+(?P<r>.+)$", re.S)
STRONG = re.compile(r"^\s*<(strong|b)>(?P<t>.*?)</\1>\s*(?P<r>.*)$", re.S)


def feat_li(inner):
    m = STRONG.match(inner)
    if m and text(m.group("r")):
        rest = re.sub(r"^[—–:-]\s*", "", m.group("r").strip())
        return f'<li><b>{m.group("t").strip()}</b><span>{rest}</span></li>'
    m = DASH.match(inner.strip())
    if m:
        t = m.group("t").strip()
        return f'<li><b>{t[0].upper() + t[1:]}</b><span>{m.group("r").strip()}</span></li>'
    return None


def do_ul(m):
    attrs, body = m.group(1), m.group(2)
    if "class=" in attrs:
        return m.group(0)
    items = [x for x in re.findall(r"<li[^>]*>(.*?)</li>", body, re.S) if text(x)]
    if not items:
        return m.group(0)
    feats = [feat_li(x) for x in items]
    if len(items) >= 2 and all(feats):
        return f'<ul class="ct-feats">{"".join(feats)}</ul>'
    lens = [len(text(x)) for x in items]
    if sum(lens) / len(lens) > 140:
        return f'<ul class="ct-notes">{body}</ul>'
    cls = "ct-checks ct-checks--2" if len(items) >= 4 and max(lens) <= 60 else "ct-checks"
    return f'<ul class="{cls}">{body}</ul>'


def do_ol(m):
    attrs, body = m.group(1), m.group(2)
    if "class=" in attrs or len(re.findall(r"<li", body)) < 2:
        return m.group(0)
    return f'<ol class="ct-steps">{body}</ol>'


# ── Таблицы ──
def table_fn(logos, up):
    def do_table(m):
        tbl = m.group(0)

        def first_cell(c):
            a = re.search(r'href="(?:\.\./)*reviews/([a-z0-9-]+)/index\.html"', c.group(0))
            if not a or a.group(1) not in logos or "ct-tlogo" in c.group(0):
                return c.group(0)
            src, bg = logos[a.group(1)]
            logo = f'<span class="ct-tlogo" style="background:{bg}"><img src="{up}{src}" alt="" loading="lazy"></span>'
            return c.group(0).replace(">", ">" + logo, 1)

        tbl = re.sub(r"(<tr[^>]*>\s*)(<td[^>]*>.*?</td>)",
                     lambda r: r.group(1) + first_cell(re.match(r"(?s).*", r.group(2))), tbl, flags=re.S)
        return f'<div class="ct-table">{tbl}</div>'
    return do_table


TIP = re.compile(r"<p>(\s*(?:Javasoljuk|Fontos|Tipp|Ne feledje|Ne felejtse|Érdemes)\b)", re.I)
WARN = re.compile(r"<p>(\s*(?:Figyelem|Vigyázat|Figyelmeztetés)\b)", re.I)


def transform(prose, logos, up):
    # плюсы/минусы и плашки казино не трогаем
    kept = []
    for cls in ('<div class="rv-pc', '<div class="ct-strip'):
        while True:
            a = prose.find(cls)
            if a < 0:
                break
            b = block_end(prose, a)
            kept.append(prose[a:b])
            prose = prose[:a] + f"<!--keep{len(kept) - 1}-->" + prose[b:]
    prose = re.sub(r"<ul([^>]*)>(.*?)</ul>", do_ul, prose, flags=re.S)
    prose = re.sub(r"<ol([^>]*)>(.*?)</ol>", do_ol, prose, flags=re.S)
    prose = re.sub(r"<table\b.*?</table>", table_fn(logos, up), prose, flags=re.S)
    prose = TIP.sub(r'<p class="ct-tip">\1', prose)
    prose = WARN.sub(r'<p class="ct-warn">\1', prose)
    # разделы: всё до первого H2 и каждый H2 со своим текстом — отдельная карточка
    cuts = top_level_h2(prose)
    parts, prev = [], 0
    for c in cuts + [len(prose)]:
        chunk = prose[prev:c]
        if text(chunk) or "<img" in chunk:
            parts.append(chunk)
        prev = c
    out = "".join(f'<section class="ct-sec">{p}</section>' for p in parts)
    for i, k in enumerate(kept):
        out = out.replace(f"<!--keep{i}-->", k)
    return out


def patch(path, logos=None):
    t = open(path, encoding="utf-8").read()
    if MARK in t or OPEN not in t:
        return False
    logos = logos if logos is not None else build_header.casino_logos()
    rel = os.path.relpath(os.path.dirname(path), SITE)
    up = "" if rel == "." else "../" * (rel.count("/") + 1)
    a = t.find(OPEN)
    b = block_end(t, a)
    inner = t[a + len(OPEN):b - len("</div>")]
    new = OPEN + MARK + transform(inner, logos, up) + "</div>"
    open(path, "w", encoding="utf-8").write(t[:a] + new + t[b:])
    return True


if __name__ == "__main__":
    files = sys.argv[1:] or glob.glob(os.path.join(SITE, "**", "index.html"), recursive=True)
    logos = build_header.casino_logos()
    n = sum(patch(f, logos) for f in files)
    print("статьи оформлены:", n)

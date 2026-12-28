"""Приводит логотипы казино к одному формату.

Для каждого логотипа:
  1. определяет цвет фона (у непрозрачных — по краям картинки; у прозрачных —
     контрастный: светлый для тёмных логотипов, тёмный для светлых);
  2. обрезает пустые поля вокруг логотипа;
  3. кладёт логотип по центру холста 480×240 (2:1) этого цвета, в одинаковую
     область 80% ширины × 56% высоты.

Результат: site/wp-content/uploads/logos/<имя>.png и tools/logos.json
(путь оригинала → путь нормализованного файла и цвет фона).

Нужны только Python и sips (встроен в macOS).
  python3 tools/normalize_logos.py
"""
import json, os, re, struct, subprocess, tempfile, zlib
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(HERE), "site")
OUT_DIR = "wp-content/uploads/logos"
W, H = 480, 240
BOX_W, BOX_H = 0.80, 0.56
LIGHT_TILE = (244, 246, 249)
DARK_TILE = (20, 33, 61)

# Ручные поправки цвета фона, если автоматика ошиблась: {"имя файла": "#rrggbb"}
OVERRIDES = {}


def find_logos():
    found = set()
    for root, _, files in os.walk(SITE):
        if "/_ext" in root or OUT_DIR in root:
            continue
        for f in files:
            if f == "index.html":
                t = open(os.path.join(root, f), encoding="utf-8").read()
                for m in re.findall(r'<img[^>]*class="(?:review_logo|review-logo)"[^>]*>|<img[^>]*src="[^"]*"[^>]*class="(?:review_logo|review-logo)"', t):
                    s = re.search(r'src="([^"]+)"', m)
                    if s:
                        p = os.path.normpath(os.path.join(root, s.group(1)))
                        found.add(os.path.relpath(p, SITE))
    # логотипы уже нормализованных страниц: берём из backup-original
    backup = os.path.join(os.path.dirname(HERE), "backup-original")
    for root, _, files in os.walk(backup):
        for f in files:
            if f == "index.html":
                t = open(os.path.join(root, f), encoding="utf-8").read()
                for s in re.findall(r'<img[^>]*?src="([^"]+)"[^>]*class="(?:review_logo|review-logo)"', t, re.S):
                    rel = os.path.relpath(root, backup)
                    p = os.path.normpath(os.path.join(SITE, rel, s))
                    found.add(os.path.relpath(p, SITE))
                for s in re.findall(r'<img class="review-logo" src="([^"]+)"', t):
                    rel = os.path.relpath(root, backup)
                    p = os.path.normpath(os.path.join(SITE, rel, s))
                    found.add(os.path.relpath(p, SITE))
    return sorted(p for p in found if os.path.exists(os.path.join(SITE, p)))


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, w = 8, b"", None
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + ln]
        if typ == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", chunk[:10])
        elif typ == b"IDAT":
            idat += chunk
        pos += 12 + ln
    assert depth == 8, "нужна глубина 8 бит"
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = w * ch
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]; line = bytearray(raw[i + 1:i + 1 + stride]); i += 1 + stride
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            b = prev[x]
            c = prev[x - ch] if x >= ch else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line
    px = []
    for line in rows:
        r = []
        for x in range(w):
            v = line[x * ch:(x + 1) * ch]
            if ch == 1: r.append((v[0], v[0], v[0], 255))
            elif ch == 2: r.append((v[0], v[0], v[0], v[1]))
            elif ch == 3: r.append((v[0], v[1], v[2], 255))
            else: r.append(tuple(v))
        px.append(r)
    return w, h, px


def write_png(path, w, h, rgb_rows):
    raw = b"".join(b"\x00" + bytes(v for p in row for v in p) for row in rgb_rows)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    open(path, "wb").write(png)


def lum(c):
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255


def analyse(w, h, px):
    edge = [px[y][x] for x in range(w) for y in (0, h - 1)] + [px[y][x] for y in range(h) for x in (0, w - 1)]
    transparent = sum(1 for p in edge if p[3] < 128) > len(edge) * 0.5
    if transparent:
        solid = [p for row in px for p in row if p[3] > 200]
        avg = sum(lum(p) for p in solid) / max(1, len(solid))
        bg = LIGHT_TILE if avg < 0.38 else DARK_TILE
        inside = lambda p: p[3] > 24
    else:
        q = Counter((p[0] // 8, p[1] // 8, p[2] // 8) for p in edge).most_common(1)[0][0]
        near = [p for p in edge if (p[0] // 8, p[1] // 8, p[2] // 8) == q]
        bg = tuple(sum(p[i] for p in near) // len(near) for i in range(3))
        inside = lambda p: p[3] > 24 and abs(p[0] - bg[0]) + abs(p[1] - bg[1]) + abs(p[2] - bg[2]) > 48
    xs, ys = [], []
    for y in range(h):
        for x in range(w):
            if inside(px[y][x]):
                xs.append(x); ys.append(y)
    box = (min(xs), min(ys), max(xs) + 1, max(ys) + 1) if xs else (0, 0, w, h)
    return bg, box, transparent


def render(px, box, bg):
    x0, y0, x1, y1 = box
    cw, ch = x1 - x0, y1 - y0
    s = min(W * BOX_W / cw, H * BOX_H / ch)
    tw, th = cw * s, ch * s
    ox, oy = (W - tw) / 2, (H - th) / 2
    out = []
    for Y in range(H):
        row = []
        for X in range(W):
            u = (X + 0.5 - ox) / s - 0.5 + x0
            v = (Y + 0.5 - oy) / s - 0.5 + y0
            if u < x0 - 0.5 or v < y0 - 0.5 or u > x1 - 0.5 or v > y1 - 0.5:
                row.append(bg); continue
            ui, vi = int(u // 1), int(v // 1)
            fu, fv = u - ui, v - vi
            acc = [0.0, 0.0, 0.0, 0.0]
            for dx, dy, wgt in ((0, 0, (1 - fu) * (1 - fv)), (1, 0, fu * (1 - fv)), (0, 1, (1 - fu) * fv), (1, 1, fu * fv)):
                xx = min(max(ui + dx, x0), x1 - 1); yy = min(max(vi + dy, y0), y1 - 1)
                p = px[yy][xx]; a = p[3] / 255 * wgt
                acc[0] += p[0] * a; acc[1] += p[1] * a; acc[2] += p[2] * a; acc[3] += a
            a = acc[3]
            row.append(tuple(int(round(acc[i] + bg[i] * (1 - a))) for i in range(3)))
        out.append(row)
    return out


def main():
    logos = find_logos()
    os.makedirs(os.path.join(SITE, OUT_DIR), exist_ok=True)
    result = {}
    tmp = tempfile.mkdtemp()
    for rel in logos:
        src = os.path.join(SITE, rel)
        name = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(os.path.basename(rel))[0].lower()).strip("-") or "logo"
        png = os.path.join(tmp, name + ".png")
        subprocess.run(["sips", "-s", "format", "png", src, "--out", png], capture_output=True, check=True)
        w, h, px = read_png(png)
        bg, box, transp = analyse(w, h, px)
        if name in OVERRIDES:
            c = OVERRIDES[name].lstrip("#"); bg = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
        out_rel = f"{OUT_DIR}/{name}.png"
        write_png(os.path.join(SITE, out_rel), W, H, render(px, box, bg))
        hexbg = "#%02x%02x%02x" % bg
        result[rel] = {"src": out_rel, "bg": hexbg}
        print(f"{name:32s} {'прозрачный' if transp else 'с фоном   '} фон {hexbg}  обрезка {box} из {w}x{h}")
    json.dump(result, open(os.path.join(HERE, "logos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("готово:", len(result))


if __name__ == "__main__":
    main()

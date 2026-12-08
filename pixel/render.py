#!/usr/bin/env python3
"""AUROR pixel — renders every sprite in pixel/sprites/ by the rules in
pixel/README.md. Needs Pillow.

A sprite is a text grid: X = lit pixel, anything else = off. Lines that
start with '#' are metadata (app, kind, note).

Writes, for each sprite:
  pixel/svg/<id>.svg    one path, fill=currentColor, so it follows the theme
  pixel/png/<id>.png    light and dark preview, side by side
and pixel/sheet.png, every sprite on one page.

Usage: python3 pixel/render.py"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 1 / 8                   # space between pixels, as a share of the cell
LIGHT = ((255, 255, 255), (17, 24, 39))     # surface, ink  (--auror-card / --auror-ink)
DARK = ((21, 25, 31), (240, 240, 245))
GRID = {"icon": 32, "mascot": 64}           # the rule: icons on 32, mascots 64 wide


def load(path):
    meta, rows = {}, []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#"):
            k, _, v = line[1:].partition(":")
            meta[k.strip()] = v.strip()
        elif line.strip():
            rows.append(line)
    w = max(len(r) for r in rows)
    cells = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "X"]
    return meta, w, len(rows), cells


def check(meta, w, h):
    """What the sprite breaks, if anything."""
    kind = meta.get("kind", "mascot")
    if kind == "origine":   # the drawing a set was made from, kept for reference
        return []
    if kind == "icon":
        return [] if max(w, h) <= 32 and max(w, h) >= 24 else ["icona: soggetto %dx%d, la regola vuole 24–32 su griglia 32" % (w, h)]
    if "scale" in meta:   # a pose drawn at the same scale as its siblings
        return []
    return [] if w == 64 else ["mascotte: larga %d, la regola vuole 64" % w]


def fmt(v):
    return ("%.4f" % v).rstrip("0").rstrip(".")


def svg(w, h, cells):
    s = 1 - GAP
    d = "".join("M%d %dh%sv%sh-%sz" % (x, y, fmt(s), fmt(s), fmt(s)) for x, y in cells)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" shape-rendering="crispEdges">'
            '<path fill="currentColor" d="%s"/></svg>\n') % (fmt(w - GAP), fmt(h - GAP), d)


def raster(w, h, cells, cell, colors, pad=1):
    bg, ink = colors
    im = Image.new("RGB", ((w + 2 * pad) * cell, (h + 2 * pad) * cell), bg)
    d = ImageDraw.Draw(im)
    on = max(1, round(cell * (1 - GAP)))
    for x, y in cells:
        X, Y = (x + pad) * cell, (y + pad) * cell
        d.rectangle((X, Y, X + on - 1, Y + on - 1), fill=ink)
    return im


def main():
    src = os.path.join(HERE, "sprites")
    os.makedirs(os.path.join(HERE, "svg"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "png"), exist_ok=True)
    tiles = []
    for name in sorted(os.listdir(src)):
        if not name.endswith(".txt"):
            continue
        sid = name[:-4]
        meta, w, h, cells = load(os.path.join(src, name))
        open(os.path.join(HERE, "svg", sid + ".svg"), "w").write(svg(w, h, cells))
        cell = 8
        a, b = raster(w, h, cells, cell, LIGHT), raster(w, h, cells, cell, DARK)
        pair = Image.new("RGB", (a.width * 2, a.height))
        pair.paste(a, (0, 0)); pair.paste(b, (a.width, 0))
        pair.save(os.path.join(HERE, "png", sid + ".png"))
        problems = check(meta, w, h)
        tiles.append((sid, meta, w, h, pair, problems))
        print("%-22s %3dx%-3d %s" % (sid, w, h, "; ".join(problems) or "ok"))

    # Contact sheet
    colw, pad = 700, 24
    rows = [tiles[i:i + 2] for i in range(0, len(tiles), 2)]
    heights = []
    for r in rows:
        heights.append(max(min(t[4].height * (colw - 2 * pad) / t[4].width, 300) for t in r) + 70)
    sheet = Image.new("RGB", (colw * 2, int(sum(heights))), (238, 241, 244))
    d = ImageDraw.Draw(sheet)
    y = 0
    for r, hh in zip(rows, heights):
        for i, (sid, meta, w, h, pair, problems) in enumerate(r):
            x = i * colw + pad
            d.text((x, y + 12), "%s  ·  %s  ·  %s  ·  %dx%d" % (sid, meta.get("app", ""), meta.get("kind", ""), w, h), fill=(17, 24, 39))
            d.text((x, y + 28), problems[0] if problems else "rispetta la regola", fill=(180, 40, 40) if problems else (60, 110, 60))
            im = pair.copy()
            im.thumbnail((colw - 2 * pad, 300), Image.NEAREST)
            sheet.paste(im, (x, y + 50))
        y += int(hh)
    sheet.save(os.path.join(HERE, "sheet.png"))


if __name__ == "__main__":
    main()

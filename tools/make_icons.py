#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builds the app icons (192, 512, maskable 512, apple 180) from the source artwork.

Source: assets/icon-source.png (512x512, gold document on a navy gradient).
Output: assets/icons/*.png
Run from the site root: python3 tools/make_icons.py
"""
import os
from collections import deque

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "icon-source.png")
OUT = os.path.join(ROOT, "assets", "icons")
NAVY = (9, 18, 32)  # #091220, the site's theme colour


def gold_mask(im):
    """Boolean mask of the gold artwork, with the dark lines/check inside it filled in."""
    w, h = im.size
    px = im.load()
    gold = [[False] * w for _ in range(h)]
    for y in range(h):
        row = gold[y]
        for x in range(w):
            r, g, b = px[x, y]
            row[x] = r > 120 and g > 80 and b < 110
    # Flood fill the non-gold pixels from the border: what it reaches is outside the artwork.
    outside = [[False] * w for _ in range(h)]
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if not gold[y][x] and not outside[y][x]:
                outside[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not gold[y][x] and not outside[y][x]:
                outside[y][x] = True
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not gold[ny][nx] and not outside[ny][nx]:
                outside[ny][nx] = True
                q.append((nx, ny))
    mask = Image.new("L", (w, h), 0)
    mp = mask.load()
    for y in range(h):
        for x in range(w):
            mp[x, y] = 0 if outside[y][x] else 255
    return mask


def bbox(mask):
    return mask.getbbox()


def main():
    os.makedirs(OUT, exist_ok=True)
    im = Image.open(SRC).convert("RGB")
    if im.size != (512, 512):
        im = im.resize((512, 512), Image.LANCZOS)
    im.save(os.path.join(ROOT, "assets", "icon-source.png"))

    # "any" icons: the artwork as drawn.
    for size in (192, 512):
        im.resize((size, size), Image.LANCZOS).save(os.path.join(OUT, f"icon-{size}.png"))

    # Apple touch icon: same artwork, square corners (iOS applies its own mask).
    im.resize((180, 180), Image.LANCZOS).save(os.path.join(OUT, "apple-touch-icon-180.png"))

    # Maskable icon: full-bleed navy, artwork inside the 80% safe circle.
    mask = gold_mask(im)
    box = bbox(mask)
    art = im.crop(box)
    art_mask = mask.crop(box)
    target_h = 320  # of 512: inside the 410px safe circle once width is added
    scale = target_h / art.size[1]
    art = art.resize((max(1, round(art.size[0] * scale)), target_h), Image.LANCZOS)
    art_mask = art_mask.resize(art.size, Image.LANCZOS)

    canvas = Image.new("RGB", (512, 512), NAVY)
    canvas.paste(art, ((512 - art.size[0]) // 2, (512 - art.size[1]) // 2), art_mask)
    canvas.save(os.path.join(OUT, "maskable-512.png"))

    print("icons:", sorted(os.listdir(OUT)))


if __name__ == "__main__":
    main()

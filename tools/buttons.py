"""Draws art/buttons.png: the buttons of the new-game screens, in the manner of QFG3's (views 141 and 145): stone plates with
notched corners, lit from the upper left, dark letters that turn red under the mouse. The stone is the painted marble of
art/sheet.png, the letters are QFG3's own font 2510, smoothed. Run from the project folder: python tools/buttons.py

Three columns (at rest, under the mouse, pressed), one row for each entry of BUTTONS, each in the middle of a cell."""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
QFG3 = r"D:\Games\Quest for Glory 3"
CELL_W, CELL_H, S = 176, 40, 4
# text, width, height, size of the letters (the font's own is 1); the same order and sizes as in src/chooser.cpp
BUTTONS = [("Fighter", 128, 34, 1.7), ("Wizard", 128, 34, 1.7), ("Thief", 128, 34, 1.7), ("Import a Hero", 164, 30, 1.45), ("Main Menu", 164, 30, 1.45),
           ("-", 32, 26, 0), ("+", 32, 26, 0), ("<", 28, 30, 0), (">", 28, 30, 0), ("Play", 124, 30, 1.6), ("Import", 94, 26, 1.3), ("Back", 94, 26, 1.3),
           ("", 124, 28, 0)]  # the last is the place for the points, sunk into the stone


def letters(text, size):
    import sci
    d = sci.Game(QFG3).read(7, 2510)
    high, = struct.unpack_from("<H", d, 4)
    cels, x = [], 0
    for ch in text:
        o, = struct.unpack_from("<H", d, 6 + 2 * ord(ch))
        w, h = d[o], d[o + 1]
        cels.append((x, w, h, d[o + 2:o + 2 + h * ((w + 7) // 8)]))
        x += w
    im = Image.new("L", (x + 4, high + 4), 0)
    for left, w, h, bits in cels:
        for y in range(h):
            for i in range(w):
                if bits[y * ((w + 7) // 8) + i // 8] >> (7 - i % 8) & 1:
                    im.putpixel((left + i + 2, y + 2), 255)
    # Large, rounded, and cut off at the middle grey again: the steps of the small letters become curves.
    k = 8
    im = im.resize((im.width * k, im.height * k), Image.NEAREST).filter(ImageFilter.GaussianBlur(k * 0.52))
    im = im.point(lambda v: max(0, min(255, (v - 104) * 9)))
    return im.resize((round(im.width * size * S / k), round(im.height * size * S / k)), Image.LANCZOS)


def sign(kind, w, h):
    im = Image.new("L", (w, h), 0)
    d, x, y, r, t = ImageDraw.Draw(im), w / 2, h / 2, 6 * S, 1.5 * S
    if kind in "+-":
        d.rectangle((x - r, y - t, x + r, y + t), fill=255)
        if kind == "+":
            d.rectangle((x - t, y - r, x + t, y + r), fill=255)
    else:
        a = -1 if kind == "<" else 1
        d.polygon([(x + a * r, y), (x - a * r * 0.7, y - r * 1.1), (x - a * r * 0.7, y + r * 1.1)], fill=255)
    return im


def plate(stone, text, w, h, size, state):
    W, H = w * S, h * S
    sunk = state == "down" or not text
    a = np.asarray(stone.crop((0, 0, w, h)).resize((W, H), Image.BICUBIC)).astype(float) * (0.95, 0.80, 0.58)
    yy, xx = np.mgrid[0:H, 0:W]
    # A glint at the upper left, and a slanting fall to a darker, redder brown at the right.
    fall = np.clip((xx + 1.2 * (H / 2 - yy)) / W * 1.25 - 0.12, 0, 1)[..., None]
    glint = np.exp(-(((xx - 0.12 * W) / (0.13 * W + 3 * S)) ** 2 + ((yy - 0.36 * H) / (0.36 * H)) ** 2))[..., None]
    a *= (1.14 - 0.10 * yy / H)[..., None] * (1 - fall * (0.24, 0.35, 0.40))
    a += (255 - a) * glint * 0.42
    a *= 0.76 if sunk else 1.08 if state == "lit" else 1
    # Rough as QFG3's planks: long grain, pits, and a few cracks with a lit lower edge.
    rng = np.random.default_rng(sum(map(ord, text)) + w)
    noise = lambda nx, ny: np.asarray(Image.fromarray(rng.normal(0, 1, (max(2, ny), max(2, nx))).astype("float32")).resize((W, H), Image.BICUBIC))
    rough = noise(w // 9, h // 2) * 0.055 + noise(w // 2, h // 2) * 0.05 + noise(w, h) * 0.035
    pits = np.clip(noise(w * 2 // 3, h * 2 // 3) - 1.25, 0, 1) * 0.42
    cracks = Image.new("L", (W, H), 0)
    pen = ImageDraw.Draw(cracks)
    for _ in range(max(1, w // 34)):
        x, y, way = rng.uniform(0, W), rng.choice([0, H]), rng.uniform(-1, 1)
        for _ in range(rng.integers(3, 6)):
            to = x + (way + rng.uniform(-0.9, 0.9)) * 3 * S, y + (1 if y < H / 2 else -1) * rng.uniform(1, 2.6) * S
            pen.line((x, y, *to), fill=255, width=round(0.7 * S))
            x, y = to
    cracks = np.asarray(cracks).astype(float) / 255
    a *= (1 + rough - pits + np.roll(pits, S, 0) * 0.5 - cracks * 0.42 + np.roll(cracks, (S, S), (0, 1)) * 0.16)[..., None]
    if not text:
        a *= 0.42
    n = 5 * S
    shape = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(shape)
    for x in (0, W - n):
        for y in (0, H - n):
            d.rectangle((x, y, x + n - 1, y + n - 1), fill=0)
    pad = Image.new("L", (W + 40, H + 40), 0)
    pad.paste(shape, (20, 20))
    worn = lambda k: np.asarray(pad.filter(ImageFilter.MinFilter(2 * round(k * S) + 1)).crop((20, 20, W + 20, H + 20))) > 0
    outer, inner, groove = worn(0), worn(1.6), worn(2.6)
    rim = outer & ~inner
    by = round(1.6 * S)
    upper = rim & ~np.roll(np.roll(np.pad(outer, by), by, 0), by, 1)[by:-by, by:-by]
    light, dark = (255, 236, 170), (112, 62, 26)
    a[rim], a[upper] = (light, dark) if sunk else (dark, light)
    a[inner & ~groove] *= 0.62
    im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    if text:
        t = sign(text, W, H) if not size else letters(text, size)
        box = t.getbbox()
        t = t.crop(box)
        low = max(0, round(3 * size * S)) if any(c in text for c in "gyp") else 0  # letters that go below the line do not count
        at = ((W - t.width) // 2, (H - t.height + low) // 2)
        ink = Image.new("L", (W, H), 0)
        ink.paste(t, at)
        if state == "down":
            ink = ImageChops.offset(ink, S, S)
        im.paste((255, 246, 212), (0, 0), ImageChops.offset(ink, S, S).point(lambda v: int(v * 0.8)))
        im.paste((176, 22, 14) if state != "rest" else (44, 30, 16), (0, 0), ink)
    im = im.convert("RGBA")
    im.putalpha(shape)
    return im.resize((w, h), Image.LANCZOS)


if __name__ == "__main__":
    stone = Image.open("art/sheet.png").convert("RGB").crop((341, 78, 523, 112))
    out = Image.new("RGBA", (CELL_W * 3, CELL_H * len(BUTTONS)))
    for row, (text, w, h, size) in enumerate(BUTTONS):
        for col, state in enumerate(("rest", "lit", "down")):
            out.paste(plate(stone, text, w, h, size, state), (col * CELL_W + (CELL_W - w) // 2, row * CELL_H + (CELL_H - h) // 2))
    out.save("art/buttons.png")

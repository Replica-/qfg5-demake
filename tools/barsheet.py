"""Builds the Roman icon bar (dist/topbar.png) from the raw pictures of romanbar.py.

  python barsheet.py ../art/topbar <out.png> [name=seed]...     seed: which of the generated medallions to use (default: SEEDS)

The sizes must match CAP and CELL in src/topbar.cpp.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

NAMES = ["walk", "look", "use", "talk", "sneak", "inventory", "spells", "hero", "options"]
SEEDS = {"look": "11", "spells": "11", "pillar": "13"}  # the others 12
CAP, CELL, HEIGHT, DISC = 28, 60, 74, 54
S = 4  # drawn this much larger, then reduced
GOLD, GOLD_DARK, GOLD_LIGHT = (205, 158, 62), (112, 74, 22), (255, 226, 140)


def disc(size, radius):
    m = Image.new("L", (size * 2, size * 2))
    c = size
    ImageDraw.Draw(m).ellipse([c - radius * 2, c - radius * 2, c + radius * 2 - 1, c + radius * 2 - 1], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def gilded_eye(im):
    """That one came out as a photograph of a face (look_11.png): keeps the eye alone and turns it to gold."""
    x, y = np.meshgrid(np.arange(im.width) - 490, np.arange(im.height) - 560)
    lens = 185 - 185 * (np.abs(x) / 345.0) ** 2 - np.abs(y)  # above 0 inside an almond
    v = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(3))).astype(float)
    v = np.clip((v - 25) / 165, 0, 1)[..., None]
    gold = np.where(v < 0.5, np.array([30, 16, 4]) + (np.array(GOLD) - [30, 16, 4]) * v * 2,
                    np.array(GOLD) + (np.array([255, 244, 205]) - GOLD) * (v * 2 - 1))
    gold[lens < 34] = GOLD_LIGHT
    gold[lens < 8] = GOLD
    gold[lens < 0] = (100, 10, 14)
    return Image.fromarray(gold.astype("uint8"))


# Where the ring lies in ring_11.png (1024 x 1024): centre, outer and inner radius.
RING_X, RING_Y, RING_OUT, RING_IN = 508, 508, 457, 386


def medallion(raw, name, seed, size):
    """The ring with the object inside, and its outline."""
    ring = Image.open(os.path.join(raw, "ring_11.png")).convert("RGB")
    ring = ring.crop([RING_X - RING_OUT, RING_Y - RING_OUT, RING_X + RING_OUT, RING_Y + RING_OUT]).resize((size, size), Image.LANCZOS)
    ring = ImageEnhance.Contrast(ImageEnhance.Brightness(ring).enhance(1.45)).enhance(1.1)
    im = Image.open(os.path.join(raw, "%s_%s.png" % (name, seed))).convert("RGB")
    if name == "look":
        im = gilded_eye(im)
    a = np.asarray(im).astype(int)
    gold = Image.fromarray(((a[..., 1] > 70) & (a[..., 0] > 90) & (a[..., 1] > a[..., 0] * 0.5)).astype("uint8") * 255).filter(ImageFilter.MedianFilter(9))
    x0, y0, x1, y1 = gold.getbbox()
    half = max(np.hypot(x1 - x0, y1 - y0) / 2 * 0.90, max(x1 - x0, y1 - y0) / 2 * 1.04)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    inner = round(size * RING_IN / RING_OUT)
    wide = Image.new("RGB", (im.width * 3, im.height * 3), im.getpixel((12, 12)))
    wide.paste(im, (im.width, im.height))
    im = wide.crop([round(v) for v in (im.width + cx - half, im.height + cy - half, im.width + cx + half, im.height + cy + half)])
    im = ImageEnhance.Contrast(ImageEnhance.Brightness(im.resize((inner, inner), Image.LANCZOS)).enhance(1.2)).enhance(1.15)
    # one red for all, whatever shade each came with
    a = np.asarray(im).astype(float)
    metal = np.clip(np.maximum(np.minimum((a[..., 1] - 38) / 45, (a[..., 1] / (a[..., 0] + 1) - 0.45) / 0.12),
                               (48 - a[..., 0]) / 12), 0, 1)[..., None]
    im = Image.fromarray((a * metal + np.array([128, 16, 20]) * (1 - metal)).astype("uint8"))
    ring.paste(im, ((size - inner) // 2, (size - inner) // 2), disc(inner, inner / 2))
    return ring, disc(size, size / 2 - 1)


def pillar(path, w, h):
    """The column cut out of its black background. Its shaft is shortened, the capital and the base are not."""
    im = Image.open(path).convert("RGB")
    v = np.asarray(im).astype(int).max(2)
    solid = Image.fromarray(((v > 62) * 255).astype("uint8")).filter(ImageFilter.MedianFilter(7))
    for x in range(0, im.width, 8):  # what black reaches from the edges is background, dark flutes are not
        for y in (0, im.height - 1):
            if solid.getpixel((x, y)) == 0:
                ImageDraw.floodfill(solid, (x, y), 128)
    mask = solid.point(lambda p: 0 if p == 128 else 255)
    x0, y0, x1, y1 = mask.getbbox()
    out = im.convert("RGBA")
    out.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)))
    out = out.crop((x0, y0, x1, y1))
    k = w / out.width
    top, foot = round(out.height * PILLAR_TOP), round(out.height * PILLAR_FOOT)
    t, f = round(top * k), round(foot * k)
    done = Image.new("RGBA", (w, h))
    done.paste(out.crop((0, 0, out.width, top)).resize((w, t), Image.LANCZOS), (0, 0))
    done.paste(out.crop((0, top, out.width, out.height - foot)).resize((w, h - t - f), Image.LANCZOS), (0, t))
    done.paste(out.crop((0, out.height - foot, out.width, out.height)).resize((w, f), Image.LANCZOS), (0, h - f))
    return done


PILLAR_TOP, PILLAR_FOOT = 0.25, 0.12  # shares of the generated column


def meander(d, x0, x1, y, u):
    """A running Greek key, u = thickness of its line; 5 u high."""
    n = max(1, round((x1 - x0) / (8 * u)))
    step = (x1 - x0) / n
    for i in range(n):
        x = x0 + i * step
        for a, b, w, h in ((0, 4, 8, 1), (0, 0, 1, 5), (0, 0, 6, 1), (5, 0, 1, 3), (3, 2, 3, 1)):
            d.rectangle([x + a * u, y + b * u, x + (a + w) * u - 1, y + (b + h) * u - 1], fill=GOLD_LIGHT)


raw, out = sys.argv[1], sys.argv[2]
seeds = dict(a.split("=") for a in sys.argv[3:])
W, H = (CAP * 2 + CELL * len(NAMES)) * S, HEIGHT * S
marble = Image.open(os.path.join(raw, "marble_11.png")).convert("RGB")
tile = marble.resize((H * 2, H * 2), Image.LANCZOS)
bar = Image.new("RGB", (W, H))
for i, x in enumerate(range(0, W, H * 2)):
    bar.paste(tile if i % 2 == 0 else tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (x, 0))
bar = ImageEnhance.Brightness(bar).enhance(0.92)
d = ImageDraw.Draw(bar)

band = 58 * S  # the frieze under the icons: gold line, red band with the key pattern, gold line
d.rectangle([0, band, W, band + 13 * S], fill=(122, 24, 20))
for y in (band, band + 12 * S):
    d.rectangle([0, y, W, y + 2 * S - 1], fill=GOLD)
    d.rectangle([0, y, W, y + S // 2], fill=GOLD_LIGHT)
    d.rectangle([0, y + 2 * S - S // 2, W, y + 2 * S - 1], fill=GOLD_DARK)
meander(d, CAP * S, W - CAP * S, band + 3 * S + S // 2, int(1.5 * S))

for i in range(len(NAMES) + 1):  # grooves between the slabs
    x = (CAP + i * CELL) * S
    d.rectangle([x - S, 0, x - 1, band - 1], fill=(120, 116, 112))
    d.rectangle([x, 0, x + S - 1, band - 1], fill=(250, 249, 246))

for i, name in enumerate(NAMES):
    size = DISC * S
    im, mask = medallion(raw, name, seeds.get(name, SEEDS.get(name, "12")), size)
    x, y = round((CAP + (i + 0.5) * CELL) * S - size / 2), 2 * S
    shade = Image.new("L", bar.size)
    shade.paste(mask, (x + S, y + 2 * S))
    bar.paste((40, 34, 30), (0, 0), shade.filter(ImageFilter.GaussianBlur(1.5 * S)).point(lambda v: v * 0.7))
    bar.paste(im, (x, y), mask)

# The frieze ends behind the columns, which stand in front of it.
body = Image.new("L", bar.size)
ImageDraw.Draw(body).rectangle([CAP * S // 2, 0, W - CAP * S // 2, band + 14 * S - 1], fill=255)
bar.putalpha(body)
column = pillar(os.path.join(raw, "pillar_%s.png" % seeds.get("pillar", SEEDS["pillar"])), CAP * S, H)
for x in (0, W - CAP * S):
    shade = Image.new("RGBA", bar.size, (20, 14, 10, 0))
    shade.paste((20, 14, 10, 150), (x + (2 * S if x == 0 else -2 * S), 0), column.getchannel("A"))
    shade = shade.filter(ImageFilter.GaussianBlur(1.5 * S))
    shade.putalpha(Image.fromarray(np.minimum(np.asarray(shade.getchannel("A")), np.asarray(body))))
    bar = Image.alpha_composite(bar, shade)
    layer = Image.new("RGBA", bar.size)
    layer.paste(column, (x, 0))
    bar = Image.alpha_composite(bar, layer)

small = bar.resize((W // S, HEIGHT), Image.LANCZOS)
bar = small.convert("RGB").filter(ImageFilter.UnsharpMask(0.8, 70, 0)).convert("RGBA")
bar.putalpha(small.getchannel("A"))
bar.save(out)
print(out, bar.size)

"""Draws art/boxes.png: the game's message boxes and their buttons, in the style of art/sheet.png (cream marble, painted gold, crimson).

    python tools/boxes.py guide                      the plain layout, build/boxes/guide.png
    <Fooocus's python> -s tools/boxes.py paint       build/boxes/paint_<take>.png
    python tools/boxes.py make <take>                art/boxes.png

One below the other, left-aligned: box 340x180 (pictures 120042 and 100200), box 340x142 (100101 and 100201), three buttons 108x30 (120061) and
three buttons 172x60 (120047), three 88x30 (120000), three 152x28 (120001), each at rest, under the mouse, pressed;
the panel of the main menu 280x245 (120015). Every piece is solid. Read by src/boxes.cpp."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
K, W, H, LOW = 4, 340, 180, 142
OUT = os.path.join(os.path.dirname(HERE), "build", "boxes")
TAKES = {"a": (0.45, 6), "b": (0.55, 6), "c": (0.55, 1)}
PROMPT = ("gouache painting, 1990s adventure game message box, blank smooth cream white marble tablet, ornate carved gilded roman picture frame "
          "with a crimson red band and gold laurel leaves, gold rosettes in the four corners, visible brush strokes, painterly, warm light")
NOT = ("text, letters, watermark, signature, people, face, eagle, animal, photo, photorealistic, 3d render, blurry, cracks, stains, landscape, "
       "window, scene, egyptian")


def band(im, a, b, stops):
    """A moulding between the insets a and b (sprite pixels): lit from the upper left. stops: brightness across it."""
    px = np.asarray(im).astype(float)
    h, w = px.shape[:2]
    y, x = np.mgrid[0:h, 0:w] / K
    left, top, right, bottom = x, y, w / K - x, h / K - y
    d = np.minimum(np.minimum(left, right), np.minimum(top, bottom))
    inside = (d >= a) & (d < b)
    t = np.clip((d - a) / (b - a), 0, 1)
    lit = np.minimum(left, top) <= np.minimum(right, bottom)
    pos = np.linspace(0, 1, len(stops))
    c = np.dstack([np.interp(np.where(lit, t, 1 - t), pos, [s[i] for s in stops]) for i in range(3)])
    px[inside] = c[inside]
    return Image.fromarray(px.clip(0, 255).astype("uint8"))


GOLD = [(92, 56, 18), (236, 196, 96), (255, 232, 150), (206, 152, 56), (128, 80, 26)]
THIN = [(112, 70, 22), (250, 220, 130), (150, 98, 34)]


def guide():
    marble = Image.open("art/sheet.png").convert("RGB").crop((562, 92, 830, 368)).resize((W * K, H * K), Image.LANCZOS)
    im = band(marble, 0, 1, [(48, 26, 12)] * 2)
    im = band(im, 1, 5.5, GOLD)
    im = band(im, 5.5, 12, [(104, 14, 16), (158, 30, 28), (150, 26, 26), (96, 12, 14)])
    im = band(im, 12, 15, THIN)
    im = band(im, 15, 16, [(150, 124, 92)] * 2)
    d = ImageDraw.Draw(im)

    def leaf(x, y, a, s=1.0):
        t = np.linspace(0, np.pi, 9)
        u, v = np.concatenate([-np.cos(t), np.cos(t)]) * 2.9 * s, np.concatenate([np.sin(t), -np.sin(t)]) * 1.15 * s
        p = lambda ox, oy: [((x + ox + i * np.cos(a) - j * np.sin(a)) * K, (y + oy + i * np.sin(a) + j * np.cos(a)) * K) for i, j in zip(u, v)]
        d.polygon(p(0.4, 0.5), fill=(70, 8, 10))
        d.polygon(p(0, 0), fill=(222, 172, 74))
        d.line([((x - 2.2 * s * np.cos(a)) * K, (y - 2.2 * s * np.sin(a)) * K), ((x + 2.2 * s * np.cos(a)) * K, (y + 2.2 * s * np.sin(a)) * K)], fill=(255, 236, 160), width=2)

    mid = 8.75
    for side in range(4):  # a garland on every side, from its middle to the corners
        long = W if side % 2 == 0 else H
        n = int((long / 2 - 19) // 6.2)
        for way in (-1, 1):
            for i in range(n):
                at = long / 2 + way * (6 + i * (long / 2 - 25) / (n - 1))
                for up in (-1, 1):
                    a = (0 if way > 0 else np.pi) + up * way * 0.42
                    off = up * 1.35
                    if side % 2 == 0:
                        leaf(at, (mid if side == 0 else H - mid) + off, a)
                    else:
                        leaf((mid if side == 3 else W - mid) + off, at, a + np.pi / 2 if way > 0 else a + np.pi / 2)
    spots = [(mid, mid), (W - mid, mid), (mid, H - mid), (W - mid, H - mid)]
    for x, y in spots + [(W / 2, mid), (W / 2, H - mid), (mid, H / 2), (W - mid, H / 2)]:
        r = 6.4 if (x, y) in spots else 3.4
        d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=(118, 72, 22))
        d.ellipse([(x - r + .7) * K, (y - r + .7) * K, (x + r - .9) * K, (y + r - .9) * K], fill=(232, 188, 88))
        if r > 5:
            for i in range(8):
                a = i * np.pi / 4
                cx, cy = x + 3.2 * np.cos(a), y + 3.2 * np.sin(a)
                d.ellipse([(cx - 1.5) * K, (cy - 1.5) * K, (cx + 1.5) * K, (cy + 1.5) * K], fill=(255, 226, 138), outline=(150, 96, 32), width=2)
        d.ellipse([(x - 1.5) * K, (y - 1.5) * K, (x + 1.5) * K, (y + 1.5) * K], fill=(255, 240, 176), outline=(140, 88, 28), width=2)
    os.makedirs(OUT, exist_ok=True)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(OUT + "/guide.png")


def paint():
    from paintscreens import paint as run
    source = Image.open(OUT + "/guide.png").convert("RGB").resize((1344, 768), Image.LANCZOS)
    for take, (denoise, seed) in TAKES.items():
        run(source, PROMPT, NOT, denoise, seed).save(OUT + "/paint_%s.png" % take)


def button(w, h, state):
    """A marble plate in a gold moulding without letters: the game writes them."""
    k = 4
    stone = Image.open("art/sheet.png").convert("RGB").crop((562, 92, 830, 368)).resize((w * k, h * k), Image.BICUBIC)
    px = np.asarray(stone).astype(float)
    y = np.linspace(-1, 1, h * k)[:, None, None]
    tint = {"rest": (0.90, 0.80, 0.62), "lit": (1.0, 0.95, 0.80), "down": (0.70, 0.60, 0.45)}[state]
    px = px * tint * (1 + (0.10 if state == "down" else -0.10) * y)
    im = Image.fromarray(px.clip(0, 255).astype("uint8"))
    s = {"rest": 1.0, "lit": 1.12, "down": 0.8}[state]
    gold = [tuple(min(255, c * s) for c in g) for g in GOLD]
    im = band(im, 0, 1, [(48, 26, 12)] * 2)
    im = band(im, 1, 3.6, gold[::-1] if state == "down" else gold)
    im = band(im, 3.6, 4.4, [(104, 14, 16)] * 2)
    return im.resize((w, h), Image.LANCZOS)


def narrow(box):
    """The menu's panel, 280x245, with a frame a little over half as wide (its title stands high up): whole leaves repeated."""
    def places(half, long, period, usable):
        """Where each of the `long` lines of a half comes from; the corner and the middle stay as they are."""
        return [i if i < 25 else i - (long - half) if i >= long - 5 else 25 + (i - 25) % (period * usable) for i in range(long)]
    from scipy import ndimage as nd
    r, c = places(90, 220, 6.5, 9), places(170, 252, 6.3, 20)
    r, c = r + [179 - v for v in r[::-1]], c + [339 - v for v in c[::-1]]
    at = np.meshgrid(np.array(r, float), np.array(c, float), indexing="ij")
    big = np.dstack([nd.map_coordinates(box[..., i], at, order=1) for i in range(3)])
    return Image.fromarray(big.clip(0, 255).astype("uint8")).resize((280, 245), Image.LANCZOS)


def make(take):
    big = Image.open(OUT + "/paint_%s.png" % take).convert("RGB")
    box = np.asarray(big.resize((W, H), Image.LANCZOS)).astype(float)
    # The game writes in black: the marble stays as bright and as quiet as on the page of numbers.
    soft = np.asarray(Image.fromarray(box.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(5))).astype(float)
    y, x = np.mgrid[0:H, 0:W]
    d = np.minimum(np.minimum(x, W - 1 - x), np.minimum(y, H - 1 - y))
    m = np.clip((d - 17) / 6, 0, 1)[..., None]
    marble = np.array((238, 230, 208.)) + (box - soft) * 0.5 + (soft - soft[40:-40, 40:-40].mean((0, 1))) * 0.25
    box = box * (1 - m) + marble * m
    # The lower box: rows taken out above and below the middle, where the garland repeats itself.
    cut = (H - LOW) // 2
    q = H // 4
    rows = [r for r in range(H) if not (q <= r < q + cut or H - q - cut <= r < H - q)]
    low = box[rows]
    out = Image.new("RGBA", (W, H + LOW + 3 * 30 + 3 * 60 + 3 * 30 + 3 * 28 + 245))
    out.paste(Image.fromarray(box.clip(0, 255).astype("uint8")), (0, 0))
    out.paste(Image.fromarray(low.clip(0, 255).astype("uint8")), (0, H))
    for i, state in enumerate(("rest", "lit", "down")):
        out.paste(button(108, 30, state), (0, H + LOW + 30 * i))
        out.paste(button(172, 60, state), (0, H + LOW + 90 + 60 * i))
        out.paste(button(88, 30, state), (0, H + LOW + 270 + 30 * i))
        out.paste(button(152, 28, state), (0, H + LOW + 360 + 28 * i))
    out.paste(narrow(box), (0, H + LOW + 444))
    out.save("art/boxes.png")


if __name__ == "__main__":
    {"guide": guide, "paint": paint}[sys.argv[1]]() if sys.argv[1] != "make" else make(sys.argv[2])

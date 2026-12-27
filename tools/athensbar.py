"""Puts the Athens icon bar together from klein's pictures: athensbar.py <A|B|C> out.png   (sizes as CAP and CELL in src/topbar.cpp)
Pictures: build/bar/<A>f_00001_.png (column, wall, frieze; 11 pixels to a unit once back at 1056x858), build/bar/one/<A>_<icon>_*.png (640x640)"""
import re, sys, glob, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
s = open('tools/barsheet.py', encoding='utf-8').read(); exec(s[:s.index('raw, out = sys.argv')])
raw, k, out, Z = 'art/topbar', sys.argv[1], sys.argv[2], 11
SEED = dict(a.split('=') for a in sys.argv[3:])  # icon=number of the picture
f = Image.open(f'build/bar/{k}f_00001_.png').convert('RGB').resize((1056, 858), 1)
W, H = (CAP * 2 + CELL * 9) * S, HEIGHT * S
bar = Image.new('RGB', (W, H)); cell = f.crop((32 * Z, 0, 92 * Z, 72 * Z)).resize((CELL * S, 72 * S), 1); wall = cell.crop((0, 0, CELL * S, 58 * S)); fr = cell.crop((0, 58 * S, CELL * S, 72 * S))
turns = [None, 0, 3, 1]  # one slab, turned about so that no two neighbours are alike
for i in range(-1, 11):
    w = wall if turns[i % 4] is None else wall.transpose(turns[i % 4] if turns[i % 4] != 3 else Image.Transpose.ROTATE_180); x = (CAP + i * CELL) * S; bar.paste(w, (x, 0)); bar.paste(fr, (x, 58 * S))
d = ImageDraw.Draw(bar)
for i in range(10): x = (CAP + i * CELL) * S; d.rectangle([x - S, 0, x - 1, 58 * S - 1], fill=(120, 112, 100)); d.rectangle([x, 0, x + S - 1, 58 * S - 1], fill=(252, 249, 240))
for i, n in enumerate(NAMES):
    im = Image.open(sorted(glob.glob(f'build/bar/one/{k}_{n}_*.png'))[int(SEED.get(n, 1)) - 1]).convert('RGB').resize((640, 640), 1).crop((18, 18, 622, 622)).resize((DISC * S,) * 2, 1); m = disc(DISC * S, DISC * S / 2 - 1)
    x, y = round((CAP + (i + .5) * CELL) * S - DISC * S / 2), 2 * S; sh = Image.new('L', bar.size); sh.paste(m, (x + S, y + 2 * S)); bar.paste((40, 34, 30), (0, 0), sh.filter(ImageFilter.GaussianBlur(1.5 * S)).point(lambda v: v * .7)); bar.paste(im, (x, y), m)
body = Image.new('L', bar.size); ImageDraw.Draw(body).rectangle([CAP * S // 2, 0, W - CAP * S // 2, 72 * S - 1], fill=255); bar.putalpha(body)
a = np.asarray(pillar(raw + '/pillar_13.png', 28 * Z, 74 * Z).getchannel('A')).copy(); c = f.crop((4 * Z, 0, 32 * Z, 74 * Z)); v = np.asarray(c).max(2); a[72 * Z:][v[72 * Z:] < 150] = 0
c = c.convert('RGBA'); c.putalpha(Image.fromarray(a).filter(ImageFilter.MinFilter(5))); c = c.resize((CAP * S, H), 1)
for x in (0, W - CAP * S):
    sh = Image.new('RGBA', bar.size, (20, 14, 10, 0)); sh.paste((20, 14, 10, 150), (x + (2 * S if not x else -2 * S), 0), c.getchannel('A')); sh = sh.filter(ImageFilter.GaussianBlur(1.5 * S)); sh.putalpha(Image.fromarray(np.minimum(np.asarray(sh.getchannel('A')), np.asarray(body))))
    bar = Image.alpha_composite(bar, sh); l = Image.new('RGBA', bar.size); l.paste(c, (x, 0)); bar = Image.alpha_composite(bar, l)
small = bar.resize((W // S, HEIGHT), Image.LANCZOS); q = small.convert('RGB').filter(ImageFilter.UnsharpMask(.8, 70, 0)).convert('RGBA'); q.putalpha(small.getchannel('A')); q.save(out); print(out, q.size)

"""Legs of every frame with new boots: sprite, before, after. python bootpage.py <folder with new frames> <out folder>"""
import sys, os, glob
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import src
from PIL import Image, ImageDraw
R = 'E:/development/qfg5-demake/'; new, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
keys = sorted(os.path.basename(f)[:-4] for f in glob.glob(new + '*.png')); CW, CH, PER, ROW = 90, 112, 34, 17
def legs(im):
    im = im.convert('RGBA'); c = im.crop((0, int(im.height * .52), im.width, im.height)); k = min(CW / c.width, CH / c.height)
    c = c.resize((max(1, round(c.width * k)), max(1, round(c.height * k))), Image.LANCZOS); o = Image.new('RGB', (CW, CH), (108, 132, 96)); o.paste(c, ((CW - c.width) // 2, CH - c.height), c); return o
for p in range(0, len(keys), PER):
    O = Image.new('RGB', (ROW * CW, 2 * (3 * CH + 14)), (40, 40, 40)); d = ImageDraw.Draw(O)
    for i, k in enumerate(keys[p:p + PER]):
        g, v, l, c = map(int, k.split('-')); x, y = (i % ROW) * CW, (i // ROW) * (3 * CH + 14); s = src.raw(g, v, l, c).convert('RGBA')
        s = s.resize((s.width * 6, round(s.height * 7.2)), Image.NEAREST); d.text((x + 2, y + 1), k, fill=(255, 255, 255))
        for j, im in enumerate((s, Image.open(R + 'build/hero/before_boots/' + k + '.png'), Image.open(new + k + '.png'))): O.paste(legs(im), (x, y + 14 + j * CH))
    O.save(f'{out}/b{p // PER:02d}.png')
print(len(keys), 'frames')

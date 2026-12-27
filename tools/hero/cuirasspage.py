"""Pages of the breastplate frames: sprite, before, after. python cuirasspage.py <folder of new frames> <out prefix>"""
import sys, json, os; sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import cuirass as C, src
from PIL import Image, ImageDraw, ImageFont
new, out = sys.argv[1:3]; f = ImageFont.truetype('arial.ttf', 13)
keys = [k for n in open(C.W + 'sheets.txt').read().split(',') for k, *_ in json.load(open(f'{C.W}{n}.json'))]
CW, RH, PER = 150, 250, 12
for pg in range(0, len(keys), PER * 2):
    part = keys[pg:pg + PER * 2]; O = Image.new('RGB', (CW * PER, RH * 6), (88, 120, 70)); d = ImageDraw.Draw(O)
    for i, k in enumerate(part):
        g, v, l, c = map(int, k.split('-')); s = src.raw(g, v, l, c).convert('RGBA'); T = min(s.height, 44); r, col = divmod(i, PER)
        z = min(5.0, (CW - 6) / s.width / 1.0, RH / (T * 1.2))
        q = s.crop((0, 0, s.width, T)).resize((round(s.width * z), round(T * z * 1.2)), 0); O.paste(q, (col * CW, r * 3 * RH), q)
        for j, folder in enumerate((C.SRC, new)):
            p = Image.open(folder + k + '.png').convert('RGBA'); sy = p.height / (s.height + 6); kk = z * 1.2 / sy
            q = p.crop((0, round(3 * sy), p.width, round((T + 3) * sy))); q = q.resize((round(q.width * kk), round(q.height * kk)), Image.LANCZOS); O.paste(q, (col * CW, (r * 3 + j + 1) * RH), q)
        d.text((col * CW + 2, r * 3 * RH + RH - 14), k, fill='white', font=f)
    O.save(f'{out}{pg // (PER * 2):02d}.png')
print(len(keys))

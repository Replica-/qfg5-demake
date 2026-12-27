"""The magic user's loop as an animation, sprite beside painting. python anim140.py out.gif"""
import sys
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import src, mage140 as M
from PIL import Image, ImageDraw
R = 'E:/development/qfg5-demake/'; KX, KY = 6, 7.2; PW, PH = 380, 640; fr = []
for c in range(int(sys.argv[2]) if len(sys.argv) > 2 else 11):
    s = src.raw(3, 140, 0, c).convert('RGBA'); M.plain(c); hx = (M.plain.head[0] + M.plain.head[1]) / 2
    import os; p = Image.open(os.environ['FROM'] + f'3-140-0-{c}.png' if c >= 4 and os.environ.get('FROM') else f'{R}art/hero/3-140-0-{c}.png').convert('RGBA')
    a = s.resize((round(s.width * KX), round(s.height * KY)), Image.NEAREST); b = p.resize((round((s.width + 6) * KX), round((s.height + 6) * KY)), Image.LANCZOS)
    O = Image.new('RGB', (PW * 2, PH), (108, 132, 96)); d = ImageDraw.Draw(O)
    O.paste(a, (round(PW / 2 - hx * KX), PH - 20 - a.height), a); O.paste(b, (round(PW + PW / 2 - (hx + 3) * KX), PH - 20 - a.height - round(3 * KY)), b)
    d.text((8, 6), f'sprite, frame {c}', fill=(255, 255, 255)); d.text((PW + 8, 6), 'painted', fill=(255, 255, 255)); fr.append(O)
fr[0].save(sys.argv[1], save_all=True, append_images=fr[1:] + [fr[-1]] * 3, duration=170, loop=0)
